# Why the magnet pairs move in the self-oscillating ring, 4 s runs (2026-12-04)

In the GIFs of the self-oscillating rings (journal entry 8), the coupled
magnet pairs move a little at each swing. This folder tracks down the
cause with short variants of the ring of 6 at 3.25 V: without bearing
friction, without the ground, with other ground friction coefficients and
with smaller time steps.

## How it was made

The base is `configs/ring6_oscillating.json` (ring of 6, `oscillator` mode,
±3.25 V, G = 1 N·m/rad, α = −0.9), 4 s, no GIF:

```
make sim NAME=offset/free_bearing_off ARGS="--params <params/free_bearing_off.json> --dt 1e-4 --duration 4 --no-gif"
make sim NAME=offset/wheel_bearing_off ARGS="--params <params/wheel_bearing_off.json> --dt 1e-4 --duration 4 --no-gif"
make sim NAME=offset/no_ground ARGS="--params configs/ring6_oscillating.json --no-ground --dt 1e-4 --duration 4 --no-gif"
make sim NAME=offset/dt5e-5 ARGS="--params configs/ring6_oscillating.json --dt 5e-5 --duration 4 --no-gif"
make sim NAME=offset/dt2.5e-5 ARGS="--params configs/ring6_oscillating.json --dt 2.5e-5 --duration 4 --no-gif"
make sim NAME=offset/mu_ground_005 ARGS="--params <params/mu_ground_0.05.json> --dt 1e-4 --duration 4 --no-gif"
make sim NAME=offset/mu_ground_020 ARGS="--params <params/mu_ground_0.2.json> --dt 1e-4 --duration 4 --no-gif"
make replay CSV=runs/offset/no_ground.csv
```

The files in `params/` are the oscillating config plus the overrides:
`free_friction_torque` = `free_viscosity` = 0 (free wheel bearing),
`wheel_friction_torque` = `wheel_viscosity` = 0 (outer wheel bearing),
`mu_ground` = 0.05 or 0.2. The runs were made on 2026-12-04 on `main` at
`b66fb86`, which has the same code as the spec 007 merge (`1b61abf`). Each
took 2 to 7 min of wall time, four or three in parallel.

The `dt2.*` files are the dt = 2.5 × 10⁻⁵ s run. The simulator cuts an
output name at its first dot (`NAME=offset/dt2.5e-5` wrote `dt2.csv`),
which is why the two ground-friction runs use names without a dot.

The reference is the 20 s run `osc6_3v25` of
[`2026-12-02-self-oscillating-rings/`](../2026-12-02-self-oscillating-rings/)
(μ_ground = 0.1, dt = 10⁻⁴ s), taken over the same window, 2 to 4 s. Its CSV
is not versioned (rerun the command in that folder).

| File | What it is | Made by |
| --- | --- | --- |
| `*.json`, `*.csv` | the seven runs (3 to 4 MB per CSV) | the simulator |
| `no_ground.gif` | the run without the ground, 4 s, 25 fps | `make replay` |
| `params/*.json` | the parameter files of the variants | by hand |
| `offset.png` | offset against rotor speed, and its slope against dt and μ_ground | plotting script, from the CSVs |

The scripts are in [`analysis/`](analysis/), kept as they ran (paths to
the local CSVs in `runs/`): `figure.py` (`offset.png`), `analyse.py` and
`analyse2.py` (the numbers), `run_all.sh`, `run_mu.sh` and `run_next.sh`
(the run commands), and `offset_vs_sat.py` and `volt_magnets.py`, the first
look at the offset on the entry 8 run that led to this question. The magnet
pair offset is defined in [`../README.md`](../README.md#measures). All
numbers are over t = 2 to 4 s, when the limit cycle is established.

## Question

The magnet pair A–B leaves the line of centres by about ±1° (±0.45 mm at
the magnet's 31 mm radius) and follows the rotor speed, not θ or the motor
torque. In the liquid ring it sits still at 0.5° (constant speed 3.10 rad/s).
It is not caused by the voltage saturation: the offset per unit speed is the
same on saturated and unsaturated samples. What drags the pair along? Is
the effect physical, and does it converge with the time step?

## Key numbers

| Run | Offset slope (° per rad/s) | Rotor A in the lab frame, amplitude | Largest magnet distance | Amplitude of θ | Frequency |
| --- | --- | --- | --- | --- | --- |
| Reference | 0.155 | 0.016 rad | 8.01 mm | 1.303 rad | 0.84 Hz |
| Free wheel bearing without friction | 0.153 | 0.016 rad | 8.01 mm | 1.304 rad | 0.84 Hz |
| Outer wheel bearing without friction | 0.155 | 0.016 rad | 8.01 mm | 1.303 rad | 0.84 Hz |
| No ground | 0.001 | 0.002 rad | 8.00 mm | 1.316 rad | 0.84 Hz |
| μ_ground = 0.05 | 0.062 | 0.007 rad | 8.00 mm | 1.312 rad | 0.84 Hz |
| μ_ground = 0.2 | 0.569 | 0.056 rad | 8.09 mm | 1.271 rad | 0.85 Hz |
| dt = 5 × 10⁻⁵ s | 0.276 | 0.027 rad | 8.02 mm | 1.293 rad | 0.84 Hz |
| dt = 2.5 × 10⁻⁵ s | 0.526 | 0.052 rad | 8.08 mm | 1.274 rad | 0.84 Hz |

The three pairs A–B, C–D and E–F give the same slope in every run. The
magnet distance is 8.00 mm when the two magnets touch. In every run the
voltage sits at its 6 V limit on 66 to 68 % of the samples and the bias
signs of A and B are opposite on 100 % of them.

## Interpretation

- **The bearings play no part.** Removing the friction of either bearing
  leaves the offset unchanged (0.153 and 0.155 against 0.155).
- **The ground drags the pairs.** Without the ground the offset vanishes
  (0.001) and the active rotors stay still in the lab frame. With the
  ground, the shells turning on the support feel a torsion friction (at
  most μ_ground N 2R/3, about 2 mN·m per unit at μ_ground = 0.1). That
  torque goes from unit to unit through the magnet pairs, which give way a
  little. The offset grows with μ_ground, faster than in proportion
  (0.06, 0.16, 0.57 for 0.05, 0.1, 0.2). Fitted as a·θ̇ + b·sgn(θ̇), the
  reference gives a = 0.13° per rad/s and a step b = 0.14°.
- **It does not converge with the time step.** Each halving of dt doubles
  the offset (0.155, 0.276, 0.526): it scales as 1/dt and would keep
  growing at smaller steps. A physical effect would settle as dt shrinks.
  The torsion friction is set with Chrono's NSC spinning friction
  (`SetSpinningFriction` in `model/contacts.py`), and the way the solver
  resolves it depends on dt. At dt = 2.5 × 10⁻⁵ s the magnets start to part
  (8.08 mm), as at μ_ground = 0.2.
- **The limit cycle barely depends on it.** Amplitude, frequency,
  saturation and antiphase move by less than 3 % across all runs, so the
  conclusions of entry 8 stand.
- **A lead for entry 5.** The slow flattening of the liquid hexagon had a
  speed and an axis that depended on dt. The ground torsion model is now a
  concrete suspect. Nothing here proves it.

## Caveats

- 4 s per run, one window (2 to 4 s), ring of 6 at 3.25 V only.
- `mu_ground` = 0.1 is an estimate and the support is not specified.
- Whether the real magnet pairs move is unknown. The paper's movie S3 films
  the rings from above at about 2 px/mm, with the magnets hidden under the
  electronics: it cannot tell.
- The `bullet` ground model was not tried.
- The offset is measured on the active magnet's position about its unit's
  centre; a pair that rolls on itself without leaving the line of centres
  would not show.
