# Decisions

Newest first. Each entry gives the decision and the reason for it.

## 2026-12-28: step 2 asks from which realistic starts the ring converges, not whether it converges from any start

- **What (Victor's choice; the work itself is for later).** Step 2 no
  longer assumes that "the ring must converge from any start, however long
  it takes" (roadmap wording since the late-October meeting, with no source
  behind it). The question becomes: *starting the way the real robots
  start (at rest, switched on by a global command) and with the
  imperfections of a real start, which state does the ring reach, and how
  does that depend on the drive voltage?* The answer is a map, start ×
  voltage → converges, stays broken or falls apart, to compare with the
  paper's hysteresis (Fig. 6D) and with a video of the real ring.
- **What the paper says** (Saintyves et al. 2024, `references/`):
  - Liquid state, eq. 7: "the mechanical coupling then drives a
    self-organization process that, after a brief transient regime,
    converges to a state with bias voltages of opposite sign on
    neighboring units" (Fig. 4A, movie S2). An experimental observation;
    the starts are not specified, and it is about the signs, not the shape.
  - Solid state, eq. 2: synchronisation is observed "in a closed loop of
    an even number of units that all have the same parameters and that
    remain unperturbed", all units turned on at t = 0 with the rotors "at
    rest with θ = 0 and θ̇ = 0" (Fig. 6B, Materials and Methods). The
    transition between disordered and synchronised dynamics is "strongly
    hysteretic" (Fig. 6D): "for a certain range of bias values |u|, the
    Granulobot aggregate can be in two states, with and without a limit
    cycle", and a mechanical perturbation can switch between them. With
    different damping parameters the units still self-organise but lose
    synchronisation (Fig. 6E).
  - So convergence is not guaranteed in either state, and in the solid
    state it depends on |u|.
- **Consequences.**
  - Random initial rotor angles and speeds (Hugo's entry 13, and the
    "seeded initial rotor phases" of the integration entry below) are
    dropped as a start: a real rotor starts at rest in its magnetic notch.
    Entry 13 stays archived; at most such a start could serve as a
    numerical perturbation test.
  - The sign patterns of entry 15 stay a valid start, but which pattern is
    realistic depends on what the firmware does at switch-on, when
    sgn(θ̇) = 0. If the real units all start in the same direction,
    `same6` is the realistic liquid start, and it breaks in the model while
    the paper reports convergence: that would be a model discrepancy to
    look at first.
- **The start ingredients, from the cheapest:** initial positions (done,
  spec 011); initial signs (done, entry 15, at 3.25 V); the drive voltage,
  1 to 2 V (no code); unequal |u| per unit (no code, `target_voltages`);
  unequal α per unit, as in Fig. 6E (a small spec: α is a single value
  today); staggered switch-on times (a small spec: with the voltage
  schedule, a unit at 0 V in the first entry always takes the + sign);
  a hit after synchronisation (a spec, `specs/IDEES.md`).
- **Order, when the work resumes.**
  1. Ask the supervisor: the drive voltage the real robots can take, what
     the firmware does at switch-on (the first sign of eq. 7 and eq. 2),
     and how the units are switched on in the experiments (all at once?).
  2. With no code: the five sign patterns of entry 15 at 1.7 V, liquid and
     solid, and one run with unequal |u|.
  3. Then the small specs (α per unit, staggered switch-on).
- **Why.** The roadmap wording was stronger than the paper, and a start
  that the real robots cannot have (rotors already moving) cannot be
  compared with them. Entry 15 also showed that the outcome depends on the
  pattern, and entry 13 suggests it depends on the voltage.
- **Victor's answers (2026-12-29).**
  - Drive voltage: the real robots are usually driven between 0.5 and
    2 V. The 3.25 V of the table runs (decided 2026-12-01) is outside that
    range: step 2 runs use the real range from now on, and the runs kept
    at 3.25 V stay valid as model results, to be read as such.
  - The firmware's first sign at rest: not known yet. To find out from
    the firmware (the other PIR subgroup works on it) or the supervisor.
  - Switch-on: the robots take a global command and one-by-one commands,
    so simultaneous and staggered switch-on are both realistic starts.
  - The reminders to the supervisor (gyro measurement, video) wait one or
    two weeks: holidays.
  - The five sign patterns at 1.7 V were run on 2026-12-29 (journal
    entry 16).

## 2026-12-28: integrate Hugo's branches into `main`, one implementation per feature

- **What (Victor's choice; Hugo agreed on 2026-12-28 and leaves the repo
  alone while it is done).** Hugo's open
  branches (`feature/010-vertical-ring`, `feature/012-floor-locomotion`,
  `feature/013-accelerometer`) are not merged as they are. Victor and
  Claude Code integrate them, with Hugo's agreement, one `feature` spec at
  a time:
  1. spec 014, one vertical-plane mode with gravity, rebuilt on top of
     `main` and spec 011 from the code of 012, with 010 folded in;
  2. later, what makes Hugo's results rerunnable (a voltage schedule, seeded
     initial rotor phases), when it is needed (the voltage schedule is spec
     015; seeded phases were dropped as a step 2 start, see the entry
     above);
  3. spec 013 (accelerometer) is postponed, not dropped (see below).
- **Design choices for spec 014 (Victor, 2026-12-28).**
  - A new field `scene` = `table` (the current flat support, default),
    `floor` (spec 012) or `suspended` (spec 010). `ground_model` keeps its
    meaning, the contact model of the table (`equivalent_disc` or
    `bullet`): 42 kept result JSONs use it, and overloading it with the
    scene would mix two independent choices.
  - One CLI flag, `--scene`; no `--floor` or `--vertical`. The configs
    cover the scenarios.
  - In `suspended`, the pinned unit is the highest one by default
    (`auto`) or a given letter, for any N ≥ 3 (010 hard-coded D and N = 6).
  - All placement goes through `unit_centres`, so `--layout` works in every
    scene and the `layout` report matches the real start.
- **Results.** Option C: every result is kept, but `main` only holds what
  can be rerun from `main`. The rest stays on archive tags
  (`archive/hugo-<branch>`). Journal entries 12 and 13 (Hugo, 2026-12-17 and
  2026-12-22) keep their text in `results/journal.md`, in the journal's
  format and marked "not rerunnable yet", with links to their folders on the
  tag; the folders come to `main` once they have been rerun from it.
- **Spec 013 postponed.** Its text goes to `main` with the new status
  `postponed`. The physics is sound, but the "3 g" thresholds scale with
  the sample rate, and the signal is only useful once the floor locomotion
  is driven by on-board sensing and the real sensor's mounting, rate and
  filter are known.
- **±1.7 V in Hugo's scenes.** Hugo runs the suspended and floor scenes
  at ±1.7 V because of the reported risk of damaging the real motors above
  3 V (spec 010). The table scenarios keep their own voltages.
- **Locomotion.** The floor locomotion of spec 012 is an official line of
  work; how it is driven will change later to match the real robots.
- **Meanwhile.** Victor makes no code change that touches the same files
  until the vertical-plane integration is merged. His code-free step 2 runs
  (liquid state, random rotor directions through `--voltages`) go on.
- **Why.** Spec 012 was branched before spec 011 and without spec 010, and
  both 010 and 012 add gravity on their own. Merging them as they are would
  put two implementations of the same physics in `main`, and every new spec
  on either side makes the gap larger.

## 2026-12-17: a free ring on a floor, one contact per rim (spec 012, ported by spec 014)

- **What (Hugo, on `feature/012-floor-locomotion`; brought to `main` by
  spec 014 as the `floor` scene).** In the side view every unit stays free
  in the plane, D included. Each rim (shell and outer free wheel) touches
  the floor through its own NSC contact, and Chrono shares the weight
  between the rims in contact. A separate `mu_floor` (0.3, exploratory)
  changes the surface without changing the friction between neighbours.
  A and B start on the floor and ramp to +1.7 V. The signed travel of the
  centre of mass is compared with zero voltage, zero friction, reversed
  drives and alternating voltages.
- **Why.** A fixed load of M g per unit would give the wrong traction: the
  real load on each rim depends on how the ring rests and deforms.

## 2026-12-16: the defaults are the paper's unit (spec 009)

- **What.** R = 24 mm, H = 62 mm, hollow N54 magnets Ø 12/3 × 15.5 mm,
  flush (centres 18 mm from the axis). The free rotor (15 g) and the free
  wheel (14 g) are derived from the magnet volume and the CAD volumes; the
  other estimates stay as they were. Sources in `specs/009-paper-dimensions/spec.md`.
  The earlier defaults (Hugo's prototype, R = 35 mm) are all in
  `configs/prototype_hugo.json`.
- **Why.** The late-October meeting had set the paper's dimensions as the
  target, for later. It is now: the step 2 video and the gyro measurement
  of the pair vibration will be made on the supervisor's robots, which are
  the paper's, and the initial centres from the video are to be used as
  they are (spec 011).
- **Victor's answers (2026-12-16).** "3 mm by 12 mm by 15.5 mm" is inner
  diameter × outer diameter × length; the magnets are flush with the wheel.
- **Consequence.** Runs made before 2026-12-16 (journal entries 1 to 10)
  used the prototype. To rerun one like with like, put the prototype file
  first: `--params configs/prototype_hugo.json --params <the run's file>`
  (`--params` is repeatable since spec 009; `results/README.md`).
- **To undo.** Revert the spec 009 merge, or put
  `--params configs/prototype_hugo.json` first on the command line.

## 2026-12-15: start step 2 with the liquid state while the real measurement is pending

- **What (Victor's choice).** Victor starts roadmap step 2 (transient start
  towards the synchronised state) with the liquid state (eq. 7), beginning
  with its convergence. The self-oscillating state, and the fix of its
  17.5 Hz pair vibration, wait for the measurement asked of the
  supervisor's student.
- **Why.** The liquid state has no reversals, so the pair vibration does not
  appear in it (journal entry 10): its convergence can be studied now. For
  the self-oscillating state, the model change (none, free-spinning
  magnets, or gear play) depends on whether the real pairs vibrate.
- **Pending.** The measurement protocol and what was asked are in
  `specs/IDEES.md`, step 1b.

## 2026-12-11: Hugo and Victor work on separate tracks (supervisor meeting)

- **What.** From the 2026-12-11 meeting on, the two developers work in
  parallel on different questions:
  - Hugo: the suspended vertical ring, where gravity drives the
    deformation (paper Fig. 4B). Spec 010, branch
    `feature/010-vertical-ring`, not merged into `main` yet.
  - Victor: first the loss that damps the 17.5 Hz magnet pair vibration of
    the self-oscillating ring (`specs/IDEES.md`, step 1b), then step 2, the
    transient regime towards the synchronised state, in the horizontal
    plane (gravity normal to the plane, as now).
- **Why.** The two questions touch different parts of the model (gravity in
  the plane and a pinned unit for Hugo, internal losses for Victor), so
  they can move forward without waiting for each other.
- **A lead on the loss.** Another student of the supervisor suggested that
  the play (backlash) in the real gearboxes could absorb the vibration. The
  model has no backlash: the gearbox is a rigid ratio (a planetary
  constraint with the armature inertia). Nothing is decided yet; the
  analysis is in `specs/IDEES.md`, step 1b.
- **Spec numbers.** Hugo's spec 010 takes the number that `IDEES.md` had
  pencilled in for the rim friction (on hold). The rim friction gets the
  next free number if it comes back.

## 2026-12-08: keep agent sessions small, and check before clearing one

- **Why.** On 2026-12-08 Victor's usage limits dropped fast (51 % of the
  session window, 36 % of the week). The agent transcripts showed the
  cause: every model call rereads the whole conversation, and the slide
  work of that afternoon ran about 270 calls in one hour on a context of
  200 k to 360 k tokens, full of slide images. Rendering the slides costs
  nothing; reading the renders back does. The independent review was
  about 15 % of the day.
- **What (Victor's choice).**
  - Slide updates (`slides` skill): start in a fresh session; look only
    at the new or revised slides, at 1280 px or in sheets of up to four
    scaled to about 1280 px; gather remarks and fixes into one pass; the
    Claude Code reviewer runs on Sonnet. Commit `fb30bb3`.
  - The update file records every request and choice of the developer,
    since the reviewer knows only what is written; the reviewer gets the
    data behind each figure and checks that the figure shows what the
    slide says. Commit `344a352`.
  - Before clearing a session, the agent checks that nothing lives only
    in the conversation (git, open threads written where they belong, the
    next step written down) and says what is saved where (`AGENTS.md`,
    Workflow). Commit `344a352`.
- **To undo.** Each rule is a few lines; `git revert fb30bb3` or
  `git revert 344a352`, or edit the lines. If Sonnet misses findings an
  Opus reviewer would catch (the 2026-12-08 review found an aliased
  figure), switch the reviewer back first.

## 2026-12-08: slides follow a backlog and planned updates

- **Why.** The slides had no tracking. Journal entries 6 to 10 and specs
  007 and 008 had no slide and nothing said so; requests on what the
  slides should explain stayed in conversations and in one agent's private
  memory; slides were written without an agreed story first.
- **What (Victor's choice).** Modelled on the `feature` workflow, without
  numbers or branches:
  - `slides/TODO.md`, a backlog that `keep-result` and `feature` fill
    themselves, along with the developers' requests and the supervisor's
    remarks;
  - a slide update (`slides/updates/YYYY-MM-DD-name.md`), started whenever
    a developer wants, not tied to a meeting: scope, story, plan, approval
    before writing, independent review, result;
  - in `slides/README.md`, the Storyline of each deck and a Coverage table
    (journal entries and specs against slides).
- **The story comes first** (Victor insisted on it): an update writes the
  thread of each deck before its slides, and the review reads each deck
  from start to end. Meetings only export what exists. The rules are in
  the `slides` skill.

## 2026-12-05: the ground torsion is a 1D clutch, not NSC spinning friction (spec 008)

- **What.** With the default `equivalent_disc` ground, each unit's torsion
  friction is a `ChShaftsClutch` between its support body and a fixed
  shaft, with limit μ_ground M g 2R/3. The ground contact no longer has
  NSC spinning friction. No physical default changes: same μ_ground, same
  2R/3, and N = M g, which the planar model already implied.
- **Why.** A probe of one shell on the ground showed the cause of the
  entry 9 artefact. While the shell spins, Chrono's NSC spinning friction
  inflates the ground's normal reaction by about k ω, with k·dt ≈ 2.5 µN·s
  per rad/s, so the torsion torque grows as 1/dt. Translational Coulomb
  friction does not have this problem. The clutch gives exact stick and
  slip at every dt.
- **Effect.** The self-oscillating ring of 6 was rerun for 4 s at
  dt = 1e-4, 5e-5 and 2.5e-5 s. The slope of the magnet pair offset is
  0.043, 0.042 and 0.042 ° per rad/s, against 0.155, 0.276 and 0.526
  before. What remains is a dt-independent step of about 0.17°
  (0.09 mm) when the rotor reverses, with a peak of 0.7° (0.38 mm). The
  limit cycle moves by less than 1 % (θ amplitude 1.313 rad,
  0.84 Hz). The reruns and the vibration controls below are in
  [`results/2026-12-05-ground-torsion-clutch/`](../results/2026-12-05-ground-torsion-clutch/)
  (journal entry 10). The entry 5 flattening is still to recheck.
- **Side effect.** Without the spurious viscous torsion, the magnet pairs
  ring at about 17.5 Hz after each reversal (4.7 mrad rms on the rotor
  angle, about 0.14 mm at the magnet). The ground torque flips sign when
  the shells break free, and nothing in the model damps the rocking of
  the rotor + shell assemblies. It is left as it is: the loss that damps
  it on the real robot is not known, and picking one to smooth the
  animation would be tuning. It is in `specs/IDEES.md` (step 1b), with
  the measurement that would settle it.
- **Rejected alternative.** A smoothed (tanh) torsion torque applied in the
  code, which was proposed on 2026-12-04. It needs a smoothing speed and
  lets the shells creep under small torques. The clutch has neither problem
  and uses the same 1D shaft tools as the armature (spec 007).

## 2026-12-04: Hugo's specs 008 and 009 are not merged

- **What.** Hugo's branch `feature/009-external-pulse` (spec 008,
  rectangular initial ring; spec 009, external force pulse) is not merged
  into `main`. It stays on GitHub as a reference, as was done for his
  6-unit work before spec 006. If an idea from it is needed later (a
  non-regular initial layout for step 2, an external hit to switch states),
  it comes back through a new spec on `main`. Hugo agreed.
- **Why.** Neither spec serves step 1b or the ground torsion fix. The branch
  starts before spec 007, so its runs have no motor armature, and the gap
  with `main` keeps growing.
- **Numbering.** The numbers on `main` do not see that branch: the next spec
  on `main` is 008 (ground torsion). 010 stays reserved for the rim
  friction.

## 2026-12-04: the ground torsion model is not converged in dt

- **What.** The small motion of the magnet pairs in the self-oscillating
  ring comes from the ground's torsion friction, and its size is not
  converged in the time step: it doubles each time dt is halved (journal
  entry 9, [`results/2026-12-04-magnet-offset-ground-torsion/`](../results/2026-12-04-magnet-offset-ground-torsion/)).
  The bearings play no part. The limit cycle itself changes by less than 3 %,
  so the step 1b results stand.
- **Why it matters.** The torsion friction is Chrono's NSC spinning friction
  (`SetSpinningFriction`, limit μ_ground N 2R/3). A dt-dependent answer
  cannot be calibrated against the real robots, whatever μ_ground is. The
  same model may also explain the dt-dependent flattening of the liquid
  hexagon (entry 5); that is not checked.
- **What we do.** Treat the magnet pair offset, and any slow shape change
  that depends on the ground, as numerical until the torsion model
  converges. Candidate fix, to be specified: compute the torsion friction
  torque in the code (regularised dry friction, as for the bearings)
  instead of using the spinning friction. Ask the supervisor whether the
  real pairs move and on which support the robots run.

## 2026-12-02: the 6 V voltage limit has a source

- **What.** `max_voltage` = 6 V stays as it is. It had no source in the
  code, and the results of spec 007 first called it an estimate. It is the
  real robots' supply: the paper's units have "a power management circuit
  with 3.3- and 6-V regulation" (Materials and Methods). `max_current`
  (0.4 A) and `max_torque` remain estimates.
- **Why it matters.** In the self-oscillating state eq. 2 asks for more
  than 6 V over much of the cycle, and the voltage sits at the limit on 58
  to 66 % of the samples (journal entry 8). The paper reports the same
  saturation (fig. 8G): amplitudes bounded by U_max that grow with |u|,
  frequency dropping with |u| (fig. S5B). The limit is part of the model,
  not a numerical guard.
- **Done.** The source is a comment next to `max_voltage` in
  `parameters.py` since spec 008.

## 2026-12-02: motor armature inertia in every mode (spec 007)

- **What.** Each unit's motor armature is now a 1D shaft of inertia
  J_m = 1.0 × 10⁻⁷ kg·m², geared by β = 379 between the active rotor and the
  shell. It adds β² J_m ≈ 0.0145 kg·m² on the rotor-shell angle, against
  1.44 × 10⁻⁵ kg·m² for the rotor itself. `armature_inertia = 0` gives the
  old model back exactly.
- **Why.** The paper's oscillation frequencies and damping ratios (fig. 8E,
  F) only fit an effective inertia of 0.0145 kg·m², while the paper states
  I_θ = 1.44 × 10⁻⁵ kg·m². With the armature, an isolated rotor driven by
  eq. 2 at the values of fig. 8F gives 7.29 rad/s and 0.295 rad, the
  paper's prediction (7.29 rad/s, 0.30 rad). Without it the self-oscillating
  state of roadmap step 1b cannot match the paper.
- **In every mode** (Victor's choice): it is the real motor, not a setting
  of the controller.
- **Consequence for the liquid state.** Without the armature the motor law
  is stiff (time constant 6 × 10⁻⁵ s, below dt = 10⁻⁴ s): in the kept runs
  at dt = 10⁻⁴ s (journal entries 2 to 4 and 6) the motor torque flipped
  sign at every step. With the armature the torque is steady and the body
  speed of the liquid ring is 3.10 rad/s instead of 2.97 rad/s. The kept
  results are not edited; spec 007 reruns them and the journal records
  what changes.
- **To confirm** with the supervisor, the paper's author: is 0.0145 kg·m²
  the right effective inertia, and does the stated I_θ leave out the motor?
- **Numerical details**: `sign_threshold` = 10⁻³ rad/s (a larger threshold,
  such as the 0.05 rad/s of the friction smoothing, lets friction and drive
  hold the rotor at rest); two binding shafts of 10⁻⁶ kg·m², taken off the
  shell and rotor inertias, so that PSOR converges on the planetary
  constraint.
- **Sign hold during the start ramp** (Victor's choice): in `oscillator`
  mode the initial signs (from `target_voltages`) hold until
  `startup_ramp`. Without it, with the 10⁻³ rad/s threshold, the magnets
  closing the initial gap turned every rotor the same way, all signs became
  equal, and the motors pulled the rotors out of their notches.

## 2026-12-01: supervisor meeting, step 1 moves on to the self-oscillating state

- **Step 1 holds for the liquid state.** The supervisor agreed to neglect
  the slow drift and flattening of the ring (`results/journal.md`, entries
  4 and 5: under 1 mm and 2° in 5 min), since every step 1 criterion holds.
- **Next: the same synchronisation in the self-oscillating solid state**
  (paper eq. 2 with G > 0, α ≈ -0.9 and |u| > u*, Fig. 6). Each rotor
  oscillates around its rest angle instead of turning continuously. On an
  even ring of identical units, neighbours lock in antiphase and the
  contour stays still. This stays in step 1 (start synchronised and keep
  it, for N units). Convergence from any start remains step 2, for both
  regimes. It needs the eq. 2 controller, which is spec 007.
- **Spec numbers.** 007 goes to that controller (Victor's choice). Hugo's
  rim friction, first planned as 007, becomes 010, because 008 and 009 are
  taken by Hugo's branch `feature/009-external-pulse`. That branch's index
  still says "007 reserved for rim friction"; to reconcile when it is
  merged.
- **The voltage stays at 3.25 V.** Realism is not needed there, and a
  higher voltage shows more dynamics per simulated second. Two points to
  check in spec 007: the amplitude and frequency of a self-oscillation
  depend on |u| (with G and α), so a comparison with Fig. 6 needs the
  paper's values (1 or 2 V) at least once; and near each reversal the
  motor asks for about k|u| ≈ 0.75 N·m at 3.25 V, above the estimated
  0.1 N·m torque cap.
- **Calibration measures on the real robots** will be discussed when we
  need them.

## 2026-11-25: slides tell a coherent story, wrong slides are fixed in place

- The "added, never replaced" rule (2026-11-24, below) left contradictions
  in the decks: "update" slides that disagreed with older ones, an old
  "open points" slide still asking about Hugo's friction model after we had
  set it aside, a criterion named "keeps its shape" next to a ring that
  flattens.
- New rule (Victor's choice): a real evolution (a new code architecture, a
  new model) still gets a new versioned slide after the old one. A slide
  that is wrong, out of date or badly framed is fixed in place, and its
  footer says "revised YYYY-MM-DD". The results deck tells our reasoning:
  each slide follows from the previous one and the deck ends with where we
  stand and the question for the meeting.
- The four decks were reworked this way on 2026-11-25. The rules are in the
  `slides` skill.

## 2026-11-24: meeting slides in the repo, one deck per theme

- **Marp decks in `slides/`**, in English: Markdown that both developers and
  both agents can edit, versioned with the rest, exported to PDF (or PPTX)
  for each meeting. A deck hosted on claude.ai looked better but only Victor
  could have updated it.
- **One deck per theme** (context, model, architecture, results) rather than
  one per meeting (Victor's choice). Slides are **added, never replaced**: a
  new architecture gets a new versioned slide after the old one, so the decks
  show how the project evolved. Each slide's footer gives the date it was
  added, which tells what is new at a meeting.
- **The slides are a view, not a source**: their facts come from the
  journal, `docs/` and the specs. The new `slides` skill holds the rules;
  `keep-result` and `feature` offer to call it.
- The theme takes its colours from the project's material: the red of the
  Science Robotics paper and of the active magnets in our GIFs, the blue of
  the free magnets.

## 2026-11-24: Hugo's rim friction model on hold (planned spec 010)

- **What it is.** On his branch `granulobot-research`, Hugo replaced the
  uniform shell friction with a rim friction that depends on the contact
  type (`frottement_jantes` in `granulobot_physics.py`). A steric contact
  (shells touching with no coupled magnets) slides easily, with
  `mu_sterique = 0.05`; a contact where facing magnets attract each other
  grips, with `mu_magnetique = 1.0`, to stand for the shallow rim teeth. An
  engagement weight in [0, 1], recomputed at every step from the magnets'
  alignment and gap (range 1 mm), blends the two. The values are
  exploratory estimates with no source, following advice from the
  supervisor that Hugo reported.
- **Why it is on hold.** In the ideal hexagon with alternating biases,
  neighbouring rims roll on each other without slipping, and the only
  contacts are the six coupled pairs. The friction coefficient is then only
  an upper bound that is never reached: uniform `mu_shells = 0.6` gives the
  same rotation as his model (-0.847 against -0.848 turn at 2 s,
  `results/journal.md`, entry 2). Porting it now would add a model whose
  effect cannot be seen. Victor's choice: validate step 1 with a 5 min run
  first, then move to step 2.
- **When to bring it back.** When contacts slip: random starts and
  rearrangements (roadmap step 2), equal biases (rims rubbing in opposite
  directions), or a deformed ring with steric contacts.
- **How to check the implementation then.** Use a targeted 2-unit test
  rather than the ring: ramp the torque that turns one unit against the
  other until the contact slips, once with the magnets facing (slip expected
  near 1.0 × N) and once with the shells touching away from the magnets
  (slip expected near 0.05 × N). Whether 0.05 and 1.0 are the right values is
  a separate question that needs measurements on the robots.

## 2026-11-24: a journal of results, and what goes into results/

- **`results/journal.md` tells the path of the project**, one kept run at a
  time: why each run was made given the previous one, what it showed, and
  what was decided (Victor's idea, after the TIP project's `suivi*.txt`
  logs). It is updated whenever a run moves from `runs/` to `results/`.
- **A new shared skill, `keep-result`**, does that move: folder, analysis
  README, journal entry. `run-sim` hands over to it.
- **GIFs are versioned in `results/`; a CSV over about 5 MB is not.** The
  60 s hexagon run has a 46 MB CSV: it stays in `runs/`, and its README gives
  the command that regenerates it. The JSON keeps every parameter.

## 2026-11-24: N-unit ring (spec 006)

- **Any number of units from 2 to 26**, ported from the 6-unit work on Hugo's
  branch `granulobot-research` (not merged: it starts from the pre-reorg
  layout) and generalized beyond 6. N >= 3 is a closed ring on a regular
  polygon with the triangle's neighbour spacing; N = 2 stays the facing pair.
  The cap of 26 only comes from the names A..Z (Victor's choice: enough for
  now; going further is in `specs/IDEES.md`).
- **The triangle is unchanged**, up to rounding: the polygon formula gives its
  corners within 1.4e-17 m. That rounding is enough to move a default 0.2 s
  run by 5e-8 m and 1.7e-6 rad through the iterative solver; with the old
  coordinates injected, the CSV matches `main` bit for bit.
- **No 6-value defaults.** The set points keep their 3-value defaults; a ring
  of N needs its set points from `--voltages` or a parameter file. Only the
  tuple read by the current motor mode must have N values, so the 2-unit
  inputs with an unused C value keep working.
- **Alternating biases are a config, not a default**:
  `configs/ring6_alternating.json` sets u_i = (-1)^i * 3.25 V, A positive
  (paper eq. 8; 3.25 V is the default target voltage, as in Hugo's
  `reference_alternee.json`). Friction stays uniform; Hugo's rim friction
  model is planned as spec 010.

## 2026-11-24: English interface (spec 005)

- **The run interface is in English**: `Parameters` and its fields, CLI
  flags (`--duration`, `--no-gif`, `--params`, ...), CSV columns, JSON keys,
  GIF text, campaign scenarios and `configs/prototype_hugo.json`. The full
  old-to-new tables are in `specs/005-translate-interface/spec.md`; they are
  also the dictionary for porting Hugo's prototype.
- **Old run files are not converted.** The 2026-10-14 triangle in `results/`
  stays in its original format with a note (Victor's choice): rerunning it
  gives the same values under the new names.
- **Campaign scenario names say the voltage plainly**: the old `10V` meant
  1.0 V and `03V` meant 0.3 V (French decimal comma); they are now `1V` and
  `0p3V`.

## 2026-11-23: translate the code to English (specs 004 and 005)

- **Everything is translated, in two steps.** Spec 004 translates the
  internals (names, comments, docstrings, console messages) with no change to
  any output file, so it is checked byte for byte. Spec 005 translates the
  interface: `Parametres` fields, CLI flags, CSV columns, JSON keys, GIF text,
  campaign names and `configs/prototype_hugo.json`.
- **No compatibility with old run files** (Victor's decision): after spec 005,
  `make diag` and `make replay` will not read CSV/JSON files written before
  it. Nothing is kept that a rerun, or Hugo's next push, cannot give back.
- **One glossary for both specs** (`specs/004-translate-internals/spec.md`),
  so a French word always becomes the same English word (corps: body,
  aimant: magnet, couple: torque, tension: voltage, bilan: summary, ...).

## 2026-11-23: split the simulator (spec 003)

- **`simulator.py` (670 lines) was split into `model/`, `simulation/` and
  `output/`**, the target drawn with Victor. `model/` says what a Granulobot
  is (unit, motor, magnets, contacts), `simulation/` how a run works (world,
  loop, recording), `output/` what comes out (analysis, GIF). The 6-unit ring
  and the controllers now have obvious places: `simulation/world.py` and a
  future `model/controller.py`.
- **A law and the code that applies it live together**: `model/motor.py`
  holds the DC motor law and `appliquer_moteur`; `model/magnets.py` holds the
  field models and `appliquer_magnetisme`. Victor preferred this to keeping
  PyChrono-free laws apart, since everything about the motor is in one file.
  The cost is that `make test` now loads PyChrono (about 30 ms).
- Code was moved, not rewritten: all seven reference runs (triangle, 2-unit
  bench, ideal link, speed mode, dipoles, no ground, with GIF) give
  byte-identical CSV, JSON and GIF files.

## 2026-11-23: src layout (spec 002)

- **The code moved to a "src layout"**: the package `src/granulobot/`, with
  `tests/`, `scripts/` and `configs/` beside it. Victor chose it over a flat
  `src/` because a package can later hold sub-packages (`model/`,
  `simulation/`, `output/`, spec 003) and runs as `python -m granulobot`.
  The file names now say what the files do: `test_3_granulobots.py` became
  `simulator.py`, `granulobot_physics.py` became `parameters.py`, and so on
  (full table in `specs/002-src-layout/spec.md`).
- **`PYTHONPATH=src` instead of `pip install -e .`**: the Makefile exports it,
  so there is no extra setup step for either developer.
- **Default outputs go to `runs/`**, never into the code folders.
- **`01_Sujet_et_rapports/` became `references/` and `04_Design_STL/` became
  `cad/`**: top-level names say what the folders hold, without numbers. Both
  stay read only; the deny rules in `.claude/settings.json` follow them
  (approved by Victor).
- Entries below keep the old paths, since they describe the repo as it was.

## 2026-11-23: reorganise the repo before the 6-unit ring

- **The repo is reorganised now, in small specs, without waiting for Hugo.**
  Hugo has a 6-unit version on his machine, built as copies of
  `test_3_granulobots.py`, and cannot push it yet. When he can, he pushes it
  as is to a branch of his own (for example `hugo/6-units-prototype`), never
  to `main`. That branch is never merged: its diff against its base commit
  shows what he changed, and the parts worth keeping (hexagon geometry,
  initial state, voltages, tuned values) are ported by hand into the new
  layout, through the N-unit spec.
- **Dead scripts removed (spec 001)**: `unite.py` (first single-disc test with
  placeholder values), `test_3_granulobots_simple.py` (old spring model) and
  `test_2_granulobots.py` (a wrapper the CLI already covers with
  `--robots 2 --tensions 0.3 0 0`). Nothing used them. They are still in
  history: `git show 8233746:03_Simulation_PyChrono/<file>`.
- **The 2026-10-14 triangle run is kept** in
  `results/2026-10-14-triangle-3-units/`. It is the run behind the
  "6 units instead of 3" decision below.

## 2026-11-10: one workflow for both developers

Decided by Victor and Hugo on 2026-11-03, set up on 2026-11-10.

- **Hugo and Codex follow the same `feature` workflow as Victor and Claude
  Code**: spec, branch, approval, tests, independent review, local merge.
  Until now Hugo pushed straight to `main` and Victor documented his changes
  after each pull. That worked while one person wrote most of the simulator.
  The next phase (N-unit simulator, eq. 7 and eq. 2 controllers) has both of
  them editing the same files. Without a shared workflow, docs drift between
  syncs, physics changes lose their written reason, and conflicts show up
  late. Accepted costs: Hugo goes a little slower, and Codex compliance is not
  guaranteed (an edit through the shell gets past the hook).
- **The skills moved to `.agents/skills/`**, the path Codex reads. Claude
  Code sees them through one symlink per skill in `.claude/skills/`; both
  tools document symlinked skill folders. The skills no longer name a person
  or a tool: they address "the developer", in their language.
- **`sync-hugo` became `sync`** and works in both directions.
- **One edit guard for both agents** (`tools/agent-hooks/`), called by
  `.claude/settings.json` and `.codex/hooks.json`. It reads Claude's
  `file_path` and the file names inside a Codex `apply_patch`.
- **Spec numbers**: pick after pulling; on a collision, the one who merges
  second renumbers.

## 2026-11-03: repository organisation

- **Repo language is English**, and the README and docs were translated.
  French identifiers, comments and CSV column names stay in the code until a
  dedicated spec translates them. Renaming now would break the old CSV/JSON
  files and conflict with Hugo's ongoing work.
- **Derived outputs are no longer versioned.** The old campaign outputs
  (`03_Simulation_PyChrono/validation/`, `essais_plan/`, `engrenages.gif`,
  root `unite.gif` and `video.mp4`) were removed from the tree, along with
  `BRIEF_CLAUDE.md`. Its still-valid content moved into `AGENTS.md`; its
  Windows paths and mixed dimensions were out of date. Everything is still
  in git history: `git checkout b332380 -- <path>`. Runs worth keeping now go
  into `results/`.
- **`AGENTS.md` is the shared instruction file** for Codex (Hugo) and Claude
  Code (Victor). `CLAUDE.md` imports it, so the two agents never read
  contradictory rules.
- **Code changes follow the spec workflow** (`specs/`). Hugo does not follow
  it for now (superseded on 2026-11-10, see above).

## Late October 2026: simulation direction (team meeting)

- **6 units instead of 3.** In the synchronized state, neighbours turn in
  opposite directions. On a closed ring this needs an even number of units.
  With 3 units the ring is frustrated: in `test_3_granulobots` all three
  bodies drifted in the same direction. A hexagon is the smallest even ring in
  which non-neighbours do not touch.
- **The liquid state comes first** (open loop, G = 0), because it needs no new
  controller. Eq. 7 is needed for step 2, and eq. 2 (G, α) for the
  self-oscillating state.
- **"Direction" means the rotor's direction**, measured relative to the body,
  as the onboard encoder sees it.
- **Horizontal plane on a slippery support** for now.
- **Target dimensions: the paper's**, applied later. The current defaults are
  Hugo's prototype dimensions (R = 35 mm, H = 50 mm).
- **Magnetic vs steric friction.** Coulomb friction with the large magnetic
  normal force already makes magnetic contacts the stronger ones, so no extra
  coefficient is needed for now. Steric contacts must be able to slip when
  locomotion gets blocked.
- **Step 1 validation length: 2 to 5 min of simulated time**, standing in for
  "forever".
- **Computation time is not a priority** until the physics works.
