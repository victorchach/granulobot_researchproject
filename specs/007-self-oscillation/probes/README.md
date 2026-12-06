# Spec 007 probes

Scratch scripts used while developing spec 007, kept as they ran so that
nothing is lost. They are not part of the simulator and are not maintained.

- `isolated.py`, `isolated2.py`: one unit with the eq. 2 controller, no
  magnets, no ground, to find the oscillating regime (G, α, sign threshold).
- `chatter.py`: the 6-unit ring with and without the armature inertia.
- `angle.py`: a rotor on a fixed shell, to check the relative angle.
- `shaft_proto.py`, `shaft2.py`, `shaft3.py`: the armature inertia as a
  1D shaft geared to the rotor (β = 379, J_m = 1e-7 kg·m²), tried with
  each solver, shaft inertia and time step before it went into `unit.py`.
- `regression_compare.py`: compares the outputs before and after the motor
  refactor (bench, ring6, speed and torque modes).
