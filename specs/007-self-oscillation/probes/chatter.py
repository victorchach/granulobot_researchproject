import sys
sys.path.insert(0, '/Users/vchacher/Documents/GitHub/granulobot_researchproject/src')
from granulobot.chrono_env import omega
from granulobot.model.motor import apply_motor
from granulobot.model.magnets import apply_magnetism
from granulobot.parameters import Parameters
from granulobot.simulation.world import create_system
for J in (0.0, 1e-7):
    p = Parameters(n_units=6, target_voltages=(3.25,-3.25)*3, dt=1e-4, armature_inertia=J)
    s, units, _ = create_system(p)
    out = []
    for k in range(10000):
        t = s.GetChTime()
        for i, u in enumerate(units):
            u.clear_forces(); apply_motor(u, i, t, p)
        apply_magnetism(units, p)
        s.DoStepDynamics(p.dt)
        if k >= 9990: out.append((round(units[0].motor_torque, 4), round(omega(units[0].active)-omega(units[0].body), 3)))
    print('J =', J, out)
