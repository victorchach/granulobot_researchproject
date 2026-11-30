# Six-unit rectangular start, 10 s (2026-11-27)

## Question

Does a strongly deformed, magnetically coupled six-unit ring spontaneously
return to a hexagon under the existing alternating motor biases?

```text
F -- E -- D
|         |
A -- B -- C
```

B and E can also make a steric contact. All shell contacts use the existing
uniform coefficient 0.6; differentiated rim friction remains on hold.

## Reproduce

From the repository root with conda chrono active and PYTHONPATH=src:

```powershell
python -m granulobot --params results/2026-11-27-ring6-rectangle/rectangle_10s.json --output runs/reproduce/rectangle_10s
```

The input is the original full run JSON: rectangle layout, alternating
+/-3.25 V, 10 s, dt = 1e-4 s. It ran in about 28 minutes on Hugo's Windows
machine. The original GIF and JSON are archived unchanged. The 7.58 MB CSV
stays local at `runs/ring6_rectangle/rectangle_10s.csv`, following the 5 MB
archiving rule. The command regenerates it with the current recording schema.

The implementation was developed as spec 008, then recorded in `0f2cd0b`
together with the later pulse feature. The experiment predates that commit;
its exact historical source snapshot was not recorded. Pulse monitoring and
shape output columns were added after the original run, without changing the
rectangular initial geometry or force laws.

## Measurements and interpretation

Definitions: [results measures](../README.md#measures).

- All six original magnetic pairs stay within the sampled separation
  threshold throughout 10 s.
- Largest final centre displacement: 0.225 mm.
- Maximum shell overlap: 1.28 micrometres.
- Interior angles start at 90, 180, 90, 90, 180, 90 degrees and end near
  90.12, 179.88, 90.01, 90.13, 179.86, 90.01 degrees.
- RMS error relative to the regular hexagon changes from 21.625 to
  21.581 mm. These shape values were computed from the local original CSV
  using `shape_measurements` in `0f2cd0b`; they are not in the older JSON.

The rectangle remains close to its initial form; this run does not show a
return to a hexagon. Its additional B-E steric contact distinguishes it
from a weakly perturbed hexagon. The absence of a return in this one strong
perturbation does not establish local instability of the hexagon.
Time-step convergence and physical calibration remain open.
