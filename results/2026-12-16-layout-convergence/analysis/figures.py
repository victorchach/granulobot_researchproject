"""Convergence figure and numbers for 6-unit rings started from a given layout.

Usage, from the repo root (needs each run's CSV, kept local in runs/):
    python results/2026-12-16-layout-convergence/analysis/figures.py OUT.png RUN [RUN ...]
RUN is the output path without extension (runs/spec011/converge_squashed).
Top row, one panel per run: the outline at four instants, in the centroid
frame, with the final triangles A-C-E (blue) and B-D-F (orange) dashed.
Bottom row, on a log scale against time: the distance to the regular hexagon
(left) and to the two-triangle shapes (right, floored at 0.01 deg), with the
relaxation time fitted on the latter over FIT. Prints the numbers of each
run. Measures as defined in results/README.md.
"""
import csv
import math
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

N = 'ABCDEF'
FIT = (5.0, 60.0)  # s, window of the exponential fit of the two-triangle distance


def load(run):
    with open(run + '.csv', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    t = np.array([float(r['t_s']) for r in rows])
    P = np.array([[(float(r[n + '_x_m']), float(r[n + '_y_m'])) for n in N] for r in rows])
    w = np.array([[float(r[n + '_active_rel_omega_rad_s']) for n in N] for r in rows])
    return t, P, w


def signed_angles(P):
    """Signed interior angles (deg) at every sample; above 180 = concave corner."""
    prev, nxt = np.roll(P, 1, axis=1), np.roll(P, -1, axis=1)
    h1 = np.arctan2(P[..., 1] - prev[..., 1], P[..., 0] - prev[..., 0])
    h2 = np.arctan2(nxt[..., 1] - P[..., 1], nxt[..., 0] - P[..., 0])
    turn = (h2 - h1 + math.pi) % (2 * math.pi) - math.pi
    return 180 - np.degrees(turn)


def report(run, t, P, w):
    A = signed_angles(P)
    dev = np.abs(A - 120).max(axis=1)
    tri = np.abs(A + np.roll(A, -1, axis=1) - 240).max(axis=1)
    C = P.mean(axis=1)
    late = t > 0.5
    m = (t >= FIT[0]) & (t <= (FIT[1] or t[-1]))
    # No relaxation time for a run that starts on a two-triangle shape.
    tau = -1 / np.polyfit(t[m], np.log(tri[m]), 1)[0] if tri[0] > 1 else None
    alt = np.all(np.sign(w[late]) * np.array([1, -1, 1, -1, 1, -1]) * np.sign(w[late][:, :1]) > 0, axis=1)
    nd = np.linalg.norm(P - np.roll(P, -1, axis=1), axis=2)[late]
    print(f'{run}: {t[-1]:.0f} s')
    print('  angles at 0 s  ', np.round(A[0], 1), ' at end', np.round(A[-1], 1))
    for name, d in (('regular hexagon', dev), ('two-triangle shapes', tri)):
        print(f'  distance to the {name}: {d[0]:.2f} deg at 0 s, {d[-1]:.2f} deg at the end')
        for th in (20, 10, 5, 2, 1):
            below = np.nonzero(d < th)[0]
            print(f'    first below {th:>2} deg: ' + (f'{t[below[0]]:.1f} s' if below.size else 'never'))
    for name, ids in (('A-C-E', [0, 2, 4]), ('B-D-F', [1, 3, 5])):
        Q = P[:, ids]
        sides = np.linalg.norm(Q - np.roll(Q, -1, axis=1), axis=2) * 1e3
        print(f'  triangle {name}: mean side {sides[0].mean():.1f} -> {sides[-1].mean():.1f} mm, '
              f'spread {np.ptp(sides[0]):.2f} -> {np.ptp(sides[-1]):.2f} mm')
    print(f'  relaxation time (fit {FIT[0]:.0f} s to {FIT[1] or t[-1]:.0f} s): '
          + (f'{tau:.1f} s' if tau else 'n/a (starts on a two-triangle shape)'))
    print(f'  drift: max {np.linalg.norm(C - C[0], axis=1).max() * 1e3:.2f} mm')
    print(f'  alternation: {alt.mean():.4f} of {late.sum()} samples')
    print(f'  neighbour distance after the ramp: {nd.min() * 1e3:.3f} to {nd.max() * 1e3:.3f} mm')
    return A, dev, tri, tau


def main(out, runs):
    data = [(run,) + load(run) for run in runs]
    n = len(runs)
    fig = plt.figure(figsize=(4.4 * max(n, 2), 8.6))
    grid_spec = fig.add_gridspec(2, 2 * n)
    shape_axes = [fig.add_subplot(grid_spec[0, 2 * k:2 * k + 2]) for k in range(n)]
    ax_reg = fig.add_subplot(grid_spec[1, :n])
    ax_tri = fig.add_subplot(grid_spec[1, n:])
    ink, muted, grid = '#1f2328', '#6e7781', '#d0d7de'
    shades = ['#c9d1d9', '#8fa8d8', '#4a7bd0', '#1f3f8f']
    colours = ['#2a6fdb', '#e07b39', '#1a9e77', '#8e5bd6']
    for k, (run, t, P, w) in enumerate(data):
        A, dev, tri, tau = report(run, t, P, w)
        name, c = run.split('/')[-1], colours[k % len(colours)]
        ax = shape_axes[k]
        for s, ti in zip(shades, [0, t[-1] / 9, t[-1] / 3, t[-1]]):
            i = int(np.argmin(np.abs(t - ti)))
            Q = (P[i] - P[i].mean(axis=0)) * 1e3
            loop = np.vstack([Q, Q[:1]])
            ax.plot(loop[:, 0], loop[:, 1], '-o', color=s, ms=4, lw=1.8, label=f't = {t[i]:.0f} s')
        Q = (P[-1] - P[-1].mean(axis=0)) * 1e3
        for ids, tc in (([0, 2, 4, 0], '#2a6fdb'), ([1, 3, 5, 1], '#e07b39')):
            ax.plot(Q[ids, 0], Q[ids, 1], ls='--', lw=0.9, color=tc)
        for u, (x, y) in zip(N, (P[0] - P[0].mean(axis=0)) * 1e3):
            ax.annotate(u, (x, y), xytext=(4, 4), textcoords='offset points', color=muted, fontsize=8)
        ax.set_aspect('equal')
        ax.set_xlim(-75, 75)
        ax.set_ylim(-65, 65)
        ax.set_title(name, loc='left', color=c, fontsize=10, weight='bold')
        ax.set_xlabel('x (mm, centroid frame)')
        ax.set_ylabel('y (mm)')
        ax.legend(frameon=False, fontsize=7.5, loc='lower right')
        ax_reg.semilogy(t, dev, color=c, lw=1.8)
        ax_reg.text(t[-1], dev[-1], f'  {name}', color=ink, fontsize=8,
                    va='bottom' if k % 2 else 'top')  # alternate, so close curves keep apart
        ax_tri.semilogy(t, np.maximum(tri, 1e-2), color=c, lw=1.8)
        ax_tri.text(t[-1], max(tri[-1], 1e-2), f'  {name}' + (f', tau ~ {tau:.0f} s' if tau else ''),
                    color=ink, fontsize=8, va='center')
    t_end = max(d[1][-1] for d in data)
    for ax, title, label in (
            (ax_reg, 'Distance to the regular hexagon', 'max |angle - 120°| (°)'),
            (ax_tri, 'Distance to the two-triangle shapes', 'max |angle_i + angle_i+1 - 240°| (°)')):
        ax.set_title(title, loc='left', color=ink, fontsize=10)
        ax.set_xlabel('t (s)')
        ax.set_ylabel(label)
        ax.set_xlim(0, t_end * 1.45)
        ax.grid(color=grid, lw=0.6, which='both')
    for ax in shape_axes + [ax_reg, ax_tri]:
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        ax.tick_params(colors=muted)
    fig.tight_layout()
    fig.savefig(out, dpi=120)
    print(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
