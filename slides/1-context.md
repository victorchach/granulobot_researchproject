---
marp: true
theme: granulobot
paginate: true
header: "Granulobot simulation · 1. Context"
---

<!-- _class: title -->
<!-- _paginate: false -->
<!-- _header: "" -->

# Granulobot simulation

1. Context and goal

PIR, INSA Lyon, 2026 · Victor and Hugo
Supervisors: Baudouin Saintyves (Inria / INSA, CITI lab), Olivier Simonin

---

<!-- _footer: "Added 2026-11-24 · Saintyves, Spenko, Jaeger, Science Robotics 9, eadh4130 (2024), Fig. 1" -->

## Granulobots

![w:740](img/paper_fig1_granulobots.png)

- Gear-like units with **one actuator each**, coupled by magnets: an <span style="color:#c8102e">**active magnet**</span> driven by the motor, a <span style="color:#1f5fa8">**free magnet**</span> on a pivot.
- Aggregates self-assemble, reconfigure, and show **solid-like and liquid-like** collective states.


---

<!-- _footer: "Added 2026-11-24" -->

## The PIR assignment

- **Two subgroups**: one optimises the robot firmware, the other builds a **software simulator** of the aggregate.
- The simulator should make it easier to **test distributed algorithms** and to **scale to more units** than the hardware allows.
- Both platforms then implement strategies that let an aggregate **find a self-coordinated locomotion state from arbitrary initial parameters**.
- If time allows: compare simulation and hardware.

<div class="note">Sujet 15, PIR Granulobots 2026 (references/Sujet_15_PIR_Granulobots_2026.pdf).</div>

---

<!-- _footer: "Added 2026-11-24, revised 2026-12-08" -->

## Our approach

<div class="cols">
<div>

### Simulator
- **PyChrono 10** multibody engine.
- **NSC contacts**: rigid contacts and exact Coulomb friction, solved as constraints.
- Replaces last year's **spring-damper model**: contact stiffness and damping, plus a spring link between neighbours to hold the ring together. Its constants had to be tuned, and stiff ones made the time step unstable.

</div>
<div>

### Focus
- First the aggregate's **collective states**: the **active liquid state** of a ring of 6 units, then the **self-oscillating solid state**.
- Then convergence to these states from any start.
- Later, **calibrate** against the real robots.
- Why: the paper builds its **locomotion gaits** on these states (Fig. 7), which is where the assignment leads.

</div>
</div>

---

<!-- _footer: "Added 2026-11-24, revised 2026-12-08" -->

## Target 1: the active liquid state

<div class="cols-wide-left">
<div>

![w:640](img/paper_fig4_liquid_state.png)

</div>
<div>

- Closed chain of units, each motor biased with the **same magnitude**.
- Neighbours rotate in **opposite directions**, and the **sum of the rotation speeds stays near zero**.
- Open loop: alternating biases u<sub>i</sub> = (−1)<sup>i</sup> |u| (eq. 8).
- Self-organising: u<sub>i</sub> = |u| sgn(dθ<sub>i</sub>/dt) (eq. 7) reaches it after a transient.

</div>
</div>

<div class="note">Saintyves et al. (2024), Fig. 4 A–B (N = 10 units).</div>

---

<!-- _footer: "Added 2026-12-08 · Saintyves, Spenko, Jaeger, Science Robotics 9, eadh4130 (2024), Fig. 6 · docs/roadmap.md, step 1b" -->

## Target 2: the self-oscillating solid state

<div class="cols-wide-left">
<div>

![w:430](img/paper_fig6_self_oscillating.png)

</div>
<div>

- Closed loop (eq. 2): each unit senses its rotor angle θ and speed θ̇; a **spring G** pulls the rotor back, a **bias |u| > u\*** drives it along its motion.
- Each rotor **oscillates around its rest angle** on a limit cycle (A).
- In a ring, **neighbours oscillate in antiphase** (B), every unit keeps the same cycle (C), and the contour stays still.
- Chosen at the meeting of 2026-12-01 as the next state to synchronise, before random starts.

</div>
</div>

<div class="note">Saintyves et al. (2024), Fig. 6 A–C. G = 1.0 N·m/rad; (A) one isolated unit; (B, C) a ring of N = 10 units, |u| = 2 V, α = −0.9.</div>

---

<!-- _footer: "Added 2026-11-24, revised 2026-12-08 · docs/roadmap.md, results/journal.md" -->

## Roadmap

| Step | Goal | Status |
| --- | --- | --- |
| **1a** | Ring of 6, alternating biases (eq. 8): keep the liquid state for 2 to 5 min | <span class="tag">validated</span> holds 5 min; slow drift neglected (meeting of 2026-12-01) |
| **1b** | Rings of N units, eq. 2: keep the self-oscillating state from a synchronised start | <span class="tag blue">in progress</span> holds 20 s for N = 6, 10, 12; close to fig. 6 at 2 V |
| **2** | Reach each state from random starts (eq. 7 for the liquid, eq. 2 for the solid), choose a metric | <span class="tag grey">next</span> |
| **3** | Compare with the real robots, calibrate magnets, friction, motor | <span class="tag grey">later</span> |

- Cross-cutting: two friction regimes (magnetic contacts roll, steric contacts slip), the paper's dimensions, computing time.
