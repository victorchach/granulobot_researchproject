"""The simulated world: NSC system, solver, gravity, support, placement of the units.

create_system returns the system, the units and the SWIG objects to keep
(frame, support, contacts, links); the support is the table box, the floor
body, or None (no table, or the suspended scene). The layout (2 facing units,
a regular ring of N, or given centres, spec 011, placed for the scene, spec
014) comes from simulation/layout.py.
"""
from granulobot.chrono_env import chrono, vect
from granulobot.model.contacts import CircularContacts
from granulobot.model.unit import add_ground_torsion, create_unit
from granulobot.simulation.layout import coupled_pairs, unit_centres


def create_system(p):
    sys = chrono.ChSystemNSC()
    sys.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    sys.SetSolverType({'PSOR': chrono.ChSolver.Type_PSOR,
                      'APGD': chrono.ChSolver.Type_APGD}[p.solver])
    solver = sys.GetSolver().AsIterative()
    solver.SetMaxIterations(p.solver_iterations)
    solver.SetTolerance(p.solver_tolerance)
    sys.SetMaxPenetrationRecoverySpeed(p.contact_recovery_speed)
    # Spec 014: z points up on the table; y points up in the vertical-plane scenes.
    sys.SetGravitationalAcceleration(vect((0, -p.gravity, 0) if p.vertical_plane
                                          else (0, 0, -p.gravity)))
    chrono.ChCollisionModel.SetDefaultSuggestedEnvelope(p.collision_envelope)
    chrono.ChCollisionModel.SetDefaultSuggestedMargin(p.collision_margin)
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(p.mu_shells)
    mat.SetRestitution(p.restitution)
    mat.SetCompliance(p.compliance_shells)
    mat.SetRollingFriction(p.rolling_resistance)
    mat.SetSpinningFriction(p.spinning_resistance)
    frame = chrono.ChBody()
    frame.SetFixed(True)
    sys.AddBody(frame)
    ground = None  # the support: the table box, or the floor body
    if p.scene == 'floor':
        # Spec 014 (from 012): the fixed contact partner of the analytic floor
        # contacts at y = 0. It has an empty collision model: no Bullet shape,
        # no size, no material of its own.
        ground = chrono.ChBody()
        ground.SetFixed(True)
        ground.AddCollisionModel(chrono.ChCollisionModel())
        sys.AddBody(ground)
    elif p.scene == 'table' and p.ground_enabled:
        mat_ground = chrono.ChContactMaterialNSC()
        mat_ground.SetFriction(p.mu_ground)
        mat_ground.SetRestitution(p.restitution)
        mat_ground.SetRollingFriction(p.rolling_resistance)
        mat_ground.SetSpinningFriction(p.spinning_resistance)
        ground = chrono.ChBodyEasyBox(p.ground_width, p.ground_width, p.ground_thickness,
                                      1000, False, True, mat_ground)
        ground.SetPos(chrono.ChVector3d(0, 0, -p.ground_thickness / 2))
        ground.SetFixed(True)
        if p.ground_model == 'equivalent_disc':
            ground.GetCollisionModel().SetFamilyMask(0)  # Support added by the callback.
        sys.AddBody(ground)
    positions, layout = unit_centres(p)
    pinned = ord(layout["pinned_unit"]) - 65 if "pinned_unit" in layout else None
    units = [create_unit(sys, p, mat, frame, i, positions, pinned=i == pinned)
             for i in range(len(positions))]
    links = []
    if p.ground_torsion:
        # Spec 008: torsion as a clutch to this fixed shaft, not NSC spinning friction.
        ground_shaft = chrono.ChShaft()
        ground_shaft.SetFixed(True)
        sys.Add(ground_shaft)
        links.append(ground_shaft)
        for u in units:
            add_ground_torsion(sys, u, p, ground_shaft)
    if p.ideal_link:
        # Reference link, rigid and with no breaking threshold. It keeps the
        # relative pose of the two rotors, never their centres on the ground.
        for i, j in coupled_pairs(p.n_units):
            _, _, a, _ = units[i].magnet(True, p)
            _, _, b, _ = units[j].magnet(False, p)
            point = vect(tuple((x + y) / 2 for x, y in zip(a, b)))
            link = chrono.ChLinkLockLock()
            link.Initialize(units[i].active, units[j].free, chrono.ChFramed(point))
            sys.AddLink(link)
            links.append(link)
    contacts = CircularContacts(units, mat, p, ground)
    sys.RegisterCustomCollisionCallback(contacts)
    return sys, units, (frame, ground, contacts, links)  # Keep the SWIG references alive.
