import sys as _s
from granulobot.chrono_env import chrono, omega
from granulobot.parameters import Parameters
from granulobot.simulation.world import create_system
def spin(torque, n=1000, dt=1e-4, **kw):
    base = dict(n_units=2, magnetism_enabled=False, motors_enabled=False,
                armature_inertia=0, initial_gap=0.05, dt=dt); base.update(kw)
    p = Parameters(**base); p.check()
    sys, units, refs = create_system(p); u = units[0]
    for k in range(n):
        u.clear_forces(); u.body.AccumulateTorque(u.idx_body, chrono.ChVector3d(0,0,torque), False)
        sys.DoStepDynamics(dt)
    return omega(u.body), u.body.GetPos()
p = Parameters(); L = p.mu_ground*p.M*p.gravity*p.ground_friction_radius_factor*p.R
I = p.body_inertia_factor*p.body_mass*p.R**2
for solver, it in (('PSOR',1000),('APGD',1000),('APGD',5000)):
    w,_ = spin(2*L, solver=solver, solver_iterations=it)
    w2,_ = spin(0.5*L, solver=solver, solver_iterations=it)
    print(solver, it, "slip ratio", w/(L*0.1/I), "stick", w2)
