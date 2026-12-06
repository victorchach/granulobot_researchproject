import csv, json, math, sys
import numpy as np
R = 0.035
def load(path, tmax=20.0):
    rows = [r for r in csv.DictReader(open(path)) if float(r['t_s']) <= tmax + 1e-9]
    names = [c[:-4] for c in rows[0] if c.endswith('_x_m') and len(c) == 5]
    t = np.array([float(r['t_s']) for r in rows])
    col = lambda c: np.array([float(r[c]) for r in rows])
    return t, names, col
def metrics(path, tmax=20.0):
    t, N, col = load(path, tmax)
    n = len(N)
    X = np.array([col(f'{a}_x_m') for a in N]); Y = np.array([col(f'{a}_y_m') for a in N])
    W = np.array([col(f'{a}_body_omega_rad_s') for a in N]); Wr = np.array([col(f'{a}_active_rel_omega_rad_s') for a in N])
    m = t > 1.0
    out = {}
    out['mean_abs_body_omega'] = [round(float(np.abs(W[i][m]).mean()), 3) for i in range(n)]
    s = np.sign(Wr[:, t > 0.5])
    alt = np.all(s * np.roll(s, -1, axis=0) < 0, axis=0) if n % 2 == 0 else np.zeros(s.shape[1], bool)
    out['alternation'] = round(float(alt.mean()), 4)
    rs = Wr.sum(axis=0)[t > 0.5]
    out['rotor_sum_mean'] = round(float(rs.mean()), 4); out['rotor_sum_maxabs'] = round(float(np.abs(rs).max()), 3)
    cx, cy = X.mean(0), Y.mean(0)
    out['drift_end_mm'] = round(1e3*math.hypot(cx[-1]-cx[0], cy[-1]-cy[0]), 3)
    ax = np.polyfit(t[m], cx[m], 1)[0]; ay = np.polyfit(t[m], cy[m], 1)[0]
    out['drift_speed_um_s'] = round(1e6*math.hypot(ax, ay), 2)
    r = np.hypot(X - cx, Y - cy); i06 = np.argmin(abs(t - 0.6))
    ch = r[:, -1] - r[:, i06]; out['shape_spread_end_mm'] = round(1e3*float(ch.max()-ch.min()), 3)
    gaps = [np.hypot(X[(i+1)%n]-X[i], Y[(i+1)%n]-Y[i]) - 2*R for i in range(n)]
    out['max_neighbour_gap_mm'] = {N[i]+N[(i+1)%n]: round(1e3*float(g.max()), 2) for i, g in enumerate(gaps)}
    # slip at each neighbour contact, mean of |slip| over the last 5 s while touching
    vx = np.gradient(X, t, axis=1); vy = np.gradient(Y, t, axis=1)
    slips = {}
    for i in range(n):
        j = (i+1) % n
        dx, dy = X[j]-X[i], Y[j]-Y[i]; d = np.hypot(dx, dy); ux, uy = dx/d, dy/d
        # material point velocity at the midpoint: v + w x r
        rix, riy = dx/2, dy/2
        vix = vx[i] - W[i]*riy; viy = vy[i] + W[i]*rix
        vjx = vx[j] + W[j]*riy; vjy = vy[j] - W[j]*rix
        tang = (vix - vjx)*(-uy) + (viy - vjy)*ux
        sel = (t > tmax - 5) & (d - 2*R < 1e-4)
        slips[N[i]+N[j]] = round(1e3*float(np.abs(tang[sel]).mean()), 2) if sel.any() else None
    out['mean_abs_slip_last5s_mm_s'] = slips
    j = json.load(open(path[:-4] + '.json'))
    out['first_separation_s'] = {k: v['first_separation_s'] for k, v in j['summary']['attachment']['pairs'].items() if v['first_separation_s'] is not None}
    return out
pairs = [('liquid ring 6', 'runs/ring6/uniform_dt1e4_300s.csv', 'runs/spec007/liquid_20s.csv'),
         ('wrong sign', 'runs/tests/ring6_wrong_sign.csv', 'runs/spec007/ring6_wrong_sign.csv'),
         ('unequal', 'runs/tests/ring6_unequal.csv', 'runs/spec007/ring6_unequal.csv'),
         ('ring 5', 'runs/tests/ring5_alternating.csv', 'runs/spec007/ring5_alternating.csv')]
for label, old, new in pairs:
    print('=====', label)
    a, b = metrics(old), metrics(new)
    for k in a:
        print(f'  {k}:\n     before {a[k]}\n     after  {b[k]}')
