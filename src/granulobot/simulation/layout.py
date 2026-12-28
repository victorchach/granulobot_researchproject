"""Layout of the units: positions on the support and coupled pairs (no PyChrono).

2 units: one facing pair, active A -> free B.
N >= 3: a closed ring on a regular N-gon, active magnet of unit i facing the
free magnet of unit i+1, and the last unit coupled back to A.
Spec 011: given centres (p.initial_centres) replace the regular layout,
snapped to a nearby coupled ring (unit_centres).
Spec 014: unit_centres also places the ring for the scene (on the floor, or
with the pinned unit on top).
"""
import math

MAX_UNITS = 26  # names A..Z; see specs/IDEES.md to go further


def ring_radius(n, side):
    """Circumradius of the regular n-gon with this side (n >= 3)."""
    return side / (2 * math.sin(math.pi / n))


def ring_positions(n, side):
    """Unit centres (x, y), counterclockwise from A; neighbours are `side` apart.

    For n = 3 this is the original triangle: A bottom left, B bottom right,
    C on top.
    """
    if n == 2:
        return ((-side / 2, 0), (side / 2, 0))
    r = ring_radius(n, side)
    angles = (-math.pi / 2 - math.pi / n + 2 * math.pi * i / n for i in range(n))
    return tuple((r * math.cos(a), r * math.sin(a)) for a in angles)


def coupled_pairs(n):
    """(active unit, free unit) index pairs whose magnets face each other."""
    return ((0, 1),) if n == 2 else tuple((i, (i + 1) % n) for i in range(n))


def snap_centres(centres, pairs, side, tolerance, sweeps=500, accuracy=1e-9):
    """A nearby valid layout for the given centres (spec 011).

    Every coupled pair ends at distance `side`, and no other pair closer than
    `side`. Each projection step moves the two units of one pair
    symmetrically along the line between them, so the centroid does not
    move. Raises ValueError when a coupled pair is off by more than
    `tolerance * side` (wrong units, scale or order), when the projection
    does not converge, or when a unit has to move by more than
    `tolerance * side` (large overlaps between non-neighbours). Returns the
    centres and each unit's correction (m).
    """
    given = [(float(x), float(y)) for x, y in centres]
    pts = [list(c) for c in given]
    n = len(pts)
    for i, j in pairs:
        d = math.dist(pts[i], pts[j])
        if abs(d - side) > tolerance * side:
            raise ValueError(f"Units {chr(65 + i)} and {chr(65 + j)} are {d:.6g} m apart, "
                             f"expected {side:.6g} m within {tolerance:.0%}: check the units "
                             "(metres), the scale and the order of the centres")
    coupled = {frozenset(pair) for pair in pairs}
    others = [(i, j) for i in range(n) for j in range(i + 1, n) if frozenset((i, j)) not in coupled]

    def errors():
        out = [abs(math.dist(pts[i], pts[j]) - side) for i, j in pairs]
        out += [side - math.dist(pts[i], pts[j]) for i, j in others]
        return max(out, default=0.0)

    for _ in range(sweeps):
        if errors() <= accuracy:
            break
        for (i, j), equality in [(pair, True) for pair in pairs] + [(pair, False) for pair in others]:
            d = math.dist(pts[i], pts[j])
            if d == 0:
                raise ValueError(f"Units {chr(65 + i)} and {chr(65 + j)} share the same centre")
            if not equality and d >= side:
                continue
            shift = (d - side) / 2 / d
            dx, dy = (pts[j][0] - pts[i][0]) * shift, (pts[j][1] - pts[i][1]) * shift
            pts[i][0] += dx
            pts[i][1] += dy
            pts[j][0] -= dx
            pts[j][1] -= dy
    else:
        if not errors() <= accuracy:  # also catches NaN
            raise ValueError(f"The layout projection did not converge in {sweeps} sweeps: "
                             "units overlap or the shape cannot close")
    corrections = tuple(math.dist(p, g) for p, g in zip(pts, given))
    for i, c in enumerate(corrections):
        if not c <= tolerance * side:
            raise ValueError(f"Unit {chr(65 + i)} would move by {c:.6g} m (more than "
                             f"{tolerance:.0%} of {side:.6g} m) to clear overlapping units: "
                             "check the centres and their order")
    return tuple(tuple(p) for p in pts), corrections


def orientation(centres):
    """'counterclockwise' or 'clockwise' for a ring of 3 or more centres (signed area), else None."""
    if len(centres) < 3:
        return None
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(centres, centres[1:] + centres[:1]))
    return 'counterclockwise' if area > 0 else 'clockwise'


HIGHEST_TIE = 1e-6  # m: two given centres this close in height are a tie for the top


def pinned_index(p, centres):
    """Index of the pinned unit of the suspended scene (spec 014), None in other scenes.

    A letter in p.suspended_unit names it. 'auto' gives unit N // 2 for the
    regular ring (D for 6, as in spec 010) and the highest of the given
    centres for a layout; a tie within HIGHEST_TIE is refused.
    """
    if p.scene != 'suspended':
        return None
    if p.suspended_unit != 'auto':
        return ord(p.suspended_unit) - 65
    if not p.initial_centres:
        return p.n_units // 2
    order = sorted(range(len(centres)), key=lambda i: centres[i][1], reverse=True)
    if centres[order[0]][1] - centres[order[1]][1] <= HIGHEST_TIE:
        raise ValueError(f"Units {chr(65 + order[0])} and {chr(65 + order[1])} are both the "
                         "highest of the given centres: name the pinned unit with "
                         "suspended_unit (a letter)")
    return order[0]


def unit_centres(p):
    """Unit centres for parameters p, and a report for the run summary.

    Without p.initial_centres: the regular ring (ring_positions). With them:
    the given centres, snapped by snap_centres. Then, per scene (spec 014):
    'table' keeps them; 'floor' translates them in y so that the lowest
    centre is at y = R (its rim on the floor y = 0); 'suspended' rotates the
    regular ring about its centroid so that the pinned unit is straight above
    it (a given layout is kept as given). The report gives the centres the
    run really starts from.
    """
    side = 2 * p.R + p.initial_gap
    if not p.initial_centres:
        centres, report = ring_positions(p.n_units, side), {"source": "regular"}
    else:
        centres, corrections = snap_centres(p.initial_centres, coupled_pairs(p.n_units),
                                            side, p.layout_tolerance)
        report = {"source": "centres",
                  "centres_m": [list(c) for c in centres],
                  "orientation": orientation(centres),
                  "corrections_m": {chr(65 + i): c for i, c in enumerate(corrections)},
                  "max_correction_m": max(corrections)}
    if p.scene == 'table':
        return centres, report
    report["scene"] = p.scene
    if p.scene == 'floor':
        lowest = min(y for _, y in centres)
        centres = tuple((x, y - lowest + p.R) for x, y in centres)  # as spec 012
        report["floor_shift_m"] = p.R - lowest
    else:
        pinned = pinned_index(p, centres)
        if not p.initial_centres:
            cx = sum(x for x, _ in centres) / len(centres)
            cy = sum(y for _, y in centres) / len(centres)
            x, y = centres[pinned]
            turn = math.pi / 2 - math.atan2(y - cy, x - cx)
            c, s = math.cos(turn), math.sin(turn)
            centres = tuple((cx + c * (x - cx) - s * (y - cy), cy + s * (x - cx) + c * (y - cy))
                            for x, y in centres)
            report["rotation_rad"] = turn
        report["pinned_unit"] = chr(65 + pinned)
    report["centres_m"] = [list(c) for c in centres]
    return centres, report
