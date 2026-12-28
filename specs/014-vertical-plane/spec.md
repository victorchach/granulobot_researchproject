# 014: One vertical-plane scene (table, floor, suspended)

Status: merged (2026-12-28)
Branch: `feature/014-vertical-plane`

## Need

Hugo's specs 010 (suspended vertical ring, paper Fig. 4B) and 012 (free
ring rolling on a frictional floor) both put the ring in the vertical plane
with gravity along −y. They were written on separate branches, both before
spec 011, and each adds gravity, the guide and the placement in its own
way: a `vertical` flag and a vertex-up hexagon in 010, a `floor` value of
`ground_model` and an edge-down hexagon shifted in `world.py` in 012.
Merging them as they are would put two implementations of the same physics
in `main`, and 012's shift would make spec 011's `layout` report disagree
with the real start.

Decision of 2026-12-28 (`docs/decisions.md`): one scene parameter, rebuilt
on top of `main` from the code of 012, with 010 folded in. The floor
locomotion is an official line of work (how it is driven will change later).
Both of Hugo's branches pass their own tests (audit of 2026-12-28: 010 25 +
17 tests, 012 26 + 18 tests), so the port starts from working code.

## Expected behaviour

### The scene

- New field `scene` in `Parameters`: `table` (default, today's flat
  support seen from above), `floor` (vertical plane, free ring on a level
  floor) or `suspended` (vertical plane, ring held by one pinned unit).
  Any other value is refused. CLI: `--scene {table,floor,suspended}`. There
  is no `--floor` or `--vertical` flag; the configs cover the scenarios.
- `ground_model` keeps its meaning (the table's contact model,
  `equivalent_disc` or `bullet`) and only acts in `table`.
- Property `vertical_plane`: true for `floor` and `suspended`.
- In a vertical-plane scene there is no table body and no ground torsion
  clutch. `ground_enabled = False` (`--no-ground`) with a vertical-plane
  scene is refused with a message, instead of being silently ignored (010
  ignored it; 012 refused it).
- In `table`, every output is unchanged: same CSV columns and values, same
  JSON apart from the new parameter keys (`scene`, `mu_floor`,
  `suspended_unit`).

### Gravity and guide

- Gravity is set once in `create_system`: (0, 0, −g) in `table`,
  (0, −g, 0) in a vertical-plane scene.
- In a vertical-plane scene each shell's guide locks z and the two tipping
  rotations; x, y and the rotation about z stay free (as 012).
- In `suspended`, the pinned unit's guide also locks x and y at its initial
  centre: an ideal pin. Its shell stays free to turn about z, its rotors and
  wheel keep their usual relative rotations and its motor stays powered
  (as 010).

### Placement (all through `unit_centres`)

- `unit_centres(p)` stays the only source of the initial centres, so
  `--layout` (spec 011) works in every scene and the `layout` report of
  the run JSON gives the centres the run really starts from.
- `table`: unchanged.
- `floor`: the regular ring keeps `ring_positions`' orientation (edge A–B
  at the bottom). The regular ring or the snapped layout is translated in y
  so that the lowest rim touches the floor (lowest centre at y = R). The
  report adds the scene and that shift.
- `suspended`: new field `suspended_unit`, `auto` (default) or a unit
  letter. With the regular ring, `auto` pins unit N // 2 (D for N = 6, as
  in 010), and the ring is rotated about its centroid so that the pinned
  unit is straight above it; this works for any N ≥ 3. With a layout, the
  centres are kept as given (no rotation): `auto` pins the highest centre,
  and a tie within 1 µm is refused with a message asking for a letter. A
  letter outside the ring is refused. N = 2 is refused in `suspended`. The
  report adds the scene and the pinned unit.
- The table fit check (`ground_width`) only runs in `table`.

### Floor contact (port of 012)

- A fixed floor body at y = 0 is the contact partner; no Bullet shape
  collides with it, and its size plays no role.
- `CircularContacts` adds analytic NSC contacts between the floor and the
  lower point of each rim: the shell, and the outer free wheel when present
  (same radius R). Normal +y, gap y − R, skipped when the gap exceeds twice
  the collision envelope.
- New field `mu_floor` = 0.30 (exploratory estimate from 012, no source),
  finite and ≥ 0, used only in `floor`. Chrono solves N ≥ 0 and
  |Ft| ≤ `mu_floor` N.

### Outputs

- CSV, `floor` only (as 012): `com_x_m`, `com_vx_m_s` (mass-weighted
  horizontal position and speed of the whole ring), `floor_Fx_N`,
  `floor_Fy_N` (reaction of the floor on the ring), `floor_clearance_m`
  (smallest rim clearance) and `<X>_body_bottom_vx_m_s`,
  `<X>_wheel_bottom_vx_m_s` (slip speed at each rim's lowest point).
- CSV, `suspended` only (new): `pin_Fx_N`, `pin_Fy_N`, the reaction of
  the pin on the ring.
- JSON: the `view` and `contact` assumption strings per scene; in `floor`,
  012's summary keys (`com_dx_m`, `min_sampled_clearance_m`, `post_ramp`,
  the travel measured from the first step at or after the end of the motor
  ramp); in `suspended`, a `suspension` block (pinned unit, constraint,
  gravity).
- GIF and replay: in a vertical-plane scene the view is face-on with plot y
  up; `floor` draws the floor and gives `mu_floor` in the title (012);
  `suspended` marks the pinned unit. `make diag` and `make replay` still
  read every existing CSV.

### Configs

- `configs/ring6_floor.json`: 012's file with `"scene": "floor"` in place
  of `"ground_model": "floor"` (A and B at +1.7 V, C to F at 0 V,
  `mu_floor` 0.3, 2 s at dt = 1e-4 s).
- `configs/ring6_suspended.json`: 010's `ring6_vertical.json` with
  `"scene": "suspended"` in place of `vertical` and without the redundant
  `ground_enabled` (alternating ±1.7 V, 2 s at dt = 1e-4 s).

## Physics and assumptions

- Gravity along −y in the vertical plane, each body with its own weight.
  The planar guides stand for the real robots lying in one plane; the real
  out-of-plane rocking is not modelled (as in `table`).
- New physics compared with `table`: under in-plane gravity the eccentric
  rotors and the free rotor act as pendulums. 012's static test sets the
  eccentricities to 0 to avoid it. To be stated in `docs/model.md`.
- `mu_floor` = 0.30 is an exploratory estimate for rim and floor together,
  independent of `mu_ground`, `mu_shells` and `mu_magnets` (Hugo, spec 012).
- The floor contact uses half of `compliance_shells` on each of the two
  materials, so that Chrono's composite compliance (the sum) equals
  `compliance_shells`. This is stated in a code comment.
- The load split between the two rims of a unit depends on the contact
  model: 50/50 with the estimated rim compliance (1e-7 m/N), 78 % on the
  motorised rim with rigid rims (012's check). The real split is unknown.
- The pin of `suspended` is ideal (rigid, no friction about z).
- ±1.7 V in both new configs: Hugo's choice, because of the reported risk
  of damaging the real motors above 3 V (decisions 2026-12-28).

## Files concerned

- `src/granulobot/parameters.py`: `scene`, `mu_floor`, `suspended_unit`,
  `vertical_plane`, validation; the table fit check limited to `table`.
- `src/granulobot/__main__.py`: `--scene`, `--mu-floor`.
- `src/granulobot/simulation/layout.py`: the floor shift and the suspended
  rotation in `unit_centres`, the pinned unit, the report.
- `src/granulobot/simulation/world.py`: gravity, no table in vertical
  scenes, the floor body.
- `src/granulobot/model/unit.py`: the guide per scene, the pin.
- `src/granulobot/model/contacts.py`: the floor contacts.
- `src/granulobot/simulation/recording.py`, `simulation/loop.py`: the CSV
  columns, the JSON keys and the post-ramp travel.
- `src/granulobot/output/animation.py`: the face-on view, the floor, the
  pinned unit.
- `configs/ring6_floor.json`, `configs/ring6_suspended.json` (new).
- `tests/test_physics.py`, `tests/test_dynamics.py`.
- `AGENTS.md` (flags, configs, run recipes, the y-up convention of
  vertical scenes), `docs/model.md` (the two scenes, from 010 and 012),
  `docs/architecture.md` (call flow), `docs/decisions.md` (the 2026-12-17
  floor contact decision of 012).

## Planned tests

- `make test`:
  - `scene` validation: unknown value; `--no-ground` with `floor` or
    `suspended`; `mu_floor` negative or not finite; `suspended_unit` not a
    letter of the ring; N = 2 in `suspended`; a tie of highest centres.
  - Placement: in `floor`, lowest centre at y = R for the regular ring and
    for a layout, all rims at or above the floor, report equal to the
    centres used; in `suspended`, pinned unit straight above the centroid
    for N = 3 to 8, `auto` = D for N = 6, `auto` = highest centre for a
    layout; in `table`, the centres are the same as before.
  - The two new configs load and pass `check`.
- `make validate`:
  - from 012: the free ring on a frictionless floor (no horizontal drift of
    the centre of mass) and the weight, slip and lift-off test (floor normal
    load = 2 M g at rest for two units, M g / 2 per rim with the rim
    compliance, zero reaction in flight, friction opposing an imposed slip,
    Coulomb bound);
  - from 010: in `suspended`, the pin stays fixed (to 1e-10 m), its shell
    and rotor turn, a free body falls by g dt in one step, no table and no
    clutch;
  - new: at rest in `suspended`, the pin reaction balances the total weight
    of the ring;
  - regression: a 0.2 s `table` run of `configs/ring6_alternating.json`
    gives a CSV identical to `main`'s.
- Scenarios:
  - `configs/ring6_floor.json` and 012's four controls at dt = 1e-4 s, 2 s.
    012 reported these numbers (centre of mass Δx after 2 s): all 0 V
    +0.010 mm; A and B +1.7 V −8.248 mm; A and B −1.7 V +7.817 mm; A and B
    +1.7 V with μ = 0: 0.000 mm (A/B midpoint +9.393 mm). The port should
    reproduce them closely. The regular ring's placement does not change
    with spec 011, so any gap has to be explained.
  - `configs/ring6_suspended.json`, 2 s: the pin holds, no detachment,
    overlaps at the µm level. 010 ran with the prototype dimensions
    (before spec 009), so there is no number to match, only a sanity check.

## Out of scope

- The voltage schedule and the seeded initial rotor phases used by Hugo's
  journal entries 12 and 13 (a later spec, when needed), and moving those
  results to `main` (they stay on the archive tag until rerun).
- The accelerometer (spec 013, postponed).
- The rim friction model, slopes, out-of-plane motion, a compliant grip,
  the calibration of `mu_floor` against the real robots.
- At the merge, the rows of 010 and 012 in `specs/README.md` become
  `dropped`, with "folded into spec 014" as the summary; their branches are
  archived as tags in the clean-up step, not here.
- Reading the run files of Hugo's branches from `main`: a 012 JSON
  (`"ground_model": "floor"`) replays as a table run (no floor, wrong
  y label), and a 010 JSON (`vertical` key) raises a `TypeError`. Those
  results stay on the archive tags until rerun from `main`, so journal
  entries 12 and 13 must say "not replayable from main".

## Deviations

Small choices made during the implementation, where the spec was silent or
a planned test could not be run as written:

- `summary.layout` also gets `centres_m` for the regular ring in the
  vertical-plane scenes (the table report stays `{"source": "regular"}`),
  so the report always gives the centres the run starts from. With the
  regular ring, `suspended` also reports `rotation_rad`.
- A letter in `suspended_unit` with the regular ring rotates that unit to
  the top, as `auto` does with N // 2. The spec only described `auto`.
- The format of `suspended_unit` (`auto` or one letter A to Z) is checked in
  every scene; the "letter outside the ring" check only in `suspended`.
- The pin reaction is read from the guide at the sampled step, before the
  next Chrono step, like the contact forces: it is the reaction of the
  previous step, and the first row is 0.
- The static pin test uses a rigid triangle (N = 3, ideal links, no
  magnetism, no motors, no armature, centred rotors) hanging from B. A
  hexagon is a mechanism under its own weight (it sags, as in Fig. 4B), so
  it is never at rest. The test also spins the pinned shell by about 1 rad
  to check the conversion to the world frame.
- The automated table regression compares a 0.1 s run with values recorded
  from `main` d0907cc (positions to 1e-9 m, angles to 1e-7 rad, column
  count, no new columns), so that it still means something after the merge
  and on Hugo's machine. The 0.2 s byte-identical CSV check was done by
  hand (Results).
- In the vertical-plane GIF the y axis is labelled "y (m, up)".

## Results

Implementation of 2026-12-28, macOS, PyChrono 10.0.0.

### Tests

- `make test`: 38 tests, OK (33 before; 5 new in `Scenes`: validation,
  table centres unchanged, floor placement, suspended placement for N = 3
  to 8, the two configs).
- `make validate`: 23 tests, OK (18 before; 5 new: `TableRegression`,
  `Floor` × 2 from 012, `Suspended` × 2, one from 010 and the new pin
  reaction test). The pin reaction of the hanging triangle is 3 M g to
  1e-6 relative, Fx = 0, and still after the pinned shell has turned.

### Regression in `table`

`main`'s `src` (`git archive main src`) and the branch, both run with
`--params configs/ring6_alternating.json --dt 1e-4 --duration 0.2
--no-gif`: the CSVs are byte-identical (`cmp`). In the JSON, only the
parameter keys `scene`, `mu_floor` and `suspended_unit` are new; the
other parameters, the assumptions and the summary are equal.

### Floor scenarios (2 s, dt = 1e-4 s)

`configs/ring6_floor.json` and its variants. The port gives a CSV
byte-identical to Hugo's own 012 code (`origin/feature/012-floor-locomotion`)
run on the same machine for A and B at +1.7 V, so the remaining gap to his
reported numbers comes from the platform (his runs were on Ubuntu) or the
rounding: −8.2475 mm prints as −8.248 or −8.247.

| Commands | CoM Δx (mm) | 012 | A/B midpoint Δx (mm) | 012 |
| --- | ---: | ---: | ---: | ---: |
| All 0 V | +0.010 | +0.010 | +0.011 | +0.011 |
| A and B +1.7 V | −8.247 | −8.248 | +0.012 | +0.012 |
| A and B −1.7 V | +7.817 | +7.817 | +0.010 | +0.010 |
| A and B +1.7 V, μ = 0 | 0.000 | 0.000 | +9.393 | +9.393 |
| Alternating ±1.7 V | −1.590 | −1.590 | −1.607 | −1.607 |

In every run no magnet pair crosses the 3 mm separation threshold, the
largest shell overlap is 2.7 µm (012: below 2.8 µm), and the smallest
sampled rim clearance is −0.2 µm (the rim compliance).

### Suspended scenario (2 s, dt = 1e-4 s)

`configs/ring6_suspended.json`, D pinned straight above the centroid:

- the pin holds: D's centre moves by 2.3e-13 m at most;
- no detachment: every coupled pair stays close, no separation event;
- largest shell overlap 2.5 µm;
- the ring sags as in Fig. 4B: the A–D distance grows from 96.1 to
  109.4 mm, B–E and C–F shrink to 88.0 mm, and the centroid drops by
  6.7 mm;
- pin reaction: mean Fy 5.784 N over the run for a ring weight of
  6 M g = 5.768 N (the difference is the centroid's momentum change), Fy
  oscillating between 3.0 and 8.5 N as the ring bounces; Fx stays within
  ±0.19 N, mean 0.0002 N.

The GIFs of A and B at +1.7 V on the floor and of the suspended ring were
checked frame by frame (start, middle, end): the floor is drawn with μ in
the title, the pin is marked on D, y points up. `make diag` reads the new
floor and suspended CSVs and the kept ones in `results/`; `make replay`
rebuilds a floor GIF.

## Review

Independent review (separate agent, 2026-12-28) of the uncommitted change
against `main` d0907cc. It reran both suites (38 and 23 tests, OK) and
short runs of edge cases: floor and suspended with
`configs/layout_ring6_irregular.json`, suspended with N = 3 and 7, floor
with N = 2, a mirrored layout in both scenes, `suspended_unit` A with a
layout and G with 6 units, `--no-ground` with floor, suspended with 2
units, and replay and `make diag` of new and kept CSVs. In every run the
reported `centres_m` equal the first CSV row. It found no bug: gravity, the
guides, the floor contact (normal, gap, slip vx + R ωz, compliance sum),
the pin reaction (frame and sign), the post-ramp travel and the table path
check out, and nothing of 010 or 012 was lost or duplicated. Findings and
what was done:

1. Doc: `AGENTS.md` said `suspended_unit` names another unit without saying
   there is no CLI flag. Fixed: "(a key in a `--params` file; there is no
   CLI flag)".
2. Doc: layouts were described as top view only; in a vertical scene the
   same x, y are read face-on with y up, which decides the highest unit and
   the floor contact. Fixed in `docs/model.md`, Scenes, with the example of
   the irregular layout (`auto` pins E, 0.1 mm above D).
3. Test gap: no end-to-end check of a layout in a vertical scene. Added
   `Suspended.test_layout_start_and_pin_match_the_report` (reported centres
   = first CSV row, reported pinned unit = the unit pinned in the system).
4. Test risk: the table golden values were recorded on macOS with a
   1e-9 m tolerance. Loosened to 1e-7 m, 1e-5 rad and 1e-3 rad/s, still far
   below the effects of interest. Still to confirm on Hugo's Ubuntu.
5. Nit: Hugo's run files do not replay correctly from `main`. Acceptable,
   since they stay on the tags; written in Out of scope.
6. Nit: a letter with a layout can pin a unit that is not the highest (an
   inverted pendulum), silently. Fixed: `simulate` prints a warning.
7. Nit (inherited from 012): a floor contact only exists below a 20 µm gap,
   so a fast landing can sink by up to v·dt before it appears. Written in
   `docs/model.md`, Floor; the current runs are far from it.
8. Nit: `unit_centres` is recomputed in several places. Cheap and
   deterministic; left as is.

Process note: during the implementation, two code edits were made through
the shell (a Python script on `parameters.py`, a `sed` on one number in
`tests/test_dynamics.py`), against the repo rule. Both were on this branch,
the content is as intended, and the review covered them.
