---
marp: true
theme: granulobot
paginate: true
header: "Granulobot simulation · 4. Results"
---

<!-- _class: title -->
<!-- _paginate: false -->
<!-- _header: "" -->

# Granulobot simulation

4. Results

Our reasoning from one run to the next, as in `results/journal.md`

---

<!-- _footer: "Added 2026-11-25, revised 2026-12-01 · results/README.md, section Measures" -->

## What we measure

- **Rotation**: each unit's body speed; **alternation**, the share of samples where neighbouring rotors turn in opposite directions; **rotor sum**, Σ of the rotor speeds, near 0 in the liquid state.
- **Centre displacement**: how far each unit's centre gets from where it started, the largest over the run.
- **Centroid** C(t): the mean of the unit centres at each sample (200 per second); no unit sits there. **Drift**: \|C(t) − C(0)\|, the ring moving as a block.
- **Shape**: each unit's distance to the centroid at the same instant, minus its value at 0.6 s; a rigid drift or rotation leaves it unchanged. **Interior angles**: 120° in a regular hexagon.
- **Slip at a contact**: tangential speed of one rim against the other at the contact; only its time average is meaningful.

<div class="note">Full definitions in results/README.md (Measures).</div>

---

<!-- _footer: "Added 2026-11-24 · journal entry 1 · results/2026-10-14-triangle-3-units/" -->

## 1. Triangle of 3 units, 3.25 V on every motor

![w:840](img/triangle_frames.png)

- All three bodies turn **the same way** (−0.38 to −0.45 turn in 3 s) and the centres move by **11.7 to 13.7 mm**. The magnet pairs stay coupled.
- On an odd ring, neighbours cannot turn in opposite directions: the ring is **frustrated**.
- **Decision**: move to an even ring of 6 with alternating biases (eq. 8), to aim at the liquid state.

---

<!-- _class: divider -->
<!-- _footer: "Added 2026-12-08 · docs/roadmap.md, step 1" -->

## Step 1a: the liquid state

After the triangle: a ring of 6 with **alternating biases** (eq. 8), neighbours turning in opposite directions (paper, fig. 4).

Validated if, for 2 to 5 min, the ring keeps its shape (no unit detaches), the rotor directions keep alternating and the rotor speeds sum to about zero.

---

<!-- _footer: "Added 2026-11-24, revised 2026-12-01 · journal entry 2 · results/2026-11-24-ring6-alternating/" -->

## 2. Ring of 6, alternating ±3.25 V, 2 s

![w:1000](img/ring6_2s_frames.png)

- The liquid state's signature appears at once: bodies turn in alternation, **±0.847 turn**, and the sum of the rotor speeds stays near zero.
- Each active rotor stays **locked** on its neighbour's free magnet (0.0013 turn in the lab frame). The six magnet pairs stay coupled.
- Each centre moves **less than 0.1 mm**. Why so little?

---

<!-- _footer: "Added 2026-11-24, revised 2026-11-25" -->

## Why the bodies turn and the centres barely move

<div class="cols">
<div>

### Rotors locked, bodies turn
- The magnet pair is a **notch** (about 12 N of attraction): the motor's ~0.045 N·m does not pull the rotor out of it.
- The rotor stays; the motor's **reaction torque turns the shell** instead.

### Rims roll like gears
- Neighbours turn at **equal and opposite** speeds: the rims move together at the contact (about 0.10 m/s), **no slip**.

</div>
<div>

### Little net force on the centres
- Motor torques are internal; in an ideal hexagon the magnetic and contact forces cancel by symmetry.

### The counter-example
- Same voltage on all six (Hugo's run): rims rub in opposite directions, friction pushes the units, which drift by **16 to 42 mm**.
- It ran at dt = 10⁻³ s, so the size of the drift is not reliable.

</div>
</div>

---

<!-- _footer: "Added 2026-11-24, revised 2026-11-25 · journal entry 3 · results/2026-11-24-ring6-alternating/" -->

## 3. Does it last? Ring of 6, 60 s

![w:680](img/ring6_60s_frames.png)

| Roadmap criterion (step 1) | Over 60 s |
| --- | --- |
| Rotor directions keep alternating | yes, 11 900 of 11 900 samples |
| Sum of rotor speeds near zero | mean 0.0002 rad/s (vs 6 × 2.64) |
| Ring stays connected | neighbour distances within 0.1 µm, no detachment |

The roadmap asks for 2 to 5 min, and the centroid moves slowly (0.25 mm in 60 s). **Does that drift grow?**

---

<!-- _footer: "Added 2026-11-25 · journal entry 4 · results/2026-11-24-ring6-alternating-300s/" -->

## 4. Ring of 6, 300 s: it holds, but the shape moves

![w:880](img/ring6_300s_drift_shape.png)

- Step 1 criteria hold for **5 min**: alternation on all 59 900 samples, rotor sum 0.0002 rad/s, no detachment; **±146.2 turns** at a steady 2.967 rad/s.
- The drift stays **linear**: 3.4 µm/s over 300 s (1.06 mm), in a fixed direction.
- A closer look shows the hexagon also **flattens**: C and F move 0.8 mm out. It had already started at 60 s (0.18 mm).

---

<!-- _footer: "Added 2026-11-25 · results/2026-11-24-ring6-alternating-300s/" -->

## Why the hexagon can flatten

<div class="cols">
<div>

![w:470](img/ring6_300s_shape_x30.png)

</div>
<div>

- The magnet pairs hold the **sides**: neighbour distances stay within 0.3 µm.
- Nothing holds the **angles**: A and C do not touch, so the angle at B is free.
- 6 points in the plane: 12 coordinates − 3 (move and turn the whole ring) − 6 sides = **3 free shape modes**. A triangle has 0.
- The rims roll on each other, so **rim friction** does not resist. **Ground friction** should, for forces under μN ≈ 0.1 N per unit: why it does not is still open.

</div>
</div>

<div class="note">Shape at 300 s against the regular hexagon, drift and rigid rotation removed, deformation ×30. Labels: interior angle and change of distance to the centre.</div>

---

<!-- _footer: "Added 2026-11-25, revised 2026-12-01 · journal entry 5 · results/2026-11-24-ring6-dt-convergence/" -->

## 5. Is it numerical? Not the liquid state, nor the drift

<div class="cols-wide-left">
<div>

![w:460](img/ring6_dt_comparison.png)

</div>
<div>

| First 20 s | 10⁻⁴ s | 10⁻⁵ s |
| --- | --- | --- |
| Body speed | 2.967 | 2.941 rad/s |
| Alternation | 100 % | 100 % |
| Drift (20 s fit) | 4.2 | 3.7 µm/s |
| Shape spread | 0.15 | 0.94 mm |
| Magnets touching | 100 % | ~1 % |

</div>
</div>

- **The liquid state is not a numerical artefact**: same rotation and alternation at both steps.
- **Neither is the drift**: same speed at both steps; cause still open (solver tolerance untested).
- **The flattening is real in the model, but its size is not reliable**: 6× faster at 10⁻⁵ s.

<div class="note">Likely reason: at 10⁻⁵ s the magnets of each pair hover within 0.15 mm instead of resting in contact; that jitter pushes the free shape modes.</div>

---

<!-- _footer: "Added 2026-12-08 · journal entry 6 · results/2026-11-30-frustration-tests/" -->

## 6. Does the simulator ever produce disorder?

<div class="cols-wide-left">
<div>

![w:640](img/frustration_comparison.png)

</div>
<div>

Every run so far looked perfect. Three 20 s runs break one condition each:

- **Signs + + − + − −**: a pair separates at 0.69 s; the ring opens, folds into a cluster and nearly stops.
- **Voltages ±15 %**: directions still alternate, but at 12.9 s D's rotor leaves its notch and D–E slips.
- **Odd ring of 5**: frustrated at once; E–A rubs at 193 mm/s.

</div>
</div>

- **It fails when it should**: the clean liquid state comes from alternating biases on an even ring, not from a simulator that smooths everything out.

<div class="note">Columns: reference, wrong signs, unequal voltages, ring of 5. Rows: body speeds, slip at each contact, neighbour gaps. dt = 10⁻⁴ s, where the magnet contact is not converged: the instants the pairs give way are not reliable.</div>

---

<!-- _footer: "Added 2026-11-25, revised 2026-12-08 · journal entries 4 to 6 · docs/decisions.md (2026-12-01)" -->

## Step 1a: where we stood on 2026-12-01

- **Established**: the liquid state of a 6-unit ring with alternating biases holds for **5 min**, and its rotation does not depend on dt.
- **The slow drift and flattening**: < 1 mm and < 2° in 5 min, for units 70 mm across; every step 1 criterion still holds.
- **Robustness**: the state breaks when a condition is broken (entry 6).
- **Our question**: neglect the drift and move on to step 2, random starts (eq. 7)?

### The answer, at the meeting of 2026-12-01
- **Yes, the drift is negligible: step 1a is validated.**
- But before random starts: the same synchronisation in the paper's **self-oscillating solid state** (fig. 6). That is **step 1b**.

---

<!-- _class: divider -->
<!-- _footer: "Added 2026-12-08 · docs/roadmap.md, step 1b" -->

## Step 1b: the self-oscillating state

Same ring, other regime: each rotor **oscillates around its rest angle** instead of turning (paper, fig. 6 and eq. 2).

It needs the eq. 2 controller and the motor's armature inertia: **spec 007**, explained in the model deck.

---

<!-- _footer: "Added 2026-12-08 · journal entry 7 · results/2026-12-02-armature-reruns/" -->

## 7. With the armature, do the liquid results hold?

Spec 007 changes the motor in every mode (model deck). Same four runs, 20 s, with the armature:

<div class="cols-wide-left">
<div>

![w:500](img/armature_reruns_comparison.png)

</div>
<div>

| Liquid ring, 20 s | before | with armature |
| --- | --- | --- |
| Body speed | 2.97 | 3.10 rad/s |
| Alternation | 100 % | 100 % |
| Drift speed | 4.2 | 1.5 µm/s |
| Shape spread | 0.15 | 0.04 mm |

</div>
</div>

- **The liquid ring holds**, with 3 to 4 times less drift and flattening: part of them came from a chattering motor.
- Unequal voltages: same story. Wrong signs: the ring breaks further. **The ring of 5 now falls apart** instead of rubbing.

---

<!-- _footer: "Added 2026-12-08 · results/README.md, section Measures" -->

## What we measure in the self-oscillating state

- **Rotor angle θ<sub>i</sub>**: angle of the active rotor relative to the shell, counting whole turns, 0 at t = 0.
- **Bias sign s<sub>i</sub>**: the sign of θ̇<sub>i</sub> that eq. 2 remembers, +1 or −1.
- **Frequency and amplitude**: the largest peak of the spectrum of θ<sub>i</sub>, and (max θ<sub>i</sub> − min θ<sub>i</sub>) / 2, after the start ramp (t > 0.5 s).
- **Angle trend**: the linear trend of θ<sub>i</sub> over the window; if it is not small against the amplitude, a rotor left its notch and the other measures do not apply.
- **S<sub>max</sub>**: the largest value of the amplitude spectrum of θ<sub>i</sub>; **⟨S<sub>max</sub>⟩**: its mean over the units (paper eq. 19).
- **Antiphase share**: for two neighbours, the share of samples where their bias signs are opposite; 1 in perfect antiphase.

<div class="note">The measures of the liquid state (drift, shape spread, sum of the rotor speeds) still apply. Full definitions in results/README.md (Measures).</div>

---

<!-- _footer: "Added 2026-12-08 · journal entry 8 · results/2026-12-02-self-oscillating-rings/" -->

## 8. Self-oscillating rings of 6, 10 and 12 units

![w:920](img/osc_theta_neighbours.png)

- From a synchronised start, every ring holds **20 s**: neighbours in **antiphase** on 99.9 to 100 % of the samples, magnets in contact.
- The rotors stay locked on their neighbours' magnets, so **the shells swing** with them: ±1.0 rad at 2 V, ±1.3 rad at 3.25 V.

---

<!-- _footer: "Added 2026-12-08 · journal entry 8 · results/2026-12-02-self-oscillating-rings/" -->

## 8. Against the paper's fig. 6

![w:800](img/osc_phase_portraits.png)

<div class="cols">
<div>

| At 2 V | Simulation | Fig. 6, by eye |
| --- | --- | --- |
| Frequency | 1.03 Hz | about 1 Hz |
| Largest θ̇ | 5.8 rad/s | about 6 rad/s |
| Amplitude of θ | 1.01 rad, **15 % below** | about 1.2 rad |

</div>
<div>

- **N changes nothing** in the cycle (within 0.2 %); the shape spread grows with N (0.03, 0.16, 0.33 mm in 20 s).
- The cycle **leans on the electronics**: at the 6 V limit on 58 to 66 % of the samples, torque at the current cap.

</div>
</div>

---

<!-- _footer: "Added 2026-12-08 · results/README.md, section Measures · journal entry 9" -->

## The magnet pairs move a little: how we measure it

<div class="cols">
<div>

![w:560](img/offset_definition.png)

</div>
<div>

- In the GIFs of entry 8, each magnet pair moves a little along the rims at each swing.
- **Offset φ**: the angle, about A's centre, between A's active magnet and the line of centres A → B. 0 when the magnet sits on the line.
- **Why an angle**: the magnet sits on a 31 mm circle, so 1° is 0.54 mm along it, whatever the units do.
- **Why a slope**: φ follows the rotor speed θ̇, not θ. Its slope against θ̇ (° per rad/s) sums up a whole run in one number; the peak depends on how fast the cycle goes.

</div>
</div>

---

<!-- _footer: "Added 2026-12-08 · journal entry 9 · results/2026-12-04-magnet-offset-ground-torsion/" -->

## 9. What drags the pairs? The ground torsion, not converged in dt

![w:880](img/offset_causes.png)

- Ring of 6 at 3.25 V, 4 s variants. Bearings without friction: no change. **Without the ground: gone** (0.001 ° per rad/s).
- Grows with μ<sub>ground</sub>, and **doubles each time dt is halved**: not converged. The limit cycle moves by under 3 %.
- The ground's torsion friction (Chrono's NSC spinning friction) drags the pairs. → **A model fix: spec 008** (model deck).

---

<!-- _footer: "Added 2026-12-08 · journal entry 10 · results/2026-12-05-ground-torsion-clutch/" -->

## 10. With the clutch, the offset converges

<div class="cols">
<div>

![w:540](img/clutch_convergence.png)

</div>
<div>

- Spec 008 replaces the spinning friction with **one clutch per unit**: an exact Coulomb limit μ M g 2R/3.
- Slope **0.043, 0.042, 0.042 °** per rad/s at the three dt.
- Fitted as a·θ̇ + b·sgn(θ̇): the viscous part a falls from 0.128 to 0.009; what is left is a **Coulomb step** b ≈ 0.17° (0.09 mm). Peak 0.7° (0.38 mm).
- The limit cycle moves by **less than 1 %** (ring of 6 at 3.25 V: 1.313 rad, 0.84 Hz).

</div>
</div>

- **But the new GIFs show the pairs trembling.**

---

<!-- _footer: "Added 2026-12-08 · journal entry 10 · results/2026-12-05-ground-torsion-clutch/" -->

## 10. The pairs now ring at about 17.5 Hz

<div class="cols">
<div>

![w:450](img/clutch_mechanism.png)

</div>
<div>

- At a reversal the shells **stick to the ground** for about 25 ms (shaded).
- When they break free, the ground torque on each shell **flips from +limit to −limit** in milliseconds: a step load on the pairs.
- The pairs overshoot and **ring** until the next reversal: 4.7 mrad rms on the rotor, about 0.14 mm at the magnet.
- **Not numerical**: same at every dt, and sampled at every step (10 kHz) the peak stays near 18 Hz: no aliasing.

</div>
</div>

---

<!-- _footer: "Added 2026-12-08 · journal entry 10 · results/2026-12-05-ground-torsion-clutch/ · specs/IDEES.md" -->

## Where the ringing comes from: the controls

<div class="cols-wide-left">
<div>

![w:600](img/pair_vibration_controls.png)

</div>
<div>

- **Gone** without the ground torsion (0.15 mrad), and in the liquid ring, which has no reversals.
- **Nothing damps it**: the motor and eq. 2 act on θ, which barely moves in this mode; the sliding torsion is a constant torque.
- The losses the model has, at plausible values, **only reduce it** (2 to 45 %).

</div>
</div>

- **Left as it is**: the real robot must have a loss the model lacks. Picking one until the GIF looks smooth would be tuning; it has to be **measured**.

---

<!-- _footer: "Added 2026-12-08 · docs/roadmap.md · docs/decisions.md · specs/IDEES.md" -->

## Where we stand

- **Step 1b holds for 20 s** (N = 6, 10, 12), close to fig. 6 at 2 V. **The ground torsion converges** in dt (spec 008).
- **Open**: the real loss that damps the 17.5 Hz ringing of the pairs; the entry 5 flattening, to recheck (the old ground torsion is a suspect).
- **Next**: find that loss, recheck entry 5, then step 2: random starts, for both states.

### Questions for you
- Is 0.0145 kg·m² the right effective rotor inertia? Does the paper's I<sub>θ</sub> leave the motor out?
- What current can the motor driver give (we assume 0.4 A)?
- On which support do the robots run? Do the real magnet pairs move or ring (raw videos would tell)?
- Is 20 s from a synchronised start enough for step 1b, or do you want longer runs first?
