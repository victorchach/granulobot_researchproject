# 008: Six-unit rectangular initial ring

Status: review
Branch: `feature/008-rectangular-ring`

## Need

Hugo wants to observe six magnetically coupled units starting from a rectangle
rather than a regular hexagon for 10 simulated seconds. This is an exploratory
large shape perturbation, not proof of local asymptotic stability.
Number 007 remains reserved for the differentiated rim friction work mentioned
in the backlog.

## Expected behaviour

- Add `initial_layout` to Parameters, default `regular`, with `rectangle`
  allowed only for six units. Expose it as `--layout` on the CLI.
- With s = 2*R + initial_gap, place A..F in ring order at
  (-s,-s/2), (0,-s/2), (s,-s/2), (s,s/2), (0,s/2), (-s,s/2).
  The rectangle is 2s wide and s tall; all six ring edges have length s.
- Reuse the existing rotor initialization, which points the active magnet
  towards the next unit and the free magnet towards the previous unit.
  Initial velocities remain zero. Do not impose permanent links.
- Add configs/ring6_rectangle_alternating.json: six units, rectangle,
  alternating voltages +/-3.25 V, zero rotor perturbation, 10 s duration,
  dt = 1e-4 s. These are scenario choices, not changes to physical defaults.
- Keep all existing magnet, motor, ground and contact laws unchanged.
- Save the selected layout in the output parameters. Write the probe and full
  run to distinct prefixes under runs/ring6_rectangle/, without overwriting
  existing files. Produce CSV, JSON and a full-run GIF.
- Report initial/final neighbour distances, magnet separation/detachments,
  interior angles and distance spread about the centroid from the recorded
  data. Do not infer restoration from a GIF alone.

## Physics and assumptions

The six perimeter edges keep the reference separation and initial magnet
alignment. There are four 90-degree corners and two 180-degree vertices.
At the default R = 35 mm and gap = 50 micrometres, the rectangle of centres
is 140.1 by 70.05 mm. B and E, although not consecutive on the ring, are
also separated by s. Their shells can therefore make an additional steric
contact as the initial gap closes. Keep this contact and every cross-pair
magnetic interaction; explicitly discuss their influence in the analysis.
This is not a small perturbation of an ideal hexagon, nor a test with only
six possible shell contacts. No force or controller targets an hexagon.
Initial proximity of magnet pairs does not guarantee they remain attached.

## Files concerned

- src/granulobot/parameters.py: layout field and validation.
- src/granulobot/simulation/layout.py: rectangular placement helper.
- src/granulobot/simulation/world.py: select the requested placement.
- src/granulobot/__main__.py: CLI layout option.
- configs/ring6_rectangle_alternating.json: reproducible scenario input.
- tests/test_physics.py: geometry and parameter checks.
- tests/test_dynamics.py: short rectangular-start integration check.
- docs/architecture.md, docs/model.md, AGENTS.md: layout usage and caveat.

## Planned tests

- Run the existing physics tests before and after the change.
- Test six equal perimeter edges, closed ring, no initial shell overlap,
  B-E separation, and rejection of rectangle for another unit count.
- Verify the regular layout remains unchanged.
- Check initial opposing magnet alignment and separations on a rectangular
  system, and run the dynamics checks.
- Time a 0.2 s no-GIF probe before launching 10 s in the background.
  Check finite outputs, overlaps and attachment diagnostics. If a numerical
  conclusion is drawn, compare a shorter run at half the time step first.

## Out of scope

Parameter optimization, new friction, shape feedback, artificial restoring
forces, claiming hexagonal stability, commits, merges and automatic promotion
to results/. Keeping a meaningful result is a separate requested step.

## Review

Independent agent review found no concrete issues. The reviewer independently
passed the eight RingLayout tests and the new rectangular dynamics check.
The full physics suite passes (18 tests). All 10 dynamics checks pass
(112.31 s on Hugo's Windows environment, with another simulation running).

The 0.2 s probe completed in 41.37 s while dynamics checks were also running;
all six magnetic pairs stayed close. The 10 s run was started in the background
at runs/ring6_rectangle/rectangle_10s, with stdout/stderr logs beside it.
Physical interpretation and full-run metrics remain pending its completion.
