import csv, sys, json
import numpy as np
runs = {"0 reference (20 s run, 2-4 s)": "runs/spec007/final/osc6_3v25.csv",
        "1 free bearing off": "runs/offset/free_bearing_off.csv",
        "2 wheel bearing off": "runs/offset/wheel_bearing_off.csv",
        "3 no ground": "runs/offset/no_ground.csv",
        "4 dt 5e-5": "runs/offset/dt5e-5.csv",
        "5 dt 2.5e-5": "runs/offset/dt2.csv",
        "6 mu_ground 0.05": "runs/offset/mu_ground_005.csv",
        "7 mu_ground 0.2": "runs/offset/mu_ground_020.csv"}
pairs = [("A", "B"), ("C", "D"), ("E", "F")]
for label, path in runs.items():
    try:
        with open(path) as f:
            r = csv.reader(f); h = next(r); d = np.array([list(map(float, x)) for x in r])
    except FileNotFoundError:
        print(label, "missing"); continue
    c = {k: i for i, k in enumerate(h)}; t = d[:, c["t_s"]]; m = (t > 2) & (t <= 4)
    g = lambda k: d[m, c[k]]
    slopes, icpts, resid = [], [], []
    for a, b in pairs:
        ang = np.degrees((np.arctan2(g(f"{a}_active_magnet_y_m")-g(f"{a}_y_m"), g(f"{a}_active_magnet_x_m")-g(f"{a}_x_m"))
               - np.arctan2(g(f"{b}_y_m")-g(f"{a}_y_m"), g(f"{b}_x_m")-g(f"{a}_x_m")) + np.pi) % (2*np.pi) - np.pi)
        w = g(f"{a}_active_rel_omega_rad_s")
        s, i = np.polyfit(w, ang, 1); slopes.append(s); icpts.append(i); resid.append((ang - s*w - i).std())
    th = g("A_active_rel_angle_rad"); w = g("A_active_rel_omega_rad_s")
    # frequency from zero crossings of theta - mean
    x = th - th.mean(); zc = np.where(np.diff(np.sign(x)) > 0)[0]
    freq = (len(zc)-1)/(t[m][zc[-1]]-t[m][zc[0]]) if len(zc) > 1 else float("nan")
    rot = g("A_active_angle_rad"); sat = np.mean(abs(g("A_voltage_V")) >= 5.99)*100
    sA, sB = g("A_bias_sign"), g("B_bias_sign"); anti = np.mean(sA != sB)*100
    gap = np.hypot(g("A_active_magnet_x_m")-g("B_free_magnet_x_m"), g("A_active_magnet_y_m")-g("B_free_magnet_y_m"))*1e3
    print(f"{label:32s} slope {np.mean(slopes):.3f} deg/(rad/s) [{min(slopes):.3f}..{max(slopes):.3f}]  at w=0 {np.mean(icpts):+.3f} deg  resid {np.mean(resid):.3f}"
          f" | theta amp {np.ptp(th)/2:.3f} rad, |w|max {abs(w).max():.2f}, f {freq:.2f} Hz, sat {sat:.0f}%, antiphase {anti:.1f}%, rotor A lab amp {np.ptp(rot)/2:.4f} rad, magnet gap {gap.max():.2f} mm")
