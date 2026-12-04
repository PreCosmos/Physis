"""World plan for level 15, Mneme, the Moon of the Eleven (GAME_ROADMAP.md "Level 15"; Tools/mneme/README.md is the contract).

Pure Python (no numpy, no unreal): the terrain generator, the map art, the editor tools, the scenario, the logic scripts
and the tests all read their places from here, so a number is typed once. Metres, Unreal axes: x north, y east, z up.

Mneme is a small ice moon in the outer spiral arm: the site of the war's first engagement. In 2301 eleven human
research ships were destroyed over it in four minutes, and their wrecks lie across its plain. The two holdouts (Roth's
forty-one of the Just, Serith's nineteen of the Vigil) have come here together and raised the Stay in the wreck of the
Tern. The plain is a basin about 1.3 km by 1 km ringed by ice ridges; it climbs a little to the north. The current
lands her at the south end (the Fall). The Rift crosses the whole plain; beyond it the ways part: east to the Hold (in
the wreck of the Petrel), west to the Ward (on the Mirror, a frozen sink), north to the Breach and the Tern's Keel,
which climbs to the Engine Deck on the Headland and the Heart beyond it. After the Weight, the same plain years later
holds Cassian's memorial; the Edge and the Between (the epilogue's last two places) hang 2 km over it, out of sight.
"""
import math

HALF_X, HALF_Y = 640.0, 480.0     # the height grid's half extents
CELL = 2.0                        # every wall, lip and cleft below lies on this grid (even metres), so a vertex stands on each lip
TILES_X, TILES_Y = 4, 3           # terrain tiles of 320 x 320 m
RIM = (580.0, 420.0)              # semi-axes of the walkable oval: beyond 0.93 of it the land climbs into the ice ridges
RIM_START, RIM_END, RIM_RISE = .93, 1.25, 90.0
MAP_HALF = 920.0                  # the pause menu's shared map frame

# ---------------------------------------------------------------- the light (author, 2026-11-26: the first engagement's site,
# a wreck field and a small ice moon under the galaxy's arm). Realistic deep space: a small far sun low in the
# south-south-east, hard and cold; the galaxy's disc seen from its outer arm stands across the northern sky over the
# Tern, its core to the north-west. No atmosphere before the end. Years later (the epilogue) the moon has air.
SUN_BEARING = 152.0               # degrees from north toward east
SUN_ELEVATION = 16.0
GALAXY_BEARING = 0.0              # the band's highest point is due north
GALAXY_ELEVATION = 58.0           # how high the band stands there
CORE_BEARING = 304.0              # the galactic core, low in the north-west
CORE_ELEVATION = 24.0
WIND_BEARING = 200.0              # the epilogue's wind (there is none before)


def sky_dir(elevation, bearing):
    """Unit vector from the ground toward a point of the sky (x north, y east, z up)."""
    e, b = math.radians(elevation), math.radians(bearing)
    return (math.cos(e) * math.cos(b), math.cos(e) * math.sin(b), math.sin(e))


def _sstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def snap(v):
    return CELL * round(v / CELL)


# ---------------------------------------------------------------- the ground
PLAIN_LOW, PLAIN_HIGH = 20.0, 34.0            # the plain south of x -240, and north of x 200


def base_z(x, y):
    """The plain's own height: level in the south, 14 m higher in the north, the climb spread over 440 m."""
    return PLAIN_LOW + (PLAIN_HIGH - PLAIN_LOW) * _sstep(-240.0, 200.0, x)


# The Rift: a crevasse across the whole plain, sheer, RIFT_DEPTH deep. The map's barrier. At y = RIFT_Y a pier of ice
# stands in its middle; two 16 m bridges cross by it, 12 m of air under each: the humans' gantry on the south side
# (it stands only in the past: Trace Reading), the Vigil's span on the north (unwoven: Reweave).
RIFT_S, RIFT_N = -314.0, -284.0               # its lips (grid lines; the ground at both is PLAIN_LOW)
RIFT_DEPTH = 14.0
RIFT_Y = 0.0
PIER = (-302.0, -296.0)                       # the pier's faces along x
PIER_HALF = 4.0                               # its half width across y
BRIDGE_LEN = 16.0
GANTRY_X, SPAN_X = -308.0, -290.0             # the two bridges' middles
# Whoever falls in walks out south: a ramp along the Rift's south wall, RIFT_OUT_HALF wide across x from RIFT_S,
# climbing toward +y from the floor at RIFT_OUT[0] to the lip at RIFT_OUT[1]; the landing beyond it is level with the
# south ground as far as RIFT_OUT[2].
RIFT_OUT = (-240.0, -204.0, -196.0)
RIFT_OUT_WIDE = 6.0


def in_rift(x):
    return RIFT_S < x < RIFT_N


def on_pier(x, y):
    return PIER[0] <= x <= PIER[1] and abs(y - RIFT_Y) <= PIER_HALF


def rift_floor(x, y):
    """The Rift's ground at (x, y) for RIFT_S < x < RIFT_N."""
    if on_pier(x, y):
        return PLAIN_LOW
    if x <= RIFT_S + RIFT_OUT_WIDE:
        if RIFT_OUT[1] <= y <= RIFT_OUT[2]:
            return PLAIN_LOW
        if RIFT_OUT[0] < y < RIFT_OUT[1]:
            return PLAIN_LOW - RIFT_DEPTH * (RIFT_OUT[1] - y) / (RIFT_OUT[1] - RIFT_OUT[0])
    return PLAIN_LOW - RIFT_DEPTH


# The Tern's Keel: the ship's spine, an embankment KEEL_HALF wide either side of y = KEEL_Y with sheer sides, climbing
# from the plain to the Headland in level stages. Each stage holds a lock, in the order she learned them. A Cleft is a
# 12 m break in a stage (between its lips the ground is the plain's).
KEEL_Y = 0.0
KEEL_HALF = 4.0
KEEL = ((200.0, 34.0), (214.0, 36.0), (236.0, 36.0), (244.0, 40.0), (280.0, 40.0), (290.0, 44.0), (314.0, 44.0), (324.0, 48.0),
        (368.0, 48.0), (380.0, 52.0))
KEEL_CLEFTS = ((262.0, 274.0), (296.0, 308.0), (350.0, 362.0))   # Resonance Link, Trace Reading, Reweave
KEEL_SETTLE_X = 226.0             # 1 Settle: the Order's barricade
KEEL_STEP_X = 252.0               # 2 Light Step: the Watch's lattice
KEEL_KNOT_X = 277.0               # 3 Resonance Link: the knot over the first Cleft's far lip (and one back at 259)
KEEL_TRACE_X = 302.0              # 4 Trace Reading: the gantry over the second Cleft, standing only in the past
KEEL_NOTE_X = 334.0               # 5 Dissonance: the Stay's own light across the way
KEEL_WEAVE_X = 356.0              # 6 Reweave: the Vigil's span over the third Cleft
HEAD_Z = 52.0                     # the Headland: the Engine Deck and the Heart (true planes: PADS)
HEAD_X = 380.0                    # its south lip, where the Keel lands (a grid line)
HEAD = (380.0, 0.0, 96.0, 110.0)  # the Headland is the half ellipse north of HEAD_X: centre x, y, semi-axis x, semi-axis y
HEAD_RISER = 6.0


def keel_profile(x):
    """The Keel's floor height at x (None off its ends)."""
    if x < KEEL[0][0] or x > KEEL[-1][0]:
        return None
    for (x0, z0), (x1, z1) in zip(KEEL, KEEL[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return None


def in_keel_cleft(x):
    return any(a < x < b for a, b in KEEL_CLEFTS)


def on_keel(x, y, pad=0.0):
    return abs(y - KEEL_Y) <= KEEL_HALF + pad and KEEL[0][0] - pad <= x <= KEEL[-1][0] + pad


def on_head(x, y, pad=0.0):
    """On the Headland's top (the plane at HEAD_Z)."""
    if x < HEAD_X - pad:
        return False
    return math.hypot((x - HEAD[0]) / (HEAD[2] + pad), (y - HEAD[1]) / (HEAD[3] + pad)) < 1.0


def head_z(x, y):
    """The Headland's height over the plain at (x, y): a sheer south face at HEAD_X, a steep rim elsewhere."""
    if x < HEAD_X:
        return 0.0
    d = math.hypot((x - HEAD[0]) / HEAD[2], (y - HEAD[1]) / HEAD[3])
    edge = HEAD_RISER / min(HEAD[2], HEAD[3])
    return (HEAD_Z - PLAIN_HIGH) * (1.0 - _sstep(1.0 - edge, 1.0, d))


# The Hold (east): the wreck of the Petrel. Its deck stands HOLD_UP over the ground; an ice bank beside it is as high,
# with a ramp up its west end; 12 m of air between the bank's lip and the deck, where the gangway stood (Trace Reading).
HOLD_GROUND = 26.0
HOLD_UP = 8.0
BANK = (-56.0, -24.0, 250.0, 274.0)           # the bank's top: x from, x to, y from, y to (grid lines)
BANK_RAMP = (-44.0, -36.0, 226.0, 250.0)      # its ramp: x from, x to; it climbs toward +y from y 226 to y 250
DECK = (-48.0, -32.0, 286.0, 326.0)           # the Petrel's deck (the mesh SM_XN_PetrelDeck; not terrain): 16 x 40 m
PETREL = (-40.0, 306.0)                       # the deck's middle
HOLD_GANTRY = (-40.0, 280.0)                  # the gangway's middle (it runs along y)
HOLD_LATTICE = (-40.0, 298.0)                 # Light Step: the Watch's lattice across the deck
HOLD_WALL = (-40.0, 312.0)                    # Settle: the Order's barricade over the breaker
HOLD_BREAKER = (-40.0, 320.0)                 # the Hold's dial


def in_bank(x, y):
    return BANK[0] <= x <= BANK[1] and BANK[2] <= y <= BANK[3]


def bank_ramp(x, y):
    """The bank's ramp height at (x, y), or None off it."""
    if BANK_RAMP[0] <= x <= BANK_RAMP[1] and BANK_RAMP[2] <= y < BANK_RAMP[3]:
        return HOLD_GROUND + HOLD_UP * (y - BANK_RAMP[2]) / (BANK_RAMP[3] - BANK_RAMP[2])
    return None


# The Ward (west): the Mirror, a frozen sink (Eschatia's Tarn in every measure, so its islet and bridge fit).
MIRROR = (-40.0, -290.0)
MIRROR_GROUND = 26.0
MIRROR_R, MIRROR_DEPTH = 22.0, 8.0
ISLET_R = 6.0
MIRROR_RAMP_BEARING = 200.0       # whoever falls in walks out up its south-south-west side
MIRROR_BRIDGE_BEARING = 90.0      # the Vigil's walk ran from the east rim to the islet (unwoven: Reweave)
MIRROR_RELAY = (-66.0, -262.0)    # a stone hung over the rim: the relay of the Ward's hold (Resonance Link)
RELAY_UP = 14.0
MIRROR_SOCKET = (-14.0, -258.0)   # the Ringstone on the rim the hold is carried into


def in_mirror(x, y, pad=0.0):
    return math.hypot(x - MIRROR[0], y - MIRROR[1]) < MIRROR_R + pad


def mirror_depth(x, y):
    """How far under its rim the Mirror's sink lies at (x, y): a bowl with a flat floor, and a straight ramp out
    8 m wide up MIRROR_RAMP_BEARING (8 m of rise over 16 m)."""
    d = math.hypot(x - MIRROR[0], y - MIRROR[1])
    if d >= MIRROR_R:
        return 0.0
    depth = MIRROR_DEPTH * _sstep(MIRROR_R, MIRROR_R - 4.0, d)
    b = math.radians(MIRROR_RAMP_BEARING)
    along = (x - MIRROR[0]) * math.cos(b) + (y - MIRROR[1]) * math.sin(b)
    side = abs(-(x - MIRROR[0]) * math.sin(b) + (y - MIRROR[1]) * math.cos(b))
    if side <= 4.0 and along > 0.0:
        depth = min(depth, MIRROR_DEPTH * min(max((MIRROR_R - along) / 16.0, 0.0), 1.0))
    return depth


# ---------------------------------------------------------------- landmarks (x, y)
# South of the Rift: the Fall and the Lee. No machine of the Compact comes here.
LANDING = (-520.0, 0.0)           # the Divinity current's pool: she arrives and leaves here
LANDING_STILL = (-504.0, 16.0)
LEE = (-440.0, -70.0)             # the witnesses' camp in the lee of the Plover's hull: Cassian, Aeon, Kairos, Maren, Vaelun
LEE_STILL = (-428.0, -40.0)
LOCKER = (-400.0, 176.0)          # the Curlew's flag locker, latticed by the Watch (Cassian's request: the Tern's nameplate)
SEALED_LINK = (-446.0, -210.0)    # sealed vaults for abilities learned elsewhere (both open already)
RIFT_STILL = (-334.0, 12.0)

# Between the Rift and the Keel: the wreck field
CROSSING = (-250.0, 0.0)          # where the ways part
CROSSING_STILL = (-256.0, 16.0)
MEMORIAL = (-60.0, 40.0)          # beside the road in the middle of the field: bare ice before; Cassian's memorial, years after
MEMORIAL_R = 24.0                 # the ring of eleven stones
MEMORIAL_ARRIVE = (-60.0, 4.0)    # where the years set her down: on the road, at the ring's open side
HOLD_STILL = (-40.0, 206.0)
MIRROR_STILL = (-40.0, -236.0)
ROLLROOM = (96.0, 204.0)          # the Albatross's strongroom (optional: Kairos's request; the Roll, Health)
SEALED_NOTE = (104.0, -110.0)
SIEGE = (40.0, 300.0)             # a Compact Siegeframe (the Vigil's) walks the ice east of the Hold (avoidable)
HARROW = (30.0, -330.0)           # a Compact Harrow (the Just's) walks the ice north of the Mirror (avoidable)
ECHO_1 = (-452.0, 136.0, 40.0)    # the Curlew: four minutes before (x, y, yaw)
ECHO_2 = (-150.0, 124.0, 200.0)   # the Fulmar: the hail nobody answered
ECHO_3 = (124.0, -196.0, 120.0)   # the Godwit: the boats that were not launched in time

# The eleven: (name, x, y, yaw, size 0 small .. 2 great). The Petrel and the Tern are set pieces; the rest are scatter
# landmarks (SM_XN_Wreck<size>) with their debris fields.
WRECKS = (
    ('Curlew', -470.0, 120.0, 30.0, 1), ('Plover', -452.0, -96.0, 110.0, 1), ('Kittiwake', -372.0, 270.0, 75.0, 0),
    ('Skua', -196.0, -150.0, 150.0, 1), ('Fulmar', -160.0, 140.0, 20.0, 2), ('Gannet', -120.0, -196.0, 60.0, 0),
    ('Shearwater', 70.0, -64.0, 100.0, 1), ('Godwit', 136.0, -214.0, 135.0, 2), ('Albatross', 96.0, 222.0, 80.0, 2),
    ('Petrel', PETREL[0], PETREL[1], 90.0, 2), ('Tern', 300.0, 0.0, 0.0, 2),
)

# The Breach, the Keel, the Headland
BREACH = (196.0, 0.0)             # the Tern's opened side at the Keel's foot: veiled until both Roots are stilled
BREACH_STILL = (176.0, 14.0)
DECK_STILL = (388.0, 14.0)        # on the Headland, at the Keel's head
COURT = (422.0, 0.0)              # the Engine Deck: the Surety's ground
COURT_R = 30.0                    # its floor
HEART_GATE = (456.0, 0.0)         # the Heart's veil: gone once the Surety is down
HEART = (474.0, 0.0)              # the Stay itself
SEAT = (462.0, 0.0)               # where she sits with Roth and Serith
ROTH_SPOT = (466.0, -5.0)         # where they stand, either side of the Stay's foot
SERITH_SPOT = (466.0, 5.0)
OTHERS = (476.0, 0.0)             # where the third act is done: the fifty-eight, through the Stay

# The epilogue's last two places, EDGE_Z over the plain (the moon is hidden while she is there).
EDGE_Z = 2000.0
EDGE = (0.0, 0.0)                 # the edge of the universe: a floor EDGE_R in radius
EDGE_R = 110.0
EDGE_ARRIVE = (-70.0, 0.0)
COSMOFORMS = ((60.0, -84.0, 70.0), (112.0, -30.0, 96.0), (118.0, 36.0, 82.0), (64.0, 88.0, 64.0), (160.0, 0.0, 130.0))   # x, y, height
EDGE_SEAT = (56.0, 0.0)           # where she stands before them (the last spoken stage)
BETWEEN = (190.0, 0.0)            # the way on, north, into the space between universes: a path BETWEEN_HALF wide to BETWEEN_END
BETWEEN_HALF = 5.0
BETWEEN_END = 420.0
MAKES = ((250.0, 0.0), (286.0, 3.0), (318.0, -3.0), (350.0, 3.0), (386.0, 0.0))   # where she makes the five small universes


def edge_floor(x, y):
    """True where the Edge or the way on has a floor (at EDGE_Z)."""
    return math.hypot(x - EDGE[0], y - EDGE[1]) <= EDGE_R or (EDGE[0] <= x <= BETWEEN_END and abs(y) <= BETWEEN_HALF)


# ---------------------------------------------------------------- regions: name -> (x, y, radius, blend)
REGIONS = {
    'The Fall': (-520.0, 0.0, 60.0, 30.0),
    'The Lee': (-440.0, -70.0, 80.0, 30.0),
    'The Curlew': (-450.0, 140.0, 80.0, 30.0),
    'The Rift': (-300.0, 0.0, 50.0, 30.0),
    'The Crossing': (-250.0, 0.0, 50.0, 30.0),
    'The Field': (-60.0, 30.0, 90.0, 40.0),
    'The Hold': (-40.0, 290.0, 80.0, 30.0),
    'The Mirror': (-40.0, -290.0, 80.0, 30.0),
    'The Albatross': (96.0, 214.0, 70.0, 30.0),
    'The Godwit': (130.0, -206.0, 70.0, 30.0),
    'The Breach': (196.0, 0.0, 50.0, 30.0),
    'The Keel': (290.0, 0.0, 70.0, 20.0),
    'The Engine Deck': (422.0, 0.0, 50.0, 20.0),
    'The Heart': (470.0, 0.0, 30.0, 10.0),
}

# ---------------------------------------------------------------- paths: (name, kind, half width, points)
# 'road' is the way the survey crawlers packed into the ice, 'track' a path trodden since. The generator levels them
# across their width and keeps scatter off them. The Keel and the bank's ramp are not paths: their profiles make them.
PATHS = (
    ('Survey Road 0', 'road', 4.0, ((-512.0, 4.0), (-420.0, 10.0), (-360.0, 0.0), (RIFT_S, RIFT_Y))),
    ('Survey Road 1', 'road', 4.0, ((RIFT_N, RIFT_Y), CROSSING, (-160.0, 6.0), (-90.0, 0.0), (-30.0, 0.0), (60.0, -6.0),
                                    (150.0, 0.0), (KEEL[0][0], KEEL_Y))),
    ('Memorial Track', 'track', 2.5, ((-60.0, 2.0), (MEMORIAL[0], MEMORIAL[1] - MEMORIAL_R))),
    ('Lee Track', 'track', 2.5, ((-440.0, 8.0), (-438.0, -30.0), (LEE[0], LEE[1] + 10.0))),
    ('Curlew Track', 'track', 2.5, ((-430.0, 12.0), (-424.0, 90.0), (-410.0, 150.0), (LOCKER[0], LOCKER[1] - 10.0))),
    ('Vault Track', 'track', 2.0, ((LEE[0], LEE[1] - 10.0), (-444.0, -150.0), (SEALED_LINK[0], SEALED_LINK[1] + 8.0))),
    ('Rift Out Track', 'track', 2.5, ((RIFT_S - 4.0, -200.0), (-340.0, -150.0), (-350.0, -60.0), (-350.0, -4.0))),
    ('Hold Track', 'track', 2.5, ((-244.0, 6.0), (-200.0, 80.0), (-110.0, 170.0), HOLD_STILL, (-40.0, 222.0))),
    ('Mirror Track', 'track', 2.5, ((-244.0, -6.0), (-190.0, -90.0), (-100.0, -190.0), MIRROR_STILL, (MIRROR[0], MIRROR[1] + MIRROR_R + 6.0))),
    ('Mirror Rim Track', 'track', 2.0, ((MIRROR[0], MIRROR[1] + MIRROR_R + 6.0), (MIRROR[0] + 16.0, MIRROR[1] + MIRROR_R + 12.0), MIRROR_SOCKET)),
    ('Roll Track', 'track', 2.5, ((40.0, 0.0), (60.0, 90.0), (84.0, 160.0), (ROLLROOM[0], ROLLROOM[1] - 14.0))),
    ('Godwit Track', 'track', 2.0, ((70.0, -8.0), (96.0, -80.0), (SEALED_NOTE[0], SEALED_NOTE[1] + 8.0), (118.0, -180.0))),
)

# Level ground: (x, y, radius, height or None for the plain's own height there).
PADS = (
    (LANDING[0], LANDING[1], 28.0, None), (LEE[0], LEE[1], 34.0, None), (LOCKER[0], LOCKER[1], 16.0, None), (SEALED_LINK[0], SEALED_LINK[1], 10.0, None),
    (RIFT_STILL[0], RIFT_STILL[1], 10.0, None), (CROSSING[0], CROSSING[1], 16.0, None), (MEMORIAL[0], MEMORIAL[1], MEMORIAL_R + 14.0, None),
    (PETREL[0], PETREL[1] - 30.0, 70.0, HOLD_GROUND), (MIRROR[0], MIRROR[1], MIRROR_R + 22.0, MIRROR_GROUND), (ROLLROOM[0], ROLLROOM[1], 20.0, None),
    (SEALED_NOTE[0], SEALED_NOTE[1], 10.0, None), (SIEGE[0], SIEGE[1], 24.0, None), (HARROW[0], HARROW[1], 24.0, None),
    (BREACH[0] - 10.0, BREACH[1], 26.0, PLAIN_HIGH),
)

# Where nothing is scattered (x, y, radius): set pieces the scenario stands up.
KEEP_CLEAR = (
    (LANDING[0], LANDING[1], 34.0), (LANDING_STILL[0], LANDING_STILL[1], 9.0), (LEE[0], LEE[1], 30.0), (LEE_STILL[0], LEE_STILL[1], 9.0),
    (LOCKER[0], LOCKER[1], 16.0), (SEALED_LINK[0], SEALED_LINK[1], 12.0), (RIFT_STILL[0], RIFT_STILL[1], 9.0), (GANTRY_X - 14.0, RIFT_Y, 12.0),
    (SPAN_X + 14.0, RIFT_Y, 12.0), (CROSSING[0], CROSSING[1], 14.0), (CROSSING_STILL[0], CROSSING_STILL[1], 9.0), (MEMORIAL[0], MEMORIAL[1], MEMORIAL_R + 14.0),
    (MEMORIAL_ARRIVE[0], MEMORIAL_ARRIVE[1], 8.0), (HOLD_STILL[0], HOLD_STILL[1], 9.0), (-40.0, 250.0, 34.0), (PETREL[0], PETREL[1], 34.0),
    (MIRROR_STILL[0], MIRROR_STILL[1], 9.0), (MIRROR[0], MIRROR[1], MIRROR_R + 14.0), (MIRROR_RELAY[0], MIRROR_RELAY[1], 8.0),
    (MIRROR_SOCKET[0], MIRROR_SOCKET[1], 12.0), (ROLLROOM[0], ROLLROOM[1], 24.0), (SEALED_NOTE[0], SEALED_NOTE[1], 12.0), (SIEGE[0], SIEGE[1], 18.0),
    (HARROW[0], HARROW[1], 18.0), (BREACH[0] - 8.0, BREACH[1], 20.0), (BREACH_STILL[0], BREACH_STILL[1], 9.0),
) + tuple((x, y, 12.0) for x, y, _yaw in (ECHO_1, ECHO_2, ECHO_3))

# The Stay's ground (x, y, radius): where the Stay, a Root or the Rift's bridges stand the ice's seams show the Stay's
# rose light. It drains when the Stay is undone.
CHARGED = ((PETREL[0], PETREL[1], 60.0), (MIRROR[0], MIRROR[1], 60.0), (BREACH[0], BREACH[1], 50.0), (300.0, 0.0, 60.0), (COURT[0], COURT[1], 90.0),
           (-300.0, 0.0, 40.0))


def rim(x, y):
    """How far out of the basin a point is: 1 on the walkable oval's edge."""
    return math.hypot(x / RIM[0], y / RIM[1])


def floor_z(x, y):
    """The designed ground at (x, y): the plain, the Rift (its pier and its ramp out), the Keel and its Clefts, the
    Headland, the Hold's bank and ramp, the Mirror. The generator adds the pads, a little unevenness away from all of
    these, and the ridges beyond the rim. PADS with a height are part of the design (the generator applies them before
    the features below, which stand on them)."""
    if in_rift(x):
        return rift_floor(x, y)
    if on_keel(x, y) and not in_keel_cleft(x):
        return keel_profile(x)
    if x >= HEAD_X:
        h = head_z(x, y)
        if h > 0.0:
            return PLAIN_HIGH + h
    if in_bank(x, y):
        return HOLD_GROUND + HOLD_UP
    ramp = bank_ramp(x, y)
    if ramp is not None:
        return ramp
    if in_mirror(x, y):
        return MIRROR_GROUND - mirror_depth(x, y)
    return base_z(x, y)


def near_edge(x, y, pad=0.0):
    """On or within pad of a sheer edge: the Rift's lips, the Keel's sides, the Headland's rim, the bank, the Mirror."""
    if RIFT_S - pad < x < RIFT_N + pad:
        return True
    if on_keel(x, y, pad) or in_bank(x, y) or in_mirror(x, y, pad):
        return True
    if BANK[0] - pad <= x <= BANK[1] + pad and BANK_RAMP[2] - pad <= y <= DECK[3] + pad:
        return True
    if x >= HEAD_X - pad:
        d = math.hypot((x - HEAD[0]) / HEAD[2], (y - HEAD[1]) / HEAD[3])
        edge = (HEAD_RISER + pad) / min(HEAD[2], HEAD[3])
        return 1.0 - edge < d < 1.0 + pad / min(HEAD[2], HEAD[3]) or (x < HEAD_X + pad and d < 1.0)
    return False


def north_of_rift(x):
    return x >= RIFT_N


def polar(c, bearing, r):
    """(x, y): r metres from c along a bearing (degrees from north toward east)."""
    b = math.radians(bearing)
    return (c[0] + math.cos(b) * r, c[1] + math.sin(b) * r)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def memorial_stones():
    """(name, x, y, yaw) of the eleven stones, one a ship, in a ring round MEMORIAL: twelve places 30 degrees apart, the
    one toward the road (west, bearing 270) left open; the Tern's stands opposite the opening. Each faces the middle."""
    names = [w[0] for w in WRECKS if w[0] != 'Tern']
    order = names[:5] + ['Tern'] + names[5:]
    out = []
    for k, name in enumerate(order):
        b = 300.0 + 30.0 * k
        x, y = polar(MEMORIAL, b, MEMORIAL_R)
        out.append((name, x, y, b + 180.0))
    return out


def path_segments():
    out = []
    for _name, kind, half, points in PATHS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            out.append((ax, ay, bx, by, half, kind))
    return out
