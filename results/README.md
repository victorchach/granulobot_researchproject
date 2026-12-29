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

## Archived results

Results made on Hugo's branches that `main` cannot rerun: old code (before
the reorganisation, or before the motor armature of spec 007, at the
prototype dimensions) or a one-off driver that was not kept. They are kept
whole on annotated tags (decisions 2026-12-28). Entries 12 and 13 of the
journal tell their story; the older ones are listed here only.

| Tag | Folders | Question | Why not on `main` |
| --- | --- | --- | --- |
| [`archive/hugo-granulobot-research`](https://github.com/victorchach/granulobot_researchproject/tree/archive/hugo-granulobot-research) | `2026-11-09-hexagone_dt_1e4`, `2026-11-10-reference_alternee` and its dt and 1°/11° kick variants | 6-unit ring with the contact-dependent rim friction | Old French code and columns, prototype, no armature (the 11° variant is a byte copy of the 1° one) |
| [`archive/hugo-009-external-pulse`](https://github.com/victorchach/granulobot_researchproject/tree/archive/hugo-009-external-pulse) | `2026-11-27-ring12-alternating`, `2026-11-27-ring6-rectangle`, `2026-11-30-ring6-pulse` | 12-unit ring; return from a rectangle; response to a hit of 1 to 50 N | Before spec 007 (no armature), prototype; its journal entries 7 to 11 clash with `main`'s |
| [`archive/hugo-012-floor-locomotion`](https://github.com/victorchach/granulobot_researchproject/tree/archive/hugo-012-floor-locomotion) | `2026-12-17-floor-rolling`, `2026-12-22-ring6-phases` | Journal entries 12 and 13 | One-off drivers (voltage sequence, random phases). The roll was rerun from `main` with spec 015: [`2026-12-28-floor-rolling-schedule/`](2026-12-28-floor-rolling-schedule/), entry 14 |

To look at one: `git show archive/hugo-<name>:results/<folder>/README.md`,
or check the tag out in a separate worktree.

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
| Centre-of-mass travel (floor) | `floor` scene: `com_x_m`(t) − `com_x_m`(0), the horizontal travel of the ring's centre of mass (mass-weighted over every moving body, eccentric rotors included), positive to the right (`com_dx_m` in the JSON summary at the end of the run; `post_ramp.com_dx_m` counts from the end of the start ramp, with `post_ramp.mean_vx_m_s` its mean speed). Journal entry 14 on. |
| On the floor (unit) | `floor` scene: a unit is on the floor at a sample when `<X>_y_m` − R < 0.5 mm. It "lands" when it goes from off to on, and "leaves" the other way. |
| Standstill (floor) | A stretch of at least 0.2 s where the centre-of-mass speed, taken by finite differences of `com_x_m` and smoothed by a 0.1 s moving average, stays below 5 mm/s. |
| Rim clearance (floor) | `floor_clearance_m`: the smallest y − R over the shells and outer wheels of all units at a sample, the gap between the lowest rim and the floor; negative when a rim sinks into the floor (`min_sampled_clearance_m` in the JSON summary is its minimum over the run). |
| Distance to the centroid | r_i(t) = \|P_i(t) − C(t)\|, taken at the same instant. A rigid drift or rotation of the ring leaves it unchanged, so it only changes when the shape changes. |
| Change of distance to the centroid | r_i(t) − r_i(0.6 s). The reference is taken just after the start ramp, during which the initial 50 µm gap between the shells closes. |
| Shape spread | max_i − min_i of the change of distance to the centroid, at one instant. 0 for a ring that keeps its shape. |
| Neighbour distance | \|P_{i+1}(t) − P_i(t)\|, the last unit paired with the first. |
| Neighbour gap | Neighbour distance minus 2R (R = 35 mm up to journal entry 10, 24 mm since spec 009): 0 when the two shells touch, 0.05 mm at t = 0 (the initial gap). |
| Interior angle at unit i | Angle between P_{i−1} − P_i and P_{i+1} − P_i. 120° for every unit of a regular hexagon. |
| Signed interior angle | The same angle for a counterclockwise ring, measured so that it can exceed 180° at a concave corner: 180° minus the turn from P_i − P_{i−1} to P_{i+1} − P_i, in (−180°, 180°]. Equal to the interior angle at a convex corner (journal entry 11 on). |
| Distance to the regular hexagon | max_i \|signed interior angle at unit i − 120°\|, at one instant, in degrees. 0 for a regular hexagon. |
| Distance to the two-triangle shapes | max_i \|a_i + a_{i+1} − 240°\|, with a_i the signed interior angle at unit i, at one instant, in degrees. 0 when the units A, C, E and B, D, F each form an equilateral triangle (of any two sizes) in a ring of 6 with equal sides; the regular hexagon is the case of two equal triangles. |
| Triangle mean side and spread | For a ring of 6, the triangles A-C-E and B-D-F: the mean of their three side lengths, and max − min of these three lengths (0 for an equilateral triangle). |
| Relaxation time τ | −1 / slope of a straight-line fit of ln(distance) against t, over a stated window that starts after the fast transient of the first seconds. The distance is the distance to the two-triangle shapes (journal entry 11), unless stated. |
| Exaggerated shape (`shape_exaggerated.png`) | Positions at 0.6 s and at the end, each taken relative to its own centroid. The rigid rotation is removed by the best-fit rotation (least squares, SVD) that maps the late shape onto the early one. The remaining displacement is multiplied by a stated factor (30). |
| Alternation of the rotor directions | Share of samples, after the start ramp, where the signs of `<X>_active_rel_omega_rad_s` alternate around the ring. |
| Opposite directions at a pair | For two neighbours, the share of samples after the start ramp where their `<X>_active_rel_omega_rad_s` have opposite signs. 1 at every pair when the directions alternate. |
| Mean body speed | Mean over time of `<X>_body_omega_rad_s` after the start ramp, or of its absolute value over a stated window. |
| Sum of the rotor speeds | Σ_i `<X>_active_rel_omega_rad_s` at each sample, given as its mean over time and its largest absolute value. |
| Rotor angle θ_i | `<X>_active_rel_angle_rad`: angle of the active rotor relative to the shell, counting whole turns, 0 at t = 0 (spec 007). |
| Bias sign s_i | `<X>_bias_sign`: the remembered sgn(θ̇_i) of the `oscillator` mode, +1 or −1; 0 in the other modes. |
| Oscillation frequency and amplitude | `oscillator` mode, after the start ramp: frequency of the largest peak of the amplitude spectrum of θ_i (Hz, resolution 1 / window), and (max θ_i − min θ_i) / 2. The summary also gives the linear trend of θ_i over the window (`angle_trend_rad`, slope of a straight-line fit times the window length): when it is not small against the amplitude, θ_i drifts (a rotor left its notch) and the three oscillation measures do not apply. |
| S_max, ⟨S_max⟩ | S_max: largest value, above zero frequency, of the single-sided FFT amplitude spectrum of θ_i (mean removed), in rad. ⟨S_max⟩: its mean over the units (paper eq. 19). |
| Antiphase share at a pair | `oscillator` mode: for two coupled neighbours, the share of samples after the start ramp where their bias signs are opposite. 1 when they oscillate in antiphase. |
| Antiphase share, moving window | The share of the six coupled pairs whose bias signs are opposite, at each sample, averaged over a moving window of stated length (1 s in journal entry 15). 1 for a ring oscillating in antiphase, 0 in phase. |
| Same-sign neighbour pairs | `oscillator` mode: the number of coupled neighbour pairs (the last unit paired with the first) whose `<X>_bias_sign` are equal, at one sample. 0 when the directions alternate around the ring. "Alternating for good from" is the first sample after which it stays 0 until the end. |
| Magnet pair separation | For a coupled pair i → i+1, the magnet pair distance is the distance between the active magnet of unit i and the free magnet of unit i+1 (`<X>_active_magnet_x_m`, `_y_m` and `<Y>_free_magnet_x_m`, `_y_m`). The pair is separated when it exceeds its initial value plus `detachment_margin` (3 mm); `first_separation_s` in the JSON summary is the first such sample. "Still separated at the end" applies the same test to the last sample. The shells can stay in contact while the magnets of the pair have slid apart. |
| Shell opening | A coupled pair's shells are open at a sample when their neighbour gap (centre distance minus 2R) exceeds 3 mm. "First shell opening" is the first such sample, with the pair. Journal entry 17 on. |
| Direction changes | `oscillator` mode: the number of times a `<X>_bias_sign` changes between two samples, summed over the units; "most in one sample" is the largest number of units whose sign changes between the same two samples (6 when all units reverse together). |
| Rotor angle correlation of neighbours | The Pearson correlation of `<X>_active_rel_angle_rad` of two coupled neighbours over a stated window: −1 for antiphase, +1 for in phase. |
| Oscillation of the body speeds | Standard deviation over time of `<X>_body_omega_rad_s`, after the start ramp, averaged over the units. |
| Magnet pair offset | For a coupled pair i → i+1: the angle, about P_i, between the active magnet of unit i (`<X>_active_magnet_x_m`, `_y_m`) and the direction P_i → P_{i+1}, in degrees. 0 when the active magnet sits on the line of centres. Its "slope" is the slope of a straight-line fit of the offset against `<X>_active_rel_omega_rad_s`, in ° per rad/s, over a stated window. |
| Pair vibration | The 12–25 Hz band of the active rotor's angle in the lab (`<X>_active_angle_rad`), taken by FFT over a stated window after removing the mean, given as an rms in mrad. 1 mrad ≈ 0.031 mm at the magnet's 31 mm radius. It measures the ringing of the coupled pairs, about 17.5 Hz since spec 008 (journal entry 10). |
| Slip at a neighbour contact | The contact point is taken at the midpoint of the two centres. The velocity of each centre comes from finite differences of the positions (`numpy.gradient` on the 200 Hz samples); the spin is `<X>_body_omega_rad_s`. The slip is the tangential component of the difference between the velocities of the two material points at the contact. Only its mean over time means something: the sampling adds fluctuations of about 0.1 mm/s. In curves it is smoothed by a 0.2 s moving average. It only means something while the two shells touch. |
