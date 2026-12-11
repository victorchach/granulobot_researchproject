# 010: Suspended vertical ring

Status: review
Branch: `feature/010-vertical-ring`

## Need

Use the weight of a suspended ring to drive collective deformation, as in
Fig. 4B of Saintyves, Spenko and Jaeger (2024). Start with six units and
pin the centre of the upper unit to support the assembly.

## Expected behaviour

- Add an opt-in `--vertical` mode and corresponding JSON parameter for a
  regular six-unit ring. Place one vertex at the top and identify the held
  unit in the run metadata. Keep the existing horizontal mode as the default.
- Pin the centre of the top unit D at its initial position. Keep its shell
  free to rotate about the axis perpendicular to the plane. Its rotors and
  wheel retain their usual relative rotations and its motor remains powered.
- Record the simulation in the existing CSV format and render the existing
  GIF face-on. In vertical mode positive plot Y denotes physical up.
- Run the suspended ring for 2 s at dt = 1e-4 s with alternating ±1.7 V on all
  six units, including -1.7 V on D. The test voltage is chosen by Hugo
  because of the reported risk of damaging the real motors above 3 V.
  The existing horizontal configurations keep their own voltages.

## Physics and assumptions

Keep the computational XY plane and apply Chrono's built-in gravitational
acceleration as (0, -9.81, 0) m/s². Each dynamic body receives its own weight
through its mass. Use the existing planar guides for out-of-plane motion.
Disable the ground, its friction and its torsion clutch in vertical mode.
Keep the existing magnetic forces and NSC contact reactions, with the held
unit still participating in contacts and magnetic interactions. The held
unit provides the support reaction through a pin at its centre. The pin
transmits force while leaving the rotation about the unit axis free.

## Files concerned

- `parameters.py` and `__main__.py`: mode selection and validation.
- `simulation/layout.py`, `simulation/world.py` and `model/unit.py`: placement,
  gravity, and the pinned unit.
- `simulation/recording.py` and output diagnostics: mode metadata and layout
  consistency for analysis and replay.
- `tests/test_physics.py`, `tests/test_dynamics.py`, `AGENTS.md` and model docs.

## Planned tests

- Check the unique upper vertex and equal initial neighbour spacing, and run
  the existing physics and dynamics suites.
- Verify that the held shell centre stays fixed while applied torque can
  turn it, free bodies accelerate downward in an isolated gravity check,
  and there is no ground contact.
- Probe for 0.2 s, then run for 2 s. Inspect centre motion, deformation,
  separation events, overlap and the GIF.

## Out of scope

Hardware calibration, a compliant grip, out-of-plane deformation, and
validation of the liquid regime from a single run.

## Review

For the original fixed-unit version, the independent review found that the dynamics test needed six voltage
entries to pass parameter validation. That test used six nonzero entries
and checked that the held motor remained idle. The reviewer verified
that the held bodies carry contact forces in a loaded PyChrono probe.

The independent review of the pinned version found no functional issues.
In a 500-step loaded run the centre drifted less than 8.5e-13 m, the shell
rotated, and the rim contacts continued carrying load. Obsolete descriptions
of the suspension were corrected.
