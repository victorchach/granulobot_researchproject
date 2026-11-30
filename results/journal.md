# Journal of results

The path of the project, one kept run at a time. Each entry says why the run
was made, given the entry before it, what it showed, and what we decided
next. The details (commands, commits, full numbers) are in the README of each
folder. New entries go at the end, through the `keep-result` skill.

## 1. 2026-10-14: triangle of 3 units, 3.25 V on every motor

Folder: [`2026-10-14-triangle-3-units/`](2026-10-14-triangle-3-units/)

- **Why**: first closed ring run with the NSC simulator (rigid contacts,
  exact Coulomb friction), all three motors at the default 3.25 V.
- **What we saw**: the three bodies all turn the same way (-0.38 to -0.45
  turn in 3 s) and their centres move by 11.7 to 13.7 mm. The three magnet
  pairs stay coupled and none detaches.
- **Limits**: on an odd ring, neighbours cannot turn in opposite directions,
  so the ring is frustrated. Time-step convergence was not established.
- **Next**: at the late-October team meeting we decided to move to a 6-unit
  ring with alternating biases (paper eq. 8), aiming at the active liquid
  state (`docs/roadmap.md`, step 1; `docs/decisions.md`). The simulator was
  generalized to N units in spec 006.

## 2. 2026-11-24: ring of 6 units, alternating ±3.25 V, 2 s

Folder: [`2026-11-24-ring6-alternating/`](2026-11-24-ring6-alternating/)
(`uniform_dt1e4.*`)

- **Why**: after entry 1, an even ring lets neighbours turn in opposite
  directions. First run of the hexagon with u_i = (-1)^i × 3.25 V, uniform
  shell friction, dt = 1e-4 s.
- **What we saw**: the bodies turn in alternation (±0.847 turn) while each
  active rotor stays locked against its neighbour's free magnet (0.0013 turn
  in the lab frame). Neighbouring rims roll on each other like gears, the
  centres move less than 0.1 mm and the six magnet pairs stay in contact. Hugo's
  run with his differentiated rim friction gave the same rotation (-0.848
  turn): without slipping, the friction coefficient plays no part.
- **Limits**: only 2 s, from an ideal start. Not converged in dt: a 1 s run
  at dt = 1e-5 s (local only, `runs/ring6/uniform_dt1e5`) gives the same
  rotation within about 6 %, but the magnets are in contact only about 25 % of
  the time instead of 100 %.
- **Next**: run longer to check that the state lasts. Hugo's rim friction
  (spec 007) needs a scenario where rims slip to make a difference.

## 3. 2026-11-24: ring of 6 units, alternating ±3.25 V, 60 s

Folder: [`2026-11-24-ring6-alternating/`](2026-11-24-ring6-alternating/)
(`uniform_dt1e4_60s.*`)

- **Why**: after entry 2, check that the liquid state holds over time, with
  the same settings for 60 s.
- **What we saw**: the three step 1 criteria of the roadmap hold for the
  whole run. The rotor directions alternate on every sample after the start
  ramp. The sum of the six rotor speeds averages 0.0002 rad/s, against
  6 × 2.64 rad/s. The neighbour distances stay constant within 0.1 µm, with no
  detachment. The bodies make ±29.1 turns (about 29 rpm). The ring drifts
  slowly as a block, without deforming: 0.25 mm in 60 s, cause unknown.
- **Limits**: the roadmap asks for 2 to 5 min; dt = 1e-4 s is not
  converged; the start is ideal (exact symmetry, identical motors).
- **Next**: step 1 holds for 60 s at dt = 1e-4 s. Still open before calling
  it validated: time-step convergence, a 2 to 5 min run (and whether the
  drift stays linear), robustness to unequal voltages and perturbations.

## 4. 2026-11-24: ring of 6 units, alternating ±3.25 V, 300 s

Folder: [`2026-11-24-ring6-alternating-300s/`](2026-11-24-ring6-alternating-300s/)

- **Why**: after entry 3, run the 5 minutes that roadmap step 1 asks for,
  and see whether the slow drift stays linear.
- **What we saw**: the three step 1 criteria hold for the whole 300 s. The
  rotor directions alternate on all 59 900 samples, the sum of the rotor
  speeds averages 0.0002 rad/s, and no pair detaches. The bodies make
  ±146.2 turns at the same speed in the last minute as in the first. The
  centroid drifts in a straight line at 3.4 µm/s (1.06 mm). The hexagon
  also flattens slowly along the C-F axis: C and F move 0.8 mm away from the
  centre and their angles close to 118.4°. Entry 3's "without deforming" was
  wrong: the flattening had already started (0.18 mm at 60 s).
- **Limits**: dt = 1e-4 s is still not converged, and the drift and the
  flattening may be numerical. Ideal start, no robustness test. 300 s does
  not tell whether the flattening stops.
- **Next**: step 1 holds for 5 min at dt = 1e-4 s. Before calling it
  validated: a dt convergence run, then robustness to unequal voltages and
  perturbations. The working hypothesis is that the drift and the
  flattening are numerical: with exact Coulomb friction at the ground and
  balanced forces, the centres should not move, and the rims do not slip at
  the contacts (mean slip under 10 µm/s against a rim speed of 0.104 m/s), so
  Hugo's rim friction (spec 007) should not change them. To test it, a 20 s
  run at dt = 1e-5 s was started on 2026-11-24
  (`runs/ring6/uniform_dt1e5_20s`, local only, analysis pending), to compare
  with the first 20 s of this run.

## 5. 2026-11-24: ring of 6 units, 20 s at dt = 1e-5 s

Folder: [`2026-11-24-ring6-dt-convergence/`](2026-11-24-ring6-dt-convergence/)

- **Why**: entry 4 left the hypothesis that the drift and the flattening
  were numerical. Same ring, dt ten times smaller, 20 s, compared with the
  first 20 s of entry 4. It also answers the dt question open since entry 2.
- **What we saw**: the rotation regime does not depend on dt: body speed
  2.941 against 2.967 rad/s, perfect alternation, rotors still locked. The
  drift does not either (3.7 against 4.2 µm/s). The flattening is six times
  larger (0.94 against 0.15 mm of spread at 20 s) and along another axis
  (B-E instead of C-F). The magnets of each pair now hover within 0.15 mm
  and touch only about 1 % of the time, against 100 % at dt = 1e-4 s.
- **Limits**: two time steps and 20 s only. The magnet contact and the
  speed and axis of the flattening are not converged. The ideal start is
  unchanged.
- **Next**: the hypothesis of entry 4 does not hold: neither the drift nor
  the flattening comes from the time step. The flattening looks like a real
  behaviour of the model: the six sides are held, the angles are free, and
  small disturbances build up. Step 1 holds for the rotation regime. The
  shape of the ring is the open question. Next: robustness runs (unequal
  voltages, a small initial perturbation) and a comparison with the real
  robots (paper videos, Hugo's prototype).
- **Expected shape (note added 2026-11-27)**: a real ring in the liquid
  state can deform under an external load, gravity for example. Our runs
  start from a synchronised, symmetric position with no load, and from there
  the ring should keep its shape as far as possible. The flattening is
  therefore a departure from what we expect, not a property of the liquid
  state. It stays small (under 1 mm and 2° in 5 min at dt = 1e-4 s, for
  units 70 mm across; faster at dt = 1e-5 s) and leaves every step 1 criterion intact, so we propose to the supervisor
  to neglect it and move on to step 2.

Entry 6 is Victor's frustration-test entry, already published on
[`origin/main` at 6da7185](https://github.com/victorchach/granulobot_researchproject/blob/6da7185/results/journal.md).
The entries below document Hugo's parallel experiments and start at 7 to
avoid reusing that number. This feature branch has not merged `main`.

## 7. 2026-11-27: regular ring of twelve units, 2 s

Folder: [`2026-11-27-ring12-alternating/`](2026-11-27-ring12-alternating/)

- **Why**: explore the N-unit layout beyond six, using the same alternating
  biases as the reference runs.
- **What we saw**: no sampled separation in twelve original pairs; largest
  final centre displacement 0.245 mm, final RMS shape error 0.128 mm.
- **Limits**: ideal start, only 2 s, dt = 1e-4 s, sampled separation monitor.
  The exact historical uncommitted source snapshot was not recorded.
- **Next**: distinguish preservation of a regular initial shape from return
  after a shape perturbation.

## 8. 2026-11-27: six-unit rectangular start, 10 s

Folder: [`2026-11-27-ring6-rectangle/`](2026-11-27-ring6-rectangle/)

- **Why**: after regular starts such as entry 7, test whether a strongly
  deformed closed ring returns towards a hexagon.
- **What we saw**: the rectangle persists. Its RMS hexagon error changes
  from 21.625 to 21.581 mm; no sampled pair separation is detected.
- **Limits**: additional B-E steric contact, uniform friction, only one
  initial shape and dt. The original 7.58 MB CSV stays local; its README
  gives the regeneration command and derived angle measurements.
- **Next**: disturb an initially regular hexagon during motion instead of
  starting from a different contact configuration.

## 9. 2026-11-30: 1 N external hit on A at 1.5 s

Folder: [`2026-11-30-ring6-pulse/`](2026-11-30-ring6-pulse/), `coup_1N.*`

- **Why**: following entry 8, apply a 20 ms inward half-sine force to only
  A, without adding a controller or an ideal link.
- **What we saw**: the 4 s run at dt = 1e-4 s has maximum hexagon error
  0.0580 mm and final centroid displacement 0.0258 mm. No step-level
  separation-threshold crossing occurs.
- **Limits**: no no-hit baseline, no dt convergence test; this weak response
  does not establish recovery or stability.
- **Next**: Hugo tried stronger forces to obtain a visible deformation.

## 10. 2026-11-30: 50 N external hit

Folder: [`2026-11-30-ring6-pulse/`](2026-11-30-ring6-pulse/), `coup_50N_dt3e4.*`

- **Why**: after the barely visible response in entry 9, increase the peak
  force to 50 N. Hugo also selected dt = 3e-4 s.
- **What we saw**: maximum hexagon error 21.750 mm, final centroid drift
  500.496 mm; all six original pairs cross the separation threshold.
- **Limits**: overlap reaches 106 micrometres, and dt differs from entry 9.
  Apparent rebound is not established as a realistic contact response.
- **Next**: reduce the force to 10 N at the same dt.

## 11. 2026-11-30: 10 N external hit

Folder: [`2026-11-30-ring6-pulse/`](2026-11-30-ring6-pulse/), `coup_10N_dt3e4.*`

- **Why**: entry 10 produces strong separation; seek a smaller disturbance
  that preserves proximity of the original magnetic pairs.
- **What we saw**: no step-level threshold crossing, maximum shape error
  2.369 mm, final shape error 0.229 mm and centroid drift 19.753 mm.
  Translation dominates the GIF, but deformation is measurable.
- **Limits**: one 4 s run, dt = 3e-4 s, no matched baseline or convergence
  check. Shape already differs by 0.326 mm before the hit. Staying below
  the threshold is not evidence of continuous solid magnet contact.
- **Next**: Hugo will compare time steps, then motor voltages at fixed hit
  and dt. Each invocation remains one scenario, with no automatic sweep.
