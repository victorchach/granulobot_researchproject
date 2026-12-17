# 011: Initial layout from a file of unit centres

Status: review
Branch: `feature/011-initial-layout`

## Need

Roadmap step 2 starts from transient states and measures how the ring
converges, first in the liquid state (`docs/decisions.md`, 2026-12-15). The
supervisor's lab will film a liquid-state experiment from above with the
paper's robots. We will take the initial unit centres from the video, start
the simulation from them, and compare the convergence (an order of
magnitude is enough at first).

Today the simulator only places the units on a regular polygon
(`ring_positions` in `simulation/layout.py`). There is no way to give other
positions. Hugo's branches only add fixed shapes (a 6-unit rectangle, an
upright hexagon), not a general placement.

Choices made with Victor (2026-12-16):

- Only the centres are given. The magnets are oriented as today, each one
  towards its coupled neighbour, so every pair starts coupled.
- The coordinates are used as they are, in metres. Spec 009 made the
  simulated unit the paper's, the size of the filmed robots.
- Small errors (neighbours not exactly at contact) are corrected and the
  correction is reported. A clear error is raised when no correction makes
  sense.
- The source is a JSON file. Random layouts, named shapes and coordinates on
  the command line are left for later.

## Expected behaviour

- New parameter `initial_centres` (default empty: the regular ring, exactly
  as today). It holds one `[x, y]` pair in metres per unit, in ring order:
  A, B, C, ..., where the active magnet of each unit couples with the free
  magnet of the next one, and the last unit couples back to A (for 2 units,
  only A to B). It can be set in a `--params` file like any parameter.
- New flag `--layout FILE`: a JSON file `{"centres": [[x, y], ...], ...}`
  (other keys, such as `origin` or `source`, are kept as documentation and
  ignored). It sets `initial_centres` and `n_units = len(centres)`. It is
  applied after `--params` and before `--units`, `--voltages` and the other
  flags. `--units` with a different count is an error (`Parameters.check`).
- Frame: x and y in metres, z up, seen from above, so that positive
  rotations are counterclockwise as in the rest of the simulator. Turning
  image coordinates (pixels, y down) into this frame is done before, outside
  the simulator; the spec gives the formula in `docs/model.md`.
- The centres are projected onto a nearby valid layout before the units
  are built (`snap_centres` in `simulation/layout.py`, no PyChrono):
  - every coupled pair at the distance `2R + initial_gap`, as in the regular
    ring;
  - no two other units closer than `2R + initial_gap` (they may touch, not
    overlap);
  - an iterative projection on these distance constraints, each step moving
    the two units of a pair symmetrically along the line between them, until
    every constraint holds within 1e-9 m. The centroid does not move.
- Refused with a `ValueError`, before any PyChrono object is built:
  - a count that is not `n_units`, a non-finite value, or a point that is not
    `[x, y]`;
  - a coupled pair whose given distance differs from `2R + initial_gap` by
    more than `layout_tolerance` (new parameter, default 0.10, relative).
    This catches wrong units (mm instead of m), a wrong scale or a wrong
    order, instead of silently reshaping the ring. The message gives the
    pair, its distance and the expected one;
  - a projection that does not converge (500 sweeps);
  - a unit that would move by more than `layout_tolerance` times
    `2R + initial_gap` (added after the review: only large overlaps between
    non-neighbours need such a move, so it is a wrong layout, not a reading
    error);
  - a layout that does not fit on the ground (the existing check, now on
    the real centres: max |c| + R ≤ `ground_width` / 2).
- The run JSON records the layout in its summary: `layout.source`
  (`regular` or `centres`), the corrected centres, the correction of each
  unit (m), the largest one and the ring's orientation (`counterclockwise`
  or `clockwise`, from the signed area; added after the review). The given
  centres stay in `parameters`. The console prints the largest correction
  when centres are given, and a warning when the ring is clockwise: the
  mirror image of the regular ring, often a y axis not flipped from image
  rows. Both are valid rings, so a clockwise one is not refused.
- Replay (`--replay`) and the analysis keep working: they read positions
  from the CSV, and `initial_centres` is a plain parameter.
- An example file, `configs/layout_ring6_irregular.json`: a hexagon of the
  paper's units, deformed by hand (interior angles 96.5° to 131.9°), with
  its origin noted.

## Physics and assumptions

- Geometry only. Coupled neighbours start at `2R + initial_gap`, the same
  gap as the regular ring (50 µm, numerical, so that contacts start
  open); the magnet angles follow from the centres, as today.
- The rotor angles θ start at 0 relative to their shell, and the rotors at
  rest, as today. The starting rotation direction of each unit is still the
  sign of its `--voltages` entry (eq. 7 is `--mode oscillator` with
  G = α = 0).
- A real ring filmed from above can have a unit touching a non-neighbour,
  or a pair slightly apart. The model only starts from coupled rings: a pair
  apart by more than the tolerance is refused, not decoupled.
- The tolerance (10 %, about 5 mm for the 48 mm units) is a numerical
  choice: larger than a careful reading of a video frame (a few mm), much
  smaller than a scale or unit error.

## Files concerned

- `src/granulobot/simulation/layout.py`: `snap_centres(centres, pairs,
  side, tolerance)` and `unit_centres(p)` (regular ring or snapped
  centres, plus the correction report).
- `src/granulobot/parameters.py`: `initial_centres`, `layout_tolerance`;
  `check` validates them and uses the real centres for the ground check.
- `src/granulobot/simulation/world.py`: build the units from
  `unit_centres(p)`; keep the report for the summary.
- `src/granulobot/simulation/loop.py` / `recording.py`: the `layout` entry of
  the summary, the console line.
- `src/granulobot/__main__.py`: `--layout`.
- `configs/layout_ring6_irregular.json`: the example.
- Tests, `AGENTS.md` (flags, configs), `docs/model.md` (layout, image to
  simulator frame), `docs/architecture.md` (call flow).

## Planned tests

- `tests/test_physics.py` (no PyChrono):
  - the default (no centres) gives exactly `ring_positions`;
  - regular ring given as centres: no correction above 1e-12 m;
  - an irregular hexagon with 1 mm of noise on each centre: every coupled
    pair at `2R + initial_gap` within 1e-9 m, no other pair below it,
    centroid unchanged, corrections of the order of the noise;
  - refusals: centres in mm, a swapped pair (wrong order), wrong count,
    NaN, a 10° rhombus whose non-neighbours would move by 0.41 side, a
    projection cut at 1 sweep, `"centres"` not a list or empty;
  - the orientation of the example, of its mirror image and of 2 units;
  - 2 units: only the one pair is constrained;
  - `--params` and `--layout` give the same parameters for the example.
- `tests/test_dynamics.py`: a 0.05 s run (no motors, dt = 1e-4 s as in the
  ring scenarios) from the example layout: each active magnet points at the
  next unit, the units move less than 0.005 R (the magnets close the 50 µm
  gap, about 0.06 mm, then nothing moves), every pair stays in contact, no
  overlap above 0.001 R. At dt = 1e-5 the paper unit drifts on the ground
  even from the regular ring, independently of this spec (found while
  writing this test, recorded in `specs/IDEES.md`, "Numerical issues").
  Also: 2 units from centres along a 1 rad line, the active magnet of A
  points at B and the free magnet of B at A.
- Scenario: the liquid ring (`configs/ring6_alternating.json`) from the
  example layout, 2 s at dt = 1e-4 s, probe first. Report whether the
  directions alternate and how the shape moves.

## Out of scope

- Reading the video (tracking, pixel to metre conversion).
- Random layouts, named shapes, coordinates on the command line.
- Uncoupled pairs, open chains, units touching three neighbours, given
  magnet angles or rotor speeds.
- The convergence metric for step 2.

## Results

- `make test`: 33 tests OK. `make validate`: 18 tests OK.
- Example file: corrections 0.024 to 0.037 mm; snapped interior angles
  96.5° to 131.8°.
- Without motors from the example at dt = 1e-4: the units move 0.062 mm in
  0.05 s (the magnets close the 50 µm gap), 0.074 mm in 0.5 s; overlap
  9.5e-5 R; every pair stays coupled.
- Scenario, liquid ring ±3.25 V from the example, 2 s at dt = 1e-4 (about
  a minute of computing): the rotor directions alternate in every sample
  after 0.5 s (mean rotor speed relative to the shell 3.05 to 3.10 rad/s);
  the centroid moves 0.1 mm; the shells turn against their rotors, about
  290° in 2 s; the shape relaxes slowly towards the regular hexagon, the
  sharp corners opening from 96.5° to 98.9° and the wide ones closing from
  131.8° to 130.5°.
- Found on the way, not caused by this spec: at the default dt = 1e-5 the
  paper unit drifts on the ground without motors, even from the regular
  ring (0.9 mm in 0.1 s). Recorded in `specs/IDEES.md`, "Numerical issues".

## Review

Independent review by a separate agent (fresh context) on the uncommitted
diff. Nothing serious; the 2-unit default angles come back bit for bit, the
flag order matches the spec, and 1,500 random in-tolerance rings (3 to 26
units) all converged with the centroid kept. Findings and outcome:

1. Large overlaps between non-neighbours were pushed apart silently (a 10°
   rhombus accepted with a 0.41 side correction), and the planned refusal
   test had become an artificial 1-sweep case. Fixed: a correction above
   `layout_tolerance` times the side is refused; the 10° rhombus is a test.
2. A mirrored ring (y not flipped from image rows) was accepted with no
   trace. Fixed: `summary.layout.orientation` and a console warning.
3. "Closest" overstated what the projection gives. Fixed: "a nearby" in the
   docstring, `docs/model.md` and this spec.
4. A direct `snap_centres` call with NaN returned NaN centres. Fixed: the
   convergence check is NaN-safe; tested.
5. `load_layout` raised `TypeError` for `"centres": 5` and a misleading
   message for `[]`. Fixed: a `ValueError` naming the file; tested.
6. Coverage: the 2-unit orientation from tilted centres is now a dynamics
   test. The `--params`, `--layout`, `--units` order in `main()` stays
   without a test (`main` runs a simulation); it was checked by reading.
