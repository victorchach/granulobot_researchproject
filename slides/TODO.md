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

- **Step 2 reworded (decisions 2026-12-28).** The roadmap slides say
  "convergence to these states from any start" (line 63) and "Reach each
  state from random starts" (the roadmap table, step 2). Fix them in
  place: step 2 asks from which realistic starts (at rest, switched on by
  a global command, with real imperfections), and at which voltage, the
  ring reaches each state. The results deck's "random starts" (step 1a
  where-we-stand slide) is history and stays. Added 2026-12-28.

## 2-model

- **Condense the deck if it proves too long.** The 2026-12-08 update added
  nine slides on specs 007 and 008, at the level of detail asked for.
  Victor (2026-12-08): if we want to condense, it will be the next update.
  Optional; decide after showing it. Added 2026-12-08.
- **Spec 009: the unit now has the paper's dimensions.** Show the table of
  changed defaults with their sources (R 35 → 24 mm, H 50 → 62 mm, magnets
  Ø 8 × 10 solid → Ø 12/3 × 15.5 hollow, derived free rotor and free
  wheel masses), the CAD check (wheels fit R = 24.0 mm), and the effect:
  26 N at contact instead of 12 N, same cycle, pair vibration 4.7 → 2.0
  mrad near 20 Hz, pair no longer unloading (35 % → 1 %). Choices worth
  presenting: estimates without a source kept rather than scaled with R;
  the prototype kept reproducible byte for byte with a repeatable
  `--params`; the open mass budget (33 g left for the shell). Out of date:
  the "R = 35 mm, H = 50 mm, magnets Ø 8 × 10 mm" row of the parameter
  table (`2-model.md`) and the "31 mm circle" in `4-results.md` (still
  true for entries 9 and 10, which used the prototype: say so). Source:
  `specs/009-paper-dimensions/spec.md` (Results, Review). Added 2026-12-16.

- **Spec 011: start the units from given centres.** How a layout file
  becomes a valid ring: the frame (x = (u − u0)·scale, y = −(v − v0)·scale
  from image coordinates), the symmetric distance projection that snaps
  the centres onto a coupled ring with the centroid kept, the three
  refusals (a pair off by more than 10 %, a correction above 10 % of a
  side, no convergence) and the orientation warning for a mirrored ring.
  Use `configs/layout_ring6_irregular.json` as the example (corrections
  in the spec's Results). Choices worth presenting: correct and report
  rather than refuse every imperfect layout; the scale fixed to the
  paper's unit so video coordinates can be used as they are. Source:
  `specs/011-initial-layout/spec.md` (Results, Review). Added 2026-12-17.

- **Spec 014: one vertical-plane scene (table, floor, suspended).** The
  ring can now live in the vertical plane under gravity: on a level floor
  (Hugo's spec 012, locomotion) or hanging from one pinned unit (Hugo's
  spec 010, paper Fig. 4B). Show the three scenes side by side (frames
  from `configs/ring6_floor.json` and `configs/ring6_suspended.json`), the
  floor contact (normal +y, gap y − R, slip vx + R ωz, `mu_floor` = 0.3
  exploratory), the pin, and the new physics of eccentric rotors as
  pendulums. Choices worth presenting: one `scene` field instead of two
  parallel implementations; `ground_model` kept for the table; the floor
  port matching Hugo's numbers byte for byte (centre of mass −8.248 mm for
  A and B at +1.7 V). Source: `specs/014-vertical-plane/spec.md` (Results,
  Review), `docs/model.md` (Scenes). Added 2026-12-28.

- **Spec 015: targets that change during a run.** The `voltage_schedule`
  (a `--params` key, `[[t_s, [V_A, ...]], ...]`): piecewise-constant
  targets, the start ramp multiplying the scheduled value, and in
  oscillator mode the schedule setting |u| while the sign memory stays
  with the rotor. Choices worth presenting: the switch rule t ≥ t_k − dt/2
  (Chrono's clock reads 0.84999… at step 8500, so a plain t ≥ t_k switches
  one step late); `--voltages` refused with a schedule; a schedule in a
  file wins over `target_voltages`. Out of date: any slide that says the
  targets are constant for a run. Source:
  `specs/015-voltage-schedule/spec.md` (Results, Review), `docs/model.md`.
  Added 2026-12-28.

## 3-architecture

- **Spec 011: the `--layout` step in a run.** Where it sits in the call
  flow (`--params`, then `--layout`, which sets the unit count, then
  `--units`), the new functions of `simulation/layout.py`
  (`snap_centres`, `unit_centres`, `orientation`) and the `layout` block
  of the JSON summary. Out of date: the call-flow slide of v3/v4 if it
  shows the ring always placed on a regular polygon. Source:
  `docs/architecture.md`, `specs/011-initial-layout/spec.md`. Added
  2026-12-17.

- **Spec 014: the scene in a run.** Where `scene` acts in the call flow:
  `unit_centres` (floor shift, suspended rotation and pinned unit, in every
  case through the same function, so `--layout` works everywhere), gravity
  in `create_system`, the guide in `create_unit`, the floor contacts in
  `CircularContacts`, and the scene-only CSV columns (`com_x_m`,
  `floor_*`, `pin_*`). Also how two branches were merged into one
  implementation (audit, decisions 2026-12-28). Source:
  `docs/architecture.md`, `specs/014-vertical-plane/spec.md`. Added
  2026-12-28.

- **Spec 015: the schedule in a run.** Where the targets are read at each
  step (`target_voltages_at` in `model/motor.py`, called by `apply_motor`
  and, at t = 0, by `create_unit` for the bias sign), the validation in
  `Parameters.check_voltage_schedule`, the CLI refusal and the
  `voltage_schedule` block of the JSON summary. Source:
  `docs/architecture.md`, `specs/015-voltage-schedule/spec.md`. Added
  2026-12-28.

## 4-results

- **Journal entry 11: from a deformed start, the liquid ring settles into
  two triangles.** Folder `results/2026-12-16-layout-convergence/`:
  `convergence.png` (shapes of the four runs, distance to the regular
  hexagon and to the two-triangle shapes) and the ×20 GIFs
  `converge_squashed_x20.gif`, `converge_messy_x20.gif`,
  `converge_messy2_x20.gif`. Tell it in the order it happened: the
  squashed start seems to show the ring regularising, the random starts
  show it does not, the hold run shows the family is neutral. End on what
  it changes for step 2 (the convergence criterion, what to look for in
  the video of the real ring). Added 2026-12-17.

- **Journal entry 14: the floor roll rerun from `main`.** Folder
  `results/2026-12-28-floor-rolling-schedule/`: `ring6_roll.gif` (the
  roll, 6 s) and `roll.png` (centre-of-mass travel, drive pattern, units
  on the floor). Tell it as the continuation of Hugo's entry 12 (credit
  him for the sequence): +228.5 mm in 6 s, Hugo's number at 200 µs, the
  support handed from A-B to D-E (half a turn), and the standstills after
  each landing that point to switching on the landing (spec 013). Entries
  12 and 13 (Hugo) have no slide item yet: decide whether entry 12 is told
  here too. Added 2026-12-28.

- **Journal entry 15: five initial sign patterns, liquid and solid.**
  Folder `results/2026-12-28-step2-sign-patterns/`: `signs_first4s.png`
  (same-sign pairs or antiphase share, and the largest magnet pair
  distance, first 4 s), `controls.png` (no ramp, dt = 5e-5 s), and the
  4 s GIFs in `liquid/` and `solid/` (`separate2_first4s.gif` shows the
  ring opening into a chain, `same6_first4s.gif` the magnets sliding).
  The message: eq. 7 corrects a wrong sign, eq. 2 does not correct a wrong
  phase. Say that the solid state is provisional (3.25 V). Added
  2026-12-28.

- **Journal entry 16: the sign patterns at 1.7 V.** Folder
  `results/2026-12-29-step2-sign-patterns-1v7/`: `signs_first4s.png` (to
  set beside entry 15's) and the 4 s GIFs, in particular
  `liquid/same6_first4s.gif` (rotors turning inside still shells) and
  `solid/half4_first4s.gif`. Tell it with entry 15, as one slide pair:
  at a real voltage the liquid ring no longer breaks but two starts do
  not synchronise; the solid answer does not change. Added 2026-12-29.

- **Journal entry 17: frustrated starts without the ramp and with unequal
  drives.** Folder `results/2026-12-29-step2-frustration-controls/`:
  `unequal.png`, `half4_90s.png`, and the clips
  `unequal/separate2_pm10_1to5s.gif` (the ring opens, then the chain
  alternates), `unequal/same6_pm5_first4s.gif` (the symmetry broken) and
  `noramp/half4_90s_34to40s.gif` (the break at C-D). The message, to tell
  after entries 15 and 16: a frustrated closed ring stays frustrated or
  breaks; only an isolated wrong unit is corrected in place; whether the
  real ring does better is for the real robots. Explain the two kinds of
  frustration (odd ring: unavoidable; even ring: a defect of the start)
  and eq. 7 against eq. 8 (only eq. 7 lets a unit change direction).
  Added 2026-12-29.
