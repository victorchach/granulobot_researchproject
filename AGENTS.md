# Granulobot simulation (PIR INSA Lyon, 2026)

Shared instructions for every coding agent (Codex, Claude Code) and every human
working in this repo. Keep this file accurate: update it in the same change
that alters a command, a file layout or a convention.

## Goal

Build a general simulator of Granulobots (Saintyves, Spenko, Jaeger,
*Science Robotics* 2024) in PyChrono, using NSC contacts: rigid contacts and
exact Coulomb friction instead of last year's penalty springs. The current
focus is the aggregate's collective states, starting with the active liquid
state of a 6-unit ring. Later, the simulator will be calibrated against the
real robots. See `docs/roadmap.md` for the plan and `docs/decisions.md` for
the decisions behind it.

Contributors: Victor (Claude Code, macOS) and Hugo (Codex, Ubuntu), under
Pr. Baudouin Saintyves (Inria / INSA, CITI lab).

## Layout

| Path | Content |
| --- | --- |
| `src/granulobot/` | The simulator, as a Python package (see Architecture). |
| `tests/` | `test_physics.py` (fast, `make test`) and `test_dynamics.py` (PyChrono, `make validate`). |
| `scripts/` | Entry points built on the package, such as scenario campaigns. |
| `configs/` | Parameter files for `--params` (inputs, versioned). |
| `references/` | Reference material: the paper, its supplementary material, the assignment and last year's report (PDF, plus `.txt` extractions for search). Read only. |
| `cad/` | CAD files (STL) of the real unit. Read only. |
| `docs/` | Roadmap, decisions, architecture and model notes (Markdown, the source of truth). |
| `specs/` | Feature specs (`NNN-name/spec.md`), index and ideas backlog. |
| `results/` | Runs that mark a step of the project, versioned on purpose, and `journal.md`, the path from one kept run to the next (see `results/README.md`). |
| `slides/` | Meeting slides: one Marp deck per theme (context, model, architecture, results), `TODO.md` (what is still to present), `updates/` (one file per slide update), `img/`, theme, dated exports; the storyline and coverage table are in `slides/README.md`. |
| `runs/` | Scratch simulation outputs. Ignored by git. |
| `tools/git-hooks/` | Versioned sources of the local git hooks. |
| `tools/agent-hooks/` | The edit guard shared by the Claude Code and Codex hooks. |
| `.agents/skills/` | Shared agent skills (`feature`, `run-sim`, `keep-result`, `slides`, `sync`, `humanizer`). Codex reads them here. |
| `.claude/` | Claude Code settings; `.claude/skills/<name>` are symlinks to `.agents/skills/<name>`. |
| `.codex/` | Codex project hooks (`hooks.json`). |

## Workflow (both developers, both agents)

Victor (Claude Code) and Hugo (Codex) follow the same workflow, through the
skills in `.agents/skills/`:

| Skill | Use it for |
| --- | --- |
| `feature` | Any code change (`*.py`, `*.ipynb`, `Makefile`), however small, from spec to merge |
| `run-sim` | Running a scenario and analysing its outputs, without changing code |
| `keep-result` | Moving a run that matters from `runs/` to `results/`, with its analysis README, a new entry in `results/journal.md` and an item in `slides/TODO.md` |
| `slides` | Noting what to present in `slides/TODO.md`; running a slide update (story and plan approved first, then slides, independent review) so the decks stay one coherent story; exporting them for a meeting |
| `sync` | Pulling the teammate's work and checking that docs still match the code |
| `humanizer` | Any prose meant for people (reports, README, docs, messages) |

- **No code change outside the `feature` workflow.** In short: investigate;
  write `specs/NNN-name/spec.md` on branch `feature/NNN-name`; wait for the
  developer's approval of the spec; implement and run `make test`; get an
  independent review by a separate agent; merge into `main` locally only
  after the developer's approval. A hook blocks code edits outside such a
  branch in both tools (see Agent hooks).
- Docs, specs, skills and config can be edited directly, but must stay
  consistent with this file.
- Pull before starting a spec, and run `sync` after every pull of the
  teammate's work. Push merged work soon, so the other side sees it.
- Spec numbers with two people: pick NNN as the next free number in
  `specs/README.md` right after pulling `main`. If both pick the same number,
  the one who merges second renumbers their spec (folder, title, index row
  and branch). On a `specs/README.md` conflict, keep both rows.
- Never commit, merge or push unless the developer asks. Suggest a commit
  when a coherent step is done.
- Talk to the developer in their language (French for both); everything
  written into the repo is in English.
- **Before clearing a session** (Claude Code `/clear`, a new Codex
  session), when the developer asks or when the agent suggests it, the
  agent checks that nothing lives only in the conversation, then says in
  three lines what is saved and where:
  1. git: everything is committed, or the agent lists what is not;
  2. open threads are written where they belong: a decision in
     `docs/decisions.md`, a slide request in `slides/TODO.md`, an idea in
     `specs/IDEES.md`, the project state in `docs/roadmap.md`, a personal
     preference in the agent's own memory;
  3. the next step is written where the next session will read it (the
     roadmap, and the agent's memory pointer if it has one).
  A session clears to keep the context small: every model call rereads
  the whole context.

## Environment and commands

PyChrono is only distributed via conda. The tested env is named `chrono`, with
Python 3.11 and PyChrono 10.0.0, on macOS (Victor) and Ubuntu (Hugo, Python 3.11.17).

The package lives in `src/`, so every raw command runs from the repo root
with `PYTHONPATH=src` (the Makefile sets it).

| `make` | Raw command (inside `conda activate chrono`, from the repo root) |
| --- | --- |
| `make setup` | `conda create -n chrono -c projectchrono -c conda-forge python=3.11 pychrono matplotlib pillow` |
| `make check-env` | `PYTHONPATH=src python -m granulobot.chrono_env` |
| `make test` | `PYTHONPATH=src python -m unittest discover -s tests -p test_physics.py` (fast, under 1 s) |
| `make validate` | `PYTHONPATH=src python tests/test_dynamics.py` (PyChrono dynamics, about 45 s) |
| `make sim NAME=x ARGS="..."` | `PYTHONPATH=src python -m granulobot --output runs/x ...` |
| `make diag CSV=runs/x.csv` | `PYTHONPATH=src python -m granulobot.output.analysis runs/x.csv` |
| `make replay CSV=runs/x.csv` | `PYTHONPATH=src python -m granulobot --replay runs/x.csv` |
| `make hooks` | copy `tools/git-hooks/*` into `.git/hooks/` |

Meeting slides (Marp, needs Node.js and Google Chrome; commands in the
`slides` skill): `npx -y @marp-team/marp-cli@4.5.1 --no-stdin --theme-set
slides/theme --html --allow-local-files slides/<deck>.md --pdf -o <output>.pdf`.

Scenario campaigns: `PYTHONPATH=src python scripts/campaign.py --duration 0.6`
(outputs in `runs/campaign/`).

Useful simulator flags: `--units N` (2 to 26), `--duration`, `--dt`,
`--mode {voltage,speed,torque,oscillator}`, `--voltages V ...`, `--speeds W ...` (one
value per unit, in order A, B, ...; in `oscillator` mode the sign of each
voltage sets the initial direction), `--gain G`, `--alpha A` (eq. 2),
`--no-motors`, `--no-magnetism`, `--no-ground` (table only), `--no-gif`,
`--scene {table,floor,suspended}` (spec 014, default `table`), `--mu-floor MU`
(floor scene), `--ideal-link`, `--params file.json` (repeatable: later files override
earlier ones, e.g. `--params configs/prototype_hugo.json --params
configs/ring6_oscillating.json` for the prototype dimensions), `--layout
file.json` (initial unit centres, spec 011; applied after `--params`, sets
the unit count). Run a short probe first
(`--duration 0.2 --no-gif`): the default `dt = 1e-5 s` makes long runs slow.

Without `--output`, the simulator writes to `runs/sim` at the repo root.
Nothing writes into `src/`, `scripts/` or `tests/`.

`make test` only covers `tests/test_physics.py`. The dynamics tests in
`tests/test_dynamics.py` take about 45 s and run with `make validate`.

The 2-unit bench (one facing pair, active A to free B):
`make sim NAME=bench_2 ARGS="--units 2 --voltages 0.3 0 0"`.

The 6-unit ring with alternating biases (roadmap step 1, paper eq. 8):
`make sim NAME=ring6 ARGS="--params configs/ring6_alternating.json"`. It costs
about 4 min of computing per simulated second at `dt = 1e-5 s`, about 30 s
at `dt = 1e-4 s`.

The 6-unit ring in the self-oscillating state (roadmap step 1b, paper eq. 2,
spec 007):
`make sim NAME=ring6_osc ARGS="--params configs/ring6_oscillating.json --dt 1e-4"`.

The liquid ring from given unit centres (roadmap step 2, spec 011):
`make sim NAME=ring6_layout ARGS="--params configs/ring6_alternating.json
--layout configs/layout_ring6_irregular.json --dt 1e-4"`.

The free ring on a level floor, in the vertical plane (spec 014, from
Hugo's spec 012): `make sim NAME=ring6_floor ARGS="--params
configs/ring6_floor.json"` (2 s at dt = 1e-4 s, 1 to 2 min). A and B
start on the floor and ramp to +1.7 V; C to F stay at 0 V. Add
`--mu-floor 0` for the frictionless control or `--voltages` for another
drive pattern.

The timed roll on the floor (spec 015, Hugo's journal entry 12): `make sim
NAME=ring6_roll ARGS="--params configs/ring6_floor_rolling.json"` (6 s at
dt = 1e-4 s, about 3 min). Its `voltage_schedule` switches the driven units
at 0.85, 1.90, 2.95, 4.00 and 5.05 s; the ring rolls about 228 mm to the
right. A `voltage_schedule` (a key in a `--params` file, `[[t_s, [V_A,
...]], ...]`, voltage and oscillator modes) replaces `--voltages`, which is
then refused.

The ring held by one pinned unit, in the vertical plane (spec 014, from
Hugo's spec 010, paper Fig. 4B): `make sim NAME=ring6_suspended
ARGS="--params configs/ring6_suspended.json"` (2 s at dt = 1e-4 s,
alternating ±1.7 V). D, straight above the centroid, is pinned at its
centre and stays powered; `suspended_unit` names another unit (a key in
a `--params` file; there is no CLI flag).

`--layout` works in every scene. `--no-ground` is refused in `floor` and
`suspended`, which have no table.

## Architecture (src/granulobot/)

`docs/architecture.md` has the file map and the call flow of a run, from the
CLI to the outputs. Imports are absolute
(`from granulobot.model.motor import dc_motor`). The simulator takes 2 to 26
units: a facing pair for 2, a closed ring on a regular polygon for 3 or more
(spec 006).

- `__main__.py`: the CLI (`python -m granulobot`), with `PARAMETERS`, the
  defaults used by a run, and `main`.
- `__init__.py`: `REPO_ROOT`, the repo root, for default outputs in `runs/`.
- `parameters.py`: the `Parameters` dataclass, which holds every
  physical and numerical parameter together with a comment on where it comes
  from, including `scene` (`table`, `floor`, `suspended`; spec 014) and its
  property `vertical_plane`.
- `chrono_env.py`: imports the PyChrono core without the graphics
  extensions, which fail to load (vsg3d/SDL2). Always import chrono through it
  (`from granulobot.chrono_env import chrono`). Also `vect`, `xyz`, `angle`,
  `omega`.
- `model/`, what a Granulobot is:
  - `unit.py`: `Unit` and `create_unit`, which builds one unit's four bodies
    (shell, active rotor, free rotor, outer free wheel) and their links,
    `add_armature`, the motor armature as a 1D shaft (spec 007), and
    `add_ground_torsion`, the ground torsion friction as a 1D clutch
    (spec 008); `unit_names` and `unit_pairs`. The guide of each shell
    depends on the scene (spec 014): it also locks z in the vertical plane,
    and x, y for the pinned unit of `suspended`.
  - `motor.py`: the DC motor law (`dc_motor`), the smoothed dry friction
    (`friction`), one command-voltage function per mode
    (`open_loop_voltage`, `speed_voltage`, `oscillator_voltage` with
    `update_sign`, paper eq. 2), `target_voltages_at`, the targets in force
    at time t (`target_voltages` or the `voltage_schedule` of spec 015), and
    `apply_motor`, which applies them at each step.
  - `magnets.py`: the field of axially magnetised finite cylinders, computed
    by surface-charge quadrature (the energy is Hermite-interpolated so that
    F = -dU/dd holds exactly), point dipoles (`dipoles`), and
    `apply_magnetism`, which applies them at each step.
  - `contacts.py`: `CircularContacts`, a custom collision callback with
    analytic contacts between the shells, between the magnets, with the
    table and, in `floor`, between each rim and the floor y = 0, passed to
    the NSC solver.
- `simulation/`, how a run works:
  - `world.py`: `create_system` (solver, gravity along −z on the table or
    −y in the vertical plane, the table or the floor body, placement of the
    units, ideal link, contact callback).
  - `layout.py`: `ring_positions` and `coupled_pairs`, the layout of the
    units (no PyChrono, also used by the analysis); `snap_centres` and
    `unit_centres`, the regular ring or given centres projected onto a
    coupled ring (spec 011), then placed for the scene (spec 014: on the
    floor, or rotated so that the pinned unit is on top); `pinned_index`.
  - `loop.py`: `simulate`, the time loop, the summary and the outputs.
  - `recording.py`: `measure` (one CSV row; floor and pin columns in the
    vertical scenes) and the CSV/JSON writing.
- `output/`, what we get out of a run (no PyChrono needed):
  - `analysis.py`: `analyze`, post-analysis of a CSV (rotations, distances,
    detachment events; in `oscillator` mode, `oscillation`: frequency,
    amplitude, S_max, antiphase).
  - `animation.py`: `animate`, the GIF (face-on in the vertical plane, with
    the floor or the pin drawn).

Outside the package:

- `scripts/campaign.py`: scenario sweeps and convergence campaigns.
- `configs/prototype_hugo.json`: the dimensions of Hugo's prototype, the
  defaults before spec 009 (the defaults are now the paper's unit), plus
  what is still to measure.
- `configs/ring6_alternating.json`: the 6-unit ring with alternating biases
  ±3.25 V (roadmap step 1).
- `configs/ring6_oscillating.json`: the 6-unit ring in the self-oscillating
  state, eq. 2 with G = 1 N·m/rad, α = −0.9 (roadmap step 1b).
- `configs/layout_ring6_irregular.json`: an example `--layout` file, a
  hexagon of paper units deformed by hand (spec 011).
- `configs/ring6_floor.json`: the 6-unit ring on the floor, A and B at
  +1.7 V, `mu_floor` 0.3 (spec 014, from 012).
- `configs/ring6_suspended.json`: the 6-unit ring hanging from D,
  alternating ±1.7 V (spec 014, from 010).
- `configs/ring6_floor_rolling.json`: the floor ring driven by Hugo's
  six-phase voltage schedule, 6 s (spec 015, journal entry 12).

Outputs of a run: `<name>.csv` (200 Hz measurements, including contact
forces), `<name>.json` (parameters, assumptions, summary) and `<name>.gif`
(25 fps, physical time). The `floor` scene adds the centre of mass, the floor
reaction, the rim clearance and the rim slip speeds to the CSV; `suspended`
adds the pin reaction (spec 014). See `docs/model.md` for the modelling
assumptions and the known limitations.

## Conventions

- SI units everywhere. Unit axes are along z; units are named A, B, C, ...
  In the `table` scene z points up (top view, flat on the support). In the
  vertical-plane scenes (`floor`, `suspended`, spec 014) y points up:
  gravity is along −y, the floor is y = 0, and the GIF is face-on.
- Every parameter default records its origin: measured, from the paper, or an
  estimate. Never change a physical default without a source, and record the
  change in `docs/decisions.md`.
- PyChrono 10 API notes:
  - declare the collision system explicitly
    (`sys.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)`),
    otherwise there are no contacts;
  - SWIG enums are flat symbols;
  - there is no `SetTimestep`: pass `dt` to `DoStepDynamics`;
  - a large `dt` causes tunneling;
  - names changed after version 8 (`ChVectorD` became `ChVector3d`).
- Language: everything written to the repo (code, comments, docs, commit
  messages, run outputs) is in English (specs 004 and 005). Name new things
  with the glossary in `specs/004-translate-internals/spec.md`; the old
  French names and their English equivalents are listed in
  `specs/005-translate-interface/spec.md`. Run files written before spec 005
  (French columns and keys) are not readable by `make diag` or `make replay`.

## Rules

- Never edit or delete `references/` or `cad/`.
- Never commit derived outputs (CSV, GIF, MP4, logs, run JSON) outside
  `results/`. The `.gitignore` and the pre-commit hook enforce this. In
  `results/`, a CSV over about 5 MB stays local too (`keep-result`).
  Input files (parameter JSON, `requirements.txt`, ...) are versioned: a
  parameter file worth keeping goes in `configs/` (or next to the result it
  produced in `results/`). `runs/` is ignored whole, so a file there is
  scratch.
- Commit messages are in English, in the imperative mood, with no AI
  attribution (no `Co-Authored-By` trailer, no "Generated with" line). The
  commit-msg hook enforces this.
- Don't rewrite published history on `main` (no force push).
- Fix code only when there is a real problem, and investigate before changing
  anything.

## Git hooks

Git hooks are not versioned by git itself. After a fresh clone, run
`make hooks`, or copy `tools/git-hooks/*` into `.git/hooks/` and make them
executable. Re-run it whenever `tools/git-hooks/` changes.

- `commit-msg` rejects `Co-Authored-By` trailers and "Generated with ..."
  lines.
- `pre-commit` rejects derived outputs (CSV, GIF, MP4, logs) staged outside
  `results/`. When code is staged, it also runs `make test`, which needs
  `make` and the conda env `chrono`; if `make` is missing, the tests are
  skipped with a warning.

## Agent hooks

`tools/agent-hooks/guard-code-edits.sh` is a PreToolUse hook used by both
agents. It blocks any edit of `*.py`, `*.ipynb` or `Makefile` unless the
current branch is `feature/NNN-name` and `specs/NNN-name/spec.md` exists. It
needs `python3` on the PATH. Two exceptions:
- files outside this repo (scratch scripts in a temp dir) are not guarded,
  and each git worktree is checked on its own branch;
- during a merge, files still in conflict can be edited on any branch, so a
  conflict from `sync` can be resolved on `main`.

- Claude Code runs it from `.claude/settings.json` (Edit, Write,
  NotebookEdit).
- Codex runs it from `.codex/hooks.json` (`apply_patch`). Project hooks run
  only once the project `.codex/` layer is trusted, and again after each
  change to the hooks: review and trust them with `/hooks` in Codex.
- It does not see edits made through shell commands (`sed`, `cat > file`).
  Agents must not use the shell to get around it.
- The guard and its configuration (`tools/agent-hooks/`, `.claude/settings.json`,
  `.codex/hooks.json`) change only with the developer's explicit approval,
  even though they are config files.
