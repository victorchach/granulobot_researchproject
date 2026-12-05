# 008: Ground torsion as an exact Coulomb limit

Status: review
Branch: `feature/008-ground-torsion`

## Need

Journal entry 9 found that the coupled magnet pairs of the self-oscillating
ring move because of the ground torsion friction. That effect does not
converge in dt. The slope of the magnet pair offset against rotor speed is
0.155, 0.276 and 0.526 ° per rad/s at dt = 1e-4, 5e-5 and 2.5e-5 s.
The torsion is set with Chrono's NSC spinning friction on the support
material (`SetSpinningFriction` in `model/contacts.py`).

A scratch probe on 2026-12-05 isolated the cause. One shell (98 g,
I_z = 0.65 M R²) sat on the equivalent-disc ground contact, with tipping
blocked and an external torque T about z. The Coulomb bound is
μ M g 2R/3 = 2.243 mN·m. Each case ran at dt = 1e-4, 5e-5 and 2.5e-5 s.

- **Spinning friction inflates the normal force.** While the shell spins,
  the ground's normal reaction exceeds the weight (0.961 N) by k ω, with
  k = 25, 51 and 95 mN per rad/s. The product k·dt stays at about
  2.5 µN·s per rad/s, so the excess grows as 1/dt. The torsion torque
  μ_s N follows it.
  - At T = 2 × bound, the measured resistance is 2.37, 2.49 and
    2.67 mN·m.
  - A spin-down from 5 rad/s stops after 0.163, 0.154 and 0.141 s,
    against 0.174 s for Coulomb.
  - The result is a spurious viscous torsion that grows as 1/dt. Below the
    bound the shell sticks correctly: N equals the weight when nothing
    spins.
- **Translational sliding is clean.** At F = 2 μ M g, N equals the weight
  and the speed matches Coulomb at all three dt, with or without the
  spinning friction.
- **A 1D clutch gives exact Coulomb torsion.** The prototype is a
  `ChShaftsClutch` between a shaft bound to the shell's z rotation and a
  fixed shaft, with torque limit μ M g 2R/3 and no spinning friction on
  the contact.
  - It sticks at 0.5 and 0.99 × bound.
  - At 2 × bound, ω matches (T − bound) t / I to five digits.
  - The spin-down stops at I ω0 / bound.
  - N equals the weight, and the three dt give identical results.

The fix matters for three reasons:
- In the ring, the ground torque passes from unit to unit through the
  magnet pairs, so a spurious drag that grows as dt shrinks distorts every
  ring run on the ground.
- It is also the main suspect for the dt-dependent flattening of the liquid
  hexagon (journal entry 5).
- No quantitative comparison (the paper's Zenodo data, roadmap step 2)
  makes sense while the ground does not converge in dt.

The plan validated on 2026-12-04 (`docs/decisions.md`) makes this main's
next spec.

## Expected behaviour

With the ground enabled and `ground_model = "equivalent_disc"` (the
default):

- The support material has no spinning friction. The ground contact keeps
  its normal reaction and its Coulomb friction in translation, unchanged.
- Each unit gets a ground torsion clutch, a `ChShaftsClutch`. It joins a
  shaft bound to the z rotation of the unit's support body to a fixed
  shaft.
  - The support body is the shell when `motorised_wheel_at_bottom` is set
    (the default), and the outer free wheel otherwise. It is the body the
    callback already puts on the ground.
  - Torque limit: `mu_ground * M * gravity * ground_friction_radius_factor * R`.
- The clutch is engaged (modulation 1) on the steps where the callback adds
  that unit's ground contact, and released (modulation 0) otherwise: a unit
  off the ground or outside `ground_width` feels no torsion, as today.
- The binding shaft carries `SHAFT_INERTIA` (1e-6 kg·m²), taken off the
  support body's z inertia, as for the armature shafts of spec 007.
  `Parameters` validation checks that the support body keeps a positive z
  inertia. The shell then loses 2 × 1e-6 of its 3.5e-5 kg·m² when the
  armature is on.
- With `ground_model = "bullet"` or `--no-ground`, nothing changes. The
  optional `spinning_resistance` and `rolling_resistance` (0 by default)
  stay available. `docs/model.md` will warn that NSC spinning friction has
  the 1/dt artefact.
- The clutch needs the PSOR solver (the default). `Parameters.check()`
  rejects `solver = "APGD"` while the clutch is on. APGD stays available
  with `ground_model = "bullet"` or without the ground. This was added
  after the review.
- No new CLI flag and no new parameter. The `contact` text in the run JSON
  `assumptions` says that the torsion is an exact Coulomb limit on a
  clutch, with N = M g.
- `max_voltage` gets a source comment (the paper's 6 V regulator), as
  decided on 2026-12-02. It is a comment only; the value does not change.

## Physics and assumptions

- **N = M g.** Unit axes are vertical, tipping is blocked and every side
  force (rims, magnets) is horizontal, so the ground's normal reaction is
  the unit's weight. The probe measured 0.9614 N, which is M g. The clutch
  uses this fixed N rather than the contact's current impulse.
- **Torsion bound μ N 2R/3.** This is the uniform-pressure disc, as before
  (`ground_friction_radius_factor` = 2/3). `mu_ground` = 0.1 is still an
  estimate (support not specified). No physical default changes.
- **Exact stick and slip.** The clutch is a box-constrained constraint
  whose impulse is bounded by ±limit × dt. It gives the same exact Coulomb
  behaviour as the NSC contacts, with no smoothing speed.
- **Separate limits.** The translation and torsion limits stay separate,
  which is an existing limitation (`docs/model.md`). A shell that slides
  and spins at once can resist more than a real disc would.
- **Sources.** The cause is measured (the probe above). For the clutch, see
  the Chrono 10 API `ChShaftsClutch` (`SetTorqueLimit`, `SetModulation`).

## Files concerned

- `src/granulobot/model/unit.py`: new `add_ground_torsion(sys, unit, p)`,
  which creates the binding shaft, the `ChShaftBodyRotation` and the clutch
  to a fixed shaft. `Unit` keeps a reference to the clutch.
- `src/granulobot/simulation/world.py`: calls `add_ground_torsion` for each
  unit when the ground is on with `equivalent_disc`.
- `src/granulobot/model/contacts.py`: `mat_support` without spinning
  friction. The callback sets each unit's clutch modulation to 1 when it
  adds that unit's ground contact, and to 0 otherwise.
- `src/granulobot/parameters.py`: inertia check for the support body;
  source comment on `max_voltage`.
- `src/granulobot/simulation/recording.py`: the `contact` assumption text.
- `tests/test_dynamics.py`: the new ground torsion tests. The armature
  test's shell inertia now includes the torsion shaft.
- `tests/test_physics.py`: the torsion limit and the APGD rejection.
- `docs/model.md` (ground section, NSC spinning warning),
  `docs/architecture.md`, `AGENTS.md` (the `unit.py` bullet),
  `docs/decisions.md` (the implementation change and its reason).

## Planned tests

- `make test`: passes. It checks the value of the torsion limit and the
  APGD rejection (added after the review).
- `make validate`: a new test runs 2 units, far apart, with magnetism and
  motors off. An external torque on A's shell gives:
  - at T = 0.5 × bound, |ω| < 1e-6 rad/s after 0.1 s. The measured value
    is 9.5e-10, at the solver tolerance; the first draft said 1e-9, which
    was too tight;
  - at T = 2 × bound, ω = (T − bound) t / I_z within 1 %, with I_z the
    shell plus its binding shafts;
  - the same ω within 1 % at dt and dt/2.

  The existing dynamics tests run without the ground and must still pass.
- Scenario: rerun the entry 9 runs on `configs/ring6_oscillating.json`
  (4 s, `--no-gif`) at dt = 1e-4, 5e-5 and 2.5e-5 s, about 2 to 7 min
  each. Expected:
  - the offset slope differs by less than 10 % between 5e-5 and 2.5e-5,
    and the offset no longer doubles per halving of dt. Its value is not
    predicted: the spurious viscous part should go, and the Coulomb part
    should stay;
  - θ amplitude and frequency stay within 3 % of entry 8 (1.30 rad,
    0.84 Hz);
  - the magnets stay in contact (distance 8.00 mm).
- A short bench run (`--units 2 --voltages 0.3 0 0 --duration 0.2`) as a
  sanity check: no NaN, overlaps at the µm level.

## Out of scope

- Coupling the translation and torsion limits (combined slip), a
  non-uniform pressure, and calibration of the real support (`mu_ground`
  stays 0.1).
- Fixing the `bullet` ground model or the optional NSC
  `spinning_resistance` and `rolling_resistance` (only documented).
- Rechecking the flattening of entry 5, with `run-sim` after the merge.
  The reruns are kept as journal entry 10.
- Anything from Hugo's unmerged branch.

## Review

Independent review by a separate agent on 2026-12-05. It checked the diff,
ran `make test` and made its own Chrono probes.

1. **Bug: with APGD the clutch barely holds.** At T = 2 × limit and
   dt = 1e-4 s, ω is 1.97 to 2.02 times the Coulomb value, so the shell
   spins almost freely. Below the limit it creeps at 4e-5 to 0.03 rad/s.
   More iterations make it worse. On `main`, APGD handled the spinning
   friction correctly. Confirmed: ω = 12.58 rad/s against 6.40 expected.
   - Fixed: `Parameters.check()` rejects APGD while the clutch is on, with
     a message that points to `bullet` or no ground. The rejection has a
     test in `tests/test_physics.py`, and `docs/model.md` notes it. APGD
     is used by no config, script or test.
2. **Nit: the stick tolerance in the test (1e-6) differed from the spec
   (1e-9).** Fixed in the spec, Planned tests.

Checked by the reviewer, with no defect found:
- the modulation takes effect on the same step;
- the limit is symmetric (probe at T = −2 × limit);
- with the wheel as the support, the inertia accounting is exact;
- the inertia is subtracted in the right order, with and without the
  armature;
- the SWIG references are kept alive;
- the CSV contact torque keeps its meaning (Chrono already left the
  spinning torque out of it on `main`);
- `bullet` and no ground create no clutch;
- the docs are updated, in English.

The release off the ground and a negative torque have no automated test.
The reviewer checked both by hand.

Results against the plan (kept in
`results/2026-12-05-ground-torsion-clutch/`, journal entry 10; 4 s,
`configs/ring6_oscillating.json`):

| dt (s) | Offset slope (° per rad/s), before → after | θ amplitude | Frequency | Magnet distance |
| --- | --- | --- | --- | --- |
| 1e-4 | 0.155 → 0.043 | 1.313 rad | 0.84 Hz | 8.00 mm |
| 5e-5 | 0.276 → 0.042 | 1.313 rad | 0.84 Hz | 8.00 mm |
| 2.5e-5 | 0.526 → 0.042 | 1.313 rad | 0.84 Hz | 8.00 mm |

Fitted as a·ω + b·sgn(ω), the offset goes from a = 0.128 and b = 0.139
(before, dt = 1e-4) to a = 0.009 and b = 0.17 at all three dt. The peak
offset is 0.7° (0.38 mm). The 2-unit bench (0.3 V, 0.2 s) stays at a
4 µm maximum overlap.

**Found after the review: a magnet pair vibration at about 17.5 Hz.** The
GIFs of the new runs show the pairs trembling a little. The full analysis
and the control runs are in `specs/IDEES.md` (step 1b) and in
`results/2026-12-05-ground-torsion-clutch/` (journal entry 10). In short:

- The vibration is real in the model:
  - same at every dt and at 10 kHz sampling;
  - 4.7 mrad rms, about 0.14 mm at the magnet;
  - no effect on the limit cycle.
- It is excited at each reversal. The shells stick to the ground, which
  spec 008 now models correctly. When they break free, the ground torque
  flips sign within a few milliseconds, and that is a step load on the
  magnet pairs.
- It persists because nothing in the model damps the rotor + shell rocking.
  The old spurious viscous torsion used to damp it (1.7 mrad at
  dt = 1e-4 s).

It is left as it is. Making it disappear would need a loss that is not
measured yet. Adding one just to smooth the animation is tuning, so it is
noted as an open model question rather than fixed here.
