# Liquid ring of 6 from given layouts: it settles into two triangles (2026-12-16)

Spec 011 lets a run start the units from a file of centres (`--layout`).
These four runs start the liquid ring of 6 (alternating ±3.25 V, paper
unit) from deformed hexagons and follow its shape for 2 to 4 minutes. The
question was whether the ring relaxes back to the regular hexagon, and how
fast.

## How it was made

All four runs use the liquid-ring parameters and one layout file each,
at dt = 1e-4 s, without GIF:

```
make sim NAME=spec011/converge_squashed ARGS="--params configs/ring6_alternating.json --layout results/2026-12-16-layout-convergence/layout_ring6_squashed.json --dt 1e-4 --duration 180 --no-gif"
make sim NAME=spec011/converge_messy    ARGS="--params configs/ring6_alternating.json --layout results/2026-12-16-layout-convergence/layout_ring6_messy.json --dt 1e-4 --duration 240 --no-gif"
make sim NAME=spec011/converge_messy2   ARGS="--params configs/ring6_alternating.json --layout results/2026-12-16-layout-convergence/layout_ring6_messy2.json --dt 1e-4 --duration 240 --no-gif"
make sim NAME=spec011/hold_twotriangles ARGS="--params configs/ring6_alternating.json --layout results/2026-12-16-layout-convergence/layout_ring6_twotriangles.json --dt 1e-4 --duration 120 --no-gif"
```

- **Code.** The runs were made on 2026-12-16 on branch
  `feature/011-initial-layout`, with an uncommitted working tree. Commit
  `2641a02` recorded that code unchanged: no source file changed after
  the first run started. The runs read their layout from `runs/spec011/`;
  the copies here hold the same centres, and only their `origin` text was
  rewritten.
- **Layouts.** All are equilateral hexagons of paper units (side 2R +
  initial gap = 48.05 mm), counterclockwise, already coupled, so the snap
  moves no unit by more than 0.6 µm.

| Layout | Start | Interior angles at A to F (°) |
| --- | --- | --- |
| `layout_ring6_squashed.json` | centrally symmetric hexagon squashed along y | 142.5, 142.5, 75, 142.5, 142.5, 75 |
| `layout_ring6_messy.json` | regular hexagon, each centre moved by up to 16 mm at random (seed 282), then snapped | 110.4, 136.1, 74.0, 189.8 (concave), 76.0, 133.6 |
| `layout_ring6_messy2.json` | the same with seed 145 | 156.1, 63.7, 179.6, 93.7, 118.9, 108.0 |
| `layout_ring6_twotriangles.json` | built on purpose: 100° at A, C, E and 140° at B, D, F | 100, 140, 100, 140, 100, 140 |

- **Files.** Versioned here: the four run JSONs, the layouts, the figure
  `convergence.png`, three GIFs and the scripts in `analysis/`. The CSVs
  (100 to 190 MB each) stay in `runs/spec011/`; the commands above make
  them again. Each run took 80 min (180 s) to 170 min (240 s) of computing,
  with two or three runs sharing the machine.
- **Figure.** `python results/2026-12-16-layout-convergence/analysis/figures.py
  results/2026-12-16-layout-convergence/convergence.png runs/spec011/converge_squashed
  runs/spec011/converge_messy runs/spec011/converge_messy2 runs/spec011/hold_twotriangles`
  draws it and prints every number below.
- **GIFs.** `analysis/convergence_gif.py RUN 20 OUT.gif "Title"` made the
  three ×20 GIFs (one frame per simulated second, plus the signed interior
  angles against time). The hold run has no GIF: nothing moves.

## Question

Spec 011 was first shown on a short 2 s run, where the ring barely moved.
Does a deformed liquid ring relax to the regular hexagon given minutes, and
with what time constant? Step 2 of the roadmap needs a convergence
criterion, so this also tests whether "distance to the regular hexagon"
can be that criterion.

## Key numbers

Measures as defined in [`results/README.md`](../README.md#measures):
signed interior angle, distance to the regular hexagon, distance to the
two-triangle shapes, triangle mean side and spread, relaxation time τ
(fitted on the distance to the two-triangle shapes from 5 to 60 s), drift.

| Run | Duration | Angles at the end (°) | Distance to the regular hexagon, start → end | Distance to the two-triangle shapes, start → end | Below 1° at | τ |
| --- | --- | --- | --- | --- | --- | --- |
| squashed | 180 s | 120.4, 120.5, 119.1, 120.4, 120.5, 119.1 | 45.0° → 0.89° | 45.0° → 0.88° | 173 s | 40.5 s |
| messy | 240 s | 87.2, 152.8, 87.2, 152.9, 87.1, 152.9 | 69.8° → 32.9° | 30.3° → 0.09° | 103 s | 30.3 s |
| messy2 | 240 s | 151.1, 88.8, 151.2, 88.8, 151.2, 88.8 | 59.6° → 31.2° | 33.3° → 0.04° | 103 s | 29.0 s |
| two triangles | 120 s | 100.1, 139.8, 100.1, 140.0, 100.0, 139.9 | 20.0° → 20.0° | 0.00° → 0.07° | from the start | none |

The triangles A-C-E and B-D-F (mean side, then the spread between their
three sides):

| Run | A-C-E mean side | A-C-E spread | B-D-F mean side | B-D-F spread |
| --- | --- | --- | --- | --- |
| squashed | 80.2 → 83.1 mm | 32.5 → 0.58 mm | 80.2 → 83.1 mm | 32.5 → 0.58 mm |
| messy | 91.1 → 93.3 mm | 7.4 → 0.03 mm | 65.3 → 66.2 mm | 21.1 → 0.07 mm |
| messy2 | 66.2 → 67.2 mm | 27.0 → 0.03 mm | 91.0 → 93.0 mm | 13.4 → 0.01 mm |
| two triangles | 90.3 → 90.2 mm | 0 → 0.03 mm | 73.6 → 73.6 mm | 0 → 0.05 mm |

In all four runs:

- the rotor directions alternate on 100 % of the samples after the start
  ramp (23 900 to 47 900 samples);
- the neighbour distance stays between 47.997 and 47.998 mm (shells in
  contact);
- the drift stays below 2.5 mm (0.72, 1.18, 2.46 and 0.03 mm).

The distance to the two-triangle shapes falls along a straight line on the
log scale and then levels off near 0.05 to 0.1°. The hold run climbs to the
same level from 0, so this floor is the noise of the model, not part of the
relaxation.

## Interpretation

The ring does not relax to the regular hexagon. It relaxes to a shape where
the units A, C, E sit on an equilateral triangle and B, D, F on another one,
which makes neighbouring interior angles add up to 240°. This is a family
of shapes with one free parameter, the ratio of the two triangles' sizes.
The regular hexagon is the member where the two triangles are equal.

- The squashed start is centrally symmetric, so its two triangles stay
  equal and it lands on the regular hexagon. That is why this run alone
  suggested the ring regularises.
- The two random starts land far from the regular hexagon (about 32° away)
  but within 0.1° of a two-triangle shape. Each triangle keeps roughly the
  size it had at the start: the big one grows by about 2 mm, the small one
  by about 1 mm, while their spread falls from 7 to 27 mm down to below
  0.1 mm.
- Which triangle ends up larger depends on the start, not on the voltage
  sign: A-C-E (+3.25 V) is the larger one in the messy run and the smaller
  one in messy2.
- A ring started exactly on a two-triangle shape stays there for 120 s
  (the angles move by less than 0.2°). Nothing pushes it toward the
  regular hexagon, so these shapes are neutral equilibria.

So in this model the liquid state forgets everything about its start
except one number, the size ratio of the two triangles. Why the two
triangles become equilateral, and why their size ratio is free, is not
yet understood.

For step 2, the distance to the regular hexagon cannot serve as the
convergence criterion of the liquid state: it plateaus at 31 to 33° in runs
that have stopped changing. The distance to the two-triangle shapes does
converge, with τ = 29 to 41 s in these runs.

## Caveats

- **Time step.** Only checked on the squashed start, over 20 s: the
  distance to the regular hexagon reaches 20.16° at dt = 1e-4 s and
  20.62° at dt = 5e-5 s (2 %), with the same drift (0.60 mm). Local runs
  only: `runs/spec011/long_squashed` and `runs/spec011/squashed_dt5e5_20s`.
  The two random starts were not rerun at a smaller dt.
- **One voltage, one ring.** ±3.25 V and 6 units only. The eq. 7 control
  (`--mode oscillator --gain 0 --alpha 0`) gave the same 20 s run as fixed
  voltages (`runs/spec011/long_squashed_eq7`, local), because no rotor
  reverses in the liquid state; it was not run for minutes.
- **Neutral family.** Since nothing restores the size ratio, small effects
  absent from the model (noise, uneven units, the real support) could make
  the real ring drift along the family, or pick one member. The real ring
  may end up regular, two-triangle, or neither.
- **Starts.** All four starts are already coupled equilateral hexagons.
  Starts with broken pairs, units out of contact or non-alternating rotor
  directions were not tried.
- **Real robots.** The motor voltage and friction values are the same
  estimates as in the earlier liquid runs, and there is no measurement of
  the real ring's shape over minutes to compare with.
