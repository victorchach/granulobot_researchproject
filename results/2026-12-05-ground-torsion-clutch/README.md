# Ground torsion as a clutch: dt convergence and the magnet pair vibration (2026-12-05)

Spec 008 replaces the ground torsion friction, which was Chrono's NSC
spinning friction, with one 1D clutch per unit. This folder holds the
reruns of the entry 9 runs with the new model at three time steps. It also
holds the control runs that explain a side effect: the magnet pairs now
ring at about 17.5 Hz after each reversal.

## How it was made

All runs use the ring of 6 in `oscillator` mode
(`configs/ring6_oscillating.json`: ±3.25 V, G = 1 N·m/rad, α = −0.9), 4 s,
no GIF unless stated:

```
make sim NAME=spec008/osc6_dt1e-4  ARGS="--params configs/ring6_oscillating.json --dt 1e-4 --duration 4 --no-gif"
make sim NAME=spec008/osc6_dt5e-5  ARGS="--params configs/ring6_oscillating.json --dt 5e-5 --duration 4 --no-gif"
make sim NAME=spec008/osc6_dt25e-5 ARGS="--params configs/ring6_oscillating.json --dt 2.5e-5 --duration 4 --no-gif"
make sim NAME=spec008/osc6_alpha0  ARGS="--params configs/ring6_oscillating.json --alpha 0 --dt 1e-4 --duration 4 --no-gif"
make sim NAME=spec008/liquid6      ARGS="--params configs/ring6_alternating.json --dt 1e-4 --duration 4 --no-gif"
make sim NAME=spec008/<variant>    ARGS="--params <params/variant.json> --dt 1e-4 --duration 4 --no-gif"
make sim NAME=spec008/osc6_fast    ARGS="--params <params/osc6_fast.json> --dt 1e-4 --duration 2.5 --no-gif"
make sim NAME=spec008/bench        ARGS="--units 2 --voltages 0.3 0 0 --duration 0.2 --no-gif"
make replay CSV=runs/spec008/osc6_dt1e-4.csv
make replay CSV=runs/spec008/osc6_dt25e-5.csv
```

- **Code.** The runs were made on 2026-12-05 on branch
  `feature/008-ground-torsion`, with an uncommitted working tree. Commit
  `fb04e1f` recorded that code unchanged, apart from two later additions
  that do not affect these PSOR runs: the APGD refusal and a looser stick
  tolerance in one test.
- **Run time.** 2 min at dt = 1e-4 s, 4 min at 5e-5 s and 7.5 min at
  2.5e-5 s, with three or four runs in parallel.
- **The variants** (`params/`) are the oscillating config plus one change:

| Variant | Change |
| --- | --- |
| `rotdamp_1e-5`, `rotdamp_6e-5` | `rotation_damping` = 1e-5 or 6e-5 N·m·s/rad (viscous torque on the shells) |
| `mu_magnets_03`, `mu_magnets_0` | `mu_magnets` = 0.3 or 0 (default 0.05) |
| `mu_shells_0` | `mu_shells` = 0 (default 0.6) |
| `mu_both_0` | `mu_shells` = `mu_magnets` = 0 |
| `free_visc_1e-3` | `free_viscosity` = 1e-3 N·m·s/rad (default 1e-4) |
| `no_torsion` | `ground_friction_radius_factor` = 0, so the clutch limit is zero and the ground keeps its translation friction |
| `torsion_only` | `mu_ground` = 0.001 and `ground_friction_radius_factor` = 200/3: the same torsion limit, with a translation friction 100 times weaker |
| `osc6_fast` | `sample_rate` = 10000, one CSV row per step |

**Files**

| File | What it is | Made by |
| --- | --- | --- |
| `*.json`, `*.csv` | the 15 runs, 3.5 to 3.9 MB per CSV | the simulator |
| `osc6_fast.json` | the 2.5 s run sampled at every step | the simulator |
| `osc6_fast_extract.csv` | 15 columns of that run (units A and B), t = 1.5 to 2.5 s | extracted by hand from the full CSV |
| `osc6_dt1e-4.gif`, `osc6_dt25e-5.gif` | the new model, 4 s, 25 fps | `make replay` |
| `entry9_dt2.gif` | the old model at dt = 2.5e-5 s (entry 9 run `dt2`), for comparison | `make replay` on `../2026-12-04-magnet-offset-ground-torsion/dt2.csv` |
| `convergence.png` | the offset slope against dt, before and after | `analysis/figures.py` |
| `mechanism.png` | one reversal: rotor speed, shell speed and pair offset, before and after | `analysis/figures.py` |
| `spectrum.png` | the spectrum of the rotor A angle sampled at every step | `analysis/figures.py` |
| `vibration_controls.png` | the size of the pair vibration in every run | `analysis/figures.py` |
| `pair_zoom.gif` | a zoom on the A–B pair, before and after, slowed down 20× | `analysis/pair_zoom.py` |
| `params/*.json` | the parameter files of the variants | by hand |
| `analysis/*.py` | the analysis and plotting scripts, and the single-unit probe `torsion_probe*.py` of the spec | by hand |

Notes on the inputs:
- The full every-step CSV (114 MB) was deleted after the extract was taken.
  Rerun `osc6_fast` to get it back.
- The scripts read their inputs from `runs/`. The old-model inputs are the
  entry 9 CSVs in
  [`../2026-12-04-magnet-offset-ground-torsion/`](../2026-12-04-magnet-offset-ground-torsion/)
  and the 20 s run `osc6_3v25` of
  [`../2026-12-02-self-oscillating-rings/`](../2026-12-02-self-oscillating-rings/),
  which is not versioned (rerun its command).
- The measures (magnet pair offset, pair vibration) are defined in
  [`../README.md`](../README.md#measures). Unless stated otherwise, the
  numbers are taken over t = 2 to 4 s.

## Question

Does the magnet pair offset of entry 9 converge in dt with the clutch, and
does the limit cycle change? After the GIFs showed the pairs trembling:
what is that vibration, what drives it, and can a loss that the real robot
has remove it?

## Key numbers

**dt convergence**

| dt (s) | Offset slope (° per rad/s), before → after | θ amplitude | Frequency | Voltage at 6 V | Largest magnet distance |
| --- | --- | --- | --- | --- | --- |
| 1e-4 | 0.155 → 0.043 | 1.313 rad | 0.84 Hz | 68 % | 8.00 mm |
| 5e-5 | 0.276 → 0.042 | 1.313 rad | 0.84 Hz | 68 % | 8.00 mm |
| 2.5e-5 | 0.526 → 0.042 | 1.313 rad | 0.84 Hz | 68 % | 8.00 mm |

- **The shape of the offset.** Fitted as a·θ̇ + b·sgn(θ̇), the offset goes
  from a = 0.128 and b = 0.139 (before, dt = 1e-4) to a = 0.009 and
  b = 0.17 at all three dt.
- **Its peak** is 0.7° (0.38 mm), against 0.94° before at dt = 1e-4 and
  3.0° at 2.5e-5.
- **The limit cycle.** The θ amplitude was 1.303 rad before, so it moves by
  less than 1 %. The antiphase of the bias signs stays at 100 %.
- **The 2-unit bench** stays at a 4 µm maximum overlap.

**Pair vibration** (12–25 Hz, rms of rotor A's angle in the lab)

| Run | Vibration (mrad) |
| --- | --- |
| Before spec 008, dt = 1e-4 / 2.5e-5 | 1.66 / 3.41 |
| After, dt = 1e-4 / 2.5e-5 | 4.66 / 4.49 |
| No ground (entry 9 run, same model) | 0.16 |
| Ground without torsion | 0.15 |
| Ground torsion only | 4.62 |
| Liquid ring (no reversals) | 0.00 |
| `rotation_damping` 1e-5 / 6e-5 | 4.57 / 3.16 |
| `mu_magnets` 0.3 / 0 | 3.54 / 3.92 |
| `mu_shells` 0 / both frictions 0 | 2.59 / 2.57 |
| `free_viscosity` × 10 | 2.68 |

- **No variant changes the limit cycle.** θ amplitude 1.306 to 1.313 rad,
  frequency 0.84 Hz.
- **At α = 0 the ring does not oscillate at all** (θ amplitude 0.003 rad),
  so that run says nothing about the vibration.
- **Sampled at every step**, the rotor angle peaks at 18 Hz, with nothing
  above the 100 Hz Nyquist limit of the usual 200 Hz CSV. The vibration is
  not an aliasing artefact.

## Interpretation

- **The clutch fixes the convergence.**
  - The slope no longer depends on dt, and the spurious viscous part of
    the offset (a) is gone.
  - What is left is a Coulomb step: the pairs carry the ground torque
    (μ M g 2R/3 per shell) from unit to unit, and its sign follows the
    shells' direction.
  - A single shell probed alone (`analysis/torsion_probe*.py`) shows why
    the old model failed. While the shell spins, Chrono's NSC spinning
    friction inflates the normal reaction by about k ω, with
    k·dt ≈ 2.5 µN·s per rad/s.
- **The trembling in the GIFs is a vibration of the model, not noise.**
  - It has the same size and frequency at every dt and at 10 kHz sampling.
  - The rotor + shell assemblies rock in the lab frame around the pairs at
    about 17.5 Hz. The rotor-shell angle θ barely moves in this mode, so
    the motor and the eq. 2 controller, which act only on θ, do not damp
    it.
  - The GIFs at 25 fps undersample it, which makes it look like a tremble.
- **What excites it** (`mechanism.png`, `pair_zoom.gif`):
  - At a reversal the shells stick to the ground for about 25 ms
    (t = 2.365 to 2.388 s). When they break free the other way, the ground
    torque on each shell flips from +limit to −limit within milliseconds.
  - The pairs' equilibrium offset jumps (from about −0.3° to +0.2°).
  - They overshoot (+0.65°) and keep ringing until the next reversal,
    because the sliding ground torsion is a constant torque and damps
    nothing.
  - The old model's torsion grew with the shell speed instead of jumping,
    so its transitions were smooth and its viscous part damped the
    ringing.
- **The controls confirm it.**
  - The vibration disappears without the ground torsion, without the
    ground, and in the liquid ring, which has no reversals.
  - It stays with the torsion alone.
  - Rim friction feeds about half of it: `mu_shells` = 0 halves it.
- **None of the tested losses removes it.** The losses that the model
  already has, at plausible values, reduce it by 2 to 45 %. Damping it in
  about 0.1 s would take of the order of 1e-3 N·m·s/rad on the shells. At
  6 rad/s that is three times the Coulomb torsion limit, and it would
  change the cycle.

## Caveats

- **Scope.** 4 s per run, one ring (6 units), one voltage (3.25 V), one
  window (2 to 4 s). The vibration was measured on unit A's rotor only.
- **Estimated parameters.** `mu_ground` = 0.1 and `mu_shells` = 0.6 are
  estimates, and the support is not specified.
- **Simplifications.** The ground torsion assumes a uniform pressure, and
  its limit is separate from the translation limit. The clutch uses
  N = M g.
- **The real robot.** Whether the real pairs ring is unknown. The real
  robot surely has losses that the model lacks (magnet contact hysteresis,
  bearings, gears, a ground contact that is not ideal Coulomb). Which one
  matters, and how much, needs a measurement, for example a ring-down test
  on a coupled pair filmed at high speed (`specs/IDEES.md`, step 1b).
- **Entry 5.** The dt-dependent flattening of entry 5 was not rechecked
  here.
