"""Scratch: figures for spec 008 (ground torsion clutch) and the magnet pair vibration.

Run from the repo root: python runs/spec008/figures.py OUTDIR
Inputs: runs/spec008/*.csv, runs/offset/*.csv (entry 9), runs/spec007/final/osc6_3v25.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
OLD, NEW, GREY = "#8a8f98", "#1f6fd1", "#c0c4cc"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e8eb", "grid.linewidth": 0.8})


def load(path, cols=None):
    with open(path) as f:
        header = next(csv.reader(f))
    use = [header.index(c) for c in cols] if cols else None
    d = np.loadtxt(path, delimiter=",", skiprows=1, usecols=use)
    return {k: d[:, i] for i, k in enumerate(cols or header)}


def offset_deg(c, a="A", b="B"):
    return np.degrees((np.arctan2(c[f"{a}_active_magnet_y_m"] - c[f"{a}_y_m"], c[f"{a}_active_magnet_x_m"] - c[f"{a}_x_m"])
                       - np.arctan2(c[f"{b}_y_m"] - c[f"{a}_y_m"], c[f"{b}_x_m"] - c[f"{a}_x_m"]) + np.pi) % (2 * np.pi) - np.pi)


def window(c, t0, t1):
    m = (c["t_s"] > t0) & (c["t_s"] <= t1)
    return {k: v[m] for k, v in c.items()}


def slope(path):
    c = window(load(path), 2, 4)
    return np.polyfit(c["A_active_rel_omega_rad_s"], offset_deg(c), 1)[0]


def band_rms(path, lo=12, hi=25):
    c = window(load(path, ["t_s", "A_active_angle_rad"]), 2, 4)
    x = c["A_active_angle_rad"] - c["A_active_angle_rad"].mean()
    f = np.fft.rfftfreq(len(x), 1 / 200); G = np.fft.rfft(x); G[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(G, len(x)).std() * 1e3


# 1. Convergence in dt of the magnet pair offset slope, before and after.
dts = np.array([1e-4, 5e-5, 2.5e-5])
old = [slope("runs/spec007/final/osc6_3v25.csv"), slope("runs/offset/dt5e-5.csv"), slope("runs/offset/dt2.csv")]
new = [slope(f"runs/spec008/osc6_dt{s}.csv") for s in ("1e-4", "5e-5", "25e-5")]
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.plot(dts, old, "o-", color=OLD, lw=2, ms=8, label="before: NSC spinning friction")
ax.plot(dts, new, "o-", color=NEW, lw=2, ms=8, label="after: 1D clutch (spec 008)")
for x, y in zip(dts, old):
    ax.annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(6, 6), color="#444")
for x, y in zip(dts, new):
    ax.annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(-8, 9), color="#444")
ax.set_xscale("log"); ax.invert_xaxis()
ax.set_xticks(dts); ax.set_xticklabels(["1e-4", "5e-5", "2.5e-5"]); ax.minorticks_off()
ax.set_xlabel("time step dt (s)"); ax.set_ylabel("magnet pair offset slope (° per rad/s)")
ax.set_title("Ring of 6, self-oscillating, 4 s: offset vs dt")
ax.legend(frameon=False, loc="upper left"); fig.tight_layout(); fig.savefig(OUT / "convergence.png", dpi=150); plt.close(fig)
print("slopes old", np.round(old, 3), "new", np.round(new, 3))

# 2. Mechanism around a reversal (new model at 10 kHz, old model at 200 Hz).
cols = ["t_s", "A_x_m", "A_y_m", "B_x_m", "B_y_m", "A_active_magnet_x_m", "A_active_magnet_y_m",
        "A_body_omega_rad_s", "A_active_rel_omega_rad_s"]
fast = window(load("runs/spec008/osc6_fast_extract.csv", cols), 2.25, 2.5)
oldc = window(load("runs/spec007/final/osc6_3v25.csv", cols), 2.25, 2.5)
stuck = np.abs(fast["A_body_omega_rad_s"]) < 1e-3
t_st = fast["t_s"][stuck]
fig, axes = plt.subplots(3, 1, figsize=(7.5, 7.2), sharex=True)
for ax in axes:
    ax.axvspan(t_st.min(), t_st.max(), color="#fde9c9", lw=0, label="shell A stuck to the ground (new)")
axes[0].plot(fast["t_s"], fast["A_active_rel_omega_rad_s"], color=NEW, lw=1.6)
axes[0].set_ylabel("rotor A speed\nrel. to shell (rad/s)")
axes[0].set_title("Around a reversal: the ground torque flips, the pairs jump and ring")
axes[1].plot(oldc["t_s"], oldc["A_body_omega_rad_s"], color=OLD, lw=1.6, label="before (200 Hz samples)")
axes[1].plot(fast["t_s"], fast["A_body_omega_rad_s"], color=NEW, lw=1.2, label="after (every step, 10 kHz)")
axes[1].set_ylabel("shell A speed\nin the lab (rad/s)")
axes[1].legend(frameon=False, loc="lower left", fontsize=9)
axes[2].plot(oldc["t_s"], offset_deg(oldc), color=OLD, lw=1.6, label="before")
axes[2].plot(fast["t_s"], offset_deg(fast), color=NEW, lw=1.2, label="after")
axes[2].set_ylabel("pair A–B offset (°)\n1° ≈ 0.54 mm")
axes[2].set_xlabel("time (s), dt = 1e-4 s")
axes[0].legend(frameon=False, loc="upper left", fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "mechanism.png", dpi=150); plt.close(fig)
print("stick window", t_st.min(), t_st.max())

# 3. Spectrum of the rotor A lab angle, every step (rules out aliasing of the 200 Hz CSV).
c = window(load("runs/spec008/osc6_fast_extract.csv", ["t_s", "A_active_angle_rad"]), 1.5, 2.5)
x = c["A_active_angle_rad"]; tt = c["t_s"]; x = x - np.polyval(np.polyfit(tt, x, 7), tt)
F = np.abs(np.fft.rfft(x * np.hanning(len(x)))); f = np.fft.rfftfreq(len(x), tt[1] - tt[0])
fig, ax = plt.subplots(figsize=(6.4, 3.8))
m = (f > 2) & (f < 1000)
ax.semilogy(f[m], F[m] / F[m].max(), color=NEW, lw=1.2)
ax.axvline(100, color=GREY, ls="--", lw=1); ax.text(104, 0.3, "Nyquist of the\n200 Hz CSV", color="#666", fontsize=9)
ax.set_xscale("log"); ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("relative amplitude")
ax.set_title("Rotor A angle in the lab, sampled every step (10 kHz)")
pk = f[m][np.argmax(F[m])]; ax.annotate(f"{pk:.1f} Hz", (pk, 1), textcoords="offset points", xytext=(8, -4))
fig.tight_layout(); fig.savefig(OUT / "spectrum.png", dpi=150); plt.close(fig)
print("spectrum peak", pk)

# 4. Controls: vibration size per variant.
runs = [("before spec 008 (dt 1e-4)", "runs/spec007/final/osc6_3v25.csv", OLD),
        ("before spec 008 (dt 2.5e-5)", "runs/offset/dt2.csv", OLD),
        ("after: reference (dt 1e-4)", "runs/spec008/osc6_dt1e-4.csv", NEW),
        ("after: dt 2.5e-5", "runs/spec008/osc6_dt25e-5.csv", NEW),
        ("no ground", "runs/offset/no_ground.csv", GREY),
        ("ground without torsion", "runs/spec008/no_torsion.csv", GREY),
        ("ground torsion only", "runs/spec008/torsion_only.csv", NEW),
        ("liquid ring (no reversals)", "runs/spec008/liquid6.csv", GREY),
        ("rotation_damping 1e-5", "runs/spec008/rotdamp_1e-5.csv", NEW),
        ("rotation_damping 6e-5", "runs/spec008/rotdamp_6e-5.csv", NEW),
        ("mu_magnets 0.3", "runs/spec008/mu_magnets_03.csv", NEW),
        ("mu_magnets 0", "runs/spec008/mu_magnets_0.csv", NEW),
        ("mu_shells 0", "runs/spec008/mu_shells_0.csv", NEW),
        ("mu_shells = mu_magnets = 0", "runs/spec008/mu_both_0.csv", NEW),
        ("free_viscosity x10", "runs/spec008/free_visc_1e-3.csv", NEW)]
vals = [band_rms(p) for _, p, _ in runs]
fig, ax = plt.subplots(figsize=(8.5, 6))
y = np.arange(len(runs))[::-1]
ax.barh(y, vals, color=[c for _, _, c in runs], height=0.65)
for yi, v in zip(y, vals):
    ax.text(v + 0.05, yi, f"{v:.2f}", va="center", fontsize=9)
ax.set_yticks(y); ax.set_yticklabels([l for l, _, _ in runs])
ax.set_xlabel("rotor A vibration in the lab, 12–25 Hz, rms (mrad)\n1 mrad ≈ 0.031 mm at the magnet")
ax.set_title("Magnet pair vibration, ring of 6, 4 s (window 2–4 s)")
ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig(OUT / "vibration_controls.png", dpi=150); plt.close(fig)
for (l, _, _), v in zip(runs, vals):
    print(f"{l:30s} {v:.2f} mrad")
