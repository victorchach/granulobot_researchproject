# Slide update 2026-12-08: the self-oscillating state

Started: 2026-12-08
Status: done

## Scope

Every item of `slides/TODO.md` on 2026-12-08, plus one gap found while
gathering (the last item).

- 1-context: Roadmap slide, revise (1a validated, 1b holds 20 s, step 2 for
  both regimes).
- 1-context: new target slide, the self-oscillating solid state (paper
  fig. 6, eq. 2).
- 2-model: spec 007, the eq. 2 controller, in detail (every choice, who
  made it, how, alternatives, evidence).
- 2-model: spec 007, the motor armature inertia, in detail.
- 2-model: the electrical limits (6 V supply, 0.4 A current cap).
- 2-model: spec 008, the ground torsion as a 1D clutch.
- 2-model: revise the slides that specs 007 and 008 made out of date.
- 3-architecture: specs 007 and 008 in the code (v4 or a revision of v3).
- 3-architecture: Hugo's specs 008 and 009 not merged.
- 3-architecture: "How we work", the slides workflow.
- 4-results: journal entries 6, 7, 8, 9 (with the explanation of the
  offset measure: an angle, 1° = 0.54 mm, a slope rather than a peak) and
  10 (convergence, the 17.5 Hz ringing, the controls).
- 4-results: revise "What we measure".
- 4-results: revise "Where we stand".
- 4-results (gap): the "Where we stand" slide asks the supervisor "Do you
  agree?" about step 2; the meeting of 2026-12-01 answered it
  (`docs/decisions.md`) and the deck does not say so.

## Story

### 4-results

- **Where it picks up.** Entry 5 (the liquid state is not numerical, the
  flattening's size is) → "Where we stand" (dated 2026-11-25), which ends
  on "we move on to step 2: do you agree?".
- **The thread after this update.**
  1. *(unchanged)* What we measure → entries 1 to 5.
  2. **6. Does the simulator ever produce disorder?** Every run so far
     looked perfect. We break one condition at a time: wrong signs, unequal
     motors, an odd ring. → It fails when it should: the clean liquid state
     comes from alternating biases on an even ring, not from a simulator
     that smooths everything out.
  3. **Step 1a: where we stood on 2026-12-01** (the old "Where we stand",
     revised). The same established facts, then the supervisor's answer:
     yes, the drift is negligible, but before random starts, the same
     synchronisation in the self-oscillating state. → Opens step 1b.
  4. **Divider: Step 1b, the self-oscillating state.** Same ring, other
     regime (fig. 6). It needs the eq. 2 controller and the motor's
     armature inertia (spec 007, explained in the model deck).
  5. **7. Spec 007 changes the motor in every mode: do the liquid results
     hold?** → Yes, and the drift and flattening drop three to four times
     (part of them came from a chattering motor); the odd ring now breaks
     instead of rubbing. → We can build on the motor for step 1b.
  6. **What we measure in the self-oscillating state.** θ_i, the bias
     sign, frequency and amplitude, S_max, antiphase share, angle trend.
     Introduced here, where they are first used.
  7. **8. Self-oscillating rings of 6, 10 and 12 units.** → They hold for
     20 s from a synchronised start: antiphase, magnets in contact,
     contour still; N changes neither amplitude nor frequency.
  8. **8. Against the paper's fig. 6.** → Frequency and rotor speed match,
     amplitude 15 % low; the cycle leans on the 6 V and current limits.
     → But the GIFs show the magnet pairs moving a little at each swing.
  9. **The magnet pairs move: how we measure it.** The offset angle, why
     an angle (1° = 0.54 mm at the magnet), why a slope against rotor
     speed (the offset follows the speed, so one number per run, whatever
     the cycle's peak speed).
  10. **9. What drags the pairs?** Variants: bearings, ground, μ_ground,
      dt. → The ground torsion, and its effect doubles each time dt is
      halved: not converged. → A model fix (spec 008, model deck).
  11. **10. With the clutch, the offset converges.** → 0.043 / 0.042 /
      0.042 ° per rad/s at three dt; the limit cycle moves by under 1 %.
      → But the pairs now ring at 17.5 Hz.
  12. **10. The pairs ring at 17.5 Hz: where it comes from.** Mechanism
      (the ground torque flips when the shells break free after each
      reversal) and the spectrum. → Nothing in the model damps the rocking.
  13. **The controls.** Gone without the ground torsion; the tested losses
      only reduce it (2 to 45 %). → Left unfixed: the damping loss has to
      be measured, not tuned.
  14. **Where we stand** (new, 2026-12-08). Step 1b holds 20 s; the ground
      torsion converges; open: the real loss that damps the pair mode, the
      entry 5 flattening recheck (the ground torsion is a suspect). The
      questions for the supervisor.
- **What stops fitting.** The old "Where we stand" (asks a question the
  meeting answered): revised in place into item 3. "What we measure"
  stays as it is: it covers entries 1 to 7, and the oscillation measures
  get their own slide where they are first used (item 6); this replaces
  the backlog idea of adding them to the first slide.

### 2-model

- **Where it picks up.** One unit → the motor (no armature) → what acts
  between units and with the ground → rim friction → contacts → one time
  step → where the numbers come from → what the model leaves out.
- **The thread after this update.**
  1. One unit: four rigid bodies *(unchanged)*.
  2. **v1 The motor** *(title gets a grey v1 tag, revised)*.
  3. **v2 The motor gets its armature inertia.** The paper's frequencies
     and damping need an inertia 1000 times the rotor's; the motor's
     armature through the gearbox gives it. → Checked on an isolated
     rotor against fig. 8F.
  4. **How the armature is built.** A 1D shaft and a planetary constraint;
     the two alternatives rejected and why; the intermediate shafts PSOR
     needs. → It acts on the relative angle, as the real motor does.
  5. **What it changed in every mode.** Without it the motor law was
     stiff at dt = 10⁻⁴ s and the torque flipped sign every step. Kept in
     every mode (Victor's choice). → The kept liquid runs are rerun
     (results deck, entry 7).
  6. **A closed-loop mode: eq. 2.** The law, its reading (spring,
     reduced damping, a drive that pushes along the motion), k and η0 from
     the motor, G and α from the paper; eq. 7 comes for free. → An
     isolated unit has a limit cycle when |u| > u*.
  7. **Making eq. 2 run in a ring.** The sign threshold (why 10⁻³ and not
     0.05 rad/s), the sign hold during the start ramp (what failed
     without it). Who chose what.
  8. **Voltage, current and torque limits.** 6 V (sourced), 0.4 A
     (estimate), the torque cap raised to 1 N·m in the oscillator config.
     → The cycle sits on them 58 to 66 % of the time, as in the paper.
  9. **How spec 007 was checked.** Tests, the comparison with `main`, the
     independent review's findings and what was done.
  10. What acts between two units, and with the ground *(unchanged)*.
  11. **v1 Ground torsion: spinning friction grows as 1/dt.** The probe of
      one shell: the normal force inflated by k ω, k·dt constant. → Why
      entry 9 did not converge.
  12. **v2 Ground torsion: one clutch per unit.** Exact Coulomb limit
      μ M g 2R/3, N = M g, engaged while on the ground, PSOR only (found
      by the review); the rejected alternative (smoothed torque). → The
      probe results match Coulomb at every dt.
  13. Rim friction, contacts *(unchanged)*.
  14. **One time step** *(revised)*: the solver now also handles the
      armature shafts and the ground clutches.
  15. **Where the numbers come from** *(revised)*: G, α, J_m, 6 V, 0.4 A,
      the numerical sign threshold and shaft inertia.
  16. **What the model leaves out** *(revised)*: the gearbox inertia is no
      longer left out; nothing damps the rocking of the magnet pairs.
- **What stops fitting.** "What the model leaves out" says "no gearbox
  inertia": fixed in place. "Where the numbers come from" lacks the new
  parameters: fixed in place. "The motor" stays, as v1: the armature is a
  real evolution of the model.

### 1-context

- **Where it picks up.** Granulobots → the assignment → our approach →
  target: the liquid state → roadmap (step 1 "done?").
- **The thread after this update.** Granulobots → assignment → our
  approach *(focus column revised: then the self-oscillating state)* →
  target 1, the liquid state → **target 2, the self-oscillating solid
  state** (fig. 6, eq. 2; chosen at the meeting of 2026-12-01 as the next
  synchronisation to reach) → **roadmap** *(revised: 1a validated, 1b
  holds 20 s, step 2 for both regimes)*.
- **What stops fitting.** The roadmap's "done?" tag and its note pending
  the supervisor's approval.

### 3-architecture

- **Where it picks up.** v1 → v2 → v3 (ring of N) → one run → how we
  work.
- **The thread after this update.** v1 → v2 → v3 → **v4: the motor and
  the ground become 1D shafts** (specs 007 and 008: one voltage function
  per motor mode, `add_armature`, `add_ground_torsion`, the new outputs and
  config; Hugo's branch kept as a reference, not merged) → **one run**
  *(revised to the v4 code)* → **how we work** *(revised: results keep
  their analysis scripts; the slides have a backlog and planned updates)*.
- **What stops fitting.** "What happens in one run" describes v3 and says
  the measure scripts are scratch; both fixed in place.

## Plan

| Deck | Slide | Action | Content | Sources |
| --- | --- | --- | --- | --- |
| 1-context | Our approach | revise | focus column: then the self-oscillating state | `docs/roadmap.md`, decisions 2026-12-01 |
| 1-context | Target 2: the self-oscillating solid state | new | fig. 6 crop; each rotor oscillates around its rest angle; eq. 2 in words; neighbours in antiphase, contour still; chosen on 2026-12-01 | paper fig. 6, eq. 2; `docs/roadmap.md` 1b |
| 1-context | Roadmap | revise | 1a validated 2026-12-01; 1b holds 20 s for N = 6, 10, 12; step 2 both regimes; step 3 | `docs/roadmap.md` |
| 2-model | v1 The motor | revise | grey v1 tag in the title, nothing else | — |
| 2-model | v2 The motor gets its armature inertia | new | 0.0145 vs 1.44 × 10⁻⁵ kg·m²; β² J_m, J_m = 10⁻⁷; isolated rotor 7.29 rad/s, 0.295 rad vs 7.29, 0.30; without: ω0 ≈ 264 rad/s, ζ ≈ 3 | spec 007 Physics, decisions 2026-12-02 |
| 2-model | How the armature is built | new | ASCII sketch of the shafts; Willis relation; rejected: inertia on the rotor body, explicit −I θ̈ torque; 10⁻⁶ kg·m² shafts for PSOR, checked within 10⁻⁵ | spec 007 Physics, `probes/` |
| 2-model | What the armature changed in every mode | new | time constant 6 × 10⁻⁵ s vs 0.06 s; torque flipping at dt = 10⁻⁴; 0.031 N·m, 3.10 vs 2.97 rad/s; in every mode (Victor) | spec 007 Findings, decisions 2026-12-02 |
| 2-model | A closed-loop mode: eq. 2 | new | U_i formula; eq. 27 reading; k = 0.229, η0 = 0.230; G = 1, α = −0.9; u* ≈ 0.105 V; eq. 7 when G = α = 0 | spec 007 Expected behaviour, Physics |
| 2-model | Making eq. 2 run in a ring | new | ε = 10⁻³ vs 0.05 (rotor stuck at 0.229 rad); sign hold (all signs −1, rotors out of their notches); who chose | spec 007 Findings, decisions 2026-12-02 |
| 2-model | Voltage, current and torque limits | new | 6 V regulator (paper); 0.4 A → 0.88 N·m (estimate); cap 1 N·m in the config; saturation 58 to 66 % | decisions 2026-12-02, spec 007 Torque cap, journal entry 8 |
| 2-model | How spec 007 was checked | new | planned tests; `armature_inertia = 0` identical to `main`; review findings 1 to 6 and outcomes | spec 007 Planned tests, Review |
| 2-model | v1 Ground torsion: spinning friction grows as 1/dt | new | probe setup; k = 25, 51, 95 mN per rad/s, k·dt ≈ 2.5 µN·s per rad/s; resistance 2.37 to 2.67 vs 2.243 mN·m; spin-down times; translation clean | spec 008 Need, decisions 2026-12-05 |
| 2-model | v2 Ground torsion: one clutch per unit | new | `ChShaftsClutch`, limit μ M g 2R/3, N = M g, modulation on the ground; probe: sticks, ω to five digits, same at three dt; APGD rejected (review); rejected alternative: tanh torque | spec 008, decisions 2026-12-05 |
| 2-model | One time step | revise | the solver also handles the armature shafts and the ground clutches | `docs/architecture.md` |
| 2-model | Where the numbers come from | revise | add G, α (paper fig. 6), J_m (from fig. 8E, F), 6 V (paper), 0.4 A (estimate), ε and shaft inertia (numerical) | `docs/model.md`, spec 007, decisions |
| 2-model | What the model leaves out | revise | armature now in; add: nothing damps the magnet pair rocking (17.5 Hz) | `docs/model.md`, journal entry 10 |
| 3-architecture | v4 Specs 007 and 008: motor modes and 1D shafts | new | one voltage function per mode; `add_armature`, `add_ground_torsion`; θ and bias sign in the CSV, oscillation summary; `ring6_oscillating.json`; Hugo's branch not merged and why | specs 007, 008, `docs/architecture.md`, decisions 2026-12-04 |
| 3-architecture | What happens in one run | revise | add the shafts and clutches, the oscillator branch; note on kept analysis scripts | `docs/architecture.md` |
| 3-architecture | How we work | revise | `slides` row: backlog and planned updates; results keep their scripts | `slides` skill, decisions 2026-12-08 |
| 4-results | 6. Does the simulator ever produce disorder? | new | the three tests and what broke when (0.69 s, 12.9 s, E-A rubbing at 193 mm/s); frames or `comparison.png` | journal entry 6, `results/2026-11-30-frustration-tests/` |
| 4-results | Step 1a: where we stood on 2026-12-01 | revise | the established facts, then the meeting's answer | journal entries 4 to 6, decisions 2026-12-01 |
| 4-results | Step 1b: the self-oscillating state | new (divider) | one line on the regime, what it needs | `docs/roadmap.md` |
| 4-results | 7. Spec 007 changes the motor: do the liquid results hold? | new | 3.10 vs 2.97 rad/s; drift 1.5 vs 4.2 µm/s; spread 0.04 vs 0.15 mm; unequal 13.1 s; odd ring breaks; `comparison.png` | journal entry 7, `results/2026-12-02-armature-reruns/` |
| 4-results | What we measure in the self-oscillating state | new | θ_i, s_i, frequency, amplitude, angle trend, S_max, ⟨S_max⟩, antiphase share | `results/README.md` Measures |
| 4-results | 8. Self-oscillating rings of 6, 10 and 12 units | new | `theta_neighbours.png` or frames; antiphase 99.9 to 100 %; ±1.0 / ±1.3 rad; spread 0.03, 0.16, 0.33 mm | journal entry 8, results README |
| 4-results | 8. Against the paper's fig. 6 | new | `phase_portraits.png`; 1.03 Hz, 5.8 rad/s match; amplitude 15 % low; saturation; sign hold | journal entry 8, results README |
| 4-results | The magnet pairs move: how we measure it | new | new diagram; angle about P_i; 1° = 0.54 mm; why a slope | `results/README.md` Measures, entry 9 README |
| 4-results | 9. What drags the pairs? | new | `offset.png`; variants table; doubles per dt halving | journal entry 9, results README |
| 4-results | 10. With the clutch, the offset converges | new | `convergence.png`; 0.043 / 0.042 / 0.042; a·ω + b·sgn(ω) fit; cycle under 1 % | journal entry 10, spec 008 Review |
| 4-results | 10. The pairs ring at 17.5 Hz | new | `mechanism.png`, `spectrum.png` or zoom frames; 4.7 mrad rms, 0.14 mm; same at every dt and 10 kHz | journal entry 10, results README |
| 4-results | Where the ringing comes from: controls | new | `vibration_controls.png`; 0.15 mrad without torsion; losses 2 to 45 %; left unfixed, no tuning | journal entry 10, `specs/IDEES.md` |
| 4-results | Where we stand | new | 1b holds 20 s; ground converges; open questions; questions for the supervisor | `docs/roadmap.md`, decisions 2026-12-02 to 05, `specs/IDEES.md` |

About 31 rows: 8 revisions, 23 new slides (1 divider).

## Figures

New images in `slides/img/`:

- `paper_fig6_self_oscillating.png`: panels A to C of fig. 6, cropped from
  page 6 of `references/scirobotics.adh4130.pdf`, rendered at 4× with macOS
  PDFKit (a scratch Swift script), crop (340, 470, 2095, 2140) px, halved.
  The source is cited under the slide.
- Copies of figures already versioned in `results/`:
  `frustration_comparison.png` (entry 6 `comparison.png`),
  `armature_reruns_comparison.png` (entry 7), `osc_theta_neighbours.png`
  and `osc_phase_portraits.png` (entry 8), `offset_causes.png` (entry 9
  `offset.png`), `clutch_convergence.png`, `clutch_mechanism.png` and
  `pair_vibration_controls.png` (entry 10).
- `offset_definition.png`: a new diagram of the magnet pair offset, drawn
  from the default geometry. The plan put its script in
  `results/2026-12-04-magnet-offset-ground-torsion/analysis/`, but the
  edit guard refuses new `.py` files outside a feature branch, so the
  script is kept here instead. Run it with the `chrono` env:
  `python offset_diagram.py slides/img/offset_definition.png`.

```python
"""Diagram of the magnet pair offset, drawn from the default parameters.

R = 35 mm (shell), magnet diameter 8 mm, so the magnet centre sits on a
31 mm circle (Parameters.magnet_radius). The offset is the angle, about the
centre of unit A, between A's active magnet and the line of centres A -> B
(results/README.md, Measures). The angle is exaggerated to be visible.
"""
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle

R = 35.0             # mm
D_MAG = 8.0          # mm
R_MAG = R - D_MAG / 2  # 31 mm
PHI = math.radians(12)  # exaggerated offset

out = sys.argv[1]
fig, ax = plt.subplots(figsize=(8.0, 4.6), dpi=150)
A = (0.0, 0.0)
# B placed so that B's free magnet touches A's active magnet
a_mag = (R_MAG * math.cos(PHI), R_MAG * math.sin(PHI))
B = (2 * R, 0.0)
# B's free magnet: on B's 31 mm circle, touching A's active magnet
best = None
for k in range(20001):
    t = math.pi - 0.5 + k * 1e-3 / 20
    p = (B[0] + R_MAG * math.cos(t), B[1] + R_MAG * math.sin(t))
    err = abs(math.dist(p, a_mag) - D_MAG)
    if best is None or err < best[0]:
        best = (err, p)
b_mag = best[1]

for c, name, col in ((A, "A", "#cfe0f3"), (B, "B", "#fde2cf")):
    ax.add_patch(Circle(c, R, fc=col, ec="#555555", lw=1.2))
    ax.text(c[0], c[1] - 8, name, ha="center", va="center", fontsize=15, weight="bold")
    ax.plot(*c, "k.", ms=6)

for c in (A, B):
    ax.add_patch(Circle(c, R_MAG, fill=False, ls=":", ec="#888888", lw=1))
ax.text(0, -24, "magnet circle, r = 31 mm", fontsize=9, color="#555555", ha="center")

ax.plot([A[0], B[0]], [A[1], B[1]], "k--", lw=1)
ax.text(B[0] + 2, -5, "line of centres", fontsize=10)
ax.plot([A[0], a_mag[0]], [A[1], a_mag[1]], color="#c8102e", lw=1.5)
ax.plot([B[0], b_mag[0]], [B[1], b_mag[1]], color="#1f5fa8", lw=1.2, ls="-.")

ax.add_patch(Circle(a_mag, D_MAG / 2, fc="#c8102e", ec="k", lw=0.8, zorder=5))
ax.add_patch(Circle(b_mag, D_MAG / 2, fc="#1f5fa8", ec="k", lw=0.8, zorder=5))
ax.text(a_mag[0] - 6, a_mag[1] + 8, "active magnet of A", fontsize=9, color="#c8102e", ha="right")
ax.text(b_mag[0] + 6, b_mag[1] + 8, "free magnet of B", fontsize=9, color="#1f5fa8")

ax.add_patch(Arc(A, 34, 34, theta1=0, theta2=math.degrees(PHI), color="#c8102e", lw=2))
ax.text(19.5, 0.6, "φ", fontsize=14, color="#c8102e")

ax.text(35, -14, "magnet moves r φ along its circle:\n1° ↔ 31 mm × π/180 = 0.54 mm", fontsize=10, ha="center",
        bbox=dict(fc="white", ec="#999999", lw=0.6), zorder=6)

ax.set_xlim(-40, 112)
ax.set_ylim(-40, 40)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Magnet pair offset φ (angle exaggerated)", fontsize=12)
fig.tight_layout()
fig.savefig(out)
```

Planned but dropped: frames of `pair_zoom.gif` (the mechanism figure
carries the slide), `osc6_2v_frames.png` and `spectrum.png` (see Review).

## Review

Independent review by a separate agent (2026-12-08), on the uncommitted
slides, the update file and the rendered PNGs. Fifteen findings, all
checked against the sources:

1. **A stray block on "8. Against the paper's fig. 6"**: a botched
   replacement left an old table and two bullets after the columns, which
   overflowed the footer; its "15 % more" was also wrong (1.2 / 1.01 is
   19 % more). Confirmed. Removed; "15 % below" now sits in the table, as
   in the journal.
2. **ζ given for the wrong rotor** on the armature slide (ζ ≈ 3 and 0.1
   hold at α = −0.9, not for the fig. 8F rotor). Confirmed; the bullet now
   names G = 1 N·m/rad and α = −0.9.
3. **The diagram script was not kept.** Confirmed; kept in this file (see
   Figures), since the edit guard blocks `.py` files on `main`.
4. **Overclaim on "What happens in one run"**: only entries 7 to 10 keep
   their scripts. Confirmed; the note says "since journal entry 7", and
   `results/README.md` (Measures) no longer says the scripts are not in the
   repo.
5. **"Where we stand" had no next step and no decision to ask.**
   Confirmed (journal entry 8, Next). Added a Next line and the question
   whether 20 s is enough for step 1b.
6. **The armature slides came before the eq. 2 slide they rely on.**
   Confirmed; the eq. 2 slide now comes right after "v1 The motor".
7. **The ground torsion slides interrupted the friction slides and came
   before "Contacts"**, and "What acts…" did not point to them. Confirmed;
   moved after "Contacts", and "What acts…" (revised) points to them.
8. **The frames image of entry 8 was unreadable.** Confirmed; dropped, the
   θ plot carries the slide.
9. **`pair_spectrum.png` was unused.** Confirmed; deleted (a copy of
   `results/2026-12-05-ground-torsion-clutch/spectrum.png`).
10. **17.5 Hz in the title, 18 Hz in a bullet.** Both are in the source;
    the bullet now says the peak "stays near 18 Hz" at 10 kHz sampling,
    the point being that it is no aliasing.
11. **1-context naming.** Confirmed; "Target 1: the active liquid state"
    (revised), and "convergence to these states" in "Our approach".
12. **"slides along the rims"** suggested slip. Confirmed; "moves a little
    along the rims", as in the journal.
13. **Missing history and authors** (tanh torque was the plan of
    2026-12-04; ε and the binding shafts were found while implementing).
    Confirmed; one clause each.
14. **Review finding 5 of spec 007 missing** on "How spec 007 was
    checked". Confirmed; added under "Left as is".
15. **The < 1 % on the clutch slide** is the ring of 6 at 3.25 V.
    Confirmed; said so.

All four decks were rendered again after the fixes; no slide overflows.

## Result

Slides written (all dated 2026-12-08):

- **1-context**: new "Target 2: the self-oscillating solid state";
  revised "Our approach", "Target 1: the active liquid state", "Roadmap".
- **2-model**: new "A closed-loop motor mode: eq. 2", "v2 The motor gets
  its armature inertia", "How the armature is built", "What the armature
  changed, in every mode", "Making eq. 2 run in a ring: the sign",
  "Voltage, current and torque limits", "How spec 007 was checked",
  "v1 Ground torsion: the spinning friction grows as 1/dt", "v2 Ground
  torsion: one clutch per unit"; revised "v1 The motor", "What acts
  between two units, and with the ground", "One time step", "Where the
  numbers come from", "What the model leaves out".
- **3-architecture**: new "v4 Specs 007 and 008: motor modes and 1D
  shafts"; revised "What happens in one run", "How we work".
- **4-results**: new "6. Does the simulator ever produce disorder?", the
  divider "Step 1b", "7. With the armature, do the liquid results hold?",
  "What we measure in the self-oscillating state", "8. Self-oscillating
  rings of 6, 10 and 12 units", "8. Against the paper's fig. 6", "The
  magnet pairs move a little: how we measure it", "9. What drags the
  pairs?", "10. With the clutch, the offset converges", "10. The pairs now
  ring at about 17.5 Hz", "Where the ringing comes from: the controls",
  "Where we stand"; revised "Step 1a: where we stood on 2026-12-01" (the
  old "Where we stand").

Changes from the plan: the order of the model deck (review findings 6 and
7); "What we measure" left as it was (the oscillation measures have their
own slide); no frames on the entry 8 slide.

Every item of `slides/TODO.md` was taken and removed from it. The
Storyline and the Coverage table of `slides/README.md` are rewritten.
Left for a later update: condensing the model deck if it proves too long
(Victor, 2026-12-08).
