# Specs

One folder per code change: `specs/NNN-<name>/spec.md`, worked on in branch
`feature/NNN-<name>`. The procedure is in `.agents/skills/feature/SKILL.md`.
Ideas not yet scheduled go to `IDEES.md`.

Two people write specs in parallel. Pick NNN as the next free number here
right after pulling `main`. If both pick the same number, the one who merges
second renumbers their spec (folder, title, row below and branch). On a merge
conflict in this table, keep both rows.

Status values: `draft` (waiting for approval), `approved` (being implemented),
`review`, `merged`, `dropped`, `postponed` (written and reviewed as a spec,
not implemented on purpose, to be taken up later; the row says when).

| NNN | Name | Status | Summary |
| --- | --- | --- | --- |
| 001 | remove-dead-code | merged | Delete `unite.py`, `test_3_granulobots_simple.py` and `test_2_granulobots.py` |
| 002 | src-layout | merged | Move the code to `src/granulobot/`, `tests/`, `scripts/`, `configs/`; rename `01_`/`04_` to `references/`, `cad/` |
| 003 | split-simulator | merged | Split `simulator.py` into `model/`, `simulation/`, `output/`; move the pure laws out of `parameters.py` |
| 004 | translate-internals | merged | Translate identifiers, comments and messages to English; outputs unchanged |
| 005 | translate-interface | merged | Translate parameters, CLI flags, CSV/JSON, GIF, campaign to English; old run files no longer readable |
| 006 | n-unit-ring | merged | Any number of units on a regular ring (N = 2..26); 6-unit alternating-bias config (eq. 8) |
| 007 | self-oscillation | merged | Eq. 2 controller (`--mode oscillator`), one voltage function per motor mode, motor armature inertia in every mode (roadmap step 1b) |
| 008 | ground-torsion | merged | Ground torsion as an exact Coulomb limit (1D clutch, N = M g) instead of NSC spinning friction, which grows as 1/dt (journal entry 9) |
| 009 | paper-dimensions | merged | Paper's unit dimensions as the defaults (R = 24 mm, H = 62 mm, hollow magnets Ø 12/3 × 15.5 mm); old values kept in `configs/prototype_hugo.json` |
| 010 | vertical-ring | dropped | Hugo's suspended vertical ring (branch `feature/010-vertical-ring`), folded into spec 014 as `scene = suspended` |
| 011 | initial-layout | merged | Start from given unit centres (`--layout` JSON or `initial_centres`), snapped to a nearby coupled ring, with a scale check and the corrections reported (roadmap step 2) |
| 012 | floor-locomotion | dropped | Hugo's free vertical ring on a frictional floor (branch `feature/012-floor-locomotion`), folded into spec 014 as `scene = floor`; its timed voltage sequence comes back as spec 015 |
| 013 | accelerometer | postponed | Specific force at a point of each shell, in the shell's axes (Hugo). Taken up once the floor locomotion is driven by on-board sensing and the real sensor is known (decisions 2026-12-28) |
| 014 | vertical-plane | merged | One `scene` parameter (`table`, `floor`, `suspended`) with in-plane gravity, rebuilt on `main` from Hugo's 012 with his 010 folded in; placement through `unit_centres` (decisions 2026-12-28) |
| 015 | voltage-schedule | merged | Targets that change during a run (`voltage_schedule`, piecewise constant, voltage and oscillator modes), to rerun Hugo's floor roll (journal entry 12) from `main` |
