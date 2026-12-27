# Slides backlog

What is still to present, or to fix, in the decks. Anyone can add an item at
any time: `keep-result` adds one for each new journal entry, `feature` one
for each merged spec that changes the model or the architecture, and the
developers add their own requests and the supervisor's remarks. An item
leaves this list when a slide update (`updates/`) covers it; the update
records which items it took.

One bullet per item: **deck**, what to show, its source, the date it was
added, and notes (requests on the content, figures to use).

## 1-context

Nothing pending.

## 2-model

- **Spec 012.** Extend “What acts between two units, and with the ground”
  with gravity along −Y, two rim contacts and the independent floor
  coefficient. Explain the load split and the zero-friction control.
  See `docs/model.md`. Added 2026-12-17.

- **Condense the deck if it proves too long.** The 2026-12-08 update added
  nine slides on specs 007 and 008, at the level of detail asked for.
  Victor (2026-12-08): if we want to condense, it will be the next update.
  Optional; decide after showing it. Added 2026-12-08.
- **Spec 009: the unit now has the paper's dimensions.** Show the table of
  changed defaults with their sources (R 35 → 24 mm, H 50 → 62 mm, magnets
  Ø 8 × 10 solid → Ø 12/3 × 15.5 hollow, derived free rotor and free
  wheel masses), the CAD check (wheels fit R = 24.0 mm), and the effect:
  26 N at contact instead of 12 N, same cycle, pair vibration 4.7 → 2.0
  mrad near 20 Hz, pair no longer unloading (35 % → 1 %). Choices worth
  presenting: estimates without a source kept rather than scaled with R;
  the prototype kept reproducible byte for byte with a repeatable
  `--params`; the open mass budget (33 g left for the shell). Out of date:
  the "R = 35 mm, H = 50 mm, magnets Ø 8 × 10 mm" row of the parameter
  table (`2-model.md`) and the "31 mm circle" in `4-results.md` (still
  true for entries 9 and 10, which used the prototype: say so). Source:
  `specs/009-paper-dimensions/spec.md` (Results, Review). Added 2026-12-16.

## 3-architecture

- **Spec 012.** Update “What happens in one run” with the floor callback,
  floor reaction and assembly centre of mass. See `docs/architecture.md`.
  Added 2026-12-17.

## 4-results

- **Entry 12. Rolling on a level floor.** Show support transfers, then the
  shock in units still above the floor. Use `rolling_summary.png` and
  `accelerometer/first_impact.png` in `results/2026-12-17-floor-rolling/`.
  The drive was timed. Added 2026-12-27.
- **Entry 13. Random phases with two drive laws.** Show the difference
  between matching frequency and alternating phase on the table.
  Use `forced_1hz/phase_comparison.png` and `synchronised/synchronisation.png`
  in `results/2026-12-22-ring6-phases/`. Added 2026-12-27.
