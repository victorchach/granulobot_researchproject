---
marp: true
theme: granulobot
paginate: true
header: "Granulobot simulation · 2. How the simulator works"
---

<!-- _class: title -->
<!-- _paginate: false -->
<!-- _header: "" -->

# Granulobot simulation

2. How the simulator works

The physics behind each run: bodies, forces, contacts, time step

---

<!-- _footer: "Added 2026-11-24, revised 2026-11-25 · docs/model.md · src/granulobot/model/unit.py" -->

## One unit: four rigid bodies

<div class="cols">
<div>

![w:560](img/model_unit.png)

</div>
<div>

- **Shell** 44 g, **active rotor** 36 g, **free rotor** 10 g, **outer free wheel** 8 g: 98 g in all (paper).
- The motor acts **between the active rotor and the shell**: an internal torque τ, with −τ on the shell. Never an external torque.
- The free rotor and the wheel turn on pivots with a small friction.
- Units lie flat; a guide keeps the axes vertical. Motion is **planar**: forces in XY, torques about Z.

</div>
</div>

---

<!-- _footer: "Added 2026-11-25, revised 2026-12-08 · src/granulobot/model/motor.py · paper, fig. 8" -->

## <span class="tag grey">v1</span> The motor

<div class="cols">
<div>

![w:520](img/model_motor.png)

</div>
<div>

- DC motor, inductance neglected: **U − K<sub>e</sub> β ω = R I**, torque **τ = β K<sub>t</sub> I** after the gearbox.
- ω is the rotor speed **relative to the shell**. β = 379, R = 9.6 Ω, K<sub>t</sub>, K<sub>e</sub> from the paper (fig. 8), not yet our motor.
- At 3.25 V: about 3.2 rad/s with no load (≈ 31 rpm). Torque capped at 0.1 N·m.
- Internal dry friction 0.024 N·m, smoothed (tanh). Voltages ramp up over 0.5 s.

</div>
</div>

---

<!-- _footer: "Added 2026-12-08 · spec 007, Expected behaviour and Physics · paper eq. 2, 7, 27" -->

## A closed-loop motor mode: eq. 2 (oscillator mode)

<div class="note" style="font-size:1.25em; text-align:center">U<sub>i</sub> = s<sub>i</sub> |u<sub>i</sub>| r(t) − (α η0 θ̇<sub>i</sub> + G θ<sub>i</sub>) / k</div>

- θ<sub>i</sub>, θ̇<sub>i</sub>: angle and speed of the active rotor **relative to its shell**; s<sub>i</sub>: the sign of θ̇<sub>i</sub>, remembered; r(t): the 0.5 s start ramp, on the bias only.
- With the motor law it reads (eq. 27) as **a spring G**, a damping **reduced to (1 + α) η0**, and a drive that **always pushes along the motion**. Above u* ≈ 0.105 V an isolated unit settles on a limit cycle.
- k = 0.229 N·m/V and η0 = 0.230 N·m·s/rad come from the motor parameters (paper, fig. 8: 0.229 and 0.231). G = 1 N·m/rad and α = −0.9 come from fig. 6, the same for every unit.
- **Eq. 7 for free**: with G = α = 0 the law is u<sub>i</sub> = |u| sgn(θ̇<sub>i</sub>), the self-organising controller of step 2.
- Each motor mode now has its own voltage function (Victor's choice): `open_loop_voltage`, `speed_voltage`, `oscillator_voltage`.

---

<!-- _footer: "Added 2026-12-08 · spec 007, Physics · docs/decisions.md (2026-12-02)" -->

## <span class="tag">v2</span> The motor gets its armature inertia

- **The paper's numbers need it.** Its oscillation frequencies and damping ratios (fig. 8E, F) fit an effective inertia of **0.0145 kg·m²** on θ: G / ω0² = 0.5 / 5.88² = 1 / 8.31².
- The paper states I<sub>θ</sub> = 0.036 kg × (0.020 m)² = **1.44 × 10⁻⁵ kg·m²**, 1000 times less, and that was all our rotor had.
- **The motor's armature seen through the gearbox** gives it: β² J<sub>m</sub>, with β = 379 and J<sub>m</sub> ≈ 1.0 × 10⁻⁷ kg·m², a usual value for a small DC motor.
- **Check**: an isolated rotor under eq. 2 (previous slide) at the values of fig. 8F gives **7.29 rad/s and 0.295 rad**; the paper predicts 7.29 rad/s and 0.30 rad.
- Without it, an isolated rotor at G = 1 N·m/rad and α = −0.9 would oscillate at ω0 ≈ 264 rad/s and be overdamped (ζ ≈ 3), against 8.3 rad/s and ζ ≈ 0.1 in the paper.

<div class="note">To confirm with the supervisor: is 0.0145 kg·m² the right effective inertia, and does the stated I<sub>θ</sub> leave the motor out?</div>

---

<!-- _footer: "Added 2026-12-08 · spec 007, Physics · specs/007-self-oscillation/probes/" -->

## How the armature is built

```
shell ──── body-rotation link ──── shaft_s ─┐
                                            ├── planetary ──── armature shaft, J_m
rotor ──── body-rotation link ──── shaft_r ─┘
           ω_arm − β ω_rotor + (β − 1) ω_shell = 0      (Willis relation)
```

- The armature turns at ω<sub>arm</sub> = ω<sub>shell</sub> + β θ̇, so its energy puts **β² J<sub>m</sub> on the relative angle θ**, where the motor acts.
- **Rejected: 0.0145 kg·m² added to the rotor body.** In the ring the magnets hold the rotor and the shell moves: the inertia must act on the relative motion.
- **Rejected: an explicit torque −I θ̈** from finite differences: 0.0145 against body inertias near 10⁻⁵ kg·m² makes it unstable.
- **Found while implementing spec 007**: PSOR converges on the planetary constraint only if shaft_s and shaft_r carry about 10⁻⁶ kg·m², taken off the shell and the rotor. Checked against the analytic mass matrix within 10⁻⁵.

---

<!-- _footer: "Added 2026-12-08 · spec 007, Findings · docs/decisions.md (2026-12-02)" -->

## What the armature changed, in every mode

- Without it, the rotor's time constant I<sub>θ</sub> / η0 ≈ 6 × 10⁻⁵ s is **shorter than dt = 10⁻⁴ s**: the motor law is stiff.
- In the liquid ring at dt = 10⁻⁴ s, the motor torque **flipped sign at every step** (+0.1 then −0.05 N·m), and the relative speed jumped between 2.6 and 3.4 rad/s.
- With it, the time constant is 0.06 s: the torque is steady at 0.031 N·m and the body speed is **3.10 rad/s** (2.97 before), the motor balance k U − η0 ω.
- **Kept in every mode** (Victor's choice): it is the real motor, not a setting of the controller. `armature_inertia = 0` gives the old model back exactly.
- → The kept liquid-state runs were rerun with it (results deck, entry 7).

---

<!-- _footer: "Added 2026-12-08 · spec 007, Findings · docs/decisions.md (2026-12-02)" -->

## Making eq. 2 run in a ring: the sign

- **The threshold ε.** s<sub>i</sub> flips when θ̇<sub>i</sub> passes ±ε. With ε = 0.05 rad/s (the smoothing speed of the dry friction), the rotor of fig. 8F **stops** at θ = 0.229 rad: between 0 and −ε, drive and friction both hold it.
- With **ε = 10⁻³ rad/s** (found while implementing spec 007) it oscillates, as in the paper, where drive and friction flip together.
- **The sign hold during the start ramp** (Victor's choice). Without it, the magnets closing the 50 µm initial gap turned every rotor slightly the same way, and **all signs became −1** within 0.05 s.
- All motors then pushed the same way, **pulled the rotors out of their notches**, and each rotor oscillated alone in a still shell.
- With the hold, the alternating signs of the config stay until the end of the ramp: the start is synchronised, as step 1b asks.

<div class="note">The remembered sign replaces the paper's noisy sgn: runs stay deterministic, and the chatter of the real robots (fig. 8E) is not reproduced.</div>

---

<!-- _footer: "Added 2026-12-08 · docs/decisions.md (2026-12-02) · spec 007, Torque cap · journal entry 8" -->

## Voltage, current and torque limits

| Limit | Value | Origin |
| --- | --- | --- |
| Supply voltage | 6 V | Paper: "3.3- and 6-V regulation" (Materials and Methods) |
| Current cap | 0.4 A, so 0.88 N·m at most | Estimate |
| Torque cap | 0.1 N·m by default, **1.0 N·m** in the oscillator config | Estimate ("mechanical protection") |

- The default torque cap would clip the cycle: the spring alone needs 0.3 N·m at the paper's 0.30 rad. The oscillator config raises it and lets the current cap act.
- Eq. 2 asks for more than 6 V: in the rings, the voltage sits at the limit on **58 to 66 % of the samples**, and the torque at the current cap.
- The paper sees the same saturation (fig. 8G, S5B). **The cycle depends on these limits**, so they are part of the model, not numerical guards.

---

<!-- _footer: "Added 2026-12-08 · spec 007, Planned tests and Review" -->

## How spec 007 was checked

- **Tests**: k and η0 against fig. 8; eq. 2 against hand values and its reduction to eq. 7; the sign update; the analysis on synthetic sines; the armature alone (θ̈ = τ / (I<sub>θ</sub> + β² J<sub>m</sub>) within 1 %); the isolated rotor against fig. 8F.
- **The old modes do not move**: with `armature_inertia = 0`, four short runs (voltage, speed, torque, hexagon) are identical to `main`.
- **Independent review, fixed**: η0 left out the gear efficiency (the net damping could turn negative); the run JSON named the wrong sign threshold; no flag for a rotor leaving its notch (the angle trend was added); missing tests.
- **Left as is**: the `speed` mode PI gains were tuned without the armature (noted in `docs/model.md`); `rotor_perturbation_rad` moves θ = 0 for unit A (default 0, used only with the motors off).

---

<!-- _footer: "Added 2026-11-25, revised 2026-12-08 · src/granulobot/model/magnets.py, contacts.py" -->

## What acts between two units, and with the ground

![w:930](img/model_pair_forces.png)

- **Magnets**: finite cylinders, axial poles, 1.45 T (assumed), between **every pair of magnets**.
- **Coulomb friction**: shells μ<sub>s</sub> = 0.6, ground μ<sub>g</sub> = 0.1 (estimates). The torsion on the ground has its own slides, after the contacts.

---

<!-- _footer: "Added 2026-11-25, revised 2026-12-01 · docs/decisions.md, \"Hugo's rim friction model on hold\"" -->

## Friction at the rims: one μ, or one per type of contact?

- **What we use**: one Coulomb coefficient for every shell contact, μ = 0.6 (estimate).
- **Hugo's alternative**: friction that depends on the contact. **Steric** contacts (shells touching, no magnets facing) slide, μ = 0.05; **magnetic** contacts grip, μ = 1.0. Values exploratory, no source yet.
- **Why it is on hold**: it only matters where rims slip. In the ring of 6 they roll without slipping, and every contact is magnetic: both models give the same rotation (−0.848 against −0.847 turn at 2 s).
- **When it will matter**: steric contacts and slipping, as in random starts, collisions and other shapes (a 2 × 3 rectangle has one steric contact).

---

<!-- _footer: "Added 2026-11-24, revised 2026-11-25 · docs/decisions.md · src/granulobot/model/contacts.py" -->

## Contacts: rigid constraints, not springs

![w:880](img/model_contacts.png)

- The contact force is an **unknown**, solved at each step: no overlap, exact Coulomb (stick below μN, slip at μN).
- No stiffness to tune; only a tiny compliance (10⁻⁷ to 10⁻⁸ m/N) to share load between flush contacts.

---

<!-- _footer: "Added 2026-12-08 · spec 008, Need · docs/decisions.md (2026-12-05) · journal entries 9 and 10" -->

## <span class="tag grey">v1</span> Ground torsion: the spinning friction grows as 1/dt

- Until spec 008, the torsion of each shell on the ground was Chrono's NSC **spinning friction**, limit μ<sub>ground</sub> N 2R/3 (a disc under uniform pressure).
- **Probe**: one shell (98 g) on the ground, tipping blocked, a torque T about z. Coulomb limit **2.243 mN·m**.

| dt (s) | 10⁻⁴ | 5 × 10⁻⁵ | 2.5 × 10⁻⁵ | Coulomb |
| --- | --- | --- | --- | --- |
| Normal force excess k, mN per rad/s | 25 | 51 | 95 | 0 |
| Resistance at T = 2 × limit, mN·m | 2.37 | 2.49 | 2.67 | 2.243 |
| Spin-down from 5 rad/s, s | 0.163 | 0.154 | 0.141 | 0.174 |

- While the shell spins, the solver **inflates the normal reaction** by k ω, with k·dt ≈ 2.5 µN·s per rad/s: a spurious viscous torsion that grows as 1/dt. Below the limit, and in translation, the friction is correct.

---

<!-- _footer: "Added 2026-12-08 · spec 008 and its Review · docs/decisions.md (2026-12-05)" -->

## <span class="tag">v2</span> Ground torsion: one clutch per unit (spec 008)

- Each unit gets a **1D clutch** (`ChShaftsClutch`) from its shell's z rotation to a fixed shaft, with limit **μ<sub>ground</sub> M g 2R/3**: exact stick below, slip at the limit, no smoothing speed.
- **N = M g**: the axes are vertical and every side force is horizontal (the probe measured M g). Engaged only while the unit is on the ground. No physical default changes.
- **Probe**: sticks at 0.5 and 0.99 × limit; at 2 × limit, ω matches (T − limit) t / I to five digits; the three dt give identical results.
- **Review finding**: with the APGD solver the clutch barely holds (ω twice the Coulomb value). The code now refuses APGD with the clutch; PSOR is the default.
- **Replaced**: the plan of 2026-12-04 was a smoothed (tanh) torque computed in the code. After the probe of 2026-12-05, spec 008 (approved by Victor) took the clutch: no smoothing speed, no creep, the same 1D shafts as the armature.

---

<!-- _footer: "Added 2026-11-25, revised 2026-12-08 · src/granulobot/simulation/loop.py · docs/architecture.md" -->

## One time step

![w:740](img/model_timestep.png)

- Motor and magnetic forces come **from the current state**; contact forces, the armature shafts and the ground clutches from the **solver** (PSOR).
- dt = 10⁻⁵ s by default (4 min of computing per simulated second); 10⁻⁴ s for long runs.

---

<!-- _footer: "Added 2026-11-24, revised 2026-12-08 · docs/model.md, \"Parameter origins\" · journal entries 5 and 10" -->

## Where the numbers come from

| Parameters | Origin |
| --- | --- |
| R = 35 mm, H = 50 mm, magnets Ø 8 × 10 mm, axial | Hugo's prototype (to measure) |
| Mass 98 g, active rotor, motor constants | Paper, fig. 8 (not our motor yet) |
| Armature J<sub>m</sub> = 10⁻⁷ kg·m²; G = 1 N·m/rad, α = −0.9 | Derived from fig. 8E, F (to confirm); paper, fig. 6 |
| 6 V supply; 0.4 A current cap | Paper; estimate |
| 3.25 V target | Estimate: about 30 rpm without load |
| μ shells 0.6, μ ground 0.1, other masses | Estimates, to measure |
| Remanence 1.45 T (N54) | Assumed, to confirm |
| dt, softening, tolerances, sign threshold, shaft inertias | Numerical, checked by convergence |

> **Convergence in dt, partly established.** The liquid rotation is the same at 10⁻⁴ and 10⁻⁵ s, but the magnet contact and the slow flattening are not (entry 5). The ground torsion converges since spec 008 (entry 10).

---

<!-- _footer: "Added 2026-11-25, revised 2026-12-08 · docs/model.md · journal entry 10" -->

## What the model leaves out

- **Planar projection**: the units cannot tip; tipping moments are dropped, and the magnets' centres are assumed at the same height.
- **No gear teeth** on the rims: they are smooth cylinders with Coulomb friction.
- **Motor**: no inductance; the armature inertia is in (spec 007), but the internal dry friction is smoothed, so there is no exact static threshold.
- **No damping of the magnet pair rocking**: the pairs ring at about 17.5 Hz after each reversal; the loss that damps it on the robots is not known yet.
- **To calibrate on the robots**: magnet pull-off force, motor speed with and without load, friction between shells and on the table.
