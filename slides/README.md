# Meeting slides

Slides for the regular meetings with the supervisor, written with
[Marp](https://marp.app/) (Markdown to PDF, PPTX or HTML). There is one deck
per theme:

| Deck | Theme |
| --- | --- |
| [`1-context.md`](1-context.md) | Granulobots, the assignment, goal, roadmap |
| [`2-model.md`](2-model.md) | how the simulator works, for a physicist: bodies, forces, contacts, time step, parameters and limits |
| [`3-architecture.md`](3-architecture.md) | code architecture, version by version, and the workflow |
| [`4-results.md`](4-results.md) | results, in the order of [`results/journal.md`](../results/journal.md) |

The decks tell a coherent story. A real evolution (a new architecture, a new
model) gets a new versioned slide after the old one, so the decks show how the
project evolved. A slide that turns out wrong or out of date is fixed in place.
The results deck follows our reasoning from one run to the next. Each slide
says in its footer when it was added, and when it was revised. The `slides` skill
(`.agents/skills/slides/SKILL.md`) holds the rules and the commands.

- [`TODO.md`](TODO.md): the backlog of what is still to present or to fix.
- `updates/YYYY-MM-DD-name.md`: one file per slide update, started whenever a
  developer wants one, not tied to a meeting. It holds the scope, the story,
  the plan of slides, the review and the result.
- `theme/granulobot.css`: the theme (white, the paper's red, the magnets' red
  and blue).
- `img/`: PNG images used by the decks (figure crops from the paper, frames of
  our runs).
- `exports/YYYY-MM-DD/`: the decks as shown at a meeting (PDF or PPTX),
  versioned.

Render a deck (Node.js and Google Chrome needed), from the repo root:

```bash
npx -y @marp-team/marp-cli@4.5.1 --no-stdin --theme-set slides/theme --html --allow-local-files \
    slides/1-context.md --pdf -o runs/slides-preview/1-context.pdf
```

## Storyline

What each deck tells, as it stands, in order. Every slide update starts from
here, says where its slides fit in the thread, and rewrites this section to
match the decks it leaves behind. A slide that does not fit the thread is
either reframed or left out.

- **1-context.** Granulobots and the paper's collective states → the PIR
  assignment → our approach (rigid NSC contacts instead of last year's
  springs; the liquid state, then the self-oscillating state) → target 1,
  the active liquid state (eq. 8, eq. 7) → target 2, the self-oscillating
  solid state (eq. 2, fig. 6), chosen on 2026-12-01 → the roadmap: 1a
  validated, 1b in progress, step 2 for both states.
- **2-model.** One unit as four rigid bodies → v1 the motor → a closed-loop
  mode, eq. 2 → v2 the motor gets its armature inertia (why the paper's
  numbers need it) → how the armature is built (and the alternatives
  rejected) → what it changed in every mode (the stiff motor) → making
  eq. 2 run in a ring (the sign threshold, the sign hold) → voltage,
  current and torque limits → how spec 007 was checked → what acts between
  two units and with the ground → one μ or one per contact type (Hugo's
  rim friction, on hold) → contacts as rigid constraints → v1 ground
  torsion, the spinning friction grows as 1/dt → v2 one clutch per unit →
  one time step → where every number comes from → what the model leaves
  out (now: the undamped pair rocking).
- **3-architecture.** v1, one folder of scripts (October) → v2, a Python
  package (specs 001 to 005) → v3, a ring of N units (spec 006) → v4,
  motor modes and 1D shafts (specs 007 and 008; Hugo's branch not merged)
  → what happens in one run → how two developers and two coding agents
  work together.
- **4-results.** What we measure → the triangle of 3 and its limits (entry
  1) → divider, step 1a: the liquid state → a ring of 6 in the liquid state
  for 2 s (entry 2), and why the bodies turn while the centres barely move →
  does it last: 60 s (entry 3), 300 s (entry 4), and why the hexagon can
  flatten → is it numerical (entry 5) → does the simulator ever produce
  disorder (entry 6) → step 1a, where we stood on 2026-12-01 and the
  meeting's answer → divider, step 1b → with the armature, do the liquid
  results hold (entry 7) → what we measure in the self-oscillating state →
  rings of 6, 10 and 12 (entry 8) → against the paper's fig. 6 → the magnet
  pairs move: how we measure it → what drags the pairs: the ground torsion,
  not converged (entry 9) → with the clutch, the offset converges (entry 10)
  → the pairs now ring at 17.5 Hz → the controls → where we stand, the next
  steps and the questions for the supervisor.

### The thread still to tell (2026-12-28)

The decks stop at journal entry 10 and spec 008. What happened since, in
the order the next slide updates should tell it (the items are in
[`TODO.md`](TODO.md); the project summary is in
[`docs/roadmap.md`](../docs/roadmap.md), "Where we stand"):

1. **Step 1b closes for now.** The paper's unit replaces the approximate
   prototype dimensions (spec 009): the 17.5 Hz pair ringing is about half
   as large. It is accepted while a gyro measurement on the real robots is
   pending (asked of the supervisor's student on 2026-12-15).
2. **Two tracks (meeting of 2026-12-11).** Victor takes step 2, Hugo the
   suspended ring (paper Fig. 4B). Say this once, so that the two lines
   that follow are not read as one story.
3. **Step 2, initial positions (Victor).** Spec 011 starts the ring from
   given centres, for the comparison with a video of the real robots; the
   liquid ring settles into two triangles, not the regular hexagon
   (entry 11).
4. **Hugo's line.** The suspended ring was set up (spec 010) but not
   analysed; Hugo moved on to rolling the ring on a floor with a timed
   drive (entry 12), and tried random initial phases on the table (entry
   13). Tell it as exploratory work: say what is rerunnable (the roll, since
   entry 14) and what is not yet (entry 13).
5. **One code base again (2026-12-28).** Specs 014 and 015: one `scene`
   with one gravity (table, floor, suspended), and a voltage schedule; the
   roll reruns from `main` and matches Hugo's numbers (entry 14).
6. **Step 2, initial directions (Victor).** Five sign patterns: eq. 7
   corrects a wrong sign, eq. 2 does not correct a wrong phase at 3.25 V
   (entry 15). At 1.7 V, a real voltage, the liquid ring no longer breaks
   but two starts hold together without synchronising, and the solid
   answer does not change (entry 16). Neither the start ramp nor unequal
   drives make a frustrated ring heal in place: it stays frustrated or
   breaks open; only an isolated wrong unit is corrected (entry 17).
7. **Step 2 reworded (decisions 2026-12-28).** Not "does the ring
   converge from any start" but "from which realistic starts, and at which
   voltage": quote the paper (eq. 7 converges after a brief transient; the
   solid state is hysteretic, Fig. 6D) and say why random rotor phases are
   dropped (a real rotor starts at rest).
8. **Where we stand and the questions for the supervisor.** The drive
   voltage is settled (0.5 to 2 V on the real robots, Victor 2026-12-29:
   our 3.25 V table runs were outside it, 1.7 V in Hugo's scenes is
   inside); the robots can be switched on all at once or one by one.
   Still open: what the firmware does at switch-on (the first sign at
   rest), the convergence criterion, the video, the gyro measurement,
   the suspended ring against Fig. 4B.

When an update tells part of this thread, it moves that part into the
storyline above and removes it here.

## Coverage

Which slides present each journal entry and each merged spec. A row with no
slide is a gap: it must have an item in [`TODO.md`](TODO.md). Every slide
update keeps this table current.

| Source | Deck | Slides |
| --- | --- | --- |
| Journal entry 1 | 4-results | 1. Triangle of 3 units, 3.25 V on every motor (then the divider: Step 1a, the liquid state) |
| Journal entry 2 | 4-results | 2. Ring of 6, alternating ±3.25 V, 2 s; Why the bodies turn and the centres barely move |
| Journal entry 3 | 4-results | 3. Does it last? Ring of 6, 60 s |
| Journal entry 4 | 4-results | 4. Ring of 6, 300 s: it holds, but the shape moves; Why the hexagon can flatten |
| Journal entry 5 | 4-results | 5. Is it numerical? Not the liquid state, nor the drift |
| Journal entry 6 | 4-results | 6. Does the simulator ever produce disorder? |
| Journal entry 7 | 4-results | 7. With the armature, do the liquid results hold? |
| Journal entry 8 | 4-results | What we measure in the self-oscillating state; 8. Self-oscillating rings of 6, 10 and 12 units; 8. Against the paper's fig. 6 |
| Journal entry 9 | 4-results | The magnet pairs move a little: how we measure it; 9. What drags the pairs? |
| Journal entry 10 | 4-results | 10. With the clutch, the offset converges; 10. The pairs now ring at about 17.5 Hz; Where the ringing comes from: the controls |
| Journal entry 11 | 4-results | (none yet: item in `TODO.md`) |
| Journal entry 14 | 4-results | (none yet: item in `TODO.md`) |
| Journal entry 15 | 4-results | (none yet: item in `TODO.md`) |
| Journal entry 16 | 4-results | (none yet: item in `TODO.md`) |
| Journal entry 17 | 4-results | (none yet: item in `TODO.md`) |
| Specs 001 to 005 | 3-architecture | v2 November 2026: a Python package |
| Spec 006 | 3-architecture | v3 Spec 006: a ring of N units |
| Spec 007 | 2-model, 3-architecture | A closed-loop motor mode: eq. 2; v2 The motor gets its armature inertia; How the armature is built; What the armature changed, in every mode; Making eq. 2 run in a ring: the sign; Voltage, current and torque limits; How spec 007 was checked; v4 Specs 007 and 008 |
| Spec 008 | 2-model, 3-architecture | v1 Ground torsion: the spinning friction grows as 1/dt; v2 Ground torsion: one clutch per unit; v4 Specs 007 and 008 |
| Spec 009 | 2-model | (none yet: item in `TODO.md`) |
| Spec 011 | 2-model, 3-architecture | (none yet: item in `TODO.md`) |
| Spec 014 | 2-model, 3-architecture | (none yet: item in `TODO.md`) |
| Spec 015 | 2-model, 3-architecture | (none yet: item in `TODO.md`) |
