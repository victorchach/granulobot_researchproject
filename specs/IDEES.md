# Ideas backlog

Things to handle later. When one is scheduled, it becomes a spec and is
removed from this list. This file is only a to-do list: a decision about an
idea (put on hold, dropped, and why) goes to `docs/decisions.md`, so that it
is not lost when the idea leaves this list.

## Roadmap step 1 (synchronized liquid state)

- Long-run metrics for step 1: ring shape, alternation of rotor directions,
  sum of rotor speeds.
- Differentiated rim friction from Hugo's branch `origin/granulobot-research`
  (kept as the tag `archive/hugo-granulobot-research`)
  (`frottement_jantes` in `granulobot_physics.py`): low steric friction
  (0.05), high friction (1.0) when facing magnets are engaged, blended by an
  engagement weight. Exploratory values, no source yet. Was pencilled in
  as spec 010, a number Hugo's vertical ring has since taken; compare against his `reference_alternee` run. On hold since
  2026-11-24: why, when to bring it back and how to test it are in
  `docs/decisions.md` ("Hugo's rim friction model on hold").
  The exact law, so that it survives the branch (`frottement_jantes`,
  `03_Simulation_PyChrono/granulobot_physics.py`, French names):
  - per contact between shells a and b, μ = μ_s + w (μ_m − μ_s), with
    μ_s = 0.05 (`mu_sterique`), μ_m = 1.0 (`mu_magnetique`), checked
    μ_m ≥ μ_s;
  - w = max over magnet pairs (one magnet of a on the side facing b, one
    of b on the side facing a, axial overlap below the magnet thickness,
    attracting each other) of s(lateral offset of a's magnet / magnet
    radius) · s(same for b) · s(surface gap / 1 mm), where
    s(x) = 1 − 3x² + 2x³ on x in [0, 1] (smoothstep, 1 at 0, 0 at 1);
  - the 1 mm range is `portee_engagement_magnetique`, an estimate;
  - w = 0 (so μ = μ_s) when the shells are farther apart than twice the
    collision envelope, or when magnetism is off; with the option off, the
    uniform `mu_robots` is used. Only the Coulomb limit changes: no extra
    force, gear constraint or rolling resistance.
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
  - **Lead: gearbox backlash (2026-12-11).** Another student of the
    supervisor suggested that the play in the real gearboxes absorbs the
    vibration. What the kept 10 kHz run (`osc6_fast_extract.csv`) says
    about it:
    - In the mode, the shell and the active rotor rock together (4.5 mrad
      rms each at 17.5 Hz). Their relative angle, the one the gearbox sees,
      moves only 0.39 mrad rms (0.02°).
    - They move as one block because the armature, seen through the
      379:1 gearbox, weighs β²·J_m = 0.0144 kg·m² on that relative angle.
      J_m = 1e-7 kg·m² is an estimate still to confirm (spec 007).
    - Holding them together takes an oscillating gearbox torque of about
      0.064 N·m rms, on top of a motor torque of about 0.29 N·m in mean
      absolute value. The motor torque changes sign only at the reversals
      (1.67 per second, as many as the reversals).
    - So, with backlash, the gearbox would mostly stay pressed on one flank
      during the ringing and would cross its play at each reversal, which is
      when the ground torque kicks the pairs. Backlash would mainly change
      how the mode is excited, and it would let the rotor move on its own
      inside the play. Whether it damps the ringing depends on the impacts
      at the ends of the play; it is not a damper by itself.
    - To know: the gearmotor reference and its measured play at the output,
      and whether the real pairs vibrate (high-speed video).
    - A second source of play (Victor, 2026-12-15): on the real robots the
      active rotors work loose on the motor shaft and are tightened again
      between experiments. The paper only says that the rotor is held on
      the shaft by two screws that adjust its parallelism. A loose rotor
      adds play between the rotor and the shell, like gear backlash, and may
      be larger and vary from run to run.
  - **More findings (2026-12-15, same kept runs, no new simulation).**
    - The pair contact unloads. Around one reversal in the 10 kHz run, the
      contact force on rotor A's magnet drops from 8.7 N to 0 N several times
      (+25, +30, +40 and +80 ms after the reversal). The ringing is closer to
      a rattle of the pair than to a small linear oscillation. Entry 2 had
      already seen magnets in contact only 25 % of the time at dt = 1e-5 s.
    - The excitation is small and the mode is soft. The ground torsion limit
      is μ M g 2R/3 ≈ 2.2e-3 N·m, about 1 % of the mean motor torque, yet its
      flip moves the pair by about 0.5°.
    - The current cap (0.4 A, an estimate) is not the cause: it acts in the
      first 40 ms after a reversal only (6 % of the time overall). The
      voltage sits at the 6 V limit 65 % of the time, so the passive
      back-EMF damping η0 ≈ 0.23 N·m·s/rad acts in full on the rotor-shell
      angle. It cannot damp the mode because that angle barely moves in it.
    - Where a loss must act. The mode is the units rocking against their
      neighbours; the spring is the pair, the mass the unit's rotation. A
      loss on the shells' rotation in the lab, strong enough to damp the
      mode, would also brake the limit cycle (see the result README). A loss
      on the relative motion at the contacts (pair offset, micro-slip, the
      gear play) would not, since the cycle rolls the shells on each other.
    - Differences with the real unit on that path (paper, Materials and
      Methods): the magnets turn freely on their own shaft with ball
      bearings, while the model fixes them to their rotors; the N20 gearbox
      (379:1) has play and dry friction with static > kinetic (main text),
      while the model has a rigid ratio and a tanh-smoothed friction; the
      paper models a unit as first order, without inertia (eq. 1).
    - Not measurable from the paper's movies: they are 24 fps, below twice
      17.5 Hz. Each real unit has a 6-axis IMU: in the model the shell
      rate rings at about 0.5 rad/s rms (≈ 29 °/s) at 17.5 Hz, which a gyro
      logged at 100 Hz or more would see.
    - It does not depend much on the voltage (runs `runs/loss/osc6_1V`,
      `osc6_2V`, 4 s, dt = 1e-4 s, local only so far): 3.3 / 3.2 / 4.7 mrad
      and a shell rate of 22 / 21 / 33 °/s rms at 12–25 Hz for 1 / 2 /
      3.25 V. The pair force is below 0.5 N 28 to 35 % of the time at every
      voltage. Any self-oscillating ring with reversals should show it, so a
      measurement at the paper's 1 or 2 V is enough.
    - The model has no contact damping parameter. `rolling_resistance`
      requires `spinning_resistance`, which has the 1/dt artefact of entry 9.
    - All the numbers above use the prototype dimensions (R = 35 mm). With
      the paper's unit (spec 009, 2026-12-16), the vibration remains but is
      about half as large and a little faster: 2.0 mrad rms, peak near
      20 Hz, shell rate about 15 to 22 °/s rms at 12–25 Hz, at 3.25 V. The
      stronger magnets keep the pair loaded: force below 0.5 N 1 % of the
      time instead of 35 %, so the "rattle" of the prototype is gone.
      Results in `specs/009-paper-dimensions/spec.md`.
  - **Measurement asked (2026-12-15).** Victor asked the supervisor's
    student (also named Hugo) for the following; he expects to send it by
    the end of that week. Victor offered to come to Inria to run it with
    him.
    1. An even ring (6 or 10 units) flat on the table, self-oscillating with
       the fig. 6 settings: |u| = 2 V (or 1 V), G = 1 N·m/rad, α = −0.9,
       synchronised start with alternating signs; at least 10 s of steady
       state.
    2. On one or two neighbouring units: the gyro about the unit's axis at
       100 Hz or more (range at least ±500 °/s), with the encoder θ and the
       commanded voltage on the same clock.
    3. The same in the liquid state (open loop, alternating ±|u|, G = α = 0)
       as a control: the model predicts no vibration there.
    4. The exact N20 reference, and the gear play at the output: motor off,
       shell held, active rotor turned by hand between the two points where
       the teeth catch; angle from photos or millimetres at the magnet. On a
       freshly tightened rotor, plus, if easy, the play of a loosening rotor
       and how often rotors need tightening.
    - What to compare: with the paper's unit (spec 009), the model shows a
      ripple of about 15 to 22 °/s rms near 20 Hz on the shell rate after
      each reversal at 3.25 V (`runs/spec009/`, local). The figure sent with
      the request (`runs/loss/vibration_vs_voltage.png`, 20 to 30 °/s near
      17 Hz) used the prototype dimensions. The simulation will be
      rerun with the exact settings used.
    - Then decide: no vibration on the real ring means a loss is missing;
      try free-spinning magnets first (documented in the paper, no new
      parameter), gear play second (needs the measured play). A real
      vibration means nothing to fix.
  - **Next.** Wait for the measurement (decided 2026-12-15); meanwhile
    roadmap step 2 starts with the liquid state.

## Numerical issues

- Drift on the ground at dt = 1e-5 with the paper unit (found 2026-12-16,
  while testing spec 011). Without motors, the regular 6-unit ring slides as
  a block in +y at a steady ~11 mm/s from ~0.02 s: 0.9 mm in 0.1 s (3 units:
  2.1 mm). The shells turn about -1 deg and the free rotors about +1.7 deg.
  It does not happen at dt = 5e-5 or 2.5e-5 (under 0.05 mm, just the gap
  closing), nor at dt = 1e-4 over 0.5 s. With the prototype dimensions
  (`configs/prototype_hugo.json`) it is only 0.056 mm, so spec 009 made it
  visible. It comes from the ground contact: 0.14 mm with no ground, 0.33 mm
  with `contact_recovery_speed = 0.1` instead of 10 m/s, 53 mm with
  `ground_model = 'bullet'`; a tighter solver tolerance (1e-12, 5000
  iterations) changes nothing. The ring scenarios run at dt = 1e-4, so
  they are not affected, but the default dt is 1e-5. Next: look at the
  central ground contact and the ground clutch at small dt (recovery speed,
  compliance, contact point under the eccentric free rotor); then decide
  whether to lower the recovery speed or change the default dt.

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

## Roadmap step 2 (realistic starts, decisions 2026-12-28)

- **Unequal α per unit.** The paper's Fig. 6E uses αi in [−0.9, −0.6]:
  the units still self-organise but lose synchronisation. Today
  `damping_parameter` is a single value; a per-unit list (like
  `target_voltages`) is a small spec.
- **Staggered switch-on.** Switch the units on at slightly different
  times, as a real global command may do. The voltage schedule of spec 015
  can already hold a unit at 0 V, but a unit at 0 V in the first entry
  always takes the + sign in `oscillator` mode, and the start ramp is
  global. A small spec: a per-unit switch-on time with its own sign.
- **Unequal motors.** Unequal |u| per unit works today through
  `target_voltages` (entry 6 tried ±15 % on the liquid ring); unequal
  friction Γf per unit would need a spec.

## Later steps

- An external hit to switch the ring between states (Hugo's specs 008
  and 009, branch `feature/009-external-pulse`, kept as the tag
  `archive/hugo-009-external-pulse`, not merged: decisions
  2026-12-04). Hugo's next experiment there (2026-11-30): vary the
  alternating voltage amplitude while keeping the same pulse, layout and
  numerical settings, and compare shape error, attachment gaps and rotor
  speeds; voltage changes the motor torque and the contact loads as well as
  the rotation speed. Separate the amplitude effects from the time-step
  sensitivity.
- Static vs kinetic friction (stick-slip) on steric contacts.
- Performance for 2 to 5 min runs at dt = 1e-5 s: magnetism computed in pure
  Python over all magnet pairs at every step (vectorize, or use a neighbour
  cutoff).

## Locomotion on a floor (Hugo, spec 012 branch)

Brought over from `feature/012-floor-locomotion` (2026-12-27, kept as the
tag `archive/hugo-012-floor-locomotion`) on 2026-12-28; the floor model
itself is on `main` since spec 014. Hugo keeps
the motor limit at ±1.7 V for these ideas. No classifier or adaptive drive
has been tested.

- **Can each unit use its own motion to choose a drive?** Hugo cites Wang
  and Li (2025), Eq. 1 and Fig. 7 (https://doi.org/10.1002/advs.202509389;
  not checked on our side): a flexible arm transforms the input
  mechanically, and a weighted sum of measured displacements identifies
  tools and hammer orientations. Try the same principle on the ring.
- **Which unit landed?** Start from the rolling trials (journal entry 12).
  Fit a linear score to recent local acceleration, integrated shell rate,
  relative rotor speed and applied voltage. Label the unit's own first
  arrival +1 and transmitted shocks −1; use rim clearance only to label
  the examples. Keep whole trials and drive patterns aside for testing.
  Count missed arrivals, extra triggers and delay, and compare with the
  acceleration-only rule. A separate test must include gentle landings
  below 3 g and quiet intervals. Needs spec 013 (accelerometer, postponed).
- **How much grip is available?** Run the same short probe on floors with
  different `mu_floor`, with and without slip, and check whether the
  on-board signals tell the surfaces apart when the probe barely slips.
- **Which drive works?** Compare a fixed schedule with periodic drives at
  opposite phase lags (try ±120° for six units), from matched starts on
  each surface. Record forward speed and pair separation. If the best drive
  changes with grip, test whether the sensor score can pick it on unseen
  runs, against the best single fixed drive across all surfaces.
- **Set the voltage limit explicitly** in feedback runs: a 1.7 V bias
  alone does not bound the feedback term of eq. 2.
