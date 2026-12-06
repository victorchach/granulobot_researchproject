import csv, numpy as np
for name in ["osc6_3v25", "osc6_2v", "liquid6"]:
    with open(f"runs/spec007/final/{name}.csv") as f:
        r = csv.reader(f); h = next(r); d = np.array([list(map(float, x)) for x in r])
    c = {k: i for i, k in enumerate(h)}; m = d[:, c["t_s"]] > 15
    g = lambda k: d[m, c[k]]
    ang = np.degrees((np.arctan2(g("A_active_magnet_y_m")-g("A_y_m"), g("A_active_magnet_x_m")-g("A_x_m"))
           - np.arctan2(g("B_y_m")-g("A_y_m"), g("B_x_m")-g("A_x_m")) + np.pi) % (2*np.pi) - np.pi)
    w = g("A_active_rel_omega_rad_s"); sat = abs(g("A_voltage_V")) >= 5.99
    def fit(sel):
        a, b = np.polyfit(w[sel], ang[sel], 1); res = ang[sel] - (a*w[sel]+b); return a, b, res.std()
    a, b, s = fit(np.ones_like(w, bool))
    print(f"{name}: all  slope {a:.3f} deg per rad/s, offset {b:.3f}, resid {s:.3f} deg")
    if sat.any() and (~sat).any():
        for lab, sel in (("sat", sat), ("unsat", ~sat)):
            a, b, s = fit(sel); print(f"   {lab:5s} slope {a:.3f}, offset {b:.3f}, resid {s:.3f}, |w| range {abs(w[sel]).min():.1f}-{abs(w[sel]).max():.1f}")
    else:
        print(f"   mean angle {ang.mean():.3f} deg at w {w.mean():.2f} rad/s -> ratio {ang.mean()/w.mean():.3f}")
