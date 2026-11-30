# 009: External force pulse on a six-unit ring

Status: review
Branch: `feature/009-external-pulse`

Hugo approved this on 2026-11-30, with one scenario per invocation and no
automatic amplitude sweep, baseline or full run. He will run the experiments.
The uncommitted, reviewed spec 008 work is preserved in the working tree;
review spec 009 additions separately. No commit or merge is authorized.

## Need

Hugo requests a strong but non-detaching disturbance of a six-unit hexagon
at 1.5 s in a 4 s simulation. Observe the subsequent motion without a shape
controller or permanent magnetic links. The force magnitude must be calibrated
experimentally rather than assumed safe from the static magnetic force.

## Expected behaviour

- Start from the regular six-unit configuration with alternating +/-3.25 V.
- Add an optional planar force pulse, disabled by default. Configurable
  parameters: unit index, start time, duration and peak world-frame Fx/Fy.
- Reference scenario: unit A, start 1.5 s, duration 0.02 s, direction towards
  the initial centroid. Fix the world-frame direction throughout the pulse.
  Total simulated duration is 4 s; initial dt is 1e-4 s.
- Apply the force at the shell centre of mass after clearing accumulators
  and before DoStepDynamics. No manually imposed position or velocity jump.
- Use a half-sine pulse F(t) = Fpeak*sin(pi*(t-start)/duration) over its
  support. Outside that interval the force is zero. Integrate its impulse
  over each time step and apply the equivalent average force for that step;
  this handles floating-point boundary offsets and non-aligned start times.
- Record the pulse definition in the parameters and report its actual applied
  impulse (N.s). Expose the force schedule in the CSV, with a documented
  distinction between instantaneous sample force and step-average force.
- Track the maximum distance of all six original magnet pairs at every
  integration step, not only at the 200 Hz output samples. Report threshold
  crossings and minimum shell distances during the disturbance.
- Measure shape error relative to the initial regular reference after
  best-fit translation and proper rotation (no scaling/reflection), and
  neighbour interior angles, before/during/after the pulse. Also report
  centroid motion separately so whole-ring translation is not deformation.
- Each CLI invocation runs exactly one scenario. Amplitude selection,
  time-step comparisons and no-pulse baselines are left to Hugo.
  Provide CLI options and a config for this purpose, including zero force.
  Use distinct output prefixes under runs/ring6_pulse/; guard against
  overwriting the pulse scenario's existing outputs.

## Physics and assumptions

A brief prescribed force represents an idealized external hit, without
simulating the striking object. The impulse, not the peak force alone,
controls the momentum transfer. For the half-sine, J = 2*Fpeak*duration/pi.
Applying it at the shell COM supplies no direct yaw torque, but the contacts
can generate rotations. The pulse adds external momentum; no artificial
opposite reaction is applied to another robot.

The amplitude is an exploratory input, not a measured impact. Provide a
1 N peak example directed towards the initial centroid. This value is
uncalibrated; Hugo chooses and tests amplitudes. Do not guarantee large
deformation or preservation of the attachments for this example.
Use a 3 mm extra magnet-centre separation relative to each initial pair as
the existing diagnostic threshold. This is not a physical breaking law and
does not imply continuous solid contact: report physical gaps separately.
Retain all existing force laws and uniform shell friction.

## Files concerned

- src/granulobot/parameters.py: pulse parameters and consistency checks.
- src/granulobot/model/perturbation.py: pure pulse impulse law and application.
- src/granulobot/simulation/loop.py: application, step-level separation checks.
- src/granulobot/simulation/recording.py: pulse and shape measurements.
- src/granulobot/output/analysis.py: shape summary and comparison quantities.
- configs/ring6_pulse.json: reproducible 4 s scenario with event at 1.5 s.
- tests/test_physics.py and tests/test_dynamics.py: pulse and integration tests.
- AGENTS.md, docs/architecture.md, docs/model.md, results/README.md: usage,
  physical assumptions and definition of the new shape measure.

## Planned tests

- Pulse zero outside support, exact integrated impulse, non-aligned steps,
  zero amplitude, invalid schedules/unit indices/nonfinite inputs.
- No-pulse output dynamics unchanged; check linear momentum gain on an
  isolated, gravity-free and motor-free system equals the prescribed impulse.
- Shape metric zero under rigid translation/rotation, nonzero for deformation.
- Existing physics and dynamics suites; independent review.
- Run only software checks, including millisecond-scale dynamics tests.
  Do not launch the 4 s experiment, calibration sweep or baseline comparison.
  Give Hugo commands for one scenario at a time and explain the recorded
  shape and attachment diagnostics for his later analysis.

## Out of scope

Guaranteed recovery of a hexagon, automatic stability optimization, new
friction or magnet laws, shape controllers, simulating an impactor body,
committing/merging other work, and automatic archiving under results/.

## Review

Independent agent review identified two concrete issues, both fixed:

- A pulse could fit the requested duration but exceed the actual rounded
  integration duration. Validation now checks both; a regression case covers
  duration 0.0054 s, dt 0.001 s and a pulse ending at 0.0054 s.
- A zero-force baseline could overwrite a disturbed run. The output guard
  now applies to all simulations, including disabled pulses. A dynamics
  regression checks the zero-force case against an existing output prefix.

The reviewer also checked the requested disturbance-window shell minima;
these are now included in summary.external_pulse.

Validation: 23 physics tests pass; all 12 dynamics checks pass (108.91 s).
After the final guard and validation changes, the 23 physics tests and both
pulse dynamics checks were rerun and passed. The tiny GIF output, pulse
impulse/momentum transfer, parameter config and CLI help were checked.
`git diff --check` passes. No full 4 s experiment, calibration sweep or
physical baseline comparison was launched. Amplitude selection and the
stability interpretation remain for Hugo's experiments.
