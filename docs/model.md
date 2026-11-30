# Model notes

The modelling assumptions, where the parameters come from, and the known
limitations of the current simulator (`src/granulobot/`). All values
are SI. The parameters live in `Parameters` (`src/granulobot/parameters.py`);
for a one-off run, override them in `PARAMETERS = Parameters(...)`
(`src/granulobot/__main__.py`) or with `--params file.json`.

## Mechanics of one unit

- Each unit is modelled as four bodies:
  - the body (shell);
  - an active rotor, driven by the motor, which carries one magnet;
  - a free rotor on a pivot, which carries the second magnet;
  - an outer free wheel on its own pivot.

  The free wheel's contacts with the neighbours are separate from those of
  the motorised wheel.
- The motor acts between the active rotor and the body, together with its
  reaction torque. It is never an external torque on the aggregate.
- Layout (spec 006): 2 units face each other (active A to free B, the two
  other magnets facing outwards). From 3 units on (up to 26), the units sit on
  a regular polygon with side `2R + initial_gap`, counterclockwise from A
  (3: the original triangle, 6: a hexagon). The active magnet of unit i
  points at unit i+1 and its free magnet at unit i-1, so the ring closes on
  A. In a hexagon the two magnets of a unit are 120 degrees apart, compared
  with 60 degrees in the triangle.
- Unit axes are vertical (top view). A guide blocks tipping (Rx/Ry) only, never
  X, Y, Z or the rotation about Z.
- Planar projection: centres of mass and side contacts sit in a common plane.
  XY forces and Z torques are kept; tipping moments are dropped. The collision
  shapes keep both heights for the Bullet ground contact.
- The view shows the motorised part only. The free wheel is 4 mm thick and
  weighs 8 g (included in the 98 g unit mass); both values and its pivot
  friction are estimates. `motorised_wheel_at_bottom` compares the two
  orientations on the support.
- Magnets are rigidly attached to their rotors. Their own rotation on
  bearings does not change an axial field, but it could change the contact
  friction; this is to be modelled once the prototype is checked.
- Not modelled yet: gear teeth, collisions between the magnets of the same
  unit, the real vertical stacking of the magnets (the field assumes their
  centres are coplanar), the motor inductance and the reflected inertia of the
  gearbox.

## Contacts

- Side contacts between parallel cylinders use an analytic circular geometry
  and are passed to the NSC solver through a custom collision callback.
  Normal contacts are constraints, and friction is exact Coulomb friction.
  There are no permanent springs between units.
- Ground support (`ground_model="equivalent_disc"`, the default):
  - a normal reaction plus Coulomb friction;
  - a torsion resistance of `mu_ground * N * 2R/3`, which assumes a uniform
    pressure.

  The translation and torsion limits are treated separately, so they must be
  calibrated in combined motion. The Bullet ground contact can still be chosen
  with `ground_model="bullet"`.
- A very small NSC compliance distinguishes the plastic shells
  (`compliance_shells=1e-7` m/N) from the metal magnets
  (`compliance_magnets=1e-8` m/N). Perfectly rigid flush contacts give an
  ambiguous load sharing. Both values are assumptions to be measured, not a
  fit. Setting both to zero gives back the rigid reference.
- The NSC penetration recovery speed cap is 10 m/s. It is a numerical limit
  and imposes no speed on the units. With compliance, Chrono also caps the
  reaction at about `v_correction * dt / C_total`. The old value of 0.05 m/s
  limited the shell reaction to about 2.5 N, while the estimated magnetic
  forces reach 12 N. This caused artificial sinking that depended on the time
  step ([Chrono 10 contact code](https://github.com/projectchrono/chrono/blob/10.0.0/src/chrono/physics/ChContactNSC.cpp#L129-L147)).
- NSC rolling and spinning resistances and the extra viscous resistances are
  available but set to zero by default, to avoid counting an unknown
  resistance twice.

## Magnets

- The magnets are 8 mm in diameter and 10 mm high, flush with the surface,
  with their poles on the flat faces (axial magnetisation). They sit 31 mm
  from the axis.
- The field of uniformly magnetised cylinders is computed by quadrature of the
  surface charges
  ([method](https://doi.org/10.1016/j.jmmm.2022.169482)). The potential is
  interpolated so that F = -grad(U) holds.
- The tests check the gradient of the potential, the dipole limit at large
  distance, and the sensitivity to refining the quadrature.
- Point dipoles remain available for comparison (`magnet_model`).
- The remanence (1.45 T, N54 assumed) and the presence of a hole in the
  magnets are still to be confirmed.

## Motor and internal friction

- The motor is a DC motor in quasi-static electrical regime (inductance
  neglected): U - Ke·β·ω = R·I, and the torque is β·Kt·I after the gearbox.
- Control modes: `voltage` (default), `speed` (PI on the relative rotor
  speed, limited in voltage and torque) and `torque`. Voltages ramp up over
  `startup_ramp`.
- The internal dry friction is smoothed (tanh), so it does not reproduce an
  exact static threshold.

## Parameter origins

| Parameters | Origin / limit |
| --- | --- |
| `R=0.035`, `H=0.050` | Dimensions given by Hugo (prototype), converted from cm |
| `M=0.098`, active mass/inertia | Paper; to check on the current prototype |
| Reduction 379, Kt, Ke, resistance 9.6 Ω, active friction 0.024 N·m | Paper, fig. 8; not a calibration of the current motor |
| Voltage 3.25 V | Estimate for a free rotor turning about once every 2 s |
| `mu_ground`, `mu_shells`, other masses/inertias, eccentricities | Estimates, to measure |
| Magnets Ø8 mm × 10 mm, flush, axial poles | Estimates and details from Hugo; centres 31 mm from the axis |
| Remanence, possible hole | 1.45 T and solid magnets assumed; to confirm |
| Magnetic softening, dt, collision tolerances | Numerical; to check by convergence |

`configs/prototype_hugo.json` keeps the dimensions Hugo provided, separate from the
parameters that are still estimated.

## Validation status (before the 2026-11-03 cleanup)

The campaigns cited here were archived in git history (commit `b332380`,
folders `03_Simulation_PyChrono/validation/` and `essais_plan/`).

- Short checks at the nominal step pass. In the corrected abrupt-start case,
  PSOR with dt halved still reaches 90 µm of overlap and a different rotation.
- On the 2-unit bench at 1 V (before the second wheel was added), halving dt
  or doubling the iterations still changes the maximum displacement by about
  1 mm.
- Triangle at 1 V per motor with `mu_shells=0.05`, over 0.6 s: the motorised
  parts turn about 14.5°; the centres drift by less than 0.04 mm; the active
  rotors' absolute speed is about 100 times smaller than their speed relative
  to the body; the maximum shell overlap is 3.8 µm.
- A first try with vertical lever arms and Rx/Ry guides
  (`diagnostic_deux_roues_3D/`) penetrated by 1.6 mm under motor load. It is a
  numerical diagnosis, not a usable physical result.
- Campaigns recorded with the 0.05 m/s recovery cap do not validate the
  corrected model.
- Physical convergence is **not** established. It must be resolved before any
  quantitative prediction.

The 3 mm detachment threshold in the diagnostics is an indicator, not a
physical breaking law. An ideal link (`--ideal-link`) has no pull-off
force and does not validate the magnetism.

## To calibrate

- Pull-off force and breakaway torque of the magnets.
- Motor voltage and speed, without load and under load.
- Rotational resistance on the table, and sliding friction between shells.

Don't adopt a setting just because its animation looks right.

## Rectangular-start experiment (spec 008)

`configs/ring6_rectangle_alternating.json` starts six centres on a rectangle
with three units on each long side. Every perimeter edge is 2R + initial_gap.
The magnets initially face their perimeter neighbours; there are no permanent
links or forces targeting a hexagon. B and E across the middle are also one
edge length apart and can form an extra steric contact. Existing uniform
shell friction (mu_shells = 0.6 by default) applies to this contact too;
the differentiated rim friction model remains on hold.
This large shape perturbation explores the model's evolution, not local
asymptotic stability. Detachments and numerical sensitivity must be reported.

## External hit (spec 009)

The hit is a prescribed force on the selected shell COM in world XY:
F(t) = F_peak sin(pi (t-t_start)/T) for t_start < t < t_start+T, zero elsewhere.
Its impulse is 2 F_peak T/pi. Each step integrates the waveform analytically
and applies the equivalent constant average force through the shell accumulator.
There is no direct yaw torque or imposed position/velocity jump. Rotors and
wheel receive the impact through their links. This idealizes an impactor;
the force is not calculated from an impactor's mass or contact stiffness.

`configs/ring6_pulse.json` uses a regular six-unit ring, alternating +/-3.25 V,
4 s duration and dt = 1e-4 s. A receives a 20 ms hit at 1.5 s, pointing towards
the initial centroid, with a 1 N peak. The direction stays fixed in the world.
The amplitude is an exploratory input; large deformation without separation
is not established. Use `--pulse-force 0 0` for a separate no-hit run.

At every integration boundary the loop checks 3D centre separations of the
original magnet pairs. A crossing of initial separation + detachment_margin
is reported even if it falls between CSV samples. It is a diagnostic threshold,
not a magnetic breaking law or evidence of continuous physical contact.
This monitoring cannot resolve an excursion that occurs wholly within one
integration step. Shape definitions and output keys are in `results/README.md`.

Changing the motor voltage may change the deformation as well as the speed:
the DC law changes torque and electrical braking, the contact loads can change,
and contacts may slip. Current and torque limits can also saturate, so speed
and shape need not change in proportion to voltage.
