---
name: slides
description: Use to update the meeting slides in slides/ (Marp decks, one per theme), through a slide update planned from the backlog slides/TODO.md, or to export the decks for a meeting with the supervisor. Examples of requests: "add this to the slides", "on attaque les slides", "put the new architecture in the deck", "prépare la réu de jeudi", "export the slides for the meeting", "mets ce résultat dans le diapo", "note this for the slides". Also used by keep-result and feature, which add items to slides/TODO.md.
---

# Update the meeting slides

The slides present the project to the supervisor. They are four Marp decks,
one per theme, in `slides/`:

| Deck | Theme | Main source |
| --- | --- | --- |
| `1-context.md` | Granulobots, the assignment, goal, roadmap | `references/`, `docs/roadmap.md` |
| `2-model.md` | how the simulator works, for a physicist: bodies, forces, contacts, time step, parameters and limits | `docs/model.md`, `docs/decisions.md`, `specs/`, `src/granulobot/`; diagrams drawn from the code's parameters |
| `3-architecture.md` | code architecture, its versions, the workflow | `docs/architecture.md`, `specs/`, `AGENTS.md` |
| `4-results.md` | results, in the order of the journal | `results/journal.md`, `results/*/README.md` |

The slides are a view of the repo's sources of truth, not a new one. Take
every fact from those files (or from a run's JSON and CSV) and never put a
number on a slide that the sources do not contain. "The developer" is the
person you work with; talk to them in their language. The slides are in
English, like everything in the repo.

Three files keep track of the slides, so that nothing is lost between two
sessions or two developers:

- `slides/TODO.md`, the **backlog**: what is still to present or to fix.
  `keep-result` and `feature` add to it; so do the developers' requests on
  the content and the supervisor's remarks. A request about the slides
  made in conversation goes there at once, not into an agent's memory.
- `slides/updates/YYYY-MM-DD-name.md`, one per **slide update**: the
  scope, the story, the plan, the review and the result of one pass on the
  decks. A developer starts one whenever they want; it is not tied to a
  meeting. The date is the day the update starts.
- `slides/README.md`, the **Storyline** (what each deck tells, slide by
  slide) and the **Coverage** table (which slides present each journal
  entry and each merged spec).

## Rules

- **The decks tell a coherent story, not a pile of updates.** This is the
  first rule, and the one an update is judged on.
  - Each deck reads as one line of reasoning: every slide answers a
    question the previous one left open, and says what it concludes.
  - The story is written before the slides (section 1, step 3) and checked
    after them (step 6).
  - A real evolution of the project (a new code architecture, a new model)
    gets a new slide after the old one, with a version tag in the title
    (`## <span class="tag">v3</span> ...`), and says what changed and why.
    The old slide stays: it shows how the project evolved.
  - A slide that is wrong, out of date or badly framed is fixed in place.
    Do not add an "update" slide that contradicts an older one in the same
    deck.
- **The results deck tells our reasoning**, in the order of the journal:
  one slide per journal entry with the same numbers, plus slides for the
  key explanations, the side questions and the decisions in between. It
  ends with where we stand and the open question.
- **Technical choices are detailed.** For a modelling or code choice (a
  spec, a decision), show every choice, by the developer or the agent, how
  it was made, the alternatives rejected and the evidence; plan several
  slides per decision rather than one summary. Sources: the spec and its
  Review section, its `probes/`, `docs/decisions.md`.
- **Visual first, key facts written** (Victor, 2026-12-08). The audience
  must get each point at a glance. What can be shown (a mechanism, a flow,
  a trend, a before / after) gets a diagram or a curve, with arrows for the
  logic, rather than a paragraph. The important facts stay written, in
  short bullets that point into the figure: the bullets can be read alone,
  and the figure shows them. A slide's main claim is visible first (a
  headline, a highlighted box), not buried in the third bullet. Diagram
  boxes and cards: see the theme classes below.
- **Every slide carries its date** in its footer:
  `<!-- _footer: "Added YYYY-MM-DD" -->`, plus its source when useful
  (`· journal entry 3 · results/...`). A slide fixed later adds
  `, revised YYYY-MM-DD`.
- **One line per bullet in the source.** Marp turns every line break inside
  a paragraph or bullet into a visible break, so never wrap a bullet over
  several lines.
- Keep slides short: a title, an image or a code block, three or four
  bullets. If a slide overflows its footer, cut text, split the slide or
  shrink the image (`![w:700](img/...)`).
- Images go in `slides/img/` as PNG (frames extracted from a GIF, figure
  crops). GIF files stay in `results/`; the pre-commit hook refuses them
  elsewhere. Cite the source of any figure taken from a paper under the
  slide (`<div class="note">...</div>`).
- The theme is `slides/theme/granulobot.css`. Classes: `title` (deck cover),
  `divider`, `cols` and `cols-wide-left` (two columns), `note`, `tag`
  (`tag blue`, `tag grey`). Diagrams in HTML: `flow` (a row of boxes),
  `stack` (a column inside a flow), `box` (`box red`, `box blue`,
  `box tint`, `box result` for the conclusion, `box dashed`; `<small>` for
  a subline; `<span class="badge">NEW</span>` for a corner label),
  `arrow` (→, ⇒), `op` (+); headline cards: `cards` holding `card`
  (`card blue`); `muted` for grey text, such as rejected alternatives. Write `&nbsp;` between a
  number and its unit so they do not wrap apart.

## 0. Note something for later

When the developer (or another skill) wants something on the slides but no
update is running, add one bullet to `slides/TODO.md`, under its deck:
what to show, its source, `Added YYYY-MM-DD`, and the request in the
developer's own terms (translated to English). Nothing else.

## 1. Run a slide update

1. **Gather.** Read `slides/TODO.md`, the Storyline and Coverage of
   `slides/README.md`, and the decks. Look for gaps the backlog missed: new
   entries in `results/journal.md`, `docs/decisions.md` and
   `specs/README.md` that have no row in Coverage or no item in the
   backlog. Add them to the backlog.
2. **Open the update.** Start it in a fresh session (Claude Code:
   `/clear`; Codex: a new session): an update reads many images, and every
   model call rereads the whole context. Agree on the scope with the
   developer (all the backlog, or a part). Create `slides/updates/YYYY-MM-DD-name.md` from
   `update-template.md` (in this folder), with today's date and a short
   kebab-case name, and copy the items taken into its Scope. Write there
   every request and choice the developer makes in conversation, in their
   words (translated to English), as the update goes: the reviewer knows
   only what is written.
3. **Write the story, then the plan.** The Story section first: where each
   deck's thread picks up, the new thread slide by slide, and the older
   slides it makes out of date. Then the Plan table (one row per slide,
   with its action and its sources) and the Figures to make.
4. **Stop.** Show the developer the story and the plan, summarized, with a
   link to the file. Do not write slides before they explicitly approve
   it. Then set the status to `approved`.
5. **Write the slides.** Follow the plan; if it turns out wrong, update the
   file and tell the developer. Make the figures from the sources (scripts
   kept next to the data they read, as `keep-result` asks). Render every
   touched deck to PNG (see Commands) and look at each new or revised
   slide: overflow, broken lines, unreadable images. Look only at those
   slides, at the 1280 px of the render (or a contact sheet of up to four
   slides scaled down to about 1280 px wide): each image read stays in the
   context and is reread by every later call. Gather the developer's
   remarks and the fixes into one pass, then render and look once.
6. **Independent review.** A separate agent with a fresh context, never
   the one that wrote the slides (Claude Code: Agent tool,
   `general-purpose`, with `model: sonnet`, which is enough to check
   numbers, the thread and the overflow; Codex: a subagent if the session
   allows it, otherwise ask the developer for a fresh session). Give it the
   update file, `git diff` of `slides/`, the rendered PNGs, the rules above,
   and the data behind each figure (versioned files and local runs, with
   their paths). Ask it to:
   - read each touched deck from the first slide to the last and say where
     a slide does not follow from the previous one, repeats it, or
     contradicts an older slide;
   - check every number and claim against the sources named in the plan;
   - check that each figure shows what its slide says, from its data and
     its script (axes, sampling, what is plotted), not only the numbers;
   - check the footers, the overflow and the one-line bullets;
   - report concrete findings only, each with the slide concerned.
   Verify each finding yourself, fix the confirmed ones, and record the
   outcome in the update's Review section. Set the status to `review`.
7. **Close the update.**
   - Rewrite the Storyline of the touched decks in `slides/README.md` and
     update the Coverage table.
   - Remove the items done from `slides/TODO.md`; put back anything left
     for later.
   - Fill in the update's Result section and set its status to `done`.
   - Show the developer the slides (paths, PNG previews, a short summary).
     Suggest a commit; commit only when asked.

## 2. Export for a meeting

An export is independent of the updates: it records what was shown.

1. If the backlog holds items for the meeting, offer to run an update
   first.
2. List the slides added or revised since the previous export (compare the
   footer dates with the latest folder in `slides/exports/`): that is the
   meeting's "what is new". Ask the developer which decks to present.
3. Export into `slides/exports/YYYY-MM-DD/` (the meeting date), PDF by
   default, PPTX if the developer asks. These dated exports are versioned.
4. After the meeting, the supervisor's remarks on the slides go into
   `slides/TODO.md`; decisions go into `docs/decisions.md`.
5. Suggest a commit.

## Commands

Marp CLI needs Node.js and Google Chrome (or Chromium). From the repo root:

```bash
# Preview: PNG of every slide, into runs/ (ignored by git)
npx -y @marp-team/marp-cli@4.5.1 --no-stdin --theme-set slides/theme --html --allow-local-files \
    slides/4-results.md --images png -o runs/slides-preview/4-results.png

# Meeting export: one PDF per deck
npx -y @marp-team/marp-cli@4.5.1 --no-stdin --theme-set slides/theme --html --allow-local-files \
    slides/4-results.md --pdf -o slides/exports/YYYY-MM-DD/4-results.pdf

# PowerPoint: each slide as an image (faithful, not editable)
npx -y @marp-team/marp-cli@4.5.1 --no-stdin --theme-set slides/theme --html --allow-local-files \
    slides/4-results.md --pptx -o runs/slides-preview/4-results.pptx

# PowerPoint with editable text (experimental, needs LibreOffice; layout may shift)
npx -y @marp-team/marp-cli@4.5.1 --no-stdin --theme-set slides/theme --html --allow-local-files \
    slides/4-results.md --pptx --pptx-editable -o runs/slides-preview/4-results-editable.pptx
```

In VS Code, the Marp for VS Code extension (recommended in
`.vscode/extensions.json`, configured in `.vscode/settings.json`) shows a live
preview with the project theme: open a deck and click the preview button
(Cmd+K V). Its "Export slide deck" command also gives PDF, PPTX or HTML.
The source of truth stays the Markdown: edits made in an exported PPTX are
not carried back.

`--allow-local-files` lets Chrome read the images in `slides/img/`; Marp
warns about it, which is expected.

## Final checks

- [ ] The story and the plan were approved before any slide was written
- [ ] Each touched deck reads as one line of reasoning, with no contradiction between slides (checked by the independent review)
- [ ] Every new slide has an "Added YYYY-MM-DD" footer and its facts come from the repo's sources
- [ ] Real evolutions are new versioned slides; wrong or out-of-date slides are fixed in place and marked "revised"
- [ ] Results slides match `results/journal.md`
- [ ] The rendered slides do not overflow and have no broken lines
- [ ] The Storyline, the Coverage table and `slides/TODO.md` match the decks
- [ ] Nothing committed or pushed without the developer's approval
