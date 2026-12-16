# 009: Paper dimensions as the defaults

Status: merged
Branch: `feature/009-paper-dimensions`

## Need

The simulator's defaults are the dimensions of a prototype Hugo described
in October (R = 35 mm, H = 50 mm, magnets Ø 8 × 10 mm). The late-October
team meeting already set the paper's dimensions as the target, "applied
later" (`docs/decisions.md`, late October 2026; `docs/roadmap.md`,
cross-cutting).

They are needed now for two reasons:

- Roadmap step 2. The supervisor's lab will film a liquid-state experiment
  from above with the paper's robots. The initial unit centres taken from
  that video will be used as they are (spec 011, initial layout), which
  only works if the simulated units have the size of the filmed ones.
- Roadmap step 1b. The prediction sent to the supervisor's student for the
  17.5 Hz pair vibration (`specs/IDEES.md`, step 1b) was computed with the
  prototype. The gyro measurement he will make is on the paper's robots,
  so the comparison needs the same dimensions.

## Expected behaviour

- `Parameters()` defaults describe the paper's unit (table below). Every
  changed default records its source next to it.
- Same CSV/JSON columns. One CLI change, added after the review:
  `--params` can be given several times, applied in order, a later file
  overriding an earlier one (`Parameters.update_from_files`). Without it a
  prototype run of a ring scenario cannot be rebuilt from the two files.
- `configs/prototype_hugo.json` holds every default this spec changes, with
  its old value, so that `--params configs/prototype_hugo.json --params
  <scenario>.json` reproduces a run made before this spec. The existing configs (`ring6_*.json`) do not set
  dimensions and follow the new defaults.
- The run JSON already records all parameters; no change needed there.

## Physics and assumptions

Sources: the paper's Materials and Methods ("Robotic prototype") and fig. 8
caption (`references/scirobotics.adh4130.txt`), and the CAD files of the
real unit (`cad/Granulobot-Design/Mechanical_Design/*.STL`, in mm).

| Parameter | Now (prototype) | New | Source |
| --- | --- | --- | --- |
| `R` | 0.035 m | 0.024 m | Paper: outer wheel diameter 2r = 48 mm. CAD: the lower and upper gear wheels fit a circle of radius 24.0 mm (residual 0.1 mm). |
| `H` | 0.050 m | 0.062 m | Paper: overall width l = 62 mm (along the axis). CAD: the two gear wheels alone span about 59 mm. |
| `M` | 0.098 kg | unchanged | Paper: 98 g, with motor, PCB, bearings, magnets and two batteries. Already the paper's value. |
| `magnet_outer_diameter` | 0.008 m | 0.012 m | Paper: hollow cylindrical N54 magnets, "3 mm by 12 mm by 15.5 mm", read as inner Ø 3, outer Ø 12, length 15.5 (confirmed by Victor, 2026-12-16). |
| `magnet_inner_diameter` | 0 (solid) | 0.003 m | Same sentence: hollow, held on a shaft. |
| `magnet_thickness` (height) | 0.010 m | 0.0155 m | Same sentence. |
| `free_rotor_mass` | 0.010 kg, estimate | 0.015 kg, derived estimate | The magnet alone is 12.3 g (1.643 cm³ at 7.5 g/cm³, the typical density of sintered NdFeB), more than the old estimate. Plus about 2.7 g: printed parts (`Passive_Rotor` and `MagnetRod_sleeve` STL, 0.53 cm³, about 0.6 g of resin at 1.17 g/cm³), a Ø 3 mm steel shaft (about 1 g) and the two small bearings (unknown, about 1 g). |
| `free_rotor_eccentricity` | 0.004 m, estimate | 0.0177 m, derived estimate | Nearly all that mass sits at the magnet, 18 mm from the axis; the printed arm (0.44 g) is nearer the axis. |
| `free_rotor_inertia` | 0.010 × 0.020² kg·m², estimate | 5.1e-6 kg·m², derived estimate | About the pivot: 14.6 g at 18 mm (4.7e-6), the magnet's own inertia (0.2e-6) and the arm (0.1e-6). Gives 0.4e-6 kg·m² about the centre of mass. |
| `wheel_mass` | 0.008 kg, estimate | 0.014 kg, derived estimate | The outer free wheel is the upper gear (paper: "a freely rotating second wheel ... at the top"). CAD `Upper_gear_V20_gear`: 11.8 cm³, about 13.8 g at 1.17 g/cm³ (ABS-like PolyJet resin, estimate). Included in M. |
| `remanence` | 1.45 T, "N54 estimate" | 1.45 T | Paper confirms grade N54; the value stays the typical N54 remanence. Only the comment changes. |
| `active_rotor_mass`, `active_rotor_inertia` | 0.036 kg, 0.036 × 0.020² kg·m² | unchanged | Paper, fig. 8: I_θ = 0.036 kg × (0.020 m)². Already the paper's values. |

What stays, and why:

- The magnets stay flush (`magnet_recess` = 0; confirmed by Victor on the
  real units, 2026-12-16), so their centres sit at
  R − Ø/2 = 18 mm from the axis. The paper's rotor radius of revolution
  r0 = 20 mm is for a point-mass inertia I = m r0² (Materials and
  Methods), not the magnet's position, so it does not contradict 18 mm.
  The CAD hub fits a radius of about 17 to 18.6 mm, which is consistent,
  but the parts are drawn in separate frames, so the CAD does not give the
  assembled magnet position.
- Estimates with no source in the paper or the CAD stay as they are and keep
  their "estimate" comment: the active rotor eccentricity (8 mm; the magnet
  alone puts it at 6.2 mm or more), `wheel_thickness` (the contact band of
  each wheel in the model, not the gear height),
  `body_inertia_factor`, `mu_*`, compliances. Scaling them with R would be
  a guess dressed as a rule. They all still give positive inertias about the
  centre of mass at R = 24 mm (checked by `Parameters.check`).
- Motor, gearbox and controller parameters come from the paper and do not
  depend on the size.

The free rotor and wheel values are derived estimates: weighing one free
rotor and one upper wheel would replace them.

Expected effects, to be measured in the reruns, not assumed:

- The magnet moment grows about 3.3 times (volume 1650 mm³ against
  503 mm³), so the pair force at contact grows too (about twice, by a
  dipole estimate at a contact distance of 12 mm against 8 mm).
- The shell inertia about its axis drops about 2.1 times (R² ratio), and the
  magnet lever arm from 31 to 18 mm. The cycle, the 17.5 Hz pair mode and
  the stable time step can all move.

## Files concerned

- `src/granulobot/parameters.py`: the defaults and their comments;
  `update_from_files` (repeatable `--params`).
- `src/granulobot/__main__.py`: `--params` with `action="append"`.
- `configs/prototype_hugo.json`: the old values of every changed default;
  its `origin` says it reproduces runs made before spec 009.
- `tests/test_physics.py`: two literals written for R = 35 mm (the ring side
  `2 * 0.035 + 5e-5` and the ground torsion limit `... * 0.035`) use `p.R`
  instead.
- `tests/test_dynamics.py`: no literal on the dimensions; checked by running it.
- `docs/model.md` (geometry text, magnets section, parameter origins),
  `docs/decisions.md` (new entry), `src/granulobot/__main__.py` (docstring:
  magnet size), `src/granulobot/simulation/recording.py` (the run JSON's
  magnet description reads the parameters instead of "8 mm, 10 mm"), `docs/roadmap.md` (cross-cutting item
  done), `AGENTS.md` (the `prototype_hugo.json` line), `specs/IDEES.md`
  (remove "Switch the defaults to the paper's dimensions").

## Planned tests

- `make test`, `make validate` pass.
- A test in `tests/test_physics.py` that `Parameters()` loaded with
  `configs/prototype_hugo.json` gives back the old defaults (R = 0.035,
  H = 0.050, magnets Ø 8 × 10 mm solid, free rotor and wheel estimates).
- Reruns, before and after, to report in the spec (local in `runs/spec009/`):
  - 2-unit bench, 0.2 s (`--units 2 --voltages 0.3 0 0`): max overlap and
    pair distance.
  - Liquid ring of 6 (`configs/ring6_alternating.json`), 2 s at
    dt = 1e-4 s: alternation, sum of rotor speeds, pair distances, rotation
    speed.
  - Self-oscillating ring of 6 (`configs/ring6_oscillating.json`), 4 s at
    dt = 1e-4 s, and 2 s at dt = 5e-5 s: cycle frequency and amplitude,
    antiphase, the 12–25 Hz pair vibration and its peak frequency, so that
    the prediction for the student's gyro measurement is updated.
  - `--params configs/prototype_hugo.json` on the self-oscillating ring
    gives the numbers of journal entry 10 (4.66 mrad, 0.84 Hz).

## Out of scope

- The magnets' own rotation on their bearings (a model change, `specs/IDEES.md`).
- Gear play, initial layouts (spec 011), any calibration.
- Rerunning the results kept in `results/`: they stay valid for the
  prototype dimensions and their README says which parameters they used.

## Results

Tests: `make test` 25 OK (new `test_paper_dimensions_and_prototype_config`;
the magnet gradient test now runs from contact, d = outer diameter, since
d = 8 mm now lies inside the magnets; the "ring does not fit" check uses a
0.1 m ground, as the smaller hexagon fits on 0.2 m).
`make validate` 16 OK (67 s).

Reruns (local, `runs/spec009/`); "before" is the kept run of journal
entry 10 (`results/2026-12-05-ground-torsion-clutch/`), same code.

- **The prototype config reproduces the old defaults**:
  `--params configs/prototype_hugo.json --params configs/ring6_oscillating.json`
  gives a CSV identical byte for byte to entry 10's `osc6_dt1e-4.csv`.
- **Bench, 2 units, 0.2 s**: the pair stays coupled; max overlap 6.0 µm
  (4.0 before).
- **Magnets**: 26 N at contact (12 N before); moment 1.90 A·m² (0.58).

| Ring of 6, 4 s, dt = 1e-4 s | before (prototype) | after (paper unit) |
| --- | --- | --- |
| Liquid: alternating directions | 100 % | 100 % |
| Liquid: mean shell speed | 3.12 rad/s | 3.12 rad/s |
| Liquid: max overlap | 1.2 µm | 2.5 µm |
| Oscillating: cycle, θ amplitude | 0.83 Hz, 1.313 rad | 0.83 Hz, 1.318 rad |
| Oscillating: antiphase of bias signs | 100 % | 100 % |
| Oscillating: pair vibration, rotor A, 12–25 Hz rms | 4.66 mrad | 1.98 mrad |
| Oscillating: its peak frequency | 17.7 Hz | 20.3 Hz |
| Oscillating: shell rate, 12–25 Hz rms (gyro signal) | 32.9 °/s | 22.1 °/s |
| Oscillating: pair force below 0.5 N | 35 % of the time | 1 % |

- The cycle does not change: it is bounded by the 6 V and 0.4 A limits,
  not by the size.
- The pair vibration is still there, about half as large and a little
  faster. The stronger magnets keep the pair loaded: the contact no longer
  unloads (1 % of the time against 35 %). The prediction for the student's
  gyro measurement becomes about 15 to 22 °/s rms near 20 Hz, depending on
  the window.
- Time step: on the same window (1 to 2 s), dt = 1e-4 and 5e-5 s give
  2.21 and 2.18 mrad, 15.4 and 15.1 °/s, θ amplitude 1.313 rad for both.
  dt = 1e-4 s stays valid for these runs.
- Open: the mass budget. With M = 98 g, the rotors (36 + 15 g) and the free
  wheel (14 g), 33 g remain for the shell, motor, PCB and batteries. A rough
  count of those parts (printed lower gear about 15 g, two 220 mAh cells,
  N20 motor) gives more. The paper's 36 g rotor may include more than the
  rotor itself. Weighing the parts would settle it.

## Review

Independent review (separate agent, 2026-12-16). `make test` passed; no
dimension-dependent bug in `src/` (contacts, unit, animation, analysis read
`p.R` and `p.magnet_*`; the magnet table scales with the diameter). Findings:

1. Reproducing an old ring run did not work: `--params` took one file, and
   the commands in `results/*/README.md` would silently give paper-unit
   numbers. **Fixed**: repeatable `--params`, test of the two-file case,
   note in `results/README.md`, wording in `docs/decisions.md`,
   `docs/model.md`, `AGENTS.md`, `docs/architecture.md`.
2. `prototype_hugo.json` stored `free_rotor_inertia` 4e-06 instead of
   0.010 × 0.020² = 4.000000000000001e-06. **Fixed** (full value, exact
   test); this was the 4.65 against 4.66 mrad gap. The rerun is now
   identical byte for byte.
3. The updated gyro prediction was only in this spec. **Fixed** in
   `specs/IDEES.md` (step 1b) and `docs/roadmap.md`.
4. The free rotor eccentricity (17 mm) did not match its own mass budget
   (17.7 mm). **Fixed** (0.0177 m); the self-oscillating rerun barely
   moves (1.98 mrad, 20.3 Hz, θ 1.318 rad).
5. The gradient test tolerance was loosened without need (the residual at
   the new distances is at most 1.8e-8 N). **Fixed**: back to the absolute
   1e-6 N; only the distances follow the magnet size.
6. Stale "12 N" figures. **Fixed** in `parameters.py` and `docs/model.md`.

Due at merge: the slides backlog item and the Coverage row.
