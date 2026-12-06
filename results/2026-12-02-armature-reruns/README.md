# Kept runs rerun with the motor armature inertia, 20 s each (2026-12-02)

Spec 007 added the inertia of the motor armature, seen through the gearbox
(β² J_m ≈ 0.0145 kg·m² on the rotor-shell angle), to every unit and every
motor mode. This folder reruns, with that inertia, the four liquid-state
scenarios kept so far at dt = 1e-4 s, and compares each with its original:

| Run here | Original | Original folder |
| --- | --- | --- |
| `liquid6` | first 20 s of the 300 s ring of 6 | [`2026-11-24-ring6-alternating-300s/`](../2026-11-24-ring6-alternating-300s/) |
| `ring6_wrong_sign` | `ring6_wrong_sign` | [`2026-11-30-frustration-tests/`](../2026-11-30-frustration-tests/) |
| `ring6_unequal` | `ring6_unequal` | same |
| `ring5_alternating` | `ring5_alternating` | same |

## How it was made

```
make sim NAME=spec007/final/liquid6 ARGS="--params configs/ring6_alternating.json --dt 1e-4 --duration 20"
make sim NAME=spec007/final/ring6_wrong_sign ARGS="--units 6 --voltages 3.25 3.25 -3.25 3.25 -3.25 -3.25 --dt 1e-4 --duration 20"
make sim NAME=spec007/final/ring6_unequal ARGS="--units 6 --voltages 3.74 -2.93 3.41 -2.76 3.58 -3.09 --dt 1e-4 --duration 20"
make sim NAME=spec007/final/ring5_alternating ARGS="--units 5 --voltages 3.25 -3.25 3.25 -3.25 3.25 --dt 1e-4 --duration 20"
```

The runs started together on 2026-12-02 at 15:03 on branch
`feature/007-self-oscillation` at `3521d49`, with no change in the working
tree. They ran in parallel with four other runs (the self-oscillating
rings, [`2026-12-02-self-oscillating-rings/`](../2026-12-02-self-oscillating-rings/))
and took 13 to 19 min of wall time each. All other parameters are the
defaults, so `armature_inertia` = 1.0e-7 kg·m² (J_m before the gearbox).
Earlier runs of the same four commands on intermediate states of the
branch (local, `runs/spec007/`) gave CSVs identical to these, sample for
sample.

| File | What it is | Made by |
| --- | --- | --- |
| `*.json` | parameters, assumptions, summary | the simulator |
| `*.gif` | the full 20 s, 25 fps | the simulator |
| `*_frames.png` | six frames of each GIF (0.4, 1, 2, 5, 10, 20 s) | script, from the GIF |
| `comparison.png` | before against after: drift, shape spread and body speed of the liquid ring; largest neighbour gap of the three frustration tests | plotting script, from the CSVs |

Not versioned: the four CSVs (12 to 16 MB each; rerun the commands above).
The scripts are in [`analysis/`](analysis/): `compare.py` (the before
and after numbers) and the plotting script in
[`../2026-12-02-self-oscillating-rings/analysis/figures.py`](../2026-12-02-self-oscillating-rings/analysis/figures.py),
which draws the figures of both folders. They are kept as they ran, with
paths to the local CSVs in `runs/`. The measures are defined in
[`../README.md`](../README.md#measures). "After the start ramp" means
t > 0.5 s, and averages "after 1 s" leave out the end of the ramp.

## Question

While spec 007 was implemented, a 2 s rerun of the liquid ring with the
armature gave a body speed of 3.10 rad/s instead of 2.97 rad/s. The cause:
without the armature the motor law is stiff. The rotor's own time
constant, I_θ / η0 = 1.44 × 10⁻⁵ / 0.23 ≈ 6 × 10⁻⁵ s, is shorter than
dt = 10⁻⁴ s, and in the liquid ring the motor torque flipped sign at every
step (+0.1 then −0.05 N·m) while the relative rotor speed jumped between 2.6
and 3.4 rad/s. With the armature the time constant is about 0.06 s and the
torque is steady at 0.031 N·m. Every kept liquid-state run at dt = 10⁻⁴ s
(journal entries 2 to 4 and 6) was made with that chatter. Do their
conclusions survive a motor that no longer chatters?

## Key numbers

### Liquid ring of 6 (reference)

| First 20 s | Before | After |
| --- | --- | --- |
| Mean body speed after 1 s | 2.967 rad/s | 3.102 rad/s |
| Alternation of the rotor directions | 100 % | 100 % |
| Sum of the rotor speeds, mean / largest | 0.0002 / 0.022 rad/s | −0.0001 / 0.009 rad/s |
| Drift at 20 s | 0.094 mm | 0.034 mm |
| Drift speed (fit after 1 s) | 4.2 µm/s | 1.5 µm/s |
| Shape spread at 20 s | 0.153 mm | 0.041 mm |
| Mean slip at the contacts, last 5 s | 0.09 to 0.10 mm/s | 0.03 mm/s |
| Pairs separating | none | none |

3.10 rad/s is the motor balance: the steady torque k U − η0 ω =
0.744 − 0.23 × 3.10 ≈ 0.031 N·m covers the internal dry friction
(0.024 N·m) and small external losses.

### Frustration tests

| | Wrong signs, before | after | Unequal motors, before | after | Ring of 5, before | after |
| --- | --- | --- | --- | --- | --- | --- |
| First pair to separate | F-A at 0.69 s, A-B at 0.69 s | F-A and A-B at 0.80 s | D-E at 12.9 s | D-E at 13.1 s | none | B-C at 0.94 s |
| Pairs separated by 20 s | 2 | 5 (C-D 3.2 s, B-C 4.0 s, D-E 4.1 s) | 1 | 1 | 0 | 4 (A-B 2.3 s, C-D 4.1 s, D-E 5.3 s) |
| Largest neighbour gap | 70 mm | 93 mm | 0.05 mm | 0.05 mm | 0.05 mm | 89 mm |
| Mean body speeds after 1 s | 0.09 to 0.23 rad/s | 0.21 to 1.50 rad/s | 2.95 to 3.11 rad/s | 2.98 to 3.15 rad/s | 2.73 to 2.82 rad/s | 0.09 to 0.86 rad/s |
| Mean body speeds, 18 to 20 s | | 0.00 to 0.03 rad/s | | | | 0.00 to 0.02 rad/s |
| Pairs still coupled at 20 s (magnet distance) | | A-B, E-F (8.0 to 8.5 mm) | | all | | E-A (8.5 mm) |
| Alternation | 0.1 % | 0.1 % | 100 % | 100 % | 0 % | 0 % |
| Sum of the rotor speeds, mean | −0.13 rad/s | 0.63 rad/s | 0.44 rad/s | 0.14 rad/s | 2.70 rad/s | −2.58 rad/s |
| Drift at 20 s | 8.8 mm | 33.8 mm | 1.9 mm | 3.4 mm | 5.3 mm | 54.6 mm |
| Mean slip, last 5 s | A-B 5.3, E-F 3.5 mm/s | E-F 0.7 mm/s | D-E 14.1 mm/s | D-E 14.1 mm/s | E-A 194 mm/s | E-A 0.01 mm/s (the only contact left) |

## Interpretation

- **The liquid state survives, and gets cleaner.** Alternation, a rotor
  sum near zero and coupled pairs all hold, at a body speed 4.5 % higher,
  now set by the motor balance. The slow drift and flattening that entries
  3 to 5 left open are three to four times smaller in 20 s. A large part of
  them came from the chattering motor, not from the contact model.
  `comparison.png`, top row.
- **Unequal motors: same result.** The directions still alternate, D's
  rotor still leaves its notch (13.1 s instead of 12.9 s) and the D-E
  contact still slips at 14 mm/s. That test did not depend on the
  chatter.
- **Wrong signs: still breaks, further.** The same two pairs open first,
  at 0.80 s instead of 0.69 s. Then three more open within 4.1 s: the
  ring splits into the pairs A-B and E-F and the single units C and D,
  which move a lot for a few seconds (mean body speeds up to 1.5 rad/s
  over the run) and are at rest by 18 s. The original folded into one
  cluster that nearly stopped. The conclusion of entry 6 holds: two wrong
  signs break the ring.
- **Ring of 5: the conclusion changes.** Entry 6 found a steady frustrated
  ring, four contacts rolling and E-A rubbing at 194 mm/s. With the
  armature, B-C opens at 0.94 s and three more pairs follow; at 20 s only
  E-A is still coupled and every unit is at rest. An odd ring does not
  settle into rubbing; it falls apart. The rubbing state of entry 6 held
  only with the chattering motor.

## Caveats

- 20 s at dt = 10⁻⁴ s, as the originals. At this time step the magnet
  contact is not converged (journal entry 5): the moments pairs give way
  are not reliable to better than a few tenths of a second.
- The armature value, β² J_m = 0.0145 kg·m², is derived from the paper's
  fig. 8 numbers, not measured; it is to be confirmed with the supervisor
  (`docs/decisions.md`, 2026-12-02).
- The 300 s run and the dt = 10⁻⁵ s check (entries 4 and 5) were not
  rerun. At dt = 10⁻⁵ s the motor did not chatter (6 × 10⁻⁵ s is six
  steps), but its magnets hovered; whether the armature changes that is
  open.
- One run per scenario, no statistics.
