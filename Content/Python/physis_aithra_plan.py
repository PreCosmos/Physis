"""World plan for level 12, Aithra, the City Under the Storm (GAME_ROADMAP.md "Level 12"; Tools/aithra/README.md is the contract).

Pure Python (no numpy, no unreal): the terrain generator, the map art, the editor tools, the scenario and the logic
scripts all read their places from here, so a number is typed once. Metres, Unreal axes: x north, y east, z up.

Aithra is a First Ones' hill city on Arche, in a high valley about 1.1 km long (north-south) and 0.8 km wide, ringed by
black crags. For eleven years the Vigil's storm, the Mantle, has stood over it. The current lands her at the Lee, a
sheltered court on the south rise (about 46 m); the Rain Road runs down into Lower Aithra and on north to the Spate, a
gorge the storm's runoff has cut across the valley from crag to crag. North of it the Parting; the Mirror Court (the
old forum, a hand deep in rain) in the west with the first Anchor in its Cistern, the Theatre of Winds in the eastern
hills with the second Anchor on its stage, the Chime Court in the north-east with the third. The ground climbs north
through the Field of Rods to the Eye (about 50 m): the ward ring, the calm court inside it, and the Spire, whose Crown
holds the storm up.
"""
import math

HALF_X, HALF_Y = 640.0, 480.0     # the height grid's half extents
CELL = 2.0
TILES_X, TILES_Y = 4, 3           # terrain tiles of 320 x 320 m
RIM = (566.0, 404.0)              # semi-axes of the walkable oval: beyond 0.93 of it the land climbs into the crags
RIM_START, RIM_END, RIM_RISE = .93, 1.22, 120.0
MAP_HALF = 920.0                  # the pause menu's shared map frame

# ---------------------------------------------------------------- the light (author, 2026-11-22: realistic, storm and rain)
# While the Mantle stands the sun is only a paler place in the overcast; when it opens, a low sun comes in under the
# cloud from the west-south-west.
SUN_ELEVATION = 40.0              # degrees above the horizon, behind the overcast
SUN_BEARING = 200.0               # degrees from north toward east
CLEAR_ELEVATION = 26.0            # the sun that comes through when the Mantle opens
CLEAR_BEARING = 238.0
WIND_BEARING = 250.0              # the rain drives from the west-south-west


def sun_dir(elevation=None, bearing=None):
    """Unit vector from the ground toward the sun (x north, y east, z up)."""
    e = math.radians(SUN_ELEVATION if elevation is None else elevation)
    b = math.radians(SUN_BEARING if bearing is None else bearing)
    return (math.cos(e) * math.cos(b), math.cos(e) * math.sin(b), math.sin(e))


# ---------------------------------------------------------------- the ground

SOUTH_X, SOUTH_Z = -560.0, 46.0   # the Lee's rise
TOWN_Z = 32.0                     # Lower Aithra and the valley's middle
NORTH_X, NORTH_Z = 330.0, 50.0    # the Eye's hill
COURT_Z = 27.0                    # the Mirror Court's paving (flat)
COURT_WATER = .05                 # the rain standing on it


def _sstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def rise_z(x):
    """The valley floor's height at x (before the court, the Spate, the theatre, the hills and the rim)."""
    down = SOUTH_Z + (TOWN_Z - SOUTH_Z) * _sstep(SOUTH_X, -330.0, x)
    return down + (NORTH_Z - TOWN_Z) * _sstep(110.0, NORTH_X, x)


# ---------------------------------------------------------------- landmarks (x, y)
LEE = (-500.0, 0.0)               # the Divinity current's pool in the Lee's court: she arrives and leaves here
LEE_STILL = (-484.0, 16.0)
TOWN = (-300.0, -22.0)            # Lower Aithra: the square, on the Rain Road
TOWN_STILL = (-286.0, 6.0)
HALL = (-262.0, 42.0)             # the Hearth Hall (Vaelun, Pell)
PORCH = (-318.0, -64.0)           # the sky-readers' porch (Oreth)
STONE_TOWN = (-292.0, -6.0)       # the first of the Mantle's voice-stones: Sarel, the Sky-warden
BELL_HOUSE = (-326.0, 58.0)       # the storm bell's house (a landmark)

# The Spate: the gorge eleven years of runoff cut. Centre line x = SPATE_X + WAVE * sin(y / PERIOD + .4).
SPATE_X, SPATE_WAVE, SPATE_PERIOD = -150.0, 6.0, 80.0
SPATE_FLOOR, SPATE_RIM = 7.0, 11.0  # half width of its bed and of its rims (22 m across)
SPATE_DEPTH = 14.0                # how far its bed lies under the ground beside it
SPATE_WATER = .45                 # the torrent's depth over the bed
BRIDGE_Y = -30.0                  # where the Rain Road's bridge stood (it stands only in the past: Trace Reading)
SPATE_RAMP_Y = 250.0              # the steps out of its bed, up the south wall (they lead only south)

PARTING = (-80.0, 0.0)            # the Parting: Still Point where the ways part
STONE_PARTING = (-70.0, 14.0)

# The Mirror Court: the old forum, an ellipse of paving in the west of the valley, a hand deep in rain.
COURT = (-40.0, -250.0)
COURT_R = (250.0, 135.0)          # semi-axes (x, y)
SHORE = 22.0                      # the steps' width round the ellipse
CISTERN = (-10.0, -190.0)         # the great cistern, and the first Anchor on its island
CISTERN_R, CISTERN_DEPTH = 22.0, 12.0   # its rim radius; its floor this far under the paving
CISTERN_RAMP_BEARING = 225.0      # whoever falls in walks out up its south-west side
ANCHOR_R = 6.0                    # the island in the cistern's middle (its top at COURT_Z + WALK_UP)
WALK_UP = 3.0                     # the Cistern Walk stands this far over the paving
WALK_SHORE = (CISTERN[0], -112.0)  # the walk runs from the court's east steps west to the cistern
COURT_STILL = (-30.0, -96.0)

# The Theatre of Winds: a stepped bowl in the eastern hills; the second Anchor on its stage.
THEATRE = (70.0, 300.0)
THEATRE_R = 72.0                  # its rim's radius
THEATRE_RIM_Z = 36.0              # the terrace it is cut into (the hills are cut back to it)
BENCH, BENCHES = 6.0, 4           # four tiers of 6 m: its stage lies 24 m under the rim
THEATRE_FLOOR_R = 22.0
THEATRE_STILL = (-10.0, 196.0)
THEATRE_STAIR_BEARING = 225.0     # the grand stair down from the rim, on the bowl's south-west side
THEATRE_RAMP_BEARING = 160.0      # the head of the players' ramp, which winds down round the tiers
HILLS_Y, HILLS_Z = 200.0, 14.0    # east of y 200 the ground rises up to 14 m more toward the rim

# The Chime Court: the third Anchor under the Chime Hall; its ground line ran to the Earthing Basin.
CHIMES = (160.0, 190.0)
CHIME_HALL = (178.0, 214.0)       # the Chime Hall (22 x 14 m, its long side along CHIME_HALL_YAW); the Anchor in it
CHIME_HALL_YAW = 140.0
RELAY = (128.0, 256.0)            # the Listening Column: the relay
EARTH = (112.0, 214.0)            # the Earthing Basin: the socket the Anchor's charge goes to ground in (45 m from the column)
CHIMES_STILL = (100.0, 120.0)
CHIME_LINE = (150.0, 232.0)       # where the ground line is read (Trace Reading), between the hall and the column

# The Field of Rods and the Eye.
SPIRE = (330.0, 0.0)              # the Spire's middle, in the Eye
RING_R = 42.0                     # the ward ring
GATE = (SPIRE[0] - RING_R, 0.0)   # the Eye's gate (south), veiled while any Anchor holds
RODS_STILL = (170.0, -24.0)
RODS_R = (58.0, 236.0)            # the rods stand in rings between these radii from the Spire
EYE_R = 30.0                      # the calm court inside the ring
PIT_R = 5.0                       # the Bolt's hearth under the Spire
LEG = 12.0                        # the Spire's ribs stand at (SPIRE +- LEG, +- LEG)
DECKS = (12.0, 24.0, 36.0, 48.0)  # the Spire's galleries over the Eye's floor
CROWN = 60.0                      # the Crown's gallery
CROWN_TOP = 66.0                  # the Crown's ring: the Bolt comes down from here
KEEP = (SPIRE[0] + 40.0, 0.0)     # the Keeper's Room in the ring's north wall (Sarel); its door faces south
LIFT = (SPIRE[0] + 4.0, LEG + 4.5)  # the lift-stone on the Spire's east side, ground to the Crown

# The stair up the Spire's west face, outside its ribs: switchback flights of Halcyon's SM_HN_Flight (9.4 m run, 6 m
# rise, foot at its -x end, top landing flush with its +x end, sides open so a switchback steps across). In each
# section lane A climbs south from the gallery's landing to a mid-landing, lane B climbs north from it to the next
# gallery's landing, which joins that gallery through the Spire's west face.
FLIGHT_RUN, FLIGHT_RISE = 9.4, 6.0
STAIR_X1 = SPIRE[0] + 1.0                        # the flights' north ends (the gallery landings stand north of this)
LANE_A, LANE_B = -LEG - 2.6, -LEG - 5.4          # their y (each flight 2.6 m wide)
LANDING = (STAIR_X1, STAIR_X1 + 3.0, LANE_B - 1.5, -LEG - .3)                          # x0, x1, y0, y1 of a gallery's landing
MID = (STAIR_X1 - FLIGHT_RUN - 3.0, STAIR_X1 - FLIGHT_RUN, LANE_B - 1.5, -LEG - .3)     # the mid-landings, half a section up


def flight(section, lane):
    """(pivot x, pivot y, base z over the Eye's floor, yaw) of the Spire stair's flight in `section` (0: the ground to
    the first gallery ... 4: the fourth gallery to the Crown), `lane` 'A' (south-bound, from the gallery) or 'B'
    (north-bound, to the next gallery). The pivot is the flight's middle along its run, at its foot's height."""
    base = (0.0,) + DECKS
    if lane == 'A':
        return (STAIR_X1 - FLIGHT_RUN / 2, LANE_A, base[section], 180.0)
    return (STAIR_X1 - FLIGHT_RUN / 2, LANE_B, base[section] + FLIGHT_RISE, 0.0)


def spire_levels():
    return (0.0,) + DECKS + (CROWN,)


# The Sky-readers' Loggia: optional, on the court's old south-west steps, south of the Spate.
LOGGIA = (-286.0, -318.0)
ECHO_SPOTS = ((-262.0, -214.0, 300.0), (-300.0, -286.0, 30.0), (-252.0, -352.0, 250.0))   # the kite steps, the singer's stone, the terrace
LOGGIA_STILL = (-276.0, -170.0)
SEALED_LINK = (-420.0, -170.0)    # sealed vaults for abilities learned elsewhere (both open already)
SEALED_NOTE = (40.0, 140.0)

# ---------------------------------------------------------------- regions: name -> (x, y, radius, blend)
REGIONS = {
    'The Lee': (-500.0, 0.0, 60.0, 30.0),
    'The Rain Road': (-410.0, 10.0, 70.0, 40.0),
    'Lower Aithra': (-296.0, -10.0, 80.0, 30.0),
    'The Loggia': (-280.0, -290.0, 80.0, 30.0),
    'The Spate': (-150.0, -30.0, 50.0, 30.0),
    'The Parting': (-80.0, 0.0, 60.0, 40.0),
    'The Mirror Court': (-20.0, -230.0, 140.0, 40.0),
    'The Theatre of Winds': (70.0, 300.0, 90.0, 30.0),
    'The Chime Court': (160.0, 190.0, 80.0, 30.0),
    'The Field of Rods': (200.0, -40.0, 120.0, 40.0),
    'The Eye': (330.0, 0.0, 60.0, 20.0),
}

# ---------------------------------------------------------------- paths: (name, kind, half width, points)
# 'road' is the First Ones' paved way (pale flagstones), 'track' a trodden path; the generator levels them and keeps
# scatter off them.


def spate_x(y):
    return SPATE_X + SPATE_WAVE * math.sin(y / SPATE_PERIOD + .4)


PATHS = (
    ('Rain Road', 'road', 4.5, ((-492.0, 8.0), (-440.0, 20.0), (-380.0, 6.0), (-330.0, -14.0), (-300.0, -22.0), (-250.0, -30.0),
                                (-200.0, -30.0), (spate_x(BRIDGE_Y) - SPATE_RIM - 2.0, BRIDGE_Y))),
    ('Parting Road', 'road', 4.5, ((spate_x(BRIDGE_Y) + SPATE_RIM + 2.0, BRIDGE_Y), (-112.0, -18.0), (-80.0, 0.0))),
    ('Spire Road', 'road', 5.0, ((-80.0, 0.0), (20.0, -6.0), (120.0, -10.0), (200.0, -6.0), (GATE[0] - 3.0, 0.0))),
    ('Hall Lane', 'track', 3.0, ((-300.0, -22.0), (-282.0, 14.0), (-262.0, 38.0))),
    ('Porch Lane', 'track', 2.5, ((-300.0, -22.0), (-312.0, -50.0), (-318.0, -60.0))),
    ('Loggia Path', 'track', 2.5, ((-330.0, -14.0), (-300.0, -110.0), (-280.0, -170.0), (-284.0, -296.0))),
    ('Court Path', 'track', 2.5, ((-80.0, 0.0), (-60.0, -60.0), (-30.0, -96.0), (WALK_SHORE[0], WALK_SHORE[1] + 8.0))),
    ('Theatre Path', 'track', 3.0, ((-80.0, 0.0), (-50.0, 100.0), (-10.0, 196.0), (20.0, 236.0))),
    ('Chime Path', 'track', 3.0, ((20.0, -6.0), (60.0, 60.0), (100.0, 120.0), (140.0, 170.0))),
)

# Level ground: (x, y, radius, height or None for the floor's own height there).
PADS = (
    (LEE[0], LEE[1], 28.0, None), (TOWN[0], TOWN[1], 44.0, None), (HALL[0], HALL[1], 22.0, None),
    (PORCH[0], PORCH[1], 16.0, None), (PARTING[0], PARTING[1], 24.0, None), (COURT_STILL[0], COURT_STILL[1], 12.0, None),
    (THEATRE_STILL[0], THEATRE_STILL[1], 12.0, None), (CHIMES[0], CHIMES[1], 44.0, None), (CHIMES_STILL[0], CHIMES_STILL[1], 12.0, None),
    (RODS_STILL[0], RODS_STILL[1], 12.0, None), (SPIRE[0], SPIRE[1], RING_R + 8.0, rise_z(SPIRE[0])), (LOGGIA[0], LOGGIA[1], 20.0, None),
    (LOGGIA_STILL[0], LOGGIA_STILL[1], 10.0, None), (SEALED_LINK[0], SEALED_LINK[1], 10.0, None), (SEALED_NOTE[0], SEALED_NOTE[1], 10.0, None),
    (EARTH[0], EARTH[1], 10.0, None), (RELAY[0], RELAY[1], 10.0, None), (BELL_HOUSE[0], BELL_HOUSE[1], 12.0, None),
)

# Where nothing is scattered (x, y, radius): set pieces the scenario stands up.
KEEP_CLEAR = (
    (LEE[0], LEE[1], 34.0), (LEE_STILL[0], LEE_STILL[1], 9.0), (TOWN[0], TOWN[1], 30.0), (HALL[0], HALL[1], 24.0),
    (PORCH[0], PORCH[1], 16.0), (PARTING[0], PARTING[1], 22.0), (COURT_STILL[0], COURT_STILL[1], 10.0), (THEATRE_STILL[0], THEATRE_STILL[1], 10.0),
    (CHIMES[0], CHIMES[1], 46.0), (CHIMES_STILL[0], CHIMES_STILL[1], 10.0), (RODS_STILL[0], RODS_STILL[1], 12.0), (SPIRE[0], SPIRE[1], RING_R + 12.0),
    (LOGGIA[0], LOGGIA[1], 24.0), (LOGGIA_STILL[0], LOGGIA_STILL[1], 9.0), (SEALED_LINK[0], SEALED_LINK[1], 12.0),
    (SEALED_NOTE[0], SEALED_NOTE[1], 12.0), (CISTERN[0], CISTERN[1], CISTERN_R + 12.0), (WALK_SHORE[0], (WALK_SHORE[1] + CISTERN[1]) / 2, 40.0),
    (BELL_HOUSE[0], BELL_HOUSE[1], 12.0), (RELAY[0], RELAY[1], 8.0), (EARTH[0], EARTH[1], 9.0), (CHIME_LINE[0], CHIME_LINE[1], 8.0),
) + tuple((x, y, 12.0) for x, y, _yaw in ECHO_SPOTS)

# The charged ground (x, y, radius): where the Mantle is anchored the ground's seams show violet. It drains at the end.
CHARGED = ((CISTERN[0], CISTERN[1], 70.0), (THEATRE[0], THEATRE[1], 60.0), (CHIME_HALL[0], CHIME_HALL[1], 50.0), (SPIRE[0], SPIRE[1], 90.0),
           (spate_x(BRIDGE_Y), BRIDGE_Y, 40.0))


def rim(x, y):
    """How far out of the valley a point is: 1 on the walkable oval's edge."""
    return math.hypot(x / RIM[0], y / RIM[1])


def in_spate(x, y, pad=0.0):
    return abs(x - spate_x(y)) < SPATE_RIM + pad


def court(x, y):
    """How far into the Mirror Court a point is: 1 on the ellipse's edge, 0 at its middle."""
    return math.hypot((x - COURT[0]) / COURT_R[0], (y - COURT[1]) / COURT_R[1])


def in_court(x, y, pad=0.0):
    return math.hypot((x - COURT[0]) / (COURT_R[0] + pad), (y - COURT[1]) / (COURT_R[1] + pad)) < 1.0


def in_cistern(x, y, pad=0.0):
    return math.hypot(x - CISTERN[0], y - CISTERN[1]) < CISTERN_R + pad


def in_theatre(x, y, pad=0.0):
    return math.hypot(x - THEATRE[0], y - THEATRE[1]) < THEATRE_R + pad


def in_ring(x, y, pad=0.0):
    return math.hypot(x - SPIRE[0], y - SPIRE[1]) < RING_R + pad


def hills(y):
    """How much the eastern hills raise the floor at y."""
    return HILLS_Z * _sstep(HILLS_Y, 380.0, y)


def theatre_depth(x, y):
    """How far under the rim the theatre's tiers lie at (x, y), 0 outside it."""
    d = math.hypot(x - THEATRE[0], y - THEATRE[1])
    if d >= THEATRE_R:
        return 0.0
    if d <= THEATRE_FLOOR_R:
        return BENCH * BENCHES
    step = (THEATRE_R - THEATRE_FLOOR_R) / BENCHES
    return BENCH * min(BENCHES, int((THEATRE_R - d) / step) + 1)


def polar(c, bearing, r):
    """(x, y): r metres from c along a bearing (degrees from north toward east)."""
    b = math.radians(bearing)
    return (c[0] + math.cos(b) * r, c[1] + math.sin(b) * r)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


EYE_Z = rise_z(SPIRE[0])          # the Eye's floor (a true plane: PADS)
CISTERN_ISLAND_Z = COURT_Z + WALK_UP
# The theatre's grand stair: two of Kathodos's SM_AN_Stair (18 m run, 12 m rise, foot at its -x end, solid beneath), one
# below the other on the stair bearing: from the rim to the second tier, and from there to the stage. Each is (its
# pivot's distance from the theatre's middle, how far its foot lies under the rim).
THEATRE_STAIRS = ((THEATRE_R - 9.0, 12.0), (42.0, 24.0))


def path_segments():
    out = []
    for _name, kind, half, points in PATHS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            out.append((ax, ay, bx, by, half, kind))
    return out
