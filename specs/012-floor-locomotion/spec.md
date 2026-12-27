# 012: Locomotion of a vertical ring on a frictional floor

Status: review
Branch: `feature/012-floor-locomotion`

## Need

Can a free six-unit ring travel along a level floor under gravity?
Hugo wants to compare floor friction and motor directions. The starting
point is main at 4296ca4 (paper dimensions, spec 009). Spec 010 is a
separate suspended experiment.

Integration note (2026-12-22). Main now includes spec 011 at b1b5159.
Both branches touch the CLI, parameters, unit setup, world, loop and tests.
When integrating, keep the 011 layout checks and the 012 floor placement.
Check the clearance of all rims for a supplied layout and document which
combinations the floor supports. Spec 013 will also use the recording loop.

## Expected behaviour

- Select the side view with `--floor` or `ground_model: "floor"`. Use
  `--mu-floor` or `mu_floor` for the dimensionless floor coefficient.
  Accept finite nonnegative values, including zero. Reject a floor
  request combined with disabled ground. Existing runs default to the
  horizontal setup. Preserve the existing parameter-file and CLI precedence.
- Start the regular hexagon at rest with A and B touching y = 0. Keep
  all units free in X, Y and rotation about Z. Let the ring deform, roll,
  slip, lift off or separate. Any rim can take over as the ring turns.
- Provide `configs/ring6_floor.json` for 2 s at dt = 1e-4 s. Use the
  existing 0.5 s motor ramp and per-unit voltage commands in A to F order.
  Start with [1.7, 1.7, 0, 0, 0, 0] V to test same-sign drive at both
  initial contacts. Zero voltage retains electrical braking. The commands
  stay with the named units even when they lift off.
- Draw the floor and keep the standard side-view GIF and replay.
  Record horizontal centre-of-mass travel of the complete assembly,
  horizontal speed, minimum rim clearance and floor-only horizontal and
  normal reactions. Report displacement and mean speed after the ramp,
  and track whether the ring stays together using the existing diagnostics.
  Distinguish translation of the assembly from individual rotations and
  transient deformation.

## Physics and assumptions

- Chrono applies (0, -9.81, 0) m/s². Constrain Z and tipping as in the
  planar guide. Keep the existing motor, magnetic and inter-unit laws.
- Use one fixed horizontal floor and analytic NSC contacts at the lower
  rim points, with normal +Y, gap y - R and in-plane slip vx + R*omega_z.
  Include both equal-radius rims when the free wheel is present. Use their
  own angular velocities. Check sensitivity to the load split between rims.
- Chrono solves the normal force N >= 0 and Coulomb friction |Ft| <= mu_floor*N.
  Sliding friction opposes slip. The contact lever arm supplies the torque.
  Disable the flat support and its torsion clutch in this mode. Measure
  floor reactions independently of forces exchanged among units.
- Use mu_floor = 0.3 as an exploratory value for both rims. The coefficient
  describes the rim and floor together. It is independent of mu_ground,
  mu_shells and mu_magnets. Hugo previously chose 1.7 V for the suspended
  ring. The drive pattern is a hypothesis, with motion to be measured.

## Files concerned

- `src/granulobot/parameters.py`, `__main__.py`, `configs/ring6_floor.json`
  for selection, validation and the six-unit scenario.
- `simulation/world.py`, `model/unit.py`, `model/contacts.py` for gravity,
  placement, guidance and floor contacts.
- `simulation/recording.py`, `simulation/loop.py`, `output/animation.py`
  for measurements, summary and replay.
- `tests/test_physics.py`, `tests/test_dynamics.py`, `AGENTS.md` and
  model, architecture and decision notes for verification and assumptions.

## Planned tests

- Run the physics and dynamics suites. Verify placement, coefficient
  validation, legacy defaults and absence of an anchor or torsion clutch.
- Check zero reaction in flight, total normal load near total weight at
  rest, friction opposing imposed slip, the Coulomb bound, and negligible
  horizontal centre-of-mass drift from rest at zero floor friction.
- Probe for 0.2 s, then compare the 2 s drive with the same drive on a
  frictionless floor, a stationary-command control and alternating
  [1.7, -1.7, 1.7, -1.7, 1.7, -1.7] V on the same rough floor. Reverse
  the two driven commands to check the direction of any travel.
  Check penetration, detachment, slip and motion after startup. Repeat
  the promising case at half the time step before drawing conclusions.

## Out of scope

Surface calibration, automatic selection of motors based on contact,
gait optimization, a suspended pivot, slopes and out-of-plane motion.

## Review

Hugo approved implementation on 2026-12-17. Independent review found
that a low CSV sample rate could delay or omit the post-ramp interval.
The simulation now takes the initial position for that interval directly
at the first dynamics step at or after the end of the ramp. A regression
test puts the end of the ramp between two samples.

The physics suite passed 26 tests and the dynamics suite passed 18.
The floor tests cover the level start, lift-off, slip, load sharing,
the frictionless control and the post-ramp calculation.

### Contact check

Two units with centred rotors at rest carried 1.923 N in total. With
the estimated rim compliance (1e-7 m/N) each rim carried half the load.
For perfectly rigid rims the motorised rim took 78% in this test. The
split is sensitive to the contact model. The real split remains unknown.

Starting this pair at 10 mm/s with μ = 0.3 gave a peak normal reaction
of 4.70 N at dt = 100 µs and 5.16 N at 50 µs. The mean over the first
10 ms was 1.923 N in both cases. Treat short force peaks with caution.

### Six-unit comparison

At dt = 100 µs, after 2 s, no monitored magnet pair crossed the 3 mm
separation threshold. The largest shell overlap stayed below 2.8 µm.
The floor was level, with μ = 0.3 except in the smooth control.
Positive displacements point right. The last column tracks the midpoint
of the two units initially touching the floor.

| Commands | Centre of mass Δx (mm) | A/B midpoint Δx (mm) |
| --- | ---: | ---: |
| All 0 V | +0.010 | +0.011 |
| A and B +1.7 V | −8.248 | +0.012 |
| A and B −1.7 V | +7.817 | +0.010 |
| A and B +1.7 V, μ = 0 | 0.000 | +9.393 |
| All six alternating ±1.7 V | −1.590 | −1.607 |

Driving A and B together mostly shears the ring. At 50 µs, A and B at
+1.7 V shifted the centre of mass by −8.327 mm and the A/B midpoint
by +0.018 mm. The interpretation holds at both time steps.

With alternating voltages the shift reversed at 50 µs. The centre of
mass moved +0.424 mm and the A/B midpoint moved +0.413 mm. The two
motorised rims slipped in opposing directions, with mean absolute
bottom speeds around 32 mm/s after startup. The net travel is sensitive
to the time step. These runs do not establish reliable locomotion.
