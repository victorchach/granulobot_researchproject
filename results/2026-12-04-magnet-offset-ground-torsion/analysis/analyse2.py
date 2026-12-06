import csv, numpy as np
for label, path in [("ref", "runs/spec007/final/osc6_3v25.csv"), ("no_ground", "runs/offset/no_ground.csv"), ("dt5e-5", "runs/offset/dt5e-5.csv"), ("dt2.5e-5", "runs/offset/dt2.csv"), ("mu0.05", "runs/offset/mu_ground_005.csv"), ("mu0.2", "runs/offset/mu_ground_020.csv")]:
    with open(path) as f:
        r = csv.reader(f); h = next(r); d = np.array([list(map(float, x)) for x in r])
    c = {k: i for i, k in enumerate(h)}; t = d[:, c["t_s"]]; m = (t > 2) & (t <= 4); g = lambda k: d[m, c[k]]
    ang = np.degrees((np.arctan2(g("A_active_magnet_y_m")-g("A_y_m"), g("A_active_magnet_x_m")-g("A_x_m"))
           - np.arctan2(g("B_y_m")-g("A_y_m"), g("B_x_m")-g("A_x_m")) + np.pi) % (2*np.pi) - np.pi)
    w = g("A_active_rel_omega_rad_s"); wb = g("A_body_omega_rad_s")
    X = np.stack([w, np.tanh(w/0.05), np.ones_like(w)], 1); coef, *_ = np.linalg.lstsq(X, ang, rcond=None)
    tz = g("A_contact_body_torque_z_Nm")
    Xt = np.stack([wb, np.tanh(wb/0.05), np.ones_like(wb)], 1); ct, *_ = np.linalg.lstsq(Xt, tz, rcond=None)
    print(f"{label:10s} offset = {coef[0]:.3f}*w + {coef[1]:+.3f}*sgn(w)  | body contact torque_z: {ct[0]*1e3:+.3f} mN.m per rad/s + {ct[1]*1e3:+.3f} mN.m*sgn ; range {tz.min()*1e3:.1f}..{tz.max()*1e3:.1f} mN.m")
