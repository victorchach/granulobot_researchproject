# The five initial sign patterns at 1.7 V, liquid and solid states (2026-12-29)

Journal entry 15 ran five initial sign patterns of the 6-unit ring at
3.25 V. That voltage is outside the 0.5 to 2 V range the real robots are
usually driven at (Victor, 2026-12-29; `docs/decisions.md`). These runs
repeat the ten runs of entry 15 at 1.7 V, which is inside that range and
is the voltage of Hugo's entry 13. Everything else is the same.

## How it was made

```
make sim NAME=step2_signs_1v7/<state>_<pattern> ARGS="--params results/2026-12-29-step2-sign-patterns-1v7/<state>/<pattern>_params.json --dt 1e-4 --duration 30 --no-gif"
```

with `<state>` = `liquid` or `solid` and `<pattern>` = `ref`,
`adjacent2`, `separate2`, `half4` or `same6` (signs as in
[entry 15](../2026-12-28-step2-sign-patterns/README.md)). 30 s at
dt = 1e-4 s, start ramp 0.5 s, `oscillator` mode. Liquid: G = α = 0
(eq. 7). Solid: G = 1 N·m/rad, α = −0.9, `max_torque` = 1 N·m (eq. 2).

- **Parameter files.** Entry 15's files with each target set to ±1.7 V
  (same signs). These are the files the runs read.
- **Code.** Run on 2026-12-29 on `main` at `49c6e51`, with no change to
  the source.
- **Files.** Versioned here: the 10 run JSONs, the parameter files, the
  figure `signs_first4s.png` and the first 4 s of each GIF
  (`<pattern>_first4s.gif`). The CSVs (23 to 28 MB) and the full 30 s GIFs
  (11 to 20 MB, made with `make replay CSV=...`) stay in
  `runs/step2_signs_1v7/`. Ten runs took about 40 min, five at a time.
- **Scripts.** Local only, in `runs/entry16/signs.py` (entry 15's script
  with the voltage read from the run and the controls made optional) and
  `runs/entry15/trim_gif.py`. Not versioned: a `.py` file enters the repo
  only through a feature branch. Run as `python runs/entry16/signs.py
  LIQUID_DIR SOLID_DIR - OUT_DIR`, with the runs named `ref.csv`,
  `ref.json`, ... in each directory.

## Question

Do the breaks of entry 15 come from the voltage? At a voltage the real
robots use, do the wrong starts recover, stay broken, or fall apart?

## Key numbers

Measures as defined in [`results/README.md`](../README.md#measures).

**Liquid state (eq. 7), 30 s at 1.7 V** (entry 15 at 3.25 V in brackets):

| Pattern | Alternating for good from | Magnet pairs separated | Still separated at 30 s | Largest centre distance |
| --- | ---: | --- | ---: | ---: |
| `ref` | 0 s (0 s) | 0 (0) | 0 | 48.1 mm (48.1) |
| `adjacent2` | 0.57 s (0.51 s) | 0 (0) | 0 | 48.1 mm (48.1) |
| `half4` | 0.53 s (0.50 s) | 0 (0) | 0 | 48.1 mm (48.1) |
| `separate2` | never: 2 same-sign pairs at 30 s (1.89 s, as a chain) | 2, first F-A at 1.345 s (1) | 0 (1) | 48.1 mm (204.0) |
| `same6` | never: 6 same-sign pairs (never) | 0 (6) | 0 (6) | 48.1 mm (222.8) |

- No shell pair opens in any liquid run: 48.1 mm is two radii plus the
  initial 50 µm gap.
- `same6`: the rotors turn at 1.13 rad/s relative to their shells over
  the last 5 s, and the shells stand still (mean |body speed| below
  0.01 rad/s). The magnet pair distance swings between about 12 and
  14 mm and stays below the separation threshold.
- `separate2` ends with the directions − − + − − + (A to F). Its magnet
  pairs cross the threshold twice in the first 4 s and come back.
  Its shells turn at about 1.0 rad/s against 1.6 rad/s for `ref`.

**Solid state (eq. 2), 30 s at 1.7 V:**

| Pattern | Magnet pairs separated (first) | Still separated at 30 s | Antiphase share at a pair | Largest centre distance |
| --- | --- | ---: | --- | ---: |
| `ref` | 0 | 0 | 0.997 at every pair | 48.1 mm |
| `adjacent2` | 6 (F-A at 0.830 s) | 1 | 0.31 to 0.86 | 231.8 mm |
| `separate2` | 5 (E-F at 0.850 s) | 1 | 0.12 to 0.92 | 204.5 mm |
| `half4` | 6 (E-F at 0.565 s) | 1 | 0.45 to 0.92 | 193.6 mm |
| `same6` | 6 (A-B at 0.860 s) | 3 | 0.05 at every pair | 48.1 mm |

- `ref` oscillates at 1.051 Hz with an amplitude of 0.95 rad, ⟨S_max⟩ =
  0.701 rad. At 3.25 V it was 0.847 Hz and 1.31 rad.
- The antiphase share over successive 5 s windows (0.5 to 5.5 s, then
  every 5 s) does not settle at 1 for any wrong start: `adjacent2` 0.66
  falling to 0.43, `separate2` 0.56 rising to 0.70, `half4` 0.38 rising
  to 0.79 then 0.64, `same6` 0.01 to 0.09.
- `same6` oscillates in phase at 1.153 Hz; its shells stay in contact
  while its magnets slide.

## Interpretation

In the liquid state, the lower voltage removes the breaks. The ring
stays closed from every start. The starts that eq. 7 corrected at
3.25 V (one odd unit, two blocks) are corrected the same way, just after
the ramp. The two that broke at 3.25 V now settle into a state that
holds together but is not the synchronised one. In `same6` the rotors
turn inside still shells and drag the neighbours' free magnets along
with them. In `separate2` two neighbour pairs keep the same direction.
In 30 s neither returns to alternation. For these two starts the model
does not show the convergence the paper reports for eq. 7 (Fig. 4A,
movie S2), whose starts are not specified.

In the solid state, the voltage changes the cycle (faster, smaller) but
not the outcome. Only the synchronised start holds. The out-of-phase
pairs still separate 0.57 to 0.86 s into the run, and three of the four
rings come apart (`same6` stays in contact, in phase).
So the voltage alone does not explain why Hugo's entry 13 locked into
antiphase at 1.7 V. What still differs is that his rotors started in
motion (a start dropped for step 2, decisions 2026-12-28) and that his
runs had no start ramp. Our ramp holds every unit's sign for 0.5 s, which
a real switch-on may not do.

## Caveats

- One voltage in the real range (1.7 V). The paper's Fig. 6D hysteresis
  says the solid-state answer can change with |u|; 0.5 to 2 V is not
  swept.
- The 0.5 s start ramp with its sign hold is a model choice. A run
  without it is the next control.
- 30 s, one run per pattern, one dt (1e-4 s). The breaks at 3.25 V were
  checked at dt = 5e-5 s in entry 15; these runs were not.
- Rotors start at rest and only the signs change. Which sign pattern a
  real start gives depends on the firmware, which is not known yet.
- The separation threshold (initial magnet distance + 3 mm) is an
  indicator, not a breaking law.
