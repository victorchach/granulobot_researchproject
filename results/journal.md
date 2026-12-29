# Journal of results

The path of the project, one kept run at a time. Each entry says why the run
was made, given the entry before it, what it showed, and what we decided
next. The details (commands, commits, full numbers) are in the README of each
folder. New entries go at the end, through the `keep-result` skill.

## 1. 2026-10-14: triangle of 3 units, 3.25 V on every motor

Folder: [`2026-10-14-triangle-3-units/`](2026-10-14-triangle-3-units/)

- **Why**: first closed ring run with the NSC simulator (rigid contacts,
  exact Coulomb friction), all three motors at the default 3.25 V.
- **What we saw**: the three bodies all turn the same way (-0.38 to -0.45
  turn in 3 s) and their centres move by 11.7 to 13.7 mm. The three magnet
  pairs stay coupled and none detaches.
- **Limits**: on an odd ring, neighbours cannot turn in opposite directions,
  so the ring is frustrated. Time-step convergence was not established.
- **Next**: at the late-October team meeting we decided to move to a 6-unit
  ring with alternating biases (paper eq. 8), aiming at the active liquid
  state (`docs/roadmap.md`, step 1; `docs/decisions.md`). The simulator was
  generalized to N units in spec 006.

## 2. 2026-11-24: ring of 6 units, alternating ±3.25 V, 2 s

Folder: [`2026-11-24-ring6-alternating/`](2026-11-24-ring6-alternating/)
(`uniform_dt1e4.*`)

- **Why**: after entry 1, an even ring lets neighbours turn in opposite
  directions. First run of the hexagon with u_i = (-1)^i × 3.25 V, uniform
  shell friction, dt = 1e-4 s.
- **What we saw**: the bodies turn in alternation (±0.847 turn) while each
  active rotor stays locked against its neighbour's free magnet (0.0013 turn
  in the lab frame). Neighbouring rims roll on each other like gears, the
  centres move less than 0.1 mm and the six magnet pairs stay in contact. Hugo's
  run with his differentiated rim friction gave the same rotation (-0.848
  turn): without slipping, the friction coefficient plays no part.
- **Limits**: only 2 s, from an ideal start. Not converged in dt: a 1 s run
  at dt = 1e-5 s (local only, `runs/ring6/uniform_dt1e5`) gives the same
  rotation within about 6 %, but the magnets are in contact only about 25 % of
  the time instead of 100 %.
- **Next**: run longer to check that the state lasts. Hugo's rim friction
  (spec 010) needs a scenario where rims slip to make a difference.

## 3. 2026-11-24: ring of 6 units, alternating ±3.25 V, 60 s

Folder: [`2026-11-24-ring6-alternating/`](2026-11-24-ring6-alternating/)
(`uniform_dt1e4_60s.*`)

- **Why**: after entry 2, check that the liquid state holds over time, with
  the same settings for 60 s.
- **What we saw**: the three step 1 criteria of the roadmap hold for the
  whole run. The rotor directions alternate on every sample after the start
  ramp. The sum of the six rotor speeds averages 0.0002 rad/s, against
  6 × 2.64 rad/s. The neighbour distances stay constant within 0.1 µm, with no
  detachment. The bodies make ±29.1 turns (about 29 rpm). The ring drifts
  slowly as a block, without deforming: 0.25 mm in 60 s, cause unknown.
- **Limits**: the roadmap asks for 2 to 5 min; dt = 1e-4 s is not
  converged; the start is ideal (exact symmetry, identical motors).
- **Next**: step 1 holds for 60 s at dt = 1e-4 s. Still open before calling
  it validated: time-step convergence, a 2 to 5 min run (and whether the
  drift stays linear), robustness to unequal voltages and perturbations.

## 4. 2026-11-24: ring of 6 units, alternating ±3.25 V, 300 s

Folder: [`2026-11-24-ring6-alternating-300s/`](2026-11-24-ring6-alternating-300s/)

- **Why**: after entry 3, run the 5 minutes that roadmap step 1 asks for,
  and see whether the slow drift stays linear.
- **What we saw**: the three step 1 criteria hold for the whole 300 s. The
  rotor directions alternate on all 59 900 samples, the sum of the rotor
  speeds averages 0.0002 rad/s, and no pair detaches. The bodies make
  ±146.2 turns at the same speed in the last minute as in the first. The
  centroid drifts in a straight line at 3.4 µm/s (1.06 mm). The hexagon
  also flattens slowly along the C-F axis: C and F move 0.8 mm away from the
  centre and their angles close to 118.4°. Entry 3's "without deforming" was
  wrong: the flattening had already started (0.18 mm at 60 s).
- **Limits**: dt = 1e-4 s is still not converged, and the drift and the
  flattening may be numerical. Ideal start, no robustness test. 300 s does
  not tell whether the flattening stops.
- **Next**: step 1 holds for 5 min at dt = 1e-4 s. Before calling it
  validated: a dt convergence run, then robustness to unequal voltages and
  perturbations. The working hypothesis is that the drift and the
  flattening are numerical: with exact Coulomb friction at the ground and
  balanced forces, the centres should not move, and the rims do not slip at
  the contacts (mean slip under 10 µm/s against a rim speed of 0.104 m/s), so
  Hugo's rim friction (spec 010) should not change them. To test it, a 20 s
  run at dt = 1e-5 s was started on 2026-11-24
  (`runs/ring6/uniform_dt1e5_20s`, local only, analysis pending), to compare
  with the first 20 s of this run.

## 5. 2026-11-24: ring of 6 units, 20 s at dt = 1e-5 s

Folder: [`2026-11-24-ring6-dt-convergence/`](2026-11-24-ring6-dt-convergence/)

- **Why**: entry 4 left the hypothesis that the drift and the flattening
  were numerical. Same ring, dt ten times smaller, 20 s, compared with the
  first 20 s of entry 4. It also answers the dt question open since entry 2.
- **What we saw**: the rotation regime does not depend on dt: body speed
  2.941 against 2.967 rad/s, perfect alternation, rotors still locked. The
  drift does not either (3.7 against 4.2 µm/s). The flattening is six times
  larger (0.94 against 0.15 mm of spread at 20 s) and along another axis
  (B-E instead of C-F). The magnets of each pair now hover within 0.15 mm
  and touch only about 1 % of the time, against 100 % at dt = 1e-4 s.
- **Limits**: two time steps and 20 s only. The magnet contact and the
  speed and axis of the flattening are not converged. The ideal start is
  unchanged.
- **Next**: the hypothesis of entry 4 does not hold: neither the drift nor
  the flattening comes from the time step. The flattening looks like a real
  behaviour of the model: the six sides are held, the angles are free, and
  small disturbances build up. Step 1 holds for the rotation regime. The
  shape of the ring is the open question. Next: robustness runs (unequal
  voltages, a small initial perturbation) and a comparison with the real
  robots (paper videos, Hugo's prototype).
- **Expected shape (note added 2026-11-27)**: a real ring in the liquid
  state can deform under an external load, gravity for example. Our runs
  start from a synchronised, symmetric position with no load, and from there
  the ring should keep its shape as far as possible. The flattening is
  therefore a departure from what we expect, not a property of the liquid
  state. It stays small (under 1 mm and 2° in 5 min at dt = 1e-4 s, for
  units 70 mm across; faster at dt = 1e-5 s) and leaves every step 1
  criterion intact, so we propose to the supervisor to neglect it and move
  on to step 2.

## 6. 2026-11-30: frustration tests, wrong signs, unequal motors, odd ring

Folder: [`2026-11-30-frustration-tests/`](2026-11-30-frustration-tests/)

- **Why**: after entry 5, every run looked perfect, and so did Hugo's local
  runs with 12 units and with a 2 × 3 rectangle (not in the repo yet). Does
  the simulator ever produce disorder? Three 20 s runs at dt = 1e-4 s break
  one condition of the reference ring each: two wrong signs (+ + − + − −),
  unequal motor voltages (up to ±15 %), and an odd ring of 5.
- **What we saw**: the simulator does fail when it should. With wrong signs,
  a magnet pair separates at 0.69 s, the ring opens into a chain, folds
  into a compact cluster and nearly stops (0.03 to 0.12 rad/s against
  2.97). With unequal motors the directions still alternate, but the rotor
  sum is 0.44 rad/s, and at 12.9 s D's active rotor leaves its magnetic
  notch: the contact D-E then slips (about 20 mm/s at the end) and the
  centroid drifts 1.9 mm in 20 s, twenty times the reference. The odd ring
  settles at once into a frustrated state: four contacts roll and one (E-A)
  rubs at 193 mm/s.
- **Limits**: 20 s at dt = 1e-4 s, where the magnet contact is not
  converged, so the moments the pairs give way are not reliable. One case of
  each, no statistics. The unequal-motor run had not settled. No run shows
  the slow "breathing" of real robots out of sync.
- **Next**: the clean liquid state comes from alternating biases on even
  loops, not from a simulator that smooths everything out. To go further:
  a longer run with unequal motors, and step 2 (random starts with the
  eq. 7 controller), which needs a spec.

## 7. 2026-12-02: the kept runs, rerun with the motor armature inertia

Folder: [`2026-12-02-armature-reruns/`](2026-12-02-armature-reruns/)

- **Why**: spec 007 added the motor armature inertia, seen through the
  gearbox (β² J_m ≈ 0.0145 kg·m²), and showed that without it the motor
  law is stiff at dt = 10⁻⁴ s: the motor torque flipped sign at every step
  in entries 2 to 4 and 6. Same four scenarios as before (the liquid ring
  of 6 and the three frustration tests of entry 6), 20 s each, with the
  armature.
- **What we saw**: the liquid ring holds, at 3.10 rad/s instead of 2.97
  (the motor balance), with 100 % alternation and three to four times less
  drift and flattening in 20 s (drift 1.5 against 4.2 µm/s, shape spread
  0.04 against 0.15 mm). Unequal motors give the same result (D's rotor
  leaves its notch at 13.1 s instead of 12.9 s, D-E slips at 14 mm/s). Two
  wrong signs still break the ring, further: five pairs open, the pieces
  come to rest. The ring of 5 no longer settles into rubbing at E-A: four
  pairs open within 5.3 s and it falls apart.
- **Limits**: 20 s at dt = 10⁻⁴ s, where the magnet contact is not
  converged. The 300 s run and the dt = 10⁻⁵ s check were not rerun. The
  armature value is derived from the paper, to confirm with the
  supervisor.
- **Next**: entries 2 to 5 stand qualitatively; part of the drift and
  flattening they left open came from the chattering motor. Entry 6's
  conclusion on the odd ring is replaced: an odd ring breaks. The
  armature stays in every mode (`docs/decisions.md`, 2026-12-02).

## 8. 2026-12-02: self-oscillating rings of 6, 10 and 12 units

Folder: [`2026-12-02-self-oscillating-rings/`](2026-12-02-self-oscillating-rings/)

- **Why**: roadmap step 1b, decided at the meeting of 2026-12-01: the same
  synchronisation as the liquid state, but in the paper's self-oscillating
  solid (fig. 6). Spec 007 added the eq. 2 controller (G = 1 N·m/rad,
  α = −0.9) and the armature inertia it needs. Four 20 s runs from a
  synchronised start: 6 units at 3.25 V (the project's voltage), and 6, 10
  and 12 units at 2 V (the paper's).
- **What we saw**: every rotor settles on the same limit cycle, neighbours
  oscillate in antiphase on 99.9 to 100 % of the samples, the magnet pairs
  stay in contact and the shells swing with the rotors (±1.0 rad at 2 V,
  ±1.3 rad at 3.25 V). At 2 V the frequency (1.03 Hz) and the largest rotor
  speed (5.8 rad/s) match the paper's fig. 6; the amplitude is about 15 %
  below the ≈ 1.2 rad read on the figure. N changes neither the amplitude
  nor the frequency; the shape spread grows with N (0.03, 0.16, 0.33 mm in
  20 s).
- **Limits**: the voltage sits at its 6 V limit on 58 to 66 % of the
  samples and the torque at the current cap, so the cycle depends on them.
  The 6 V limit is the real robots' regulator, and the paper sees the same
  saturation; the 0.4 A cap is an estimate. Ideal start, identical units, 20 s, dt = 10⁻⁴ s. A run
  without the sign hold during the start ramp (local only) lost the
  synchronised start and the rotors left their notches.
- **Next**: step 1b holds for 20 s. Before step 2 (random starts and the
  hysteresis of fig. 6D): confirm the armature inertia and the electrical
  limits with the supervisor, and decide whether longer runs are needed.

## 9. 2026-12-04: the magnet pairs move with the ground torsion, not converged in dt

Folder: [`2026-12-04-magnet-offset-ground-torsion/`](2026-12-04-magnet-offset-ground-torsion/)

- **Why**: in the GIFs of entry 8 the magnet pairs move a little at each
  swing. The offset follows the rotor speed (0.155° per rad/s, about ±1° or
  ±0.45 mm at the peak), not θ, the motor torque or the voltage
  saturation, and it is already there, still, in the liquid ring. Short
  variants of the ring of 6 at 3.25 V (4 s each) look for its cause.
- **What we saw**: removing the bearing friction changes nothing (0.153 and
  0.155). Removing the ground removes it (0.001). It grows with `mu_ground`
  (0.06, 0.16, 0.57 for 0.05, 0.1, 0.2) and doubles each time dt is halved
  (0.155, 0.276, 0.526 at 10⁻⁴, 5 × 10⁻⁵, 2.5 × 10⁻⁵ s). The ground's
  torsion friction (Chrono NSC spinning friction) drags the pairs, and its
  effect is not converged in dt. The limit cycle moves by less than 3 %.
- **Limits**: 4 s, one ring, one voltage. Whether the real pairs move is
  unknown: the paper's movie S3 films from above, magnets hidden. The
  `bullet` ground model was not tried.
- **Next**: proposed: replace the ground torsion by a friction torque the
  code computes itself (a spec), check that the offset then converges in
  dt, and recheck the dt-dependent flattening of entry 5, for which the
  ground torsion is now a suspect. Ask the supervisor whether the real
  magnet pairs move and what the support is.


## 10. 2026-12-05: the ground torsion converges as a clutch, and the pairs now ring

Folder: [`2026-12-05-ground-torsion-clutch/`](2026-12-05-ground-torsion-clutch/)

- **Why**: after entry 9, the ground torsion (NSC spinning friction) did
  not converge in dt.
  - A probe of one shell on the ground found the cause: while the shell
    spins, Chrono inflates the normal reaction by about k ω, with
    k·dt ≈ 2.5 µN·s per rad/s.
  - Spec 008 replaces the spinning friction with a 1D clutch per unit,
    which gives an exact Coulomb limit μ M g 2R/3.
  - The entry 9 runs were redone at three dt. When the new GIFs showed the
    pairs trembling, control runs looked for the cause.
- **What we saw**:
  - The offset slope is 0.043, 0.042 and 0.042 ° per rad/s at
    dt = 10⁻⁴, 5 × 10⁻⁵ and 2.5 × 10⁻⁵ s (before: 0.155, 0.276, 0.526).
    What is left is a Coulomb step of about 0.17°.
  - The limit cycle moves by less than 1 % (1.313 rad, 0.84 Hz).
  - The pairs ring at about 17.5 Hz (4.7 mrad rms on the rotor, about
    0.14 mm at the magnet), the same at every dt and at 10 kHz sampling.
    The ground torque flips sign when the shells break free after each
    reversal, and nothing in the model damps the rocking of the rotor +
    shell assemblies.
  - The vibration is gone without the ground torsion (0.15 mrad), and the
    tested losses only reduce it, by 2 to 45 %.
- **Limits**: 4 s, one ring, one voltage. Whether the real pairs ring is
  unknown. The flattening of entry 5 is not rechecked.
- **Next**: spec 008 is merged. The vibration is an open model question:
  the real robot has losses the model lacks, and the right one has to be
  measured before it is added (`specs/IDEES.md`, step 1b; question for the
  supervisor). Next comes a pass on the slides to explain the work of this
  week, then the entry 5 recheck.

## 11. 2026-12-16: from a deformed start, the liquid ring settles into two triangles

Folder: [`2026-12-16-layout-convergence/`](2026-12-16-layout-convergence/)

- **Why**: spec 011 lets a run start the units from given centres, the
  first piece of step 2 (transient starts). Entries 2 to 7 always started
  the liquid ring from the regular hexagon. These runs start it from
  deformed hexagons (squashed, two random ones, and one built on purpose)
  and follow its shape for 2 to 4 minutes, to see whether it returns to
  the regular hexagon and how fast.
- **What we saw**:
  - The squashed start, which is centrally symmetric, relaxes to the
    regular hexagon: 45° → 0.9° from it in 180 s.
  - The two random starts do not: they stop about 32° from it. Their
    neighbouring interior angles end up adding to 240° (within 0.1°), so
    A, C, E and B, D, F each form an equilateral triangle, of different
    sizes (93 and 66 mm). The time constant of that relaxation is 29 to
    41 s.
  - Each triangle keeps roughly its starting size, and a ring started on
    such a shape (angles 100° and 140°) stays there for 120 s. The
    two-triangle shapes form a one-parameter family of neutral
    equilibria; the regular hexagon is one of them.
  - The rotor directions alternate all the time, the shells stay in
    contact and the drift stays below 2.5 mm.
- **Limits**: dt checked only on the squashed start, over 20 s (2 %). One
  voltage, 6 units, starts that are already coupled equilateral hexagons.
  The mechanism is not understood, and whether the real ring does the
  same is unknown.
- **Next**: spec 011 is merged. For step 2, the convergence criterion of
  the liquid state has to allow for the two-triangle family: measure the
  distance to the two-triangle shapes, not to the regular hexagon. A
  top-view video of the real liquid ring should tell whether it ends
  regular, as two triangles, or wanders. The step 2 starts with broken pairs or random
  rotor directions are still to come.

## 12. 2026-12-17: rolling a six-unit ring on a level floor (Hugo)

Folder: on the archive tag `archive/hugo-012-floor-locomotion`, not on
`main`: [`2026-12-17-floor-rolling/`](https://github.com/victorchach/granulobot_researchproject/tree/archive/hugo-012-floor-locomotion/results/2026-12-17-floor-rolling)

- **Status on `main`**: not rerunnable yet. The floor scene is on `main`
  since spec 014, but the run drives the motors with a timed voltage
  sequence that the CLI cannot give (it ran through a one-off Python
  driver that was not kept); spec 015 adds it. Its run files do not replay
  from `main` either (they say `"ground_model": "floor"`, before spec
  014's `scene`). Hugo ran it on his branch, at the paper's dimensions.
  Since entry 14 the roll reruns from `main` (spec 015).
- **Why**: in the vertical plane, driving two units can shift the centre
  of mass while both stay on the floor. Can the ring hand its support over
  to the next neighbours, again and again, and travel?
- **What we saw**:
  - Constant drives do not roll the ring: A and B at +1.7 V mostly shear
    it (centre of mass −8.2 mm in 2 s), and all six alternating ±1.7 V
    gives a travel whose sign changes with dt.
  - A timed sequence that switches the driven units about every second
    (six phases, ±1.7 V) moves the ring **+227.8 mm in 6 s** at dt = 100 µs
    (+232.4 mm at 200 µs, 2 % apart): C, D and E reach the floor in turn,
    half a turn.
  - When C lands, D and E also see more than 3 g while 40 mm above the
    floor (estimated from positions, sensor 5 mm off centre): the shock
    runs through the ring, so the size of a shock alone does not tell a
    unit that it has landed. A gyro check (shell turned more than 30°
    before the shock) removes most of the false detections, on the same
    trials used to choose the rule.
- **Limits**: half a turn, one surface (`mu_floor` = 0.3, an estimate),
  open-loop timing. 28 of the 30 trials and the analysis scripts stayed on
  Hugo's machine.
- **Next**: spec 015 (voltage schedule) to rerun the roll from `main` and
  keep it here; the landing detection waits for spec 013 (postponed).

## 13. 2026-12-22: random initial phases with two drive laws (Hugo)

Folder: on the archive tag `archive/hugo-012-floor-locomotion`, not on
`main`: [`2026-12-22-ring6-phases/`](https://github.com/victorchach/granulobot_researchproject/tree/archive/hugo-012-floor-locomotion/results/2026-12-22-ring6-phases)

- **Status on `main`**: not rerunnable yet. The runs set each rotor's
  initial angle and speed from a seeded random phase, and one of them drives
  the motors with a sine voltage, through a one-off Python driver that was
  not kept; neither exists in the CLI. Table scene, paper's dimensions,
  Hugo's branch.
- **Why**: before coordinating the rolling sequence, check whether a
  common frequency gives neighbouring rotors opposite phases on the table.
- **What we saw**:
  - Six phases drawn at random (seed 20261222): rotor angle 0.5 sin φ rad,
    speed 1.5 cos φ rad/s, the shell given the opposite so that the paired
    magnets start at rest; no ramp, voltage capped at 1.7 V.
  - With the eq. 2 oscillator (G = 1 N·m/rad, α = −0.9), the neighbours
    reach opposite phases (all within 15° for 2 s) from **11.7 s**, at
    0.62 Hz (17.4 s at dt = 200 µs: the lock time depends on the step). The
    F/A gap opens to 10.4 mm near the start before closing again.
  - With a 1 Hz sine voltage at the same phases, each rotor follows the
    frequency but keeps its imposed offset: no alternation in 20 s.
- **Limits**: one draw of phases; the two drives differ in both law and
  frequency; the large CSVs stayed on Hugo's machine.
- **Next**: a spec for seeded initial rotor phases would make it
  rerunnable from `main`, and would serve roadmap step 2 for the
  self-oscillating state. (Superseded on 2026-12-28: random phases are no
  longer a step 2 start, since a real rotor starts at rest; see entry 15
  and `docs/decisions.md`.)

## 14. 2026-12-28: the floor roll rerun from `main` with a voltage schedule

Folder: [`2026-12-28-floor-rolling-schedule/`](2026-12-28-floor-rolling-schedule/)

- **Why**: entry 12's roll ran through a driver that was not kept. Spec 015
  adds a `voltage_schedule` to the `--params` files, so Hugo's six-phase
  sequence becomes `configs/ring6_floor_rolling.json`. Does it give the
  same roll from `main`, and how does the roll go phase by phase?
- **What we saw**:
  - The centre of mass travels **+228.5 mm in 6 s** at dt = 100 µs and
    +232.4 mm at 200 µs (Hugo: +227.8 and +232.4 mm). No magnet pair
    separates. The rims sink at most 4 µm into the floor (14 µm at
    200 µs).
  - The support moves one unit every two phases: C lands at 0.84 s, D at
    2.51 s, E at 4.50 s, so the ring goes from A and B to D and E, half a
    turn.
  - Each landing is followed by a standstill until the next switch
    (0.94–1.18, 2.62–3.20 and 4.69–5.25 s): with the fixed timing the ring
    stands still for about 1.3 s of the 6.
- **Limits**: one estimated floor friction (0.3), one amplitude (1.7 V),
  open-loop timing taken from Hugo's trials, half a turn only, two time
  steps.
- **Next**: the roll can now be varied from `main` (timing, amplitude,
  `mu_floor`). Switching on the landing instead of at fixed times would
  cut the standstills; that needs a landing signal, the subject of spec
  013 (postponed).

## 15. 2026-12-28: five initial sign patterns, liquid and solid states

Folder: [`2026-12-28-step2-sign-patterns/`](2026-12-28-step2-sign-patterns/)

- **Why**: roadmap step 2 asks whether the ring reaches its synchronised
  state from any start. Entry 11 varied the initial positions; the
  directions can be varied with no code, through the signs of
  `target_voltages` in `oscillator` mode. Five patterns, from the
  synchronised start to all six units the same, each in the liquid state
  (eq. 7) and in the solid state (eq. 2, provisional), 30 s at 3.25 V.
- **What we saw**:
  - Liquid: one odd unit or two blocks of three flip at the end of the
    ramp (0.50 to 0.51 s) and the ring holds 30 s. Two separate same-sign
    pairs break the pair between them at 0.89 s, and the ring becomes an
    alternating chain. All six the same: every magnet pair separates
    (from 0.96 s) and the ring falls apart.
  - Solid: only the synchronised start holds (antiphase share 0.998,
    0.847 Hz). Eq. 2 keeps each unit's initial phase, so the out-of-phase
    pairs are pulled apart every half cycle; their magnets first separate
    0.34 to 0.57 s into the run. All six the same oscillate in phase, the
    shells in contact but the magnets apart.
  - Without the start ramp and at dt = 5e-5 s, the breaking liquid cases
    separate the same pair first, within 0.06 s: the breaks are physical.
- **Limits**: 3.25 V, not the paper's 1 to 2 V; the solid state is
  provisional; rotors start at rest, only the signs change; five
  hand-picked patterns, one run each.
- **Next**: step 2 is reworded (decisions 2026-12-28): from which
  realistic starts, and at which voltage, does the ring converge? Random
  rotor phases are dropped as a start, since a real rotor starts at rest.
  Which sign pattern is realistic depends on the firmware's first sign at
  rest (a question for the supervisor, with the drive voltage); then the
  same patterns at 1.7 V.

## 16. 2026-12-29: the five sign patterns at 1.7 V

Folder: [`2026-12-29-step2-sign-patterns-1v7/`](2026-12-29-step2-sign-patterns-1v7/)

- **Why**: entry 15 ran at 3.25 V, outside the 0.5 to 2 V the real robots
  are usually driven at (decisions 2026-12-28, answers of 2026-12-29).
  Do its breaks come from the voltage? The same ten runs at 1.7 V, the
  voltage of Hugo's entry 13.
- **What we saw**:
  - Liquid: no ring breaks. One odd unit or two blocks flip back to
    alternation just after the ramp (0.53 to 0.57 s), as at 3.25 V. The
    two starts that broke at 3.25 V now hold together without
    synchronising: in `same6` the rotors turn at 1.1 rad/s inside still
    shells, and `separate2` keeps two same-sign pairs for 30 s.
  - Solid: only the synchronised start holds (antiphase 0.997, 1.05 Hz,
    0.95 rad). The wrong starts separate their magnet pairs 0.57 to
    0.86 s in, three of the four rings come apart, and none locks into
    antiphase in 30 s.
- **Limits**: one voltage; the 0.5 s start ramp holds the signs; 30 s,
  one run per pattern, one dt; which sign pattern a real start gives is
  not known.
- **Next**: the voltage alone does not explain entry 13's lock. Next
  control: the solid patterns at 1.7 V without the start ramp, the other
  difference from Hugo's runs. For the liquid state, `same6` and
  `separate2` do not converge as the paper reports for eq. 7: a possible
  model discrepancy, to compare with the real robots.

## 17. 2026-12-29: frustrated starts without the ramp and with unequal drives

Folder: [`2026-12-29-step2-frustration-controls/`](2026-12-29-step2-frustration-controls/)

- **Why**: after entry 16, two candidate explanations. In the solid
  state, the start ramp, which holds each unit's sign for 0.5 s, might be
  what keeps the wrong starts from locking (Hugo's entry 13 had no ramp).
  In the liquid state, `separate2` and `same6` might stay frustrated only
  because the model is perfectly symmetric. So: the solid patterns at
  1.7 V without the ramp (and `half4`, the closest, for 90 s), and the
  liquid `ref`, `separate2` and `same6` with each unit's |u| changed by up
  to ±5 % or ±10 %.
- **What we saw**:
  - Solid without the ramp: still no wrong start locks in 30 s; the pairs
    separate earlier. `half4` climbs to an antiphase share of 0.83 at
    30 s, but its C-D pair stays in phase, the ring breaks there at 35 s,
    and the open chain settles around 0.57 by 90 s.
  - Liquid with unequal |u|: `ref` is unaffected. In `same6` the units no
    longer reverse all together (at most 3 at once, against 6), but the
    ring does not alternate; at ±10 % it opens at 21 s and closes again,
    still frustrated. `separate2` alternates only after the ring opens
    into a chain (at 27 s for ±5 %, at 2 s for ±10 %).
- **Limits**: one draw of the inequality, only |u| unequal, one voltage,
  one dt, one run per case, 30 s (one 90 s run).
- **Next**: in this model a frustrated closed ring does not heal while
  staying whole: it stays frustrated or breaks open. Only an isolated
  wrong unit is corrected in place. Whether the real ring does better is
  for the real robots: set `separate2` by one-by-one commands and watch.
  Entry 13's lock is left to its moving start, which is not a step 2
  start.

