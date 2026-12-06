import sys, math, time
sys.path.insert(0, '/Users/vchacher/Documents/GitHub/granulobot_researchproject/src')
import numpy as np
import granulobot.model.motor as motor
from granulobot.model.motor import apply_motor
from granulobot.parameters import Parameters
from granulobot.simulation.world import create_system
orig = motor.update_sign
def run(alpha, G, u, eps, T=8.0, dt=1e-4, **kw):
    motor.update_sign = lambda s, w, e: orig(s, w, eps)
    p = Parameters(n_units=2, motor_mode='oscillator', target_voltages=(u, u), feedback_gain=G,
                   damping_parameter=alpha, magnetism_enabled=False, ground_enabled=False, gravity=0,
                   max_torque=1.0, dt=dt, **kw)
    sys_, units, _ = create_system(p)
    for un in units: un.body.SetFixed(True)
    ts, th, U = [], [], []
    for k in range(round(T/dt)):
        t = sys_.GetChTime()
        for i, un in enumerate(units):
            un.clear_forces(); apply_motor(un, i, t, p)
        sys_.DoStepDynamics(dt)
        if k % 10 == 0:
            ts.append(sys_.GetChTime()); th.append(units[0].theta); U.append(units[0].voltage)
    ts, th, U = np.array(ts), np.array(th), np.array(U)
    m = ts > T/2
    x = th[m] - th[m].mean()
    up = np.where((x[:-1] < 0) & (x[1:] >= 0))[0]
    w = 2*math.pi*(len(up)-1)/(ts[m][up[-1]]-ts[m][up[0]]) if len(up) > 2 else float('nan')
    print(f'eps={eps} alpha={alpha} G={G} u={u} {kw}: omega={w:.3f} rad/s, amplitude={(th[m].max()-th[m].min())/2:.3f} rad, mean={th[m].mean():.3f}, max|U|={np.abs(U[m]).max():.2f}', flush=True)
for eps in (0.0, 1e-3):
    run(-0.5, 1.0, 1.0, eps)
    run(-0.5, 1.0, 1.0, eps, startup_ramp=0)
run(-1.0, 1.0, 1.0, 0.0)
run(-0.9, 1.0, 3.25, 0.0)
