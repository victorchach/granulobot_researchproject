# Roadmap

Agreed at the team meeting that reviewed `test_3_granulobots.gif`
(late October 2026). The reasons are in `decisions.md`.

## Where we stand (2026-12-28)

The path so far, in order (details in the sections below, the journal and
`decisions.md`):

1. **Step 1a, liquid state: validated** (meeting of 2026-12-01). The ring
   of 6 keeps its synchronised state for 300 s; the supervisor accepted
   the small drift and flattening (entries 2 to 7).
2. **Step 1b, solid state: holds, with one open model question.** Eq. 2
   and the armature (spec 007) reproduce fig. 6 at 2 V (entry 8). The
   magnet pairs first moved because of a numerical artefact, the ground
   spinning friction, which did not converge in dt (entry 9; fixed by the
   clutch of spec 008). Then they rang at 17.5 Hz, because nothing in the
   model damps their rocking (entry 10). With the paper's unit instead of
   the approximate prototype dimensions (spec 009) the ringing is half as
   large. It is accepted for now. A gyro measurement on the real robots,
   asked of the supervisor's student (also named Hugo) on 2026-12-15,
   should say which loss to add.
3. **Two tracks from the meeting of 2026-12-11.**
   - Victor: step 2, liquid state first. Spec 011 starts the ring from
     given centres, so that a top-view video of the real robots can be
     compared; from deformed starts the ring settles into two triangles,
     not the regular hexagon (entry 11).
   - Hugo: the suspended vertical ring, deformed by its weight (spec 010,
     paper Fig. 4B). Spec 010 stopped at review on 2026-12-11 with no kept
     result. Hugo then worked on floor locomotion (spec 012, entry 12),
     landing detection (spec 013) and random initial phases on the table
     (entry 13), on one branch, with one-off drivers that were not kept.
4. **Integration (2026-12-28).** Spec 014 turned 010 and 012 into one
   `scene` with a single gravity; spec 015 added the voltage schedule;
   the floor roll reruns from `main` (entry 14); the first step 2 runs on
   the rotor directions are kept (entry 15: eq. 7 corrects a wrong sign,
   eq. 2 does not correct a wrong phase at 3.25 V).

Open questions, in the order they block the work:

- **Drive voltage: answered (2026-12-29).** The real robots are usually
  driven between 0.5 and 2 V (Victor). The table runs used 3.25 V
  (decided 2026-12-01: more dynamics, realism not needed), outside that
  range; step 2 runs now use the real range. Entry 13 locks into antiphase
  at 1.7 V, while no wrong start recovers at 3.25 V in entry 15. At 1.7 V
  (entry 16) the liquid ring no longer breaks, but the solid wrong starts
  still do: the voltage is not the whole answer, and neither is the start
  ramp (entry 17).
- **Step 2**, reworded on 2026-12-28: from which realistic starts, and at
  which voltage, does the ring converge? Still open: the firmware's first
  sign at rest (unknown; ask the firmware subgroup or the supervisor). Both
  a global and a one-by-one switch-on exist on the real robots, so
  staggered switch-on is a realistic start. Then a convergence criterion
  that allows the two-triangle family, and the video of the real ring
  (reminder in one or two weeks, after the holidays).
- **Step 1b**: the gyro measurement of the pair vibration.
- **The suspended ring against Fig. 4B**: the scene exists (`suspended`,
  spec 014), but the question of spec 010 has no analysed result yet.
- **Locomotion**: official, but open-loop with hand-tuned timing; the ring
  stands still after each landing (entry 14). Driving it from a landing
  signal waits for spec 013 and for the real sensor.

## Step 1: start from a synchronized state and keep it

- Ring of 6 units laid out as a regular hexagon. Each unit's active magnet
  faces the free magnet of the next unit (A to B, ..., F to A).
- Target state: the active liquid state (paper, Fig. 4). The control is open
  loop with alternating biases, u_i = (-1)^i |u| (paper eq. 8), so that
  neighbouring rotors turn in opposite directions.
- Horizontal plane, units lying on a slippery support.
- Validated when, over a long run (2 to 5 min of simulated time):
  - the ring keeps its shape: pair distances stay stable and no unit
    detaches;
  - the rotor directions keep alternating;
  - the sum of the rotor speeds stays close to zero.
- Status (2026-11-25): the three criteria hold over 300 s at dt = 1e-4 s
  (`results/journal.md`, entry 4). The rotation regime is the same at
  dt = 1e-5 s, but the hexagon slowly flattens at both time steps, at a
  speed and along an axis that depend on dt (entry 5). Open: whether the
  shape is expected (compare with the real robots), and robustness.
- Robustness, first look (2026-11-30, entry 6): with motor voltages that
  differ by up to ±15 %, the directions still alternate, but after 12.9 s
  one active rotor leaves its magnetic notch and one contact slips. Wrong
  signs break the ring; an odd ring rubs at one contact. 20 s runs only.
  Rerun with the motor armature inertia (2026-12-02, entry 7): same for
  unequal motors and wrong signs, but the odd ring falls apart instead of
  rubbing; the liquid ring drifts and flattens three to four times less.
- **1a, liquid state: validated** at the 2026-12-01 meeting. The supervisor
  agreed to neglect the drift and the flattening (`decisions.md`).

### 1b: the self-oscillating solid state (next)

- Same idea, other regime (paper Fig. 6): with the feedback law of eq. 2
  (G > 0, α ≈ -0.9, |u| > u*), each rotor oscillates around its rest angle
  instead of turning continuously. On an even ring of identical units,
  neighbours oscillate in antiphase, the sum of the rotor speeds stays near
  zero and the contour stays still.
- Start from a synchronised state (rotors launched with alternating signs:
  a rotor at rest at its rest angle does not start on its own) and keep it,
  for several N (6, then 10 as in the paper, 12).
- Needs the eq. 2 controller: spec 007. The voltage stays at 3.25 V; the
  paper's values (G = 1.0 N·m/rad, |u| = 1 or 2 V) are needed at least once
  to compare with Fig. 6.
- Status (2026-12-02, journal entry 8): with spec 007, rings of 6, 10 and
  12 units hold the self-oscillating state for 20 s from a synchronised
  start (antiphase on 99.9 to 100 % of the samples, magnets in contact,
  contour still). At 2 V the frequency and rotor speed match fig. 6, the
  amplitude is about 15 % lower. The cycle is partly bounded by the
  electrical limits: the 6 V supply of the real robots (as in the paper)
  and the estimated 0.4 A current cap.
- Open (2026-12-11): the magnet pairs ring at 17.5 Hz after each reversal
  (journal entry 10, prototype dimensions; about 20 Hz and half as large
  with the paper's unit, spec 009). Victor looks for the real loss that damps it
  (`specs/IDEES.md`), then moves to step 2. Hugo works in parallel on the
  suspended vertical ring (spec 010, paper Fig. 4B). See `decisions.md`,
  2026-12-11.
- 2026-12-15: a measurement on the real robots was asked of the
  supervisor's student (`specs/IDEES.md`, step 1b, "Measurement asked").
  Results expected by the end of the week of 2026-12-15; Victor may go to
  Inria to help run it. Step 2 starts meanwhile.

## Step 2: from a transient regime to the synchronized state

- **The question (reworded 2026-12-28, `decisions.md`).** Starting the way
  the real robots start (at rest, switched on by a global command) and
  with the imperfections of a real start, which state does the ring reach,
  and how does that depend on the drive voltage? The answer is a map,
  start × voltage → converges, stays broken or falls apart, to compare with
  the paper's hysteresis (Fig. 6D) and with a video of the real ring. The
  earlier wording ("the ring must converge from any start") was stronger
  than the paper: in the solid state the paper reports two coexisting
  states over a range of |u|. Applies to both regimes of step 1.
- **Start ingredients**, from the cheapest: initial positions (done, spec
  011); initial signs (done at 3.25 V, entry 15); the drive voltage, 1 to
  2 V (no code); unequal |u| per unit (no code); unequal α per unit, as in
  Fig. 6E (small spec); staggered switch-on times (small spec); a hit after
  synchronisation (spec). Random initial rotor angles and speeds are
  dropped as a start: a real rotor starts at rest in its magnetic notch.
- **Next, when the work resumes**: the answers of 2026-12-29 settle the
  voltage (0.5 to 2 V) and the switch-on (global or one by one); the
  firmware's first sign at rest is still unknown. The sign patterns at
  1.7 V are done (entry 16), and so are the controls without the ramp and
  with unequal |u| (entry 17). Next: a `separate2` start on the real
  robots; then, if still needed, the small specs (α per unit, staggered
  switch-on).
- Liquid state: the paper's self-organizing control, u_i = |u| sgn(dθ_i/dt)
  (eq. 7). Self-oscillating state: eq. 2, all units switched on at t = 0
  (paper Fig. 6B).
- The synchronization metric is still to be chosen (candidate: <S_max> from
  the FFT of θ_i(t), as in the paper).
- Plan (2026-12-15, Victor): start with the liquid state, which has no
  reversals and so no 17.5 Hz pair vibration; the self-oscillating state
  follows once the real measurement of that vibration has settled the
  step 1b loss question (`decisions.md`, 2026-12-15).
  - What exists: eq. 7 is `--mode oscillator` with G = α = 0
    (`docs/model.md`); each unit's starting sign is the sign of its entry
    in `--voltages`. So starts with non-alternating signs (all the same,
    random patterns) need no code change.
  - Initial positions: spec 011 (2026-12-16) starts the units from a
    file of centres (`--layout`), for example taken from a top-view video
    of the real robots.
  - Finding (2026-12-16, journal entry 11): from a deformed start, the
    liquid ring of 6 does not return to the regular hexagon. It settles,
    with a time constant of 30 to 40 s, into a shape where A, C, E and
    B, D, F form two equilateral triangles whose sizes depend on the
    start; these shapes are neutral equilibria and the regular hexagon is
    one of them. So the "converged" criterion of the liquid state must
    allow for that family (proposed: the distance to the two-triangle
    shapes, `results/README.md`), and a top-view video of the real ring
    should show which shape it ends in.

- Sign patterns of the rotor directions (2026-12-28, journal entry 15):
  in the liquid state (eq. 7, 3.25 V), one odd unit or two blocks flip
  back to alternation at the end of the ramp and the ring holds; two
  separate same-sign pairs break one pair (the ring becomes a chain), and
  all units the same break the whole ring. In the self-oscillating state
  (provisional, 3.25 V), eq. 2 keeps each unit's initial phase and only
  the synchronised start holds. Controls without the ramp and at
  dt = 5e-5 s give the same breaks. Open: which pattern is realistic (it
  depends on the first sign the firmware takes at rest).
- The same patterns at 1.7 V (2026-12-29, journal entry 16): in the liquid
  state no ring breaks, but `same6` and `separate2` hold together without
  synchronising in 30 s, unlike the paper's report for eq. 7; in the
  solid state only the synchronised start holds, as at 3.25 V. So the
  voltage alone does not explain entry 13's lock.
- Frustration controls (2026-12-29, journal entry 17): without the start
  ramp no solid wrong start locks either (`half4` reaches 0.83 antiphase,
  then breaks at 35 s); with unequal |u| (±5 %, ±10 %) the liquid
  `same6` loses its symmetry but does not alternate, and `separate2`
  alternates only after the ring opens into a chain. In this model a
  frustrated closed ring stays frustrated or breaks; only an isolated
  wrong unit is corrected in place. Next: test a `separate2` start on the
  real robots (one-by-one commands), when the supervisor is back.
- Hugo's journal entry 13 (2026-12-22): the eq. 2 oscillator locks into
  alternation in 11.7 s from one draw of random phases at 1.7 V. Archived:
  random phases are no longer a step 2 start (decisions 2026-12-28), but
  the result hints that the voltage matters.

## Locomotion on a floor (Hugo, official since 2026-12-28)

- The floor scene is on `main` since spec 014 (`--scene floor`). Constant
  drives shear the ring; a timed voltage sequence rolls it 227.8 mm in 6 s
  (journal entry 12). Since spec 015 (`voltage_schedule`) the roll reruns
  from `main` (`configs/ring6_floor_rolling.json`): +228.5 mm in 6 s, half
  a turn, with about 1.3 s of standstill after the landings (journal entry
  14). How the locomotion is driven will change later to match the real
  robots: switching on the landing rather than at fixed times would roll
  faster, and on-board landing detection waits for spec 013 (postponed).

## Step 3: match reality

- Compare with experiments on the real robots to calibrate the constants:
  magnet force, friction coefficients, motor.
- Which experimental data will be available is still open.

## Cross-cutting

- Two friction regimes. A magnetic contact (coupled magnets, large normal
  force) rolls without slipping. A steric contact (shells touching without
  a coupled magnet) slips once the Coulomb limit is exceeded, which is what
  happens when locomotion gets blocked.
- The paper's dimensions (r = 24 mm) are the defaults since spec 009
  (2026-12-16); the earlier prototype is `configs/prototype_hugo.json`.
- Computation time will be addressed once the physics works.
