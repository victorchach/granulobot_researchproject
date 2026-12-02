# 007: Self-oscillating controller and motor armature inertia

Status: review
Branch: `feature/007-self-oscillation`

## Need

Roadmap step 1b (`docs/roadmap.md`; decision of 2026-12-01 in
`docs/decisions.md`): synchronise a ring of N units in the paper's
self-oscillating solid state (Fig. 6), where each rotor oscillates around its
rest angle, instead of the continuous rotation of the liquid state.

Two things are missing:

- **The controller.** The simulator only has open-loop motor modes
  (`voltage`, `speed`, `torque`). The self-oscillating state needs the
  paper's closed-loop law, eq. 2, in which each unit senses the angle θ_i
  and the speed θ̇_i of its active rotor relative to its shell.
- **The motor armature inertia.** The paper's oscillation frequencies and
  damping ratios need an effective rotor inertia about 1000 times larger
  than the one in our model (see Physics). Without it the rotor would not
  oscillate like the paper's.

While adding the new mode, the command voltage of each mode moves into its
own function, so that `apply_motor` only dispatches (Victor's choice,
2026-12-02).

Implementation does not wait for Hugo's branch `feature/009-external-pulse`
(specs 008 and 009, not merged). That branch does not touch `motor.py` or
`unit.py`; it adds fields and flags to `parameters.py` and `__main__.py`,
and code to `loop.py`, `recording.py` and `analysis.py`, where this spec
also adds code. Whichever branch is merged second resolves those
conflicts, mostly by keeping both sides.

## Expected behaviour

### Motor modes, refactored

- `src/granulobot/model/motor.py` gets one function per mode for the
  command voltage: `open_loop_voltage` (mode `voltage`, today's code),
  `speed_voltage` (mode `speed`, today's PI moved as is) and
  `oscillator_voltage` (new). Mode `torque` keeps its direct torque.
  `apply_motor` picks the function from `p.motor_mode`, then everything goes
  through `dc_motor` as today.
- The existing modes behave exactly as before (same numbers, see Planned
  tests).

### New mode `oscillator` (paper eq. 2)

- Selected with `--mode oscillator` (`motor_mode = "oscillator"`). The
  default mode stays `voltage`.
- At each step, unit i gets the command voltage

  U_i = s_i |u_i| r(t) − (α η0 θ̇_i + G θ_i) / k

  - θ_i: angle of the active rotor relative to the shell, unwrapped (it
    counts whole turns), 0 at t = 0, when the magnets face their
    neighbours. θ̇_i: its rate, the value already recorded as
    `<X>_active_rel_omega_rad_s`.
  - s_i = sgn(θ̇_i) with memory: s_i becomes +1 when θ̇_i > ε, −1 when
    θ̇_i < −ε, and keeps its value in between (ε = `sign_threshold`,
    10⁻³ rad/s, numerical). Its initial value is the sign of
    `target_voltages[i]`. A rotor at rest keeps pushing the way it last
    went, so a unit starts on its own, and the initial signs set the
    starting phases. During the start ramp (t < `startup_ramp`) s_i keeps
    its initial value; it follows θ̇_i afterwards. ε must stay far below `regularisation_speed`
    (0.05 rad/s, the smoothing of the dry friction): see "Findings while
    implementing".
  - |u_i| = |`target_voltages[i]`|. r(t) is the existing start ramp
    (`startup_ramp`, 0.5 s), applied to the bias term only.
  - k = η_g β K_t / R and η0 = η_g β² K_t K_e / R, computed from the motor
    parameters: 0.229 N·m/V and 0.230 N·m·s/rad (paper fig. 8: 0.229 and
    0.231).
  - `oscillator_voltage(theta, theta_dot, sign, bias, p)` and the sign
    update `update_sign(sign, theta_dot, eps)` are pure functions, without
    PyChrono.
- **Eq. 7 for free.** With G = 0 and α = 0 the law reduces to
  u_i = |u| sgn(θ̇_i), the self-organising liquid controller of step 2. No
  extra code; a unit test checks the reduction.

### Armature inertia, in every mode

- Each unit gets its motor armature as a 1D inertia J_m that turns at
  ω_arm = ω_shell + β (ω_rotor − ω_shell), coupled to the shell and the
  active rotor by Chrono constraints (see Physics). It applies in every
  motor mode, and with the motors off (the armature is still geared to the
  rotor).
- `armature_inertia = 0` removes the armature and gives back the current
  model exactly.

### Parameters and CLI

- New fields of `Parameters`, each with its origin in a comment:
  - `feedback_gain`, G in N·m/rad, default 1.0 (paper Fig. 6);
  - `damping_parameter`, α, default −0.9 (paper Fig. 6B to D);
  - `sign_threshold`, ε in rad/s, default 1e-3 (numerical);
  - `armature_inertia`, J_m in kg·m², default 1.0e-7 (derived from the
    paper's fig. 8E and F, see Physics).
- `k` and `eta0` become properties of `Parameters`.
- `check()`: `motor_mode` accepts `oscillator`; `feedback_gain` and
  `armature_inertia` must be finite and ≥ 0; `damping_parameter` finite and
  ≥ −1 (paper: α ≥ −1).
- CLI: `--mode oscillator`, `--gain G`, `--alpha A`.
- G and α are the same for all units, as in the paper.

### Config

`configs/ring6_oscillating.json`: 6 units, mode `oscillator`,
`target_voltages` alternating ±3.25 V (alternating initial signs: a
synchronised start), G = 1.0 N·m/rad, α = −0.9, and `max_torque = 1.0`
N·m (see Physics, torque cap), with an `origin` note as in the other
configs.

### Outputs

- CSV, every mode: new columns `<X>_active_rel_angle_rad` (θ_i) and
  `<X>_bias_sign` (s_i; 0 outside `oscillator`).
- JSON summary, `oscillator` mode only, computed after the start ramp:
  - per unit: frequency and amplitude of θ_i, and S_max, the largest value
    of the single-sided FFT amplitude spectrum of θ_i;
  - for the ring: ⟨S_max⟩, the mean of S_max over the units (paper eq. 19);
  - per coupled pair: the share of samples where s_i and s_{i+1} are
    opposite (antiphase).
- Nothing else changes in the outputs of the existing modes.

## Physics and assumptions

### The controller

- Eq. 2 of the paper: U_i = u_i − (α η0 θ̇_i + G θ_i) / k. In the
  self-oscillating regime the bias pushes in the direction of motion,
  u_i = |u| sgn(θ̇_i), and with the motor law it gives eq. 27:
  (1 + α) η0 θ̇ + G θ = Γ_l + k(|u| − u*) sgn(θ̇). It is a spring G, a
  viscous damping reduced to (1 + α) η0, and a constant drive that always
  pushes in the direction of motion (a negative Coulomb friction). With
  |u| > u* = Γ_f / k ≈ 0.105 V an isolated unit settles on a limit cycle
  (Fig. 6A, 8E to G).
- In a ring the active rotor is held by its neighbour's free magnet
  (journal entries 2 to 5), so an oscillating θ_i means an oscillating
  shell. Neighbours rolling on each other should oscillate in antiphase:
  phases 0 and π, Σ θ̇_i ≈ 0, contour still (Fig. 6B, C).
- The sign with memory replaces the paper's noisy sgn. It keeps runs
  deterministic; the chatter seen on the robots (Fig. 8E, inset) is not
  reproduced.
- Voltage: 3.25 V, as decided on 2026-12-01 (faster dynamics, realism not
  needed). One comparison run uses the paper's values (|u| = 1 or 2 V).

### Motor armature inertia

- **Why.** The paper's oscillation numbers need an effective rotor inertia
  of about 0.0145 kg·m²: G / ω0² gives 0.5 / 5.88² and 1 / 8.31² (fig. 8E,
  F), and the damping ratios ζ = (1 + α) η0 / (2 √(G I)) = 1.37 (α = 0,
  G = 0.5) and 0.48 (α = −0.5, G = 1) agree with it. The paper states
  I_θ = 0.036 kg × (0.020 m)² = 1.44 × 10⁻⁵ kg·m², 1000 times less, and our
  model only has that value (`active_rotor_inertia`). 0.0145 kg·m² is what
  the motor armature gives through the gearbox, β² J_m with
  J_m ≈ 1.0 × 10⁻⁷ kg·m², a usual value for a small DC motor. Our model has
  no gearbox inertia (`docs/model.md`). Without it, at G = 1 N·m/rad an
  isolated rotor has ω0 ≈ 264 rad/s and ζ ≈ 3 at α = −0.9 (overdamped),
  against 8.3 rad/s and ζ ≈ 0.1 in the paper.
- **Model.** The armature turns at ω_arm = ω_shell + β θ̇, with
  θ̇ = ω_rotor − ω_shell. Its kinetic energy ½ J_m (ω_shell + β θ̇)²
  couples rotor and shell; the dominant term is ½ β² J_m θ̇², an inertia of
  0.0145 kg·m² on the relative angle. It must act on the relative motion:
  adding 0.0145 kg·m² to the rotor body would be wrong, because in the ring
  the rotor is held by the magnets and the shell is what moves.
- **Chrono.** An armature `ChShaft` of inertia J_m; one `ChShaftBodyRotation`
  per body (shell, active rotor) along z, each on its own `ChShaft`; a
  `ChShaftsPlanetary` among the three shafts with the Willis relation
  ω_arm − β ω_rotor + (β − 1) ω_shell = 0 (transmission ratios 1, −β,
  β − 1). All exist in PyChrono 10. The motor torque stays applied between
  rotor and shell as now. An explicit torque −I θ̈ from finite differences
  is ruled out: 0.0145 kg·m² against body inertias near 10⁻⁵ kg·m² would
  make it unstable.
- **Intermediate shafts (found while implementing).** With the PSOR solver
  the planetary constraint only converges if the two shafts bound to the
  bodies have an inertia of about 10⁻⁶ kg·m² (at 10⁻⁸ or less the coupling
  is lost). Each gets 10⁻⁶ kg·m² (`SHAFT_INERTIA`, numerical), and the same
  amount is taken off the z inertia of the shell and of the active rotor,
  so the totals do not change. Checked in a standalone script: rotor held
  or both bodies free, dt = 10⁻⁴ and 10⁻⁵ s, the angular accelerations match
  the analytic mass matrix within 10⁻⁵.
- **Default in every mode** (Victor's choice, 2026-12-02): it is the real
  motor, not a setting of the oscillator. It gets a `docs/decisions.md`
  entry. In the liquid state θ̇ is constant, so the inertia does no work
  and the steady state should not change; the start is delayed by about
  I / η0 = 0.0145 / 0.23 ≈ 0.06 s. Checked by rerunning kept results (see
  Planned tests).
- **Findings while implementing (2026-12-02).**
  - The isolated rotor of Fig. 8F (|u| = 1 V, G = 1 N·m/rad, α = −0.5,
    switched on at t = 0) gives ω = 7.29 rad/s and an amplitude of
    0.295 rad, against 7.29 rad/s and 0.30 rad predicted by the paper.
    Without the armature it does not match.
  - With ε = 0.05 rad/s that rotor does not oscillate: it stops at
    θ = 0.229 rad. The dry friction changes direction at θ̇ = 0 but the
    drive only at θ̇ = −ε; in between, drive and friction both hold the
    rotor. With ε = 10⁻³ rad/s, as in the paper where both flip together,
    it oscillates. Hence `sign_threshold`.
  - With the 0.5 s start ramp the same rotor follows its equilibrium
    θ = k|u| r(t) / G quasi-statically and never starts. The paper switches
    the units on at t = 0, so the isolated-rotor test uses
    `startup_ramp = 0`. At α = −0.9 the rotor starts with or without the
    ramp, so the ring config keeps it.
  - Without the armature, the motor law is stiff: the rotor's own time
    constant I_θ / η0 = 1.44 × 10⁻⁵ / 0.23 ≈ 6 × 10⁻⁵ s is shorter than
    dt = 10⁻⁴ s. In the liquid ring at dt = 10⁻⁴ s the motor torque flips
    sign at every step (+0.1 then −0.05 N·m) and the relative speed jumps
    between 2.6 and 3.4 rad/s. With the armature (0.0145 / 0.23 ≈ 0.06 s)
    the torque is steady at 0.031 N·m and the body speed is 3.10 rad/s,
    which is the motor balance k U − η0 ω = 0.744 − 0.23 × 3.10 ≈ 0.031
    N·m (the internal dry friction, 0.024 N·m, plus small external
    losses). The kept liquid-state runs at dt = 10⁻⁴ s (entries 2 to 4 and
    6) were made with this chatter: their body speed, 2.97 rad/s, is about
    4 % below the steady value. Their qualitative conclusions (alternation,
    locked rotors, rotor sum near zero) are to be checked by the reruns.
  - With ε = 10⁻³ rad/s and no hold, the 20 s ring lost its synchronised
    start: in the first 0.05 s the magnets close the 50 µm initial gap,
    every rotor turns slightly the same way, and all signs became −1. All
    motors then pushed the same way (up to 0.88 N·m), pulled the rotors out
    of their magnetic notches (magnet gap 16 mm at 0.6 s, 29 mm at 3 s),
    and each rotor oscillated alone in a still shell, all in phase. With
    ε = 0.05 rad/s the 5 s ring had kept its alternating signs and the
    shells oscillated in antiphase (±1.30 rad), as in Fig. 6. Hence the
    sign hold during the start ramp (Victor's choice, 2026-12-02): the
    ramp imposes the starting directions, as the paper's global command
    does for the liquid state.
- **To confirm with the supervisor** (the paper's author): whether
  0.0145 kg·m² is the right effective inertia, and whether the stated I_θ
  leaves out the motor. The answer may change the default, not the code.

### Torque cap

`max_torque` = 0.1 N·m is an estimate ("mechanical protection"). In the
paper (Fig. 8F) the steady amplitude is 0.30 rad at G = 1 N·m/rad, a spring
torque of 0.3 N·m; at 3.25 V the drive alone is k|u| ≈ 0.75 N·m. The cap
would clip the cycle. The oscillator config sets 1.0 N·m and lets the
current cap act (0.4 A gives 0.88 N·m). The default does not change.

### Magnetic notch (risk, no code)

The oscillation torques (0.3 to 0.9 N·m) are far above the motor torque of
the liquid state (about 0.045 N·m). In journal entry 6 a rotor left its
notch under a smaller imbalance. If rotors leave their notches, the ring
will not behave like Fig. 6. The first runs will tell.

## Files concerned

- `src/granulobot/model/motor.py`: one voltage function per mode,
  `oscillator_voltage`, `update_sign`; `apply_motor` dispatches and updates
  s_i.
- `src/granulobot/model/unit.py`: `Unit` gains `theta` and `bias_sign`
  (initial sign from `target_voltages`); `create_unit` adds the armature
  shafts and the planetary constraint when `armature_inertia > 0`.
- `src/granulobot/parameters.py`: `feedback_gain`, `damping_parameter`,
  `sign_threshold`, `armature_inertia`, `SHAFT_INERTIA`, properties `k`
  and `eta0`, checks.
- `src/granulobot/simulation/loop.py`: update θ_i at each step (relative
  angle of the motor link if it is unwrapped, otherwise integration of
  θ̇_i).
- `src/granulobot/simulation/recording.py`: the new CSV columns, the new
  parameters in the JSON assumptions.
- `src/granulobot/output/analysis.py`: the oscillation summary.
- `src/granulobot/__main__.py`: `--mode oscillator`, `--gain`, `--alpha`.
- `configs/ring6_oscillating.json` (new).
- `tests/test_physics.py`, `tests/test_dynamics.py`.
- Docs:
  - `AGENTS.md`: mode, flags, config, architecture lines;
  - `docs/model.md`: the controller, the armature inertia, parameter
    origins;
  - `docs/architecture.md`: the motor functions;
  - `docs/decisions.md`: the armature inertia default;
  - `results/README.md`, Measures: oscillation frequency and amplitude,
    S_max, ⟨S_max⟩, antiphase share;
  - `specs/README.md`.

## Planned tests

- Unit tests (`make test`):
  - k and η0 from the default parameters match fig. 8 (0.229 N·m/V,
    0.231 N·m·s/rad) within 1 %.
  - `oscillator_voltage` against hand values for a few (θ, θ̇, s); with
    G = α = 0 it gives ±|u| (eq. 7).
  - `update_sign`: no switch inside ±ε, a switch beyond it; the initial
    sign comes from `target_voltages`.
  - Analysis on a synthetic θ_i(t) (sines in antiphase, known frequency and
    amplitude): frequency, amplitude, S_max, ⟨S_max⟩ and antiphase share
    recovered.
  - `check()` accepts `oscillator` and rejects α < −1, G < 0 and
    J_m < 0.
- Dynamics checks (`make validate`):
  - With `armature_inertia = 0`, the existing dynamics tests pass
    unchanged (same numbers as on `main`).
  - Armature alone: shell fixed, constant torque τ on the rotor, no
    friction: θ̈ = τ / (I_θ + β² J_m) within 1 %.
  - Isolated rotor: 2-unit bench, magnetism off, both shells fixed in the
    test, `startup_ramp = 0`, `max_torque = 1.0` N·m. At |u| = 1 V,
    G = 1 N·m/rad, α = −0.5 the rotor reaches a limit
    cycle with frequency and amplitude within 15 % of the paper's
    prediction (ω = 7.29 rad/s, θ_n = 0.30 rad, Fig. 8F).
  - 2-unit bench in `oscillator` mode: 1 s, no NaN, the pair stays coupled.
- Scenarios (`make sim`), not automated:
  - Liquid state with the armature inertia, to check the kept results
    (dt = 1e-4 s, as the originals):
    - the 2 s ring of journal entry 2: the body speed is now set by the
      motor balance (3.10 rad/s, see "Findings while implementing"), not
      by the 2.967 rad/s of the original, which had a chattering motor.
      Check: steady motor torque and speed consistent with
      k U − η0 ω = transmitted torque, alternation and locked rotors kept;
    - a 20 s ring against the first 20 s of entry 4: rotation,
      alternation, drift speed, shape spread;
    - the three frustration tests of entry 6 (20 s each): they hinge on
      transients (a pair separating at 0.69 s, a rotor leaving its notch at
      12.9 s), where the inertia acts.
    - The 300 s run and the dt = 1e-5 s check are rerun only if the 20 s
      ring differs. Kept results are not edited; the new runs get their
      own journal entry.
  - Self-oscillating ring: a probe, then `ring6_oscillating` for 20 s at
    dt = 1e-4 s. Report frequency, amplitude, antiphase share, ⟨S_max⟩,
    Σ θ̇_i, connection and centroid drift. No expected numbers beyond
    Fig. 6 (antiphase, still contour). Then N = 10 (as in the paper) and
    N = 12.

## Out of scope

- Random starts and convergence (step 2), including a time-to-sync measure.
- Different α or G per unit (Fig. 6E to H, gaits).
- Hugo's rim friction (spec 010).
- Static friction above Γ_f, and the chatter of the real sgn.
- Any other change of physical default: the armature inertia is the only
  one.

## Review

Independent review by a separate agent (2026-12-02), on the uncommitted
branch. It found the oscillator law, the sign memory, the refactor of the
existing modes and the armature model (ratios, signs, inertia compensation,
object lifetime) correct. Findings and outcome:

1. **`eta0` left out `gear_efficiency`**, while `dc_motor` applies it to the
   back-EMF damping: with η_g = 0.8 and α = −0.9 the net damping would have
   been negative. Fixed: `eta0` = η_g β² Kt Ke / R, so eq. 2 gives
   (1 + α) η0 for any η_g; test `test_gear_efficiency_keeps_eq3_damping`.
   Defaults unchanged (η_g = 1).
2. **The run JSON named the wrong sign threshold** (`regularisation_speed`)
   and added a `controller` key in every mode. Fixed: the key only appears
   in `oscillator` mode and names `sign_threshold`. The verification runs
   launched before this fix carry the old string.
3. **The oscillation summary did not flag drift**: a rotor leaving its
   notch makes θ_i drift and the frequency, amplitude and S_max
   meaningless. Fixed: `angle_trend_rad` per unit (linear trend of θ_i over
   the window; a first version compared the first and last samples, which
   only reflects the phase at both ends), documented in `results/README.md`
   (Measures).
4. **Test coverage short of the plan.** Added: the initial bias sign
   (oscillator ±1, other modes 0), the `armature_inertia = 0` path (no
   shafts, untouched inertias, a short run), a non-`None` oscillation
   summary and a NaN check. The bit-identical comparison of runs with
   `armature_inertia = 0` against `main` stays a manual check (done: four
   short runs, voltage, speed, torque modes and the hexagon, identical).
5. **`rotor_perturbation_rad` moves θ = 0 for unit A** (the spring centre
   is the perturbed angle). Not changed: default 0, and its only user
   (`scripts/campaign.py`) runs with the motors off.
6. **The `speed` mode PI gains were tuned without the armature.** Not
   changed (the armature applies in every mode by decision); noted in
   `docs/model.md`.
