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
  springs) → the first target, the active liquid state of a ring of 6 →
  the roadmap and where each step stands.
- **2-model.** One unit as four rigid bodies → the motor that drives it →
  what acts between two units and with the ground (magnets, friction) →
  one μ or one per contact type (Hugo's rim friction, on hold) → contacts
  as rigid constraints → one time step → where every number comes from →
  what the model leaves out.
- **3-architecture.** v1, one folder of scripts (October) → v2, a Python
  package (specs 001 to 005) → v3, a ring of N units (spec 006) → what
  happens in one run → how two developers and two coding agents work
  together.
- **4-results.** What we measure → the triangle of 3 and its limits (entry
  1) → a ring of 6 in the liquid state for 2 s (entry 2), and why the
  bodies turn while the centres barely move → does it last: 60 s (entry
  3), 300 s (entry 4), and why the hexagon can flatten → is it numerical
  (entry 5) → where we stand and the question for the meeting of
  2026-12-01.

## Coverage

Which slides present each journal entry and each merged spec. A row with no
slide is a gap: it must have an item in [`TODO.md`](TODO.md). Every slide
update keeps this table current.

| Source | Deck | Slides |
| --- | --- | --- |
| Journal entry 1 | 4-results | 1. Triangle of 3 units, 3.25 V on every motor |
| Journal entry 2 | 4-results | 2. Ring of 6, alternating ±3.25 V, 2 s; Why the bodies turn and the centres barely move |
| Journal entry 3 | 4-results | 3. Does it last? Ring of 6, 60 s |
| Journal entry 4 | 4-results | 4. Ring of 6, 300 s: it holds, but the shape moves; Why the hexagon can flatten |
| Journal entry 5 | 4-results | 5. Is it numerical? Not the liquid state, nor the drift |
| Journal entry 6 | — | (in `TODO.md`) |
| Journal entry 7 | — | (in `TODO.md`) |
| Journal entry 8 | — | (in `TODO.md`) |
| Journal entry 9 | — | (in `TODO.md`) |
| Journal entry 10 | — | (in `TODO.md`) |
| Specs 001 to 005 | 3-architecture | v2 November 2026: a Python package |
| Spec 006 | 3-architecture | v3 Spec 006: a ring of N units |
| Spec 007 | — | (in `TODO.md`) |
| Spec 008 | — | (in `TODO.md`) |
