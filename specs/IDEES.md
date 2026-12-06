# Ideas backlog

Things to handle later. When one is scheduled, it becomes a spec and is
removed from this list. This file is only a to-do list: a decision about an
idea (put on hold, dropped, and why) goes to `docs/decisions.md`, so that it
is not lost when the idea leaves this list.

## Roadmap step 1 (synchronized liquid state)

- Long-run metrics for step 1: ring shape, alternation of rotor directions,
  sum of rotor speeds.
- Differentiated rim friction from Hugo's branch `origin/granulobot-research`
  (`frottement_jantes` in `granulobot_physics.py`): low steric friction
  (0.05), high friction (1.0) when facing magnets are engaged, blended by an
  engagement weight. Exploratory values, no source yet. Planned as spec 010,
  after 006; compare against his `reference_alternee` run. On hold since
  2026-11-24: why, when to bring it back and how to test it are in
  `docs/decisions.md` ("Hugo's rim friction model on hold").
- More than 26 units (spec 006 caps N at 26). The cap only comes from the
  names A..Z (`chr(65 + i)`). Lifting it needs names AA, AB, ... and a
  separator in the pair keys (`A-B_distance_m`, `max_overlap_m`): with plain
  concatenation, A+AB and AA+B both give `AAB`. Nothing reads those keys back,
  so `make diag` and `make replay` stay compatible. The real limit is then the
  cost (magnet pairs grow as N squared, see Performance below) and the ground
  size (`ground_width = 2 m` fits about 85 units).

## Roadmap step 1b (self-oscillating state)

- Losses that damp the magnet pair vibration (found 2026-12-05, spec 008).
  - **What happens.** In the self-oscillating ring, the rotor + shell
    assemblies rock in the lab frame at about 17.5 Hz, at 4.7 mrad rms
    (0.14 mm at the magnet). The pair contact force swings by about 4 N.
  - **What excites it.** At each reversal the shells stick to the ground
    for about 25 ms. When they break free the other way, the ground torque
    on every shell flips from +limit to −limit within a few milliseconds.
    The pairs carry that torque from unit to unit, so their equilibrium
    offset jumps (from about −0.3° to +0.2°). With almost no damping, they
    overshoot (+0.65°) and ring around the new equilibrium until the next
    reversal. Figure `mechanism.png` and the slow-motion `pair_zoom.gif` in
    `results/2026-12-05-ground-torsion-clutch/` show this.
  - **Why nothing in the model damps it.**
    - The motor and the eq. 2 controller only act on the rotor-shell angle,
      which barely moves in this mode.
    - The sliding ground torsion is a constant torque: it shifts the
      equilibrium of the pairs but takes no energy out of the oscillation
      around it, since the sliding direction does not change.
  - **Why it is absent before the first reversal (hypothesis, not
    checked).** At the start, the ground torque rises smoothly up to the
    limit, so there is no step. The first step comes at the first reversal.
  - **Role of `mu_ground`.** The step is 2·μ_ground·M·g·(2R/3), so it is
    proportional to μ_ground: a less grippy support would kick the pairs
    less, but would still leave the mode undamped. μ_ground (0.10) is an
    estimate and also sets the cycle, the pair offset and the ring
    behaviour. Lowering it to hide the vibration would be tuning; it changes
    only with a measured value of the real support. A μ_ground sweep was
    judged unnecessary on 2026-12-05: `vibration_controls.png` already shows
    that the vibration comes from the ground torsion.
  - **Controls run (4 s, dt = 1e-4 s, kept in
    `results/2026-12-05-ground-torsion-clutch/`, journal entry 10):**
    - Same at every dt, and at 10 kHz sampling: it is not numerical.
    - Gone without the ground (0.16 mrad), without the ground torsion
      (0.15 mrad) and in the liquid ring. Unchanged when the ground keeps
      only its torsion (4.6 mrad).
    - Partly damped by:
      - `free_viscosity` × 10: 2.7 mrad;
      - `mu_shells` = 0: 2.6 mrad;
      - `rotation_damping` = 6e-5 N·m·s/rad: 3.2 mrad;
      - `mu_magnets` = 0.3: 3.5 mrad.
    - The limit cycle does not change.
  - **Before spec 008.** The spurious viscous ground torsion hid it: 1.7 mrad
    at dt = 1e-4 s, 3.4 mrad at 2.5e-5 s.
  - **What is missing.** The real robot surely has losses that the model
    lacks: magnet contact hysteresis, bearings, gears, a ground contact that
    is not ideal Coulomb. To add the right one, measure it first. For
    example, a ring-down test (flick a coupled pair, film it at high speed,
    measure the decay), or ask the supervisor whether the real pairs
    vibrate. Picking a damping value until the GIF looks smooth would be
    tuning, not modelling.
  - **Next.** Planned for the session after the slides of the week
    (decided 2026-12-05): find the real loss that damps this mode.

## Running many configurations

- Batch runs: give several parameter files (or a sweep over one parameter)
  and get one run per configuration, each output named after its config so it
  can be found again, plus an index of what was run. Today this needs one
  `make sim NAME=x ARGS="--params configs/x.json"` per file, named by hand,
  and a reused NAME silently overwrites the previous run. A NAME with a dot
  is cut at the dot (`NAME=x/mu_ground_0.05` writes `x/mu_ground_0.csv`, and
  the log still prints the full name), so two runs can overwrite each other
  (found 2026-12-04). `scripts/campaign.py`
  does batches, but its scenarios are hard-coded in Python. Victor wants this
  after spec 005 (2026-11-24).

## Later steps

- Self-organizing control u_i = |u| sgn(dθ_i/dt) (eq. 7) for step 2.
- Full feedback law U = u - (αη0/k)dθ/dt - (G/k)θ (eq. 2) for the
  self-oscillating solid.
- Static vs kinetic friction (stick-slip) on steric contacts.
- Switch the defaults to the paper's dimensions (r = 24 mm).
- Performance for 2 to 5 min runs at dt = 1e-5 s: magnetism computed in pure
  Python over all magnet pairs at every step (vectorize, or use a neighbour
  cutoff).
