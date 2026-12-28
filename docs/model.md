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
- Given layout (spec 011): `--layout file.json` (`{"centres": [[x, y],
  ...]}`, metres, in ring order A, B, ...) or `initial_centres` in a
  `--params` file replaces the regular polygon. The magnets are oriented as
  above, towards the coupled neighbours. Before the units are built, the
  centres are projected onto a nearby coupled ring: each coupled pair at
  exactly `2R + initial_gap`, no other pair closer, by symmetric moves along
  each pair's line, so the centroid stays put. A coupled pair off by more
  than `layout_tolerance` (10 %) is refused, which catches millimetres
  instead of metres, a wrong scale or a wrong order; so is a correction
  above 10 % of the side, which only large overlaps between non-neighbours
  need. The run JSON records the corrected centres, each unit's correction
  and the ring's orientation (`summary.layout`); a clockwise ring, the mirror
  image of the regular one, gets a console warning.
  To take centres from a top-view video (image coordinates u to the right,
  v down, in pixels), pick an origin (u0, v0) and a scale in m/px (for
  example from the 48 mm shell diameter), then x = (u − u0)·scale and
  y = −(v − v0)·scale. The sign flip keeps z up and rotations
  counterclockwise, as in the rest of the simulator. Seen from below, the
  image must be mirrored first.
- Unit axes are along z. On the table (top view) they are vertical, and a
  guide blocks tipping (Rx/Ry) only, never X, Y, Z or the rotation about Z.
  In the vertical-plane scenes the guide also locks z (see Scenes below).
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

## Scenes (spec 014)

`scene` picks where the ring lives. `table` is everything above: the flat
support seen from above, gravity along −z. `floor` and `suspended` put the
ring in the vertical plane, seen face-on: the axes stay along z, gravity is
(0, −g, 0), each body with its own weight, and y points up. They come from
Hugo's specs 012 and 010, rebuilt in one implementation on top of spec 011.

What the two vertical scenes share:

- There is no table body and no ground torsion clutch. `ground_model` and
  `mu_ground` only act on the table; `ground_enabled = False`
  (`--no-ground`) is refused instead of ignored.
- The guide of each shell locks z and the two tipping rotations; x, y and
  the rotation about z stay free. The planar guide stands for the real
  robots lying in one plane. Their out-of-plane rocking is not modelled,
  as on the table.
- The centres come from `unit_centres` like on the table, so `--layout`
  works, and the run JSON's `summary.layout` gives the centres the run
  really starts from, with the scene (`centres_m`, `scene`). In a vertical
  scene the layout's x, y are read face-on with y up (the same image
  conversion as above, y = −(v − v0)·scale), so a layout taken from a
  side-view video keeps its up direction. That y decides which unit is the
  highest (`suspended_unit = auto`) and which rim touches the floor: with
  `configs/layout_ring6_irregular.json`, `auto` pins E, whose y is 0.1 mm
  above D's.
- New physics compared with the table: under in-plane gravity the eccentric
  active rotor (8 mm) and the free rotor (17.7 mm) are pendulums about their
  pivots. Nothing like it acts on the table, where gravity is along the
  axes. A ring at rest with its magnets facing the neighbours is therefore
  not in equilibrium: the rotors start to swing, held back by the magnetic
  coupling, the motor's electrical braking and the internal friction. The
  static tests set both eccentricities to 0 to measure the loads without it.

### Floor (from spec 012)

- A free ring on a level floor y = 0. The regular ring keeps the
  orientation of `ring_positions` (edge A–B at the bottom); the ring, or the
  snapped layout, is translated in y so that its lowest centre is at y = R
  (`summary.layout.floor_shift_m`). Every unit is free: the ring can roll,
  slide, deform or lift off.
- Each rim (the shell and the outer free wheel, same radius R) has its own
  analytic NSC contact with the plane at its lowest point: normal +y, gap
  y − R, horizontal slip speed vx + R ωz. Chrono solves N ≥ 0 and
  |Ft| ≤ `mu_floor` N. The contact partner is a fixed body with an empty
  collision model; no Bullet shape collides with it, so its size plays no
  role. The torque on the rim comes from the contact lever arm.
- `mu_floor` = 0.30 describes the rim and the floor together. It is an
  exploratory estimate (Hugo, spec 012) with no source, independent of
  `mu_ground`, `mu_shells` and `mu_magnets`.
- Compliance: the rim is compliant, the floor rigid. Chrono's composite
  compliance is the sum of the two materials, so the floor contact gives
  half of `compliance_shells` to each; the sum is `compliance_shells`.
- The load split between the two rims of a unit depends on the contact
  model. With the estimated rim compliance (1e-7 m/N) each rim carries half
  of M g (two units at rest: 1.923 N in total); with rigid rims the
  motorised rim took 78 % in 012's check. The real split is unknown, and
  it sets how much of the weight the motorised rim can push with.
- Short force peaks depend on dt: a pair started at 10 mm/s on μ = 0.3
  peaked at 4.70 N at dt = 100 µs and 5.16 N at 50 µs, for the same mean
  (012). Compare a drive with the same run at `--mu-floor 0`, and check
  the promising cases at a smaller dt.
- A floor contact only exists once the rim's gap is below twice the
  collision envelope (20 µm), as for the table's disc contact. A rim landing
  faster than about 0.2 m/s at dt = 1e-4 s can therefore sink by up to v·dt
  (50 µm at 0.5 m/s) before the contact appears, and is then pushed out at
  `contact_recovery_speed`. The current runs stay far from it (smallest
  clearance −0.2 µm); check it before studying hops or hard landings.
- The CSV adds `com_x_m`, `com_vx_m_s` (mass-weighted horizontal centre and
  speed of the whole ring, eccentric rotors included), `floor_Fx_N`,
  `floor_Fy_N` (total reaction of the floor on the ring, at the sampled
  step), `floor_clearance_m` (smallest rim clearance) and
  `<X>_body_bottom_vx_m_s`, `<X>_wheel_bottom_vx_m_s` (slip speed at each
  rim's lowest point, meaningful only in contact). The JSON summary adds
  `com_dx_m`, `min_sampled_clearance_m` and `post_ramp`: the travel and
  mean speed from the first dynamics step at or after the end of the motor
  ramp. At 0 V the motors still brake electrically, and each voltage stays
  with its named unit when it lifts off.

### Suspended (from spec 010)

- The ring hangs from one unit, as in the paper's Fig. 4B. The pinned
  unit is `suspended_unit`: a letter, or `auto`. With the regular ring,
  `auto` is unit N // 2 (D for 6, as in 010), and the ring is rotated about
  its centroid so that the pinned unit is straight above it, for any
  N ≥ 3 (`summary.layout.rotation_rad`). A given layout is kept as given:
  `auto` pins the highest centre, and a tie within 1 µm asks for a letter.
- The pinned unit's guide also locks x and y at its initial centre: an
  ideal pin, rigid and without friction about z. Its shell still turns
  about z, its rotors and wheel keep their relative rotations, and its
  motor stays powered. The other units have the vertical-plane guide.
- The CSV adds `pin_Fx_N`, `pin_Fy_N`: the force of the pin on the pinned
  shell, in the world frame. It is read from the guide
  (`GetReaction1`, expressed in the guide's frame on the shell, which turns
  with it) at the sampled step, so the first row is 0. At rest it balances
  the weight of the whole ring, N M g. The JSON has a `suspension` block
  (pinned unit, constraint, gravity).
- The config runs alternating ±1.7 V, Hugo's choice, below the reported
  3 V risk for the real motors. 010 ran with the prototype dimensions
  (before spec 009); the port has no number to match.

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
- Voltage schedule (spec 015): in `voltage` and `oscillator` mode the
  targets can change during the run. `voltage_schedule` =
  `[[t_s, [V_A, ...]], ...]`, from t = 0, strictly increasing, one voltage
  per unit; the targets are piecewise constant, and entry k holds from the
  first step at or after t_k − dt/2 (Chrono's clock accumulates rounding:
  with a plain t ≥ t_k test, the switches at 0.85 s and 1.90 s land one step
  late at dt = 1e-4 s). The start ramp acts once, at the start; in
  `oscillator` mode the schedule sets |u_i| and the signs of its first entry
  set the initial directions. Without a schedule, `target_voltages` holds
  for the whole run; with one, `target_voltages` is not used, even when a
  `--params` file sets it (the CLI refuses `--voltages` with a schedule).
  The schedule needs exactly one voltage per unit (`target_voltages` may
  have extra values). Entries at or after the end of the run, or less than
  dt apart, never apply: the run prints a warning. A switch is a step of the target voltage; nothing
  else in the motor law changes.
- `oscillator` is the paper's feedback law, eq. 2:
  U_i = s_i |u_i| − (α η0 θ̇_i + G θ_i) / k, with θ_i the rotor angle
  relative to the shell (0 at t = 0), k = η_g β Kt / R and
  η0 = η_g β² Kt Ke / R (η_g = `gear_efficiency`, 1 as in the paper).
  s_i = sgn(θ̇_i) with memory: it only changes when |θ̇_i| exceeds
  `sign_threshold` (10⁻³ rad/s), and starts from the sign of
  `target_voltages[i]` (or of the schedule's first entry), which it keeps
  during the start ramp (a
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
