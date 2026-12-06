from granulobot.chrono_env import chrono, omega
from granulobot.parameters import Parameters
from granulobot.simulation.world import create_system
p = Parameters(n_units=2, magnetism_enabled=False, motors_enabled=False, armature_inertia=0, initial_gap=0.05)
L = p.mu_ground*p.M*p.gravity*p.ground_friction_radius_factor*p.R
sys, units, refs = create_system(p); u = units[0]
for k in range(500):
    u.clear_forces(); u.body.AccumulateTorque(u.idx_body, chrono.ChVector3d(0,0,2*L), False); sys.DoStepDynamics(1e-4)
print("limit", L, "contact torque z", u.body.GetContactTorque().z, "clutch", getattr(u.ground_clutch,'GetReaction1',lambda:None)() if getattr(u,'ground_clutch',None) else None)
