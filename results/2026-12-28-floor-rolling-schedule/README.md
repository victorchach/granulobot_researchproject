# Six-unit ring rolling on a level floor with a voltage schedule (2026-12-28)

Hugo's floor roll (journal entry 12, 2026-12-17) rerun from `main`. Spec
014 brought the floor scene and spec 015 the voltage schedule, so the
timed drive that ran through a one-off driver on Hugo's branch is now a
`--params` file.

## How it was made

```
make sim NAME=ring6_roll ARGS="--params configs/ring6_floor_rolling.json"
make sim NAME=spec015/roll_200us ARGS="--params configs/ring6_floor_rolling.json --dt 2e-4 --no-gif"
```

- **Parameters.** [`configs/ring6_floor_rolling.json`](../../configs/ring6_floor_rolling.json):
  `floor` scene, `mu_floor` = 0.3 (an estimate), paper unit, `voltage`
  mode, 6 s at dt = 1e-4 s, start ramp 0.5 s. The schedule has six phases
  of ±1.7 V with two opposite units at 0 V, switching at 0.85, 1.90,
  2.95, 4.00 and 5.05 s (Hugo's sequence). The second run only changes
  dt to 2e-4 s.
- **Code.** The 100 µs run was made on 2026-12-28 on branch
  `feature/015-voltage-schedule`, with an uncommitted working tree. Commit
  `dc5a1ed` (merged into `main` as `9775196`) recorded that code
  unchanged. The 200 µs run was made earlier the same day, before the
  review fixes of spec 015, which only added input checks, warnings, tests
  and docs. A 100 µs run made at the same time gave a CSV byte-identical
  to `ring6_roll.csv`.
- **Files.** Versioned here: `ring6_roll.json`, `ring6_roll.csv` (4.9 MB),
  `ring6_roll.gif`, `ring6_roll_200us.json` and the figure `roll.png`.
  The 200 µs CSV stays in `runs/spec015/`, and the second command above
  makes it again. Each run takes about 3 min.
- **Figure.** `roll.png` was drawn by a scratch script that is not
  versioned yet: a `.py` file can only enter the repo through a feature
  branch. It follows the definitions of the "Measures" section of
  [`results/README.md`](../README.md#measures) (centre-of-mass travel,
  on the floor, standstill), and every number below can be checked from
  the CSV with them.

## Question

Does Hugo's six-phase schedule roll the ring from `main` as it did on his
branch, with the same travel? And what does the roll look like phase by
phase: which units carry the ring, and when it moves?

## Key numbers

Measures as defined in [`results/README.md`](../README.md#measures).

| | dt = 100 µs | dt = 200 µs | Hugo, entry 12 (100 / 200 µs) |
| --- | ---: | ---: | ---: |
| Centre-of-mass travel at 6 s | +228.5 mm | +232.4 mm | +227.8 / +232.4 mm |
| Travel from the end of the ramp (0.5 s) | +215.7 mm | +219.6 mm | |
| Mean speed after the ramp | 39.2 mm/s | 39.9 mm/s | |
| Smallest rim clearance | −3.9 µm | −14.2 µm | |

- No magnet pair separates: every pair `stays_close` in the summary.
- At dt = 200 µs the travel is Hugo's to 0.1 mm. At 100 µs it is 0.3 %
  above his. The switch rule of spec 015 and Hugo's driver can put a
  switch one step (0.1 ms) apart, and a 6 s roll with landings amplifies
  that shift a little. The two time steps differ by 1.7 %.

Travel per phase at 100 µs (centre of mass, mm) and the units on the
floor at the end of each phase:

| Phase | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Time (s) | 0–0.85 | 0.85–1.90 | 1.90–2.95 | 2.95–4.00 | 4.00–5.05 | 5.05–6.00 |
| At 0 V | A, D | A, D | B, E | B, E | C, F | C, F |
| Travel (mm) | +39.3 | +34.3 | +47.0 | +33.2 | +52.6 | +21.3 |
| On the floor at its end | B, C | B, C | B, C, D | C, D | D, E | D, E |

The support moves one unit along the ring every two phases. A and B
start on the floor. C lands at 0.84 s, D at 2.51 s and E at 4.50 s, while
A leaves at 1.21 s, B at 3.23 s and C at 4.29 s. After three landings the
ring stands on D and E: half a turn. F never touches the floor.

Standstills (speed below 5 mm/s for at least 0.2 s): 0.94–1.18 s,
2.62–3.20 s (across the 2.95 s switch) and 4.69–5.25 s (across the 5.05 s
switch), about 1.3 s out of 6. The 200 µs run has the same landings
and departures within 0.04 s, and its standstills are 0.97–1.18 s,
2.69–3.22 s and 5.01–5.26 s.

## Interpretation

The roll runs on two kinds of phase. In phases 1, 3 and 5 the ring tips
forward until the next unit lands (C, D, then E). In phases 2, 4 and 6
the new pattern sets it moving again from the pose where it landed. Each
landing is followed by a standstill. The ring has reached a pose that the
current drive holds, and it waits for the next switch. In phases 3 and
5 the landing comes about 0.4 to 0.55 s before the switch, so a fixed
timing leaves the ring standing for about a fifth of the run. Switching on the landing itself
(the detection Hugo worked on in entry 12, which waits for spec 013) or
earlier would roll faster.

The travel is not a slow drift. The centre of mass moves in bursts of
up to 0.23 m/s (phase 5, from finite differences of `com_x_m`).

## Caveats

- One floor friction (`mu_floor` = 0.3, an estimate, not measured on the
  real floor) and one drive amplitude (1.7 V).
- Open-loop timing, taken from Hugo's trial and error: it is not tuned for
  this model, and nothing here says the real ring would roll with it.
- Half a turn in 6 s. The run does not show that the roll keeps going
  over a full turn. That would need the schedule to continue, with the
  pattern shifted by one unit every two phases.
- Two time steps only. They agree to 1.7 % on the travel, and the
  landings and standstills are the same.
- The rims sink up to 14 µm into the floor at 200 µs (4 µm at 100 µs):
  the NSC contact with compliance, small next to R = 24 mm.
