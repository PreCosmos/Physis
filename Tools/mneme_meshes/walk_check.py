"""Walkability by numbers (Tools/mneme/README.md): run with plain python3. Asserts on the height grid land.py makes."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa
import numpy as np
import land
import physis_mneme_plan as plan

G = land.grid()
H = G['H'].astype(float)
C = plan.CELL


def at(x, y):
    i, j = (x + plan.HALF_X) / C, (y + plan.HALF_Y) / C
    assert abs(i - round(i)) < 1e-6 and abs(j - round(j)) < 1e-6, (x, y)
    return float(H[int(round(i)), int(round(j))])


def steepest(points, step=.5):
    """The steepest slope (degrees) along a polyline, sampled every `step` m, and the heights' range."""
    worst, zs = 0.0, []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = max(2, int(math.hypot(bx - ax, by - ay) / step))
        prev = None
        for k in range(n + 1):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            z = float(land.height_at(x, y))
            zs.append(z)
            if prev is not None:
                worst = max(worst, math.degrees(math.atan2(abs(z - prev), math.hypot(bx - ax, by - ay) / n)))
            prev = z
    return worst, min(zs), max(zs)


def main():
    out = []
    paths = {name: points for name, _k, _h, points in plan.PATHS}
    # (a) the road from the Fall to the Rift, and from the Rift to the Breach: gentle all the way
    for name in ('Survey Road 0', 'Survey Road 1'):
        worst, lo, hi = steepest(paths[name])
        out.append('%s: steepest %.1f deg, z %.2f to %.2f' % (name, worst, lo, hi))
        assert worst <= 12.0, (name, worst)
    for name, points in paths.items():
        worst, lo, hi = steepest(points)
        assert worst <= 20.0, (name, worst)
    out.append('every path: at most 20 deg')
    # (b) the Rift: lips on grid lines at the plain's height, sheer, RIFT_DEPTH deep; the pier; the ramp out
    floor = plan.PLAIN_LOW - plan.RIFT_DEPTH
    for y in (-8.0, -4.0, 0.0, 4.0, 8.0, 100.0, -100.0):
        assert abs(at(plan.RIFT_S, y) - plan.PLAIN_LOW) < 1e-4 and abs(at(plan.RIFT_N, y) - plan.PLAIN_LOW) < 1e-4, ('rift lips', y)
    for y in (-4.0, -2.0, 0.0, 2.0, 4.0):
        for x in np.arange(plan.PIER[0], plan.PIER[1] + 1e-6, C):
            assert abs(at(float(x), y) - plan.PLAIN_LOW) < 1e-4, ('pier top', x, y, at(float(x), y))
        for x in list(np.arange(plan.RIFT_S + C, plan.PIER[0] - 1e-6, C)) + list(np.arange(plan.PIER[1] + C, plan.RIFT_N - 1e-6, C)):
            z = at(float(x), y)
            assert z < plan.PLAIN_LOW - plan.RIFT_DEPTH + 1.0, ('rift gap floor', x, y, z)
    assert plan.PIER[0] - plan.RIFT_S == 12.0 and plan.RIFT_N - plan.PIER[1] == 12.0
    assert abs(plan.GANTRY_X - (plan.RIFT_S + plan.PIER[0]) / 2) < 1e-6 and abs(plan.SPAN_X - (plan.PIER[1] + plan.RIFT_N) / 2) < 1e-6
    out.append('rift: lips at x %.0f and %.0f stand at %.1f; two 12 m gaps either side of the pier (x %.0f..%.0f, top %.1f); floor about %.1f' % (
        plan.RIFT_S, plan.RIFT_N, plan.PLAIN_LOW, plan.PIER[0], plan.PIER[1], plan.PLAIN_LOW, floor))
    worst = 0.0
    for x in (plan.RIFT_S + C, plan.RIFT_S + 2 * C):          # the ramp's inner rows (its outer row is the lip itself)
        ys = np.arange(plan.RIFT_OUT[0], plan.RIFT_OUT[2] + 1e-6, C)
        zs = [at(x, float(y)) for y in ys]
        for (y0, z0), (y1, z1) in zip(zip(ys, zs), zip(ys[1:], zs[1:])):
            worst = max(worst, math.degrees(math.atan2(abs(z1 - z0), C)))
            assert abs(z0 - plan.rift_floor(x, float(y0))) < 1e-4, ('rift ramp height', x, y0, z0)
        assert abs(zs[0] - floor) < 1e-4 and abs(zs[-1] - plan.PLAIN_LOW) < 1e-4, ('rift ramp ends', zs[0], zs[-1])
    assert worst <= 22.0, ('rift ramp', worst)
    for y in (plan.RIFT_OUT[1], (plan.RIFT_OUT[1] + plan.RIFT_OUT[2]) / 2, plan.RIFT_OUT[2]):     # the landing joins the south ground
        assert abs(at(plan.RIFT_S, y) - at(plan.RIFT_S + C, y)) < 1e-4
    out.append('rift ramp out: floor %.1f at y %.0f to the lip at y %.0f, steepest %.1f deg, landing to y %.0f level with the south ground' % (
        floor, plan.RIFT_OUT[0], plan.RIFT_OUT[1], worst, plan.RIFT_OUT[2]))
    # (c) the Keel: every stage flat, ramps gentle, sides sheer, each Cleft a real 12 m gap with vertical lips
    worst = 0.0
    for dy in (-4.0, -2.0, 0.0, 2.0, 4.0):
        xs = np.arange(plan.KEEL[0][0], plan.KEEL[-1][0] + 1e-6, C)
        for x0, x1 in zip(xs, xs[1:]):
            x0, x1 = float(x0), float(x1)
            if any(a <= x0 and x1 <= b for a, b in plan.KEEL_CLEFTS):
                continue
            z0, z1 = at(x0, dy), at(x1, dy)
            assert abs(z0 - plan.keel_profile(x0)) < 1e-4, ('keel height', x0, dy, z0)
            worst = max(worst, math.degrees(math.atan2(abs(z1 - z0), C)))
    assert worst <= 27.0, ('keel ramps', worst)
    for (x0, z0), (x1, z1) in zip(plan.KEEL, plan.KEEL[1:]):
        if z0 == z1:
            for x in np.arange(x0, x1 + 1e-6, C):
                if not plan.in_keel_cleft(float(x)):
                    assert abs(at(float(x), 0.0) - z0) < 1e-4, ('stage flat', x)
    for a, b in plan.KEEL_CLEFTS:
        assert b - a == 12.0
        up = plan.keel_profile(a)
        for dy in (-4.0, -2.0, 0.0, 2.0, 4.0):
            assert abs(at(a, dy) - up) < 1e-4 and abs(at(b, dy) - up) < 1e-4, ('cleft lips', a, dy)
            for x in np.arange(a + C, b - 1e-6, C):
                z = at(float(x), dy)
                assert z < up - 4.0, ('cleft floor', x, dy, z, up)
        out.append('keel cleft x %.0f..%.0f: lips stand at %.1f, the ground between at %.2f (a drop of %.1f m)' % (a, b, up, at(a + 6.0, 0.0), up - at(a + 6.0, 0.0)))
    side = min(at(x, 4.0) - at(x, 6.0) for x in (220.0, 250.0, 320.0, 340.0, 370.0))
    out.append('keel: steepest ramp %.1f deg; its sides drop at least %.1f m in one cell' % (worst, side))
    assert side > 1.5, side
    for name, x in (('Settle', plan.KEEL_SETTLE_X), ('Light Step', plan.KEEL_STEP_X), ('Dissonance', plan.KEEL_NOTE_X)):
        z = [float(land.height_at(x + d, 0.0)) for d in (-3.0, 0.0, 3.0)]
        assert max(z) - min(z) < 1e-4, ('lock on a flat stage', name, z)
    # (d) the Headland: its south face sheer at HEAD_X, its top a plane over the Engine Deck
    for y in (-60.0, -20.0, 0.0, 20.0, 60.0):
        assert abs(at(plan.HEAD_X, y) - plan.HEAD_Z) < 1e-4, ('head lip', y)
        if abs(y) > plan.KEEL_HALF:
            assert at(plan.HEAD_X - C, y) < plan.HEAD_Z - 10.0, ('head south face', y)
    flat = [float(land.height_at(*plan.polar(plan.COURT, b, r))) for b in range(0, 360, 20) for r in (0.0, 10.0, 20.0, plan.COURT_R)]
    assert max(flat) - min(flat) < 1e-3 and abs(flat[0] - plan.HEAD_Z) < 1e-4, ('court flat', min(flat), max(flat))
    for name in ('DECK_STILL', 'COURT', 'HEART_GATE', 'SEAT', 'ROTH_SPOT', 'SERITH_SPOT', 'HEART', 'OTHERS'):
        x, y = getattr(plan, name)
        z = float(land.height_at(x, y))
        out.append('headland %-11s (%5.0f, %3.0f) z %6.2f%s' % (name, x, y, z, '' if abs(z - plan.HEAD_Z) < .01 else '   <-- NOT on the plane at %.0f: the plan puts it on the rim' % plan.HEAD_Z))
    # (e) the Hold's bank and ramp
    for x in np.arange(plan.BANK[0], plan.BANK[1] + 1e-6, C):
        for y in np.arange(plan.BANK[2], plan.BANK[3] + 1e-6, C):
            assert abs(at(float(x), float(y)) - plan.HOLD_GROUND - plan.HOLD_UP) < 1e-4, ('bank top', x, y)
    worst = 0.0
    for x in np.arange(plan.BANK_RAMP[0], plan.BANK_RAMP[1] + 1e-6, C):
        ys = np.arange(plan.BANK_RAMP[2], plan.BANK_RAMP[3] + 1e-6, C)
        zs = [at(float(x), float(y)) for y in ys]
        assert abs(zs[0] - plan.HOLD_GROUND) < 1e-4 and abs(zs[-1] - plan.HOLD_GROUND - plan.HOLD_UP) < 1e-4, ('bank ramp ends', x, zs[0], zs[-1])
        for z0, z1 in zip(zs, zs[1:]):
            worst = max(worst, math.degrees(math.atan2(abs(z1 - z0), C)))
    assert worst <= 20.0, ('bank ramp', worst)
    gap = [at(-40.0, float(y)) for y in np.arange(plan.BANK[3] + C, plan.DECK[2] - 1e-6, C)]
    assert max(gap) < plan.HOLD_GROUND + .6 and plan.DECK[2] - plan.BANK[3] == 12.0, gap
    under = float(land.height_at(*plan.PETREL))
    out.append('hold: bank top %.1f, ramp steepest %.1f deg; 12 m of air to the deck (ground between %.2f); ground under the Petrel %.2f, at the Still Point %.2f' % (
        plan.HOLD_GROUND + plan.HOLD_UP, worst, max(gap), under, float(land.height_at(*plan.HOLD_STILL))))
    assert abs(under - plan.HOLD_GROUND) < .05
    # (f) the Mirror: its rim a plane at the walk and the socket, its floor, its way out
    worst, prev = 0.0, None
    for n in range(0, 2 * int(plan.MIRROR_R + 4)):
        x, y = plan.polar(plan.MIRROR, plan.MIRROR_RAMP_BEARING, plan.ISLET_R + .5 * n)
        z = float(land.height_at(x, y))
        if prev is not None:
            worst = max(worst, math.degrees(math.atan2(abs(z - prev), .5)))
        prev = z
    assert worst <= 30.0, ('mirror ramp', worst)
    floor = float(land.height_at(*plan.polar(plan.MIRROR, 20.0, 12.0)))
    rim = float(land.height_at(*plan.polar(plan.MIRROR, plan.MIRROR_BRIDGE_BEARING, plan.MIRROR_R + 1.0)))
    sock = float(land.height_at(*plan.MIRROR_SOCKET))
    out.append('mirror: way out at most %.1f deg; floor z %.2f, rim at the walk z %.2f, at the Ringstone %.2f (plan %.1f)' % (worst, floor, rim, sock, plan.MIRROR_GROUND))
    assert abs(rim - plan.MIRROR_GROUND) < .05 and abs(floor - (plan.MIRROR_GROUND - plan.MIRROR_DEPTH)) < .3 and abs(sock - plan.MIRROR_GROUND) < .1
    print('\n'.join(out))
    print('walkability: all assertions passed')


if __name__ == '__main__':
    main()
