"""Prescribed planar force pulse, without an impactor or permanent links."""
import math


def pulse_force(t, p):
    """Instantaneous half-sine force in world coordinates (N)."""
    phase = (t - p.pulse_start) / p.pulse_duration
    scale = math.sin(math.pi * phase) if 0 < phase < 1 else 0.0
    return tuple(scale * f for f in p.pulse_force)


def pulse_impulse(t, dt, p):
    """Integrate the prescribed force over one step, including partial overlap."""
    a = max(0.0, t - p.pulse_start)
    b = min(p.pulse_duration, t + dt - p.pulse_start)
    if b <= a:
        return (0.0, 0.0)
    # cos(a)-cos(b), factored to avoid cancellation for small time steps.
    scale = (2 * p.pulse_duration / math.pi
             * math.sin(math.pi * (a + b) / (2 * p.pulse_duration))
             * math.sin(math.pi * (b - a) / (2 * p.pulse_duration)))
    return tuple(scale * f for f in p.pulse_force)


def apply_pulse(units, t, p):
    """Apply the step-average force at the shell COM; return its impulse."""
    impulse = pulse_impulse(t, p.dt, p)
    if any(impulse):
        from granulobot.chrono_env import vect
        u = units[p.pulse_unit]
        u.body.AccumulateForce(u.idx_body, vect((impulse[0]/p.dt, impulse[1]/p.dt, 0)),
                               u.body.GetPos(), False)
    return impulse
