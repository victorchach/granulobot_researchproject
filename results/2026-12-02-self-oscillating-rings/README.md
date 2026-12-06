# Self-oscillating rings of 6, 10 and 12 units, 20 s each (2026-12-02)

First runs of roadmap step 1b: rings in the paper's self-oscillating solid
state (fig. 6), driven by the eq. 2 controller of spec 007,
U_i = s_i |u_i| − (α η0 θ̇_i + G θ_i) / k, with the motor armature inertia
(β² J_m ≈ 0.0145 kg·m²). The rings start synchronised: the bias signs
alternate (+ − + − ...) and hold during the 0.5 s start ramp.

## How it was made

```
make sim NAME=spec007/final/osc6_3v25 ARGS="--params configs/ring6_oscillating.json --dt 1e-4 --duration 20"
make sim NAME=spec007/final/osc6_2v ARGS="--params configs/ring6_oscillating.json --voltages 2 -2 2 -2 2 -2 --dt 1e-4 --duration 20"
make sim NAME=spec007/final/osc10_2v ARGS="--params configs/ring6_oscillating.json --units 10 --voltages 2 -2 2 -2 2 -2 2 -2 2 -2 --dt 1e-4 --duration 20"
make sim NAME=spec007/final/osc12_2v ARGS="--params configs/ring6_oscillating.json --units 12 --voltages 2 -2 2 -2 2 -2 2 -2 2 -2 2 -2 --dt 1e-4 --duration 20"
```

`configs/ring6_oscillating.json` sets `motor_mode = oscillator`,
G = 1.0 N·m/rad and α = −0.9 (paper fig. 6), and `max_torque = 1.0` N·m
(the default 0.1 N·m would clip the cycle; the 0.4 A current cap, 0.88 N·m,
then acts). The runs started together on 2026-12-02 at 15:03 on branch
`feature/007-self-oscillation` at `3521d49`, with no change in the working
tree, in parallel with the four runs of
[`2026-12-02-armature-reruns/`](../2026-12-02-armature-reruns/). Wall time:
19 min for the rings of 6, 28 min for 10 units, 33 min for 12.

3.25 V is the project's voltage (decision of 2026-12-01); 2 V is the value
of the paper's fig. 6B and 6C, for a direct comparison.

| File | What it is | Made by |
| --- | --- | --- |
| `*.json` | parameters, assumptions, summary (including the `oscillation` block) | the simulator |
| `*.gif` | the full 20 s, 25 fps | the simulator |
| `theta_neighbours.png` | θ of two neighbours, A and B, in the ring of 10 at 2 V, 0 to 20 s (as the paper's fig. 6B) | plotting script, from the CSV |
| `phase_portraits.png` | limit cycles (θ, θ̇) of every unit, 15 to 20 s, for the four runs (as fig. 6C) | plotting script, from the CSVs |
| `shape_spread.png` | shape spread of the three rings at 2 V, 0 to 20 s | plotting script, from the CSVs |
| `osc6_2v_frames.png` | five frames over one period of the ring of 6 at 2 V (18 to 18.96 s) | script, from the GIF |

Not versioned: the four CSVs (16 to 35 MB; rerun the commands above). The
plotting script is in [`analysis/figures.py`](analysis/figures.py),
kept as it ran (it also draws the figures of `../2026-12-02-armature-reruns/`
and reads the local CSVs in `runs/`). The measures (oscillation
frequency and amplitude, S_max, ⟨S_max⟩, antiphase share, angle trend,
shape spread, drift) are defined in [`../README.md`](../README.md#measures);
the oscillation block is computed after the start ramp (t > 0.5 s).

## Question

Does the simulator reproduce the paper's self-oscillating solid: each rotor
on a limit cycle, neighbours in antiphase, the contour still? Does it hold
for 20 s, and does the number of units change anything? How close is it to
the paper's numbers at the paper's voltage?

## Key numbers

| | 6 units, 3.25 V | 6 units, 2 V | 10 units, 2 V | 12 units, 2 V |
| --- | --- | --- | --- | --- |
| Amplitude of θ (all units) | 1.303 rad | 1.012 rad | 1.013 rad | 1.013 to 1.015 rad |
| Frequency | 0.82 Hz | 1.03 Hz | 1.03 Hz | 1.03 Hz |
| Largest \|θ̇\| | 5.81 rad/s | 5.76 rad/s | 5.77 rad/s | 5.77 rad/s |
| Amplitude of the shell rotation, 15 to 20 s | 1.298 rad | 1.007 rad | 1.008 rad | 1.007 to 1.010 rad |
| ⟨S_max⟩ | 0.857 rad | 0.901 rad | 0.901 rad | 0.900 rad |
| Angle trend (drift flag) | ±0.036 rad | ±0.045 rad | ±0.045 rad | ±0.046 rad |
| Antiphase share, every pair | 100 % | 100 % | 99.95 to 100 % | 99.92 to 100 % |
| Magnet pairs in contact | 100 % of samples | 100 % | 100 % | 100 % |
| Sum of the rotor speeds, mean / largest | 0.000 / 0.029 rad/s | 0.000 / 0.013 rad/s | 0.000 / 0.085 rad/s | 0.000 / 0.121 rad/s |
| Drift speed (fit after 1 s) | 0.4 µm/s | 0.7 µm/s | 2.8 µm/s | 3.3 µm/s |
| Shape spread at 20 s | 0.031 mm | 0.027 mm | 0.159 mm | 0.330 mm |
| Samples with the voltage at the 6 V limit | 66 % | 58 % | 58 % | 58 % |
| Largest motor torque | 0.879 N·m | 0.879 N·m | 0.879 N·m | 0.879 N·m |

Read by eye on the paper's fig. 6 (ring of 10, 2 V, G = 1 N·m/rad,
α = −0.9): amplitude about ±1.2 rad (6B, 6C), largest θ̇ about ±6 rad/s
(6C), frequency about 1 Hz (spectra peak of 6F; about 20 cycles in 20 s in
6B).

## Interpretation

- **The self-oscillating solid is there.** Every rotor is on the same limit
  cycle, neighbours oscillate in antiphase on every sample (to 99.9 %), the
  sum of the rotor speeds stays near zero, the magnet pairs stay in contact
  and the contour does not move (drift under 3.3 µm/s, spread under
  0.33 mm in 20 s for units 70 mm across). The rotors stay locked on their
  neighbours' magnets, so the shells oscillate with them (shell amplitude
  within 0.5 % of θ's): the ring breathes like a set of gears turning back
  and forth. This is the state the paper describes for fig. 6B and 6C.
- **Close to the paper at the paper's voltage.** At 2 V the frequency
  (1.03 Hz) and the largest rotor speed (5.8 rad/s) match the paper's
  figure; the amplitude (1.01 rad) is about 15 % below the ≈ 1.2 rad read
  on the figure. The isolated rotor of fig. 8F (1 V, α = −0.5) gives
  7.29 rad/s and 0.295 rad against the paper's predicted 7.29 rad/s and
  0.30 rad (test `test_isolated_rotor_matches_paper_fig8f`).
- **N does not change the cycle.** 6, 10 and 12 units give the same
  amplitude, frequency and S_max to 0.2 %, as the paper says: in the ring
  the units keep the limit cycle of an isolated unit (fig. 6C).
- **Larger rings move a little more.** Shape spread at 20 s grows with N:
  0.03, 0.16 and 0.33 mm for 6, 10 and 12 units, and the drift from 0.7 to
  3.3 µm/s. A ring of N units has N − 3 free shape modes (2N coordinates −
  3 rigid motions − N sides), 3 for 6 and 9 for 12. Still small: under
  0.5 % of a unit's diameter (70 mm).
- **The electronics bound the cycle.** The voltage sits at its 6 V limit
  on 58 to 66 % of the samples and the torque reaches the current cap
  (0.88 N·m). The cycle is not set by eq. 2 alone but also by
  `max_voltage` and `max_current`. Eq. 2 asks for more than 6 V: at
  α = −0.9 and G = 1 N·m/rad the damping term alone adds
  −α η0 θ̇ / k ≈ 0.90 V per rad/s (5.2 V at 5.8 rad/s) and the spring term
  G θ / k ≈ 4.4 V per rad, on top of the bias. The 6 V limit is the real
  robots' (the paper's units have a 6 V regulator, Materials and Methods),
  and the paper sees the same saturation: amplitudes bounded by U_max that
  grow with |u| while the frequency drops (fig. 8G, fig. S5B). The runs do
  the same: 1.30 rad and 0.82 Hz at 3.25 V against 1.01 rad and 1.03 Hz at
  2 V. The 0.4 A current cap is an estimate. The saturation may explain
  the 15 % amplitude gap with the paper, and why 3.25 V gives only a 29 %
  larger amplitude than 2 V.

### Counter-example: without the sign hold (local only)

`runs/spec007/osc_20s_nohold.*` (local, not versioned) is the 3.25 V ring
of 6 run before the sign hold was added (same branch, working tree not
committed). In the first 0.05 s the magnets close the 50 µm initial gap and
every rotor turns slightly the same way; with the 10⁻³ rad/s sign
threshold all signs became −1. All motors then pushed the same way, pulled
the rotors out of their notches (magnet gap 16 mm at 0.6 s, 29 mm at 3 s),
and each rotor oscillated alone in a still shell, all in phase (antiphase
share 0.1 %). The synchronised start needs the signs held during the ramp
(spec 007, "Findings while implementing").

## Caveats

- 20 s at dt = 10⁻⁴ s; time-step convergence not checked for this state.
- Ideal start (synchronised, identical units). Convergence from a random
  start, and the hysteresis of fig. 6D, are roadmap step 2.
- The cycle depends on the electrical limits: `max_voltage` 6 V (the
  paper's 6 V regulator), `max_current` 0.4 A (an estimate), `max_torque`
  raised to 1.0 N·m in the config (an estimate). It also depends on the
  armature inertia derived from the paper (to confirm with the
  supervisor).
- The paper's values are read by eye on fig. 6: about ±10 %.
- One run per case, identical motors, no perturbation.
