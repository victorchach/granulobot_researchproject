# Frustration tests: wrong signs, unequal motors, odd ring, 20 s each (2026-11-30)

Three runs built to make the liquid state fail. Each one breaks a condition
that the reference ring of 6 (alternating ±3.25 V, journal entries 2 to 5)
satisfies exactly. They are compared with the first 20 s of the 60 s
reference run in [`2026-11-24-ring6-alternating/`](../2026-11-24-ring6-alternating/).

## How it was made

```
make sim NAME=tests/ring6_wrong_sign ARGS="--units 6 --voltages 3.25 3.25 -3.25 3.25 -3.25 -3.25 --dt 1e-4 --duration 20"
make sim NAME=tests/ring6_unequal ARGS="--units 6 --voltages 3.74 -2.93 3.41 -2.76 3.58 -3.09 --dt 1e-4 --duration 20"
make sim NAME=tests/ring5_alternating ARGS="--units 5 --voltages 3.25 -3.25 3.25 -3.25 3.25 --dt 1e-4 --duration 20"
```

The three runs started together on 2026-11-30 at 10:55 on `main` at
`35648a0`, with no code change in the working tree. The simulator code in
`src/` has not changed since `1b3d045` (spec 006). They ran in parallel and
took 9 to 12 min of wall time each, about 20 s of CPU per simulated second.
All other parameters are the defaults, as in the reference ring.

The unequal magnitudes of the second run are 3.25 V multiplied by 1.15,
0.90, 1.05, 0.85, 1.10 and 0.95: a fixed spread of up to ±15 %, chosen by
hand, not drawn at random.

| File | What it is | Made by |
| --- | --- | --- |
| `ring6_wrong_sign.json`, `ring6_unequal.json`, `ring5_alternating.json` | parameters, assumptions, summary | the simulator |
| `ring6_wrong_sign.gif`, `ring6_unequal.gif`, `ring5_alternating.gif` | the full 20 s, 25 fps | the simulator |
| `*_frames.png` | six frames of each GIF (0.4, 1, 2, 5, 10, 20 s) | script, from the GIF |
| `comparison.png` | for the reference and the three runs: body speeds, slip at each neighbour contact (0.2 s moving average) and neighbour gaps, over 20 s | plotting script, from the CSVs |

Not versioned:

- the three CSVs (12 to 15 MB each). Rerun the commands above to get them back.
- the plotting script, a scratch script outside the repo, as for the earlier
  runs.

The measures (body speed, opposite directions at a pair, rotor sum, slip,
neighbour gap, drift) are defined in [`../README.md`](../README.md#measures).
"After the start ramp" means t > 0.6 s here.

## Question

Everything so far looked perfect: the alternating ring of 6 rolls like a
gear train, and Hugo's runs with 12 units and with a 2 × 3 rectangle also
synchronised. Does the simulator ever produce disorder, or does it smooth
everything out? We gave it three situations where the alternating state
cannot be perfect:

1. **Wrong signs**: + + − + − − on the ring of 6. A and B are pushed the same
   way, and so are E and F, so their rims must rub.
2. **Unequal motors**: alternating signs, but magnitudes that differ by up
   to ±15 %, as real motors would. Gears that roll without slipping force
   equal speeds, so the motors fight each other.
3. **Odd ring**: 5 units with alternating biases. Around an odd loop, two
   neighbours (E and A) are pushed the same way, as in the triangle of
   entry 1.

## Key numbers

After the start ramp, over 0.6 to 20 s unless stated.

| | Reference (6, ±3.25 V) | Wrong signs | Unequal motors | Odd ring (5) |
| --- | --- | --- | --- | --- |
| Opposite directions at each pair | 1.00 at all 6 | AB 0.01, EF 0.10, FA 0.90, others 1.00 | 1.00 at all 6 | 1.00 at 4, EA 0.00 |
| Mean body speed | 2.967 rad/s | 0.03 to 0.12 rad/s after 3 s | 2.95 to 3.11 rad/s | 2.73 to 2.82 rad/s |
| Sum of the rotor speeds (mean) | 0.0002 rad/s | −0.13 rad/s | 0.44 rad/s | 2.72 rad/s |
| Mean slip, rolling contacts | 0.1 mm/s or less | about 0.1 mm/s (BC, CD, DE) | 0.2 to 0.3 mm/s | 0.01 to 0.02 mm/s (BC, CD, DE) |
| Mean slip, rubbing contacts | none | AB 7.1, EF 5.6 mm/s | DE 4.2 mm/s (up to 20 mm/s at the end) | EA 193 mm/s, AB 2.9 mm/s |
| Largest neighbour gap | 0.05 mm (start) | **70 mm (FA, the ring opens)** | 0.05 mm (start) | 0.05 mm (start) |
| Magnet pairs | all in contact on 100 % of samples | F active / A free separates at 0.69 s | **D active / E free separates at 12.9 s** (up to 50.6 mm apart); the others stay within 0.9 mm, in contact on 1 to 5 % of samples | all stay within 0.9 mm, in contact on 0.6 to 2 % of samples |
| Drift of the centroid at 20 s | 0.094 mm | 8.8 mm | 1.9 mm | 5.3 mm |
| Largest shell overlap | 1.3 µm | 7.3 µm | 1.3 µm | 4.6 µm |

No NaN in any CSV.

### Wrong signs

- During the ramp the bodies jerk between −7 and +4.6 rad/s. The magnet pair
  F active / A free separates at 0.69 s. The gap F-A passes 3 mm at 0.92 s
  and reaches 70 mm by 1.7 s: the ring has opened into a chain.
- The chain folds into a compact cluster. Units that were not neighbours
  touch: A-C, B-D, C-F (overlaps of a few µm in the summary).
- From 3 s on, the cluster is almost stuck: the bodies turn at 0.03 to
  0.12 rad/s, against 3 rad/s in the reference, and this does not change up
  to 20 s. The rims of A and B keep rubbing slowly.

### Unequal motors

- The directions alternate on every sample, and the bodies keep turning at
  about 3 rad/s. But the rotor sum is 0.44 rad/s, not 0.
- Until about 13 s every contact rolls. The magnets of each pair hover
  within 0.9 mm of each other instead of resting in contact, as in the
  reference at the same time step.
- The distance between D's active magnet and E's free magnet grows from
  8.5 mm at 5 s to 9.9 mm at 12 s. At 12.9 s it passes 11 mm (the
  detachment threshold) and reaches 50 mm by 16 s: D's active rotor has
  left the magnetic notch. The shells of D and E still touch (gap below
  2 µm).
- From then on the contact D-E slips, more and more: 4.2 mm/s on average,
  about 20 mm/s over the last 2 s. E speeds up to 3.39 rad/s while D stays
  at 2.97 rad/s. The other five contacts keep rolling.
- The run had not settled at 20 s.

### Odd ring

- From 1 s on the ring sits in a steady, frustrated state. Four contacts
  roll. At E-A the two rims run in opposite directions and rub at 193 mm/s
  for the rest of the run. AB slips a little (2.9 mm/s).
- The bodies turn at 2.73 to 2.82 rad/s, slower than the 2.97 rad/s of the
  hexagon: the rubbing contact loads every motor.
- The pentagon deformed during the ramp, until B touched E.

## Interpretation

- The simulator does not smooth disorder out. When the biases are not
  compatible with rolling, it produces rubbing contacts, broken magnet
  pairs, jamming and large drifts. The clean liquid state of entries 2 to 5
  comes from alternating biases on an even ring, which is exactly what lets
  every rim roll on its neighbour. Hugo's 12-unit ring and 2 × 3 rectangle
  are made of even loops too, so they synchronise for the same reason.
- The three failures differ:
  - with wrong signs the rubbing rims resist more than the motors can
    push. With μ = 0.6 and about 12 N of magnetic pull, the friction torque
    at a rim is about 0.6 × 12 × 0.035 ≈ 0.25 N·m, above the 0.1 N·m motor
    cap. One magnet pair gives way first, then the chain jams;
  - with unequal motors the ring absorbs the mismatch for about 13 s.
    Then one rotor leaves its magnetic notch, and the mismatch ends up in
    one slipping contact;
  - on the odd ring the frustration is confined to one contact from the
    start, and the rest of the ring stays a gear train.
- None of these runs shows the slow "breathing" seen on the real robots
  when they are out of sync. Possible reasons: no noise, identical
  friction everywhere, and open-loop biases instead of the closed-loop
  controller of eq. 7.

## Caveats

- dt = 1e-4 s. The magnet contact is not converged at that step (entry 5),
  so the moments the F-A and D-E pairs give way are not reliable.
- 20 s only. The unequal-motor run was still changing at the end.
- One spread of magnitudes, one wrong-sign pattern, one odd size. No
  statistics.
- The start is the ideal ring, and the parameters are prototype estimates
  (`docs/model.md`).
- The rim friction is uniform (μ = 0.6). Hugo's contact-dependent friction
  (spec 007, on hold) could change the rubbing contacts, which is where it
  matters.
