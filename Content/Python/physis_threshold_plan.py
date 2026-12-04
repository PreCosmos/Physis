"""World plan for level 10, the Threshold, the Reckoning (GAME_ROADMAP.md "Level 10"; Tools/threshold/README.md is the
contract).

Pure Python (no numpy, no unreal): the terrain generator, the map art, the editor tools, the scenario and the logic
scripts all read their places from here, so a number is typed once. Metres, Unreal axes: x north, y east, z up.

The Threshold is a small airless moon between the two peoples, and the old observatory station on it, built in a
crater about 1.1 km long (north-south) and 0.8 km wide, ringed by its rim's cliffs. The current lands her at the
Landing in the south (about 30 m); the road passes the Observers' Lodge and crosses the Cut, a trench burned across the
crater from rim to rim, along the cable car's pylons. North of it the Concourse; the Earthward Dock in the west, the
Archeward Dock in the east, the Mast on its rock in the north-east. The ground climbs north up the Long Gallery to the
Observatory's court (about 52 m), where the Great Ear stands and the table is laid.
"""
import math

HALF_X, HALF_Y = 640.0, 480.0     # the height grid's half extents
CELL = 2.0
TILES_X, TILES_Y = 4, 3           # terrain tiles of 320 x 320 m
WATER = 0.0                       # unused: there is no water on the Threshold
RIM = (566.0, 404.0)              # semi-axes of the walkable oval: beyond 0.93 of it the land climbs into the crater's rim
RIM_START, RIM_END, RIM_RISE = .93, 1.25, 120.0
MAP_HALF = 920.0                  # the pause menu's shared map frame

# ---------------------------------------------------------------- the ground

SOUTH_X, SOUTH_Z = -560.0, 30.0   # the Landing's height
NORTH_X, NORTH_Z = 470.0, 52.0    # the Observatory's court


def rise_z(x):
    """The crater floor's height at x (before the paths, the Cut, the craters and the rock)."""
    t = min(max((x - SOUTH_X) / (NORTH_X - SOUTH_X), 0.0), 1.0)
    return SOUTH_Z + (NORTH_Z - SOUTH_Z) * (t * t * (3 - 2 * t) * .55 + t * .45)


# ---------------------------------------------------------------- landmarks (x, y)
LANDING = (-500.0, 0.0)           # the Divinity current's pool on the old landing pad, where she arrives and leaves
LANDING_STILL = (-484.0, 16.0)
LODGE = (-290.0, -10.0)           # the Observers' Lodge: Aeon, Kairos, Cassian, Petra, Ledger
LODGE_STILL = (-304.0, -28.0)
CUT_X, CUT_WAVE, CUT_PERIOD = -150.0, 8.0, 95.0      # the Cut's centre line: x = CUT_X + WAVE * sin(y / PERIOD + .6)
CUT_FLOOR, CUT_RIM = 8.0, 13.0                       # half width of its floor and of its rims (26 m across)
CUT_DEPTH = 22.0                  # how far its floor lies under the rims
CUT_CROSS_Y = 20.0                # the cable car's line (and the observers' gantry bridge, at the end)
CUT_RAMP_Y = -260.0               # the ramp out of it, up the south side
PYLON_BACK = 6.0                  # each pylon stands this far back from its rim
CONCOURSE = (-70.0, 0.0)          # the Concourse: Still Point where the ways part

EARTH_PAD = (40.0, -282.0)        # the Earthward Dock's pad (the Just's ship comes down over it)
EARTH_STILL = (-24.0, -150.0)
EARTH_GANTRY = (52.0, -246.0)     # its gantry, beside the pad: the beacon on its deck, the past stair up its -x side
ARCHE_PAD = (50.0, 282.0)         # the Archeward Dock's pad (the Vigil's ship)
ARCHE_STILL = (-4.0, 170.0)
ARCHE_GANTRY = (62.0, 246.0)      # its gantry: Kathodos's grand stair (unwoven) up to the deck from the south
PAD_RADIUS = 16.0
GANTRY_DECK = 12.0                # the gantry's deck above the ground
BERTH_Z = 3.0                     # a docked ship hangs this far over its pad (its keel)

ROCK = (262.0, 300.0, 24.0, 12.0)  # the Mast's rock: centre, radius of its top, height above the ground
ROCK_STILL = (176.0, 240.0)
STAIR_BEARING = 225.0             # the past stair: two of Halcyon's flights end to end, straight up the rock's south-west face
FLIGHT = 9.4                      # one flight's run (SM_HN_Flight: 6 m rise, its top landing flush with its +x end)
STAIR_TOP_R = ROCK[2] - .3        # the upper flight's top end stands just over the rock top's edge
MAST = (266.0, 304.0)             # the Mast on the rock's top; its lamp room's door faces south-west
MAST_DOOR_YAW = 225.0


def _out(r):
    b = math.radians(STAIR_BEARING)
    return (ROCK[0] + math.cos(b) * r, ROCK[1] + math.sin(b) * r)


STAIR_FOOT = _out(STAIR_TOP_R + 2 * FLIGHT + 1.0)    # where she stands to read the stair

GALLERY_SOUTH, GALLERY_NORTH = 240.0, 366.0     # the Long Gallery, from the Concourse's road to the Observatory's court
GALLERY_HALF = 11.5               # its walls stand this far either side of the way
GALLERY_STILL = (226.0, -10.0)
GALLERY_BARS = (262.0, 292.0, 322.0, 352.0)     # the lines across it: barricade, ward-light, barricade, ward-light
OBSERVATORY = (440.0, 0.0)        # the court: centre; its ring wall's radius below
COURT_WALL = 70.0
COURT_GATE = (OBSERVATORY[0] - COURT_WALL, 0.0)
COURT_STILL = (OBSERVATORY[0] - COURT_WALL + 12.0, 10.0)
EAR = (488.0, 0.0)                # the Great Ear's mount
EAR_AXLE = 20.0                   # the dish's elevation axle above the ground
HALL = (470.0, -34.0)             # the Listening Hall, west of the Ear
TABLE = (432.0, 0.0)              # the table, under the Ear
TABLE_CHAIR = 4.75                # chairs stand this far from its middle
TABLE_STAND = 5.7                 # people stand behind their chairs, this far out
PARAPET = (400.0, -50.0)          # where Maren goes when she leaves the table: the court's wall, south-west
ROOMS = (-330.0, 272.0)           # optional: the First Night Rooms
SEALED_LIGHT = (-420.0, -210.0)   # sealed vaults for abilities learned elsewhere (both open already)
SEALED_DISS = (-40.0, 330.0)

# The table's chairs: bearing (degrees from north, clockwise toward east) -> who stands there. Physis's is south.
CHAIRS = (('Physis', 180.0), ('Maren', 216.0), ('Marr', 252.0), ('EmptyJust', 288.0), ('Kairos', 324.0), ('Cassian', 0.0),
          ('Aeon', 36.0), ('EmptyVigil', 72.0), ('Vaelun', 108.0), ('Caedra', 144.0))


def chair(key, radius=TABLE_CHAIR):
    """(x, y) of a chair (or, with radius TABLE_STAND, where its person stands) and the yaw facing the table."""
    bearing = dict(CHAIRS)[key]
    b = math.radians(bearing)
    x, y = TABLE[0] + math.cos(b) * radius, TABLE[1] + math.sin(b) * radius
    return (x, y), (bearing + 180.0) % 360.0


# The table's echoes (Trace Reading): the observer at her console, the director at the table, the first of the Serene
# at the court's gate. (x, y), yaw.
ECHO_SPOTS = ((TABLE[0] + 10.0, TABLE[1] - 9.0, 150.0), (TABLE[0] + 2.0, TABLE[1] + 3.0, 200.0), (TABLE[0] - 16.0, TABLE[1] + 6.0, 0.0))

# ---------------------------------------------------------------- regions: name -> (x, y, radius, blend)
REGIONS = {
    'The Landing': (-500.0, 0.0, 60.0, 30.0),
    'The Antenna Field': (-400.0, 10.0, 70.0, 40.0),
    "The Observers' Lodge": (-290.0, -10.0, 60.0, 30.0),
    'The First Night Rooms': (-330.0, 272.0, 70.0, 30.0),
    'The Cut': (-150.0, 20.0, 50.0, 30.0),
    'The Concourse': (-70.0, 0.0, 70.0, 40.0),
    'The Earthward Dock': (40.0, -262.0, 100.0, 40.0),
    'The Archeward Dock': (50.0, 262.0, 100.0, 40.0),
    'The Mast': (296.0, 326.0, 60.0, 30.0),
    'The Long Gallery': (300.0, 0.0, 70.0, 30.0),
    'The Observatory': (440.0, 0.0, 70.0, 20.0),
}

# ---------------------------------------------------------------- paths: (name, kind, half width, points)
# 'road' is the station's paved way (pale plates), 'trail' trodden regolith. The generator levels them and keeps
# scatter off them.
PATHS = (
    ('Landing Road', 'road', 5.0, ((-492.0, 8.0), (-430.0, 24.0), (-360.0, 4.0), (-300.0, -8.0))),
    ('Cut Road', 'road', 4.0, ((-282.0, -4.0), (-240.0, -10.0), (-200.0, 4.0), (-170.0 - PYLON_BACK, CUT_CROSS_Y))),
    ('Concourse Way', 'road', 4.0, ((-130.0 + PYLON_BACK, CUT_CROSS_Y), (-100.0, 12.0), (-70.0, 0.0))),
    ('Long Gallery', 'road', 5.0, ((-70.0, 0.0), (60.0, -4.0), (160.0, 0.0), (GALLERY_SOUTH, 0.0), (COURT_GATE[0] - 4.0, 0.0))),
    ('Earthward Way', 'road', 3.5, ((-70.0, 0.0), (-40.0, -70.0), (-24.0, -150.0), (14.0, -226.0))),
    ('Archeward Way', 'road', 3.5, ((-70.0, 0.0), (-30.0, 90.0), (-4.0, 170.0), (30.0, 234.0))),
    ('Mast Path', 'trail', 2.5, ((30.0, 234.0), (110.0, 240.0), (ROCK_STILL[0], ROCK_STILL[1]), STAIR_FOOT)),
    ('Rooms Lane', 'trail', 2.5, ((-360.0, 4.0), (-370.0, 120.0), (-350.0, 220.0), (-332.0, 262.0))),
)

# Level ground: (x, y, radius, height or None for the floor's own height there). A fixed height makes it a true
# plane (the docks' gantries: the stairs up to their decks stand on it).
PADS = (
    (LANDING[0], LANDING[1], 28.0, None), (LODGE[0], LODGE[1], 40.0, None), (CONCOURSE[0], CONCOURSE[1], 24.0, None),
    (EARTH_STILL[0], EARTH_STILL[1], 12.0, None), (ARCHE_STILL[0], ARCHE_STILL[1], 12.0, None), (ROCK_STILL[0], ROCK_STILL[1], 12.0, None),
    (ROOMS[0], ROOMS[1], 30.0, None), (OBSERVATORY[0], OBSERVATORY[1], COURT_WALL + 6.0, None), (GALLERY_STILL[0], GALLERY_STILL[1], 12.0, None),
    (EARTH_PAD[0], EARTH_PAD[1], PAD_RADIUS + 14.0, None), (ARCHE_PAD[0], ARCHE_PAD[1], PAD_RADIUS + 14.0, None),
    (SEALED_LIGHT[0], SEALED_LIGHT[1], 10.0, None), (SEALED_DISS[0], SEALED_DISS[1], 10.0, None),
    (EARTH_GANTRY[0], EARTH_GANTRY[1], 26.0, rise_z(EARTH_GANTRY[0])), (ARCHE_GANTRY[0], ARCHE_GANTRY[1], 26.0, rise_z(ARCHE_GANTRY[0])),
)

# Where nothing is scattered (x, y, radius): set pieces the scenario stands up.
KEEP_CLEAR = (
    (LANDING[0], LANDING[1], 26.0), (LANDING_STILL[0], LANDING_STILL[1], 9.0), (LODGE[0], LODGE[1], 42.0), (CONCOURSE[0], CONCOURSE[1], 22.0),
    (EARTH_STILL[0], EARTH_STILL[1], 12.0), (ARCHE_STILL[0], ARCHE_STILL[1], 12.0), (EARTH_PAD[0], EARTH_PAD[1], PAD_RADIUS + 30.0),
    (ARCHE_PAD[0], ARCHE_PAD[1], PAD_RADIUS + 30.0), (ROCK_STILL[0], ROCK_STILL[1], 10.0), (ROCK[0], ROCK[1], ROCK[2] + 26.0),
    (OBSERVATORY[0], OBSERVATORY[1], COURT_WALL + 12.0), (GALLERY_STILL[0], GALLERY_STILL[1], 10.0), (ROOMS[0], ROOMS[1], 36.0),
    (SEALED_LIGHT[0], SEALED_LIGHT[1], 12.0), (SEALED_DISS[0], SEALED_DISS[1], 12.0),
)

# The lines' ground (x, y, radius): churned and scorched where the two lines have faced each other; it stays.
SCAR = ((CUT_X, CUT_CROSS_Y, 60.0), (300.0, 0.0, 80.0), (OBSERVATORY[0], OBSERVATORY[1], 90.0), (EARTH_PAD[0], EARTH_PAD[1], 50.0),
        (ARCHE_PAD[0], ARCHE_PAD[1], 50.0))

# Small impact craters (x, y, radius, depth), seeded in land.py away from KEEP_CLEAR, the paths and the Cut; these are
# the large ones, placed by hand in the open ground.
GREAT_CRATERS = ((-420.0, -250.0, 34.0, 4.5), (-200.0, 300.0, 40.0, 5.0), (150.0, -150.0, 30.0, 3.5), (190.0, 120.0, 26.0, 3.0),
                 (-30.0, -330.0, 28.0, 3.2), (330.0, -260.0, 44.0, 5.5))


def rim(x, y):
    """How far out of the crater a point is: 1 on the walkable oval's edge."""
    return math.hypot(x / RIM[0], y / RIM[1])


def cut_x(y):
    return CUT_X + CUT_WAVE * math.sin(y / CUT_PERIOD + .6)


def in_cut(x, y, pad=0.0):
    return abs(x - cut_x(y)) < CUT_RIM + pad


def on_rock(x, y, pad=0.0):
    return math.hypot(x - ROCK[0], y - ROCK[1]) < ROCK[2] + 8.0 + pad


def on_pad(x, y, pad=0.0):
    return any(math.hypot(x - px, y - py) < PAD_RADIUS + pad for px, py in (EARTH_PAD, ARCHE_PAD))


ROCK_TOP = rise_z(ROCK[0]) + ROCK[3]
ROCK_FOOT_Z = rise_z(STAIR_FOOT[0])     # the level pad the stair stands on


def flight_centre(k):
    """(x, y) of the past stair's flight k (0 the lower, 1 the upper): each mesh's pivot is its middle along its run."""
    return _out(STAIR_TOP_R + (1.5 - k) * FLIGHT)

PYLON_SOUTH = (cut_x(CUT_CROSS_Y) - CUT_RIM - PYLON_BACK, CUT_CROSS_Y)
PYLON_NORTH = (cut_x(CUT_CROSS_Y) + CUT_RIM + PYLON_BACK, CUT_CROSS_Y)
CUT_SOUTH = (cut_x(CUT_CROSS_Y) - CUT_RIM, CUT_CROSS_Y)      # the rims on the cable car's line
CUT_NORTH = (cut_x(CUT_CROSS_Y) + CUT_RIM, CUT_CROSS_Y)


def path_segments():
    out = []
    for _name, kind, half, points in PATHS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            out.append((ax, ay, bx, by, half, kind))
    return out
