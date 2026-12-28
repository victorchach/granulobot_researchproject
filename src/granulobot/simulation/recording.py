"""Measurements of a run (CSV rows at 200 Hz) and writing of the CSV/JSON outputs."""
import csv
import json
import math

from granulobot.chrono_env import angle, omega, xyz
from granulobot.model.unit import unit_names, unit_pairs
from granulobot.simulation.layout import unit_centres


def centre_x(units):
    """Mass-weighted x position and velocity of the ring, eccentric rotors included (spec 012)."""
    bodies = [b for u in units for b in u.dynamic_bodies()]
    mass = sum(b.GetMass() for b in bodies)
    return (sum(b.GetMass() * b.GetPos().x for b in bodies) / mass,
            sum(b.GetMass() * b.GetPosDt().x for b in bodies) / mass)


def pin_reaction(units):
    """Force (x, y) of the pin on the pinned shell, world frame (suspended scene, spec 014).

    GetReaction1 is the force of the guide on its first body (the shell),
    expressed in the guide's frame on that body, which turns with the shell.
    """
    guide = next(u.guide for u in units if u.pinned)
    force = guide.GetFrame1Abs().TransformDirectionLocalToParent(guide.GetReaction1().force)
    return force.x, force.y


def measure(t, sys, units, p, floor=None):
    """One CSV row at time t; `floor` is the floor body of the floor scene (spec 014)."""
    sys.GetContactContainer().ComputeContactForces()
    row = {"t_s": t, "n_contacts_incl_ground": sys.GetNumContacts()}
    if p.scene == 'floor':
        row['com_x_m'], row['com_vx_m_s'] = centre_x(units)
        # The fixed floor sees only rim contacts: minus its contact force is
        # the reaction of the floor on the ring.
        force = floor.GetContactForce()
        row.update(floor_Fx_N=-force.x, floor_Fy_N=-force.y,
                   floor_clearance_m=min(b.GetPos().y - p.R for u in units
                                         for b in (u.body, u.wheel) if b is not None))
    elif p.scene == 'suspended':
        row['pin_Fx_N'], row['pin_Fy_N'] = pin_reaction(units)
    for name, u in zip(unit_names(units), units):
        pos, vel = u.body.GetPos(), u.body.GetPosDt()
        row.update({f"{name}_x_m": pos.x, f"{name}_y_m": pos.y, f"{name}_z_m": pos.z,
                    f"{name}_body_angle_rad": angle(u.body),
                    f"{name}_active_angle_rad": angle(u.active), f"{name}_free_angle_rad": angle(u.free),
                    f"{name}_body_omega_rad_s": omega(u.body),
                    f"{name}_active_rel_omega_rad_s": omega(u.active) - omega(u.body),
                    f"{name}_active_rel_angle_rad": u.theta,
                    f"{name}_bias_sign": u.bias_sign,
                    f"{name}_free_rel_omega_rad_s": omega(u.free) - omega(u.body),
                    f"{name}_speed_m_s": math.hypot(vel.x, vel.y),
                    f"{name}_voltage_V": u.voltage, f"{name}_current_A": u.current,
                    f"{name}_motor_torque_Nm": u.motor_torque,
                    f"{name}_transmitted_torque_Nm": u.transmitted_torque})
        parts = [('body', u.body), ('active', u.active), ('free', u.free)]
        if u.wheel is not None:
            parts.append(('wheel', u.wheel))
        for part, b in parts:
            if p.scene == 'floor' and part in ('body', 'wheel'):
                # Slip speed at the rim's lowest point (meaningful while in contact).
                row[f'{name}_{part}_bottom_vx_m_s'] = b.GetPosDt().x + p.R * omega(b)
            force, torque = b.GetContactForce(), b.GetContactTorque()
            for axis, val in zip('xyz', xyz(force)):
                row[f'{name}_contact_{part}_F{axis}_N'] = val
            row[f'{name}_contact_{part}_torque_z_Nm'] = torque.z
        if u.wheel is not None:
            row[f'{name}_wheel_omega_rad_s'] = omega(u.wheel)
            row[f'{name}_wheel_angle_rad'] = angle(u.wheel)
    for i, j in unit_pairs(units):
        a, b = units[i].body.GetPos(), units[j].body.GetPos()
        row[f"{unit_names(units)[i]}{unit_names(units)[j]}_distance_m"] = math.hypot(b.x - a.x, b.y - a.y)
    if not all(math.isfinite(v) for v in row.values()):
        raise RuntimeError("Non-finite state: check the parameters and reduce dt")
    return row


def assumptions(p):
    return {
        "geometry": {
            "radius_m": p.R, "height_m": p.H,
            "second_free_wheel": p.outer_free_wheel,
            "estimated_rim_thickness_m": p.wheel_thickness,
            "motorised_wheel_at_bottom_assumed": p.motorised_wheel_at_bottom,
            "view": {"table": "Motorised part only; vertical axes, tipping blocked",
                     "floor": "Face-on vertical plane, gravity along -y (y up), z fixed, "
                              "tipping blocked; free ring on a level floor at y = 0",
                     "suspended": "Face-on vertical plane, gravity along -y (y up), z fixed, "
                                  "tipping blocked; ring held by one pinned unit"}[p.scene],
        },
        "prototype": "The total mass and the motor parameters from the paper are not yet measured on this prototype",
        "projection_plane": "Centres of mass and side contacts in a common plane; XY forces and Z torques kept, tipping moments dropped; shape heights kept for the Bullet ground",
        "motor": ("Quasi-static electrics, motor inductance omitted; "
                  + (f"armature inertia J_m = {p.armature_inertia:g} kg.m² geared by beta "
                     f"(beta² J_m = {p.gear_ratio**2 * p.armature_inertia:.4g} kg.m² on the rotor-body angle)"
                     if p.armature_inertia > 0 else "armature (reflected) inertia omitted")),
        "contact": {
            "table": "Side NSC contact with a small estimated plastic/metal compliance to regularise flush contacts; zero = rigid reference. Equivalent disc support (normal, Coulomb translation, and an exact Coulomb torsion limit mu*M*g*2R/3 on a 1D clutch, spec 008) or Bullet; translation/torsion limits separate, to calibrate in combined motion",
            "floor": (f"Side NSC contacts as on the table; NSC contacts of each rim (shell and outer "
                      f"wheel) with a level floor at y = 0, mu_floor = {p.mu_floor:g}, composite "
                      "compliance compliance_shells; no table, no torsion clutch, no anchor"),
            "suspended": "Side NSC contacts as on the table; no table, no floor, no torsion clutch",
        }[p.scene],
        "magnets": (f"Outer diameter {p.magnet_outer_diameter * 1e3:g} mm, inner diameter "
                    f"{p.magnet_inner_diameter * 1e3:g} mm, length {p.magnet_thickness * 1e3:g} mm, "
                    f"recess {p.magnet_recess * 1e3:g} mm, remanence {p.remanence:g} T; axial poles; "
                    "uniformly magnetised cylinders by face quadrature, or dipoles for comparison; "
                    "coplanar magnetic centres in the finite model"),
        "friction": "Smoothed internal friction; no exact static threshold; real support to be specified",
        **({"controller": f"Paper eq. 2, G = {p.feedback_gain:g} N.m/rad, alpha = {p.damping_parameter:g}, "
                          f"sgn(theta_dot) with memory (sign_threshold = {p.sign_threshold:g} rad/s)"}
           if p.motor_mode == "oscillator" else {}),
        "ideal_link": p.ideal_link,
        **({"suspension": {"pinned_unit": unit_centres(p)[1]["pinned_unit"],
                           "constraint": "Ideal pin at the shell centre (x, y locked); rotation "
                                         "about z free, internal joints and motor unchanged",
                           "gravity_m_s2": [0, -p.gravity, 0]}}
           if p.scene == 'suspended' else {}),
        "validation": "Compare several dt and calibrate the forces before any quantitative comparison",
        "sources": ["references/scirobotics.adh4130.txt, prototype and fig. 8",
                    "https://api.projectchrono.org/motors.html",
                    "https://api.projectchrono.org/10.0.0/tutorial_demo_friction.html"],
    }


def write_outputs(rows, p, summary, output):
    """Write <output>.csv (one row per measurement) and <output>.json (parameters, assumptions, summary)."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.with_suffix(".csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    output.with_suffix(".json").write_text(json.dumps({"parameters": p.to_dict(),
                                                       "assumptions": assumptions(p), "summary": summary},
                                                      indent=2, ensure_ascii=False), encoding="utf-8")
