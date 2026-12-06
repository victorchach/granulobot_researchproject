from granulobot.chrono_env import chrono, omega
from granulobot.parameters import Parameters
from granulobot.simulation.world import create_system

def spin(torque, n=1000, dt=1e-4, **kw):
    base = dict(n_units=2, magnetism_enabled=False, motors_enabled=False,
                armature_inertia=0, initial_gap=0.05, dt=dt)
    base.update(kw)
    p = Parameters(**base); p.check()
    sys, units, refs = create_system(p)
    u = units[0]
    sup = u.support(p)
    idx = u.idx_wheel if sup is u.wheel else u.idx_body
    ws = []
    for k in range(n):
        u.clear_forces()
        sup.AccumulateTorque(idx, chrono.ChVector3d(0, 0, torque), False)
        sys.DoStepDynamics(dt)
        ws.append(omega(sup))
    return p, u, ws, sys

p = Parameters(); L = p.ground_torsion_limit
I = p.body_inertia_factor*p.body_mass*p.R**2
_, u, ws, sys = spin(-2*L)
print("neg slip ratio", ws[-1] / (-L*0.1/I))
_, u, ws, sys = spin(0.5*L, n=1, ground_width=0.05)
print("off-ground first step omega", ws[0], "expected", 0.5*L*1e-4/I, "mod", u.ground_clutch.GetModulation())
p2, u, ws, sys = spin(2*L, motorised_wheel_at_bottom=False)
Iw = 0.5*p2.wheel_mass*p2.R**2
print("wheel support slip ratio", ws[-1]/(L*0.1/Iw), "body omega", omega(u.body))
_, u, ws, sys = spin(0.5*L, motorised_wheel_at_bottom=False)
print("wheel support stick", ws[-1], "body", omega(u.body))
_, u, ws, sys = spin(2*L, solver='APGD')
print("APGD slip ratio", ws[-1]/(L*0.1/I))
_, u, ws, sys = spin(0.5*L, solver='APGD')
print("APGD stick", ws[-1])
