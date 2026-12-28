"""One Granulobot unit: four rigid bodies and their links.

Body (shell), active rotor (active magnet, driven by the motor), free rotor
(free magnet, on a pivot) and outer free wheel (on a pivot). The motor acts
between the active rotor and the body; a guide blocks tipping (and z in the
vertical-plane scenes, and x, y for the pinned unit, spec 014). The motor
armature is a 1D shaft geared to the active rotor and the body (spec 007).
The ground torsion is a 1D clutch between the support body and the ground
(spec 008).
"""
from dataclasses import dataclass
from itertools import combinations
import math

from granulobot.chrono_env import chrono, xyz
from granulobot.model.motor import target_voltages_at
from granulobot.parameters import SHAFT_INERTIA


def unit_names(units):
    return tuple(chr(ord("A") + i) for i in range(len(units)))


def unit_pairs(units):
    return tuple(combinations(range(len(units)), 2))


@dataclass
class Unit:
    body: object
    active: object
    free: object
    idx_body: int
    idx_active: int
    idx_free: int
    motor: object
    torque_function: object
    free_pivot: object
    guide: object
    wheel: object = None
    idx_wheel: int = None
    wheel_pivot: object = None
    integral: float = 0.0
    voltage: float = 0.0
    current: float = 0.0
    motor_torque: float = 0.0
    transmitted_torque: float = 0.0
    bias_sign: int = 0          # oscillator mode: remembered sgn(theta_dot)
    armature: object = None     # 1D shaft of the motor armature, if any
    armature_links: tuple = ()  # its shafts and constraints, kept alive
    ground_clutch: object = None  # ground torsion clutch (spec 008), if any
    ground_links: tuple = ()      # its shaft and binding, kept alive
    pinned: bool = False          # suspended scene (spec 014): the guide holds the centre

    def support(self, p):
        """The body that rests on the ground: the shell, or the outer wheel if it is at the bottom."""
        return self.wheel if self.wheel is not None and not p.motorised_wheel_at_bottom else self.body

    @property
    def theta(self):
        """Active rotor angle relative to the body, unwrapped, 0 at t = 0."""
        return self.motor.GetMotorAngle()

    def magnet(self, active, p):
        b = self.active if active else self.free
        e = p.active_rotor_eccentricity if active else p.free_rotor_eccentricity
        # The rotor's centre of mass is offset by e from the pivot.
        point = b.TransformPointLocalToParent(chrono.ChVector3d(p.magnet_radius - e, 0, 0))
        direction = b.TransformDirectionLocalToParent(chrono.ChVector3d(1, 0, 0))
        sign = 1 if active else -1  # opposite polarities, active / free
        moment = ((0, 0, sign * p.magnet_moment) if p.magnet_orientation == 'axial'
                  else tuple(sign * p.magnet_moment * c for c in xyz(direction)))
        return b, self.idx_active if active else self.idx_free, xyz(point), moment

    def clear_forces(self):
        parts = [(self.body, self.idx_body), (self.active, self.idx_active),
                 (self.free, self.idx_free)]
        if self.wheel is not None:
            parts.append((self.wheel, self.idx_wheel))
        for b, idx in parts:
            b.EmptyAccumulator(idx)

    def dynamic_bodies(self):
        return (self.body, self.active, self.free) + ((self.wheel,) if self.wheel is not None else ())


def add_armature(sys, unit, p):
    """Motor armature: a shaft of inertia J_m turning at w_body + beta * (w_rotor - w_body).

    Its kinetic energy adds beta² * J_m on the rotor-body angle. Two binding
    shafts follow the body and the active rotor about z; a planetary
    constraint enforces w_arm - beta * w_rotor + (beta - 1) * w_body = 0.
    """
    z = chrono.ChVector3d(0, 0, 1)
    armature = chrono.ChShaft()
    armature.SetInertia(p.armature_inertia)
    sys.Add(armature)
    links = [armature]
    bound = []
    for b in (unit.active, unit.body):
        shaft = chrono.ChShaft()
        shaft.SetInertia(SHAFT_INERTIA)
        sys.Add(shaft)
        binding = chrono.ChShaftBodyRotation()
        binding.Initialize(shaft, b, z)
        sys.Add(binding)
        links += [shaft, binding]
        bound.append(shaft)
    planetary = chrono.ChShaftsPlanetary()
    planetary.Initialize(armature, *bound)
    planetary.SetTransmissionRatios(1, -p.gear_ratio, p.gear_ratio - 1)
    sys.Add(planetary)
    unit.armature, unit.armature_links = armature, tuple(links + [planetary])


def add_ground_torsion(sys, unit, p, ground_shaft):
    """Ground torsion friction (spec 008): an exact Coulomb limit on the support's z rotation.

    A shaft bound to the support body's z rotation is joined to the fixed
    ground shaft by a clutch. The clutch sticks below its torque limit and
    slips at that torque above it: mu_ground * N * 2R/3 with N = M g (axes
    vertical, all side forces horizontal). NSC spinning friction is not used:
    it inflates the normal reaction by about omega / dt while the shell spins.
    The contact callback engages the clutch only while the unit is on the ground.
    """
    support = unit.support(p)
    inertia = support.GetInertiaXX()
    support.SetInertiaXX(chrono.ChVector3d(inertia.x, inertia.y, inertia.z - SHAFT_INERTIA))
    shaft = chrono.ChShaft()
    shaft.SetInertia(SHAFT_INERTIA)
    sys.Add(shaft)
    binding = chrono.ChShaftBodyRotation()
    binding.Initialize(shaft, support, chrono.ChVector3d(0, 0, 1))
    sys.Add(binding)
    clutch = chrono.ChShaftsClutch()
    clutch.Initialize(shaft, ground_shaft)
    clutch.SetTorqueLimit(p.ground_torsion_limit)
    clutch.SetModulation(1.0)
    sys.Add(clutch)
    unit.ground_clutch, unit.ground_links = clutch, (shaft, binding)


def create_unit(sys, p, mat, frame, i, positions, pinned=False):
    """Create unit i at positions[i] and add it to the system; body order unchanged.

    pinned (suspended scene, spec 014): the guide also locks the shell's centre.
    """
    x, y = positions[i]
    pivot = chrono.ChVector3d(x, y, p.H / 2 + p.collision_envelope)
    rho = p.body_mass / (math.pi * p.R**2 * p.H)
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, p.R, p.H, rho, False, False, mat)
    contact_height = p.wheel_thickness if p.outer_free_wheel else p.H
    z_contact = ((-1 if p.motorised_wheel_at_bottom else 1) *
                 (p.H - contact_height) / 2 if p.outer_free_wheel else 0)
    body.AddCollisionShape(chrono.ChCollisionShapeCylinder(mat, p.R, contact_height),
                           chrono.ChFramed(chrono.ChVector3d(0, 0, z_contact),
                                           chrono.QuatFromAngleX(math.pi / 2)))
    body.EnableCollision(True)
    body.SetPos(pivot)
    body.SetFixed(False)
    # Contacts between robots are added analytically by the callback.
    body.GetCollisionModel().SetFamily(1)
    body.GetCollisionModel().DisallowCollisionsWith(1)
    # With an armature, its binding shaft carries SHAFT_INERTIA of the body's z inertia.
    shaft_share = SHAFT_INERTIA if p.armature_inertia > 0 else 0.0
    body.SetInertiaXX(chrono.ChVector3d(
        p.body_mass * (3 * p.R**2 + p.H**2) / 12,
        p.body_mass * (3 * p.R**2 + p.H**2) / 12,
        p.body_inertia_factor * p.body_mass * p.R**2 - shaft_share))
    sys.AddBody(body)
    guide = chrono.ChLinkMateGeneric()
    if p.vertical_plane:
        # Spec 014: in the vertical plane z is locked; x, y stay free, except
        # for the pinned unit of the suspended scene (an ideal pin at its centre).
        guide.SetConstrainedCoords(pinned, pinned, True, True, True, False)
    else:
        # With a ground: Z free, so the ground carries the weight, not the guide.
        guide.SetConstrainedCoords(False, False, not p.ground_enabled, True, True, False)
    guide.Initialize(body, frame, chrono.ChFramed(pivot))
    sys.AddLink(guide)
    rotors = []
    for active in (True, False):
        if p.n_units == 2:
            # One facing pair: active A -> free B, along the line A -> B
            # (0 for the default layout, spec 011). The two other magnets face outwards.
            along = math.atan2(positions[1][1] - positions[0][1], positions[1][0] - positions[0][0])
            phi = along if active else along + math.pi
        else:
            # Ring: active magnet towards unit i+1, free magnet towards unit i-1.
            neighbour = (i + 1) % p.n_units if active else (i - 1) % p.n_units
            phi = math.atan2(positions[neighbour][1] - y, positions[neighbour][0] - x)
        if active and i == 0:
            phi += p.rotor_perturbation_rad
        mass = p.active_rotor_mass if active else p.free_rotor_mass
        e = p.active_rotor_eccentricity if active else p.free_rotor_eccentricity
        inertia = p.active_rotor_inertia if active else p.free_rotor_inertia
        rotor = chrono.ChBody()
        rotor.SetMass(mass)
        # Parallel axis theorem: the eccentricity is not counted twice.
        icom = inertia - mass * e**2 - (shaft_share if active else 0.0)
        rotor.SetInertiaXX(chrono.ChVector3d(icom / 2, icom / 2, icom))
        rotor.SetPos(chrono.ChVector3d(x + e * math.cos(phi), y + e * math.sin(phi), pivot.z))
        rotor.SetRot(chrono.QuatFromAngleZ(phi))
        # Real magnet geometry attached to the rotor. Contact detection is
        # analytic; the solid shells hide the magnet housings.
        shape = chrono.ChCollisionShapeCylinder(mat, p.magnet_outer_diameter / 2,
                                                p.magnet_thickness)
        rotor.AddCollisionShape(shape, chrono.ChFramed(
            chrono.ChVector3d(p.magnet_radius - e, 0, 0),
            chrono.QuatFromAngleX(math.pi / 2)))
        rotor.GetCollisionModel().SetFamilyMask(0)  # No duplicate Bullet contact.
        sys.AddBody(rotor)  # No rotor/shell collision: internal parts.
        rotors.append(rotor)
    motor = chrono.ChLinkMotorRotationTorque()
    motor.Initialize(rotors[0], body, chrono.ChFramed(pivot))
    torque_function = chrono.ChFunctionConst(0)
    motor.SetTorqueFunction(torque_function)
    sys.AddLink(motor)
    free_pivot = chrono.ChLinkLockRevolute()
    free_pivot.Initialize(rotors[1], body, chrono.ChFramed(pivot))
    sys.AddLink(free_pivot)
    unit = Unit(body, *rotors, body.AddAccumulator(),
                rotors[0].AddAccumulator(), rotors[1].AddAccumulator(),
                motor, torque_function, free_pivot, guide, pinned=pinned)
    if p.motor_mode == "oscillator":
        unit.bias_sign = 1 if target_voltages_at(0.0, p)[i] >= 0 else -1
    if p.armature_inertia > 0:
        add_armature(sys, unit, p)
    if p.outer_free_wheel:
        rho_wheel = p.wheel_mass / (math.pi * p.R**2 * p.wheel_thickness)
        wheel = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, p.R, p.wheel_thickness,
                                         rho_wheel, False, True, mat)
        z = pivot.z + (1 if p.motorised_wheel_at_bottom else -1) * (p.H-p.wheel_thickness)/2
        # Virtual COM in the common plane: equivalent for XY/yaw, without an
        # artificial vertical lever arm in the guide constraints.
        wheel.SetPos(pivot)
        wheel.GetCollisionModel().Clear()
        wheel.AddCollisionShape(chrono.ChCollisionShapeCylinder(mat, p.R, p.wheel_thickness),
                                chrono.ChFramed(chrono.ChVector3d(0, 0, z-pivot.z),
                                                chrono.QuatFromAngleX(math.pi/2)))
        wheel.GetCollisionModel().SetFamily(1)
        wheel.GetCollisionModel().DisallowCollisionsWith(1)
        sys.AddBody(wheel)
        wheel_pivot = chrono.ChLinkLockRevolute()
        wheel_pivot.Initialize(wheel, body, chrono.ChFramed(pivot))
        sys.AddLink(wheel_pivot)
        unit.wheel, unit.wheel_pivot = wheel, wheel_pivot
        unit.idx_wheel = wheel.AddAccumulator()
    return unit
