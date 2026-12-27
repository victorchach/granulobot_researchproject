# Accelerometer estimates during a roll

When C reaches the floor at 0.845 s, C, D and E all exceed 3 g.
D and E still have more than 40 mm of clearance. The impact travels
through the ring. A unit needs more information to tell whether it landed.

[First impact](first_impact.png) · [Local axes](shell_axes.png) ·
[Six-second trace](roll_100us_offset_5mm.csv) · [Trial checks](signal_checks.csv) ·
[Samples above 3 g](peaks.csv)

## What the trace contains

The source is [roll_100us.csv](../verified/roll_100us.csv). The solver
step is 100 µs. The CSV interval is 5 ms. Each shell carries an assumed
sensor 5 mm along its local X axis. We still need the mounting coordinates
and axis orientation from the hardware.

At each stored time, rotate the offset with the shell and add it to the
shell centre. Take the second centred difference of this point's position,
subtract world gravity (0, −9.81, 0) m/s² and rotate into shell axes.
The first and last samples have no estimate. The local Z component is zero
because the floor experiment constrains motion to the XY plane.

The trace gives components in m/s², the magnitude in g, and the magnitude
for a sensor at the centre for comparison. It also includes rim clearance,
applied voltage and the angular speeds of the shell and relative rotor.
Clearance is a simulation reference. The controller would only have the
sensor signals and its own command history.

Centred differences require the next position sample. A value labelled
0.845 s becomes available at 0.850 s. The proposed live measurement in
spec 013 uses velocity differences over the preceding interval. Peak
heights and timing can change with the estimator and sampling frequency.

## A condition worth testing

For each shell, test whether the signal magnitude exceeds 3 g. Compare
the directions of the mean XY vectors in two earlier time windows, from
400 to 270 ms before the sample and from 150 to 20 ms before it. Round
window limits to the nearest sample and exclude the right endpoint.
Keep samples with a signed counterclockwise change above 30°. This is a
change in apparent acceleration direction. Translation and rotation both
affect the reading.

Use the first sample with rim clearance at most 20 µm for each initially
raised unit as a reference. Count a hit within 10 ms either side of that
sample for the same unit. Count each arrival once. Count other samples
individually, including later rebounds. The gap cannot establish load.

| Runs | First arrivals | Matched with either rule | Other samples above 3 g | Other samples after direction check |
| --- | ---: | ---: | ---: | ---: |
| Two verified rolls | 6 | 6 | 20 | 1 |
| Two constant controls | 0 | 0 | 0 | 0 |
| 26 exploratory runs | 40 | 27 | 90 | 15 |
| Total | 46 | 33 | 110 | 16 |

These are retrospective checks on 30 stored runs. The two short startup
probes lack the 400 ms history. For each CSV use its actual regular sample
interval (4.8 or 5 ms) and omit any shorter final interval. The exploratory
runs use coarser steps or lower solver limits. Several runs share a command
sequence. The thresholds were selected after looking at the signals.

For the 100 µs run the rule selects C, D and E. For the 200 µs run it also
selects B at 4.600 s, with 46.5 mm of clearance. No motor was triggered by
these estimates. The sign of the angle change depends on the gait and axis
convention. Test the reverse gait and actual sensor placement before using
that sign in a controller.

## What forced coordination could mean

[Compare the recorded commands and a periodic test](phase_control.png).
Saintyves et al. (2024), Fig. 7A and Eq. 37, use eight units, alternating
biases and a 90° phase shift between neighbours. The lower plot adapts that
idea to six units using a 120° lag and no bias. It preserves the pairs that
share a command in the recorded roll. Reversing the lag reverses the order
of the commands. Both directions still need a dynamics test. A later test
could use a local landing estimate to correct each oscillator's phase.
