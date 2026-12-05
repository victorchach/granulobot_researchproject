"""Scratch probe: does Chrono NSC spinning friction on the equivalent-disc
ground contact behave like a dt-independent Coulomb torque?

One shell (same mass, inertia, ground contact as the simulator) on the ground,
tipping blocked, with an external torque about z. Coulomb expectation:
- |T| < bound: omega stays 0;
- |T| > bound: domega/dt = (T - bound) / I;
- spin-down from omega0 with T = 0: decel = bound / I.
"""
import math
import sys

from granulobot.chrono_env import chrono
from granulobot.parameters import Parameters

p = Parameters()


class Support(chrono.CustomCollisionCallback):
    def __init__(self, body, ground, mat):
        super().__init__()
        self.body, self.ground, self.mat = body, ground, mat

    def OnCustomCollision(self, s):
        pos = self.body.GetPos()
        gap = pos.z - p.H / 2
        if gap > 2 * p.collision_envelope:
            return
        info = chrono.ChCollisionInfo()
        info.modelA = self.ground.GetCollisionModel()
        info.modelB = self.body.GetCollisionModel()
        info.vN = chrono.ChVector3d(0, 0, 1)
        info.vpA = chrono.ChVector3d(pos.x, pos.y, 0)
        info.vpB = chrono.ChVector3d(pos.x, pos.y, gap)
        info.distance = gap
        s.GetContactContainer().AddContact(info, self.mat, self.mat)


def run(dt, torque, omega0=0.0, duration=0.2, spin_factor=1.0, force_x=0.0, clutch=False):
    s = chrono.ChSystemNSC()
    s.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    s.SetSolverType(chrono.ChSolver.Type_PSOR)
    sol = s.GetSolver().AsIterative()
    sol.SetMaxIterations(p.solver_iterations)
    sol.SetTolerance(p.solver_tolerance)
    s.SetMaxPenetrationRecoverySpeed(p.contact_recovery_speed)
    s.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -p.gravity))
    chrono.ChCollisionModel.SetDefaultSuggestedEnvelope(p.collision_envelope)
    chrono.ChCollisionModel.SetDefaultSuggestedMargin(p.collision_margin)
    frame = chrono.ChBody(); frame.SetFixed(True); s.AddBody(frame)
    mat = chrono.ChContactMaterialNSC()
    ground = chrono.ChBodyEasyBox(1, 1, 0.05, 1000, False, True, mat)
    ground.SetPos(chrono.ChVector3d(0, 0, -0.025)); ground.SetFixed(True)
    ground.GetCollisionModel().SetFamilyMask(0)
    s.AddBody(ground)
    m = p.M
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, p.R, p.H, 1000, False, False, mat)
    body.SetMass(m)
    izz = p.body_inertia_factor * m * p.R**2
    body.SetInertiaXX(chrono.ChVector3d(izz, izz, izz))
    body.AddCollisionShape(chrono.ChCollisionShapeCylinder(mat, p.R, p.H),
                           chrono.ChFramed(chrono.ChVector3d(0, 0, 0), chrono.QuatFromAngleX(math.pi / 2)))
    body.EnableCollision(True)
    body.GetCollisionModel().SetFamily(1)
    body.GetCollisionModel().DisallowCollisionsWith(1)
    body.SetPos(chrono.ChVector3d(0, 0, p.H / 2))
    body.SetAngVelParent(chrono.ChVector3d(0, 0, omega0))
    s.AddBody(body)
    guide = chrono.ChLinkMateGeneric()
    guide.SetConstrainedCoords(False, False, False, True, True, False)
    guide.Initialize(body, frame, chrono.ChFramed(chrono.ChVector3d(0, 0, p.H / 2)))
    s.AddLink(guide)
    msup = chrono.ChContactMaterialNSC()
    msup.SetFriction(p.mu_ground)
    msup.SetRestitution(0)
    msup.SetSpinningFriction(spin_factor * p.mu_ground * p.ground_friction_radius_factor * p.R)
    keep = []
    if clutch:
        z = chrono.ChVector3d(0, 0, 1)
        sb = chrono.ChShaft(); sb.SetInertia(1e-6); s.Add(sb)
        bind = chrono.ChShaftBodyRotation(); bind.Initialize(sb, body, z); s.Add(bind)
        sg = chrono.ChShaft(); sg.SetInertia(1e-6); sg.SetFixed(True); s.Add(sg)
        cl = chrono.ChShaftsClutch(); cl.Initialize(sb, sg)
        lim = p.mu_ground * p.M * p.gravity * p.ground_friction_radius_factor * p.R
        cl.SetTorqueLimit(lim); cl.SetModulation(1.0); s.Add(cl)
        keep = [sb, bind, sg, cl]
    cb = Support(body, ground, msup)
    s.RegisterCustomCollisionCallback(cb)
    idx = body.AddAccumulator()
    n = int(round(duration / dt))
    out = []
    for k in range(n):
        body.EmptyAccumulator(idx)
        body.AccumulateTorque(idx, chrono.ChVector3d(0, 0, torque), False)
        body.AccumulateForce(idx, chrono.ChVector3d(force_x, 0, 0), body.GetPos(), False)
        s.DoStepDynamics(dt)
        rep = Rep()
        s.GetContactContainer().ReportAllContacts(rep)
        fz = sum(r[2] for r in rep.rows); tz = sum(r[5] for r in rep.rows)
        tx = sum(abs(r[3]) + abs(r[4]) for r in rep.rows)
        out.append((s.GetChTime(), body.GetAngVelParent().z, body.GetRot().GetCardanAnglesXYZ().z,
                    fz, tz, len(rep.rows), body.GetPos().z - p.H / 2, tx, body.GetPosDt().x))
    run.keep = keep
    return izz, out


class Rep(chrono.ReportContactCallback):
    def __init__(self):
        super().__init__()
        self.rows = []

    def OnReportContact(self, *args):
        try:
            pA, pB, plane, dist, eff, F, T = args[:7]
            # F, T are in the contact plane frame: x = normal, y/z tangential.
            self.rows.append((F.y, F.z, F.x, T.y, T.z, T.x, dist))
        except Exception as e:
            print('report error', e, len(args), [type(a) for a in args])
            raise
        return True


if __name__ == '__main__':
    bound = p.mu_ground * p.M * p.gravity * p.ground_friction_radius_factor * p.R
    print(f"expected bound {bound*1e3:.3f} mN.m")
    for dt in (1e-4, 5e-5, 2.5e-5):
        line = [f"dt={dt:.1e}"]
        for f in (0.5, 2.0):
            izz, out = run(dt, f * bound)
            t, w, a = out[-1]
            expect = max(0, f * bound - bound) / izz * t
            line.append(f"T={f}*b: w={w:.4f} (Coulomb {expect:.4f})")
        izz, out = run(dt, 0.0, omega0=5.0, duration=0.4)
        tstop = next((t for t, w, _ in out if w <= 1e-3), None)
        line.append(f"spin-down from 5 rad/s stops at {tstop} (Coulomb {izz*5/bound:.4f} s)")
        print(" | ".join(line), flush=True)
