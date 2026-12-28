"""PyChrono dynamics checks: motor reaction, no drift, armature and oscillator (spec 007), ground torsion (spec 008),
the scenes (spec 014: table regression, floor, suspended), the voltage schedule (spec 015).

Run in conda chrono, from the repo root:
    PYTHONPATH=src python tests/test_dynamics.py   (or make validate)
"""
from pathlib import Path
import argparse
import math
import tempfile
import unittest

from granulobot import REPO_ROOT
from granulobot.chrono_env import chrono, omega
from granulobot.model.motor import apply_motor
from granulobot.parameters import SHAFT_INERTIA, Parameters
from granulobot.simulation.loop import simulate
from granulobot.simulation.recording import measure
from granulobot.simulation.world import create_system


class Dynamics(unittest.TestCase):
    def test_two_mobile_units_and_ideal_reference(self):
        p = Parameters(n_units=2, ideal_link=True, duration=0.01,
                       target_voltages=(0.3, 0, 0))
        sys, units, refs = create_system(p)
        self.assertEqual(len(units), 2)
        self.assertTrue(all(not u.body.IsFixed() for u in units))
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'ideal', gif=False)
        pair = summary['attachment']['pairs']['A_active/B_free']
        self.assertLess(abs(pair['final_distance_m'] - pair['initial_distance_m']), 1e-6)

    def test_circular_contacts_under_attraction(self):
        # The rigid reference checks the geometry and the absence of penetration.
        p = Parameters(duration=0.05, motors_enabled=False,
                       compliance_shells=0, compliance_magnets=0)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / "contacts", gif=False)
        self.assertLess(max(summary["max_overlap_m"].values()), 1e-6)
        for n in ("A", "B", "C"):
            self.assertGreaterEqual(rows[-1][f"{n}_z_m"], p.H / 2 - 1e-6)

    def test_compliant_deformation_stays_small(self):
        p = Parameters(duration=0.05, motors_enabled=False)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'compliance', gif=False, verbose=False)
        # With elasticity, the geometric overlap stands for a deformation.
        # Model criterion: less than 0.1 % of the radius, unlike the rigid reference.
        self.assertLess(max(summary['max_overlap_m'].values()), 0.001 * p.R)

    def test_internal_motor_conserves_momentum(self):
        p = Parameters(ground_enabled=False, gravity=0, magnetism_enabled=False,
                       internal_friction_enabled=False, motor_mode="torque",
                       target_torques=(0.002, 0, 0), startup_ramp=0)
        sys, units, refs = create_system(p)
        for k in range(500):
            for i, u in enumerate(units):
                u.clear_forces()
                apply_motor(u, i, sys.GetChTime(), p)
            sys.DoStepDynamics(p.dt)
        u = units[0]
        # With the armature (spec 007) it takes angular momentum too, so only the
        # relative rotation keeps the sign of the torque in the lab frame.
        self.assertGreater(omega(u.active) - omega(u.body), 0)
        self.assertLess(omega(u.body), 0)
        px = py = lz = 0.0
        for u in units:
            for b in u.dynamic_bodies():
                pos, vel, m = b.GetPos(), b.GetPosDt(), b.GetMass()
                px += m * vel.x
                py += m * vel.y
                lz += b.GetInertiaXX().z * omega(b) + m * (pos.x * vel.y - pos.y * vel.x)
            lz += sum(x.GetInertia() * x.GetPosDt() for x in u.armature_links
                      if isinstance(x, chrono.ChShaft))
        self.assertAlmostEqual(px, 0, delta=1e-8)
        self.assertAlmostEqual(py, 0, delta=1e-8)
        self.assertAlmostEqual(lz, 0, delta=2e-8)

    def test_still_without_excitation_and_total_mass(self):
        p = Parameters(ground_enabled=False, gravity=0, motors_enabled=False,
                       magnetism_enabled=False, duration=0.01)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / "rest", gif=False)
        for n in ("A", "B", "C"):
            self.assertAlmostEqual(summary["final_displacement_m"][n], 0, delta=1e-9)
            self.assertAlmostEqual(rows[-1][f"{n}_body_omega_rad_s"], 0, delta=1e-9)
        sys, units, refs = create_system(p)
        for u in units:
            self.assertAlmostEqual(sum(b.GetMass() for b in u.dynamic_bodies()), p.M)

    def test_outer_wheel_turns_independently(self):
        p = Parameters(ground_enabled=False, gravity=0, motors_enabled=False,
                       magnetism_enabled=False, wheel_friction_torque=0,
                       wheel_viscosity=0, internal_friction_enabled=False,
                       initial_gap=0.01)
        sys, units, refs = create_system(p)
        u = units[0]
        self.assertFalse(u.wheel.IsFixed())
        u.wheel.SetAngVelParent(chrono.ChVector3d(0, 0, 1))
        for _ in range(100):
            sys.DoStepDynamics(p.dt)
        self.assertAlmostEqual(omega(u.wheel), 1, delta=1e-6)
        self.assertAlmostEqual(omega(u.body), 0, delta=1e-6)

    def test_contacts_with_powered_motors(self):
        p = Parameters(duration=0.02, startup_ramp=0)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'powered', gif=False, verbose=False)
        self.assertLess(max(summary['max_overlap_m'].values()), 0.001 * p.R)

    def test_hexagon_ring_magnets_face_their_neighbours(self):
        # Spec 006: same magnet gap as the triangle, active magnet towards unit i+1.
        def gaps(p):
            sys, units, refs = create_system(p)
            n, out = len(units), []
            for i, u in enumerate(units):
                _, _, a, _ = u.magnet(True, p)
                _, _, b, _ = units[(i + 1) % n].magnet(False, p)
                c, c_next = u.body.GetPos(), units[(i + 1) % n].body.GetPos()
                to_next = (c_next.x - c.x, c_next.y - c.y)
                to_magnet = (a[0] - c.x, a[1] - c.y)
                cross = to_next[0] * to_magnet[1] - to_next[1] * to_magnet[0]
                dot = to_next[0] * to_magnet[0] + to_next[1] * to_magnet[1]
                self.assertAlmostEqual(cross, 0, delta=1e-12)
                self.assertGreater(dot, 0)
                out.append(math.dist(a[:2], b[:2]))
            return units, out
        six = (3.25, -3.25, 3.25, -3.25, 3.25, -3.25)
        units, hexagon = gaps(Parameters(n_units=6, target_voltages=six))
        self.assertEqual(len(units), 6)
        _, triangle = gaps(Parameters())
        for g in hexagon:
            self.assertAlmostEqual(g, triangle[0], delta=1e-12)

    def test_given_layout_holds_without_motors(self):
        # Spec 011: from the irregular example the units stay put and coupled.
        # dt = 1e-4 as in the ring scenarios: at 1e-5 the paper unit drifts on
        # the ground even from the regular ring (open issue, specs/IDEES.md).
        p = Parameters(duration=0.05, motors_enabled=False, target_voltages=(0,) * 6,
                       dt=1e-4)
        p.load_layout(REPO_ROOT / 'configs' / 'layout_ring6_irregular.json')
        sys, units, refs = create_system(p)
        for i, u in enumerate(units):  # each active magnet on the line towards unit i+1
            _, _, a, _ = u.magnet(True, p)
            c, c_next = u.body.GetPos(), units[(i + 1) % 6].body.GetPos()
            to_next, to_magnet = (c_next.x - c.x, c_next.y - c.y), (a[0] - c.x, a[1] - c.y)
            self.assertAlmostEqual(to_next[0] * to_magnet[1] - to_next[1] * to_magnet[0], 0, delta=1e-12)
            self.assertGreater(to_next[0] * to_magnet[0] + to_next[1] * to_magnet[1], 0)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'layout', gif=False, verbose=False)
        self.assertEqual(summary['layout']['source'], 'centres')
        self.assertLess(max(summary['max_overlap_m'].values()), 0.001 * p.R)
        # The magnets close the 0.05 mm initial gap (about 0.06 mm), then nothing moves.
        self.assertLess(max(summary['final_displacement_m'].values()), 0.005 * p.R)
        pairs = summary['attachment']['pairs']
        self.assertEqual(len(pairs), 6)
        self.assertTrue(all(pair['stays_close'] for pair in pairs.values()))

    def test_two_units_face_each_other_along_given_centres(self):
        # Spec 011: A's active magnet points at B and B's free magnet at A,
        # also when the pair is not along x.
        p = Parameters(n_units=2, target_voltages=(0, 0))
        s = 2 * p.R + p.initial_gap
        p.initial_centres = ((0.0, 0.0), (s * math.cos(1.0), s * math.sin(1.0)))
        p.check()
        sys, units, refs = create_system(p)
        for u, active, other in ((units[0], True, units[1]), (units[1], False, units[0])):
            _, _, m, _ = u.magnet(active, p)
            c, o = u.body.GetPos(), other.body.GetPos()
            to_other, to_magnet = (o.x - c.x, o.y - c.y), (m[0] - c.x, m[1] - c.y)
            self.assertAlmostEqual(to_other[0] * to_magnet[1] - to_other[1] * to_magnet[0], 0, delta=1e-12)
            self.assertGreater(to_other[0] * to_magnet[0] + to_other[1] * to_magnet[1], 0)

    def test_hexagon_alternating_short_run(self):
        p = Parameters(n_units=6, target_voltages=(3.25, -3.25, 3.25, -3.25, 3.25, -3.25),
                       duration=0.003, startup_ramp=0)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'ring6', gif=False, verbose=False)
        self.assertEqual(len(summary['attachment']['pairs']), 6)
        self.assertLess(max(summary['max_overlap_m'].values()), 0.001 * p.R)


class Armature(unittest.TestCase):
    """Spec 007: motor armature inertia and the eq. 2 oscillator."""

    @staticmethod
    def bench(**changes):
        # Two units, magnetism and ground off, shells fixed: each rotor is isolated.
        p = Parameters(n_units=2, magnetism_enabled=False, ground_enabled=False, gravity=0,
                       dt=1e-4, **changes)
        p.check()
        sys, units, refs = create_system(p)
        for u in units:
            u.body.SetFixed(True)
        # refs holds the contact callback: dropping it crashes Chrono (SWIG director).
        return p, sys, units, refs

    @staticmethod
    def step(p, sys, units):
        t = sys.GetChTime()
        for i, u in enumerate(units):
            u.clear_forces()
            apply_motor(u, i, t, p)
        sys.DoStepDynamics(p.dt)

    def test_reflected_inertia(self):
        # Constant torque, no friction: theta_ddot = tau / (I_rotor + beta² J_m).
        tau = 0.01
        p, sys, units, refs = self.bench(motor_mode="torque", target_torques=(tau, 0),
                                   startup_ramp=0, internal_friction_enabled=False)
        for _ in range(1000):
            self.step(p, sys, units)
        inertia = p.active_rotor_inertia + p.gear_ratio**2 * p.armature_inertia
        expected = tau / inertia * sys.GetChTime()
        self.assertAlmostEqual(omega(units[0].active) / expected, 1, delta=0.01)
        self.assertAlmostEqual(units[0].armature.GetPosDt() / (p.gear_ratio * omega(units[0].active)),
                               1, delta=1e-4)

    def test_isolated_rotor_matches_paper_fig8f(self):
        # Paper fig. 8F: |u| = 1 V, G = 1 N.m/rad, alpha = -0.5, switched on at t = 0:
        # predicted limit cycle omega = 7.29 rad/s, amplitude 0.30 rad.
        p, sys, units, refs = self.bench(motor_mode="oscillator", target_voltages=(1, 1),
                                   feedback_gain=1.0, damping_parameter=-0.5,
                                   startup_ramp=0, max_torque=1.0)
        ts, theta = [], []
        while sys.GetChTime() < 6:
            self.step(p, sys, units)
            if sys.GetChTime() > 3:
                ts.append(sys.GetChTime())
                theta.append(units[0].theta)
        mean = sum(theta) / len(theta)
        ups = [t for t, a, b in zip(ts[1:], theta, theta[1:]) if a < mean <= b]
        frequency = 2 * math.pi * (len(ups) - 1) / (ups[-1] - ups[0])
        amplitude = (max(theta) - min(theta)) / 2
        self.assertAlmostEqual(frequency / 7.29, 1, delta=0.15)
        self.assertAlmostEqual(amplitude / 0.30, 1, delta=0.15)

    def test_oscillator_pair_stays_coupled(self):
        p = Parameters(n_units=2, motor_mode="oscillator", target_voltages=(3.25, -3.25),
                       max_torque=1.0, dt=1e-4, duration=1.0)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'osc_pair', gif=False, verbose=False)
        self.assertTrue(summary['attachment']['pairs']['A_active/B_free']['stays_close'])
        self.assertIsNotNone(summary['attachment']['oscillation'])
        self.assertTrue(all(math.isfinite(v) for v in rows[-1].values()))
        self.assertIn('A_active_rel_angle_rad', rows[-1])

    def test_bias_sign_holds_during_the_ramp(self):
        # Spec 007: the alternating initial signs survive the magnets snapping shut.
        p = Parameters(n_units=6, motor_mode="oscillator", target_voltages=(3.25, -3.25) * 3,
                       max_torque=1.0, dt=1e-4, duration=0.3)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'osc_ramp', gif=False, verbose=False)
        for r in rows:
            self.assertEqual([r[f'{n}_bias_sign'] for n in 'ABCDEF'], [1, -1] * 3)

    def test_initial_bias_sign_and_no_armature(self):
        # Oscillator: initial sign from target_voltages; other modes: 0.
        p = Parameters(n_units=2, motor_mode="oscillator", target_voltages=(3.25, -3.25))
        sys, units, refs = create_system(p)
        self.assertEqual([u.bias_sign for u in units], [1, -1])
        self.assertTrue(units[0].armature_links)
        # armature_inertia = 0: no shafts, untouched inertias (the model before spec 007).
        p = Parameters(n_units=2, target_voltages=(3.25, -3.25), armature_inertia=0)
        sys, units, refs = create_system(p)
        self.assertEqual([u.bias_sign for u in units], [0, 0])
        self.assertEqual(units[0].armature_links, ())
        self.assertIsNone(units[0].armature)
        # Only the ground torsion shaft (spec 008) is taken off the shell.
        self.assertAlmostEqual(units[0].body.GetInertiaXX().z,
                               p.body_inertia_factor * p.body_mass * p.R**2 - SHAFT_INERTIA,
                               places=15)
        icom = p.active_rotor_inertia - p.active_rotor_mass * p.active_rotor_eccentricity**2
        self.assertAlmostEqual(units[0].active.GetInertiaXX().z, icom, places=15)
        p.duration, p.dt = 0.01, 1e-4
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'no_armature', gif=False, verbose=False)
        self.assertTrue(all(r['A_bias_sign'] == 0 for r in rows))


class GroundTorsion(unittest.TestCase):
    """Spec 008: the ground torsion is an exact Coulomb limit that does not depend on dt."""

    @staticmethod
    def spin(dt, torque, duration=0.1):
        # Two units far apart, no magnets, no motor law and no armature: the
        # rotors and the wheel turn freely, so the shell alone feels the torque.
        p = Parameters(n_units=2, magnetism_enabled=False, motors_enabled=False,
                       armature_inertia=0, initial_gap=0.05, dt=dt)
        p.check()
        sys, units, refs = create_system(p)
        u = units[0]
        while sys.GetChTime() < duration - dt / 2:
            u.clear_forces()
            u.body.AccumulateTorque(u.idx_body, chrono.ChVector3d(0, 0, torque), False)
            sys.DoStepDynamics(dt)
        return p, sys.GetChTime(), omega(u.body)

    def test_stick_below_and_slip_above_the_limit(self):
        p = Parameters()
        limit = p.ground_torsion_limit
        inertia = p.body_inertia_factor * p.body_mass * p.R**2  # shell + its torsion shaft
        slip = []
        for dt in (1e-4, 5e-5):
            _, t, w = self.spin(dt, 0.5 * limit)
            self.assertLess(abs(w), 1e-6)  # solver tolerance level; slipping gives 6 rad/s
            _, t, w = self.spin(dt, 2 * limit)
            self.assertAlmostEqual(w / (limit * t / inertia), 1, delta=0.01)
            slip.append(w)
        self.assertAlmostEqual(slip[1] / slip[0], 1, delta=0.01)

    def test_clutch_only_on_the_equivalent_disc_ground(self):
        p = Parameters(n_units=2)
        sys, units, refs = create_system(p)
        self.assertAlmostEqual(units[0].ground_clutch.GetTorqueLimit(), p.ground_torsion_limit)
        for changes in ({'ground_enabled': False}, {'ground_model': 'bullet'}):
            sys, units, refs = create_system(Parameters(n_units=2, **changes))
            self.assertIsNone(units[0].ground_clutch)


class TableRegression(unittest.TestCase):
    """Spec 014: the table scene gives main's outputs.

    Reference values recorded from main d0907cc (before spec 014), macOS,
    PyChrono 10.0.0. The full manual check (0.2 s, byte-identical CSV) is in
    specs/014-vertical-plane/spec.md, Results.
    """

    def test_ring6_alternating_matches_main(self):
        p = Parameters()
        p.update_from_files([REPO_ROOT / 'configs' / 'ring6_alternating.json'])
        p.dt, p.duration = 1e-4, 0.1
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'table', gif=False, verbose=False)
        self.assertEqual((len(rows), len(rows[-1])), (21, 245))
        self.assertFalse([k for k in rows[0] if k.startswith(('com_', 'floor_', 'pin_'))
                          or k.endswith('_bottom_vx_m_s')])
        self.assertEqual(summary['layout'], {'source': 'regular'})
        last = rows[-1]
        # Tolerances leave room for another platform (Hugo's Ubuntu) and stay
        # far below the effects of interest (shape changes of 0.1 mm or more).
        for key, value, delta in (('A_x_m', -0.02399761352672404, 1e-7),
                                  ('A_y_m', -0.04156981667682514, 1e-7),
                                  ('D_x_m', 0.02399749075390474, 1e-7),
                                  ('AB_distance_m', 0.04799951020164044, 1e-7),
                                  ('A_body_angle_rad', -0.005609426915847785, 1e-5),
                                  ('A_active_rel_angle_rad', 0.007687418285291104, 1e-5),
                                  ('C_free_rel_omega_rad_s', 0.27606468861444544, 1e-3)):
            with self.subTest(key=key):
                self.assertAlmostEqual(last[key], value, delta=delta)
        self.assertEqual(last['n_contacts_incl_ground'], 24)


class Floor(unittest.TestCase):
    """Spec 014, floor scene (from spec 012): a free ring on a level frictional floor."""

    def test_free_ring_on_smooth_floor(self):
        p = Parameters()
        p.update_from_files([REPO_ROOT / 'configs' / 'ring6_floor.json'])
        p.mu_floor = 0
        p.duration = 0.02
        p.startup_ramp = 0.005
        p.sample_rate = 100  # The ramp ends between two CSV samples.
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'floor', gif=False, verbose=False)
        for name in 'ABCDEF':
            if name in 'AB':
                self.assertAlmostEqual(rows[0][name + '_y_m'], p.R)
            else:
                self.assertGreater(rows[0][name + '_y_m'], p.R)
            self.assertAlmostEqual(rows[-1][name + '_z_m'], rows[0][name + '_z_m'])
        self.assertLess(max(abs(r['floor_Fx_N']) for r in rows), 1e-8)
        self.assertLess(max(abs(r['com_x_m'] - rows[0]['com_x_m']) for r in rows), 1e-8)
        self.assertAlmostEqual(summary['post_ramp']['start_s'], p.startup_ramp)
        self.assertLess(abs(summary['post_ramp']['mean_vx_m_s']), 1e-6)
        self.assertEqual(summary['layout']['scene'], 'floor')
        for (x, y), name in zip(summary['layout']['centres_m'], 'ABCDEF'):
            self.assertEqual((x, y), (rows[0][name + '_x_m'], rows[0][name + '_y_m']))

    def test_weight_slip_and_lift_off(self):
        # Centre both rotors for a static load test. Eccentric rotors swing under gravity.
        p = Parameters(n_units=2, scene='floor', mu_floor=0.4, dt=1e-4,
                       active_rotor_eccentricity=0, free_rotor_eccentricity=0)
        sys, units, refs = create_system(p)
        floor = refs[1]
        for u in units:
            self.assertFalse(u.body.IsFixed())
            self.assertIsNone(u.ground_clutch)
        for _ in range(40):
            sys.DoStepDynamics(p.dt)
        row = measure(sys.GetChTime(), sys, units, p, floor)
        self.assertAlmostEqual(row['floor_Fy_N'], 2 * p.M * p.gravity, delta=1e-4)
        for part in ('body', 'wheel'):  # 50/50 with the rim compliance
            self.assertAlmostEqual(row[f'A_contact_{part}_Fy_N'], p.M * p.gravity / 2, delta=1e-4)
        for u in units:
            for b in u.dynamic_bodies():
                b.SetPosDt(chrono.ChVector3d(0.01, 0, 0))
        sys.DoStepDynamics(p.dt)
        row = measure(sys.GetChTime(), sys, units, p, floor)
        self.assertLess(row['floor_Fx_N'], 0)  # friction opposes the slip
        self.assertAlmostEqual(-row['floor_Fx_N'], p.mu_floor * row['floor_Fy_N'], delta=1e-5)
        for u in units:
            for b in u.dynamic_bodies():
                b.SetPos(b.GetPos() + chrono.ChVector3d(0, 0.01, 0))
        sys.DoStepDynamics(p.dt)
        row = measure(sys.GetChTime(), sys, units, p, floor)
        self.assertEqual((row['floor_Fx_N'], row['floor_Fy_N']), (0, 0))  # in flight


class Suspended(unittest.TestCase):
    """Spec 014, suspended scene (from spec 010): the ring held by one pinned unit."""

    def test_pin_gravity_and_no_support(self):
        p = Parameters(n_units=6, scene='suspended', initial_gap=0.05, dt=1e-4,
                       target_voltages=(1.7,) * 6)
        p.check()
        sys, units, refs = create_system(p)
        held = units[3]  # auto: D
        self.assertEqual([u.pinned for u in units], [False, False, False, True, False, False])
        self.assertIsNone(refs[1])  # no table, no floor
        self.assertTrue(all(u.ground_clutch is None for u in units))
        g = sys.GetGravitationalAcceleration()
        self.assertEqual((g.x, g.y, g.z), (0, -p.gravity, 0))
        self.assertGreater(held.body.GetPos().y,
                           max(u.body.GetPos().y for u in units if u is not held))
        pivot = held.body.GetPos()
        initial_position = (pivot.x, pivot.y, pivot.z)
        apply_motor(held, 3, 1, p)
        self.assertAlmostEqual(held.voltage, 1.7)
        self.assertGreater(held.motor_torque, 0)
        # No magnetic forces are accumulated and the initial gaps prevent contacts.
        sys.DoStepDynamics(p.dt)
        self.assertEqual(sys.GetNumContacts(), 0)
        self.assertAlmostEqual(units[0].body.GetPosDt().y, -p.gravity * p.dt, places=8)
        pivot = held.body.GetPos()
        for actual, expected in zip((pivot.x, pivot.y, pivot.z), initial_position):
            self.assertAlmostEqual(actual, expected, places=10)
        self.assertGreater(abs(omega(held.body)), 1e-6)
        self.assertGreater(abs(omega(held.active) - omega(held.body)), 1e-6)

    def test_layout_start_and_pin_match_the_report(self):
        # Review of spec 014: with a layout, the run starts from the reported
        # centres and pins the reported unit (auto = highest centre, E here).
        p = Parameters()
        p.update_from_files([REPO_ROOT / 'configs' / 'ring6_suspended.json'])
        p.load_layout(REPO_ROOT / 'configs' / 'layout_ring6_irregular.json')
        p.duration = 0.002
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'suspended', gif=False, verbose=False)
        layout = summary['layout']
        self.assertEqual((layout['scene'], layout['pinned_unit']), ('suspended', 'E'))
        for name, (x, y) in zip('ABCDEF', layout['centres_m']):
            self.assertAlmostEqual(rows[0][name + '_x_m'], x, places=12)
            self.assertAlmostEqual(rows[0][name + '_y_m'], y, places=12)
        sys, units, _ = create_system(p)
        self.assertEqual([u.pinned for u in units], [n == 'E' for n in 'ABCDEF'])

    def test_pin_reaction_balances_the_weight_at_rest(self):
        # A rigid triangle (ideal links, no gap contacts) hanging from B, its
        # centroid straight below the pin; centred rotors, so nothing swings.
        # No armature, so that the pinned shell alone can be spun below.
        p = Parameters(n_units=3, scene='suspended', ideal_link=True, magnetism_enabled=False,
                       motors_enabled=False, active_rotor_eccentricity=0,
                       free_rotor_eccentricity=0, armature_inertia=0, dt=1e-4)
        p.check()
        sys, units, refs = create_system(p)
        for _ in range(100):
            for u in units:
                u.clear_forces()
            sys.DoStepDynamics(p.dt)
        row = measure(sys.GetChTime(), sys, units, p)
        weight = p.n_units * p.M * p.gravity
        self.assertAlmostEqual(row['pin_Fy_N'], weight, delta=1e-6 * weight)
        self.assertAlmostEqual(row['pin_Fx_N'], 0, delta=1e-6 * weight)
        # The reaction stays in the world frame while the pinned shell turns.
        held = next(u for u in units if u.pinned)
        held.body.SetAngVelParent(chrono.ChVector3d(0, 0, 20.0))
        for _ in range(500):
            sys.DoStepDynamics(p.dt)
        self.assertGreater(abs(held.body.GetRot().GetCardanAnglesXYZ().z), 0.5)
        row = measure(sys.GetChTime(), sys, units, p)
        self.assertAlmostEqual(row['pin_Fy_N'], weight, delta=1e-3 * weight)
        self.assertAlmostEqual(row['pin_Fx_N'], 0, delta=1e-3 * weight)


class VoltageSchedule(unittest.TestCase):
    """Spec 015: target voltages that change during a run."""

    @staticmethod
    def row_at(rows, t):
        return min(rows, key=lambda r: abs(r['t_s'] - t))

    def test_voltage_mode_switches_at_the_scheduled_sample(self):
        p = Parameters(dt=1e-4, duration=0.1, startup_ramp=0.01,
                       voltage_schedule=[[0, [1, 1, 1]], [0.05, [-2, -2, -2]]])
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'schedule', gif=False, verbose=False)
        # A row holds the voltage applied at the step before it.
        self.assertAlmostEqual(self.row_at(rows, 0.005)['A_voltage_V'], 0.49, delta=0.011)  # ramp
        for t, expected in ((0.02, 1), (0.045, 1), (0.05, 1), (0.055, -2), (0.1, -2)):
            with self.subTest(t=t):
                for name in 'ABC':
                    self.assertAlmostEqual(self.row_at(rows, t)[name + '_voltage_V'], expected,
                                           places=9)
        self.assertEqual(summary['voltage_schedule'], {'entries': 2, 'switch_times_s': [0.05]})

    def test_cli_refuses_voltages_with_a_schedule(self):
        import contextlib
        import io
        import sys
        from unittest import mock
        import granulobot.__main__ as cli
        argv = ['granulobot', '--params', str(REPO_ROOT / 'configs' / 'ring6_floor_rolling.json'),
                '--voltages', '1', '1', '1', '1', '1', '1', '--no-gif']
        err = io.StringIO()
        with mock.patch.object(sys, 'argv', argv), mock.patch.object(cli, 'PARAMETERS', Parameters()), \
                mock.patch.object(cli, 'simulate') as run, contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit):
                cli.main()
        run.assert_not_called()
        self.assertIn('cannot be combined', err.getvalue())

    def test_oscillator_signs_and_bias_follow_the_schedule(self):
        # G = alpha = 0 (eq. 7): the voltage is the signed bias, so its size shows |V(t)|.
        # The second entry has the opposite signs: only its size may act, the sign
        # stays with each rotor's sign memory (2-unit bench, no reversal in 0.05 s).
        p = Parameters(n_units=2, motor_mode='oscillator', feedback_gain=0, damping_parameter=0,
                       dt=1e-4, duration=0.05, startup_ramp=0.01,
                       voltage_schedule=[[0, [1, -1]], [0.03, [-2, 2]]])
        p.check()
        _, units, _ = create_system(p)
        self.assertEqual([u.bias_sign for u in units], [1, -1])
        with tempfile.TemporaryDirectory() as tmp:
            rows, _ = simulate(p, Path(tmp) / 'oscillator', gif=False, verbose=False)
        for t, size in ((0.02, 1), (0.025, 1), (0.04, 2), (0.05, 2)):
            with self.subTest(t=t):
                for name, sign in (('A', 1), ('B', -1)):
                    self.assertAlmostEqual(self.row_at(rows, t)[name + '_voltage_V'], sign * size,
                                           places=9)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--animation", action="store_true", help="make the final animation after the tests")
    args = parser.parse_args()
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(case)
                               for case in (Dynamics, Armature, GroundTorsion, TableRegression,
                                            Floor, Suspended, VoltageSchedule))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    if args.animation:
        simulate(Parameters(), REPO_ROOT / "runs" / "validation_animation")
