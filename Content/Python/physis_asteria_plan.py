"""World plan for level 9, Asteria, the City of Hidden Stars, on Arche (GAME_ROADMAP.md "Level 9"; Tools/asteria/README.md
is the contract).

Pure Python (no numpy, no unreal): the terrain generator, the map art, the editor tools, the scenario and the logic
scripts all read their places from here, so a number is typed once. Metres, Unreal axes: x north, y east, z up.

Asteria lies on Arche's night side, in an old crater basin about 1.1 km long (north-south) and 0.8 km wide, ringed by
its rim's cliffs. The road comes in at the Moon Gate in the south (about 30 m), passes the House of Lamps, and crosses
the Rift, a crack in the basin floor from rim to rim, on the Moonbridge. North of it the city: the Star Market, the Moon
Pools stepping down in the west, the Lantern Galleries in the east, the Watch Rock in the north-east. The ground climbs
north along the Night Road to the Orrery's hill (about 62 m), where the Orrery stands: the First Ones' great
observatory, and the Vigil's Shroud in it.

The Night Within, Caedra's mind (the Inner Installation), is built in the same level, 1.6 km north of the Orrery, beyond
the rim: its rooms stand in a row along x.
"""
import math

HALF_X, HALF_Y = 640.0, 480.0     # the height grid's half extents
CELL = 2.0
TILES_X, TILES_Y = 4, 3           # terrain tiles of 320 x 320 m
WATER = 0.0                       # unused: the Moon Pools are sheets at their own heights (POOLS)
RIM = (566.0, 404.0)              # semi-axes of the walkable oval: beyond 0.93 of it the land climbs into the crater's rim
RIM_START, RIM_END, RIM_RISE = .93, 1.25, 150.0
MAP_HALF = 920.0                  # the pause menu's shared map frame

# ---------------------------------------------------------------- the ground

SOUTH_X, SOUTH_Z = -560.0, 30.0   # the Moon Gate's height
NORTH_X, NORTH_Z = 470.0, 62.0    # the Orrery's court


def rise_z(x):
    """The basin floor's height at x (before the paths, the Rift, the pools and the rocks)."""
    t = min(max((x - SOUTH_X) / (NORTH_X - SOUTH_X), 0.0), 1.0)
    return SOUTH_Z + (NORTH_Z - SOUTH_Z) * (t * t * (3 - 2 * t) * .55 + t * .45)


RISER = 12.0                      # the Sky Stair's rise


# ---------------------------------------------------------------- landmarks (x, y)
GATE = (-500.0, 0.0)              # the Moon Gate: the Divinity current's pool, where she arrives and leaves
GATE_STILL = (-484.0, 16.0)
HOUSE = (-290.0, -10.0)           # the House of Lamps: Aeon, Ithril and Wend
HOUSE_STILL = (-304.0, -28.0)
RIFT_X, RIFT_WAVE, RIFT_PERIOD = -150.0, 8.0, 95.0      # the Rift's centre line: x = RIFT_X + WAVE * sin(y / PERIOD + .6)
RIFT_FLOOR, RIFT_RIM = 8.0, 13.0                        # half width of its floor and of its rims (26 m across)
RIFT_DEPTH = 22.0                 # how far its floor lies under the rims
RIFT_CROSS_Y = 20.0               # the Moonbridge
RIFT_RAMP_Y = -260.0              # the ramp out of it, up the south side
MARKET = (-70.0, 0.0)             # the Star Market: Still Point where the ways part
POOLS_AT = (30.0, -250.0)         # the Moon Pools: stepped pools toward the west rim
POOLS_STILL = (-24.0, -150.0)
ISLAND = (64.0, -318.0)           # the far pool's island, where Ithe is Veiled; the restless causeway runs to it
GALLERIES = (40.0, 250.0)         # the Lantern Galleries
GALLERY_STILL = (-4.0, 170.0)
COURT = (66.0, 286.0)             # the Galleries' middle court: Corrah at her workshop
ROCK = (262.0, 316.0, 30.0, 12.0)   # the Watch Rock: centre, radius of its top, height above the ground
ROCK_STILL = (176.0, 240.0)
STAIR_BEARING = 225.0             # the Sky Stair (Kathodos's grand stair, 18 m, rising 12 m), sundered, on the rock's south-west face
STAIR_AT = (ROCK[0] + math.cos(math.radians(STAIR_BEARING)) * (ROCK[2] + 8.0), ROCK[1] + math.sin(math.radians(STAIR_BEARING)) * (ROCK[2] + 8.0))
STAIR_FOOT = (ROCK[0] + math.cos(math.radians(STAIR_BEARING)) * (ROCK[2] + 19.0), ROCK[1] + math.sin(math.radians(STAIR_BEARING)) * (ROCK[2] + 19.0))
STAIR_YAW = STAIR_BEARING - 180.0  # the stair's +x (uphill) toward the rock
HOLLIN = (266.0, 322.0)           # the old star-reader, Veiled on the rock's top
ROAD_SOUTH, ROAD_NORTH = 240.0, 366.0     # the Night Road under its arches, from the market's road to the Orrery's court
ROAD_STILL = (226.0, -10.0)
ORRERY = (440.0, 0.0)             # the Orrery's court: centre; its ring wall's radius below
COURT_WALL = 70.0
TOWER = (470.0, 0.0)              # the Orrery itself, at the court's north side
CAEDRA = (446.0, 0.0)             # Caedra, Veiled on the court before the Orrery's door
COURT_GATE = (ORRERY[0] - COURT_WALL, 0.0)
COURT_STILL = (ORRERY[0] - COURT_WALL + 12.0, 10.0)
HALL = (-330.0, 272.0)            # optional: the Hall of Charts
SEALED_SIT = (-420.0, -210.0)     # sealed vaults for abilities learned elsewhere (both open already)
SEALED_LINK = (-40.0, 330.0)

# The Moon Pools: (x, y, half x, half y, surface z above the local ground's level, yaw): stepped down westward.
POOLS = ((40.0, -200.0, 26.0, 16.0, -1.2, 8.0), (60.0, -244.0, 24.0, 18.0, -2.4, -6.0), (20.0, -270.0, 22.0, 14.0, -3.0, 14.0),
         (70.0, -306.0, 26.0, 22.0, -4.2, 0.0))
ISLAND_RADIUS = 7.0

# ---------------------------------------------------------------- the Night Within (Caedra's mind)

INNER_Z = 150.0                   # the islands' floor
INNER_KILL_Z = 60.0               # below this she has fallen: back to its Still Point
STUDY = (1500.0, 0.0)             # the reading room (her way in; the Night Within's Still Point)
STUDY_HALF = (7.0, 6.0, 3.0)
STAIR_IN = (1535.3, 0.0)          # the Stair of Lamps: a gallery 56 m long along x from the study's door
STAIR_HALF = (28.0, 2.4, 3.2)
ROOF_IN = (1610.0, 0.0, 44.0)     # the roof as she remembers it, open to the sky: centre and radius
NIGHT_IN = (1716.0, 0.0, 32.0)    # the night it fell, where the Averted waits: centre and radius
INNER_STILL = (1497.0, -2.0)

# ---------------------------------------------------------------- regions: name -> (x, y, radius, blend)
REGIONS = {
    'The Moon Gate': (-500.0, 0.0, 60.0, 30.0),
    'The Lamplit Way': (-400.0, 10.0, 70.0, 40.0),
    'The House of Lamps': (-290.0, -10.0, 60.0, 30.0),
    'The Hall of Charts': (-330.0, 272.0, 70.0, 30.0),
    'The Rift': (-150.0, 20.0, 50.0, 30.0),
    'The Star Market': (-70.0, 0.0, 70.0, 40.0),
    'The Moon Pools': (40.0, -250.0, 100.0, 40.0),
    'The Lantern Galleries': (40.0, 250.0, 100.0, 40.0),
    'The Watch Rock': (250.0, 310.0, 60.0, 30.0),
    'The Night Road': (300.0, 0.0, 70.0, 30.0),
    'The Orrery': (440.0, 0.0, 70.0, 20.0),
}

# ---------------------------------------------------------------- paths: (name, kind, half width, points)
# 'road' is paved (pale flagstones), 'trail' trodden dust. The generator levels them and keeps scatter off them.
PATHS = (
    ('Lamplit Way', 'road', 5.0, ((-492.0, 8.0), (-430.0, 24.0), (-360.0, 4.0), (-300.0, -8.0))),
    ('Rift Way', 'road', 4.0, ((-282.0, -4.0), (-240.0, -10.0), (-200.0, 4.0), (-170.0, RIFT_CROSS_Y))),
    ('Market Way', 'road', 4.0, ((-130.0, RIFT_CROSS_Y), (-100.0, 12.0), (-70.0, 0.0))),
    ('Night Road', 'road', 5.0, ((-70.0, 0.0), (60.0, -4.0), (160.0, 0.0), (ROAD_SOUTH, 0.0), (COURT_GATE[0] - 4.0, 0.0))),
    ('Pool Walk', 'trail', 3.0, ((-70.0, 0.0), (-40.0, -70.0), (-24.0, -150.0), (20.0, -184.0))),
    ('Gallery Walk', 'road', 3.5, ((-70.0, 0.0), (-30.0, 90.0), (-4.0, 170.0), (30.0, 230.0))),
    ('Rock Path', 'trail', 2.5, ((30.0, 230.0), (110.0, 236.0), (176.0, 240.0), STAIR_FOOT)),
    ('Hall Lane', 'trail', 2.5, ((-360.0, 4.0), (-370.0, 120.0), (-350.0, 220.0), (-332.0, 262.0))),
)

# Level ground: (x, y, radius, height or None for the floor's own height there).
PADS = (
    (GATE[0], GATE[1], 28.0, None), (HOUSE[0], HOUSE[1], 40.0, None), (MARKET[0], MARKET[1], 24.0, None),
    (POOLS_STILL[0], POOLS_STILL[1], 12.0, None), (GALLERY_STILL[0], GALLERY_STILL[1], 12.0, None), (ROCK_STILL[0], ROCK_STILL[1], 12.0, None),
    (HALL[0], HALL[1], 30.0, None), (GALLERIES[0], GALLERIES[1], 62.0, None), (ORRERY[0], ORRERY[1], COURT_WALL + 6.0, None),
    (ROAD_STILL[0], ROAD_STILL[1], 12.0, None),
)

# Where nothing is scattered (x, y, radius): set pieces the scenario stands up.
KEEP_CLEAR = (
    (GATE[0], GATE[1], 24.0), (GATE_STILL[0], GATE_STILL[1], 9.0), (HOUSE[0], HOUSE[1], 42.0), (MARKET[0], MARKET[1], 20.0),
    (POOLS_STILL[0], POOLS_STILL[1], 12.0), (GALLERY_STILL[0], GALLERY_STILL[1], 10.0), (GALLERIES[0], GALLERIES[1], 58.0),
    (ROCK_STILL[0], ROCK_STILL[1], 10.0), (ROCK[0], ROCK[1], ROCK[2] + 26.0), (ORRERY[0], ORRERY[1], COURT_WALL + 12.0),
    (ROAD_STILL[0], ROAD_STILL[1], 10.0), (HALL[0], HALL[1], 34.0), (SEALED_SIT[0], SEALED_SIT[1], 12.0), (SEALED_LINK[0], SEALED_LINK[1], 12.0),
    (ISLAND[0], ISLAND[1], ISLAND_RADIUS + 4.0),
) + tuple((x, y, max(hx, hy) + 6.0) for x, y, hx, hy, _, _ in POOLS)
# Where the Shroud lies heaviest (x, y, radius): the ground is stained a deep violet; it clears when the Shroud lifts.
SCAR = ((ORRERY[0], ORRERY[1], 160.0), (RIFT_X, RIFT_CROSS_Y, 50.0), (300.0, 0.0, 70.0), (COURT[0], COURT[1], 40.0), (ROCK[0], ROCK[1], 40.0))


def rim(x, y):
    """How far out of the basin a point is: 1 on the walkable oval's edge."""
    return math.hypot(x / RIM[0], y / RIM[1])


def rift_x(y):
    return RIFT_X + RIFT_WAVE * math.sin(y / RIFT_PERIOD + .6)


def in_rift(x, y, pad=0.0):
    return abs(x - rift_x(y)) < RIFT_RIM + pad


def in_pool(x, y, pad=0.0):
    for px, py, hx, hy, _, yaw in POOLS:
        a = math.radians(yaw)
        lx, ly = (x - px) * math.cos(a) + (y - py) * math.sin(a), -(x - px) * math.sin(a) + (y - py) * math.cos(a)
        if abs(lx) < hx + pad and abs(ly) < hy + pad:
            return True
    return False


def on_rock(x, y, pad=0.0):
    return math.hypot(x - ROCK[0], y - ROCK[1]) < ROCK[2] + 8.0 + pad


def pool_surface(k):
    x = POOLS[k][0]
    return rise_z(x) + POOLS[k][4]


ROCK_TOP = rise_z(ROCK[0]) + ROCK[3]
STAIR_Z = ROCK_TOP - RISER        # the stair's foot stands on a pad at this height

BRIDGE_SOUTH = (rift_x(RIFT_CROSS_Y) - RIFT_RIM, RIFT_CROSS_Y)
BRIDGE_NORTH = (rift_x(RIFT_CROSS_Y) + RIFT_RIM, RIFT_CROSS_Y)


def path_segments():
    out = []
    for _name, kind, half, points in PATHS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            out.append((ax, ay, bx, by, half, kind))
    return out
