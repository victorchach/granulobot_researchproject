# Rolling a six-unit ring on a level floor, 2026-12-17

Can the ring transfer support from A/B to B/C and keep going? With a
timed voltage sequence it reaches D/E in 6 s. The centre of mass moves
**227.8 mm right**. The motors follow a clock throughout.

[Watch the roll](verified/roll_100us.gif) · [Compare drives](rolling_summary.png) ·
[Sensor estimates](accelerometer/README.md) · [Measure definitions](../README.md#measures)

## What moved

| Integration step | Travel | Compute time | Files |
| --- | ---: | ---: | --- |
| 100 µs | +227.8 mm | 21 min 39 s | [CSV](verified/roll_100us.csv), [JSON](verified/roll_100us.json) |
| 200 µs | +232.4 mm | 14 min 19 s | [CSV](verified/roll_200us.csv), [JSON](verified/roll_200us.json) |

At 100 µs the first rim clearances at or below 20 µm occur at 0.845 s
for C, 2.515 s for D and 4.500 s for E. The largest sampled shell overlap
is 13.6 µm. The largest paired magnet gap is 1.64 mm, below the 3.05 mm
indicator. The two travel estimates differ by 2%. Both cover half a turn.
Longer rolls, different surfaces and the real robots remain untested here.

## Does a shock identify the landing unit?

At 0.845 s, C registers an estimated 3.46 g. D and E register 3.32 and
3.35 g with 42 and 48 mm of clearance. The shock propagates through the ring.
The [first impact](accelerometer/first_impact.png) shows why magnitude alone
is ambiguous. The estimates assume a sensor 5 mm off centre and require
the next sample, 5 ms later. No sensor controls the motors in these runs.

The [December 22 analysis](accelerometer/README.md) used 30 stored trials.
On December 27 we checked whether a gyroscope could help. For each sample
above 3 g, sum the preceding 400 ms of shell angular velocity times the
sample interval. Round the sample count to the nearest integer and exclude
the peak sample. C, D and E turned −84.1°, −6.7° and −7.3° before C landed.

| Rule applied to the 144 samples above 3 g | First arrivals matched out of 46 | Other samples retained |
| --- | ---: | ---: |
| Magnitude alone | 33 | 110 |
| Apparent acceleration direction changed by more than +30° | 33 | 16 |
| Absolute net shell rotation above 30° | 33 | 17 |
| Both checks | 33 | 14 |

[Per-sample checks](accelerometer/gyro_check.csv) include the rotation
estimate and the label. A match is within ±10 ms of the same unit's first
arrival. Count each arrival once, and other samples individually. These
numbers describe the trials used to choose the rules. No held-out trials
were used. The extra gyro check removes two samples, both in the cadence
trials. The 13 missed arrivals warrant testing below the 3 g cutoff.
The [timing of D's landing](accelerometer/D_landing_timing.png) also
shows why the motor switch need not coincide with a shock.

## How to reproduce the measurements

The run used the working tree based on `4296ca4`. Commit `5eb4b9d` records
the floor model. The one-off Python driver ran in memory. The package
CLI accepts constant voltages, so the exact scheduled run needs the API.
Use [the floor config](../../configs/ring6_floor.json) for 6 s with
μ = 0.3. Apply the 0.5 s ramp once at startup. Set `p.target_voltages`
before `apply_motor` at each step from the latest row below, also stored
in `summary.voltage_schedule`. Keep the normal magnetic forces and solver.
At 0 V the motor still brakes electrically.

| Start (s) | A (V) | B (V) | C (V) | D (V) | E (V) | F (V) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.00 | 0 | −1.7 | +1.7 | 0 | −1.7 | +1.7 |
| 0.85 | 0 | +1.7 | −1.7 | 0 | +1.7 | −1.7 |
| 1.90 | +1.7 | 0 | −1.7 | +1.7 | 0 | −1.7 |
| 2.95 | −1.7 | 0 | +1.7 | −1.7 | 0 | +1.7 |
| 4.00 | −1.7 | +1.7 | 0 | −1.7 | +1.7 | 0 |
| 5.05 | +1.7 | −1.7 | 0 | +1.7 | −1.7 | 0 |

From the repository root in the chrono environment, replay the saved
measurements with a fresh output name.

```powershell
$env:PYTHONPATH = "src"
python -m granulobot --replay results/2026-12-17-floor-rolling/verified/roll_100us.csv --output runs/rolling_replay
```

The other 28 trials remain local in `runs/ring6_floor/rolling/`. The
[trial table](accelerometer/signal_checks.csv) identifies them. Several
share a command pattern or use coarser solver settings.
