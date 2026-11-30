"""PyChrono dynamics checks: motor reaction and no drift.

Run in conda chrono, from the repo root:
    PYTHONPATH=src python tests/test_dynamics.py   (or make validate)
"""
from pathlib import Path
import argparse
import math
import tempfile
import unittest

from granulobot import REPO_ROOT
from granulobot.chrono_env import omega
from granulobot.model.motor import apply_motor
from granulobot.model.perturbation import apply_pulse
from granulobot.parameters import Parameters
from granulobot.simulation.loop import simulate
from granulobot.simulation.world import create_system


class Dynamics(unittest.TestCase):
    def test_external_pulse_transfers_its_impulse_only_to_selected_unit(self):
        p = Parameters(n_units=2, ground_enabled=False, gravity=0, motors_enabled=False,
                       magnetism_enabled=False, internal_friction_enabled=False,
                       initial_gap=0.05, pulse_unit=1, pulse_start=0.00123,
                       pulse_duration=0.00234, pulse_force=(1, 0.5), dt=1e-4, duration=0.005)
        p.check()
        sys, units, refs = create_system(p)
        for k in range(50):
            for u in units:
                u.clear_forces()
            apply_pulse(units, sys.GetChTime(), p)
            sys.DoStepDynamics(p.dt)
        for i, u in enumerate(units):
            for axis in ('x', 'y'):
                momentum = sum(b.GetMass()*getattr(b.GetPosDt(), axis) for b in u.dynamic_bodies())
                force = p.pulse_force[0 if axis == 'x' else 1] if i == 1 else 0
                self.assertAlmostEqual(momentum, 2*force*p.pulse_duration/math.pi, delta=1e-9)

    def test_pulse_loop_outputs_and_overwrite_guard(self):
        p = Parameters(n_units=6, target_voltages=(3.25, -3.25)*3, dt=1e-4,
                       duration=0.005, pulse_start=0.001, pulse_duration=0.002,
                       pulse_force=(0.01, 0.02))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'pulse'
            rows, summary = simulate(p, path, gif=True, verbose=False)
            self.assertTrue(path.with_suffix('.gif').exists())
            with self.assertRaises(FileExistsError):
                simulate(p, path, gif=False, verbose=False)
            # A baseline must not overwrite the disturbed run either.
            p.pulse_force = (0, 0)
            with self.assertRaises(FileExistsError):
                simulate(p, path, gif=False, verbose=False)
            p.pulse_force = (0.01, 0.02)
        expected = 2*p.pulse_duration/math.pi
        for value, force in zip(summary['external_pulse']['applied_impulse_Ns'], p.pulse_force):
            self.assertAlmostEqual(value, expected*force, delta=1e-12)
        self.assertEqual(len(summary['integration_step_attachment']['pairs']), 6)
        self.assertEqual(summary['integration_step_attachment']['time_resolution_s'], p.dt)
        self.assertIn('shape_rms_error_m', rows[0])
        self.assertEqual(rows[0]['pulse_Fx_N'], 0)
        self.assertEqual(rows[-1]['pulse_Fx_N'], 0)

    def test_rectangular_start_magnets_and_short_run(self):
        p = Parameters(n_units=6, initial_layout='rectangle',
                       target_voltages=(3.25, -3.25)*3, duration=0.003, dt=1e-4)
        p.check()
        sys, units, refs = create_system(p)
        for i, u in enumerate(units):
            for active, neighbour in ((True, (i+1) % 6), (False, (i-1) % 6)):
                point = u.magnet(active, p)[2]
                centre = u.body.GetPos()
                other = units[neighbour].body.GetPos()
                dx, dy = other.x-centre.x, other.y-centre.y
                mx, my = point[0]-centre.x, point[1]-centre.y
                self.assertAlmostEqual(dx*my-dy*mx, 0, delta=1e-12)
                self.assertGreater(dx*mx+dy*my, 0)
            a = u.magnet(True, p)[2]
            b = units[(i+1) % 6].magnet(False, p)[2]
            self.assertAlmostEqual(math.dist(a, b), p.magnet_outer_diameter+p.initial_gap)
            self.assertAlmostEqual(u.body.GetPosDt().Length(), 0)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp)/'rectangle', gif=False, verbose=False)
        self.assertEqual(len(summary['attachment']['pairs']), 6)
        self.assertLess(max(summary['max_overlap_m'].values()), 0.001*p.R)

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
        self.assertGreater(omega(u.active), 0)
        self.assertLess(omega(u.body), 0)
        px = py = lz = 0.0
        for u in units:
            for b in u.dynamic_bodies():
                pos, vel, m = b.GetPos(), b.GetPosDt(), b.GetMass()
                px += m * vel.x
                py += m * vel.y
                lz += b.GetInertiaXX().z * omega(b) + m * (pos.x * vel.y - pos.y * vel.x)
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
        from granulobot.chrono_env import chrono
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

    def test_hexagon_alternating_short_run(self):
        p = Parameters(n_units=6, target_voltages=(3.25, -3.25, 3.25, -3.25, 3.25, -3.25),
                       duration=0.003, startup_ramp=0)
        with tempfile.TemporaryDirectory() as tmp:
            rows, summary = simulate(p, Path(tmp) / 'ring6', gif=False, verbose=False)
        self.assertEqual(len(summary['attachment']['pairs']), 6)
        self.assertLess(max(summary['max_overlap_m'].values()), 0.001 * p.R)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--animation", action="store_true", help="make the final animation after the tests")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Dynamics)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    if args.animation:
        simulate(Parameters(), REPO_ROOT / "runs" / "validation_animation")
