"""World plan for level 14, Eschatia, the Far Terraces (GAME_ROADMAP.md "Level 14"; Tools/eschatia/README.md is the contract).

Pure Python (no numpy, no unreal): the terrain generator, the map art, the editor tools, the scenario, the logic scripts
and the tests all read their places from here, so a number is typed once. Metres, Unreal axes: x north, y east, z up.

Eschatia is the Vigil's oldest ground on Arche: a mountain cut into five terraces, about 1.1 km from its foot to its
summit and 0.8 km across, walled east, west and north by crystal crags. Each terrace stands 16 m over the one below
on a cliff (a Rise); the only way up a Rise on foot is the Long Stair's ramp, which climbs through a cutting in the
cliff. The current lands her on the lowest terrace (the Sill), outside the Pale. The Pale's Edge crosses the first
Rise. She climbs the four Rises to the Watch, the summit, where the Vigil's remnant live and Serith sits with her;
beyond the Watch's veil the Warder guards the Keystone. With the Keystone turned, the Pale's three Bounds (one on each
middle terrace) answer her, lifts run beside every Rise, and she comes down the mountain drawing the Pale in.
"""
import math

HALF_X, HALF_Y = 640.0, 480.0     # the height grid's half extents
CELL = 2.0                        # every wall, lip and bay below lies on this grid (even metres), so a vertex stands on each lip
TILES_X, TILES_Y = 4, 3           # terrain tiles of 320 x 320 m
RIM = (566.0, 404.0)              # semi-axes of the walkable oval: beyond 0.93 of it the land climbs into the crags
RIM_START, RIM_END, RIM_RISE = .93, 1.25, 95.0
MAP_HALF = 920.0                  # the pause menu's shared map frame

# ---------------------------------------------------------------- the light (author, 2026-11-25: under a ringed sky at twilight)
# Arche's sun has just set in the south-west; its rings stand across the southern sky from east to west, sunlit, and
# one moon hangs in the south-east. Realistic, and plainly not Earth.
DUSK_BEARING = 236.0              # where the sun went down (degrees from north toward east)
DUSK_ELEVATION = 3.0              # the after-glow's key light, degrees above the horizon
RING_BEARING = 180.0              # the rings' highest point is due south
RING_ELEVATION = 52.0             # how high the rings' arc stands there (the planet's axis is tilted this far from the zenith)
MOON_BEARING = 132.0
MOON_ELEVATION = 34.0
WIND_BEARING = 250.0


def sky_dir(elevation, bearing):
    """Unit vector from the ground toward a point of the sky (x north, y east, z up)."""
    e, b = math.radians(elevation), math.radians(bearing)
    return (math.cos(e) * math.cos(b), math.cos(e) * math.sin(b), math.sin(e))


# ---------------------------------------------------------------- the ground

def _sstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


TERRACE_Z = (22.0, 38.0, 54.0, 70.0, 86.0)    # the Sill, the Orchard Terrace, the Tarn Terrace, the High Terrace, the Watch
STEP = 16.0                                    # every Rise
RISE_X = (-380.0, -190.0, 0.0, 190.0)          # each Rise's foot, at its ramp
RISER = 8.0                                    # a Rise's cliff climbs over this many metres (too steep to walk)
RAMP_Y = (30.0, -60.0, 50.0, -10.0)            # where the Long Stair climbs each Rise
EDGE_WAVE = 16.0
EDGE_PERIOD = (150.0, 170.0, 140.0, 160.0)


def edge_x(k, y):
    """The foot of Rise k at y (the cliff line wanders; at the ramp it is exactly RISE_X[k])."""
    return RISE_X[k] + EDGE_WAVE * math.sin((y - RAMP_Y[k]) / EDGE_PERIOD[k])


def snap(v):
    return CELL * round(v / CELL)


def terrace_z(x, y):
    """The mountain's own height at (x, y): five flat terraces and the cliffs between them (no ramps, sinks or rim)."""
    z = TERRACE_Z[0]
    for k in range(4):
        e = edge_x(k, y)
        z += STEP * _sstep(e, e + RISER, x)
    return z


def terrace_of(x, y):
    """Which terrace (0-4) a point stands on; a point on a cliff counts as the lower one."""
    return sum(1 for k in range(4) if x >= edge_x(k, y) + RISER)


# The Long Stair's ramp at each Rise, along +x at y = RAMP_Y[k]. Relative to X = RISE_X[k]:
#   X - 40 .. X - 16   climbs from the lower terrace to the Shelf, 6 m up (an embankment standing free of the cliff)
#   X - 16 .. X        the Shelf, level, 6 m up
#   X      .. X + 40   climbs the last 10 m through a cutting in the cliff (its walls up to 8 m)
# Its floor is RAMP_HALF wide either side; one grid cell further out the ground is the mountain's own.
RAMP_FOOT, SHELF, RAMP_TOP = 40.0, 16.0, 40.0
SHELF_UP = 6.0
RAMP_HALF = 4.0
# A Cleft: the Shelf is broken between X - 14 and X - 2 (vertices at both lips stand at the Shelf's height; between
# them the ground is the lower terrace). SM_ZN_Bridge (16 m) laid from X - 16 to X covers it with 2 m to spare each end.
CLEFT = {1: (-14.0, -2.0), 2: (-14.0, -2.0)}  # Rise 2 (Trace Reading), Rise 3 (Resonance Link)
BRIDGE_LEN = 16.0


def ramp_profile(k, x):
    """The ramp's floor height at x (None off its ends)."""
    d = x - RISE_X[k]
    lo = TERRACE_Z[k]
    if d < -RAMP_FOOT or d > RAMP_TOP:
        return None
    if d < -SHELF:
        return lo + SHELF_UP * (d + RAMP_FOOT) / (RAMP_FOOT - SHELF)
    if d <= 0.0:
        return lo + SHELF_UP
    return lo + SHELF_UP + (STEP - SHELF_UP) * d / RAMP_TOP


def on_ramp(x, y, pad=0.0):
    """k of the ramp whose floor (widened by pad) holds (x, y), or None."""
    for k in range(4):
        if abs(y - RAMP_Y[k]) <= RAMP_HALF + pad and -RAMP_FOOT - pad <= x - RISE_X[k] <= RAMP_TOP + pad:
            return k
    return None


def in_cleft(k, x):
    span = CLEFT.get(k)
    return span is not None and span[0] < x - RISE_X[k] < span[1]


# The lifts: one beside each Rise, in a bay cut back into the cliff (a level floor at the lower terrace's height, a
# sheer back wall). They run only once the Keystone is turned. (k, y): the bay is 3 cells wide across y.
LIFT_Y = (RAMP_Y[0] + 22.0, RAMP_Y[1] - 22.0, RAMP_Y[2] + 22.0, RAMP_Y[3] - 22.0)
BAY_HALF = 3.0


def bay_back(k):
    """x of the bay's back wall's top: the first grid line standing at the upper terrace's height."""
    return snap(edge_x(k, LIFT_Y[k])) + 10.0


def lift_spot(k):
    """(x, y) of the lift platform's middle (a 3 m platform: its north edge 0.3 m short of the wall's foot line)."""
    return (bay_back(k) - 3.8, LIFT_Y[k])


def in_bay(k, x, y):
    return abs(y - LIFT_Y[k]) <= BAY_HALF and edge_x(k, y) - 6.0 <= x <= bay_back(k) - CELL


# ---------------------------------------------------------------- landmarks (x, y)
# The Sill (terrace 0): outside the Pale. The Serene's gardens; the current home.
LANDING = (-500.0, 40.0)          # the Divinity current's pool: she arrives and leaves here
LANDING_STILL = (-484.0, 56.0)
SILL = (-452.0, -52.0)            # the Serene's hamlet: Aeon and Vaelun wait here
SILL_STILL = (-440.0, -20.0)
GARDEN = (-462.0, 132.0)          # Ione's terrace garden
SEALED_LINK = (-446.0, -176.0)    # sealed vaults for abilities learned elsewhere (both open already)

# The Orchard Terrace (1)
T1_STILL = (-330.0, 12.0)
SERITH_1 = (-322.0, 44.0)         # Serith meets her at the head of the First Rise
BOWER = (-300.0, -214.0)          # the song bower, latticed by the Watch (Ione's request)
HANG = (-290.0, 244.0)            # the Hanging Bound: a stone held 12 m over the terrace (Bound 1)
HANG_UP = 12.0
HANG_R = 6.0
STEP_STONE = (-312.0, 244.0)      # the smaller stone on the way up to it, 6 m up
STEP_UP = 6.0
HANG_STAND = (-332.0, 244.0)      # where she stands to link up
ECHO_1 = (-252.0, -112.0, 40.0)   # the Vigil's council, 2301 (x, y, yaw)

# The Tarn Terrace (2)
T2_STILL = (-136.0, -40.0)
SERITH_2 = (-140.0, -78.0)
TARN = (-100.0, -244.0)           # the Tarn: a sink with a pool on its floor; the Tarn Bound on the islet in its middle (Bound 2)
TARN_R, TARN_DEPTH = 22.0, 8.0
ISLET_R = 6.0
TARN_RAMP_BEARING = 20.0          # whoever falls in walks out up its north-north-east side
TARN_BRIDGE_BEARING = 90.0        # the walk ran from the east rim to the islet (unwoven)
TALLY = (-92.0, 212.0)            # the Tally House (optional: Vaelun's request)
ECHO_2 = (-62.0, 124.0, 200.0)    # Serith gives the word
SEALED_NOTE = (-64.0, -124.0)

# The High Terrace (3)
T3_STILL = (52.0, 34.0)
SERITH_3 = (58.0, 62.0)
STACK_Y = 222.0                   # the Stack: a rock stack standing off the Watch's cliff, its top level with the Watch (Bound 3)
STACK_R = 6.0
RINGSTONE = (230.0, 182.0)        # where the Stack Bound's hold is carried to (Resonance Link's socket): on the Watch's rim, so nothing is jumped from
STACK_RELAY = (188.0, 176.0)      # a hanging stone out over the High Terrace between them: the relay
RELAY_UP = 30.0                   # its top over the High Terrace (14 m over the Watch: the thread runs through open air)
ECHO_3 = (112.0, -152.0, 120.0)   # eleven lights going out
OLD_STEPS = (96.0, -268.0)        # the Watch Siegeframe's ground (avoidable)

# The Watch (4): the summit
WATCH = (272.0, 0.0)              # the remnant's court
WATCH_STILL = (244.0, 16.0)
SERITH_SEAT = (290.0, 8.0)        # where Serith sits with her
CLOSESTONE = (252.0, -34.0)       # the Closing Stone: where the Pale is woven small, at the end
COURT = (384.0, 0.0)              # the Keystone Court, walled
RING_R = 44.0                     # its wall
COURT_R = 30.0                    # its paved floor (the Warder's ground)
GATE = (COURT[0] - RING_R, 0.0)   # its gate (south), veiled until Serith has asked her questions
KEYSTONE = (COURT[0] + 14.0, 0.0)  # the Keystone itself, in the court's north half
PALE_CENTRE = (300.0, 0.0)        # the Pale: a dome this far across before, and after
PALE_R, PALE_SMALL_R = 680.0, 120.0


def stack():
    """(x, y) of the Stack's middle: 6 m clear of the cliff's foot, 14 m of air from its rim to the cliff's top."""
    return (stack_head() - 14.0 - STACK_R, STACK_Y)


def stack_head():
    """x of the cliff's top lip where the Stack's bridge lands (a grid line at the Watch's height)."""
    return snap(edge_x(3, STACK_Y)) + 10.0


STACK = stack()
STACK_HEAD = (stack_head() + 4.0, STACK_Y)     # the pad on the Watch's rim the bridge starts from

# ---------------------------------------------------------------- regions: name -> (x, y, radius, blend)
REGIONS = {
    'The Landing': (-500.0, 40.0, 60.0, 30.0),
    'The Sill': (-452.0, -52.0, 80.0, 30.0),
    'The First Rise': (-380.0, 30.0, 50.0, 30.0),
    'The Orchard Terrace': (-290.0, 20.0, 90.0, 40.0),
    'The Hanging Bound': (-296.0, 244.0, 70.0, 30.0),
    'The Bower': (-300.0, -214.0, 60.0, 30.0),
    'The Tarn Terrace': (-100.0, -20.0, 90.0, 40.0),
    'The Tarn': (-100.0, -244.0, 70.0, 30.0),
    'The Tally House': (-92.0, 212.0, 60.0, 30.0),
    'The High Terrace': (90.0, 20.0, 90.0, 40.0),
    'The Stack': (STACK[0], STACK[1], 70.0, 30.0),
    'The Old Steps': (96.0, -268.0, 60.0, 30.0),
    'The Watch': (272.0, 0.0, 70.0, 30.0),
    'The Keystone Court': (384.0, 0.0, 60.0, 20.0),
}


def ramp_points(k):
    x, y = RISE_X[k], RAMP_Y[k]
    return ((x - RAMP_FOOT, y), (x + RAMP_TOP, y))


def _stair(k):
    return ramp_points(k)


# ---------------------------------------------------------------- paths: (name, kind, half width, points)
# 'road' is the Long Stair's flagged way, 'track' a path trodden through the growth; the generator levels them across
# their width (never along: they follow the terraces) and keeps scatter off them. The ramps themselves are not paths:
# ramp_profile() makes them.
PATHS = (
    ('Long Stair 0', 'road', 4.0, ((-494.0, 46.0), (-460.0, 40.0), _stair(0)[0])),
    ('Long Stair 1', 'road', 4.0, (_stair(0)[1], (-310.0, 20.0), (-270.0, -30.0), _stair(1)[0])),
    ('Long Stair 2', 'road', 4.0, (_stair(1)[1], (-120.0, -40.0), (-80.0, 20.0), _stair(2)[0])),
    ('Long Stair 3', 'road', 4.0, (_stair(2)[1], (70.0, 40.0), (110.0, 10.0), _stair(3)[0])),
    ('Long Stair 4', 'road', 4.0, (_stair(3)[1], (250.0, -4.0), (WATCH[0], 0.0), (GATE[0] - 3.0, 0.0))),
    ('Sill Lane', 'track', 2.5, ((-460.0, 40.0), (-456.0, -10.0), (-452.0, -44.0))),
    ('Garden Lane', 'track', 2.5, ((-470.0, 44.0), (-466.0, 90.0), (-462.0, 124.0))),
    ('Vault Lane', 'track', 2.0, ((-452.0, -60.0), (-450.0, -120.0), (-446.0, -168.0))),
    ('Hanging Walk', 'track', 2.5, ((-320.0, 24.0), (-330.0, 120.0), (-334.0, 200.0), HANG_STAND)),
    ('Bower Walk', 'track', 2.5, ((-300.0, 8.0), (-290.0, -80.0), (-296.0, -160.0), (BOWER[0], BOWER[1] + 12.0))),
    ('Tarn Walk', 'track', 2.5, ((-124.0, -48.0), (-110.0, -120.0), (-96.0, -180.0), (TARN[0], TARN[1] + TARN_R + 26.0),
                                 (TARN[0], TARN[1] + TARN_R + 6.0))),
    ('Tally Walk', 'track', 2.5, ((-90.0, 6.0), (-76.0, 90.0), (-84.0, 160.0), (TALLY[0], TALLY[1] - 12.0))),
    ('Old Steps Walk', 'track', 2.0, ((100.0, 12.0), (104.0, -80.0), (108.0, -150.0), (100.0, -240.0))),
    ('Rim Walk', 'track', 2.5, ((250.0, 4.0), (236.0, 90.0), RINGSTONE, STACK_HEAD)),
    ('Closestone Walk', 'track', 2.0, ((250.0, -6.0), CLOSESTONE)),
)

# Level ground: (x, y, radius, height or None for the terrace's own height there).
PADS = (
    (LANDING[0], LANDING[1], 28.0, None), (SILL[0], SILL[1], 34.0, None), (GARDEN[0], GARDEN[1], 22.0, None),
    (SEALED_LINK[0], SEALED_LINK[1], 10.0, None), (T1_STILL[0], T1_STILL[1], 12.0, None), (BOWER[0], BOWER[1], 16.0, None),
    (HANG[0] - 10.0, HANG[1], 36.0, None), (T2_STILL[0], T2_STILL[1], 12.0, None), (TARN[0], TARN[1], TARN_R + 14.0, TERRACE_Z[2]),
    (TALLY[0], TALLY[1], 20.0, None), (SEALED_NOTE[0], SEALED_NOTE[1], 10.0, None), (T3_STILL[0], T3_STILL[1], 12.0, None),
    (RINGSTONE[0], RINGSTONE[1], 10.0, None), (OLD_STEPS[0], OLD_STEPS[1], 24.0, None), (STACK_HEAD[0] + 2.0, STACK_HEAD[1], 6.0, TERRACE_Z[4]),
    (WATCH[0], WATCH[1], 40.0, TERRACE_Z[4]), (WATCH_STILL[0], WATCH_STILL[1], 10.0, None), (CLOSESTONE[0], CLOSESTONE[1], 10.0, None),
    (COURT[0], COURT[1], RING_R + 8.0, TERRACE_Z[4]),
)

# Where nothing is scattered (x, y, radius): set pieces the scenario stands up.
KEEP_CLEAR = (
    (LANDING[0], LANDING[1], 34.0), (LANDING_STILL[0], LANDING_STILL[1], 9.0), (SILL[0], SILL[1], 30.0), (SILL_STILL[0], SILL_STILL[1], 9.0),
    (GARDEN[0], GARDEN[1], 12.0), (SEALED_LINK[0], SEALED_LINK[1], 12.0), (T1_STILL[0], T1_STILL[1], 10.0), (SERITH_1[0], SERITH_1[1], 8.0),
    (BOWER[0], BOWER[1], 16.0), (HANG[0], HANG[1], 12.0), (STEP_STONE[0], STEP_STONE[1], 8.0), (HANG_STAND[0], HANG_STAND[1], 8.0),
    (T2_STILL[0], T2_STILL[1], 10.0), (SERITH_2[0], SERITH_2[1], 8.0), (TARN[0], TARN[1], TARN_R + 14.0), (TARN[0], TARN[1] + TARN_R + 14.0, 16.0),
    (TALLY[0], TALLY[1], 24.0), (SEALED_NOTE[0], SEALED_NOTE[1], 12.0), (T3_STILL[0], T3_STILL[1], 10.0), (SERITH_3[0], SERITH_3[1], 8.0),
    (STACK[0], STACK[1], 22.0), (RINGSTONE[0], RINGSTONE[1], 10.0), (STACK_RELAY[0], STACK_RELAY[1], 8.0), (OLD_STEPS[0], OLD_STEPS[1], 18.0),
    (STACK_HEAD[0], STACK_HEAD[1], 10.0), (WATCH[0], WATCH[1], 34.0), (WATCH_STILL[0], WATCH_STILL[1], 9.0), (CLOSESTONE[0], CLOSESTONE[1], 10.0),
    (COURT[0], COURT[1], RING_R + 12.0),
) + tuple((x, y, 12.0) for x, y, _yaw in (ECHO_1, ECHO_2, ECHO_3)) \
  + tuple((RISE_X[k] - 8.0, RAMP_Y[k], 14.0) for k in range(4)) + tuple(lift_spot(k) + (9.0,) for k in range(4))

# The Pale's ground (x, y, radius): where a Bound, the Edge or the Keystone stands the ground's seams show bone white. It drains at the end.
CHARGED = ((RISE_X[0], RAMP_Y[0], 50.0), (HANG[0], HANG[1], 50.0), (TARN[0], TARN[1], 50.0), (STACK[0], STACK[1], 50.0), (COURT[0], COURT[1], 80.0),
           (CLOSESTONE[0], CLOSESTONE[1], 30.0))


def rim(x, y):
    """How far out of the mountain a point is: 1 on the walkable oval's edge."""
    return math.hypot(x / RIM[0], y / RIM[1])


def in_pale(x, y, pad=0.0):
    """Inside the Pale as it stands before the end: everything growing there has gone to crystal."""
    return math.hypot(x - PALE_CENTRE[0], y - PALE_CENTRE[1]) < PALE_R + pad


def in_tarn(x, y, pad=0.0):
    return math.hypot(x - TARN[0], y - TARN[1]) < TARN_R + pad


def tarn_depth(x, y):
    """How far under the terrace the Tarn's sink lies at (x, y): a bowl with a flat floor, and a ramp out on one side
    (8 m wide, straight up TARN_RAMP_BEARING, 8 m of rise over 16 m: 27 degrees)."""
    d = math.hypot(x - TARN[0], y - TARN[1])
    if d >= TARN_R:
        return 0.0
    depth = TARN_DEPTH * _sstep(TARN_R, TARN_R - 4.0, d)
    b = math.radians(TARN_RAMP_BEARING)
    along = (x - TARN[0]) * math.cos(b) + (y - TARN[1]) * math.sin(b)
    side = abs(-(x - TARN[0]) * math.sin(b) + (y - TARN[1]) * math.cos(b))
    if side <= 4.0 and along > 0.0:
        depth = min(depth, TARN_DEPTH * min(max((TARN_R - along) / 16.0, 0.0), 1.0))
    return depth


def in_ring(x, y, pad=0.0):
    return math.hypot(x - COURT[0], y - COURT[1]) < RING_R + pad


def near_cliff(x, y, pad=0.0):
    """On or within pad of a Rise's cliff."""
    return any(edge_x(k, y) - pad < x < edge_x(k, y) + RISER + pad for k in range(4))


def floor_z(x, y):
    """The designed ground at (x, y): terraces, cliffs, ramps (embankment below the cliff line, cutting above it), the
    Clefts, the lift bays and the Tarn. The generator adds the pads, a little unevenness away from all of these, and
    the crags beyond the rim."""
    z = terrace_z(x, y)
    for k in range(4):
        if in_bay(k, x, y):
            return TERRACE_Z[k]
    k = on_ramp(x, y)
    if k is not None and not in_cleft(k, x):
        ramp = ramp_profile(k, x)
        if ramp is not None:
            z = ramp          # the ramp's floor is the ground on its whole footprint (an embankment below the cliff line, a cutting above)
    return z - tarn_depth(x, y)


def polar(c, bearing, r):
    """(x, y): r metres from c along a bearing (degrees from north toward east)."""
    b = math.radians(bearing)
    return (c[0] + math.cos(b) * r, c[1] + math.sin(b) * r)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


WATCH_Z = TERRACE_Z[4]            # the Watch and the Keystone Court (true planes: PADS)
TARN_Z = TERRACE_Z[2]             # the Tarn's rim and the islet's top (a true plane: PADS)


def path_segments():
    out = []
    for _name, kind, half, points in PATHS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            out.append((ax, ay, bx, by, half, kind))
    return out
