"""Parameters: every physical and numerical setting, in SI units, with its origin.

The laws that use them live in granulobot.model (motor.py, magnets.py).
"""
from dataclasses import dataclass, asdict
import json
import math
from pathlib import Path

from granulobot.simulation.layout import MAX_UNITS, unit_centres


# Inertia of the two 1D shafts that bind the armature to the shell and the
# active rotor (spec 007). Numerical: the PSOR solver needs about 1e-6 kg.m²
# to converge on the planetary constraint; it is taken off the bodies' z inertia.
SHAFT_INERTIA = 1e-6  # kg.m²


def _is_number(x):
    """A real number from a JSON file (bool is excluded)."""
    return isinstance(x, (int, float)) and not isinstance(x, bool)


@dataclass
class Parameters:
    n_units: int = 3                       # 2: test bench; N >= 3: ring (3: triangle), max 26
    ideal_link: bool = False                 # kinematic reference, NOT a real model
    rotor_perturbation_rad: float = 0.0          # active rotor of A, passive restoring test
    detachment_margin: float = 0.003     # diagnostic criterion, not a physical law
    # The paper's unit (spec 009). The prototype values Hugo gave are in
    # configs/prototype_hugo.json.
    R: float = 0.024                 # outer radius (m), paper: wheel diameter 2r = 48 mm; CAD 24.0 mm
    H: float = 0.062                 # height (m), paper: overall width l = 62 mm
    M: float = 0.098                 # TOTAL mass, rotors included (kg), paper: 98 g
    outer_free_wheel: bool = True           # confirmed mechanics: second free wheel
    # Upper gear in the CAD, 11.8 cm³, at an estimated 1.17 g/cm³ (resin); included in M.
    wheel_mass: float = 0.014
    wheel_thickness: float = 0.004                # thickness of both rims, to measure
    motorised_wheel_at_bottom: bool = True          # layout from the paper, to check
    wheel_friction_torque: float = 0.0001       # wheel/body bearing, estimate N.m
    wheel_viscosity: float = 0.00001              # N.m.s/rad
    # Active rotor mass/inertia from fig. 8. Free rotor derived (spec 009): the
    # magnet is 12.3 g (1.643 cm³ at 7.5 g/cm³, typical sintered NdFeB) plus
    # about 2.7 g of printed parts (CAD), shaft and bearings, nearly all at the
    # magnet, 18 mm from the axis.
    active_rotor_mass: float = 0.036
    free_rotor_mass: float = 0.015               # derived estimate (kg)
    active_rotor_inertia: float = 0.036 * 0.020**2  # kg.m², about the axis
    free_rotor_inertia: float = 5.1e-6           # kg.m² about the axis, derived estimate
    active_rotor_eccentricity: float = 0.008             # offset COM, estimate (m)
    free_rotor_eccentricity: float = 0.0177            # derived estimate (m): 14.6 g at 18 mm, arm 0.44 g at ~9 mm
    body_inertia_factor: float = 0.65           # Izz = factor * M_body * R²
    # NSC contact with configurable compliance; no added spring force.
    mu_shells: float = 0.6                       # to measure
    compliance_shells: float = 1e-7             # m/N per material, plastic estimate
    compliance_magnets: float = 1e-8             # m/N per material, metal estimate
    # Small NSC deformation: load sharing between flush contacts.
    # Setting both to zero gives back the perfectly rigid reference.
    restitution: float = 0.0
    rolling_resistance: float = 0.0               # NSC rolling resistance, optional
    spinning_resistance: float = 0.0             # NSC spinning resistance, optional
    collision_envelope: float = 1e-5            # numerical parameter (m)
    collision_margin: float = 1e-5
    # Spec 014: 'table' (flat support seen from above, gravity along -z),
    # 'floor' (vertical plane, gravity along -y, free ring on a level floor at
    # y = 0, Hugo's spec 012) or 'suspended' (vertical plane, ring held by one
    # pinned unit, paper Fig. 4B, Hugo's spec 010).
    scene: str = 'table'
    # Real ground: gravity + normal reaction + Coulomb computed by Chrono.
    ground_enabled: bool = True
    ground_model: str = 'equivalent_disc'        # table only: central NSC contact + torsion resistance
    ground_friction_radius_factor: float = 2/3    # uniform-pressure disc: R_eff=2R/3
    gravity: float = 9.81
    mu_ground: float = 0.10                         # estimate, support to be specified
    # Floor scene only: rim/floor pair, exploratory estimate from Hugo's spec 012, no source.
    mu_floor: float = 0.30
    # Suspended scene only: the pinned unit, a letter, or 'auto' (unit N // 2,
    # D for 6 as in spec 010, for the regular ring; the highest centre for a
    # given layout). A choice of scenario, not a physical value.
    suspended_unit: str = 'auto'
    ground_width: float = 2.0                     # m
    ground_thickness: float = 0.05
    # Extra resistances, off so that Coulomb is not counted twice.
    translation_damping: float = 0.0          # N.s/m, optional air/fluid/support
    rotation_damping: float = 0.0             # N.m.s/rad
    # Motor from the paper, fig. 8D; to recalibrate for the motor actually used.
    motors_enabled: bool = True
    motor_mode: str = "voltage"                 # voltage, speed, torque, oscillator
    gear_ratio: float = 379.0
    kt: float = 5.8e-3                           # N.m/A, BEFORE the gearbox
    ke: float = 2.65e-3                          # V.s/rad, BEFORE the gearbox
    motor_resistance: float = 9.6               # ohms
    gear_efficiency: float = 1.0             # fitted model from the paper
    max_voltage: float = 6.0                     # paper (Materials and Methods): 6 V regulator
    max_current: float = 0.4                     # estimated limit, to measure
    max_torque: float = 0.10                     # estimated mechanical protection
    target_speeds: tuple = (math.pi, math.pi, math.pi)  # 1 turn/2 s, speed mode
    target_voltages: tuple = (3.25, 3.25, 3.25)  # estimate ~30 rpm without load
    target_torques: tuple = (5e-5, 5e-5, 5e-5)  # N.m, torque mode only
    # Spec 015: ((t_s, (V_A, ..., V_N)), ...), targets that change during the run,
    # piecewise constant, in voltage and oscillator mode. Empty: target_voltages.
    voltage_schedule: tuple = ()
    speed_gain_p: float = 1.0                  # V / (rad/s), estimate
    speed_gain_i: float = 0.5                  # V / rad, estimate
    # Oscillator mode, paper eq. 2: U = s|u| - (alpha*eta0*dtheta + G*theta)/k.
    feedback_gain: float = 1.0                 # G, N.m/rad, paper fig. 6
    damping_parameter: float = -0.9            # alpha, paper fig. 6B-D (alpha >= -1)
    sign_threshold: float = 1e-3               # rad/s, numerical: sgn(dtheta) keeps its last
    # value while |dtheta| <= this. Far below regularisation_speed, else the
    # smoothed dry friction and the drive both hold the rotor (spec 007).
    # Motor armature seen through the gearbox: beta² * J_m = 0.0145 kg.m² on the
    # rotor-shell angle. Derived from the paper's omega0 and zeta (fig. 8E, F);
    # to confirm with the supervisor (spec 007). 0 removes the armature.
    armature_inertia: float = 1.0e-7           # J_m, kg.m², before the gearbox
    startup_ramp: float = 0.5                 # s
    # Regularised dry friction: opposes the speed, no real static locking.
    internal_friction_enabled: bool = True
    active_friction_torque: float = 0.024       # N.m, paper fig. 8
    free_friction_torque: float = 0.0002      # N.m, bearing estimate
    free_viscosity: float = 0.0001              # N.m.s/rad, estimate
    regularisation_speed: float = 0.05        # rad/s, numerical, to refine
    # Hollow cylindrical N54 magnets, paper: "3 mm by 12 mm by 15.5 mm"
    # (inner Ø, outer Ø, length), flush with the wheel; axial poles from Hugo.
    magnetism_enabled: bool = True
    magnet_contact: bool = True                 # side contact between magnets of different units
    magnet_orientation: str = 'axial'           # poles on the flat faces, confirmed by Hugo
    magnet_model: str = 'cylinders'          # finite cylinders, or dipoles for comparison
    radial_quadrature: int = 4                 # accuracy of the magnetised faces
    angular_quadrature: int = 16
    mu_magnets: float = 0.05                     # estimate, independent of the shells
    magnet_outer_diameter: float = 0.012            # paper
    magnet_inner_diameter: float = 0.003            # paper, hollow (on a shaft)
    magnet_thickness: float = 0.0155             # paper, length along the axis
    remanence: float = 1.45                      # T, typical value for grade N54 (paper)
    moment_factor: float = 1.0                  # calibration of the effective moment
    magnet_recess: float = 0.0                  # flush edge, confirmed on the real units
    magnetic_softening: float = 0.0002     # numerical, to check by convergence
    internal_interactions: bool = False         # magnets of the same robot, to study
    # Dipoles assumed rigidly attached to their rotor; the magnet's own spin is omitted.
    # Ring of independent motors; no permanent link between neighbours.
    initial_gap: float = 5e-5                    # m between the shells
    # Spec 011: given unit centres [[x, y], ...] in m, in ring order (A's active
    # magnet couples B's free one, ..., the last back to A); empty: regular ring.
    # Snapped to a nearby coupled ring; a coupled pair off by more than
    # layout_tolerance (relative, numerical), or a unit moved by more than
    # layout_tolerance times the side, is refused.
    initial_centres: tuple = ()
    layout_tolerance: float = 0.10
    dt: float = 1e-5                            # s, resolves the stiff motor braking
    duration: float = 3.0
    fps: int = 25                               # 40 ms: exact in the GIF format
    sample_rate: int = 200                # data separate from the video rate
    solver_iterations: int = 1000
    solver: str = 'PSOR'                      # PSOR or APGD, numerical comparison
    solver_tolerance: float = 1e-9
    contact_recovery_speed: float = 10.0     # m/s, NUMERICAL cap, not an imposed speed
    # With compliance Ctot, this cap also bounds N ~ v_max*dt/Ctot.
    # The old value 0.05 capped the shells at 2.5 N at dt = 1e-5 s, not enough
    # under ~12 N of magnetic force (prototype magnets; 26 N with the paper's,
    # spec 009). 10 avoids this limit in the runs.

    @property
    def body_mass(self):
        return self.M - self.active_rotor_mass - self.free_rotor_mass - (
            self.wheel_mass if self.outer_free_wheel else 0)

    @property
    def k(self):
        """Motor torque per volt at stall, k = eta_g * beta * Kt / R.

        Paper eq. 25 with the gearbox efficiency eta_g of dc_motor (1 in the paper)."""
        return self.gear_efficiency * self.gear_ratio * self.kt / self.motor_resistance

    @property
    def eta0(self):
        """Motor internal damping, eta0 = eta_g * beta² * Kt * Ke / R.

        Paper eq. 24 with eta_g (1 in the paper): the back-EMF damping that
        dc_motor actually applies, so eq. 2 gives (1 + alpha) * eta0 for any eta_g."""
        return self.gear_efficiency * self.gear_ratio**2 * self.kt * self.ke / self.motor_resistance

    @property
    def magnet_radius(self):
        return self.R - self.magnet_outer_diameter / 2 - self.magnet_recess

    @property
    def magnet_moment(self):
        volume = math.pi / 4 * (self.magnet_outer_diameter**2 -
                               self.magnet_inner_diameter**2) * self.magnet_thickness
        return self.moment_factor * self.remanence * volume / (4 * math.pi * 1e-7)

    @property
    def vertical_plane(self):
        """True for the scenes seen face-on, with gravity along -y (floor, suspended)."""
        return self.scene in ('floor', 'suspended')

    @property
    def ground_torsion(self):
        """True when the ground torsion is the clutch of spec 008 (equivalent-disc support)."""
        return self.scene == 'table' and self.ground_enabled and self.ground_model == 'equivalent_disc'

    @property
    def ground_torsion_limit(self):
        """Coulomb torsion limit mu * N * 2R/3 (uniform pressure), N = M g: planar model, axes vertical."""
        return self.mu_ground * self.M * self.gravity * self.ground_friction_radius_factor * self.R

    def check(self):
        if not isinstance(self.n_units, int) or not 2 <= self.n_units <= MAX_UNITS:
            raise ValueError(f"n_units must be an integer from 2 to {MAX_UNITS}")
        if self.solver not in ('PSOR', 'APGD'):
            raise ValueError('solver: PSOR or APGD')
        if self.scene not in ('table', 'floor', 'suspended'):
            raise ValueError('scene: table, floor or suspended')
        if self.vertical_plane and not self.ground_enabled:
            raise ValueError(f"The {self.scene} scene has no table to remove: drop --no-ground "
                             "(ground_enabled = False)")
        if self.scene == 'suspended' and self.n_units < 3:
            raise ValueError('The suspended scene needs a ring of 3 or more units')
        if self.suspended_unit != 'auto' and not (
                isinstance(self.suspended_unit, str) and len(self.suspended_unit) == 1
                and 'A' <= self.suspended_unit <= 'Z'):
            raise ValueError(f"suspended_unit: 'auto' or a unit letter, got {self.suspended_unit!r}")
        if (self.scene == 'suspended' and self.suspended_unit != 'auto'
                and ord(self.suspended_unit) - 65 >= self.n_units):
            raise ValueError(f"suspended_unit {self.suspended_unit} is not in the ring of "
                             f"{self.n_units} units")
        if self.ground_model not in ('equivalent_disc', 'bullet'):
            raise ValueError('ground_model: equivalent_disc or bullet')
        if self.magnet_orientation not in ('radial', 'axial'):
            raise ValueError('magnet_orientation: radial or axial')
        if self.magnet_model not in ('cylinders', 'dipoles'):
            raise ValueError('magnet_model: cylinders or dipoles')
        if self.magnet_model == 'cylinders' and self.magnet_orientation != 'axial':
            raise ValueError('The cylinder model needs an axial magnetisation')
        if self.radial_quadrature < 1 or self.angular_quadrature < 4:
            raise ValueError('Invalid magnetic quadrature')
        if self.magnetic_softening >= self.magnet_outer_diameter * math.sqrt(2 / 3):
            raise ValueError('Softening too large: the radial force can change sign at contact')
        for name in ("R", "H", "M", "active_rotor_mass", "free_rotor_mass", "dt", "duration",
                     "fps", "motor_resistance", "gear_ratio", "kt", "ke",
                     "regularisation_speed", "magnetic_softening",
                     "max_voltage", "max_current", "max_torque", "ground_width"):
            if not math.isfinite(getattr(self, name)) or getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive and finite")
        if not math.isfinite(self.layout_tolerance) or not 0 < self.layout_tolerance < 1:
            raise ValueError("layout_tolerance must be between 0 and 1 (relative)")
        if self.initial_centres:
            if len(self.initial_centres) != self.n_units:
                raise ValueError(f"initial_centres has {len(self.initial_centres)} points "
                                 f"for {self.n_units} units")
            for c in self.initial_centres:
                if (not isinstance(c, (list, tuple)) or len(c) != 2
                        or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in c)):
                    raise ValueError(f"initial_centres: each point is [x, y] in m, got {c!r}")
        centres, _ = unit_centres(self)  # raises if the given centres cannot be snapped
        if self.scene == 'table' and self.ground_enabled and (
                max(math.hypot(x, y) for x, y in centres) + self.R > self.ground_width / 2):
            raise ValueError("The ring does not fit on the ground: increase ground_width")
        if self.body_mass <= 0 or self.magnet_radius <= 0:
            raise ValueError("Impossible mass split or magnet geometry")
        if self.outer_free_wheel and (not 0 < self.wheel_thickness < self.H / 2
                                         or not 0 < self.wheel_mass < self.M):
            raise ValueError("Invalid free wheel mass or thickness")
        for mass, inertia, eccentricity in (
                (self.active_rotor_mass, self.active_rotor_inertia, self.active_rotor_eccentricity),
                (self.free_rotor_mass, self.free_rotor_inertia, self.free_rotor_eccentricity)):
            if eccentricity < 0 or inertia <= mass * eccentricity**2:
                raise ValueError("The inertia about the pivot must exceed mass * eccentricity²")
        if self.motor_mode not in ("speed", "voltage", "torque", "oscillator"):
            raise ValueError("motor_mode: speed, voltage, torque or oscillator")
        for name in ("feedback_gain", "armature_inertia", "sign_threshold"):
            if not math.isfinite(getattr(self, name)) or getattr(self, name) < 0:
                raise ValueError(f"{name} must be positive or zero")
        if not math.isfinite(self.damping_parameter) or self.damping_parameter < -1:
            raise ValueError("damping_parameter must be finite and >= -1 (paper)")
        if self.armature_inertia > 0 and (
                self.active_rotor_inertia - self.active_rotor_mass * self.active_rotor_eccentricity**2
                <= SHAFT_INERTIA
                or self.body_inertia_factor * self.body_mass * self.R**2 <= SHAFT_INERTIA):
            raise ValueError("The armature shafts need more z inertia in the shell and the rotor")
        if self.ground_torsion and self.solver != 'PSOR':
            # Measured (spec 008 review): with APGD the clutch barely holds; a
            # shell at twice the limit spins almost freely.
            raise ValueError("The ground torsion clutch needs the PSOR solver; for an APGD "
                             "comparison use ground_model='bullet' or no ground")
        if self.ground_torsion:
            # The ground torsion shaft (spec 008) is taken off the support body.
            wheel_support = self.outer_free_wheel and not self.motorised_wheel_at_bottom
            support_inertia = (0.5 * self.wheel_mass * self.R**2 if wheel_support else
                               self.body_inertia_factor * self.body_mass * self.R**2
                               - (SHAFT_INERTIA if self.armature_inertia > 0 else 0))
            if support_inertia <= SHAFT_INERTIA:
                raise ValueError("The ground torsion shaft needs more z inertia in the support body")
        for targets in (self.target_speeds, self.target_voltages, self.target_torques):
            if not all(math.isfinite(v) for v in targets):
                raise ValueError("Set points must be finite")
        # Only the tuple read by the current mode needs one value per unit;
        # extra values are ignored (2-unit inputs keep an unused C value).
        name = {"speed": "target_speeds", "voltage": "target_voltages",
                "torque": "target_torques", "oscillator": "target_voltages"}[self.motor_mode]
        if self.voltage_schedule:
            self.check_voltage_schedule()
        elif len(getattr(self, name)) < self.n_units:
            raise ValueError(f"{self.motor_mode} mode needs at least {self.n_units} "
                             f"{name}, got {len(getattr(self, name))}")
        for name in ("mu_shells", "mu_ground", "mu_floor", "gravity", "translation_damping",
                     "rotation_damping", "active_friction_torque",
                     "free_friction_torque", "free_viscosity", "initial_gap",
                     "startup_ramp", "moment_factor", "rolling_resistance",
                     "spinning_resistance", "mu_magnets", "magnet_recess",
                     "detachment_margin", "compliance_shells", "compliance_magnets",
                     "wheel_friction_torque", "wheel_viscosity"):
            if not math.isfinite(getattr(self, name)) or getattr(self, name) < 0:
                raise ValueError(f"{name} must be positive or zero")
        if not 0 <= self.restitution <= 1 or not 0 < self.gear_efficiency <= 1:
            raise ValueError("Restitution or gearbox efficiency out of range")
        if not 0 <= self.magnet_inner_diameter < self.magnet_outer_diameter:
            raise ValueError("Invalid magnet diameters")
        if self.rolling_resistance > 0 and self.spinning_resistance == 0:
            raise ValueError("Chrono recommends a non-zero spinning resistance with rolling resistance")

    def to_dict(self):
        return asdict(self)

    def check_voltage_schedule(self):
        """Spec 015: [t_s, [V_A, ...]] entries, from t = 0, strictly increasing, one V per unit."""
        if self.motor_mode not in ("voltage", "oscillator"):
            raise ValueError("voltage_schedule needs voltage or oscillator mode "
                             f"(it gives target voltages), not {self.motor_mode}")
        if not isinstance(self.voltage_schedule, (list, tuple)):
            raise ValueError("voltage_schedule: a list of [t_s, [V_A, ...]] entries, got "
                             f"{self.voltage_schedule!r}")
        previous = None
        for k, entry in enumerate(self.voltage_schedule):
            try:
                start, volts = entry
                volts = tuple(volts)
            except (TypeError, ValueError):
                raise ValueError(f"voltage_schedule entry {k}: expected [t_s, [V_A, ...]], "
                                 f"got {entry!r}") from None
            if not _is_number(start) or not math.isfinite(start):
                raise ValueError(f"voltage_schedule entry {k}: the time must be a finite number")
            if previous is None and start != 0:
                raise ValueError("voltage_schedule: the first entry is at t = 0")
            if previous is not None and start <= previous:
                raise ValueError(f"voltage_schedule entry {k}: times must be strictly increasing")
            if len(volts) != self.n_units or not all(_is_number(v) and math.isfinite(v)
                                                     for v in volts):
                raise ValueError(f"voltage_schedule entry {k}: {self.n_units} finite voltages "
                                 f"(one per unit), got {list(volts)!r}")
            previous = start

    def update_from_files(self, paths):
        """Apply JSON parameter files in order; a later file overrides an earlier one.

        Each file holds its values under "parameters" (or at the top level).
        Spec 009: `--params configs/prototype_hugo.json --params <scenario>.json`
        gives back a run made with the prototype dimensions.
        """
        known = self.to_dict()
        for path in paths:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            for key, value in data.get("parameters", data).items():
                if key not in known:
                    raise ValueError(f"Unknown parameter: {key}")
                setattr(self, key, value)
        return self

    def load_layout(self, path):
        """Spec 011 (--layout): unit centres from a JSON file {"centres": [[x, y], ...]}.

        Sets initial_centres and n_units; other keys (origin, source) are
        documentation and ignored.
        """
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or "centres" not in data:
            raise ValueError(f"{path}: a layout file holds {{\"centres\": [[x, y], ...]}}")
        if not isinstance(data["centres"], list) or len(data["centres"]) < 2:
            raise ValueError(f"{path}: \"centres\" must be a list of at least 2 [x, y] points")
        self.initial_centres = tuple(tuple(c) if isinstance(c, list) else c for c in data["centres"])
        self.n_units = len(self.initial_centres)
        return self
