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

<!-- _footer: "Added 2026-12-08, revised 2026-12-08 · spec 007, Expected behaviour and Physics · paper eq. 2, 7, 27" -->

## A closed-loop motor mode: eq. 2 (oscillator mode)

<div class="flow"><div class="box tint" style="font-size:1.15em">U<sub>i</sub> = s<sub>i</sub> |u<sub>i</sub>| r(t) − (α η0 θ̇<sub>i</sub> + G θ<sub>i</sub>) / k</div></div>

With the motor law, it acts on the rotor angle θ (relative to the shell) as (eq. 27):

<div class="flow" style="font-size:0.92em">
<div class="box red dashed"><span class="badge">NEW</span><b>Spring</b> G<small>pulls θ&nbsp;back to&nbsp;0</small></div>
<div class="op">+</div>
<div class="box red dashed"><span class="badge">CHANGED</span><b>Damping</b> (1 + α) η0<small>was η0; α&nbsp;=&nbsp;−0.9: 10&nbsp;%&nbsp;left</small></div>
<div class="op">+</div>
<div class="box red"><b>Drive</b> along&nbsp;the&nbsp;motion<small>k (|u| − u*) sgn(θ̇)</small></div>
<div class="arrow">⇒</div>
<div class="box result">Limit cycle<small>one unit, |u| > u* ≈ 0.105&nbsp;V</small></div>
</div>

<div class="flow"><div class="box tint">G = α = 0 &nbsp;⇒&nbsp; u<sub>i</sub> = |u| sgn(θ̇<sub>i</sub>): <b>eq. 7</b>, the liquid controller of step 2, for free</div></div>

- k = 0.229 N·m/V and η0 = 0.230 N·m·s/rad from the motor (paper, fig. 8: 0.229, 0.231); G&nbsp;=&nbsp;1&nbsp;N·m/rad, α = −0.9 from fig. 6.
- s<sub>i</sub>: the remembered sign of θ̇<sub>i</sub>; r(t): the 0.5 s start ramp. One voltage function per motor mode (Victor's choice).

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

<!-- _footer: "Added 2026-12-08, revised 2026-12-08 · spec 007, Physics · specs/007-self-oscillation/probes/" -->

## How the armature is built

<div class="flow" style="font-size:0.82em">
<div class="stack"><div class="box">Shell</div><div class="box red">Active rotor</div></div>
<div class="stack"><div class="arrow">→</div><div class="arrow">→</div></div>
<div class="stack"><div class="box tint">shaft<sub>s</sub><small>10⁻⁶ kg·m²</small></div><div class="box tint">shaft<sub>r</sub><small>10⁻⁶ kg·m²</small></div></div>
<div class="arrow">⇉</div>
<div class="box blue"><b>Planetary</b><small>ω<sub>arm</sub> = ω<sub>shell</sub> + β θ̇<br>β = 379</small></div>
<div class="arrow">→</div>
<div class="box"><b>Armature</b><small>J<sub>m</sub> = 10⁻⁷ kg·m²</small></div>
<div class="arrow">⇒</div>
<div class="box result">β² J<sub>m</sub> ≈ 0.0145 kg·m²<small>on θ, where the motor acts</small></div>
</div>

- **Found while implementing spec 007**: PSOR converges on the planetary only if shaft<sub>s</sub> and shaft<sub>r</sub> carry about 10⁻⁶ kg·m², taken off the shell and the rotor (totals unchanged).
- Checked against the analytic mass matrix within 10⁻⁵.
- <span class="muted"><b>Rejected: 0.0145 kg·m² added to the rotor body.</b> In the ring the magnets hold the rotor and the shell moves: the inertia must act on the relative motion.</span>
- <span class="muted"><b>Rejected: an explicit torque −I θ̈</b> from finite differences: 0.0145 against body inertias near 10⁻⁵ kg·m² makes it unstable.</span>

---

<!-- _footer: "Added 2026-12-08 · spec 007, Findings · results/2026-11-24-ring6-alternating (before) · local spec 007 run (after)" -->

## What the armature changed, in every mode

<div class="cols-wide-left">
<div>

![w:500](img/model_armature_torque.png)

</div>
<div>

- **Torque**: flips every step → steady 0.031&nbsp;N·m
- **Body speed**: 2.97 → 3.10&nbsp;rad/s
- **Rotor speed**: jumped 2.6–3.4 → steady
- **Time constant**: 6&nbsp;×&nbsp;10⁻⁵&nbsp;s (below dt) → 0.06&nbsp;s
- **In every mode** (Victor's choice)

</div>
</div>

- **Why**: without it the motor law is stiff at dt = 10⁻⁴ s; with it, k U − η0 ω sets the speed. Liquid runs rerun: entry 7.

<div class="note">Before: one 200 Hz sample every 50 steps sees one phase of the flip; grey band = its real range. <code>armature_inertia = 0</code> gives the old model back.</div>

---

<!-- _footer: "Added 2026-12-08 · spec 007, Findings · docs/decisions.md (2026-12-02)" -->

## Making eq. 2 run in a ring: the sign

<div class="cards">
<div class="card">

### 1. Sign threshold ε = 10⁻³ rad/s

**At 0.05 rad/s, the rotor sticks.**

- At ε = 0.05 rad/s (the friction smoothing), the fig. 8F rotor stops at θ = 0.229 rad: between 0 and −ε, drive and friction both hold it.
- At 10⁻³ rad/s it oscillates, as in the paper. Found while implementing spec 007.

</div>
<div class="card blue">

### 2. Sign hold during the start ramp

**Without it, the rotors leave their notches.**

- The magnets closing the 50 µm gap turn every rotor one way: **all signs → −1** in 0.05&nbsp;s.
- All motors push the same way: each rotor oscillates alone in a still shell.
- With the hold (Victor's choice), the start is synchronised, as step 1b asks.

</div>
</div>

<div class="note">The remembered sign replaces the paper's noisy sgn: runs stay deterministic, and the chatter of the real robots (fig. 8E) is not reproduced.</div>

---

<!-- _footer: "Added 2026-12-08 · docs/decisions.md (2026-12-02) · spec 007, Torque cap · journal entry 8" -->

## Voltage, current and torque limits

<div class="cols-wide-left" style="grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr)">
<div>

![w:450](img/model_voltage_saturation.png)

</div>
<div>

| Limit | Origin |
| --- | --- |
| **6 V** supply | Paper: "3.3- and 6-V regulation" |
| **0.4 A**, so 0.88 N·m at most | Estimate |
| Torque cap **1.0 N·m** (oscillator config; 0.1 by default) | Estimate |

</div>
</div>

- Eq. 2 asks for more than 6 V: the voltage is at the limit on **58 to 66 % of the samples**, and the torque at the current cap, as in the paper (fig. 8G, S5B). **The cycle depends on these limits.**
- The default 0.1 N·m cap would clip the cycle: the spring alone needs 0.3&nbsp;N·m at the paper's 0.30&nbsp;rad.

---

<!-- _footer: "Added 2026-12-08 · spec 007, Planned tests and Review" -->

## How spec 007 was checked

| Check | Result |
| --- | --- |
| Unit tests: k, η0 against fig. 8; eq. 2 by hand, its reduction to eq. 7; sign update; analysis | <span style="color:#1f8a3a"><b>✓</b></span> |
| Armature alone: θ̈ = τ / (I<sub>θ</sub> + β² J<sub>m</sub>) | <span style="color:#1f8a3a"><b>✓</b></span> within 1 % |
| Isolated rotor against fig. 8F | <span style="color:#1f8a3a"><b>✓</b></span> 7.29 rad/s, 0.295 rad |
| Old modes with `armature_inertia = 0`: four short runs against `main` | <span style="color:#1f8a3a"><b>✓</b></span> identical |
| Review: η0 left out the gear efficiency (the damping could turn negative) | <span style="color:#1f8a3a"><b>✓</b></span> fixed |
| Review: the run JSON named the wrong sign threshold | <span style="color:#1f8a3a"><b>✓</b></span> fixed |
| Review: no flag for a rotor leaving its notch | <span style="color:#1f8a3a"><b>✓</b></span> fixed: angle trend |
| Review: missing tests | <span style="color:#1f8a3a"><b>✓</b></span> added |
| `speed` mode PI gains tuned without the armature | left as is (`docs/model.md`) |
| `rotor_perturbation_rad` moves θ = 0 for unit A | left as is (default 0) |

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

<div class="cols">
<div>

![w:520](img/model_spinning_vs_dt.png)

</div>
<div>

- Until spec 008: Chrono's NSC **spinning friction**, limit μ<sub>ground</sub> N 2R/3.
- **Probe**: one shell (98 g), tipping blocked, spun by T = 2 × limit.
- **The resistance grows as dt shrinks**: the solver inflates the normal reaction by k ω, with k·dt ≈ 2.5 µN·s per rad/s, a **spurious viscous torsion**.
- Below the limit, and in translation, the friction is correct.

</div>
</div>

<div class="note">Also from the probe: spin-down from 5 rad/s in 0.163, 0.154, 0.141 s at the three dt, against 0.174 s for Coulomb; k = 25, 51, 95 mN per rad/s.</div>

---

<!-- _footer: "Added 2026-12-08 · spec 008 and its Review · docs/decisions.md (2026-12-05)" -->

## <span class="tag">v2</span> Ground torsion: one clutch per unit (spec 008)

<div class="flow" style="font-size:0.9em">
<div class="box">Shell<small>z rotation</small></div>
<div class="arrow">→</div>
<div class="box tint">shaft<small>10⁻⁶ kg·m²</small></div>
<div class="arrow">→</div>
<div class="box red"><b>Clutch</b><small>limit μ<sub>ground</sub> M g 2R/3 = 2.243 mN·m</small></div>
<div class="arrow">→</div>
<div class="box">Fixed ground</div>
</div>

<div class="cols">
<div>

![w:430](img/model_clutch_law.png)

</div>
<div>

- **N = M g**: axes vertical, side forces horizontal. Engaged only on the ground. No physical default changes.
- **Probe**: sticks at 0.5 and 0.99 × limit; at 2 × limit, ω = (T − limit) t / I to five digits; **same at the three dt**.
- **Rejected**: the tanh torque planned on 2026-12-04 (a smoothing speed, so shells creep).
- **Review**: with APGD, ω twice the Coulomb value; the code refuses APGD with the clutch.

</div>
</div>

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
