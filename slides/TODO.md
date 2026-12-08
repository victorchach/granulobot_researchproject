# Slides backlog

What is still to present, or to fix, in the decks. Anyone can add an item at
any time: `keep-result` adds one for each new journal entry, `feature` one
for each merged spec that changes the model or the architecture, and the
developers add their own requests and the supervisor's remarks. An item
leaves this list when a slide update (`updates/`) covers it; the update
records which items it took.

One bullet per item: **deck**, what to show, its source, the date it was
added, and notes (requests on the content, figures to use).

## 1-context

- **Roadmap slide: revise.** Step 1 is now 1a (liquid state, validated on
  2026-12-01) and 1b (self-oscillating state, holds 20 s for N = 6, 10, 12);
  step 2 applies to both regimes. Source: `docs/roadmap.md`,
  `docs/decisions.md` (2026-12-01). Added 2026-12-08.
- **New target slide: the self-oscillating solid state** (paper fig. 6,
  eq. 2), after the liquid-state target slide. Source: `docs/roadmap.md`
  step 1b, the paper. Added 2026-12-08.

## 2-model

- **Spec 007: the eq. 2 controller (`--mode oscillator`).** G, α, the sign
  update, the sign hold during the start ramp, why a rotor at rest does not
  start on its own. Source: `specs/007-self-oscillation/spec.md` (with its
  Review), `specs/007-self-oscillation/probes/`. Added 2026-12-08.
  Victor's request (2026-12-02): very detailed. Every choice, by him or by
  the agent, how it was made, the alternatives rejected and the evidence;
  several slides per decision rather than one summary.
- **Spec 007: the motor armature inertia.** A 1D shaft geared to the rotor
  (β = 379, J_m = 1e-7 kg·m²), in every mode; why it is needed, the shaft
  prototypes tried (solver, shaft inertia, time step). Source: spec 007,
  `docs/decisions.md` (2026-12-02), `specs/007-self-oscillation/probes/`.
  Added 2026-12-08. Same level of detail as above.
- **The electrical limits: 6 V supply and 0.4 A current cap.** The 6 V
  has a source, the 0.4 A is an estimate; the self-oscillation cycle sits
  on them 58 to 66 % of the time. Source: `docs/decisions.md` (2026-12-02),
  journal entry 8. Added 2026-12-08.
- **Spec 008: the ground torsion as a 1D clutch.** Why the NSC spinning
  friction failed (the normal reaction grows by about k ω, with
  k·dt ≈ 2.5 µN·s per rad/s), the exact Coulomb limit μ M g 2R/3, PSOR
  only. Source: `specs/008-ground-torsion/spec.md`, `docs/decisions.md`
  (2026-12-05), `specs/008-ground-torsion/probes/`. Added 2026-12-08.
- **Revise the model slides that spec 007 and 008 made out of date:**
  "The motor" (armature, voltage and current limits), "What acts between
  two units, and with the ground" (ground torsion), "Where the numbers come
  from" (G, α, J_m, current cap), "What the model leaves out" (it says "no
  gearbox inertia"; add the missing damping of the magnet pair mode).
  Added 2026-12-08.

## 3-architecture

- **Specs 007 and 008 in the code.** One voltage function per motor mode,
  `add_armature`, `add_ground_torsion`. Decide whether it is a new version
  tag (v4) or a revision of the v3 slides. Source: `docs/architecture.md`,
  specs 007 and 008. Added 2026-12-08.
- **Hugo's specs 008 and 009 not merged.** Why, and what we keep from them.
  Source: `docs/decisions.md` (2026-12-04). Added 2026-12-08.
- **"How we work": the slides workflow.** Backlog, updates, coverage
  table. Source: `.agents/skills/slides/SKILL.md`, `docs/decisions.md`
  (2026-12-08). Added 2026-12-08.

## 4-results

- **Journal entry 6: frustration tests** (wrong signs, unequal motors, odd
  ring). Source: `results/2026-11-30-frustration-tests/`. Added 2026-12-08.
- **Journal entry 7: the kept runs rerun with the armature inertia.**
  Source: `results/2026-12-02-armature-reruns/`. Added 2026-12-08.
- **Journal entry 8: self-oscillating rings of 6, 10 and 12 units**, and
  the comparison with the paper's fig. 6 (frequency, speed, amplitude 15 %
  low). Source: `results/2026-12-02-self-oscillating-rings/`.
  Added 2026-12-08.
- **Journal entry 9: the magnet pair offset follows the ground torsion and
  is not converged in dt.** Source:
  `results/2026-12-04-magnet-offset-ground-torsion/` (`offset.png`).
  Added 2026-12-08. Victor's request (2026-12-04): explain the measure.
  The offset is the angle, about the unit's centre, between the active
  magnet and the line of centres. Why an angle: the magnet sits on a 31 mm
  circle, so 1° is 0.54 mm. Why its slope (° per rad/s of rotor speed)
  rather than its peak.
- **Journal entry 10: the clutch converges, and the pairs ring at
  17.5 Hz.** Source: `results/2026-12-05-ground-torsion-clutch/`
  (`convergence.png`, `mechanism.png`, `spectrum.png`,
  `vibration_controls.png`, frames of `pair_zoom.gif`). Added 2026-12-08.
  Show the mechanism (the ground torque flips when the shells break free
  after a reversal) and the controls.
- **Revise "What we measure".** Add the measures defined since 2026-12-01
  in `results/README.md` (oscillation frequency and amplitude, S_max,
  antiphase share, magnet pair offset). Added 2026-12-08.
- **Revise "Where we stand"** for step 1b, with the open question of the
  real loss that damps the 17.5 Hz pair mode, and the questions for the
  supervisor. Source: `docs/roadmap.md`, `specs/IDEES.md` (step 1b).
  Added 2026-12-08.
