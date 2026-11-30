# External hits on a six-unit hexagon (2026-11-30)

## Question

How much does a hit on A translate and deform the ring, and do the original
magnetic pairs stay close? Hugo ran each case separately, with no automatic
amplitude search or baseline.

All cases start as a regular six-unit ring with alternating +/-3.25 V.
A receives a half-sine force at its shell COM towards the initial centroid,
starting at 1.5 s for 20 ms; the simulation ends at 4 s. The impulse is
2 F_peak T/pi. The force is external, not a shape-restoring controller.

## Reproduce

From the repository root with conda chrono active and PYTHONPATH=src,
run one chosen command:

```powershell
python -m granulobot --params results/2026-11-30-ring6-pulse/coup_1N.json --output runs/reproduce/coup_1N
python -m granulobot --params results/2026-11-30-ring6-pulse/coup_10N_dt3e4.json --output runs/reproduce/coup_10N_dt3e4
python -m granulobot --params results/2026-11-30-ring6-pulse/coup_50N_dt3e4.json --output runs/reproduce/coup_50N_dt3e4
```

Each original CSV, JSON and GIF is archived byte for byte. Each JSON is also
a complete parameter input for `--params`; an existing output prefix is
protected against overwriting. Wall-clock durations were not recorded.

The implementation is recorded in `0f2cd0b`. These runs used the local
uncommitted implementation before publication; the run files contain no
source hash, so the exact historical source snapshot cannot be independently
verified from the artifacts alone. Their saved parameters and diagnostics
are retained rather than edited to imply stronger provenance.

## Measurements

Definitions: [results measures](../README.md#measures). Shape error is RMS
distance to the initial regular hexagon after removing translation and
proper rotation, with no change of scale. Centroid drift below is final
displacement relative to t=0, not the largest individual unit displacement.

| Peak force | dt (s) | Applied impulse (N.s) | Final centroid drift (mm) | Max shape error (mm) | Final shape error (mm) | Pairs crossing separation threshold | Max overlap (micrometres) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 N | 1e-4 | 0.0127324 | 0.0258 | 0.0580 | 0.0571 | 0/6 | 1.30 |
| 10 N | 3e-4 | 0.127324 | 19.753 | 2.369 | 0.229 | 0/6 | 1.63 |
| 50 N | 3e-4 | 0.636620 | 500.496 | 21.750 | 8.257 | 6/6 | 106.06 |

The 10 N and 50 N rings already have 0.326 mm shape error immediately
before the hit, versus 0.0517 mm in the 1 N case at its finer dt. Thus
comparing 1 N against 10/50 N changes both amplitude and time step.

## Interpretation and limits

At 10 N, translation dominates the GIF, but deformation is measurable and
transient. Near 1.52 s the centroid has moved about 1.98 mm relative to
1.49 s, and the RMS shape change relative to that pre-hit shape is about
1.40 mm. By 1.60 s, those values are 14.40 mm and 0.52 mm. These additional
values use `shape_measurements` on the CSV in `0f2cd0b`.

The force acts only on A; contacts transmit momentum to the other units.
No ideal links are enabled. The inward direction initially compresses A
against its neighbours. The rigid-contact model and friction can distribute
the motion rapidly, but this has not been calibrated against real impacts.

At 50 N all six original pairs cross the diagnostic threshold between
1.5207 and 1.5360 s. The apparent rebound is not evidence of a physical
spring or guaranteed recovery. Its much larger overlap also calls for a
finer time step before interpreting the contact response.

The threshold is initial magnet-centre distance + 3 mm, checked at every
integration boundary, not a physical magnetic breaking law. Staying below
it does not mean continuous solid contact. The GIF is only 25 fps and can
miss the 20 ms hit itself. Four seconds, one direction and one hit per case
do not establish asymptotic stability. No matching no-hit baseline or
time-step convergence comparison has been run for this set.

Next experiments, chosen and run by Hugo: compare fixed-amplitude hits at
finer dt, then vary motor voltage while holding the hit and dt fixed.
