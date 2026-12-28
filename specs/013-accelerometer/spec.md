# 013: Accelerometer on each Granulobot shell

Status: postponed (decisions 2026-12-28). Written by Hugo on branch `feature/013-accelerometer` (59a939d), copied to `main` unchanged apart from this line.
Branch: `feature/013-accelerometer`

## Need

During a roll, can a unit distinguish its own landing from a shock transmitted
by a neighbour? Hugo needs the signal available on board each robot, alongside
motor commands and simulated motion. The existing CSV records shell position,
angle and angular speed. A second difference of position needs a future sample
and smooths short impacts.

## Expected behaviour

- Add `accelerometer_offset_m` to `Parameters`. It is one vector [x, y, z] in
  metres from the shell centre, expressed in the shell frame, common to all
  units. Require three finite real coordinates. Use [0, 0, 0] as a reference
  when unspecified. Supply `configs/accelerometer_example.json` with
  [0.005, 0, 0] for an illustrative off-centre run via the existing `--params`.
  Record the vector and measurement convention in the run JSON.
- At each CSV sample append `A_accel_x_m_s2`, `A_accel_y_m_s2`,
  `A_accel_z_m_s2` and the same three columns for every other unit.
  Use the existing sample rate (normally 200 Hz). One shared `accel_valid`
  column is 0 at the initial row, with zero placeholders, and 1 thereafter.
  Use the actual elapsed time even for a shorter final interval.
- Use only the previous and current state. Keep all existing columns, GIFs,
  diagnostics and motor commands unchanged. Existing CSV files must still
  work with replay and analysis.
- Check integration with spec 012 when its floor experiment and this feature
  are available together. Main at b1b5159 includes the layouts from spec 011.
  The floor work remains separate. No change to the floor or its controller
  belongs to this branch.

## Physics and assumptions

Saintyves et al. (2024), Materials and Methods, describe a six-axis sensor.
Hugo reports an offset from the centre. We still need the mounting coordinates
and axis orientation. Assume the sensor is rigidly attached to the shell with
its axes aligned with that shell. The 5 mm example is a trial value only.

Let R rotate shell vectors into world coordinates, r be the local offset,
C the shell centre and g the actual gravity vector of the Chrono system.
Rigid-body kinematics give the point velocity v and ideal specific force f.

```text
v = v_C + omega x (R r)
f = R^T (a_C + alpha x (R r) + omega x (omega x (R r)) - g)
```

All quantities inside the parentheses use world axes. The two rotation terms
are the tangential and centripetal accelerations. They exist even if C stays
fixed. At rest an upward axis reads +9.81 m/s² under standard model gravity.
A nonrotating point in free fall reads zero.

For a sample ending at t, take the mean specific force in world coordinates
over the preceding interval and express it in the shell axes at t.

```text
f_sample = R(t)^T ((v(t) - v(previous)) / (t - previous) - g)
```

Use Chrono's `PointSpeedLocalToParent` at the mounting point and
`TransformDirectionParentToLocal` on the shell. Read gravity from the system
to cover both the top view (down along Z) and the side view (down along Y).
This includes the impulse received between samples. Peak heights depend on
sample rate. A rotating sensor that averages in its own axes throughout the
interval can give a different result during rapid turns.

## Files concerned

- `src/granulobot/parameters.py` and `configs/accelerometer_example.json`
  define and check the offset and give a reproducible example.
- `src/granulobot/simulation/loop.py` keeps the last sample time and point
  velocities per run. `simulation/recording.py` computes the channels and
  documents the convention in the JSON assumptions.
- `tests/test_physics.py` and `tests/test_dynamics.py` cover inputs and physics.
- `AGENTS.md`, `docs/model.md` and `docs/architecture.md` describe the output,
  the example, and the limits of the measurement.

## Planned tests

- `make test` checks default and example offsets, invalid lengths, nonnumeric
  values and nonfinite numbers.
- `make validate` checks a supported shell, free fall without spin, a rotated
  shell with gravity along negative Y, and constant and changing spin at a
  known offset. Compare the sampled vectors to the analytical velocity
  differences, including the signs and the zero-offset control.
- Run a short six-unit case twice, at zero and example offsets. Check the
  18 channels, first row, final partial interval, JSON, finite values and
  unchanged original columns. Check analysis and replay with an older CSV.
- Once integrated with 012, compare the channels against rim clearance and
  voltages for C, D and E. Use clearance only as a simulation reference.
  Check whether units in the air see the same shock.

## Out of scope

Motor triggering, phase control, gyroscope output, sensor noise, saturation,
hardware filtering and calibration require separate evidence or experiments.
This change measures motion without applying any forces.

## Review

Pending independent review after implementation.
