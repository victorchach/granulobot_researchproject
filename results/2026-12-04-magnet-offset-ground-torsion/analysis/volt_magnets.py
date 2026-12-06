import csv, math, sys
import numpy as np
for name in ["osc6_3v25", "osc6_2v", "liquid6"]:
    path = f"runs/spec007/final/{name}.csv"
    with open(path) as f:
        r = csv.reader(f); h = next(r); rows = [list(map(float, x)) for x in r]
    d = np.array(rows); c = {k: i for i, k in enumerate(h)}
    t = d[:, c["t_s"]]; m = t > 15
    U = d[m, c["A_voltage_V"]]; th = d[m, c["A_active_rel_angle_rad"]]; w = d[m, c["A_active_rel_omega_rad_s"]]
    s = d[m, c["A_bias_sign"]]; I = d[m, c["A_current_A"]]; T = d[m, c["A_motor_torque_Nm"]]
    k, eta0 = 0.229, 0.230
    print(f"== {name}")
    print(f" U min/max {U.min():.2f}/{U.max():.2f} V, |U|>=5.99 on {np.mean(abs(U)>=5.99)*100:.0f}% , |I|>=0.399 on {np.mean(abs(I)>=0.399)*100:.0f}%")
    if "osc" in name:
        bias = s * abs(U).max()  # placeholder
        damp = 0.9*eta0*w/k; spring = -1.0*th/k
        print(f" damping term 0.9*eta0*w/k max {abs(damp).max():.2f} V; spring term G*th/k max {abs(spring).max():.2f} V")
        raw_extra = damp + spring
        print(f" raw (without bias) range {raw_extra.min():.2f}..{raw_extra.max():.2f} V")
    # magnet position relative to midpoint of A and B centres, A active -> B free
    ax, ay = d[m, c["A_active_magnet_x_m"]], d[m, c["A_active_magnet_y_m"]]
    bx, by = d[m, c["B_free_magnet_x_m"]], d[m, c["B_free_magnet_y_m"]]
    Ax, Ay, Bx, By = d[m, c["A_x_m"]], d[m, c["A_y_m"]], d[m, c["B_x_m"]], d[m, c["B_y_m"]]
    # angle of active magnet about A's centre, relative to direction A->B
    ang = np.arctan2(ay-Ay, ax-Ax) - np.arctan2(By-Ay, Bx-Ax); ang = (ang+np.pi)%(2*np.pi)-np.pi
    gap = np.hypot(ax-bx, ay-by)
    mid = np.stack([(ax+bx)/2, (ay+by)/2], 1)
    print(f" A active magnet angle off the A-B line: {np.degrees(ang.min()):.1f}..{np.degrees(ang.max()):.1f} deg; magnet gap {gap.min()*1e3:.2f}..{gap.max()*1e3:.2f} mm; contact midpoint moves {np.ptp(mid[:,0])*1e3:.2f} x {np.ptp(mid[:,1])*1e3:.2f} mm")
    print(f" body angle A amplitude {np.ptp(d[m,c['A_body_angle_rad']])/2:.3f} rad, active abs angle amp {np.ptp(d[m,c['A_active_angle_rad']])/2:.3f} rad")
    if "osc" in name:
        print(f" corr(magnet angle, motor torque) = {np.corrcoef(ang, T)[0,1]:.3f}; corr with theta = {np.corrcoef(ang, th)[0,1]:.3f}; corr with omega = {np.corrcoef(ang, w)[0,1]:.3f}")
        # fraction of time near the 6 V limit, by phase: when is it saturated?
        sat = abs(U) >= 5.99
        print(f" |theta| when saturated: mean {abs(th[sat]).mean():.2f} rad, when not: {abs(th[~sat]).mean():.2f}")
        print(f" magnet radius from A centre {np.hypot(ax-Ax, ay-Ay).mean()*1e3:.1f} mm")
