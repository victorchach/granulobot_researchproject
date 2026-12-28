# Six-unit ring from five initial sign patterns, liquid and solid states (2026-12-28)

Roadmap step 2 asks whether the ring reaches its synchronised state from
any start. Starting the rotors at rest with the wrong signs needs no code:
in `oscillator` mode the sign of each entry of `target_voltages` sets the
initial direction of that unit. These runs start the 6-unit ring (paper
unit, regular hexagon) from five sign patterns, in the liquid state (eq. 7)
and in the self-oscillating solid state (eq. 2), and add four controls on
the liquid cases that break.

## How it was made

Every run is 30 s at dt = 1e-4 s (the dt = 5e-5 s controls: 10 s), |u| =
3.25 V, `oscillator` mode, one parameter file per run:

```
make sim NAME=step2_signs/<pattern> ARGS="--params results/2026-12-28-step2-sign-patterns/liquid/<pattern>_params.json --dt 1e-4 --duration 30 --no-gif"
make sim NAME=step2_signs_solid/<pattern> ARGS="--params results/2026-12-28-step2-sign-patterns/solid/<pattern>_params.json --dt 1e-4 --duration 30 --no-gif"
make sim NAME=step2_signs_ctrl/<pattern>_noramp ARGS="--params results/2026-12-28-step2-sign-patterns/controls/<pattern>_noramp_params.json --dt 1e-4 --duration 30 --no-gif"
make sim NAME=step2_signs_ctrl/<pattern>_dt5e-5 ARGS="--params results/2026-12-28-step2-sign-patterns/controls/<pattern>_dt5e-5_params.json --dt 5e-5 --duration 10 --no-gif"
```

The patterns give the initial signs of A to F:

| Pattern | Signs | Same-sign neighbour pairs at t = 0 |
| --- | --- | --- |
| `ref` | + − + − + − | 0 (the synchronised start) |
| `adjacent2` | + − + − + + | 2, side by side (E-F, F-A: F is the odd one) |
| `separate2` | + − − + + − | 2, apart (B-C, D-E) |
| `half4` | + + + − − − | 4 (two blocks of three) |
| `same6` | + + + + + + | 6 |

- **Liquid** (`liquid/`): eq. 7 is `oscillator` mode with G = α = 0
  (`docs/model.md`).
- **Solid, provisional** (`solid/`): eq. 2 with G = 1 N·m/rad, α = −0.9
  and `max_torque` = 1 N·m, as in `configs/ring6_oscillating.json`
  (journal entry 8). It is provisional because the step 1b question on
  the pair vibration losses is still open (`docs/decisions.md`,
  2026-12-15), and because the paper drives at 1 or 2 V.
- **Controls** (`controls/`): the two breaking liquid patterns,
  `separate2` and `same6`, without the start ramp (`startup_ramp` = 0) and
  at dt = 5e-5 s.
- **Code.** All runs were made on 2026-12-28 on `main` at `d0907cc`, with
  no change to the source (spec 014 was being written in a separate
  worktree). Specs 014 and 015 leave table runs byte-identical, and the
  parameter files here rerun on `main` at `a0f5fc2` give the first 0.3 s
  of `liquid/separate2` and `solid/half4` byte for byte.
- **Parameter files.** The control files are the ones the runs read. The
  liquid and solid files were rebuilt from each run's JSON, because the
  files the runs read had the same name as their output and were
  overwritten by it. The `origin` text of each file says so.
- **Files.** Versioned here: the 14 run JSONs, the parameter files, the
  figures `signs_first4s.png` and `controls.png`, and the first 4 s of
  each liquid and solid GIF (`<pattern>_first4s.gif`, 2 to 3 MB each). The
  CSVs (8 to 28 MB) and the full 30 s GIFs (12 to 32 MB, made with `make
  replay CSV=...`) stay in `runs/step2_signs*/`. A 30 s run takes about 10
  to 15 min, five at a time.
- **Scripts.** `signs.py` (numbers and figures) and `trim_gif.py` (the
  first 4 s of a GIF, frames unchanged) are kept locally in `runs/entry15/`.
  They are not versioned, because a `.py` file can only enter the repo
  through a feature branch. Run them as
  `python runs/entry15/signs.py runs/step2_signs runs/step2_signs_solid runs/step2_signs_ctrl OUT_DIR`.

## Question

From a start with the wrong signs, does the ring come back to alternating
directions, and does it hold together? Does the answer differ between the
liquid state (eq. 7, a unit follows its own rotor's direction) and the
solid state (eq. 2, a unit oscillates)?

## Key numbers

Measures as defined in [`results/README.md`](../README.md#measures):
same-sign neighbour pairs, magnet pair separation, antiphase share,
neighbour gap.

**Liquid state (eq. 7), 30 s:**

| Pattern | Alternating for good from | Magnet pairs separated (first) | Still separated at 30 s | Largest centre distance |
| --- | ---: | --- | ---: | ---: |
| `ref` | 0 s | 0 | 0 | 48.1 mm |
| `adjacent2` | 0.51 s | 0 | 0 | 48.1 mm |
| `half4` | 0.50 s | 0 | 0 | 48.1 mm |
| `separate2` | 1.89 s | 1 (C-D at 0.890 s) | 1 | 204.0 mm |
| `same6` | never (2 same-sign pairs at 30 s) | 6 (A-B at 0.960 s) | 6 | 222.8 mm |

48.1 mm is two radii plus the initial 50 µm gap: those shells never
open. In `separate2` the C-D shells open by 3 mm at 1.09 s and the ring
becomes a chain. In `same6` the magnets slide out of their pairs first,
and the shells only open by 3 mm at 3.84 s (E-F).

**Solid state (eq. 2, provisional), 30 s:**

| Pattern | Magnet pairs separated (first) | Still separated at 30 s | Antiphase share at a pair | Largest centre distance |
| --- | --- | ---: | --- | ---: |
| `ref` | 0 | 0 | 0.998 at every pair | 48.1 mm |
| `adjacent2` | 3 (F-A at 0.385 s) | 1 | 0.13 to 0.75 | 175.7 mm |
| `separate2` | 6 (B-C at 0.565 s) | 4 | 0.14 to 0.81 | 302.6 mm |
| `half4` | 6 (E-F at 0.340 s) | 1 | 0.24 to 0.85 | 221.5 mm |
| `same6` | 6 (A-B at 0.460 s) | 1 | 0.03 at every pair | 51.8 mm |

- `ref` oscillates at 0.847 Hz with an amplitude of 1.31 rad, ⟨S_max⟩ =
  1.223 rad. Entry 8, at the prototype's dimensions, gave ±1.3 rad at
  3.25 V too.
- In the first 4 s the antiphase share stays close to its value at t = 0:
  0.67 for `adjacent2`, 0.67 falling to 0.55 for `separate2`, 0.33 for
  `half4` and 0 for `same6` (`signs_first4s.png`, top right). The magnets
  of the out-of-phase pairs are pulled apart and back together every half
  cycle (bottom right).
- `same6` oscillates in phase (0.881 Hz, amplitude 1.25 rad): its shells
  stay within 4 mm of contact while its magnets slide.

**Controls (liquid):**

| Run | Magnet pairs separated (first) | Alternating for good from |
| --- | --- | ---: |
| `separate2` (reference) | 1 (C-D at 0.890 s) | 1.89 s |
| `separate2`, no ramp | 1 (C-D at 0.845 s) | 1.83 s |
| `separate2`, dt = 5e-5 s (10 s) | 1 (C-D at 0.915 s) | 1.93 s |
| `same6` (reference) | 6 (A-B at 0.960 s) | never |
| `same6`, no ramp | 6 (A-B at 0.905 s) | never |
| `same6`, dt = 5e-5 s (10 s) | 6 (A-B at 0.960 s) | never |

The same pair separates first in every control, within 0.06 s of the
reference (`controls.png`). Where the pieces end up differs (`same6`
keeps 6, 3 or 5 pairs apart at the end).

## Interpretation

In the liquid state, eq. 7 corrects a wrong sign. A unit whose rotor is
driven backwards by its neighbours takes the new direction as its own. A
single odd unit (`adjacent2`) or two blocks (`half4`) flip as soon as the
ramp ends (0.50 to 0.51 s), and the ring holds for 30 s. Two separate
same-sign pairs (`separate2`) do not resolve in time: the C-D pair, held
between them, separates at 0.89 s and the ring opens into a chain, which
then alternates (1.89 s). Why that pattern breaks a pair and `half4` does
not is not analysed here. With every unit the same (`same6`), nothing
tells a unit to flip: the magnets slide out of all six pairs and the ring
falls apart.

In the solid state, eq. 2 does not correct a wrong phase. Each unit keeps
the phase it started with, so the share of pairs in antiphase stays where
it started, and the out-of-phase pairs are pulled apart every half cycle.
Only the synchronised start holds. `same6` ends up as an in-phase ring
whose shells stay in contact but whose magnet pairs no longer hold.

The controls show that the breaks of the liquid state do not come from
the start ramp or from the time step.

For step 2, then: the liquid state recovers from one or two wrong units,
but not from every pattern, and the solid state at 3.25 V recovers from
none. Hugo's entry 13 (eq. 2 at 1.7 V, random phases, lock after 11.7 s)
suggests that a weaker drive and rotors that start moving may change the
solid-state answer.

## Caveats

- 3.25 V, the project's choice since 2026-12-01; the paper drives at 1 or
  2 V. The solid state is provisional (see above).
- Only the signs differ between runs: every rotor starts at rest at angle
  0. Random initial angles and speeds need a spec (roadmap step 2).
- Five hand-picked patterns, one run each, one dt for the 30 s runs (the
  dt = 5e-5 s controls cover the first 10 s of the two breaking liquid
  cases only).
- The separation threshold (initial magnet distance + 3 mm) is an
  indicator, not a breaking law. A separated pair can come back together,
  so the table also gives the count still separated at the end.
- The figures cover the first 4 s. What happens later (where the pieces
  go) is in the full GIFs and CSVs, which are local.
