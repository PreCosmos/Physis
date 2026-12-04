"""World plan for level 13, Fallow, the City Given Back (GAME_ROADMAP.md "Level 13"; Tools/fallow/README.md is the contract).

Pure Python (no numpy, no unreal): the terrain generator, the map art, the editor tools, the scenario and the logic
scripts all read their places from here, so a number is typed once. Metres, Unreal axes: x north, y east, z up.

Fallow was the Just's capital on Earth, in a basin about 1.1 km long (north-south) and 0.8 km wide, ringed by wooded
hills. Eleven years ago its high command went under the Assembly and had the city cleared; eleven springs have grown
over it. The current lands her at the Verge, a slip road on the south rise (about 40 m); the Parkway runs down into
Orchard Square (the returners' camp) and on north to the Cut, the city's canal, whose bridges were blown. North of it
the Crossing; the Lido in Founders' Park in the west with the first Repeater on its Rock, the Bowl in the eastern hills
with the second on its stage, Central Station's cutting in the north-east with the third on the signal cabin; the Mast
on Exchange Square in the west-north-west. The ground climbs north up Capitol Avenue to the Close (about 42 m): the
Assembly's walled precinct, and under the Assembly the Redoubt.
"""
import math

HALF_X, HALF_Y = 640.0, 480.0     # the height grid's half extents
CELL = 2.0
TILES_X, TILES_Y = 4, 3           # terrain tiles of 320 x 320 m
RIM = (566.0, 404.0)              # semi-axes of the walkable oval: beyond 0.93 of it the land climbs into the hills
RIM_START, RIM_END, RIM_RISE = .93, 1.25, 85.0
MAP_HALF = 920.0                  # the pause menu's shared map frame

# ---------------------------------------------------------------- the light (author, 2026-11-23: an overgrown ruin, bright spring)
# Late morning after a night's rain: a clear sun in the south-south-east, fair-weather cloud, wet leaves.
SUN_ELEVATION = 56.0              # degrees above the horizon
SUN_BEARING = 152.0               # degrees from north toward east
WIND_BEARING = 235.0              # the blossom drifts from the south-west


def sun_dir(elevation=None, bearing=None):
    """Unit vector from the ground toward the sun (x north, y east, z up)."""
    e = math.radians(SUN_ELEVATION if elevation is None else elevation)
    b = math.radians(SUN_BEARING if bearing is None else bearing)
    return (math.cos(e) * math.cos(b), math.cos(e) * math.sin(b), math.sin(e))


# ---------------------------------------------------------------- the ground

SOUTH_X, SOUTH_Z = -560.0, 40.0   # the Verge's rise
TOWN_Z = 30.0                     # Orchard Square and the basin's middle
NORTH_X, NORTH_Z = 340.0, 42.0    # Capitol Hill
HILLS_Y, HILLS_Z = 200.0, 10.0    # east of y 200 the ground rises up to 10 m more toward the rim


def _sstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def rise_z(x):
    """The basin floor's height at x (before the cutting, the Cut, the Lido, the Bowl, the hills and the rim)."""
    down = SOUTH_Z + (TOWN_Z - SOUTH_Z) * _sstep(SOUTH_X, -330.0, x)
    return down + (NORTH_Z - TOWN_Z) * _sstep(110.0, NORTH_X, x)


def hills(y):
    """How much the eastern hills raise the floor at y."""
    return HILLS_Z * _sstep(HILLS_Y, 380.0, y)


# ---------------------------------------------------------------- landmarks (x, y)
VERGE = (-500.0, 40.0)            # the Divinity current's pool on the old slip road: she arrives and leaves here
VERGE_STILL = (-484.0, 56.0)
SQUARE = (-300.0, 24.0)           # Orchard Square: the returners' camp, on the Parkway
SQUARE_STILL = (-286.0, 48.0)
DEPOT = (-262.0, -34.0)           # the old tram depot (Cassian, Maren)
ORCHARD = (-322.0, 84.0)          # the square's orchard (Tiller)
HORN_SQUARE = (-292.0, 38.0)      # the first of the Assembly's public-address horns: Marshal Roth
KIOSK = (-336.0, -40.0)           # the seed kiosk, latticed by the Order (Tiller's request)

# The Cut: the city's canal, a concrete channel straight across the basin. Centre line x = CUT_X + WAVE * sin(y / PERIOD + .4).
CUT_X, CUT_WAVE, CUT_PERIOD = -150.0, 2.5, 140.0
CUT_FLOOR, CUT_RIM = 8.0, 11.0    # half width of its bed and of its rims (22 m across)
CUT_DEPTH = 9.0                   # how far its bed lies under the ground beside it
CUT_WATER = .5                    # the stream's depth over the bed
TRAM_Y = 24.0                     # where the tramway's bridge stood: its middle pier still stands (Resonance Link)
PIER_TOP = 3.0                    # the pier's top is a square this wide, level with the banks
CUT_STEPS_Y = -250.0              # the steps out of its bed, up the south wall (they lead only south)

CROSSING = (-80.0, 14.0)          # the Crossing: Still Point where the ways part
HORN_CROSSING = (-70.0, 30.0)

# The Lido: the city's open-air pool in Founders' Park, drained; the first Repeater on the Rock in its middle.
LIDO = (-30.0, -220.0)
LIDO_R, LIDO_DEPTH = 22.0, 8.0    # its rim radius; its floor this far under the ground beside it
LIDO_RAMP_BEARING = 200.0         # whoever falls in walks out up its south-south-west side
ROCK_R = 6.0                      # the Rock (its top level with the pool's rim)
LIDO_BRIDGE_BEARING = 90.0        # the footbridge ran from the pool's east rim to the Rock (it stands only in the past)
LIDO_STILL = (-40.0, -150.0)
PARK_R = 70.0                     # Founders' Park: meadow, no buildings, within this of the Lido

# The Bowl: the city's concert bowl, cut into the eastern hills; the second Repeater on its stage.
BOWL = (60.0, 290.0)
BOWL_R = 64.0                     # its rim's radius
BOWL_RIM_Z = 36.0                 # the terrace it is cut into (the hills are cut back to it)
TIER, TIERS = 5.0, 4              # four tiers of 5 m: its stage lies 20 m under the rim
BOWL_FLOOR_R = 20.0
BOWL_STILL = (-10.0, 196.0)
BOWL_STAIR_BEARING = 225.0        # the grand stair down from the rim, on the bowl's south-west side
BOWL_RAMP_BEARING = 160.0         # the head of the stagehands' ramp, which winds down round the tiers
# The grand stair: two SM_FN_BowlStair (20 m run, 10 m rise, foot at its -x end, solid beneath), one below the other on
# the stair bearing. Each is (its pivot's distance from the bowl's middle, how far its foot lies under the rim).
BOWL_STAIRS = ((BOWL_R - 10.0, 10.0), (BOWL_R - 32.0, 20.0))
STAGE_FEED = (60.0, 290.0)        # the Repeater on the stage: the source of its feed
BOWL_RELAY = (16.0, 238.0)        # the lighting mast on the rim: the relay
BOWL_EARTH = (-8.0, 250.0)        # the old tram feeder's earthing post: the socket (within 45 m of the relay)

# Central Station: the tracks lie in a cutting; the third Repeater on the signal cabin in its middle.
CUTTING = (190.0, 162.0)          # the cutting: an ellipse of flat ground under the street
CUTTING_R = (100.0, 44.0)         # semi-axes (x, y)
CUTTING_Z = 28.5                  # its floor (flat)
SHORE = 10.0                      # the embankment's width round the ellipse
WALK_UP = 4.5                     # the signal bridge's deck stands this far over the cutting's floor (level with the street)
CABIN = (200.0, 162.0)            # the signal cabin: a deck on a drum, in the cutting's middle
CABIN_R = 6.0
WALK_SHORE = (200.0, 104.0)       # the signal bridge runs from the street here east to the cabin
WALK_SECTIONS = 3                 # of 12 m; then the fallen span (16 m, Reweave) to the cabin's deck
SHED = (128.0, 162.0)             # the train shed over the cutting's south end (a landmark; open below)
STATION_STILL = (160.0, 84.0)
CABIN_Z = CUTTING_Z + WALK_UP

# The Mast on Exchange Square: the Cipher's aerial. Its four horns hold the Close's shutter down.
MAST = (150.0, -150.0)
MAST_PAD = 30.0
MAST_STILL = (112.0, -112.0)
LEG = 12.0                        # the Mast's legs stand at (MAST +- LEG, +- LEG)
DECKS = (12.0, 24.0, 36.0, 48.0)  # the Mast's galleries over its footing
CROWN = 60.0                      # the Crown's gallery: the four horns
CROWN_TOP = 66.0
LIFT = (MAST[0] + 4.0, MAST[1] + LEG + 4.5)   # the service lift on the Mast's east side, ground to the Crown

# The stair up the Mast's west face, outside its legs: switchback flights of Halcyon's SM_HN_Flight (9.4 m run, 6 m
# rise, foot at its -x end, top landing flush with its +x end, sides open so a switchback steps across). In each
# section lane A climbs south from the gallery's landing to a mid-landing, lane B climbs north from it to the next
# gallery's landing, which joins that gallery through the Mast's west face.
FLIGHT_RUN, FLIGHT_RISE = 9.4, 6.0
STAIR_X1 = MAST[0] + 1.0                                # the flights' north ends (the gallery landings stand north of this)
LANE_A, LANE_B = MAST[1] - LEG - 2.6, MAST[1] - LEG - 5.4   # their y (each flight 2.6 m wide)
LANDING = (STAIR_X1, STAIR_X1 + 3.0, LANE_B - 1.5, MAST[1] - LEG - .3)                          # x0, x1, y0, y1 of a gallery's landing
MID = (STAIR_X1 - FLIGHT_RUN - 3.0, STAIR_X1 - FLIGHT_RUN, LANE_B - 1.5, MAST[1] - LEG - .3)     # the mid-landings, half a section up


def flight(section, lane):
    """(pivot x, pivot y, base z over the Mast's footing, yaw) of the Mast stair's flight in `section` (0: the ground to
    the first gallery ... 4: the fourth gallery to the Crown), `lane` 'A' (south-bound, from the gallery) or 'B'
    (north-bound, to the next gallery). The pivot is the flight's middle along its run, at its foot's height."""
    base = (0.0,) + DECKS
    if lane == 'A':
        return (STAIR_X1 - FLIGHT_RUN / 2, LANE_A, base[section], 180.0)
    return (STAIR_X1 - FLIGHT_RUN / 2, LANE_B, base[section] + FLIGHT_RISE, 0.0)


def mast_levels():
    return (0.0,) + DECKS + (CROWN,)


# The Close: the Assembly's walled precinct on Capitol Hill.
CLOSE = (340.0, 0.0)              # the middle of the court inside the wall
RING_R = 44.0                     # the precinct wall
GATE = (CLOSE[0] - RING_R, 0.0)   # the Close's gate (south), shuttered while the Mast's horns sound
COURT_R = 30.0                    # the paved court inside the wall (the Adjutant's ground)
ASSEMBLY = (CLOSE[0] + 40.0, 0.0)  # the Assembly's hall in the precinct's north wall; its door faces south
CLOSE_STILL = (236.0, -18.0)      # Capitol Avenue's Still Point
HORN_GATE = (GATE[0] - 10.0, 9.0)
HORN_COURT = (CLOSE[0] - 18.0, 20.0)

# The Clockhouse: optional, in the old quarter south-west of the square, south of the Cut.
CLOCKHOUSE = (-290.0, -300.0)
ECHO_SPOTS = ((-250.0, -190.0, 300.0), (-306.0, -262.0, 30.0), (-246.0, -340.0, 250.0))   # the market, the tram stop, the school gate
CLOCK_STILL = (-270.0, -150.0)
SEALED_LINK = (-420.0, -150.0)    # sealed vaults for abilities learned elsewhere (both open already)
SEALED_NOTE = (40.0, 130.0)

# ---------------------------------------------------------------- regions: name -> (x, y, radius, blend)
REGIONS = {
    'The Verge': (-500.0, 40.0, 60.0, 30.0),
    'The Parkway': (-410.0, 34.0, 70.0, 40.0),
    'Orchard Square': (-296.0, 24.0, 80.0, 30.0),
    'The Old Quarter': (-280.0, -270.0, 90.0, 30.0),
    'The Cut': (-150.0, 24.0, 50.0, 30.0),
    'The Crossing': (-80.0, 14.0, 60.0, 40.0),
    'Founders\' Park': (-30.0, -210.0, 110.0, 40.0),
    'The Bowl': (60.0, 290.0, 90.0, 30.0),
    'Central Station': (180.0, 150.0, 100.0, 30.0),
    'Exchange Square': (150.0, -150.0, 70.0, 30.0),
    'Capitol Avenue': (230.0, -10.0, 70.0, 40.0),
    'The Close': (340.0, 0.0, 60.0, 20.0),
}

# ---------------------------------------------------------------- paths: (name, kind, half width, points)
# 'road' is a city street (cracked asphalt, grass in the cracks), 'track' a path trodden through the growth; the
# generator levels them and keeps scatter off them.


def cut_x(y):
    return CUT_X + CUT_WAVE * math.sin(y / CUT_PERIOD + .4)


PATHS = (
    ('Parkway', 'road', 5.5, ((-492.0, 46.0), (-440.0, 56.0), (-380.0, 44.0), (-330.0, 30.0), (-300.0, 24.0), (-250.0, 22.0),
                              (-200.0, 24.0), (cut_x(TRAM_Y) - CUT_RIM - 2.0, TRAM_Y))),
    ('Tram Street', 'road', 5.0, ((cut_x(TRAM_Y) + CUT_RIM + 2.0, TRAM_Y), (-112.0, 20.0), (-80.0, 14.0))),
    ('Capitol Avenue', 'road', 6.0, ((-80.0, 14.0), (20.0, 4.0), (120.0, -4.0), (200.0, -6.0), (GATE[0] - 3.0, 0.0))),
    ('Depot Lane', 'track', 3.0, ((-300.0, 24.0), (-282.0, -6.0), (-262.0, -30.0))),
    ('Orchard Walk', 'track', 2.5, ((-300.0, 24.0), (-312.0, 58.0), (-322.0, 78.0))),
    ('Kiosk Lane', 'track', 2.5, ((-300.0, 24.0), (-320.0, -10.0), (-334.0, -34.0))),
    ('Old Quarter Lane', 'track', 2.5, ((-330.0, 30.0), (-306.0, -90.0), (-270.0, -150.0), (-286.0, -280.0))),
    ('Park Path', 'track', 2.5, ((-80.0, 14.0), (-64.0, -70.0), (-40.0, -150.0), (LIDO[0], LIDO[1] + LIDO_R + 10.0))),
    ('Bowl Path', 'track', 3.0, ((-80.0, 14.0), (-50.0, 100.0), (-10.0, 196.0), (14.0, 234.0))),
    ('Station Street', 'road', 4.5, ((20.0, 4.0), (70.0, 40.0), (120.0, 70.0), (160.0, 84.0), (WALK_SHORE[0], WALK_SHORE[1] - 4.0))),
    ('Exchange Street', 'road', 4.5, ((20.0, 4.0), (60.0, -60.0), (112.0, -112.0), (MAST[0] - 8.0, MAST[1] + 22.0))),
)

# Level ground: (x, y, radius, height or None for the floor's own height there).
PADS = (
    (VERGE[0], VERGE[1], 28.0, None), (SQUARE[0], SQUARE[1], 46.0, None), (DEPOT[0], DEPOT[1], 24.0, None),
    (ORCHARD[0], ORCHARD[1], 18.0, None), (KIOSK[0], KIOSK[1], 12.0, None), (CROSSING[0], CROSSING[1], 24.0, None),
    (LIDO_STILL[0], LIDO_STILL[1], 12.0, None), (LIDO[0], LIDO[1], LIDO_R + 14.0, rise_z(LIDO[0])), (BOWL_STILL[0], BOWL_STILL[1], 12.0, None),
    (STATION_STILL[0], STATION_STILL[1], 12.0, None), (WALK_SHORE[0], WALK_SHORE[1] - 6.0, 8.0, CABIN_Z),
    (MAST[0], MAST[1], MAST_PAD, rise_z(MAST[0])), (MAST_STILL[0], MAST_STILL[1], 12.0, None), (CLOSE_STILL[0], CLOSE_STILL[1], 12.0, None),
    (CLOSE[0], CLOSE[1], RING_R + 8.0, rise_z(CLOSE[0])), (CLOCKHOUSE[0], CLOCKHOUSE[1], 20.0, None), (CLOCK_STILL[0], CLOCK_STILL[1], 10.0, None),
    (SEALED_LINK[0], SEALED_LINK[1], 10.0, None), (SEALED_NOTE[0], SEALED_NOTE[1], 10.0, None), (BOWL_EARTH[0], BOWL_EARTH[1], 9.0, None),
    (BOWL_RELAY[0], BOWL_RELAY[1], 8.0, None),
)

# Where nothing is scattered (x, y, radius): set pieces the scenario stands up.
KEEP_CLEAR = (
    (VERGE[0], VERGE[1], 34.0), (VERGE_STILL[0], VERGE_STILL[1], 9.0), (SQUARE[0], SQUARE[1], 32.0), (DEPOT[0], DEPOT[1], 26.0),
    (ORCHARD[0], ORCHARD[1], 12.0), (KIOSK[0], KIOSK[1], 14.0), (CROSSING[0], CROSSING[1], 22.0), (LIDO_STILL[0], LIDO_STILL[1], 10.0),
    (LIDO[0], LIDO[1], LIDO_R + 14.0), (LIDO[0], LIDO[1] + LIDO_R + 14.0, 16.0), (BOWL_STILL[0], BOWL_STILL[1], 10.0),
    (STATION_STILL[0], STATION_STILL[1], 10.0), (WALK_SHORE[0], (WALK_SHORE[1] + CABIN[1]) / 2, 40.0), (WALK_SHORE[0], WALK_SHORE[1] - 8.0, 12.0),
    (SHED[0], SHED[1], 40.0), (MAST[0], MAST[1], MAST_PAD + 8.0), (MAST_STILL[0], MAST_STILL[1], 10.0), (CLOSE_STILL[0], CLOSE_STILL[1], 10.0),
    (CLOSE[0], CLOSE[1], RING_R + 12.0), (CLOCKHOUSE[0], CLOCKHOUSE[1], 24.0), (CLOCK_STILL[0], CLOCK_STILL[1], 9.0),
    (SEALED_LINK[0], SEALED_LINK[1], 12.0), (SEALED_NOTE[0], SEALED_NOTE[1], 12.0), (BOWL_RELAY[0], BOWL_RELAY[1], 8.0),
    (BOWL_EARTH[0], BOWL_EARTH[1], 9.0), (cut_x(TRAM_Y), TRAM_Y, 30.0),
) + tuple((x, y, 12.0) for x, y, _yaw in ECHO_SPOTS)

# The Order's ground (x, y, radius): where the Cipher is relayed the ground's seams show signal red. It drains at the end.
CHARGED = ((LIDO[0], LIDO[1], 50.0), (BOWL[0], BOWL[1], 50.0), (CABIN[0], CABIN[1], 50.0), (MAST[0], MAST[1], 60.0), (CLOSE[0], CLOSE[1], 80.0))


def rim(x, y):
    """How far out of the basin a point is: 1 on the walkable oval's edge."""
    return math.hypot(x / RIM[0], y / RIM[1])


def in_cut(x, y, pad=0.0):
    return abs(x - cut_x(y)) < CUT_RIM + pad


def cutting(x, y):
    """How far into the station's cutting a point is: 1 on the ellipse's edge, 0 at its middle."""
    return math.hypot((x - CUTTING[0]) / CUTTING_R[0], (y - CUTTING[1]) / CUTTING_R[1])


def in_cutting(x, y, pad=0.0):
    return math.hypot((x - CUTTING[0]) / (CUTTING_R[0] + pad), (y - CUTTING[1]) / (CUTTING_R[1] + pad)) < 1.0


def in_lido(x, y, pad=0.0):
    return math.hypot(x - LIDO[0], y - LIDO[1]) < LIDO_R + pad


def in_park(x, y, pad=0.0):
    return math.hypot(x - LIDO[0], y - LIDO[1]) < PARK_R + pad


def in_bowl(x, y, pad=0.0):
    return math.hypot(x - BOWL[0], y - BOWL[1]) < BOWL_R + pad


def in_ring(x, y, pad=0.0):
    return math.hypot(x - CLOSE[0], y - CLOSE[1]) < RING_R + pad


def in_mast(x, y, pad=0.0):
    return math.hypot(x - MAST[0], y - MAST[1]) < MAST_PAD + pad


def bowl_depth(x, y):
    """How far under the rim the bowl's tiers lie at (x, y), 0 outside it."""
    d = math.hypot(x - BOWL[0], y - BOWL[1])
    if d >= BOWL_R:
        return 0.0
    if d <= BOWL_FLOOR_R:
        return TIER * TIERS
    step = (BOWL_R - BOWL_FLOOR_R) / TIERS
    return TIER * min(TIERS, int((BOWL_R - d) / step) + 1)


def polar(c, bearing, r):
    """(x, y): r metres from c along a bearing (degrees from north toward east)."""
    b = math.radians(bearing)
    return (c[0] + math.cos(b) * r, c[1] + math.sin(b) * r)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


CLOSE_Z = rise_z(CLOSE[0])        # the Close's court (a true plane: PADS)
MAST_Z = rise_z(MAST[0])          # the Mast's footing (a true plane: PADS)
LIDO_Z = rise_z(LIDO[0])          # the Lido's rim and the Rock's top (a true plane: PADS)


def path_segments():
    out = []
    for _name, kind, half, points in PATHS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            out.append((ax, ay, bx, by, half, kind))
    return out
