import csv, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
def load(path):
    with open(path) as f:
        r = csv.reader(f); h = next(r); d = np.array([list(map(float, x)) for x in r])
    c = {k: i for i, k in enumerate(h)}; t = d[:, c["t_s"]]; m = (t > 2) & (t <= 4); g = lambda k: d[m, c[k]]
    ang = np.degrees((np.arctan2(g("A_active_magnet_y_m")-g("A_y_m"), g("A_active_magnet_x_m")-g("A_x_m"))
           - np.arctan2(g("B_y_m")-g("A_y_m"), g("B_x_m")-g("A_x_m")) + np.pi) % (2*np.pi) - np.pi)
    w = g("A_active_rel_omega_rad_s"); return w, ang, np.polyfit(w, ang, 1)[0]
R = "results/2026-12-04-magnet-offset-ground-torsion/"
ref = load("runs/spec007/final/osc6_3v25.csv"); ng = load(R+"no_ground.csv")
d5 = load(R+"dt5e-5.csv"); d25 = load(R+"dt2.csv"); m05 = load(R+"mu_ground_005.csv"); m20 = load(R+"mu_ground_020.csv")
INK, MUTED, GRID = "#1a1a19", "#6b6a64", "#e4e3dd"; BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8})
fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
for (w, a, _), col, lab in ((ng, AQUA, "no ground"), (ref, BLUE, "reference (μ_ground 0.1, dt 1e-4 s)"), (d25, ORANGE, "dt 2.5e-5 s")):
    ax[0].plot(w[::2], a[::2], ".", ms=2.5, color=col, label=lab)
ax[0].set_xlabel("rotor speed dθ_A/dt (rad/s)"); ax[0].set_ylabel("magnet pair offset A–B (°)")
ax[0].set_title("Offset against rotor speed, 2 to 4 s", loc="left", color=INK); ax[0].legend(frameon=False, markerscale=4, fontsize=9)
dts = [1e-4, 5e-5, 2.5e-5]; sl = [ref[2], d5[2], d25[2]]
ax[1].plot(dts, sl, "-o", color=BLUE, lw=2, ms=8); ax[1].set_xscale("log"); ax[1].invert_xaxis()
ax[1].set_xticks(dts); ax[1].set_xticklabels(["1e-4", "5e-5", "2.5e-5"]); ax[1].minorticks_off()
for x, y in zip(dts, sl): ax[1].annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(0, 9), ha="center", color=INK)
ax[1].set_xlabel("time step dt (s), smaller to the right"); ax[1].set_ylabel("offset slope (° per rad/s)"); ax[1].set_ylim(0, 0.65)
ax[1].set_title("Not converged: doubles each time dt halves", loc="left", color=INK)
mus = [0, 0.05, 0.1, 0.2]; sm = [ng[2], m05[2], ref[2], m20[2]]
ax[2].plot(mus, sm, "-o", color=BLUE, lw=2, ms=8)
for x, y in zip(mus, sm): ax[2].annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(0, 9), ha="center", color=INK)
ax[2].set_xlabel("mu_ground (0 = no ground)"); ax[2].set_ylabel("offset slope (° per rad/s)"); ax[2].set_ylim(0, 0.65)
ax[2].set_title("Grows with the ground friction (dt 1e-4 s)", loc="left", color=INK)
fig.tight_layout(); fig.savefig(R+"offset.png", dpi=130, facecolor="white")
