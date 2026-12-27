# Kept results

Runs that mark a step in the project, versioned on purpose. Scratch runs go
to `runs/`, which is ignored by git.

[`journal.md`](journal.md) tells the path from one kept run to the next: why
each run was made, what it showed and what was decided. Use the
`keep-result` skill to add a run: it creates the folder below and the
journal entry together.

One folder per run (or per group of runs answering one question), named
`YYYY-MM-DD-<short-name>/`, containing:

- the run outputs (`.csv`, `.json`, `.gif`) exactly as the simulator wrote them.
  A CSV over about 5 MB stays in `runs/` (local); the README then says how
  to regenerate it;
- a `README.md` giving the command line, the git commit it ran on
  (`git rev-parse --short HEAD`), the question it answers, and the key
  numbers with their interpretation.

Never edit outputs by hand. To change a result, rerun it.

Dimensions: runs kept before 2026-12-16 (journal entries 1 to 10) used
Hugo's prototype (R = 35 mm). Since spec 009 the defaults are the paper's
unit. To rerun one of those commands as it was, put the prototype file
first: `--params configs/prototype_hugo.json --params <the run's file>`
(or `--params configs/prototype_hugo.json` alone if the run had no
`--params`).

## Measures

The numbers and figures in these READMEs and in the journal use the
definitions below. Some come from the simulator's JSON summary
(`output/analysis.py`): net rotations, rotor abs/rel speed ratio, contact
fraction of the magnet pairs, pair distances, detachment, maximum
displacement. The others are computed from the CSV by plotting scripts,
which are kept in each folder's `analysis/` since journal entry 7 (the
scripts of entries 1 to 6 were not kept). They follow these definitions
exactly.

Notation: P_i(t) = (`<X>_x_m`, `<X>_y_m`) is the centre of unit i (the
centre of its shell), units in ring order A, B, C, ... A sample is one CSV
row (200 per second). "After the start ramp" means t > 0.5 s, or t > 1 s
when stated.

| Measure | Definition |
| --- | --- |
| Max centre displacement | For each unit, the largest \|P_i(t) − P_i(0)\| over the run (`max_centre_displacement_m` in the JSON summary): how far its centre gets from where it started. |
| Centroid C(t) | Mean of the unit centres, recomputed at every sample: C(t) = (1/N) Σ P_i(t). It is a geometric point: no unit sits there. All units have the same mass, so it is also, very nearly, the centre of mass of the ring. |
| Drift (centroid displacement) | \|C(t) − C(0)\|: how far the ring has moved as a block. |
| Drift speed | Slope of straight-line fits of the centroid's x and y against t, after the start ramp, combined: sqrt(a_x² + a_y²). |
| Distance to the centroid | r_i(t) = \|P_i(t) − C(t)\|, taken at the same instant. A rigid drift or rotation of the ring leaves it unchanged, so it only changes when the shape changes. |
| Change of distance to the centroid | r_i(t) − r_i(0.6 s). The reference is taken just after the start ramp, during which the initial 50 µm gap between the shells closes. |
| Shape spread | max_i − min_i of the change of distance to the centroid, at one instant. 0 for a ring that keeps its shape. |
| Neighbour distance | \|P_{i+1}(t) − P_i(t)\|, the last unit paired with the first. |
| Neighbour gap | Neighbour distance minus 2R (R = 35 mm): 0 when the two shells touch, 0.05 mm at t = 0 (the initial gap). |
| Interior angle at unit i | Angle between P_{i−1} − P_i and P_{i+1} − P_i. 120° for every unit of a regular hexagon. |
| Exaggerated shape (`shape_exaggerated.png`) | Positions at 0.6 s and at the end, each taken relative to its own centroid. The rigid rotation is removed by the best-fit rotation (least squares, SVD) that maps the late shape onto the early one. The remaining displacement is multiplied by a stated factor (30). |
| Alternation of the rotor directions | Share of samples, after the start ramp, where the signs of `<X>_active_rel_omega_rad_s` alternate around the ring. |
| Opposite directions at a pair | For two neighbours, the share of samples after the start ramp where their `<X>_active_rel_omega_rad_s` have opposite signs. 1 at every pair when the directions alternate. |
| Mean body speed | Mean over time of `<X>_body_omega_rad_s` after the start ramp, or of its absolute value over a stated window. |
| Sum of the rotor speeds | Σ_i `<X>_active_rel_omega_rad_s` at each sample, given as its mean over time and its largest absolute value. |
| Rotor angle θ_i | `<X>_active_rel_angle_rad` measures the active rotor angle relative to the shell, counting whole turns. It starts at zero unless the experiment sets initial phases. |
| Horizontal travel | Final minus initial `com_x_m` in the side view. The centre of mass includes all moving bodies. Positive X points right. |
| First arrival | First sample with shell centre height minus R at most 20 µm for an initially raised unit. This measures proximity. A load measurement would need the individual floor force. |
| Estimated specific force | Acceleration at a shell-fixed point minus gravity, expressed in shell axes. Magnitudes in g use 9.81 m/s². |
| Alternating phase spread | Shortest arc containing the fundamental phases of all relative angles after subtracting 180° from every second unit. Zero means perfect alternation. |
| Bias sign s_i | `<X>_bias_sign`: the remembered sgn(θ̇_i) of the `oscillator` mode, +1 or −1; 0 in the other modes. |
| Oscillation frequency and amplitude | `oscillator` mode, after the start ramp: frequency of the largest peak of the amplitude spectrum of θ_i (Hz, resolution 1 / window), and (max θ_i − min θ_i) / 2. The summary also gives the linear trend of θ_i over the window (`angle_trend_rad`, slope of a straight-line fit times the window length): when it is not small against the amplitude, θ_i drifts (a rotor left its notch) and the three oscillation measures do not apply. |
| S_max, ⟨S_max⟩ | S_max: largest value, above zero frequency, of the single-sided FFT amplitude spectrum of θ_i (mean removed), in rad. ⟨S_max⟩: its mean over the units (paper eq. 19). |
| Antiphase share at a pair | `oscillator` mode: for two coupled neighbours, the share of samples after the start ramp where their bias signs are opposite. 1 when they oscillate in antiphase. |
| Oscillation of the body speeds | Standard deviation over time of `<X>_body_omega_rad_s`, after the start ramp, averaged over the units. |
| Magnet pair offset | For a coupled pair i → i+1: the angle, about P_i, between the active magnet of unit i (`<X>_active_magnet_x_m`, `_y_m`) and the direction P_i → P_{i+1}, in degrees. 0 when the active magnet sits on the line of centres. Its "slope" is the slope of a straight-line fit of the offset against `<X>_active_rel_omega_rad_s`, in ° per rad/s, over a stated window. |
| Pair vibration | The 12–25 Hz band of the active rotor's angle in the lab (`<X>_active_angle_rad`), taken by FFT over a stated window after removing the mean, given as an rms in mrad. 1 mrad ≈ 0.031 mm at the magnet's 31 mm radius. It measures the ringing of the coupled pairs, about 17.5 Hz since spec 008 (journal entry 10). |
| Slip at a neighbour contact | The contact point is taken at the midpoint of the two centres. The velocity of each centre comes from finite differences of the positions (`numpy.gradient` on the 200 Hz samples); the spin is `<X>_body_omega_rad_s`. The slip is the tangential component of the difference between the velocities of the two material points at the contact. Only its mean over time means something: the sampling adds fluctuations of about 0.1 mm/s. In curves it is smoothed by a 0.2 s moving average. It only means something while the two shells touch. |
