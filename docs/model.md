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
- Unit axes stay parallel to Z. A guide blocks tipping (Rx/Ry) and leaves X,
  Y and rotation about Z free. Z travel is allowed on the horizontal support.
- Planar projection: centres of mass and side contacts sit in a common plane.
  XY forces and Z torques are kept; tipping moments are dropped. The collision
  shapes keep both heights for the Bullet ground contact.
- The view shows the motorised part only. The free wheel weighs 14 g
  (included in the 98 g unit mass), from the volume of the upper gear in the
  CAD at an estimated resin density (spec 009). Its 4 mm contact band and its
  pivot friction are estimates. `motorised_wheel_at_bottom` compares the two
  orientations on the support.
- Magnets are rigidly attached to their rotors. Their own rotation on
  bearings does not change an axial field, but it could change the contact
  friction; this is to be modelled (`specs/IDEES.md`, step 1b).
- Not modelled yet: gear teeth, collisions between the magnets of the same
  unit, the real vertical stacking of the magnets (the field assumes their
  centres are coplanar) and the motor inductance.
- The motor armature is modelled (spec 007): a 1D shaft of inertia J_m that
  turns at ω_shell + β (ω_rotor − ω_shell), tied to the shell and the active
  rotor by a planetary constraint. It adds β² J_m ≈ 0.0145 kg·m² on the
  rotor-shell angle, 1000 times the rotor's own inertia. `armature_inertia =
  0` removes it.

## Contacts

- Side contacts between parallel cylinders use an analytic circular geometry
  and are passed to the NSC solver through a custom collision callback.
  Normal contacts are constraints, and friction is exact Coulomb friction.
  There are no permanent springs between units.
- Ground support (`ground_model="equivalent_disc"`, the default):
  - a normal reaction plus Coulomb friction;
  - a torsion friction with limit `mu_ground * M * g * 2R/3`, which assumes
    a uniform pressure (spec 008). It is an exact Coulomb limit: a 1D clutch
    (`ChShaftsClutch`) between the support body's z rotation and a fixed
    shaft. The clutch sticks below the limit and slips at the limit above
    it, and it is engaged only while the unit is on the ground. N = M g
    holds because the axes are vertical and every side force is horizontal.
    The clutch needs the PSOR solver: with APGD it barely holds, so APGD
    is refused with this ground model.

  The translation and torsion limits are treated separately, so they must be
  calibrated in combined motion. The Bullet ground contact can still be
  chosen with `ground_model="bullet"`; it has no torsion friction unless
  `spinning_resistance` is set.
- Before spec 008, the torsion used Chrono's NSC spinning friction on the
  ground contact. That did not converge in dt. While a shell spins, Chrono
  inflates the ground's normal reaction by about k ω, with k·dt ≈ 2.5 µN·s
  per rad/s, and the torsion torque μ_s N follows it. The result was a
  spurious viscous torsion that grows as 1/dt, and the magnet pair offset
  doubled each time dt was halved (journal entry 9). Translational Coulomb
  friction does not have this artefact.
- A very small NSC compliance distinguishes the plastic shells
  (`compliance_shells=1e-7` m/N) from the metal magnets
  (`compliance_magnets=1e-8` m/N). Perfectly rigid flush contacts give an
  ambiguous load sharing. Both values are assumptions to be measured, not a
  fit. Setting both to zero gives back the rigid reference.
- The NSC penetration recovery speed cap is 10 m/s. It is a numerical limit
  and imposes no speed on the units. With compliance, Chrono also caps the
  reaction at about `v_correction * dt / C_total`. The old value of 0.05 m/s
  limited the shell reaction to about 2.5 N, while the estimated magnetic
  forces reached 12 N (prototype magnets; 26 N with the paper's). This caused artificial sinking that depended on the time
  step ([Chrono 10 contact code](https://github.com/projectchrono/chrono/blob/10.0.0/src/chrono/physics/ChContactNSC.cpp#L129-L147)).
- NSC rolling and spinning resistances and the extra viscous resistances are
  available but set to zero by default, to avoid counting an unknown
  resistance twice. A non-zero NSC spinning resistance has the 1/dt
  artefact described above.

### Side view on a level floor (spec 012)

`--floor` sets `ground_model="floor"`. Gravity acts along −Y. A and B
start at y = R. All units can roll, slide or lift off. The guide fixes Z.
Each rim has its own contact with the infinite plane y = 0. At its lowest
point the normal gap is y − R and the horizontal speed is vx + R ωz.
Chrono solves for the reaction N and friction |Fx| ≤ μ N at each contact.
The estimated rim compliance is `compliance_shells` against a rigid plane.
Two equal-radius rims can share the load. Their actual load split depends
on relative radii and stiffness, which still need measurements.

`mu_floor` describes the rim and surface together. The trial value 0.3 is
independent of `mu_ground` and the friction between units. The torque comes
from the contact lever arm. The horizontal support clutch stays off.
During rapid slip, check for brief unloading and reaction spikes as the
time step changes. Compare against a run with `--mu-floor 0`.

The CSV gives the mass-weighted centre and velocity along X, including
the eccentric rotors. The floor forces are totals on the ring at the
sampled steps. Bottom-point velocities indicate slip only during contact.
The JSON reports signed travel and mean velocity from the first dynamics
step at or after the motor ramp if a later step exists. At 0 V the motors
still brake electrically. The drive stays with each named unit.

## Magnets

- The magnets are the paper's hollow N54 cylinders: outer diameter 12 mm,
  inner diameter 3 mm, length 15.5 mm (spec 009). They are flush with the
  wheel surface, so their centres sit 18 mm from the axis, with their poles
  on the flat faces (axial magnetisation). Each pair attracts with about
  26 N at contact in the model (12 N with the earlier prototype magnets).
- The field of uniformly magnetised cylinders is computed by quadrature of the
  surface charges
  ([method](https://doi.org/10.1016/j.jmmm.2022.169482)). The potential is
  interpolated so that F = -grad(U) holds.
- The tests check the gradient of the potential, the dipole limit at large
  distance, and the sensitivity to refining the quadrature.
- Point dipoles remain available for comparison (`magnet_model`).
- The remanence is 1.45 T, a typical value for the paper's grade N54; the
  real pull-off force is still to be measured.

## Motor and internal friction

- The motor is a DC motor in quasi-static electrical regime (inductance
  neglected): U - Ke·β·ω = R·I, and the torque is β·Kt·I after the gearbox.
- Control modes: `voltage` (default), `speed` (PI on the relative rotor
  speed, limited in voltage and torque), `torque` and `oscillator`. Each has
  its own command-voltage function in `model/motor.py`. Voltages ramp up over
  `startup_ramp`.
- `oscillator` is the paper's feedback law, eq. 2:
  U_i = s_i |u_i| − (α η0 θ̇_i + G θ_i) / k, with θ_i the rotor angle
  relative to the shell (0 at t = 0), k = η_g β Kt / R and
  η0 = η_g β² Kt Ke / R (η_g = `gear_efficiency`, 1 as in the paper).
  s_i = sgn(θ̇_i) with memory: it only changes when |θ̇_i| exceeds
  `sign_threshold` (10⁻³ rad/s), and starts from the sign of
  `target_voltages[i]`, which it keeps during the start ramp (a
  synchronised start). G = α = 0 gives eq. 7. With |u| above
  u* = Γf / k ≈ 0.105 V an isolated rotor has a limit cycle; at |u| = 1 V,
  G = 1 N·m/rad, α = −0.5 it gives 7.29 rad/s and 0.295 rad, the paper's
  prediction (fig. 8F).
- Every mode clips the voltage to `max_voltage` = 6 V, the current to
  `max_current` = 0.4 A and the torque to `max_torque`. The 6 V limit is
  the real robots' supply: the paper's units have 3.3 V and 6 V regulators
  (Materials and Methods), and the paper reports the voltage saturating in
  the self-oscillating state (fig. 8G). The current and torque limits are
  estimates. In `oscillator` mode eq. 2 asks for more than 6 V over much of
  the cycle (journal entry 8), so these limits shape the limit cycle.
- Without the armature the motor is stiff: the rotor's time constant
  I / η0 ≈ 6 × 10⁻⁵ s is below dt = 10⁻⁴ s, and the motor torque flipped
  sign at every step in the runs made before spec 007 at that time step.
  With the armature it is about 0.06 s.
- The `speed` mode PI gains (estimates) were set before the armature; its
  transients with the armature have not been checked.
- The internal dry friction is smoothed (tanh), so it does not reproduce an
  exact static threshold.

## Parameter origins

| Parameters | Origin / limit |
| --- | --- |
| `R=0.024`, `H=0.062` | Paper (2r = 48 mm, width l = 62 mm), spec 009; the CAD wheels fit R = 24.0 mm |
| `M=0.098`, active mass/inertia | Paper (Materials and Methods, fig. 8) |
| Free rotor 15 g, 17 mm eccentricity, 5.1 × 10⁻⁶ kg·m²; free wheel 14 g | Derived estimates (spec 009): magnet volume at 7.5 g/cm³, CAD volumes at 1.17 g/cm³; to weigh |
| Reduction 379, Kt, Ke, resistance 9.6 Ω, active friction 0.024 N·m | Paper, fig. 8; not a calibration of the current motor |
| Armature inertia J_m = 1.0 × 10⁻⁷ kg·m² | Derived from the paper's ω0 and ζ (fig. 8E, F); to confirm with the supervisor |
| G = 1.0 N·m/rad, α = −0.9 (oscillator) | Paper, fig. 6 |
| Voltage 3.25 V | Estimate for a free rotor turning about once every 2 s |
| `mu_ground`, `mu_shells`, active rotor eccentricity, shell inertia factor | Estimates, to measure |
| Magnets Ø 12/3 mm × 15.5 mm, hollow, flush, axial poles | Paper (Materials and Methods); flush confirmed on the real units; axial poles from Hugo |
| Remanence | 1.45 T, typical for N54; to calibrate against a pull-off force |
| Magnetic softening, dt, collision tolerances | Numerical; to check by convergence |
| `sign_threshold`, `SHAFT_INERTIA` (10⁻⁶ kg·m², taken off the shell and the rotor) | Numerical (spec 007) |

`configs/prototype_hugo.json` keeps the dimensions of Hugo's prototype, the
defaults before spec 009. Given first (`--params configs/prototype_hugo.json
--params <scenario>.json`), it reproduces a run made before that spec.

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
