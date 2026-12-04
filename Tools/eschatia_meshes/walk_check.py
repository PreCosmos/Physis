"""Walkability by numbers (Tools/eschatia/README.md): run with plain python3. Asserts on the height grid land.py makes."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa
import numpy as np
import land
import physis_eschatia_plan as plan

G = land.grid()
H = G['H'].astype(float)
C = plan.CELL


def at(x, y):
    i, j = (x + plan.HALF_X) / C, (y + plan.HALF_Y) / C
    assert abs(i - round(i)) < 1e-6 and abs(j - round(j)) < 1e-6, (x, y)
    return float(H[int(round(i)), int(round(j))])


def main():
    out = []
    # (a) each ramp's floor: continuous, at most 16 degrees, on the centre line and at y +- 2 (and y +- 4, the floor's edge)
    for k in range(4):
        X, Y = plan.RISE_X[k], plan.RAMP_Y[k]
        worst = 0.0
        for dy in (-4.0, -2.0, 0.0, 2.0, 4.0):
            xs = [X - plan.RAMP_FOOT + C * n for n in range(int((plan.RAMP_FOOT + plan.RAMP_TOP) / C) + 1)]
            zs = [at(x, Y + dy) for x in xs]
            for (x0, z0), (x1, z1) in zip(zip(xs, zs), zip(xs[1:], zs[1:])):
                cleft = plan.CLEFT.get(k)
                if cleft and X + cleft[0] <= x0 and x1 <= X + cleft[1]:
                    continue                      # the Cleft itself
                slope = math.degrees(math.atan2(abs(z1 - z0), C))
                assert slope <= 16.0, ('ramp', k, dy, x0, z0, z1, slope)
                worst = max(worst, slope)
                assert abs(z0 - plan.ramp_profile(k, x0)) < 1e-4, ('ramp height', k, x0, z0)
            assert abs(zs[0] - plan.TERRACE_Z[k]) < 1e-4 and abs(zs[-1] - plan.TERRACE_Z[k + 1]) < 1e-4
        # the cutting's walls and the embankment's sides: one cell out the ground is the mountain's own
        wall = at(X + 10.0, Y + 6.0) - at(X + 10.0, Y + 4.0)
        bank = at(X - 16.0, Y + 4.0) - at(X - 16.0, Y + 6.0)
        out.append('ramp %d: steepest floor step %.1f deg; cutting wall at x+10 %.1f m, Shelf side at x-16 %.1f m' % (k, worst, wall, bank))
        assert wall > 5.0 and bank > 5.0, (k, wall, bank)
    # (b) lips on grid lines
    for k, (a, b) in plan.CLEFT.items():
        X, Y = plan.RISE_X[k], plan.RAMP_Y[k]
        lo, up = plan.TERRACE_Z[k], plan.TERRACE_Z[k] + plan.SHELF_UP
        for dy in (-4.0, -2.0, 0.0, 2.0, 4.0):
            assert abs(at(X + a, Y + dy) - up) < 1e-4 and abs(at(X + b, Y + dy) - up) < 1e-4, ('cleft lips', k, dy)
            x = X + a + C
            while x < X + b - 1e-6:
                assert abs(at(x, Y + dy) - lo) < 1e-4, ('cleft floor', k, x, dy, at(x, Y + dy))
                x += C
        out.append('cleft at rise %d: lips at x %.0f and %.0f stand at %.1f, the ground between at %.1f' % (k + 1, X + a, X + b, up, lo))
    for k in range(4):
        back, ly = plan.bay_back(k), plan.LIFT_Y[k]
        for dy in (-2.0, 0.0, 2.0):
            assert abs(at(back, ly + dy) - plan.TERRACE_Z[k + 1]) < 1e-4, ('bay back top', k, dy, at(back, ly + dy))
            for n in range(1, 5):
                assert abs(at(back - C * n, ly + dy) - plan.TERRACE_Z[k]) < 1e-4, ('bay floor', k, n, dy, at(back - C * n, ly + dy))
        lx, _ = plan.lift_spot(k)
        out.append('bay %d: back wall top at x %.0f (z %.1f), floor at x %.0f..%.0f (z %.1f); lift at x %.1f' % (
            k, back, plan.TERRACE_Z[k + 1], back - 8, back - 2, plan.TERRACE_Z[k], lx))
    head = plan.stack_head()
    for dy in (-2.0, 0.0, 2.0):
        for n in range(0, 5):
            assert abs(at(head + C * n, plan.STACK_Y + dy) - plan.TERRACE_Z[4]) < 1e-4, ('stack head', n, dy, at(head + C * n, plan.STACK_Y + dy))
    sx, sy = plan.STACK
    assert abs(at(plan.snap(sx), plan.snap(sy)) - plan.TERRACE_Z[3]) < .8
    out.append('stack head: grid line x %.0f and 8 m north of it stand at %.1f; the Stack (x %.0f) on ground %.2f; bridge from x %.0f to %.0f' % (
        head, plan.TERRACE_Z[4], sx, at(plan.snap(sx), plan.snap(sy)), sx + plan.STACK_R, sx + plan.STACK_R + plan.BRIDGE_LEN))
    # (c) the Tarn's way out: sampled along its centre line every 0.5 m
    worst = 0.0
    prev = None
    for n in range(0, 2 * int(plan.TARN_R + 4)):
        x, y = plan.polar(plan.TARN, plan.TARN_RAMP_BEARING, plan.ISLET_R + .5 * n)
        z = float(land.height_at(x, y))
        if prev is not None:
            worst = max(worst, math.degrees(math.atan2(abs(z - prev), .5)))
        prev = z
    assert worst <= 30.0, ('tarn ramp', worst)
    floor = float(land.height_at(*plan.polar(plan.TARN, 200.0, 12.0)))
    rim = float(land.height_at(*plan.polar(plan.TARN, plan.TARN_BRIDGE_BEARING, plan.TARN_R + 1.0)))
    out.append('tarn: way out at most %.1f deg; floor z %.2f, rim at the walk z %.2f (plan %.1f)' % (worst, floor, rim, plan.TARN_Z))
    assert abs(rim - plan.TARN_Z) < .05 and abs(floor - (plan.TARN_Z - plan.TARN_DEPTH)) < .3
    # cliffs cannot be walked: the steepest 2 m step of every cliff column away from ramps is over 50 degrees
    for k in range(4):
        for y in np.arange(-300.0, 301.0, 20.0):
            if abs(y - plan.RAMP_Y[k]) < 8.0 or plan.rim(plan.edge_x(k, y), y) > .9:
                continue
            e = plan.snap(plan.edge_x(k, y))
            zs = [at(e + C * n, plan.snap(y)) for n in range(-2, 8)]
            assert max(abs(b - a) for a, b in zip(zs, zs[1:])) > 2.4, ('cliff', k, y, zs)
    out.append('cliffs: every sampled column has a step steeper than 50 degrees')
    print('\n'.join(out))
    print('walkability: all assertions passed')


if __name__ == '__main__':
    main()
