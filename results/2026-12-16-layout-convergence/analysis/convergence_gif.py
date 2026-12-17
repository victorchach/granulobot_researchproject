"""Accelerated GIF of a 6-unit ring run: top view and signed interior angles.

Usage, from the repo root (needs the run's CSV and JSON):
    python results/2026-12-16-layout-convergence/analysis/convergence_gif.py \
        runs/spec011/converge_squashed 20 converge_squashed_x20.gif "Title"
RUN is the output path without extension, SPEEDUP the playback factor
(20 fps, one frame every SPEEDUP/20 s of simulated time, last frame held 1 s).
Red dots: active magnets; grey dots: free magnets; black stroke: shell
orientation; dashed circles: the ring at t = 0; thin dashed lines: the
triangles A-C-E (blue, +V units) and B-D-F (orange). Interior angles as defined in
results/README.md ("Signed interior angle").
"""
import csv, json, math, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle
run, speed, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
title = sys.argv[4] if len(sys.argv) > 4 else ''
rows = list(csv.DictReader(open(run + '.csv')))
p = json.load(open(run + '.json'))['parameters']
R = p['R']; rm = R - p['magnet_outer_diameter'] / 2 - p['magnet_recess']
N = 'ABCDEF'
t = [float(r['t_s']) for r in rows]
P = [[(float(r[n+'_x_m'])*1e3, float(r[n+'_y_m'])*1e3) for n in N] for r in rows]
def angles(Q):
    """Signed interior angles (deg) of a counterclockwise ring; above 180 = concave corner."""
    out = []
    for i in range(6):
        a, b, c = Q[i-1], Q[i], Q[(i+1) % 6]
        h1 = math.atan2(b[1]-a[1], b[0]-a[0]); h2 = math.atan2(c[1]-b[1], c[0]-b[0])
        out.append(180 - math.degrees((h2 - h1 + math.pi) % (2*math.pi) - math.pi))
    return out
A = [angles(Q) for Q in P]
fps = 20
step = speed / fps                       # simulated seconds per frame
idx = []
k = 0
for f in range(int(t[-1] / step) + 1):
    while k < len(t) - 1 and t[k] < f * step: k += 1
    idx.append(k)
idx += [idx[-1]] * fps                   # hold the last frame 1 s
ink, muted, grid = '#1f2328', '#6e7781', '#d0d7de'
blue, orange = '#2a6fdb', '#e07b39'
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10, 4.6), gridspec_kw={'width_ratios': [1, 1.15]})
xs = [x for Q in P for x, _ in Q]; ys = [y for Q in P for _, y in Q]
m = R * 1e3 + 4
ax.set_xlim(min(xs)-m, max(xs)+m); ax.set_ylim(min(ys)-m, max(ys)+m); ax.set_aspect('equal')
ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)')
start = [Circle(c, R*1e3, fill=False, ec=grid, lw=1.2, ls='--') for c in P[0]]
for c in start: ax.add_patch(c)
shells = [Circle(c, R*1e3, fill=True, fc=(blue if i % 2 == 0 else orange), alpha=0.18,
                 ec=(blue if i % 2 == 0 else orange), lw=2) for i, c in enumerate(P[0])]
for c in shells: ax.add_patch(c)
ring, = ax.plot([], [], color=muted, lw=1)
tri_ace, = ax.plot([], [], color=blue, lw=0.9, ls='--')
tri_bdf, = ax.plot([], [], color=orange, lw=0.9, ls='--')
marks = [ax.plot([], [], color=ink, lw=1.5)[0] for _ in N]          # shell orientation
mag_a = [ax.plot([], [], 'o', color='#c62828', ms=5)[0] for _ in N]  # active magnet
mag_f = [ax.plot([], [], 'o', color='#37474f', ms=5)[0] for _ in N]  # free magnet
labels = [ax.text(0, 0, n, ha='center', va='center', fontsize=10, weight='bold', color=ink) for n in N]
clock = ax.text(0.02, 0.97, '', transform=ax.transAxes, va='top', color=ink, fontsize=10)
ax.set_title(title, loc='left', color=ink, fontsize=10)
ax2.axhline(120, color=muted, lw=1, ls='--'); ax2.text(0.3, 121.2, 'regular hexagon 120°', color=muted, fontsize=8.5)
lo, hi = min(min(a) for a in A), max(max(a) for a in A)
ax2.set_xlim(0, t[-1]); ax2.set_ylim(min(lo, 118) - 3, max(hi, 122) + 3)
ax2.set_xlabel('t (s)'); ax2.set_ylabel('interior angle (°)'); ax2.grid(color=grid, lw=0.6)
ax2.set_title('Shape of the ring', loc='left', color=ink, fontsize=10)
cols = [blue, orange, blue, orange, blue, orange]
lines = [ax2.plot([], [], color=cols[i], lw=1.8)[0] for i in range(6)]
for c, lab in ((blue, 'A, C, E (+V)'), (orange, 'B, D, F (-V)')):
    ax2.plot([], [], color=c, lw=1.8, label=f'corners {lab}')
ax2.legend(loc='upper right', frameon=False, fontsize=8.5)
for a in (ax, ax2):
    for s in ('top', 'right'): a.spines[s].set_visible(False)
    a.tick_params(colors=muted)
fig.tight_layout()
def update(f):
    k = idx[f]; r = rows[k]; Q = P[k]
    for i, n in enumerate(N):
        x, y = Q[i]
        shells[i].center = (x, y)
        b = float(r[n+'_body_angle_rad'])
        marks[i].set_data([x, x + 0.8*R*1e3*math.cos(b)], [y, y + 0.8*R*1e3*math.sin(b)])
        for mk, key in ((mag_a[i], '_active_angle_rad'), (mag_f[i], '_free_angle_rad')):
            th = float(r[n+key]); mk.set_data([x + rm*1e3*math.cos(th)], [y + rm*1e3*math.sin(th)])
        labels[i].set_position((x - 0.45*R*1e3*math.cos(b), y - 0.45*R*1e3*math.sin(b)))
        lines[i].set_data(t[:k+1], [a[i] for a in A[:k+1]])
    ring.set_data([x for x, _ in Q + Q[:1]], [y for _, y in Q + Q[:1]])
    for line, ids in ((tri_ace, (0, 2, 4, 0)), (tri_bdf, (1, 3, 5, 1))):
        line.set_data([Q[i][0] for i in ids], [Q[i][1] for i in ids])
    clock.set_text(f't = {t[k]:5.2f} s   (×{speed:g})')
    return []
anim = FuncAnimation(fig, update, frames=len(idx), interval=1000/fps)
anim.save(out, writer=PillowWriter(fps=fps), dpi=80)
print(out, len(idx), 'frames')
