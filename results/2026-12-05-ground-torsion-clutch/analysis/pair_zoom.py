"""Scratch: slow-motion zoom on the magnet pair A-B, before and after spec 008.

Run from the repo root: python runs/spec008/pair_zoom.py OUT.gif
"""
import csv
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle

T0, T1, FPS = 2.30, 2.70, 10          # 200 Hz samples shown at 10 fps: 20x slow motion
R_MAG = 0.004
RUNS = [("Before spec 008 (NSC spinning friction)", "runs/spec007/final/osc6_3v25.csv", "#8a8f98"),
        ("After spec 008 (1D clutch)", "runs/spec008/osc6_dt1e-4.csv", "#1f6fd1")]
COLS = ["t_s", "A_x_m", "A_y_m", "B_x_m", "B_y_m", "A_active_magnet_x_m", "A_active_magnet_y_m",
        "B_free_magnet_x_m", "B_free_magnet_y_m", "A_body_omega_rad_s"]


def load(path):
    with open(path) as f:
        header = next(csv.reader(f))
    d = np.loadtxt(path, delimiter=",", skiprows=1, usecols=[header.index(c) for c in COLS])
    c = {k: d[:, i] for i, k in enumerate(COLS)}
    m = (c["t_s"] >= T0) & (c["t_s"] <= T1)
    c = {k: v[m] for k, v in c.items()}
    c["offset"] = np.degrees((np.arctan2(c["A_active_magnet_y_m"] - c["A_y_m"], c["A_active_magnet_x_m"] - c["A_x_m"])
                              - np.arctan2(c["B_y_m"] - c["A_y_m"], c["B_x_m"] - c["A_x_m"]) + np.pi) % (2 * np.pi) - np.pi)
    return c


data = [load(p) for _, p, _ in RUNS]
n = min(len(d["t_s"]) for d in data)
fig, axes = plt.subplots(2, 2, figsize=(10, 7.2), gridspec_kw={"height_ratios": [3, 1.4]})
artists = []
for col, ((title, _, color), d) in enumerate(zip(RUNS, data)):
    ax = axes[0, col]
    # Fixed window centred on the mean contact point, in mm.
    cx = np.mean((d["A_active_magnet_x_m"] + d["B_free_magnet_x_m"]) / 2)
    cy = np.mean((d["A_active_magnet_y_m"] + d["B_free_magnet_y_m"]) / 2)
    half = 0.0065
    ax.set_xlim((cx - half) * 1e3, (cx + half) * 1e3); ax.set_ylim((cy - half) * 1e3, (cy + half) * 1e3)
    ax.set_aspect("equal"); ax.set_title(title, fontsize=11)
    ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
    line, = ax.plot([], [], color="#444", lw=1, ls="--", label="line of centres A–B")
    ma = Circle((0, 0), R_MAG * 1e3, fc="#e4572e", ec="k", lw=1, label="A active magnet")
    mb = Circle((0, 0), R_MAG * 1e3, fc="#3b6fd8", ec="k", lw=1, label="B free magnet")
    ax.add_patch(ma); ax.add_patch(mb)
    trail, = ax.plot([], [], color="#e4572e", lw=1, alpha=0.6)
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    txt = ax.text(0.98, 0.02, "", transform=ax.transAxes, ha="right", va="bottom", fontsize=9)
    bx = axes[1, col]
    bx.plot(d["t_s"][:n], d["offset"][:n], color=color, lw=1.4)
    stuck = np.abs(d["A_body_omega_rad_s"][:n]) < 1e-3
    if stuck.any():
        bx.axvspan(d["t_s"][:n][stuck].min(), d["t_s"][:n][stuck].max(), color="#fde9c9", lw=0, label="shell A stuck")
        bx.legend(loc="lower right", fontsize=8, frameon=False)
    bx.set_ylim(-1, 1); bx.set_xlabel("time (s)"); bx.set_ylabel("A–B offset (°)")
    bx.grid(color="#e6e8eb")
    cursor = bx.axvline(T0, color="k", lw=1)
    artists.append((d, line, ma, mb, trail, txt, cursor))
fig.suptitle("Magnet pair A–B, ring of 6 self-oscillating, dt = 1e-4 s — slowed down 20×", fontsize=12)
fig.tight_layout()


def update(k):
    out = []
    for d, line, ma, mb, trail, txt, cursor in artists:
        ax_, ay_, bx_, by_ = d["A_x_m"][k], d["A_y_m"][k], d["B_x_m"][k], d["B_y_m"][k]
        line.set_data([ax_ * 1e3, bx_ * 1e3], [ay_ * 1e3, by_ * 1e3])
        ma.center = (d["A_active_magnet_x_m"][k] * 1e3, d["A_active_magnet_y_m"][k] * 1e3)
        mb.center = (d["B_free_magnet_x_m"][k] * 1e3, d["B_free_magnet_y_m"][k] * 1e3)
        j = max(0, k - 12)
        trail.set_data(d["A_active_magnet_x_m"][j:k + 1] * 1e3, d["A_active_magnet_y_m"][j:k + 1] * 1e3)
        txt.set_text(f"t = {d['t_s'][k]:.3f} s   offset {d['offset'][k]:+.2f}°  ({d['offset'][k] * 0.541:+.2f} mm)")
        cursor.set_xdata([d["t_s"][k]] * 2)
        out += [line, ma, mb, trail, txt, cursor]
    return out


anim = FuncAnimation(fig, update, frames=n, blit=False)
anim.save(sys.argv[1], writer=PillowWriter(fps=FPS), dpi=80)
print("frames", n)
