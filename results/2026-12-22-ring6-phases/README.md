# Six initial phases and two motor laws, 2026-12-22

Does a shared frequency make neighbouring rotors oscillate half a cycle
apart? The ring on the table reached that pattern with local feedback in
one trial. With six fixed 1 Hz input phases, each rotor followed the
frequency while neighbouring rotors kept different phase offsets.

[Local feedback](synchronised/ring6_sync.gif) · [Forced drive](forced_1hz/ring6_forced_1hz.gif) ·
[Phase comparison](forced_1hz/phase_comparison.png) · [Measure definitions](../README.md#measures)

## Evidence

| Drive at 100 µs | Observation | Compute time |
| --- | --- | ---: |
| [Local feedback](synchronised/ring6_sync.json) | Alternating phases from 11.680 to 13.680 s. Final spread 7.48°, frequency 0.623 Hz. | 33 min 4 s |
| [Forced 1 Hz](forced_1hz/ring6_forced_1hz.json) | Reached 20 s. B led A by 24.5° in the last cycle. The largest paired gap was 1.49 mm. | 54 min 18 s |

The feedback case has a caveat. The F/A gap reaches 10.40 mm near
startup and falls back under the indicator by 0.765 s. This run allowed
recoupling. The forced run would stop on a gap increase over 3 mm at any
step. This never happened. The change in drive law and the imposed phases
prevent attributing the difference to frequency alone.

The [first 20 s feedback run](ring6_random.json) used raw zero crossings,
which were affected by different mean angles. The [cycle fit](phase_check.csv)
shows that alignment persists through 20 s. Its first 13.68 s supplied
the GIF. The [200 µs check](extended_200us/phase_check.csv) first meets
the two-second criterion starting at 17.395 s. Lock time depends on the
step. One initial draw cannot establish convergence from arbitrary starts.

## Protocol and files

The tests used the Python API in a working tree based on `4296ca4`,
with the simulator recorded in `5eb4b9d`. These are top-view trials.
Neither uses the vertical floor. Start from the parameters in each run
JSON and the [initial conditions](synchronised/conditions.json).
NumPy's default generator with seed 20261222 drew six uniform phases
φ on [0, 2π). Set the rotor's relative angle to 0.5 sin φ rad and
relative speed to 1.5 cos φ rad/s. Give the shell the opposite angle
and speed so the paired magnets start at rest in world axes. Match
armature and support shaft speeds. Use no ramp and limit voltage to ±1.7 V.

- In oscillator mode use G = 1 N·m/rad and α = −0.9. The initial bias
  signs follow the relative speeds. Estimate one period from the last
  three zero crossings per rotor and take the median across rotors.
- In voltage mode set each target to 1.7 sin(2πt + φ) V before every
  step, using the [same initial phases](forced_1hz/conditions.json).
  Fit the response over the preceding second.

Every 5 ms fit the fundamental of the six relative angles over the
preceding period. Subtract 180° for B, D and F. Require a covering arc
of at most 15°, each amplitude at least 0.05 rad and all paired gaps at
most 3.05 mm for 400 consecutive intervals. The timer only decides when
to stop. It sends no command to the motors.

The [feedback traces](synchronised/progress.csv), [forced traces](forced_1hz/progress.csv),
[voltage and frequency](synchronised/voltage_frequency.csv),
[phase plot](synchronised/synchronisation.png) and
[frequency plot](synchronised/voltage_frequency.png) are included.
The full simulator CSVs exceed 5 MB each and remain local. The one-off
driver ran in memory. Regenerating the full CSVs requires the API steps
above. The CLI has no arbitrary phase initialisation or stop monitor.
These commands replay the original CSVs where available.

```powershell
$env:PYTHONPATH = "src"
$folder = "runs/ring6_sync/seed_20261222"
python -m granulobot --replay "$folder/synchronised/ring6_sync.csv" --output runs/sync_replay
python -m granulobot --replay "$folder/forced_1hz/monitored/ring6_forced_1hz.csv" --output runs/forced_replay
```
