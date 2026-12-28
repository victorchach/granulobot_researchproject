# 015: Voltage schedule (targets that change during a run)

Status: merged (2026-12-28)
Branch: `feature/015-voltage-schedule`

## Need

Today each unit's target voltage is constant for the whole run
(`target_voltages`, `--voltages`). Hugo's floor roll (journal entry 12,
2026-12-17) switches the driven units about every second and moves the ring
227.8 mm in 6 s, but it ran through a one-off Python driver that was not
kept, so it cannot be rerun from `main` (decisions 2026-12-28). Constant
drives do not roll the ring: they only shear it (spec 014, Results).
A preview with a scratch driver on `main`'s floor scene gave +228.7 mm
(2026-12-28, `runs/rolling_preview/`), so the floor model is ready; only the
way of giving the targets is missing.

The floor locomotion is an official line of work (decisions 2026-12-28).
How it is driven will change later to match the real robots; a schedule of
targets is the simplest drive that any later controller can be compared
with.

## Expected behaviour

- New field `voltage_schedule` in `Parameters`, set from a `--params` file
  (no CLI flag): a list of `[t_s, [V_A, ..., V_N]]`, one voltage per unit in
  order A, B, .... Empty (the default) means no schedule: every run behaves
  exactly as today.
- Validation (`check`), each refusal with a message:
  - the first entry is at t = 0;
  - the times are finite and strictly increasing;
  - each voltage list has `n_units` finite entries;
  - only in `voltage` and `oscillator` mode (the modes that use target
    voltages); refused in `speed` and `torque`.
- The targets are piecewise constant. Entry k is in force from the first
  time step whose time is at or after t_k − dt/2 (so that a switch lands on
  the step nearest t_k despite the rounding of t), until the next entry.
- With a schedule, the motor law takes its targets from the schedule, not
  from `target_voltages`:
  - `voltage` mode: U_i = V_i(t) · ramp;
  - `oscillator` mode: |u_i| = |V_i(t)| · ramp, so the schedule sets the bias
    amplitude over time; the sign memory of eq. 2 is unchanged, and the
    initial direction comes from the signs of the first entry.
  - The start ramp (`startup_ramp`) acts once, at the start, as today (it
    multiplies the scheduled target until t = `startup_ramp`).
  - `target_voltages` is not used. The CLI refuses `--voltages` together
    with a schedule, instead of ignoring one of them silently.
- Outputs: the CSV already records each unit's applied voltage
  (`<X>_voltage_V`), which shows the switches; no new column. The run JSON
  keeps the schedule in its parameters, and the summary adds
  `voltage_schedule` with the number of entries and the switch times.
- `make replay` and `make diag` work on runs with a schedule, and on every
  existing CSV.
- New config `configs/ring6_floor_rolling.json`: the floor scene of
  `configs/ring6_floor.json` (`mu_floor` = 0.3), 6 s at dt = 1e-4 s, with
  Hugo's schedule (`results/2026-12-17-floor-rolling/README.md` on the tag
  `archive/hugo-012-floor-locomotion`):

  | Start (s) | A | B | C | D | E | F |
  | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | 0.00 | 0 | −1.7 | +1.7 | 0 | −1.7 | +1.7 |
  | 0.85 | 0 | +1.7 | −1.7 | 0 | +1.7 | −1.7 |
  | 1.90 | +1.7 | 0 | −1.7 | +1.7 | 0 | −1.7 |
  | 2.95 | −1.7 | 0 | +1.7 | −1.7 | 0 | +1.7 |
  | 4.00 | −1.7 | +1.7 | 0 | −1.7 | +1.7 | 0 |
  | 5.05 | +1.7 | −1.7 | 0 | +1.7 | −1.7 | 0 |

## Physics and assumptions

- None new: the motor law, the ramp and the limits (`max_voltage`,
  `max_current`, `max_torque`) are unchanged; only the target changes with
  time. A switch is a step in the target voltage; the motor's electrical
  and armature dynamics smooth it as for any change of voltage.
- At 0 V a unit still brakes electrically (unchanged).
- The schedule values (±1.7 V, switch times) are Hugo's choices for the
  floor roll, below the reported 3 V risk for the real motors
  (decisions 2026-12-28). They are a test drive, not a calibrated gait.

## Files concerned

- `src/granulobot/parameters.py`: `voltage_schedule`, its validation.
- `src/granulobot/model/motor.py`: the targets at time t (one function used
  by `voltage` and `oscillator` mode).
- `src/granulobot/model/unit.py`: the initial oscillator sign from the
  targets at t = 0.
- `src/granulobot/__main__.py`: refuse `--voltages` with a schedule.
- `src/granulobot/simulation/loop.py` or `recording.py`: the summary entry.
- `configs/ring6_floor_rolling.json` (new).
- `tests/test_physics.py`, `tests/test_dynamics.py`.
- `AGENTS.md` (the config and its run recipe), `docs/model.md` (motor
  section), `docs/architecture.md` if the call flow changes.

## Planned tests

- `make test`:
  - validation: first entry not at 0, times not increasing or not finite,
    wrong number of voltages, a voltage not finite, a schedule in `speed`
    or `torque` mode;
  - the targets at time t: before, at and after each switch, with the
    dt/2 rule, and the last entry held to the end;
  - no schedule: the targets are `target_voltages`;
  - the new config loads and passes `check`.
- `make validate`:
  - a short table run with a schedule that switches mid-run: the applied
    voltages in the CSV change at the expected sample, with the ramp at the
    start;
  - `oscillator` mode with a schedule: initial signs from the first entry,
    bias amplitude following the schedule;
  - the existing table regression still passes (no schedule: outputs
    unchanged).
- Scenarios:
  - `make sim NAME=roll ARGS="--params configs/ring6_floor_rolling.json"`:
    the ring rolls; the centre of mass travel after 6 s should be close to
    the preview (+228.7 mm) and to Hugo's +227.8 mm. Any gap is explained
    (the switch rule may move a switch by one step compared with either
    driver).
  - The same at dt = 2e-4 s: Hugo got +232.4 mm (2 % from 100 µs).

## Out of scope

- Smooth or periodic drives (Hugo's 1 Hz sine of journal entry 13), closed
  loop drives that switch on a sensor (spec 013, postponed), a CLI flag for
  the schedule.
- Seeded initial rotor phases (journal entry 13): a later spec.
- Keeping the roll in `results/`: done after the merge with `keep-result`,
  as a new journal entry that replaces the "not rerunnable yet" status of
  entry 12 for its rolling part.

## Results

- `make test`: 43 tests, OK (38 before; new `VoltageSchedule` class:
  targets at time t around each switch with the dt/2 rule, no schedule,
  validation, the 6-unit count check, the rolling config).
- `make validate`: 26 tests, OK in 65 s (24 before; new `VoltageSchedule`
  class: a table run switching at 0.05 s, with the ramp at the start and the
  applied voltage changing between the 0.050 s and 0.055 s samples, since a
  row holds the voltage of the step before it; and `oscillator` mode with
  G = α = 0, initial signs from the first entry and |U| following the
  schedule).
- Regression: `configs/ring6_alternating.json`, 0.2 s at dt = 1e-4 s, run
  with `main`'s source (`git archive main src`) and with the branch: the CSVs
  are byte-identical.
- The CLI refuses `--voltages` with a schedule, with the message of the
  spec.
- Why the dt/2 rule: Chrono's clock reaches 0.84999… at step 8500 and
  1.89999… at step 19000 at dt = 1e-4 s, so a plain `t >= t_k` test switches
  one step late there (0.1 ms); the other three switches are on time.
- `configs/ring6_floor_rolling.json` (6 s): the ring rolls to the right, no
  magnet pair separates, smallest sampled rim clearance −3.9 µm
  (−14.2 µm at 200 µs).

  | dt | Centre of mass Δx, 6 s | From the end of the ramp | Hugo | Preview (scratch driver, `t >= t_k`) |
  | --- | ---: | ---: | ---: | ---: |
  | 100 µs | +228.5 mm | +215.7 mm | +227.8 mm | +228.7 mm |
  | 200 µs | +232.4 mm | +219.6 mm | +232.4 mm | |

  The 200 µs run gives Hugo's number. At 100 µs the three drivers differ by
  under 0.4 %: the switch steps differ by one step between them (Hugo's
  driver was not kept), and a 6 s roll with landings amplifies a 0.1 ms
  shift a little. The two time steps differ by 1.7 %.

## Review

Independent review (separate agent, 2026-12-28) of the uncommitted change
against `main`. It reran both suites (43 and 26 tests, OK) and probed the
switch rule with a dt that does not divide t_k (dt = 3e-4: the 0.85 s
switch lands at step 2833, t = 0.8499), a switch during the ramp, the
2-unit bench and the suspended scene, `make diag` and `--replay` of a
scheduled run, and bad inputs (bools, NaN, inf, strings, nested lists,
3-element entries, wrong unit count, `--units 4` on the 6-unit config,
`--mode speed`). It found no bug: the switch rule, the row/step offset, the
ramp, the oscillator signs, the unchanged no-schedule path and the summary
check out, and nothing mutates `Parameters` during a run. Findings and what
was done:

1. Spec gap: a `--params` file that sets both `target_voltages` and
   `voltage_schedule` (or two files, e.g. `ring6_floor.json` then
   `ring6_floor_rolling.json`) drops `target_voltages` silently; only the
   CLI `--voltages` is refused. Decided: the schedule wins over any
   `target_voltages` from a file (a later file overriding an earlier one is
   the normal `--params` behaviour). Written in `docs/model.md`.
2. Validation: `"voltage_schedule": 5` raised a raw `TypeError`. Fixed: a
   list or tuple is required, with a `ValueError`; test added.
3. Nit: entries at or after `duration`, or less than dt apart, are accepted
   but never apply. Fixed: `simulate` prints a warning; written in
   `docs/model.md`.
4. Nit: the schedule needs exactly `n_units` voltages while
   `target_voltages` may have extra values. Intended (exact is safer);
   written in `docs/model.md`.
5. Test gap: no automated test of the CLI refusal. Added
   `VoltageSchedule.test_cli_refuses_voltages_with_a_schedule` (patched
   `sys.argv`, `SystemExit`, the simulation not started).
6. Test gap: the oscillator test used the same signs in both entries, so it
   would not catch a reset of the sign from a later entry. Fixed: 2-unit
   bench, second entry with opposite signs; the voltages keep each rotor's
   sign and take the new size.
7. Doc: the index row said `approved` during the review. Set to `review`.
