# Slide update 2026-12-08: touches on the model deck

Started: 2026-12-08
Status: done

## Scope

Victor's remarks on the result of `2026-12-08-visual-model`, made in
conversation on 2026-12-08 (they did not go through `slides/TODO.md`, the
update being opened at once):

- **2-model, "How the armature is built".** Keep the diagram as it is. The
  rejected alternatives go back to bullets, at the same level as "Found
  while implementing spec 007", written in grey; drop the "Rejected"
  heading and the crossed boxes, and their style.
- **2-model, "A closed-loop motor mode: eq. 2".** The spring and damping
  boxes in red like the rest, with a dashed outline and a small label on
  their top-left corner. Labels: NEW on the spring (it did not exist in the
  v1 motor), CHANGED on the damping (the back-EMF damping η0 already
  existed; eq. 2 reduces it to (1 + α) η0). Victor chose NEW / CHANGED over
  NEW on both. The two bullets stay.

## Story

No change to the thread: only the form of two slides.

## Plan

| Deck | Slide | Action | Content | Sources |
| --- | --- | --- | --- | --- |
| 2-model | A closed-loop motor mode: eq. 2 | revise | spring and damping boxes red, dashed, labelled NEW and CHANGED | spec 007 Physics |
| 2-model | How the armature is built | revise | rejected alternatives as grey bullets (text of the 2026-12-08 version before the visual update) | spec 007 Physics |
| theme | `granulobot.css` | edit | `box dashed`, `badge`, `muted`; `box crossed` removed | — |
| skill | `slides` Rules | edit | the class list follows the theme | — |

## Review

Two slides, no new fact: the rejected bullets are the text of commit
`c29fb75`. Checked by rendering only. No independent review: the change is
form only and adds no fact.

## Result

Done as planned. Both slides render without overflow.
