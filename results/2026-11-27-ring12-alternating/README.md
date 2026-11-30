# Twelve-unit alternating ring, 2 s (2026-11-27)

## Question

Does the existing regular-ring layout also run with twelve units and
alternating motor biases?

## Reproduce

From the repository root with conda chrono active and PYTHONPATH=src:

```powershell
python -m granulobot --params results/2026-11-27-ring12-alternating/test_12_2s.json --output runs/reproduce/ring12_2s
```

The saved run JSON contains all original parameters: twelve units,
alternating +/-3.25 V, 2 s, dt = 1e-4 s. The CSV, JSON and GIF are archived
unchanged. Choose a fresh output prefix if it already exists.

The shared implementation is recorded in `0f2cd0b`. This experiment predates
that commit and ran on the earlier local working tree; the exact historical
source snapshot was not recorded in its JSON. New recordings include more
diagnostics than this original CSV. Wall-clock duration was not recorded.

## Measurements and interpretation

Definitions: [results measures](../README.md#measures).

- None of the twelve original magnet pairs crosses the sampled separation
  threshold during 2 s.
- Largest final centre displacement: 0.245 mm.
- Maximum shell overlap: 2.06 micrometres.
- RMS shape error at the end: 0.128 mm relative to the initial regular
  twelve-sided reference, after removing rigid translation and rotation.
  This value was computed from the original CSV using `shape_measurements`
  in `0f2cd0b`; the older JSON does not contain it.
- Final active rotor speeds relative to the bodies alternate, with magnitudes
  3.42 to 3.44 rad/s. This describes the final sample, not an all-time test.

The layout supports this twelve-unit example. A short, symmetric start
does not establish stability, robustness or time-step convergence. Its
separation diagnostic is sampled at 200 Hz, unlike the later pulse runs'
integration-step monitor. No real-robot calibration is established.
