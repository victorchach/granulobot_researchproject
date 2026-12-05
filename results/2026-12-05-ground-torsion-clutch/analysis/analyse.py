import csv, sys, json
import numpy as np
import sys as _s
runs = {"ref entry 9 (dt 1e-4)": "runs/spec007/final/osc6_3v25.csv",
        "entry 9 dt 5e-5": "runs/offset/dt5e-5.csv",
        "entry 9 dt 2.5e-5": "runs/offset/dt2.csv",
        "clutch dt 1e-4": "runs/spec008/osc6_dt1e-4.csv",
        "clutch dt 5e-5": "runs/spec008/osc6_dt5e-5.csv",
        "clutch dt 2.5e-5": "runs/spec008/osc6_dt25e-5.csv"}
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
