import sys, math, time
sys.path.insert(0, '/Users/vchacher/Documents/GitHub/granulobot_researchproject/src')
import numpy as np
from granulobot.chrono_env import omega
from granulobot.model.motor import apply_motor
from granulobot.parameters import Parameters
from granulobot.simulation.world import create_system
def run(alpha, G, u, T=8.0, dt=1e-4, **kw):
    p = Parameters(n_units=2, motor_mode='oscillator', target_voltages=(u, u), feedback_gain=G,
                   damping_parameter=alpha, magnetism_enabled=False, ground_enabled=False, gravity=0,
                   max_torque=1.0, dt=dt, **kw)
    p.check()
    sys_, units, _ = create_system(p)
    for un in units: un.body.SetFixed(True)
    ts, th, U = [], [], []
    for k in range(round(T/dt)):
        t = sys_.GetChTime()
        for i, un in enumerate(units):
            un.clear_forces(); apply_motor(un, i, t, p)
        sys_.DoStepDynamics(dt)
        if k % 20 == 0:
            ts.append(sys_.GetChTime()); th.append(units[0].theta); U.append(units[0].voltage)
    ts, th = np.array(ts), np.array(th)
    m = ts > T/2
    x = th[m] - th[m].mean()
    f = np.fft.rfftfreq(len(x), ts[1]-ts[0]); a = np.abs(np.fft.rfft(x))
    w = 2*math.pi*f[1+np.argmax(a[1:])]
    print(f'alpha={alpha} G={G} u={u}: omega={w:.3f} rad/s, amplitude={(th[m].max()-th[m].min())/2:.3f} rad, mean={th[m].mean():.3f}, maxU={max(map(abs,U)):.2f}')
t0=time.time(); run(-0.5, 1.0, 1.0, startup_ramp=0); run(-1.0, 1.0, 1.0, startup_ramp=0); run(-0.9, 1.0, 1.0, startup_ramp=0); run(-0.9, 1.0, 3.25, startup_ramp=0); run(-0.9, 1.0, 3.25)
run(-0.5, 1.0, 1.0)
print('wall', time.time()-t0)

