# Architecture

How the code fits together: where each piece lives, and what happens, in
order, when a simulation runs. The physics behind it is in `model.md`.
Keep this page in step with the code: any spec that moves a function or a
file updates it.

## Files

```
src/granulobot/               the simulator package
├── __main__.py               CLI: python -m granulobot (PARAMETERS, main)
├── __init__.py               REPO_ROOT, the repo root (default outputs in runs/)
├── parameters.py             Parameters: every setting, with its origin
├── chrono_env.py             PyChrono import without graphics + vect, xyz, angle, omega
│
├── model/                    WHAT a Granulobot is
│   ├── unit.py               Unit and create_unit: the 4 bodies, their links, the armature,
│   │                         add_ground_torsion: the ground torsion clutch (spec 008)
│   ├── motor.py              DC motor law, friction, one voltage function per mode, apply_motor
│   ├── magnets.py            cylinder and dipole fields, apply_magnetism
│   └── contacts.py           CircularContacts: analytic shell/magnet/table/floor contacts
│
├── simulation/               HOW a run works
│   ├── world.py              create_system: solver, gravity, table or floor, placement of the units
│   ├── layout.py             ring_positions, coupled_pairs, snap_centres, unit_centres,
│   │                         pinned_index (no PyChrono)
│   ├── loop.py               simulate: the time loop, summary, outputs
│   └── recording.py          measure (one CSV row), CSV and JSON writing
│
└── output/                   WHAT we get out of it (no PyChrono)
    ├── analysis.py           rotations, distances, detachments of a run
    └── animation.py          the GIF
tests/
├── test_physics.py           laws, magnets, analysis              (make test)
└── test_dynamics.py          short PyChrono runs                  (make validate)
scripts/
└── campaign.py               scenario sweeps and convergence campaigns
configs/                      parameter files for --params, layout files for --layout
```

Where future work goes: a new layout in `simulation/layout.py` (the N-unit
ring is there since spec 006); a new controller as a command-voltage function
in `model/motor.py`, next to `open_loop_voltage`, `speed_voltage` and
`oscillator_voltage` (spec 007), picked by `apply_motor`; a new measured
quantity in `simulation/recording.py`.

## What `make sim` does

`make sim NAME=probe ARGS="--duration 0.2"` runs
`python -m granulobot --output runs/probe --duration 0.2` with `PYTHONPATH=src`.
Each step names the file it lives in; `[PyChrono]` marks library calls.

```
 python -m granulobot ...                                    [__main__.py]
   │
   ▼
 ═══ main() ═══════════════════════════════════════════════  [__main__.py]
   PARAMETERS = Parameters()  all defaults                 [parameters.py]
   parse the CLI options (argparse)
   p = PARAMETERS, then each --params JSON in order (Parameters.update_from_files),
   then --layout (Parameters.load_layout: initial_centres, n_units),
   then the flags override it
   │
   ▼
 ═══ simulate(p, output) ═══════════════════════════  [simulation/loop.py]
   │
   ├─ p.check()  are the values consistent?             [parameters.py]
   │
   ├─ 1. BUILD ──────────────────────────────────────────────────────────
   │   create_system(p)                               [simulation/world.py]
   │     ├─ ChSystemNSC(), solver PSOR or APGD             [PyChrono]
   │     ├─ gravity: (0, 0, -g) on the table, (0, -g, 0) in the vertical
   │     │  plane (scene floor or suspended, spec 014)
   │     ├─ fixed reference body (ChBody), the guides' anchor
   │     ├─ the support: scene table with ground_enabled: ChBodyEasyBox;
   │     │  scene floor: a fixed ChBody with an empty collision model, the
   │     │  partner of the floor contacts; scene suspended: none  [PyChrono]
   │     ├─ positions: unit_centres(p)                 [simulation/layout.py]
   │     │    no initial_centres: ring_positions(n_units, side),
   │     │    2 units face to face, or a ring of N on a regular polygon;
   │     │    else snap_centres: the given centres projected onto a ring
   │     │    with coupled pairs at side (spec 011);
   │     │    then the scene (spec 014): floor, shifted in y so that the
   │     │    lowest centre is at y = R; suspended, the pinned unit
   │     │    (pinned_index) and, for the regular ring, a rotation that
   │     │    puts it straight above the centroid
   │     ├─ per unit: create_unit(..., pinned)               [model/unit.py]
   │     │    shell, active rotor, free rotor, free wheel
   │     │    ├─ ChLinkMateGeneric  guide: blocks tipping (table: z free
   │     │    │  with a ground); vertical plane: z locked too, and x, y
   │     │    │  for the pinned unit
   │     │    ├─ ChLinkMotorRotationTorque  motor, active rotor <-> shell
   │     │    └─ ChLinkLockRevolute  pivots of free rotor and free wheel
   │     ├─ per unit, ground on with equivalent_disc: add_ground_torsion
   │     │    ChShaftsClutch from the support body to a fixed shaft,
   │     │    limit mu_ground M g 2R/3 (spec 008)              [model/unit.py]
   │     ├─ optional ideal link between paired magnets (--ideal-link)
   │     └─ CircularContacts(...)                     [model/contacts.py]
   │          └─ RegisterCustomCollisionCallback       [PyChrono]
   │
   ├─ 2. LOOP: duration / dt steps (20 000 for 0.2 s at 1e-5 s) ───────────
   │   each step:
   │   ├─ floor: at the first step at or after the motor ramp, centre_x
   │   │    (start of the post-ramp travel)       [simulation/recording.py]
   │   ├─ every 1/200 s: measure(t, sys, units, p, floor) -> one CSV row
   │   │                                         [simulation/recording.py]
   │   │    ├─ ComputeContactForces, GetPos, ...       [PyChrono]
   │   │    ├─ floor: centre_x, the floor body's contact force, rim
   │   │    │  clearance and bottom slip speeds
   │   │    ├─ suspended: pin_reaction, the guide's GetReaction1 turned
   │   │    │  to the world frame                      [PyChrono]
   │   │    └─ angle(), omega()                           [chrono_env.py]
   │   │    + magnet positions, from u.magnet(...)        [model/unit.py]
   │   ├─ u.clear_forces()  clear last step's forces      [model/unit.py]
   │   ├─ apply_motor(u, i, t, p)  per unit         [model/motor.py]
   │   │    ├─ target_voltages_at(t, p): target_voltages or the
   │   │    │  voltage_schedule in force (spec 015)
   │   │    ├─ command voltage of the mode: open_loop_voltage, speed_voltage,
   │   │    │  or update_sign + oscillator_voltage (theta from the motor link)
   │   │    ├─ dc_motor(...)  voltage -> current -> torque
   │   │    └─ friction(...)  internal friction of rotors and wheel
   │   ├─ apply_magnetism(units, p)  all magnet pairs [model/magnets.py]
   │   │    ├─ u.magnet(...)  magnet position             [model/unit.py]
   │   │    ├─ for_parameters(p)  magnet model, cached
   │   │    ├─ AxialCylinders.evaluate(d)  force vs distance
   │   │    │   (or dipoles(...) if magnet_model = "dipoles")
   │   │    └─ AccumulateForce / AccumulateTorque      [PyChrono]
   │   └─ sys.DoStepDynamics(dt)                       [PyChrono]
   │        ├─ calls CircularContacts.OnCustomCollision:
   │        │  contact points, normals, distances; on the table, each
   │        │  unit's ground clutch engaged only while it is on the ground;
   │        │  on the floor, one contact per rim near y = 0 (floor_contact)
   │        │                                          [model/contacts.py]
   │        ├─ solves contact forces + Coulomb friction [PyChrono]
   │        └─ integrates velocities and positions     [PyChrono]
   │
   └─ 3. END ────────────────────────────────────────────────────────────
       ├─ summary: max overlap, max force, displacements, layout;
       │    floor: com_dx_m, min_sampled_clearance_m, post_ramp
       │                                              [simulation/loop.py]
       ├─ analyze(rows, p)  rotations, distances, detachments
       │                                              [output/analysis.py]
       ├─ write_outputs: runs/probe.csv and runs/probe.json
       │    (parameters, assumptions, summary)    [simulation/recording.py]
       └─ animate(rows, p, output) -> runs/probe.gif [output/animation.py]
            matplotlib redraws from the rows; no physics; vertical plane:
            face-on, y up, the floor or the pin drawn
```

In short: `simulation/loop.py` drives a run, `model/` holds the physics we
compute ourselves, PyChrono does the heavy work inside `DoStepDynamics`, and
`output/` only runs at the end.

## Other entry points

- `make diag CSV=...`: `python -m granulobot.output.analysis`, reads a CSV and
  its JSON, prints the analysis. No PyChrono.
- `make replay CSV=...`: `python -m granulobot --replay`, redraws the GIF
  from a CSV without rerunning the dynamics (`output/animation.py`).
- `scripts/campaign.py`: calls `simulate` once per scenario and writes a
  summary to `runs/campaign/`.
- `tests/test_dynamics.py`: calls `create_system`, `apply_motor` and
  `simulate` on short runs.
