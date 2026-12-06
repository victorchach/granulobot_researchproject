"""Figures for the two kept results of 2026-12-02 (scratch script, not in the repo)."""
import csv, math, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path('/Users/vchacher/Documents/GitHub/granulobot_researchproject')
OUT_A = Path(sys.argv[1]); OUT_B = Path(sys.argv[2])
BLUE, ORANGE, AQUA = '#2a78d6', '#eb6834', '#1baf7a'
INK, MUTED, GRID = '#1f1f1e', '#6b6a63', '#e4e3df'
R = 0.035
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.grid': True,
                     'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.spines.top': False,
                     'axes.spines.right': False, 'lines.linewidth': 1.6, 'legend.frameon': False})

def load(path):
    rows = list(csv.DictReader(open(path)))
    names = [c[:-4] for c in rows[0] if c.endswith('_x_m') and len(c) == 5]
    t = np.array([float(r['t_s']) for r in rows])
    col = lambda c: np.array([float(r[c]) for r in rows])
    X = np.array([col(f'{n}_x_m') for n in names]); Y = np.array([col(f'{n}_y_m') for n in names])
    return t, names, col, X, Y

def drift_and_shape(path):
    t, names, col, X, Y = load(path)
    cx, cy = X.mean(0), Y.mean(0)
    drift = np.hypot(cx - cx[0], cy - cy[0])
    r = np.hypot(X - cx, Y - cy); i = np.argmin(abs(t - 0.6))
    ch = r - r[:, [i]]
    return t, drift, ch.max(0) - ch.min(0)

def max_gap(path):
    t, names, col, X, Y = load(path); n = len(names)
    g = np.array([np.hypot(X[(i+1) % n] - X[i], Y[(i+1) % n] - Y[i]) - 2 * R for i in range(n)])
    return t, g.max(0)

# ---------- A: armature reruns, before vs after ----------
before = {'liquid': ROOT/'runs/ring6/uniform_dt1e4_300s.csv', 'wrong': ROOT/'runs/tests/ring6_wrong_sign.csv',
          'unequal': ROOT/'runs/tests/ring6_unequal.csv', 'ring5': ROOT/'runs/tests/ring5_alternating.csv'}
after = {'liquid': ROOT/'runs/spec007/final/liquid6.csv', 'wrong': ROOT/'runs/spec007/final/ring6_wrong_sign.csv',
         'unequal': ROOT/'runs/spec007/final/ring6_unequal.csv', 'ring5': ROOT/'runs/spec007/final/ring5_alternating.csv'}
fig, ax = plt.subplots(2, 3, figsize=(11, 6.2), constrained_layout=True)
cut = lambda t, *ys: [y[t <= 20] for y in ys]
for label, path, color, ls in (('before (no armature)', before['liquid'], BLUE, '-'),
                              ('after (armature)', after['liquid'], ORANGE, '--')):
    t, d, s = drift_and_shape(path); m = t <= 20
    ax[0, 0].plot(t[m], 1e3 * d[m], color=color, ls=ls, label=label)
    ax[0, 1].plot(t[m], 1e3 * s[m], color=color, ls=ls, label=label)
    tt, _, col, _, _ = load(path); mm = tt <= 20
    w = np.abs(col('A_body_omega_rad_s')); k = 40  # 0.2 s moving average at 200 Hz
    ws = np.convolve(w, np.ones(k) / k, mode='same')
    ax[0, 2].plot(tt[mm][k:-k], ws[mm][k:-k], color=color, ls=ls, label=label)
ax[0, 0].set(title='Liquid ring of 6: centroid drift', xlabel='t (s)', ylabel='drift (mm)')
ax[0, 1].set(title='Liquid ring of 6: shape spread', xlabel='t (s)', ylabel='spread (mm)')
ax[0, 2].set(title='Liquid ring: |body speed| of A, 0.2 s mean', xlabel='t (s)', ylabel='rad/s', ylim=(2.8, 3.2))
for k, (key, title) in enumerate((('wrong', 'Wrong signs: largest neighbour gap'),
                                   ('unequal', 'Unequal motors: largest neighbour gap'),
                                   ('ring5', 'Ring of 5: largest neighbour gap'))):
    for label, path, color, ls in (('before (no armature)', before[key], BLUE, '-'),
                                  ('after (armature)', after[key], ORANGE, '--')):
        t, g = max_gap(path)
        ax[1, k].plot(t, 1e3 * g, color=color, ls=ls, label=label)
    ax[1, k].set(title=title, xlabel='t (s)', ylabel='gap (mm)')
ax[0, 0].legend(loc='upper left')
fig.suptitle('Kept runs at dt = 1e-4 s, before and after the motor armature inertia (spec 007)', color=INK)
fig.savefig(OUT_A / 'comparison.png', dpi=150)

# ---------- B: self-oscillating rings ----------
runs = [('6 units, 3.25 V', 'osc6_3v25'), ('6 units, 2 V', 'osc6_2v'), ('10 units, 2 V', 'osc10_2v'), ('12 units, 2 V', 'osc12_2v')]
F = ROOT / 'runs/spec007/final'
# B1: theta of two neighbours, like paper fig. 6B
t, names, col, _, _ = load(F / 'osc10_2v.csv')
fig, ax = plt.subplots(figsize=(9, 3.2), constrained_layout=True)
ax.plot(t, col('A_active_rel_angle_rad'), color=BLUE, label='A')
ax.plot(t, col('B_active_rel_angle_rad'), color=ORANGE, ls='--', label='B (neighbour)')
ax.set(xlabel='t (s)', ylabel='θ (rad)', xlim=(0, 20))
ax.legend(loc='lower right', bbox_to_anchor=(1.0, 1.0), ncol=2)
ax.set_title('Ring of 10 at 2 V: rotor angles of two neighbours (compare paper fig. 6B)', loc='left')
fig.savefig(OUT_B / 'theta_neighbours.png', dpi=150)
# B2: phase portraits in the steady regime, like fig. 6C
fig, axs = plt.subplots(1, 4, figsize=(12, 3.4), sharex=True, sharey=True, constrained_layout=True)
for a, (label, name) in zip(axs, runs):
    t, names, col, _, _ = load(F / f'{name}.csv'); m = t > 15
    for n in names:
        a.plot(col(f'{n}_active_rel_angle_rad')[m], col(f'{n}_active_rel_omega_rad_s')[m], color=BLUE, lw=0.6, alpha=0.6)
    a.set(title=label, xlabel='θ (rad)')
axs[0].set_ylabel('dθ/dt (rad/s)')
fig.suptitle('Limit cycles of every unit, 15 to 20 s (compare paper fig. 6C: about ±1.2 rad, ±6 rad/s at 2 V)', color=INK)
fig.savefig(OUT_B / 'phase_portraits.png', dpi=150)
# B3: shape spread against N
fig, ax = plt.subplots(figsize=(6.5, 3.4), constrained_layout=True)
for (label, name), color, ls in zip(runs[1:], (BLUE, ORANGE, AQUA), ('-', '--', ':')):
    t, d, s = drift_and_shape(F / f'{name}.csv')
    ax.plot(t, 1e3 * s, color=color, ls=ls, label=label)
ax.set(xlabel='t (s)', ylabel='shape spread (mm)', title='Self-oscillating rings at 2 V: shape spread')
ax.legend(loc='upper left')
fig.savefig(OUT_B / 'shape_spread.png', dpi=150)

# ---------- frames from the GIFs ----------
def frames(gif, times, out, title):
    im = Image.open(gif); fps = 25; tiles = []
    for tt in times:
        im.seek(min(int(round(tt * fps)), im.n_frames - 1)); tiles.append(im.convert('RGB').copy())
    w, h = tiles[0].size
    fig, axs = plt.subplots(1, len(tiles), figsize=(2.2 * len(tiles), 2.2 * h / w + 0.5), constrained_layout=True)
    for a, tile, tt in zip(axs, tiles, times):
        a.imshow(tile); a.set_axis_off(); a.set_title(f't = {tt:g} s', fontsize=8, color=INK)
    fig.suptitle(title, color=INK, fontsize=9)
    fig.savefig(out, dpi=150); plt.close(fig)
for key, name in (('wrong', 'ring6_wrong_sign'), ('unequal', 'ring6_unequal'), ('ring5', 'ring5_alternating'), ('liquid', 'liquid6')):
    frames(F / f'{name}.gif', (0.4, 1, 2, 5, 10, 20), OUT_A / f'{name}_frames.png', f'{name}, with the armature inertia')
# one period of the 2 V ring of 6 (about 0.97 s), from t = 18 s
frames(F / 'osc6_2v.gif', (18.0, 18.24, 18.48, 18.72, 18.96), OUT_B / 'osc6_2v_frames.png', 'Ring of 6 at 2 V: one oscillation period (about 0.97 s)')
print('done')
