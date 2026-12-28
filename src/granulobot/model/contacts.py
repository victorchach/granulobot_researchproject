"""Analytic contacts between units (rims, magnets), with the table and with the floor."""
from itertools import combinations
import math

from granulobot.chrono_env import chrono
from granulobot.model.unit import unit_pairs


class CircularContacts(chrono.CustomCollisionCallback):
    """Exact geometry of the side contact for cylinders parallel to Z.

    Only the detection changes: the normal and Coulomb constraints are still
    computed by Chrono NSC. Bullet still detects the table contacts of the
    'bullet' ground model. This model suits unit axes held parallel to Z, not
    tilted cylinders. `ground` is the support body: the table box, the floor
    body (floor scene, spec 014) or None.
    """
    def __init__(self, units, mat, p, ground=None):
        super().__init__()
        self.units, self.mat, self.p = units, mat, p
        self.ground = ground
        self.mat_support = chrono.ChContactMaterialNSC()
        self.mat_support.SetFriction(p.mu_ground)
        self.mat_support.SetRestitution(p.restitution)
        # No NSC spinning friction: the torsion is each unit's ground clutch
        # (spec 008), engaged below while the unit rests on the ground.
        self.mat_magnet = chrono.ChContactMaterialNSC()
        self.mat_magnet.SetFriction(p.mu_magnets)
        self.mat_magnet.SetRestitution(p.restitution)
        self.mat_magnet.SetCompliance(p.compliance_magnets)
        # Floor scene (spec 014, from 012): one compliant rim against a rigid
        # plane. Chrono's composite compliance is the sum of the two materials,
        # so each side gets half of compliance_shells.
        self.mat_floor = chrono.ChContactMaterialNSC()
        self.mat_floor.SetFriction(p.mu_floor)
        self.mat_floor.SetRestitution(p.restitution)
        self.mat_floor.SetCompliance(p.compliance_shells / 2)

    def OnCustomCollision(self, sys):
        p = self.p
        if p.scene == 'floor':
            for u in self.units:
                self.floor_contact(sys, u.body)
                if u.wheel is not None:
                    self.floor_contact(sys, u.wheel)
        if p.scene == 'table' and self.ground is not None and p.ground_model == 'equivalent_disc':
            for u in self.units:
                support = u.support(p)
                pos = support.GetPos()
                gap = pos.z - p.H / 2
                on_ground = (gap <= 2 * p.collision_envelope
                             and abs(pos.x) <= p.ground_width / 2 and abs(pos.y) <= p.ground_width / 2)
                if u.ground_clutch is not None:
                    u.ground_clutch.SetModulation(1.0 if on_ground else 0.0)
                if not on_ground:
                    continue
                info = chrono.ChCollisionInfo()
                info.modelA = self.ground.GetCollisionModel()
                info.modelB = support.GetCollisionModel()
                info.vN = chrono.ChVector3d(0, 0, 1)
                info.vpA = chrono.ChVector3d(pos.x, pos.y, 0)
                info.vpB = chrono.ChVector3d(pos.x, pos.y, gap)
                info.distance = gap
                sys.GetContactContainer().AddContact(info, self.mat_support, self.mat_support)
        for i, j in unit_pairs(self.units):
            self.rim_contact(sys, self.units[i].body, self.units[j].body,
                             False, p)
            if self.units[i].wheel is not None:
                self.rim_contact(sys, self.units[i].wheel, self.units[j].wheel,
                                 True, p)
        if p.magnet_contact and not p.ideal_link:
            self.magnet_contact(sys, p)

    def floor_contact(self, sys, rim):
        """Contact of one rim (shell or outer wheel, radius R) with the floor y = 0.

        The lowest point of the rim touches the infinite plane: normal +y,
        gap y - R; its arm gives the slip speed vx + R * omega_z.
        """
        pos = rim.GetPos()
        gap = pos.y - self.p.R
        if gap > 2 * self.p.collision_envelope:
            return
        info = chrono.ChCollisionInfo()
        info.modelA, info.modelB = self.ground.GetCollisionModel(), rim.GetCollisionModel()
        info.vN = chrono.ChVector3d(0, 1, 0)
        info.vpA = chrono.ChVector3d(pos.x, 0, pos.z)
        info.vpB = chrono.ChVector3d(pos.x, gap, pos.z)
        info.distance = gap
        info.eff_radius = self.p.R
        sys.GetContactContainer().AddContact(info, self.mat_floor, self.mat_floor)

    def rim_contact(self, sys, a, b, free, p):
        # Two independent rim planes, not a single cylinder.
        pa, pb = a.GetPos(), b.GetPos()
        dx, dy = pb.x - pa.x, pb.y - pa.y
        d = math.hypot(dx, dy)
        if d - 2 * p.R > 2 * p.collision_envelope or abs(pb.z - pa.z) >= (p.wheel_thickness if p.outer_free_wheel else p.H):
            return
        if d < 1e-12:
            raise RuntimeError("Centres coincide: invalid initial state or time step")
        nx, ny = dx / d, dy / d
        z = (pa.z + pb.z) / 2
        # Planar projection: same XY force and same Z torque; the tipping
        # moments are dropped, with the Rx/Ry degrees already blocked.
        info = chrono.ChCollisionInfo()
        info.modelA, info.modelB = a.GetCollisionModel(), b.GetCollisionModel()
        info.vN = chrono.ChVector3d(nx, ny, 0)
        info.vpA = chrono.ChVector3d(pa.x + p.R * nx, pa.y + p.R * ny, z)
        info.vpB = chrono.ChVector3d(pb.x - p.R * nx, pb.y - p.R * ny, z)
        info.distance = d - 2 * p.R
        info.eff_radius = p.R / 2
        sys.GetContactContainer().AddContact(info, self.mat, self.mat)

    def magnet_contact(self, sys, p):
        magnets = [(i, *u.magnet(active, p)) for i, u in enumerate(self.units)
                   for active in (True, False)]
        for ai, aj in combinations(magnets, 2):
            i, a, _, pa, _ = ai
            j, b, _, pb, _ = aj
            if i == j:
                continue  # Internal axial layout of the prototype still to specify.
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]
            d = math.hypot(dx, dy)
            if d - p.magnet_outer_diameter > 2 * p.collision_envelope or abs(pb[2] - pa[2]) >= p.magnet_thickness:
                continue
            if d < 1e-12:
                raise RuntimeError('Magnet centres coincide')
            nx, ny, radius = dx / d, dy / d, p.magnet_outer_diameter / 2
            z = (pa[2] + pb[2]) / 2
            info = chrono.ChCollisionInfo()
            info.modelA, info.modelB = a.GetCollisionModel(), b.GetCollisionModel()
            info.vN = chrono.ChVector3d(nx, ny, 0)
            info.vpA = chrono.ChVector3d(pa[0] + radius * nx, pa[1] + radius * ny, z)
            info.vpB = chrono.ChVector3d(pb[0] - radius * nx, pb[1] - radius * ny, z)
            info.distance = d - 2 * radius
            info.eff_radius = radius / 2
            sys.GetContactContainer().AddContact(info, self.mat_magnet, self.mat_magnet)
