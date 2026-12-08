# Slide update 2026-12-08: a visual model deck

Started: 2026-12-08
Status: done

<!-- Status: plan (waiting for approval), approved (being written),
review, done. -->

## Scope

The items taken from `slides/TODO.md`, copied here as they were:

- **2-model. Make the slides of specs 007 and 008 visual.** Victor
  (2026-12-08): the audience must get each point at a glance; there is too
  much text where a diagram, or arrows showing the logic, would do better.
  Keep the order and the way the slides follow each other, which he likes.
  Slides: the eq. 2 mode, the armature (why, how it is built, what it
  changed), the sign, the limits, the checks, and the two ground torsion
  slides.
- **4-results. A divider for step 1a.** The deck has a "Step 1b" divider
  but none for step 1a: make them uniform.

Discussed with Victor on 2026-12-08, slide by slide (his answers are the
plan below). Only the slides added today change; the older slides of the
model deck stay as they are. The scope and the plan were approved in the
same discussion ("go").

## Story

### 2-model

- **Where it picks up.** The thread is unchanged (`slides/README.md`,
  Storyline). Only the form of nine slides changes.
- **The thread after this update.** Same sequence, each slide now led by
  what the eye catches first:
  - eq. 2 → *three blocks*: a spring G, a damping reduced to (1 + α) η0,
    a drive along the motion ⇒ a limit cycle; and G = α = 0 ⇒ eq. 7;
  - the armature, why → unchanged (Victor: keep it);
  - the armature, how → a clean diagram of shafts, planetary and armature,
    then the two rejected alternatives;
  - what it changed → curves before / after on the left, two-to-three-word
    bullets on the right that point into the curves;
  - the sign → the two fixes as headlines: a threshold of 10⁻³ rad/s
    (at 0.05 the rotor sticks), a sign hold during the ramp (without it
    the rotors leave their notches);
  - the limits → the voltage over a cycle, clipped at 6 V, next to the
    table;
  - the checks → a checklist;
  - ground torsion v1 → the measured resistance climbing as dt shrinks,
    against the flat Coulomb line;
  - ground torsion v2 → the Coulomb law of the clutch drawn (stick, slip),
    with the clutch between shell and ground.
- **What stops fitting.** Nothing: the facts do not change.

### 4-results

- **The thread after this update.** … entry 1 (the triangle, which led to
  the even ring) → **divider: Step 1a, the liquid state** → entry 2 → … →
  "Step 1a: where we stood on 2026-12-01" → divider: Step 1b → …

## Rule for later updates

Victor (2026-12-08), added to the `slides` skill: what can be shown (a
mechanism, a flow, a trend, a comparison) gets a diagram or a curve, with
arrows for the logic; the important facts stay **written**, in short
bullets that point into the figure.

## Plan

| Deck | Slide | Action | Content | Sources |
| --- | --- | --- | --- | --- |
| 2-model | A closed-loop motor mode: eq. 2 | revise | formula; three blocks (spring G, damping (1 + α) η0, drive k(\|u\| − u\*) along the motion) ⇒ limit cycle if \|u\| > u\*; box G = α = 0 ⇒ eq. 7; one line on k, η0, G, α | spec 007 |
| 2-model | v2 The motor gets its armature inertia | keep | — | — |
| 2-model | How the armature is built | revise | diagram in HTML boxes (shell, rotor → shafts → planetary → armature) and the result β² J<sub>m</sub> on θ; the two rejected alternatives in small boxes | spec 007 Physics |
| 2-model | What the armature changed, in every mode | revise | left: motor torque and relative speed of rotor A, before / after, liquid ring of 6 at dt = 10⁻⁴ s; right: short bullets (torque, speed, body speed, time constant, every mode) | spec 007 Findings; CSVs below |
| 2-model | Making eq. 2 run in a ring: the sign | revise | two headline cards: "Threshold ε = 10⁻³ rad/s" (at 0.05 the rotor sticks at 0.229 rad), "Sign hold during the start ramp" (without it all signs → −1, rotors out of their notches) | spec 007 Findings, decisions 2026-12-02 |
| 2-model | Voltage, current and torque limits | revise | left: voltage of unit A over two cycles, clipped at ±6 V (ring of 6 at 3.25 V); right: the table, shortened; one line on saturation | decisions 2026-12-02, journal entry 8; CSV below |
| 2-model | How spec 007 was checked | revise | checklist table: what was checked, result (✓, fixed, left as is) | spec 007 Planned tests, Review |
| 2-model | v1 Ground torsion: the spinning friction grows as 1/dt | revise | chart: resistance at T = 2 × limit against dt (2.37, 2.49, 2.67 mN·m) and the Coulomb line (2.243); bullets: the cause (N inflated by k ω, k·dt ≈ 2.5 µN·s per rad/s) | spec 008 Need |
| 2-model | v2 Ground torsion: one clutch per unit | revise | chart: Coulomb law of the clutch (torque against ω: stick at 0, slip at ± limit); clutch diagram shell → clutch → fixed ground; short bullets | spec 008, its Review, decisions 2026-12-05 |
| 4-results | Step 1a: the liquid state | new (divider) | ring of 6, alternating biases (eq. 8), keep the active liquid state 2 to 5 min | `docs/roadmap.md` step 1 |
| skill | `slides` Rules | edit | the "visual first, key facts written" rule | Victor, 2026-12-08 |
| theme | `granulobot.css` | edit | classes for diagram boxes, arrows and cards | — |

## Figures

To make (scripts kept in this file, as for the previous update):

- `model_armature_torque.png`: motor torque (signed) and body speed of
  unit A, liquid ring of 6 at 3.25 V, dt = 10⁻⁴ s, 0.8 to 2 s. Before:
  `results/2026-11-24-ring6-alternating/uniform_dt1e4.csv` (versioned, no
  armature). After: `runs/spec007/liquid_2s.csv` (local, spec 007 branch
  with the armature).
- `model_voltage_saturation.png`: voltage of unit A over two cycles, from
  `runs/spec007/final/osc6_3v25.csv` (local; the entry 8 run).
- `model_spinning_vs_dt.png`: the probe numbers of spec 008 (Need).
- `model_clutch_law.png`: the Coulomb law of the clutch, drawn from its
  limit μ M g 2R/3 = 2.243 mN·m.

The script that made them (run from the repo root with the `chrono` env;
the edit guard keeps `.py` files off `main`, so it is kept here):

```python
"""Figures of the slide update 2026-12-08-visual-model (model deck).

Run from the repo root with the chrono env:
    python visual_model_figures.py
Inputs: results/2026-11-24-ring6-alternating/uniform_dt1e4.csv (versioned),
runs/spec007/liquid_2s.csv and runs/spec007/final/osc6_3v25.csv (local scratch,
not versioned: rerun them on the spec 007 code to remake figures 1 and 2),
and the probe numbers of specs/008-ground-torsion/spec.md (Need).
Outputs: slides/img/model_*.png.
"""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GREY, BLUE, RED, INK = "#8a8d93", "#1f5fa8", "#c8102e", "#1d1d1f"
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})


def read(path, cols, t0, t1):
    out = {c: [] for c in ["t_s"] + cols}
    for row in csv.DictReader(open(path)):
        t = float(row["t_s"])
        if t0 <= t <= t1:
            for c in out:
                out[c].append(float(row[c]))
    return out


# 1. What the armature changed: signed motor torque and |body speed| of unit A.
# Before, the torque flips sign at every step (+0.1 / -0.05 N·m, spec 007
# Findings); a 200 Hz sample falls every 50 steps (even), so the CSV only sees
# the braking phase. The band shows the real range; the body speed is not aliased.
cols = ["A_motor_torque_Nm", "A_body_omega_rad_s"]
before = read("results/2026-11-24-ring6-alternating/uniform_dt1e4.csv", cols, 0.8, 2.0)
after = read("runs/spec007/liquid_2s.csv", cols, 0.8, 2.0)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 5.0), dpi=150, sharex=True)
a1.axhspan(-0.05, 0.1, color=GREY, alpha=0.18, lw=0)
a1.text(0.81, 0.083, "grey band: before, the torque flips between\n+0.1 and −0.05 at every step", color=INK, fontsize=9.5, va="top")
a1.plot(before["t_s"], before[cols[0]], color=GREY, lw=1.2, label="before, 200 Hz samples (one phase only)")
a1.plot(after["t_s"], after[cols[0]], color=BLUE, lw=2, label="after: steady 0.031")
a1.axhline(0, color=INK, lw=0.6)
a1.set_ylim(-0.07, 0.17)
a1.set_ylabel("motor torque (N·m)")
a1.legend(frameon=False, loc="upper center", ncol=2, fontsize=9.5)
a1.set_title("Liquid ring of 6, unit A, dt = 1e-4 s", fontsize=12)
mb = sum(abs(v) for v in before[cols[1]]) / len(before[cols[1]])
ma = sum(abs(v) for v in after[cols[1]]) / len(after[cols[1]])
a2.plot(before["t_s"], [abs(v) for v in before[cols[1]]], color=GREY, lw=1.0)
a2.plot(after["t_s"], [abs(v) for v in after[cols[1]]], color=BLUE, lw=1.0)
a2.hlines(mb, 0.8, 2.0, color=GREY, lw=2, ls="--")
a2.hlines(ma, 0.8, 2.0, color=BLUE, lw=2, ls="--")
a2.text(2.04, mb, f"{mb:.2f}", color=GREY, va="center", fontsize=11, fontweight="bold")
a2.text(2.04, ma, f"{ma:.2f}", color=BLUE, va="center", fontsize=11, fontweight="bold")
a2.set_xlim(0.78, 2.16)
a2.set_ylabel("|body speed| (rad/s)\ndashed: mean")
a2.set_xlabel("t (s)")
for a in (a1, a2):
    a.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("slides/img/model_armature_torque.png")
print("body speed means", mb, ma)

# 2. Voltage saturation over two cycles, ring of 6 at 3.25 V
d = read("runs/spec007/final/osc6_3v25.csv", ["A_voltage_V"], 10.0, 12.5)
v = d["A_voltage_V"]
fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=150)
ax.axhspan(5.95, 6.6, color=RED, alpha=0.12, lw=0)
ax.axhspan(-6.6, -5.95, color=RED, alpha=0.12, lw=0)
ax.plot(d["t_s"], v, color=BLUE, lw=2.2)
ax.axhline(6, color=RED, lw=1.2, ls="--")
ax.axhline(-6, color=RED, lw=1.2, ls="--")
ax.text(d["t_s"][0] + 0.02, 6.35, "clipped at the 6 V supply", color=RED, fontsize=13, fontweight="bold")
ax.set_ylim(-6.8, 7.6)
ax.set_xlabel("t (s)", fontsize=13)
ax.set_ylabel("voltage of unit A (V)", fontsize=13)
ax.tick_params(labelsize=12)
ax.set_title("Ring of 6 at 3.25 V, eq. 2: two cycles", fontsize=13)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("slides/img/model_voltage_saturation.png")

# 3. Spinning friction: resistance at T = 2 x limit against dt (spec 008, Need)
dts = [1e-4, 5e-5, 2.5e-5]
res = [2.37, 2.49, 2.67]
fig, ax = plt.subplots(figsize=(6.0, 3.9), dpi=150)
ax.axhline(2.243, color=BLUE, lw=2, label="Coulomb limit μ M g 2R/3 = 2.243 mN·m")
ax.plot(dts, res, "o-", color=GREY, lw=2, ms=8, label="NSC spinning friction (measured)")
for x, y in zip(dts, res):
    ax.annotate(f"{y:.2f}", (x, y), textcoords="offset points", xytext=(0, 9), ha="center")
ax.set_xscale("log")
ax.invert_xaxis()
ax.set_xticks(dts)
ax.set_xticklabels(["1e-4", "5e-5", "2.5e-5"])
ax.minorticks_off()
ax.set_ylim(2.15, 2.8)
ax.set_xlabel("time step dt (s), smaller to the right")
ax.set_ylabel("torsion resistance (mN·m)")
ax.set_title("One shell spun at T = 2 × limit", fontsize=12)
ax.legend(frameon=False, fontsize=10, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("slides/img/model_spinning_vs_dt.png")

# 4. Coulomb law of the clutch: torque against shell spin
L = 2.243
fig, ax = plt.subplots(figsize=(5.4, 3.9), dpi=150)
ax.plot([-3, 0], [L, L], color=BLUE, lw=3)
ax.plot([0, 3], [-L, -L], color=BLUE, lw=3)
ax.plot([0, 0], [-L, L], color=RED, lw=4)
ax.axhline(0, color=INK, lw=0.8)
ax.axvline(0, color=INK, lw=0.8)
ax.text(0.15, 0.25, "stick: any torque\nbelow the limit", color=RED, fontsize=11)
ax.text(0.6, -L + 0.35, "slip: torque = −limit", color=BLUE, fontsize=11)
ax.text(-2.9, L - 0.6, "slip: torque = +limit", color=BLUE, fontsize=11)
ax.set_ylim(-3.2, 3.2)
ax.set_xlim(-3, 3)
ax.set_xticks([])
ax.set_yticks([-L, 0, L])
ax.set_yticklabels(["−2.243", "0", "+2.243"])
ax.set_xlabel("shell spin ω (rad/s)")
ax.set_ylabel("ground torque (mN·m)")
ax.set_title("The clutch: exact Coulomb torsion, at any dt", fontsize=12)
fig.tight_layout()
fig.savefig("slides/img/model_clutch_law.png")
print("done")
```

## Review

Independent review by a general-purpose agent (fresh context) on
2026-12-08, given this file, `git diff` of `slides/`, the rendered PNGs and
the skill rules. Findings, each checked against the sources before fixing:

1. **Fixed (the main one).** The "before" curves of "What the armature
   changed" were an aliasing artefact: at dt = 10⁻⁴ s a 200 Hz sample falls
   every 50 steps, so the CSV sees only one phase of the per-step torque
   flip (every sampled torque is negative, −0.057 to −0.016 N·m, and the
   sampled rotor speed averages 2.73 rad/s). Checked on the CSV. The figure
   now plots the signed torque with the real flip range as a grey band, and
   the body speed (not aliased; means 2.97 and 3.10 rad/s, drawn dashed)
   instead of the rotor speed. Bullets and note rewritten to match; the
   rotor speed jump (2.6 to 3.4 rad/s, spec 007) stays written.
2. **Fixed.** The voltage figure of the limits slide rendered too small:
   the table set the column width. Remade with larger fonts, columns with
   `minmax(0, …)`, table cells shortened.
3. **Fixed.** The sign cards now carry the reason as a bold subline ("At
   0.05 rad/s, the rotor sticks."; "Without it, the rotors leave their
   notches."), and the two facts lost from the old slide are back (each
   rotor alone in a still shell; the synchronised start step 1b asks).
4. **Fixed.** v2 ground torsion: the probe evidence (0.5 and 0.99 × limit,
   ω = (T − limit) t / I), the rejected tanh torque with its reason, "no
   physical default changes" and the APGD factor of two are back. "PSOR
   only" became "the code refuses APGD with the clutch".
5. **Fixed.** v1 ground torsion says again "a spurious viscous torsion".
6. **Fixed.** The limit cycle box says "one unit" (spec 007: an isolated
   unit).
7. **Fixed.** The limits slide again says "and the torque at the current
   cap" and quotes the paper ("3.3- and 6-V regulation").
8. **Fixed.** The skill's theme bullet lists every class; `.box.result
   small` is white in the CSS, so the inline styles are gone.
9. **Partly fixed.** Two figures read local runs of spec 007 (not
   versioned). The script's docstring and the slide footer now say so; the
   runs are not moved to `results/` (they are the spec 007 runs behind
   entries 7 and 8, whose kept results already hold the evidence).
10. **Partly fixed.** Number–unit wraps fixed with `&nbsp;` where they
    showed. Not changed: the "7.29 rad/s, 0.295 rad" repeat on the checks
    slide (it is the check's result) and β² J<sub>m</sub> ≈ 0.0145 (the
    value of the paper fit, rounded as in spec 007).
11. **Fixed.** The step 1a divider states the roadmap's three criteria
    (shape, alternating directions, speeds summing to zero).
12. **Done at close.** TODO items removed; README Storyline updated.

## Result

- `slides/2-model.md`: eight slides on specs 007 and 008 made visual (eq. 2
  as spring + damping + drive ⇒ limit cycle; the armature as a diagram of
  shafts; before / after curves; the sign fixes as two headline cards; the
  voltage clipped at 6 V; a checklist; the spinning friction against dt;
  the clutch law). The "why" armature slide is unchanged.
- `slides/4-results.md`: a "Step 1a: the liquid state" divider before
  entry 2, matching the step 1b one.
- Four figures in `slides/img/model_*.png`, from the script above.
- The theme gained diagram classes; the `slides` skill gained the rule
  "visual first, key facts written".
- Left in `slides/TODO.md`: condensing the model deck, optional.
