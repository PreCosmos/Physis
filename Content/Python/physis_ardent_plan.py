"""World plan for level 11, Ardent, the Burning Plain (GAME_ROADMAP.md "Level 11"; Tools/ardent/README.md is the contract).

Pure Python (no numpy, no unreal): the terrain generator, the map art, the editor tools, the scenario and the logic
scripts all read their places from here, so a number is typed once. Metres, Unreal axes: x north, y east, z up.

Ardent is a desert basin on Earth about 1.1 km long (north-south) and 0.8 km wide, ringed by mesas. The current lands
her at the lake's old Pump House on the south rise (about 46 m); the Salt Road runs down into the company town of
Ardent and on north across the Rent, a fissure the Kiln's draw tore across the basin from rim to rim. North of it the
Junction; the White Pan (the dry lake) in the west with the Pan Draw in its sinkhole, the quarry in the eastern hills
with the Quarry Draw at its floor, the rail yard in the north-east with the Yard Draw under its cell shed. The ground
climbs gently north through the Mirror Field to the Kiln (about 40 m): the Works' ring wall, the Forge inside it, and
the tower over the Forge, whose Crown turns the field's sunlight down into the Forge.
"""
import math

HALF_X, HALF_Y = 640.0, 480.0     # the height grid's half extents
CELL = 2.0
TILES_X, TILES_Y = 4, 3           # terrain tiles of 320 x 320 m
RIM = (566.0, 404.0)              # semi-axes of the walkable oval: beyond 0.93 of it the land climbs into the mesas
RIM_START, RIM_END, RIM_RISE = .93, 1.22, 95.0
MAP_HALF = 920.0                  # the pause menu's shared map frame

# ---------------------------------------------------------------- the light (author, 2026-11-20: realistic, harsh noon)
SUN_ELEVATION = 76.0              # degrees above the horizon
SUN_BEARING = 160.0               # degrees from north toward east: the sun stands high in the south-south-east


def sun_dir():
    """Unit vector from the ground toward the sun (x north, y east, z up)."""
    e, b = math.radians(SUN_ELEVATION), math.radians(SUN_BEARING)
    return (math.cos(e) * math.cos(b), math.cos(e) * math.sin(b), math.sin(e))


# ---------------------------------------------------------------- the ground

SOUTH_X, SOUTH_Z = -560.0, 46.0   # the Pump House's rise
TOWN_Z = 32.0                     # the town and the basin's middle
NORTH_X, NORTH_Z = 330.0, 40.0    # the Kiln's low rise
PAN_Z = 27.0                      # the White Pan's salt crust (flat)


def _sstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def rise_z(x):
    """The basin floor's height at x (before the Pan, the Rent, the quarry, the hills and the rim)."""
    down = SOUTH_Z + (TOWN_Z - SOUTH_Z) * _sstep(SOUTH_X, -330.0, x)
    return down + (NORTH_Z - TOWN_Z) * _sstep(110.0, NORTH_X, x)


# ---------------------------------------------------------------- landmarks (x, y)
PUMP_HOUSE = (-500.0, 0.0)        # the Divinity current's pool by the lake's old pumping station: she arrives and leaves here
PUMP_STILL = (-484.0, 16.0)
TOWN = (-300.0, -22.0)            # Ardent: the company town's square, on the Salt Road
TOWN_STILL = (-286.0, 6.0)
STATION = (-262.0, 42.0)          # the rail station (Marr, Tally); the line runs east, falls into the Rent, and goes on to the yard
CAMP = (-318.0, -64.0)            # the Wise's camp (Petra)
TANNOY_TOWN = (-292.0, -6.0)      # the first of the Works' loudspeakers: Superintendent Calder
WATER_TOWER_TOWN = (-326.0, 58.0)
STORE = (-276.0, -42.0)           # the company store, on the Salt Road's west side facing it (east), clear of the Station Lane

# The Rent: the fissure the draw tore as the ground sank under it. Centre line x = RENT_X + WAVE * sin(y / PERIOD + .4).
RENT_X, RENT_WAVE, RENT_PERIOD = -150.0, 6.0, 80.0
RENT_FLOOR, RENT_RIM = 7.0, 11.0  # half width of its bed and of its rims (22 m across)
RENT_DEPTH = 14.0                 # how far its bed lies under the ground beside it
ROAD_CROSS_Y = -30.0              # where the Salt Road broke into it (the road Reweave knits across)
RAIL_CROSS_Y = 120.0              # where the rail bridge fell into it (wreckage only)
RENT_RAMP_Y = 250.0               # the ramp out of its bed, up the south wall (it leads only south)

JUNCTION = (-80.0, 0.0)           # the Junction: Still Point where the ways part
TANNOY_JUNCTION = (-70.0, 14.0)

# The White Pan: the dry lake, an ellipse of salt crust in the west of the basin.
PAN = (-40.0, -250.0)
PAN_R = (250.0, 135.0)            # semi-axes (x, y)
SHORE = 22.0                      # the old beach's width outside the ellipse
SINK = (-10.0, -190.0)            # the Pan Draw's sinkhole
SINK_R, SINK_DEPTH = 22.0, 12.0   # its rim radius; its brine floor this far under the crust
SINK_RAMP_BEARING = 225.0         # whoever falls in walks out up its south-west side
DRAW_HEAD_R = 6.0                 # the Pan Draw's caisson in the sinkhole's middle (its top at PAN_Z + PIER_UP)
PIER_UP = 3.0                     # the lake's old pier stands this far over the crust
PIER_SHORE = (SINK[0], -112.0)    # the pier runs from the old east shore west to the sinkhole
PAN_STILL = (-30.0, -96.0)

# The quarry: a stepped pit in the eastern hills; the Quarry Draw at its floor.
QUARRY = (70.0, 300.0)
QUARRY_R = 72.0                   # its rim's radius
QUARRY_RIM_Z = 36.0               # the terrace it is cut into (the hills are cut back to it)
BENCH, BENCHES = 6.0, 4           # four benches of 6 m: its floor lies 24 m under the rim
QUARRY_FLOOR_R = 22.0
QUARRY_STILL = (-10.0, 196.0)
QUARRY_STAIR_BEARING = 225.0      # the conveyor's stair down from the rim (Reweave) on the pit's south-west side
HAUL_BLOCK_BEARING = 160.0        # the haul road's head, choked by a rockfall
HILLS_Y, HILLS_Z = 200.0, 14.0    # east of y 200 the ground rises up to 14 m more toward the rim

# The rail yard: tracks from the Works south-east past the cell shed, then south-west toward the fallen rail bridge.
YARD = (160.0, 190.0)
SHED = (178.0, 214.0)             # the cell shed (40 x 14 m, its long side along SHED_YAW); the Yard Draw under it
SHED_YAW = 140.0
YARD_TOWER = (128.0, 256.0)       # the yard's old water tower: the relay
WELL = (112.0, 214.0)             # the old well: the socket the draw's flow goes back down (45 m from the tower)
YARD_STILL = (100.0, 120.0)

# The Mirror Field and the Kiln.
KILN = (330.0, 0.0)               # the tower's middle, over the Forge
WORKS_R = 42.0                    # the Works' ring wall
GATE = (KILN[0] - WORKS_R, 0.0)   # the Works' gate (south), sealed while any Draw runs
FIELD_STILL = (170.0, -24.0)
FIELD_R = (58.0, 236.0)           # the mirrors stand in rings between these radii from the tower
FORGE_R = 30.0                    # the Forge's floor inside the wall
PIT_R = 5.0                       # the crucible pit under the beam
LEG = 12.0                        # the tower's legs stand at (KILN +- LEG, +- LEG)
DECKS = (12.0, 24.0, 36.0, 48.0)  # the tower's decks over the Forge floor
CROWN = 60.0                      # the Crown's deck
MIRROR_Z = 66.0                   # the top mirror's middle (the field aims here)
CONTROL = (KILN[0] + 40.0, 0.0)   # the control room in the Works' north wall (Calder); its door faces south
LIFT = (KILN[0] + 4.0, LEG + 2.65)   # the goods lift on the tower's east side, ground to the Crown: its 4 m cage spans y 12.65-16.65, against
                                     # the guide rails (y 12.3-12.55) and the Crown's grating edge (12.3) (review, 2026-11-22: it stood 2.2 m off)

# The stair up the tower's west face, outside its legs: switchback flights of Halcyon's SM_HN_Flight (9.4 m run, 6 m
# rise, foot at its -x end, top landing flush with its +x end, sides open so a switchback steps across). In each
# section lane A climbs south from the deck's landing to a mid-landing, lane B climbs north from it to the next deck's
# landing, which joins that deck through the tower's west face (its X braces cross above the doorway).
FLIGHT_RUN, FLIGHT_RISE = 9.4, 6.0
STAIR_X1 = KILN[0] + 1.0                         # the flights' north ends (the deck landings stand north of this)
LANE_A, LANE_B = -LEG - 2.6, -LEG - 5.4          # their y (each flight 2.6 m wide)
LANDING = (STAIR_X1, STAIR_X1 + 3.0, LANE_B - 1.5, -LEG - .3)                          # x0, x1, y0, y1 of a deck's landing
MID = (STAIR_X1 - FLIGHT_RUN - 3.0, STAIR_X1 - FLIGHT_RUN, LANE_B - 1.5, -LEG - .3)     # the mid-landings, half a section up


def flight(section, lane):
    """(pivot x, pivot y, base z over the Forge floor, yaw) of the tower stair's flight in `section` (0: the ground to
    the first deck ... 4: the fourth deck to the Crown), `lane` 'A' (south-bound, from the deck) or 'B' (north-bound,
    to the next deck). The pivot is the flight's middle along its run, at its foot's height."""
    base = (0.0,) + DECKS
    if lane == 'A':
        return (STAIR_X1 - FLIGHT_RUN / 2, LANE_A, base[section], 180.0)
    return (STAIR_X1 - FLIGHT_RUN / 2, LANE_B, base[section] + FLIGHT_RISE, 0.0)


def tower_levels():
    return (0.0,) + DECKS + (CROWN,)


# The Boathouse: optional, on the lake's old south-west shore, south of the Rent.
BOATHOUSE = (-286.0, -318.0)
ECHO_SPOTS = ((-262.0, -214.0, 300.0), (-300.0, -286.0, 30.0), (-252.0, -352.0, 250.0))   # the beach, the slip, the regatta pier
BOAT_STILL = (-276.0, -170.0)
SEALED_TRACE = (-420.0, -170.0)   # sealed vaults for abilities learned elsewhere (both open already)
SEALED_WEAVE = (40.0, 140.0)

# ---------------------------------------------------------------- regions: name -> (x, y, radius, blend)
REGIONS = {
    'The Pump House': (-500.0, 0.0, 60.0, 30.0),
    'The Salt Road': (-410.0, 10.0, 70.0, 40.0),
    'Ardent': (-296.0, -10.0, 80.0, 30.0),
    'The Boathouse': (-280.0, -290.0, 80.0, 30.0),
    'The Rent': (-150.0, -30.0, 50.0, 30.0),
    'The Junction': (-80.0, 0.0, 60.0, 40.0),
    'The White Pan': (-20.0, -230.0, 140.0, 40.0),
    'The Quarry': (70.0, 300.0, 90.0, 30.0),
    'The Rail Yard': (160.0, 190.0, 80.0, 30.0),
    'The Mirror Field': (200.0, -40.0, 120.0, 40.0),
    'The Kiln': (330.0, 0.0, 60.0, 20.0),
}

# ---------------------------------------------------------------- paths: (name, kind, half width, points)
# 'road' is the old highway's broken asphalt, 'track' packed dirt; the generator levels them and keeps scatter off them.
RENT_SOUTH_AT = lambda y: rent_x(y) - RENT_RIM
RENT_NORTH_AT = lambda y: rent_x(y) + RENT_RIM


def rent_x(y):
    return RENT_X + RENT_WAVE * math.sin(y / RENT_PERIOD + .4)


PATHS = (
    ('Salt Road', 'road', 4.5, ((-492.0, 8.0), (-440.0, 20.0), (-380.0, 6.0), (-330.0, -14.0), (-300.0, -22.0), (-250.0, -30.0),
                                (-200.0, -30.0), (rent_x(ROAD_CROSS_Y) - RENT_RIM - 2.0, ROAD_CROSS_Y))),
    ('Junction Road', 'road', 4.5, ((rent_x(ROAD_CROSS_Y) + RENT_RIM + 2.0, ROAD_CROSS_Y), (-112.0, -18.0), (-80.0, 0.0))),
    ('Kiln Road', 'road', 5.0, ((-80.0, 0.0), (20.0, -6.0), (120.0, -10.0), (200.0, -6.0), (GATE[0] - 3.0, 0.0))),
    ('Station Lane', 'track', 3.0, ((-300.0, -22.0), (-282.0, 14.0), (-262.0, 38.0))),
    ('Camp Lane', 'track', 2.5, ((-300.0, -22.0), (-312.0, -50.0), (-318.0, -60.0))),
    ('Shore Track', 'track', 2.5, ((-330.0, -14.0), (-300.0, -110.0), (-280.0, -170.0), (-284.0, -296.0))),
    ('Pan Track', 'track', 2.5, ((-80.0, 0.0), (-60.0, -60.0), (-30.0, -96.0), (PIER_SHORE[0], PIER_SHORE[1] + 8.0))),
    ('Quarry Track', 'track', 3.0, ((-80.0, 0.0), (-50.0, 100.0), (-10.0, 196.0), (20.0, 236.0))),
    ('Yard Track', 'track', 3.0, ((20.0, -6.0), (60.0, 60.0), (100.0, 120.0), (140.0, 170.0))),
)

# Rails (x, y) polylines: the cell line from the Works through the yard and on toward the town.
RAILS = (
    ((GATE[0] - 4.0, 18.0), (250.0, 70.0), (200.0, 150.0), (186.0, 196.0), (150.0, 236.0), (90.0, 220.0),
     (10.0, 170.0), (-90.0, 130.0), (rent_x(RAIL_CROSS_Y) + RENT_RIM, RAIL_CROSS_Y)),
    ((rent_x(RAIL_CROSS_Y) - RENT_RIM, RAIL_CROSS_Y), (-210.0, 90.0), (-262.0, 50.0)),
    ((230.0, 102.0), (196.0, 170.0), (170.0, 240.0)),        # the shed's siding
)

# Level ground: (x, y, radius, height or None for the floor's own height there).
PADS = (
    (PUMP_HOUSE[0], PUMP_HOUSE[1], 28.0, None), (TOWN[0], TOWN[1], 44.0, None), (STATION[0], STATION[1], 20.0, None),
    (CAMP[0], CAMP[1], 16.0, None), (JUNCTION[0], JUNCTION[1], 24.0, None), (PAN_STILL[0], PAN_STILL[1], 12.0, None),
    (QUARRY_STILL[0], QUARRY_STILL[1], 12.0, None), (YARD[0], YARD[1], 44.0, None), (YARD_STILL[0], YARD_STILL[1], 12.0, None),
    (FIELD_STILL[0], FIELD_STILL[1], 12.0, None), (KILN[0], KILN[1], WORKS_R + 8.0, rise_z(KILN[0])), (BOATHOUSE[0], BOATHOUSE[1], 18.0, None),
    (BOAT_STILL[0], BOAT_STILL[1], 10.0, None), (SEALED_TRACE[0], SEALED_TRACE[1], 10.0, None), (SEALED_WEAVE[0], SEALED_WEAVE[1], 10.0, None),
    (WELL[0], WELL[1], 10.0, None), (YARD_TOWER[0], YARD_TOWER[1], 10.0, None),
)

# Where nothing is scattered (x, y, radius): set pieces the scenario stands up.
KEEP_CLEAR = (
    (STORE[0], STORE[1], 12.0),
    (PUMP_HOUSE[0], PUMP_HOUSE[1], 30.0), (PUMP_STILL[0], PUMP_STILL[1], 9.0), (TOWN[0], TOWN[1], 30.0), (STATION[0], STATION[1], 18.0),
    (CAMP[0], CAMP[1], 16.0), (JUNCTION[0], JUNCTION[1], 22.0), (PAN_STILL[0], PAN_STILL[1], 10.0), (QUARRY_STILL[0], QUARRY_STILL[1], 10.0),
    (YARD[0], YARD[1], 46.0), (YARD_STILL[0], YARD_STILL[1], 10.0), (FIELD_STILL[0], FIELD_STILL[1], 12.0), (KILN[0], KILN[1], WORKS_R + 10.0),
    (BOATHOUSE[0], BOATHOUSE[1], 22.0), (BOAT_STILL[0], BOAT_STILL[1], 9.0), (SEALED_TRACE[0], SEALED_TRACE[1], 12.0),
    (SEALED_WEAVE[0], SEALED_WEAVE[1], 12.0), (SINK[0], SINK[1], SINK_R + 12.0), (PIER_SHORE[0], (PIER_SHORE[1] + SINK[1]) / 2, 40.0),
) + tuple((x, y, 12.0) for x, y, _yaw in ECHO_SPOTS)

# The forced ground (x, y, radius): where the draw is strongest the salt cracks show magenta. It drains at the end.
FORCED = ((SINK[0], SINK[1], 70.0), (QUARRY[0], QUARRY[1], 60.0), (SHED[0], SHED[1], 50.0), (KILN[0], KILN[1], 90.0),
          (rent_x(ROAD_CROSS_Y), ROAD_CROSS_Y, 40.0))


def rim(x, y):
    """How far out of the basin a point is: 1 on the walkable oval's edge."""
    return math.hypot(x / RIM[0], y / RIM[1])


def in_rent(x, y, pad=0.0):
    return abs(x - rent_x(y)) < RENT_RIM + pad


def pan(x, y):
    """How far into the Pan a point is: 1 on the ellipse's edge, 0 at its middle."""
    return math.hypot((x - PAN[0]) / PAN_R[0], (y - PAN[1]) / PAN_R[1])


def in_pan(x, y, pad=0.0):
    return math.hypot((x - PAN[0]) / (PAN_R[0] + pad), (y - PAN[1]) / (PAN_R[1] + pad)) < 1.0


def in_sink(x, y, pad=0.0):
    return math.hypot(x - SINK[0], y - SINK[1]) < SINK_R + pad


def in_quarry(x, y, pad=0.0):
    return math.hypot(x - QUARRY[0], y - QUARRY[1]) < QUARRY_R + pad


def in_works(x, y, pad=0.0):
    return math.hypot(x - KILN[0], y - KILN[1]) < WORKS_R + pad


def hills(y):
    """How much the eastern hills raise the floor at y."""
    return HILLS_Z * _sstep(HILLS_Y, 380.0, y)


def quarry_depth(x, y):
    """How far under the rim the quarry's benches lie at (x, y), 0 outside it."""
    d = math.hypot(x - QUARRY[0], y - QUARRY[1])
    if d >= QUARRY_R:
        return 0.0
    if d <= QUARRY_FLOOR_R:
        return BENCH * BENCHES
    step = (QUARRY_R - QUARRY_FLOOR_R) / BENCHES
    return BENCH * min(BENCHES, int((QUARRY_R - d) / step) + 1)


def polar(c, bearing, r):
    """(x, y): r metres from c along a bearing (degrees from north toward east)."""
    b = math.radians(bearing)
    return (c[0] + math.cos(b) * r, c[1] + math.sin(b) * r)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


FORGE_Z = rise_z(KILN[0])         # the Works' floor (a true plane: PADS)
# The quarry's two stairs on QUARRY_STAIR_BEARING (SM_DN_QuarryStair: 12 m down over a 17 m run, a 2.4 m landing at each
# end, its pivot the top landing's inner edge): the rewoven conveyor stair from the pit's edge to the second bench, the
# steel stair from its foot to the floor. land.py cuts a slot QUARRY_SLOT either side of their line: down to the second
# bench under the woven flight (a 12 m wall to the rim without it), to the floor under the steel one (review, 2026-11-22:
# no slot was cut, and both flights ran through the benches and the haul road).
QUARRY_STAIR_RUN, QUARRY_SLOT = 17.0, 1.7
QUARRY_STAIR_TOP = polar(QUARRY, QUARRY_STAIR_BEARING, QUARRY_R)
QUARRY_STAIR_FOOT = QUARRY_R - QUARRY_STAIR_RUN                  # 55: where the woven flight's treads end
QUARRY_STEEL_TOP = QUARRY_STAIR_FOOT - 2.4                       # 52.6: the steel flight's pivot, at the woven one's foot landing
QUARRY_STEEL_FOOT = QUARRY_STEEL_TOP - QUARRY_STAIR_RUN          # 35.6: the steel flight's treads end (its landing to 33.2)
HAUL_HEAD_DROP = 4.0              # the haul road never comes nearer the rim than this: its choked head is a lip of 3 m or more (her jump is 1.8), not a way out
SINK_PLATFORM_Z = PAN_Z + PIER_UP


def heliostat_normal(x, y, z):
    """The mirror's face normal at (x, y, z) metres that sends the sun to the Crown's top mirror (unit vector)."""
    sx, sy, sz = sun_dir()
    tx, ty, tz = KILN[0] - x, KILN[1] - y, FORGE_Z + MIRROR_Z - z
    n = math.sqrt(tx * tx + ty * ty + tz * tz)
    hx, hy, hz = sx + tx / n, sy + ty / n, sz + tz / n
    m = math.sqrt(hx * hx + hy * hy + hz * hz)
    return (hx / m, hy / m, hz / m)


def path_segments():
    out = []
    for _name, kind, half, points in PATHS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            out.append((ax, ay, bx, by, half, kind))
    return out


def rail_segments():
    out = []
    for points in RAILS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            out.append((ax, ay, bx, by))
    return out
