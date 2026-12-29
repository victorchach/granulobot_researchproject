# Frustrated starts at 1.7 V: no start ramp, unequal drives, 90 s (2026-12-29)

Journal entry 16 left two questions. In the solid state no wrong start
locked into antiphase at 1.7 V, while Hugo's entry 13 did at the same
voltage, with no start ramp. In the liquid state `separate2` and `same6`
held together without synchronising, and a perfectly symmetric model
(identical units, no noise) might be what keeps them there. Three sets of
runs test this:

- **No ramp** (`noramp/`): the five solid patterns of entry 16 with
  `startup_ramp` = 0, so the full 1.7 V acts from t = 0 and each unit's
  sign can change from the first step. Plus `half4`, the one that came
  closest, for 90 s.
- **Unequal drives** (`unequal/`): the liquid `ref`, `separate2` and
  `same6` at 1.7 V on average, each unit's |u| changed by up to ±5 % or
  ±10 %.

## How it was made

```
make sim NAME=step2_signs_1v7_noramp/solid_<pattern> ARGS="--params results/2026-12-29-step2-frustration-controls/noramp/<pattern>_params.json --dt 1e-4 --duration 30 --no-gif"
make sim NAME=step2_signs_1v7_noramp/solid_half4_90s ARGS="--params results/2026-12-29-step2-frustration-controls/noramp/half4_params.json --dt 1e-4 --duration 90 --no-gif"
make sim NAME=step2_signs_1v7_unequal/liquid_<pattern>_pm<5|10> ARGS="--params results/2026-12-29-step2-frustration-controls/unequal/<pattern>_pm<5|10>_params.json --dt 1e-4 --duration 30 --no-gif"
```

- **Parameters.** The no-ramp files are entry 16's solid files with
  `startup_ramp` = 0. The unequal files are entry 16's liquid files with
  each unit's 1.7 V multiplied by 1 + p·x_i, p = 0.05 or 0.10, and x_i
  drawn once, uniform in [−1, 1], by `numpy.random.default_rng(20261229)`:
  x = −0.018, 0.823, 0.816, −0.201, −0.957, 0.676 for A to F, the same
  draw for every pattern. At ±10 % the voltages are 1.697, 1.840, 1.839,
  1.666, 1.537 and 1.815 V, inside the real robots' 0.5 to 2 V. Signs as
  in [entry 15](../2026-12-28-step2-sign-patterns/README.md).
- **Code.** Run on 2026-12-29 on `main` at `a7da046`, with no change to
  the source.
- **Files.** Versioned here: the 12 run JSONs (plus the 90 s one), the
  parameter files, the figures `unequal.png` and `half4_90s.png`, and five
  GIF clips cut around the events (below). The CSVs (24 to 73 MB) and the
  full GIFs stay in `runs/step2_signs_1v7_noramp/` and
  `runs/step2_signs_1v7_unequal/`. The 30 s runs took 22 to 30 min each,
  five or six at a time; the 90 s run 53 min.
- **Scripts.** Local only, in `runs/entry17/`: `figures.py` (numbers and
  figures, `python runs/entry17/figures.py OUT_DIR`) and `replay.sh` (full
  and 8 s GIFs). The clips were replayed from CSV rows cut to a time
  window. Not versioned: a `.py` file enters the repo only through a
  feature branch.
- **GIF clips.** `unequal/same6_pm5_first4s.gif` (the first 4 s),
  `unequal/separate2_pm10_1to5s.gif`, `unequal/separate2_pm5_25to30s.gif`,
  `unequal/same6_pm10_20to30s.gif` and `noramp/half4_90s_34to40s.gif`:
  the time in each frame's title is the run's time.

## Question

Does the start ramp, with its sign hold, stop the solid ring from
locking? And does a little inequality between the units, which a real
ring always has, let the liquid ring heal a frustrated start?

## Key numbers

Measures as defined in [`results/README.md`](../README.md#measures).

**Solid, 1.7 V, no start ramp, 30 s** (entry 16, with the ramp, in
brackets):

| Pattern | Magnet pairs separated (first) | Still separated at 30 s | Largest centre distance | Antiphase share, 5 s windows from 0 to 30 s |
| --- | --- | ---: | ---: | --- |
| `ref` | 0 | 0 | 48.1 mm | 1.00 throughout (the same) |
| `adjacent2` | 6, F-A at 0.225 s (0.830 s) | 1 | 230.7 mm (231.8) | 0.66 0.78 0.71 0.58 0.63 0.64 |
| `separate2` | 6, E-F at 0.535 s (0.850 s) | 1 | 222.8 mm (204.5) | 0.55 0.58 0.58 0.57 0.58 0.59 |
| `half4` | 6, B-C at 0.190 s (0.565 s) | 0 | 54.2 mm (193.6) | 0.43 0.63 0.72 0.77 0.81 0.83 |
| `same6` | 6, A-B at 0.550 s (0.860 s) | 2 | 174.7 mm (48.1) | 0.01 0.03 0.04 0.06 0.07 0.09 |

**Solid `half4`, no ramp, 90 s** (`half4_90s.png`):

- The antiphase share rises to 0.83 at 25 to 30 s, then falls: 0.69,
  0.62, 0.67, 0.70, … down to 0.57 over the last 15 s.
- The C-D pair never reaches antiphase. Over the last 10 s the rotor
  angles of C and D are correlated at +0.96 (in phase); the other pairs
  are at −0.79 to −0.17.
- The shells open by more than 3 mm at C-D at 35.39 s. The ring opens
  and closes again several times until about 48 s, then stays open: the
  largest shell gap swings between about 30 and 90 mm to the end.
- All units oscillate at 1.08 to 1.09 Hz, amplitude 1.03 to 1.09 rad.

**Liquid, 1.7 V on average, unequal |u|, 30 s** (`unequal.png`; equal
|u| from entry 16):

| Pattern | \|u\| | End | Direction changes (most in one sample) | Shell opening (> 3 mm) | Largest shell gap at 30 s |
| --- | --- | --- | --- | --- | ---: |
| `ref` | ±5 %, ±10 % | + − + − + − | 0 | none | 0 |
| `separate2` | equal | − − + − − +, 2 same-sign pairs | 91 (2) | none | 0 |
| `separate2` | ±5 % | + − + − + −, alternating from 27.46 s | 80 (2) | E-F at 27.31 s | 24.9 mm |
| `separate2` | ±10 % | − + − + − +, alternating from 2.39 s | 4 (1) | F-A at 2.18 s | 88.2 mm |
| `same6` | equal | − − − − − −, 6 same-sign pairs | 270 (6) | none | 0 |
| `same6` | ±5 % | + + + + + +, 6 same-sign pairs | 264 (3) | none | 0 |
| `same6` | ±10 % | + + − + − −, 2 same-sign pairs | 199 (2) | C-D at 21.08 s, closed again by 25.3 s | 0 |

## Interpretation

The start ramp is not what keeps the solid ring from locking. Without it
the full voltage acts at once, the pairs separate earlier (0.19 to
0.55 s against 0.57 to 0.86 s), and still no wrong start reaches
antiphase in 30 s. `half4` comes closest: its ring stays nearly closed
and its antiphase share climbs to 0.83. Over 90 s that climb does not
finish. One pair, C-D, stays in phase. The ring breaks there at 35 s and
settles as an open chain around 0.57. Of the differences with Hugo's
entry 13, what remains is that his rotors started in motion, a start
dropped for step 2 (decisions 2026-12-28).

In the liquid state, inequality does break the symmetry. In `same6` the
six units no longer reverse together: at most 3 at once at ±5 %, 2 at
±10 %. But it does not lead to alternation. At ±10 % the ring opens and
closes again, still frustrated. `separate2` does reach alternation, but
only after the ring has opened into a chain, earlier for a larger
inequality (27 s at ±5 %, 2 s at ±10 %). An open chain has no closure
constraint, so it can alternate without the two walls ever meeting.

Taken together with entries 15 and 16, in this model a closed ring with
a frustrated start does not heal while staying whole. It stays
frustrated, or it breaks open and the chain then sorts itself out. Only
the "easy" defects, a wrong unit with wrong neighbours on both sides
(`adjacent2`, `half4` in the liquid state), are corrected in place. The
paper reports that eq. 7 converges on the real robots (Fig. 4A, movie S2)
without saying from which starts. Either their starts were of the easy
kind, or the real robots can rearrange a frustrated pair without
separating it, a mechanism the model would lack. A test on the real
robots, setting a `separate2` start by one-by-one commands, would tell.

## Caveats

- One draw of the inequality, two sizes; one voltage (1.7 V); one dt
  (1e-4 s); one run per case. The direction of the result (break rather
  than heal) holds across all of them, the timings do not.
- Only |u| is unequal. Unequal α (the paper's Fig. 6E) or friction, noise
  in time, and staggered switch-on are not tried.
- 30 s (90 s for one run): a slower healing is not ruled out, but the
  90 s run went the other way.
- The 3 mm shell opening and the magnet separation threshold are
  indicators, not breaking laws.
