"""Physical checks of the laws, without PyChrono dynamics (fast)."""
import json
import math
import random
import tempfile
import unittest
from pathlib import Path
from granulobot.parameters import Parameters
from granulobot.model.magnets import cross, dipoles, for_parameters, AxialCylinders
from granulobot.model.motor import (friction, dc_motor, oscillator_voltage, target_voltages_at,
                                    update_sign)
from granulobot.output.analysis import analyze, oscillation
from granulobot.simulation.layout import (coupled_pairs, orientation, ring_positions,
                                          snap_centres, unit_centres)

CONFIGS = Path(__file__).resolve().parent.parent / 'configs'
SIX = (3.25, -3.25, 3.25, -3.25, 3.25, -3.25)


class PhysicsLaws(unittest.TestCase):
    def test_cylinders_force_gradient_and_dipole_limit(self):
        p = Parameters()
        model = for_parameters(p)
        # From contact (d = outer diameter) outwards (spec 009: the distances
        # follow the magnet size, so none falls inside the magnets).
        D = p.magnet_outer_diameter
        for d in (D, 1.25 * D, 2.5 * D, 0.1):
            h = 1e-7
            gradient = (model.evaluate(d+h)[0] - model.evaluate(d-h)[0]) / (2*h)
            self.assertAlmostEqual(model.evaluate(d)[1], -gradient, delta=1e-6)
        d = 0.2
        limit = 3e-7 * p.magnet_moment**2 / d**4
        self.assertLess(abs(model.evaluate(d)[1] / limit - 1), 0.01)

    def test_cylinders_refined_quadrature(self):
        p = Parameters()
        base = for_parameters(p).direct(p.magnet_outer_diameter)[1]
        fine = AxialCylinders(p.magnet_outer_diameter, p.magnet_inner_diameter,
            p.magnet_thickness, p.remanence, epsilon=p.magnetic_softening,
            radial=6, angular=24).direct(p.magnet_outer_diameter)[1]
        self.assertLess(abs(base / fine - 1), 0.01)

    def test_flush_geometry_and_axial_attraction(self):
        p = Parameters()
        self.assertAlmostEqual(p.magnet_radius + p.magnet_outer_diameter / 2, p.R)
        r = (p.magnet_outer_diameter, 0, 0)
        force, _, _, _ = dipoles(r, (0, 0, p.magnet_moment),
                                (0, 0, -p.magnet_moment), p.magnetic_softening)
        self.assertLess(force[0], 0)

    def test_analysis_separates_body_rotation_and_detachment(self):
        p = Parameters(n_units=2, startup_ramp=0)
        rows = []
        for t in (0, 0.04):
            r = {'t_s': t}
            for n in ('A', 'B'):
                r.update({f'{n}_body_angle_rad': -t if n == 'A' else 0,
                          f'{n}_active_angle_rad': 0, f'{n}_free_angle_rad': 0,
                          f'{n}_free_rel_omega_rad_s': 0,
                          f'{n}_x_m': 0, f'{n}_y_m': 0,
                          f'{n}_body_omega_rad_s': -1 if n == 'A' else 0,
                          f'{n}_active_rel_omega_rad_s': 1 if n == 'A' else 0})
            r.update({'A_active_magnet_x_m': 0, 'A_active_magnet_y_m': 0,
                      'B_free_magnet_x_m': 0.018, 'B_free_magnet_y_m': 0})
            rows.append(r)
        summary = analyze(rows, p)
        self.assertEqual(summary['units']['A']['rotor_abs_over_rel_ratio'], 0)
        self.assertTrue(summary['pairs']['A_active/B_free']['stays_close'])
        rows[-1]['B_free_magnet_x_m'] += 0.004
        self.assertEqual(analyze(rows, p)['pairs']['A_active/B_free']['first_separation_s'], 0.04)

    def test_force_gradient_energy(self):
        r, mi, mj = (0.021, -0.013, 0.004), (0.2, 0.1, 0.02), (-0.12, 0.21, 0.03)
        f, _, _, _ = dipoles(r, mi, mj, 0.008)
        h = 1e-7
        for k in range(3):
            rp, rm = list(r), list(r)
            rp[k] += h
            rm[k] -= h
            gradient = (dipoles(rp, mi, mj, 0.008)[3] - dipoles(rm, mi, mj, 0.008)[3]) / (2 * h)
            self.assertAlmostEqual(f[k], -gradient, delta=1e-7)

    def test_action_reaction_and_total_moment(self):
        r, mi, mj = (0.021, -0.013, 0.004), (0.2, 0.1, 0.02), (-0.12, 0.21, 0.03)
        f, ti, tj, _ = dipoles(r, mi, mj, 0.008)
        inverse = dipoles(tuple(-x for x in r), mj, mi, 0.008)[0]
        orbital = cross(r, f)
        for k in range(3):
            self.assertAlmostEqual(f[k], -inverse[k], places=12)
            self.assertAlmostEqual(ti[k] + tj[k] + orbital[k], 0, places=12)

    def test_torque_orientation_gradient(self):
        r, mi, mj = (0.022, 0.01, 0), (0.2, 0.1, 0), (0.1, -0.2, 0)
        _, ti, _, _ = dipoles(r, mi, mj, 0.008)
        h = 1e-6
        def rotation(phi):
            return (mi[0] * math.cos(phi) - mi[1] * math.sin(phi),
                    mi[0] * math.sin(phi) + mi[1] * math.cos(phi), 0)
        gradient = (dipoles(r, rotation(h), mj, 0.008)[3] -
                    dipoles(r, rotation(-h), mj, 0.008)[3]) / (2 * h)
        self.assertAlmostEqual(ti[2], -gradient, places=10)

    def test_friction_dissipates(self):
        for w in (-10, -0.1, 0, 0.1, 10):
            self.assertLessEqual(w * friction(w, 0.024, 0.01, 0.05), 0)

    def test_motor_braking_and_limits(self):
        p = Parameters()
        self.assertLess(dc_motor(0, 1, p)[0], 0)
        self.assertGreater(dc_motor(0, -1, p)[0], 0)
        for voltage in (-100, 0, 100):
            for w in (-100, 0, 100):
                torque, current, u = dc_motor(voltage, w, p)
                self.assertLessEqual(abs(torque), p.max_torque)
                self.assertLessEqual(abs(current), p.max_current)
                self.assertLessEqual(abs(u), p.max_voltage)

    def test_masses_and_units(self):
        p = Parameters()
        p.check()
        self.assertAlmostEqual(p.body_mass + p.active_rotor_mass + p.free_rotor_mass + p.wheel_mass, p.M)
        self.assertGreater(p.magnet_moment, 0)
        self.assertLess(p.magnet_radius, p.R)
        p.active_rotor_mass = p.M
        with self.assertRaises(ValueError):
            p.check()


class RingLayout(unittest.TestCase):
    """Spec 006: any number of units, 2 facing or on a regular ring."""
    side = 2 * Parameters().R + Parameters().initial_gap

    def test_triangle_and_pair_unchanged(self):
        s = self.side
        old = ((-s / 2, -s / (2 * math.sqrt(3))), (s / 2, -s / (2 * math.sqrt(3))),
               (0, s / math.sqrt(3)))
        for new, ref in zip(ring_positions(3, s), old):
            for a, b in zip(new, ref):
                self.assertAlmostEqual(a, b, delta=1e-15)
        self.assertEqual(ring_positions(2, s), ((-s / 2, 0), (s / 2, 0)))

    def test_hexagon_is_regular_and_centred(self):
        s, pos = self.side, ring_positions(6, self.side)
        self.assertEqual(len(pos), 6)
        for i in range(6):
            self.assertAlmostEqual(math.dist(pos[i], pos[(i + 1) % 6]), s, delta=1e-15)
            self.assertAlmostEqual(math.dist(pos[i], pos[(i + 2) % 6]), math.sqrt(3) * s, delta=1e-15)
        self.assertAlmostEqual(sum(x for x, _ in pos), 0, delta=1e-15)
        self.assertAlmostEqual(sum(y for _, y in pos), 0, delta=1e-15)

    def test_coupled_pairs(self):
        self.assertEqual(coupled_pairs(2), ((0, 1),))
        self.assertEqual(coupled_pairs(3), ((0, 1), (1, 2), (2, 0)))
        pairs = coupled_pairs(6)
        self.assertEqual(len(pairs), 6)
        self.assertEqual(pairs[-1], (5, 0))

    def test_check_unit_count_and_set_points(self):
        six = (3.25, -3.25, 3.25, -3.25, 3.25, -3.25)
        p = Parameters(n_units=6, target_voltages=six)
        p.check()  # target_speeds keeps 3 values: unused in voltage mode
        self.assertEqual(len(p.target_speeds), 3)
        Parameters(n_units=2, target_voltages=(0.3, 0, 0)).check()
        Parameters(n_units=26, target_voltages=(1,) * 26).check()
        for changes in ({'n_units': 1}, {'n_units': 27}, {'n_units': 6},
                        {'n_units': 6, 'target_voltages': six, 'motor_mode': 'speed'},
                        {'n_units': 6, 'motor_mode': 'torque'},
                        {'n_units': 6, 'target_voltages': six, 'ground_width': 0.1}):
            with self.subTest(**changes), self.assertRaises(ValueError):
                Parameters(**changes).check()

    def test_ring6_config_loads(self):
        path = Path(__file__).resolve().parent.parent / 'configs' / 'ring6_alternating.json'
        values = json.loads(path.read_text(encoding='utf-8'))['parameters']
        self.assertTrue(set(values) <= set(Parameters().to_dict()))
        p = Parameters(**values)
        p.check()
        self.assertEqual(p.n_units, 6)
        self.assertEqual(list(p.target_voltages), [3.25 * (-1)**i for i in range(6)])

    def test_analysis_of_a_hexagon(self):
        p = Parameters(n_units=6, startup_ramp=0)
        names = 'ABCDEF'
        rows = []
        for t in (0, 0.04):
            r = {'t_s': t}
            for n in names:
                r.update({f'{n}_body_angle_rad': 0, f'{n}_active_angle_rad': 0,
                          f'{n}_free_angle_rad': 0, f'{n}_free_rel_omega_rad_s': 0,
                          f'{n}_x_m': 0, f'{n}_y_m': 0, f'{n}_body_omega_rad_s': 0,
                          f'{n}_active_rel_omega_rad_s': 0,
                          f'{n}_active_magnet_x_m': 0, f'{n}_active_magnet_y_m': 0,
                          f'{n}_free_magnet_x_m': 0.008, f'{n}_free_magnet_y_m': 0})
            rows.append(r)
        pairs = analyze(rows, p)['pairs']
        self.assertEqual(len(pairs), 6)
        self.assertIn('F_active/A_free', pairs)
        self.assertEqual(len(analyze(rows, p)['units']), 6)


class InitialLayout(unittest.TestCase):
    """Spec 011: given unit centres, snapped to a nearby coupled ring."""
    side = 2 * Parameters().R + Parameters().initial_gap
    example = tuple(tuple(c) for c in json.loads(
        (CONFIGS / 'layout_ring6_irregular.json').read_text(encoding='utf-8'))['centres'])

    def assert_valid(self, centres, pairs):
        coupled = {frozenset(pair) for pair in pairs}
        n = len(centres)
        for i in range(n):
            for j in range(i + 1, n):
                d = math.dist(centres[i], centres[j])
                if frozenset((i, j)) in coupled:
                    self.assertAlmostEqual(d, self.side, delta=1e-9)
                else:
                    self.assertGreaterEqual(d, self.side - 1e-9)

    def test_default_is_the_regular_ring(self):
        for n in (2, 3, 6):
            p = Parameters(n_units=n, target_voltages=(1,) * n)
            p.check()
            self.assertEqual(unit_centres(p), (ring_positions(n, self.side), {"source": "regular"}))

    def test_regular_ring_given_as_centres_is_unchanged(self):
        centres, corrections = snap_centres(ring_positions(6, self.side), coupled_pairs(6), self.side, 0.1)
        self.assertLess(max(corrections), 1e-12)

    def test_noisy_irregular_ring_is_snapped(self):
        rng = random.Random(11)
        noisy = [(x + rng.uniform(-1e-3, 1e-3), y + rng.uniform(-1e-3, 1e-3)) for x, y in self.example]
        centres, corrections = snap_centres(noisy, coupled_pairs(6), self.side, 0.1)
        self.assert_valid(centres, coupled_pairs(6))
        for k in (0, 1):  # the projection keeps the centroid
            self.assertAlmostEqual(sum(c[k] for c in centres), sum(c[k] for c in noisy), delta=1e-12)
        self.assertLess(max(corrections), 3e-3)
        self.assertGreater(max(corrections), 1e-5)

    def rhombus(self, degrees):
        s, a = self.side, math.radians(degrees)
        return ((0, 0), (s, 0), (s + s * math.cos(a), s * math.sin(a)), (s * math.cos(a), s * math.sin(a)))

    def test_overlapping_non_neighbours_are_pushed_apart(self):
        # A rhombus of 4 with a 50 degree angle: its short diagonal is 0.85 side.
        rhombus = self.rhombus(50)
        self.assertLess(math.dist(rhombus[1], rhombus[3]), self.side)
        centres, corrections = snap_centres(rhombus, coupled_pairs(4), self.side, 0.1)
        self.assert_valid(centres, coupled_pairs(4))
        self.assertLess(max(corrections), 0.1 * self.side)

    def test_orientation(self):
        self.assertEqual(orientation(self.example), 'counterclockwise')
        self.assertEqual(orientation(ring_positions(6, self.side)), 'counterclockwise')
        self.assertIsNone(orientation(ring_positions(2, self.side)))
        mirrored = tuple((x, -y) for x, y in self.example)  # y not flipped from image rows
        p = Parameters(n_units=6, target_voltages=SIX, initial_centres=mirrored)
        p.check()
        self.assertEqual(unit_centres(p)[1]["orientation"], 'clockwise')

    def test_two_units_one_pair(self):
        centres, _ = snap_centres(((0, 0), (0, 1.03 * self.side)), coupled_pairs(2), self.side, 0.1)
        self.assertAlmostEqual(math.dist(*centres), self.side, delta=1e-9)
        self.assertAlmostEqual(centres[0][0], 0, delta=1e-15)  # along y, as given

    def test_refusals(self):
        pairs = coupled_pairs(6)
        swapped = (self.example[0], self.example[2], self.example[1]) + self.example[3:]
        for bad in ([(1000 * x, 1000 * y) for x, y in self.example], swapped):  # mm, wrong order
            with self.subTest(bad=bad[:2]), self.assertRaises(ValueError):
                snap_centres(bad, pairs, self.side, 0.1)
        with self.assertRaises(ValueError):  # does not converge
            noisy = [(x + 1e-3, y) if i % 2 else (x, y) for i, (x, y) in enumerate(self.example)]
            snap_centres(noisy, pairs, self.side, 0.1, sweeps=1)
        with self.assertRaises(ValueError):  # a 10 degree rhombus: B and D would move 0.41 side
            snap_centres(self.rhombus(10), coupled_pairs(4), self.side, 0.1)
        with self.assertRaises(ValueError):  # NaN reaches the projection when called directly
            snap_centres(((0, 0), (math.nan, 0)), coupled_pairs(2), self.side, 0.1)
        for centres in (self.example[:5], self.example[:5] + ((math.nan, 0),),
                        self.example[:5] + ((0, 0, 0),)):
            with self.subTest(centres=centres[-1]), self.assertRaises(ValueError):
                Parameters(n_units=6, target_voltages=SIX, initial_centres=centres).check()
        far = tuple((x + 0.95, y) for x, y in self.example)  # off the 2 m ground
        with self.assertRaises(ValueError):
            Parameters(n_units=6, target_voltages=SIX, initial_centres=far).check()
        Parameters(n_units=6, target_voltages=SIX, initial_centres=far, ground_enabled=False).check()

    def test_layout_file_and_params_file_agree(self):
        a = Parameters(target_voltages=SIX).load_layout(CONFIGS / 'layout_ring6_irregular.json')
        a.check()
        self.assertEqual(a.n_units, 6)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'params.json'
            path.write_text(json.dumps({"parameters": {"n_units": 6, "initial_centres":
                                                       [list(c) for c in self.example]}}))
            b = Parameters(target_voltages=SIX).update_from_files([path])
            b.check()
            self.assertEqual(unit_centres(a), unit_centres(b))
            with self.assertRaises(ValueError):
                Parameters().load_layout(path)  # no "centres" key
            for centres in (5, []):
                path.write_text(json.dumps({"centres": centres}))
                with self.subTest(centres=centres), self.assertRaises(ValueError):
                    Parameters().load_layout(path)
        centres, report = unit_centres(a)
        self.assertEqual(report["source"], "centres")
        self.assertLess(report["max_correction_m"], 1e-4)  # rounded to 0.1 mm
        self.assert_valid(centres, coupled_pairs(6))


class Scenes(unittest.TestCase):
    """Spec 014: one scene parameter (table, floor, suspended), placed by unit_centres."""
    side = InitialLayout.side
    example = InitialLayout.example

    def test_validation(self):
        p = Parameters()
        self.assertEqual((p.scene, p.mu_floor, p.suspended_unit), ('table', 0.30, 'auto'))
        self.assertFalse(p.vertical_plane)
        self.assertTrue(Parameters(scene='floor').vertical_plane)
        self.assertTrue(Parameters(scene='suspended').vertical_plane)
        for scene in ('floor', 'suspended'):
            Parameters(scene=scene).check()
            with self.subTest(scene=scene), self.assertRaisesRegex(ValueError, 'no-ground'):
                Parameters(scene=scene, ground_enabled=False).check()
        for changes in ({'scene': 'vertical'}, {'scene': 'Floor'},
                        {'scene': 'suspended', 'suspended_unit': 'D'},  # 3 units: A to C
                        {'suspended_unit': 'd'}, {'suspended_unit': 'AB'}, {'suspended_unit': 3},
                        {'scene': 'suspended', 'n_units': 2, 'target_voltages': (1, 1)}):
            with self.subTest(**changes), self.assertRaises(ValueError):
                Parameters(**changes).check()
        for mu in (-0.1, math.inf, math.nan):
            with self.subTest(mu=mu), self.assertRaisesRegex(ValueError, 'mu_floor'):
                Parameters(scene='floor', mu_floor=mu).check()
        Parameters(scene='floor', mu_floor=0).check()
        # The table fit check only runs on the table.
        Parameters(scene='floor', ground_width=0.01).check()
        with self.assertRaises(ValueError):
            Parameters(ground_width=0.01).check()
        self.assertFalse(Parameters(scene='floor').ground_torsion)
        self.assertFalse(Parameters(scene='suspended').ground_torsion)
        self.assertTrue(Parameters().ground_torsion)

    def test_table_centres_unchanged(self):
        for n in (2, 3, 6):
            p = Parameters(n_units=n, target_voltages=(1,) * n)
            self.assertEqual(unit_centres(p), (ring_positions(n, self.side), {"source": "regular"}))
        p = Parameters(n_units=6, target_voltages=SIX, initial_centres=self.example)
        self.assertNotIn("scene", unit_centres(p)[1])

    def test_floor_placement(self):
        R = Parameters().R
        for n, given in ((2, ()), (3, ()), (6, ()), (6, self.example)):
            p = Parameters(scene='floor', n_units=n, target_voltages=(1,) * n,
                           initial_centres=given)
            p.check()
            centres, report = unit_centres(p)
            with self.subTest(n=n, layout=bool(given)):
                self.assertAlmostEqual(min(y for _, y in centres), R, delta=1e-15)
                self.assertTrue(all(y - R >= -1e-15 for _, y in centres))  # every rim on or above
                self.assertEqual(report["scene"], 'floor')
                self.assertEqual(report["centres_m"], [list(c) for c in centres])
                flat = Parameters(n_units=n, target_voltages=(1,) * n, initial_centres=given)
                for (x, y), (x0, y0) in zip(centres, unit_centres(flat)[0]):
                    self.assertEqual(x, x0)  # a translation in y only
                    self.assertAlmostEqual(y - y0, report["floor_shift_m"], delta=1e-15)
        centres, _ = unit_centres(Parameters(scene='floor', n_units=6, target_voltages=SIX))
        self.assertAlmostEqual(centres[0][1], R, delta=1e-15)  # A and B on the floor (spec 012)
        self.assertAlmostEqual(centres[1][1], R, delta=1e-15)

    def test_suspended_placement(self):
        for n in range(3, 9):
            p = Parameters(scene='suspended', n_units=n, target_voltages=(1,) * n)
            p.check()
            centres, report = unit_centres(p)
            pinned = n // 2
            cx = sum(x for x, _ in centres) / n
            cy = sum(y for _, y in centres) / n
            with self.subTest(n=n):
                self.assertEqual(report["pinned_unit"], chr(65 + pinned))
                self.assertAlmostEqual(centres[pinned][0], cx, delta=1e-15)
                self.assertEqual(max(range(n), key=lambda i: centres[i][1]), pinned)
                self.assertGreater(centres[pinned][1], cy)
                for i, j in coupled_pairs(n):
                    self.assertAlmostEqual(math.dist(centres[i], centres[j]), self.side, delta=1e-15)
        self.assertEqual(unit_centres(Parameters(scene='suspended', n_units=6,
                                                 target_voltages=SIX))[1]["pinned_unit"], 'D')
        # A letter with the regular ring: that unit goes on top.
        p = Parameters(scene='suspended', n_units=6, target_voltages=SIX, suspended_unit='A')
        centres, report = unit_centres(p)
        self.assertEqual((report["pinned_unit"], max(range(6), key=lambda i: centres[i][1])), ('A', 0))
        # A layout is kept as given; auto pins the highest centre.
        p = Parameters(scene='suspended', n_units=6, target_voltages=SIX, initial_centres=self.example)
        p.check()
        centres, report = unit_centres(p)
        table = unit_centres(Parameters(n_units=6, target_voltages=SIX, initial_centres=self.example))[0]
        self.assertEqual(centres, table)
        self.assertEqual(report["pinned_unit"], chr(65 + max(range(6), key=lambda i: centres[i][1])))
        p.suspended_unit = 'B'
        self.assertEqual(unit_centres(p)[1]["pinned_unit"], 'B')
        # A tie of highest centres is refused: the regular hexagon given as
        # centres has its edge D-E at the top.
        flat_top = ring_positions(6, self.side)
        tie = Parameters(scene='suspended', n_units=6, target_voltages=SIX, initial_centres=flat_top)
        with self.assertRaisesRegex(ValueError, 'suspended_unit'):
            tie.check()
        tie.suspended_unit = 'D'
        tie.check()

    def test_scene_configs_load(self):
        p = Parameters().update_from_files([CONFIGS / 'ring6_floor.json'])
        p.check()
        self.assertEqual((p.scene, p.n_units, p.mu_floor), ('floor', 6, 0.3))
        self.assertEqual(list(p.target_voltages), [1.7, 1.7, 0, 0, 0, 0])
        self.assertEqual(p.ground_model, 'equivalent_disc')  # untouched, table only
        p = Parameters().update_from_files([CONFIGS / 'ring6_suspended.json'])
        p.check()
        self.assertEqual((p.scene, p.n_units, p.suspended_unit), ('suspended', 6, 'auto'))
        self.assertEqual(list(p.target_voltages), [1.7 * (-1)**i for i in range(6)])
        self.assertEqual(unit_centres(p)[1]["pinned_unit"], 'D')


class VoltageSchedule(unittest.TestCase):
    """Spec 015: target voltages that change during a run."""

    SCHEDULE = ((0, (1, 2, 3)), (0.5, (-1, -2, -3)), (1.0, (0, 0, 0)))

    def test_targets_at_time(self):
        p = Parameters(dt=1e-3, voltage_schedule=self.SCHEDULE)
        for t, expected in ((0.0, (1, 2, 3)), (0.4, (1, 2, 3)), (0.4994, (1, 2, 3)),
                            (0.4996, (-1, -2, -3)),  # within dt/2 of the switch: the new entry
                            (0.5, (-1, -2, -3)), (0.9, (-1, -2, -3)), (1.0, (0, 0, 0)),
                            (50.0, (0, 0, 0))):  # the last entry holds to the end
            with self.subTest(t=t):
                self.assertEqual(tuple(target_voltages_at(t, p)), expected)

    def test_no_schedule_gives_target_voltages(self):
        p = Parameters(target_voltages=(1.5, -1.5, 0.5))
        for t in (0.0, 1.0, 100.0):
            self.assertEqual(target_voltages_at(t, p), (1.5, -1.5, 0.5))

    def test_validation(self):
        good = [[0, [1, 2, 3]], [0.5, [0, 0, 0]]]
        Parameters(voltage_schedule=good).check()
        Parameters(voltage_schedule=good, motor_mode='oscillator').check()
        for changes, message in (
                ({'voltage_schedule': [[0.1, [1, 2, 3]]]}, 'first entry'),
                ({'voltage_schedule': [[0, [1, 2, 3]], [0, [1, 2, 3]]]}, 'increasing'),
                ({'voltage_schedule': [[0, [1, 2, 3]], [0.5, [1, 2, 3]], [0.2, [1, 2, 3]]]},
                 'increasing'),
                ({'voltage_schedule': [[0, [1, 2, 3]], [math.inf, [1, 2, 3]]]}, 'finite'),
                ({'voltage_schedule': [[0, [1, 2]]]}, '3 finite voltages'),
                ({'voltage_schedule': [[0, [1, 2, math.nan]]]}, '3 finite voltages'),
                ({'voltage_schedule': [[0, [1, 2, True]]]}, '3 finite voltages'),
                ({'voltage_schedule': [[0, 1]]}, 'expected'),
                ({'voltage_schedule': 5}, 'a list of'),
                ({'voltage_schedule': good, 'motor_mode': 'speed'}, 'voltage or oscillator'),
                ({'voltage_schedule': good, 'motor_mode': 'torque'}, 'voltage or oscillator')):
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, message):
                    Parameters(**changes).check()

    def test_schedule_replaces_the_target_count_check(self):
        # 6 units with a schedule: target_voltages (3 default values) is not used.
        p = Parameters(n_units=6, voltage_schedule=[[0, [1] * 6]])
        p.check()

    def test_rolling_config(self):
        p = Parameters()
        p.update_from_files([CONFIGS / 'ring6_floor_rolling.json'])
        p.check()
        self.assertEqual((p.scene, p.n_units, len(p.voltage_schedule)), ('floor', 6, 6))
        self.assertEqual([s for s, _ in p.voltage_schedule],
                         [0.0, 0.85, 1.90, 2.95, 4.00, 5.05])


class Oscillator(unittest.TestCase):
    """Spec 007: paper eq. 2 controller, sign memory, oscillation summary."""

    def test_motor_constants_match_the_paper(self):
        p = Parameters()
        self.assertAlmostEqual(p.k / 0.229, 1, delta=0.01)       # fig. 8 caption
        self.assertAlmostEqual(p.eta0 / 0.231, 1, delta=0.01)
        self.assertAlmostEqual(p.active_friction_torque / p.k, 0.105, delta=0.001)  # u*

    def test_gear_efficiency_keeps_eq3_damping(self):
        # Review of spec 007: the net damping must stay (1 + alpha) * eta0 for any eta_g.
        for eta_g in (1.0, 0.8):
            p = Parameters(gear_efficiency=eta_g, damping_parameter=-0.9, feedback_gain=0)
            w = 2.0
            torque, _, _ = dc_motor(oscillator_voltage(0, w, 1, 0, p), w, p)
            self.assertAlmostEqual(torque, -(1 - 0.9) * p.eta0 * w, places=12)

    def test_voltage_law(self):
        p = Parameters(feedback_gain=1.0, damping_parameter=-0.9)
        k, eta0 = p.k, p.eta0
        self.assertEqual(oscillator_voltage(0, 0, 1, 3.25, p), 3.25)
        self.assertEqual(oscillator_voltage(0, 0, -1, 3.25, p), -3.25)
        # theta = 0.1 rad, theta_dot = 2 rad/s, sign +1, |u| = 1 V
        expected = 1 - (-0.9 * eta0 * 2 + 1.0 * 0.1) / k
        self.assertAlmostEqual(oscillator_voltage(0.1, 2, 1, 1, p), expected, places=12)
        self.assertAlmostEqual(expected, 1 + (0.9 * 0.22998 * 2 - 0.1) / 0.22898, places=3)
        # G = alpha = 0: eq. 7, u_i = |u| sgn(theta_dot)
        p0 = Parameters(feedback_gain=0, damping_parameter=0)
        for theta, w, sign in ((5, 3, 1), (-2, -0.5, -1), (0.3, 0, 1)):
            self.assertEqual(oscillator_voltage(theta, w, sign, 3.25, p0), 3.25 * sign)

    def test_sign_memory(self):
        eps = 1e-3
        self.assertEqual(update_sign(1, 0.0, eps), 1)
        self.assertEqual(update_sign(-1, 0.0, eps), -1)
        self.assertEqual(update_sign(1, -0.5 * eps, eps), 1)
        self.assertEqual(update_sign(1, -2 * eps, eps), -1)
        self.assertEqual(update_sign(-1, 2 * eps, eps), 1)
        self.assertEqual(update_sign(0, 0.0, eps), 0)

    def test_checks(self):
        Parameters(motor_mode='oscillator').check()
        for changes in ({'damping_parameter': -1.1}, {'feedback_gain': -1},
                        {'armature_inertia': -1e-7}, {'sign_threshold': -1},
                        {'damping_parameter': float('nan')}, {'motor_mode': 'sine'}):
            with self.subTest(**changes), self.assertRaises(ValueError):
                Parameters(**changes).check()
        Parameters(damping_parameter=-1, armature_inertia=0).check()

    def test_ground_torsion_limit_and_solver(self):
        # Spec 008: limit mu M g 2R/3; the clutch needs PSOR, APGD only without it.
        p = Parameters()
        self.assertAlmostEqual(p.ground_torsion_limit, 0.1 * 0.098 * 9.81 * 2 / 3 * p.R)
        with self.assertRaises(ValueError):
            Parameters(solver='APGD').check()
        Parameters(solver='APGD', ground_model='bullet').check()
        Parameters(solver='APGD', ground_enabled=False).check()

    def test_ring6_oscillating_config_loads(self):
        path = Path(__file__).resolve().parent.parent / 'configs' / 'ring6_oscillating.json'
        values = json.loads(path.read_text(encoding='utf-8'))['parameters']
        self.assertTrue(set(values) <= set(Parameters().to_dict()))
        p = Parameters(**values)
        p.check()
        self.assertEqual(p.motor_mode, 'oscillator')
        self.assertEqual(list(p.target_voltages), [3.25 * (-1)**i for i in range(6)])

    def test_paper_dimensions_and_prototype_config(self):
        # Spec 009: the defaults are the paper's unit; the prototype config gives
        # back every default that spec changed.
        p = Parameters()
        p.check()
        self.assertEqual((p.R, p.H, p.M), (0.024, 0.062, 0.098))
        self.assertEqual((p.magnet_outer_diameter, p.magnet_inner_diameter, p.magnet_thickness),
                         (0.012, 0.003, 0.0155))
        self.assertAlmostEqual(p.magnet_radius, 0.018)
        self.assertGreater(p.free_rotor_inertia - p.free_rotor_mass * p.free_rotor_eccentricity**2, 0)
        path = Path(__file__).resolve().parent.parent / 'configs' / 'prototype_hugo.json'
        values = json.loads(path.read_text(encoding='utf-8'))['parameters']
        old = Parameters(**values)
        old.check()
        self.assertEqual((old.R, old.H), (0.035, 0.05))
        self.assertEqual((old.magnet_outer_diameter, old.magnet_inner_diameter, old.magnet_thickness),
                         (0.008, 0.0, 0.01))
        self.assertEqual((old.wheel_mass, old.free_rotor_mass, old.free_rotor_eccentricity),
                         (0.008, 0.01, 0.004))
        self.assertEqual(old.free_rotor_inertia, 0.010 * 0.020**2)  # bit for bit
        self.assertAlmostEqual(old.magnet_radius, 0.031)
        # Repeated --params: prototype dimensions, then a scenario on top.
        root = Path(__file__).resolve().parent.parent / 'configs'
        both = Parameters().update_from_files([root / 'prototype_hugo.json',
                                               root / 'ring6_oscillating.json'])
        both.check()
        self.assertEqual((both.R, both.n_units, both.motor_mode), (0.035, 6, 'oscillator'))
        with self.assertRaises(ValueError):
            Parameters().update_from_files([path, Path(__file__)])  # not JSON


    def test_oscillation_summary_on_synthetic_signals(self):
        # Six rotors oscillating in antiphase at 1.25 Hz, amplitude 0.4 rad, 200 Hz samples.
        p = Parameters(n_units=6, motor_mode='oscillator', startup_ramp=0.5,
                       target_voltages=(1, -1) * 3)
        names, f, a = 'ABCDEF', 1.25, 0.4
        rows = []
        for k in range(int(8.5 * 200) + 1):
            t = k / 200
            r = {'t_s': t}
            for i, n in enumerate(names):
                phase = math.pi * i + 2 * math.pi * f * t
                r[f'{n}_active_rel_angle_rad'] = a * math.sin(phase)
                r[f'{n}_bias_sign'] = 1 if math.cos(phase) >= 0 else -1
            rows.append(r)
        result = oscillation(rows, p)
        for n in names:
            unit = result['units'][n]
            self.assertAlmostEqual(unit['frequency_hz'], f, delta=0.13)  # FFT bin 1/8 Hz
            self.assertAlmostEqual(unit['amplitude_rad'], a, delta=1e-3)
            self.assertAlmostEqual(unit['s_max_rad'], a, delta=0.02)
            self.assertAlmostEqual(unit['mean_angle_rad'], 0, delta=0.01)
            # A pure oscillation over N cycles only leaves a trend of order a / N.
            self.assertLess(abs(unit['angle_trend_rad']), 0.2 * a)
        # A rotor that leaves its notch: theta drifts by 2 pi over the window.
        for r in rows:
            r['A_active_rel_angle_rad'] += 2 * math.pi * max(0, r['t_s'] - 0.5) / 8
        self.assertAlmostEqual(oscillation(rows, p)['units']['A']['angle_trend_rad'],
                               2 * math.pi, delta=0.2 * a)
        for r in rows:
            r['A_active_rel_angle_rad'] -= 2 * math.pi * max(0, r['t_s'] - 0.5) / 8
        self.assertAlmostEqual(result['mean_s_max_rad'], a, delta=0.02)
        self.assertEqual(len(result['pairs']), 6)
        for pair in result['pairs'].values():
            self.assertGreater(pair['antiphase_fraction'], 0.99)
        # In phase: no antiphase.
        for r in rows:
            for n in names:
                r[f'{n}_bias_sign'] = 1
        self.assertEqual(oscillation(rows, p)['pairs']['AB']['antiphase_fraction'], 0)


if __name__ == "__main__":
    unittest.main()
