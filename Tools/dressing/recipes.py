"""What each barren level is dressed with, and where (Tools/dressing/plan.py reads this; Content/Python/physis_dressing.py
places the result). Author's request, 2026-11-22: "Most levels are too barren. Please fill them up with assets that
are fitting for each level."

A recipe is a dict:
  exclude(plan, x, y)   True where nothing may stand (water, chasms, the void), on top of the plan's own streets, PADS,
                        KEEP_CLEAR and everything the survey found
  water                 ground below this (+0.3 m) takes nothing (None: no water level)
  buildings             mesh name prefixes whose instances count as buildings (the 'yards' layer dresses their sides)
  keep                  extra (x, y, radius) circles to keep clear (a list, or a function of the plan)
  layers                placed in order, larger things first. Kinds:
     yards    props in small clusters along buildings' walls (the front's middle is kept clear for the door)
     edges    along the plan's streets (paths: kinds; names: street names) or extra lines (lines(plan) -> [(half, pts)])
     groves   clusters (count, spread) on a jittered grid of the given spacing, kept with chance * weight(plan, x, y)
     runs     straight runs of one module end to end (fence panels, barriers, a row of columns)
     courts   a centre piece with rings of pieces round it, on level ground (a basin ringed by benches and urns)
     scatter  a jittered grid (spacing), kept with chance * weight * a slow noise (patch metres), over zones or all
     points   set pieces: rows of (mesh, x, y, yaw, scale[, z, opts]) in metres
  A layer's 'open_under': R lets it also use the plan's KEEP_CLEAR and PADS circles of radius R or less (low cover in
  a small square or garden; arenas and courts stay bare).
  Kit items are (mesh short name, weight, (scale min, max)[, opts]). opts: solid (default: 0.45 m or wider and not
  foliage), block (the hidden collision box's share of the footprint), block_h (its height limit, m), trunk (a trunk
  radius to block instead), align (0..1 lay along the ground), tilt (random degrees), pitch, roll, sink (m) or
  sink_frac (of the height), radius (footprint, m), loose (cover: may overlap, keeps nothing else away), yaw
  ('random', 'face', 'along'), face_wall, cull (cm), shadow, rt, material (one material on every slot).

Every mesh comes from the project: the Grove's Poly Haven scans (SM_GS_), the Grove's plants (SM_GV_), each level's own
kit, the Fab packs already in the project (AncientTreasures, OldWest). Rocks take the level's own scan materials
(its physis_<level>_level.OVERRIDES), as its scatter does; Morrow, Hesper and Asteria regrade the rest as their scatter
does (physis_<level>_tools.regrade).

What is left out on purpose, because the game uses it: on Arche the record tablets, seedstones, pedestals, steles and
step slabs are relics, switches and Reweave pieces, and unwoven stone hangs in the air (it never lies as rubble); the
lanterns of Asteria stay as the level placed them (they are unlit until its end).
"""
import math


def near_paths(plan, x, y, kinds=None):
    """Metres from (x, y) to the nearest street's edge."""
    best = 1e9
    for ax, ay, bx, by, half, kind in plan.path_segments():
        if kinds and kind not in kinds:
            continue
        vx, vy = bx - ax, by - ay
        length = vx * vx + vy * vy
        t = 0.0 if length <= 0 else max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / length))
        best = min(best, math.hypot(x - ax - t * vx, y - ay - t * vy) - half)
    return best


def off_streets(lo, hi):
    """Weight: 0 within lo metres of a street, rising to 1 at hi."""
    return lambda plan, x, y: min(1.0, max(0.0, (near_paths(plan, x, y) - lo) / (hi - lo)))


def beside_streets(lo, hi, kinds=None):
    """Weight: 1 between lo and hi metres from a street, else 0."""
    return lambda plan, x, y: 1.0 if lo < near_paths(plan, x, y, kinds) < hi else 0.0


def within(place, r0, r1=None):
    """Weight: 1 inside r0 of a plan place (by name), or between r0 and r1."""
    def weight(plan, x, y):
        cx, cy = getattr(plan, place)[:2]
        d = math.hypot(x - cx, y - cy)
        return 1.0 if (d < r0 if r1 is None else r0 < d < r1) else 0.0
    return weight


# ================================================================ shared options and kits

PLANT = {'solid': False, 'align': .6, 'sink': .04, 'shadow': False, 'rt': False}     # shrubs and bushes keep their room
COVER = dict(PLANT, loose=True)                                                      # grass, weeds and flowers overlap
ROCK = {'align': .8, 'sink_frac': .22, 'tilt': 8}
PEBBLE = {'solid': False, 'align': .9, 'sink_frac': .25, 'tilt': 10, 'shadow': False, 'rt': False, 'loose': True}
DRIFT = {'solid': False, 'align': 1.0, 'sink': .05, 'yaw': 'random'}
LOG = {'solid': True, 'block': .85, 'align': 1.0, 'sink': .06, 'yaw': 'random'}      # low enough to step over
GRASS = ('SM_GV_Grass', 1, (.9, 1.5), dict(COVER, cull=7000))

HOUSEHOLD = (('SM_GS_BarrelA', 3, (.9, 1.05)), ('SM_GS_BarrelB', 2, (.9, 1.05)), ('SM_GS_CrateA', 3, (.85, 1.1)),
             ('SM_GS_CrateB', 3, (.85, 1.1)), ('SM_GS_PlasticCrateA', 2, (.9, 1.1)), ('SM_GS_PlasticCrateB', 2, (.9, 1.1)),
             ('SM_GS_Bucket', 2, (.9, 1.1)), ('SM_GS_Basket', 2, (.9, 1.1)), ('SM_GS_PlanterA', 2, (.9, 1.1)),
             ('SM_GS_PlanterB', 1, (.9, 1.1)), ('SM_GS_Pot', 2, (.9, 1.2)), ('SM_GS_WateringCan', 1, (.9, 1.1)),
             ('SM_GS_TrashCan', 2, (.95, 1.05)), ('SM_GS_GasBottle', 1, (.95, 1.05)), ('SM_GS_JerrycanA', 1, (.95, 1.05)),
             ('SM_GS_CompostBag', 1, (.9, 1.1)), ('SM_GS_Carton', 1, (.8, 1.2)), ('SM_GS_Tyre', 1, (.95, 1.05)))
GARDENING = (('SM_GS_PlanterA', 3, (.9, 1.1)), ('SM_GS_PlanterB', 2, (.9, 1.1)), ('SM_GS_PlanterC', 2, (.9, 1.1)),
             ('SM_GS_Pot', 3, (.9, 1.3)), ('SM_GS_SeedTray', 1, (.9, 1.1)), ('SM_GS_WateringCan', 1, (.9, 1.1)),
             ('SM_GS_Spade', 1, (.95, 1.05)), ('SM_GS_CompostBag', 2, (.9, 1.1)), ('SM_GS_Bucket', 1, (.9, 1.1)),
             ('SM_GS_Sprinkler', 1, (.9, 1.1)), ('SM_GS_ShrubD', 2, (.6, .9), PLANT))
WORKSHOP = (('SM_GS_ToolChest', 2, (.95, 1.05)), ('SM_GS_Toolbox', 2, (.9, 1.1)), ('SM_GS_ToolCart', 1, (.95, 1.05)),
            ('SM_GS_HandTruck', 1, (.95, 1.05)), ('SM_GS_Generator', 1, (.95, 1.05)), ('SM_GS_Compressor', 1, (.95, 1.05)),
            ('SM_GS_PropaneTank', 1, (.95, 1.05)), ('SM_GS_GasBottle', 2, (.95, 1.05)), ('SM_GS_JerrycanA', 2, (.95, 1.05)),
            ('SM_GS_JerrycanB', 1, (.95, 1.05)), ('SM_GS_BarrelA', 2, (.9, 1.05)), ('SM_GS_BarrelC', 2, (.9, 1.05)),
            ('SM_GS_PlasticCrateA', 2, (.9, 1.1)), ('SM_GS_Carton', 2, (.8, 1.2)), ('SM_GS_Can', 1, (.9, 1.2)))
INDUSTRY = (('SM_GS_Generator', 2, (.95, 1.05)), ('SM_GS_Compressor', 2, (.95, 1.05)), ('SM_GS_PropaneTank', 2, (.95, 1.05)),
            ('SM_GS_StorageCart', 2, (.95, 1.05)), ('SM_GS_HandTruck', 1, (.95, 1.05)), ('SM_GS_UtilityBoxA', 2, (.95, 1.05)),
            ('SM_GS_UtilityBoxB', 1, (.95, 1.05)), ('SM_GS_PowerBox', 1, (.95, 1.05)), ('SM_GS_BarrelA', 3, (.9, 1.05)),
            ('SM_GS_BarrelB', 2, (.9, 1.05)), ('SM_GS_BarrelC', 2, (.9, 1.05)), ('SM_GS_PlasticCrateA', 3, (.9, 1.1)),
            ('SM_GS_PlasticCrateB', 3, (.9, 1.1)), ('SM_GS_CrateA', 2, (.9, 1.1)), ('SM_GS_CrateC', 2, (.9, 1.1)),
            ('SM_GS_Tyre', 2, (.95, 1.05)), ('SM_GS_WheelRim', 1, (.95, 1.05)), ('SM_GS_PipeStraight', 1, (.95, 1.05)),
            ('SM_GS_PipeValve', 1, (.95, 1.05)))
MILITARY = (('SM_GS_MilCrate', 4, (.95, 1.05)), ('SM_GS_MilCrateOpen', 2, (.95, 1.05)), ('SM_GS_AmmoBox', 3, (.95, 1.05)),
            ('SM_GS_JerrycanB', 2, (.95, 1.05)), ('SM_GS_Generator', 1, (.95, 1.05)), ('SM_GS_Searchlight', 1, (.95, 1.05)),
            ('SM_GS_MedicalBox', 1, (.95, 1.05)), ('SM_GS_BarrelA', 1, (.9, 1.0)))
SHRUBS = (('SM_GS_ShrubA', 3, (.8, 1.2), PLANT), ('SM_GS_ShrubB', 3, (.8, 1.2), PLANT), ('SM_GS_ShrubC', 2, (.8, 1.2), PLANT),
          ('SM_GS_ShrubD', 2, (.8, 1.2), PLANT), ('SM_GV_Bush', 3, (.7, 1.1), PLANT))
WEEDS = (('SM_GS_WeedA', 3, (.8, 1.3), COVER), ('SM_GS_WeedB', 3, (.8, 1.3), COVER), ('SM_GS_WeedC', 2, (.8, 1.3), COVER),
         ('SM_GS_WeedD', 2, (.8, 1.3), COVER), ('SM_GS_WeedE', 2, (.8, 1.3), COVER), ('SM_GS_NettleA', 2, (.8, 1.2), COVER),
         ('SM_GS_NettleB', 2, (.8, 1.2), COVER), ('SM_GS_NettleC', 1, (.8, 1.2), COVER), ('SM_GS_DandelionA', 2, (.9, 1.3), COVER),
         ('SM_GS_DandelionB', 2, (.9, 1.3), COVER), ('SM_GS_SorrelA', 2, (.8, 1.2), COVER), ('SM_GS_SorrelB', 2, (.8, 1.2), COVER),
         ('SM_GS_HerbA', 2, (.8, 1.2), COVER), ('SM_GS_HerbB', 2, (.8, 1.2), COVER), ('SM_GS_PeriwinkleA', 2, (.8, 1.2), COVER),
         ('SM_GS_PeriwinkleB', 1, (.8, 1.2), COVER))
MOSSROCKS = tuple(('SM_GS_MossRock' + c, 1, (.7, 1.3), ROCK) for c in 'ABCDEFGHIJKLM')
BARE_ROCKS = (('SM_GS_Boulder', 2, (.5, 1.2), ROCK), ('SM_GS_Stone', 5, (.8, 2.4), ROCK))
ROCKS = BARE_ROCKS + MOSSROCKS
DEADWOOD = (('SM_GS_LogA', 2, (.8, 1.1), LOG), ('SM_GS_LogB', 2, (.8, 1.1), LOG), ('SM_GS_BranchA', 3, (.8, 1.2), DRIFT),
            ('SM_GS_BranchB', 3, (.8, 1.2), DRIFT), ('SM_GS_BranchC', 3, (.8, 1.2), DRIFT), ('SM_GS_BarkA', 1, (.8, 1.2), DRIFT),
            ('SM_GS_BarkB', 1, (.8, 1.2), DRIFT), ('SM_GS_StumpA', 1, (.8, 1.1), ROCK), ('SM_GS_StumpB', 1, (.8, 1.1), ROCK))
JUNK = (('SM_GS_Tyre', 3, (.95, 1.05), {'align': 1.0, 'tilt': 25, 'sink': .08}), ('SM_GS_WheelRim', 2, (.95, 1.05), {'align': 1.0, 'tilt': 30}),
        ('SM_GS_Can', 3, (.9, 1.2), {'solid': False, 'tilt': 40, 'yaw': 'random'}), ('SM_GS_JerrycanC', 1, (.95, 1.05), {'tilt': 20}),
        ('SM_GS_BarrelC', 1, (.9, 1.0), {'tilt': 6}), ('SM_GS_CrateC', 1, (.9, 1.1), {'tilt': 8}))
FENCE = {'module': ('SM_GS_FencePanel', 1, (1.0, 1.0), {'solid': True, 'block': 1.0, 'shadow': True, 'cull': 30000}),
         'post': ('SM_GS_FencePost', 1, (1.0, 1.0), {'solid': False, 'radius': .1, 'cull': 30000}), 'pitch': 1.92, 'turn': -90.0}
BARRIER_A = ('SM_GS_BarrierA', 1, (1.0, 1.0), {'solid': True, 'block': 1.0})
BARRIERS = {'module': BARRIER_A, 'pitch': 1.62, 'turn': -90.0,
            'kit': (BARRIER_A, ('SM_GS_BarrierB', 1, (1.0, 1.0), {'solid': True, 'block': 1.0}))}
POLES = (('SM_GS_PoleA', 1, (1.0, 1.0), {'solid': True, 'trunk': .14, 'radius': .4}),
         ('SM_GS_PoleB', 3, (1.0, 1.0), {'solid': True, 'trunk': .14, 'radius': .4}),
         ('SM_GS_PoleC', 1, (1.0, 1.0), {'solid': True, 'trunk': .14, 'radius': .4}))
CAR = ('SM_GS_CoveredCar', 1, (1.0, 1.0), {'solid': True, 'block': .9, 'block_h': 1.3, 'as': 'car'})
BIRCH = ('SM_GV_Birch', 3, (.6, .95), {'solid': True, 'trunk': .25, 'radius': 1.2})
SAPLING = ('SM_GV_Sapling', 3, (.8, 1.3), PLANT)

# ================================================================ Halcyon (level 6): the drowned harbour, overcast

HALCYON_TREES = (BIRCH, SAPLING, ('SM_GV_Oak', 1, (.35, .55), {'solid': True, 'trunk': .45, 'radius': 2.0}),
                 ('SM_GV_Bush', 4, (.7, 1.1), PLANT)) + SHRUBS


def halcyon_quay(plan):
    """The quay edge, 2 m in from where the sea starts, east and west of the Mole."""
    out = []
    for y0, y1 in ((-140.0, -10.0), (10.0, 220.0)):
        pts = []
        y = y0
        while y <= y1:
            pts.append((plan.shore_x(y) - 2.2, y))
            y += 4.0
        out.append((0.0, pts))
    return out


def halcyon_boats(plan):
    """Boats moored off the quays (hull at the scatter's boats' -0.9 m), and a few sunk in the Drowned Quarter."""
    rows = []
    k = 0
    for y in range(-128, 214, 19):
        if abs(y) < 24:
            continue
        x = plan.shore_x(y) + 9.0 + (k * 37 % 9)
        heading = math.degrees(math.atan2(1.0, plan.SHORE_WAVE / plan.SHORE_PERIOD * math.cos(y / plan.SHORE_PERIOD + .8)))
        rows.append(('SM_HN_Boat', x, float(y), heading + (k * 53 % 21) - 10.0, .9 + (k % 3) * .06, -0.9, {'solid': True, 'block': .7}))
        k += 1
    for k, (dx, dy, yaw, roll) in enumerate(((-30.0, -20.0, 40.0, 14.0), (20.0, 30.0, 160.0, -18.0), (-10.0, 55.0, 95.0, 10.0),
                                            (35.0, -45.0, 300.0, -12.0), (-48.0, 35.0, 210.0, 16.0))):
        x, y = plan.QUARTER[0] + dx, plan.QUARTER[1] + dy
        rows.append(('SM_HN_Boat', x, y, yaw, .85, -1.7, {'solid': True, 'block': .7, 'roll': roll, 'pitch': roll * .4}))
    return rows


def halcyon_waterfront(plan, x, y):
    sx = plan.shore_x(y)
    return 1.0 if sx - 16.0 < x < sx - 3.0 and -150.0 < y < 230.0 and abs(y) > 9.0 else 0.0


def halcyon_shore(plan, x, y):
    """Within a few metres of any water's edge: the bay, the Quarter, the Breach."""
    return 1.0 if any(plan.in_sea(x + dx, y + dy, 0.0) or plan.in_breach(x + dx, y + dy, -3.0)
                      for dx, dy in ((5, 0), (-5, 0), (0, 5), (0, -5))) else 0.0


RECIPES = {
    'L_Halcyon': {
        'exclude': lambda plan, x, y: plan.in_sea(x, y, .8) or plan.in_breach(x, y, 1.0),
        'water': 0.0,
        'buildings': ('SM_HN_House', 'SM_HN_Office', 'SM_HN_Shed', 'SM_HN_SignalHouse'),
        'layers': [
            {'kind': 'edges', 'set': 'Quay', 'lines': (halcyon_quay,), 'step': (7.5, 8.5), 'offset': (0.0, 0.0), 'centre': True,
             'one_side': True, 'yaw': 'along', 'kit': (('SM_HN_Bollard', 1, (1.0, 1.0)),), 'max_slope': 30.0,
             'margins': {'path': -0.5, 'pad': 0.0, 'keep': 0.0}},
            {'kind': 'points', 'set': 'Boats', 'rows': halcyon_boats, 'margins': {'placed': .5, 'solid': .8, 'building': 1.0}},
            {'kind': 'groves', 'set': 'Waterfront', 'spacing': 11.0, 'chance': .75, 'count': (2, 5), 'spread': 1.4,
             'weight': halcyon_waterfront, 'kit': (('SM_HN_Crate', 3, (.8, 1.0)), ('SM_GS_PlasticCrateA', 4, (.95, 1.05)),
                                                   ('SM_GS_PlasticCrateB', 4, (.95, 1.05)), ('SM_GS_BarrelA', 3, (.9, 1.0)),
                                                   ('SM_GS_BarrelB', 2, (.9, 1.0)), ('SM_GS_Lifebuoy', 2, (1.0, 1.0)),
                                                   ('SM_GS_Tyre', 2, (1.0, 1.0)), ('SM_GS_CrateA', 2, (.9, 1.0)),
                                                   ('SM_GS_JerrycanA', 1, (1.0, 1.0)), ('SM_GS_Bucket', 1, (1.0, 1.0)),
                                                   ('SM_GS_Basket', 2, (1.0, 1.0))),
             'margins': {'placed': .02, 'path': .4}},
            dict(FENCE, kind='runs', set='Fences', spacing=24.0, chance=.6, count=(3, 6), heading='street',
                 weight=lambda p, x, y: within('YARDS', 57.0, 125.0)(p, x, y) + within('MOLE_SOUTH', 30.0, 85.0)(p, x, y)),
            dict(BARRIERS, kind='runs', set='Barriers', spacing=20.0, chance=.7, count=(2, 4), heading='street',
                 weight=within('MOLE_SOUTH', 22.0, 80.0)),
            {'kind': 'groves', 'set': 'Cannery', 'spacing': 16.0, 'chance': .8, 'count': (3, 6), 'spread': 2.0,
             'weight': within('YARDS', 56.0, 125.0), 'kit': INDUSTRY, 'margins': {'placed': .03}},
            {'kind': 'groves', 'set': 'Checkpoints', 'spacing': 18.0, 'chance': .8, 'count': (3, 5), 'spread': 2.2,
             'weight': within('MOLE_SOUTH', 75.0), 'kit': MILITARY, 'margins': {'placed': .03}},
            {'kind': 'yards', 'set': 'Yards', 'chance': .65, 'clusters': (1, 2), 'items': (2, 4), 'gap': (.2, .6),
             'kit': HOUSEHOLD, 'themes': (('home', 5, (1, 1), {'kit': HOUSEHOLD}), ('garden', 2, (1, 1), {'kit': GARDENING}),
                                          ('workshop', 2, (1, 1), {'kit': WORKSHOP}))},
            {'kind': 'edges', 'set': 'Streets', 'paths': ('road', 'lane'), 'step': (7.0, 12.0), 'chance': .8, 'offset': (.3, 1.2), 'tries': 4,
             'kit': (('SM_GS_TrashCan', 3, (.95, 1.05)), ('SM_GS_PlanterA', 3, (.9, 1.1)), ('SM_GS_PlanterC', 2, (.9, 1.1)),
                     ('SM_ON_Bench', 3, (1.0, 1.0)), ('SM_GS_Hydrant', 1, (1.0, 1.0)), ('SM_GS_BarrelB', 1, (.9, 1.0)),
                     ('SM_GS_CrateB', 1, (.9, 1.0)), ('SM_GS_UtilityBoxA', 1, (1.0, 1.0)))},
            {'kind': 'edges', 'set': 'Poles', 'paths': ('road', 'lane'), 'step': (30.0, 36.0), 'offset': (.8, 2.0), 'one_side': True,
             'yaw': 'along', 'tries': 8, 'kit': POLES, 'margins': {'building': .1, 'gameplay': .6, 'keep': 0.0, 'pad': 0.0}},
            {'kind': 'edges', 'set': 'Street Trees', 'paths': ('road', 'lane'), 'step': (12.0, 18.0), 'chance': .9, 'offset': (1.0, 6.0),
             'yaw': 'random', 'tries': 8, 'kit': (BIRCH, SAPLING, ('SM_GV_Bush', 2, (.7, 1.0), PLANT)),
             'margins': {'building': .6, 'placed': .3, 'keep': 0.0, 'pad': 0.0}},
            {'kind': 'groves', 'set': 'Cars', 'spacing': 13.0, 'chance': .9, 'count': (1, 1), 'spread': 2.0, 'max_slope': 13.0,
             'weight': beside_streets(1.5, 14.0, ('road', 'lane')), 'kit': (CAR,), 'margins': {'building': .8, 'path': .5, 'car': 22.0}},
            {'kind': 'groves', 'set': 'Trees', 'spacing': 30.0, 'chance': .6, 'count': (3, 9), 'spread': 7.0, 'max_slope': 26.0,
             'weight': lambda p, x, y: off_streets(6.0, 26.0)(p, x, y) * (0.5 if x > -60 else 1.0), 'kit': HALCYON_TREES},
            {'kind': 'scatter', 'set': 'Rocks', 'spacing': 7.0, 'chance': .5, 'patch': 30.0, 'rim': .985, 'max_slope': 40.0,
             'weight': lambda p, x, y: max(0.15, min(1.0, (p.rim(x, y) - .7) * 4.0)), 'kit': ROCKS},
            {'kind': 'scatter', 'set': 'Shore', 'spacing': 3.2, 'chance': .45, 'patch': 18.0, 'weight': halcyon_shore,
             'max_slope': 32.0, 'kit': DEADWOOD + JUNK + (('SM_GS_Stone', 5, (.5, 1.4), ROCK),)},
            {'kind': 'scatter', 'set': 'Garden', 'spacing': 1.5, 'chance': .75, 'patch': 9.0, 'patch_cut': .2, 'open_under': 45.0,
             'zones': lambda p: [(p.GARDEN[0], p.GARDEN[1], 55.0)],
             'kit': (('SM_GV_Flowers', 6, (.8, 1.2), COVER),) + WEEDS[:8]},
            {'kind': 'scatter', 'set': 'Grass', 'spacing': 1.75, 'chance': .8, 'patch': 30.0, 'patch_cut': .12, 'max_slope': 34.0,
             'open_under': 45.0, 'kit': (GRASS,)},
            {'kind': 'scatter', 'set': 'Cover', 'spacing': 2.5, 'chance': .7, 'patch': 26.0, 'max_slope': 34.0, 'open_under': 45.0,
             'kit': WEEDS + (('SM_GV_Flowers', 3, (.7, 1.1), COVER), ('SM_GS_Stone', 3, (.2, .4), PEBBLE),
                             ('SM_GS_FernA', 1, (.7, 1.0), COVER), ('SM_GS_FernB', 1, (.7, 1.0), COVER))},
        ],
    },
}

# ================================================================ Morrow (level 8): the valley before morning, frost

PINE = ('SM_GV_Pine', 6, (.7, 1.15), {'solid': True, 'trunk': .35, 'radius': 1.6})
MORROW_TREES = (PINE, BIRCH, ('SM_GV_Snag', 2, (.7, 1.0), {'solid': True, 'trunk': .3, 'radius': 1.0}), ('SM_GV_Bush', 3, (.7, 1.1), PLANT),
                ('SM_GV_Sapling', 2, (.7, 1.0), PLANT), ('SM_GS_StumpA', 1, (.8, 1.1), ROCK), ('SM_GS_StumpB', 1, (.8, 1.1), ROCK))
WOODPILE = (('SM_GS_LogA', 4, (.7, .9), dict(LOG, align=.5)), ('SM_GS_LogB', 2, (.6, .8), dict(LOG, align=.5)),
            ('SM_GS_StumpB', 1, (.7, .9), ROCK), ('SM_GS_Bucket', 1, (1.0, 1.0)), ('SM_GS_Basket', 2, (1.0, 1.0)),
            ('SM_GS_Spade', 1, (1.0, 1.0)), ('SM_GS_BarrelB', 1, (.9, 1.0)))
FARMYARD = (('SM_GS_BarrelB', 3, (.9, 1.05)), ('SM_GS_CrateA', 3, (.85, 1.1)), ('SM_GS_CrateB', 2, (.85, 1.1)), ('SM_GS_Bucket', 3, (.9, 1.1)),
            ('SM_GS_Basket', 3, (.9, 1.1)), ('SM_GS_WateringCan', 1, (.9, 1.1)), ('SM_GS_CompostBag', 2, (.9, 1.1)),
            ('SM_GS_ToolCart', 1, (.95, 1.05)), ('SM_ON_Bench', 2, (1.0, 1.0)), ('SM_ON_Chair', 1, (1.0, 1.0)), ('SM_GS_Spade', 1, (1.0, 1.0)),
            ('SM_GS_PlanterA', 1, (.9, 1.1)), ('SM_GS_Pot', 1, (.9, 1.2)))


def morrow_orchard(plan):
    """Fruit trees in rows on both sides of the Orchard Road (the road's name)."""
    rows = []
    name, kind, half, pts = next(p for p in plan.PATHS if p[0] == 'Orchard Road')
    k = 0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        d = 4.0
        while d < length - 4.0:
            for side in (-1, 1):
                for row in range(3):
                    off = half + 7.0 + row * 7.0
                    px, py = ax + ux * d - uy * off * side, ay + uy * d + ux * off * side
                    mesh = ('SM_GV_Sapling', 'SM_GV_Beech', 'SM_GV_Oak')[(k + row) % 3]
                    scale = {'SM_GV_Sapling': 1.15, 'SM_GV_Beech': .42, 'SM_GV_Oak': .3}[mesh]
                    rows.append((mesh, px, py, (k * 47.0) % 360.0, scale * (0.92 + 0.08 * ((k * 7 + row) % 3)), None,
                                 {'solid': mesh != 'SM_GV_Sapling', 'trunk': .25, 'radius': 1.2}))
            d += 7.5
            k += 1
    return rows


RECIPES['L_Morrow'] = {
    'exclude': lambda plan, x, y: plan.in_gorge(x, y, 2.5) or plan.in_pond(x, y, 1.5) or plan.in_lake(x, y, 2.0) or plan.on_dam(x, y, 2.0),
    'water': None,
    'buildings': ('SM_HN_House',),
    'layers': [
        {'kind': 'points', 'set': 'Orchard', 'rows': morrow_orchard, 'margins': {'placed': .5, 'building': 1.5, 'path': 1.0}},
        {'kind': 'yards', 'set': 'Yards', 'chance': .65, 'clusters': (1, 2), 'items': (2, 4), 'gap': (.2, .6), 'kit': FARMYARD,
         'themes': (('farm', 5, (1, 1), {'kit': FARMYARD}), ('woodpile', 3, (1, 1), {'kit': WOODPILE}),
                    ('workshop', 1, (1, 1), {'kit': WORKSHOP}))},
        {'kind': 'edges', 'set': 'Streets', 'paths': ('road', 'lane'), 'step': (7.0, 12.0), 'chance': .8, 'offset': (.3, 1.2), 'tries': 4,
         'kit': (('SM_ON_Bench', 3, (1.0, 1.0)), ('SM_GS_TrashCan', 2, (.95, 1.05)), ('SM_GS_BarrelB', 2, (.9, 1.0)),
                 ('SM_GS_CrateA', 2, (.9, 1.0)), ('SM_GS_PlanterA', 1, (.9, 1.1)), ('SM_GS_Basket', 1, (1.0, 1.0)))},
        {'kind': 'edges', 'set': 'Telegraph Poles', 'paths': ('road', 'lane'), 'step': (30.0, 36.0), 'offset': (.8, 2.2), 'one_side': True,
         'yaw': 'along', 'tries': 8, 'kit': POLES, 'margins': {'building': .1, 'gameplay': .6, 'keep': 0.0, 'pad': 0.0}},
        {'kind': 'edges', 'set': 'Street Trees', 'paths': ('road', 'lane'), 'step': (12.0, 18.0), 'chance': .9, 'offset': (1.0, 6.0),
         'yaw': 'random', 'tries': 8, 'kit': (BIRCH, SAPLING, ('SM_GV_Bush', 2, (.7, 1.0), PLANT)),
         'margins': {'building': .6, 'placed': .3, 'keep': 0.0, 'pad': 0.0}},
        {'kind': 'groves', 'set': 'Woods', 'spacing': 26.0, 'chance': .75, 'count': (4, 11), 'spread': 8.0, 'max_slope': 30.0,
         'weight': lambda p, x, y: off_streets(8.0, 33.0)(p, x, y) * (0.35 + min(.65, max(0.0, (p.rim(x, y) - .45) * 1.5))),
         'kit': MORROW_TREES},
        {'kind': 'scatter', 'set': 'Rocks', 'spacing': 7.5, 'chance': .5, 'patch': 30.0, 'rim': .985, 'max_slope': 40.0,
         'weight': lambda p, x, y: max(0.12, min(1.0, (p.rim(x, y) - .65) * 3.0)) + (0.6 if p.in_gorge(x, y, 9.0) else 0.0), 'kit': ROCKS},
        {'kind': 'scatter', 'set': 'Deadwood', 'spacing': 6.0, 'chance': .4, 'patch': 22.0, 'max_slope': 30.0,
         'weight': off_streets(5.0, 20.0), 'kit': DEADWOOD},
        {'kind': 'scatter', 'set': 'Grass', 'spacing': 1.75, 'chance': .8, 'patch': 26.0, 'patch_cut': .15, 'max_slope': 32.0,
         'open_under': 45.0, 'kit': (('SM_GV_Grass', 9, (.9, 1.5), dict(COVER, cull=7000)), ('SM_GS_Stone', 1, (.2, .4), PEBBLE),
                                      ('SM_GS_BranchC', 1, (.7, 1.0), dict(DRIFT, loose=True)))},
    ],
}

# ================================================================ Ardent (level 11): the burning plain, harsh noon

DRY = (('SM_DN_Scrub0', 4, (.7, 1.3), PLANT), ('SM_DN_Scrub1', 4, (.7, 1.3), PLANT), ('SM_DN_Tuft', 7, (.8, 1.6), dict(COVER, cull=6000)),
       ('SM_Yucca_Debris_01a', 2, (.8, 1.3), COVER), ('SM_Yucca_Debris_02a', 2, (.8, 1.3), COVER), ('SM_Yucca_Debris_03a', 2, (.8, 1.3), COVER),
       ('SM_GS_BranchA', 1, (.7, 1.1), DRIFT), ('SM_GS_BranchC', 1, (.7, 1.1), DRIFT), ('SM_GS_Stone', 3, (.2, .4), PEBBLE))
DEAD = (('SM_GV_Snag', 2, (.55, .9), {'solid': True, 'trunk': .3, 'radius': 1.0}), ('SM_GS_StumpA', 3, (.8, 1.1), ROCK),
        ('SM_GS_StumpB', 3, (.8, 1.1), ROCK), ('SM_GS_LogA', 2, (.7, 1.0), LOG), ('SM_DN_Scrub0', 4, (.9, 1.5), PLANT),
        ('SM_GS_Boulder', 2, (.4, .9), ROCK), ('SM_GS_Stone', 3, (.9, 2.0), ROCK))
COMPANY = (('SM_GS_BarrelA', 3, (.9, 1.05)), ('SM_GS_BarrelC', 3, (.9, 1.05)), ('SM_GS_JerrycanA', 2, (.95, 1.05)),
           ('SM_GS_JerrycanC', 2, (.95, 1.05)), ('SM_GS_GasBottle', 2, (.95, 1.05)), ('SM_GS_CrateA', 2, (.85, 1.1)),
           ('SM_GS_CrateC', 2, (.85, 1.1)), ('SM_GS_Tyre', 2, (.95, 1.05)), ('SM_GS_WheelRim', 1, (.95, 1.05)),
           ('SM_GS_Bucket', 2, (.9, 1.1)), ('SM_GS_TrashCan', 2, (.95, 1.05)), ('SM_GS_Carton', 1, (.8, 1.2)),
           ('SM_GS_ToolChest', 1, (.95, 1.05)), ('SM_GS_Generator', 1, (.95, 1.05)), ('SM_GS_HandTruck', 1, (.95, 1.05)))


def ardent_out(plan, x, y):
    return not (plan.in_pan(x, y, 2.0) or plan.in_sink(x, y, 4.0) or plan.in_quarry(x, y, -6.0) or plan.in_works(x, y, 6.0))


def ardent_shore(plan, x, y):
    """The dry lake's old shoreline: a band 3 to 14 m outside the White Pan (its water comes back 38 cm deep)."""
    return 1.0 if plan.in_pan(x, y, 14.0) and not plan.in_pan(x, y, 3.0) and not plan.in_sink(x, y, 6.0) else 0.0


RECIPES['L_Ardent'] = {
    'exclude': lambda plan, x, y: plan.in_rent(x, y, 3.0) or plan.in_pan(x, y, 1.0) or plan.in_sink(x, y, 4.0) or plan.in_works(x, y, 5.0),
    'water': None,
    'buildings': ('SM_DN_House', 'SM_DN_Store'),
    # the Rent's ramp out of its bed and the road's broken ends (Reweave knits it), the Wise's camp, the station
    'keep': lambda p: [(p.rent_x(p.RENT_RAMP_Y) - 14.0, p.RENT_RAMP_Y, 20.0), (p.rent_x(p.ROAD_CROSS_Y) - 16.0, p.ROAD_CROSS_Y, 14.0),
                       (p.rent_x(p.ROAD_CROSS_Y) + 16.0, p.ROAD_CROSS_Y, 14.0), (p.CAMP[0], p.CAMP[1], 16.0), (p.STATION[0], p.STATION[1], 12.0),
                       (p.CONTROL[0] - 12.0, p.CONTROL[1], 14.0)],
    'layers': [
        {'kind': 'yards', 'set': 'Yards', 'chance': .7, 'clusters': (1, 2), 'items': (2, 4), 'gap': (.2, .6), 'kit': COMPANY,
         'themes': (('company', 5, (1, 1), {'kit': COMPANY}), ('workshop', 2, (1, 1), {'kit': WORKSHOP}))},
        {'kind': 'edges', 'set': 'Poles', 'paths': ('road',), 'step': (32.0, 38.0), 'offset': (2.0, 2.6), 'one_side': True, 'yaw': 'along', 'tries': 6,
         'kit': (('SM_DN_Pole', 1, (1.0, 1.0), {'solid': True, 'trunk': .14, 'radius': .3}),)},
        {'kind': 'edges', 'set': 'Roadside', 'paths': ('road', 'lane', 'track'), 'step': (8.0, 14.0), 'chance': .8, 'offset': (.4, 1.8), 'tries': 4,
         'kit': (('SM_GS_BarrelC', 3, (.9, 1.0), {'tilt': 4}), ('SM_GS_BarrelA', 2, (.9, 1.0)), ('SM_GS_JerrycanA', 2, (1.0, 1.0)),
                 ('SM_GS_Tyre', 3, (1.0, 1.0), {'align': 1.0, 'tilt': 20}), ('SM_GS_BarrierA', 2, (1.0, 1.0)), ('SM_GS_BarrierB', 1, (1.0, 1.0)),
                 ('SM_GS_CrateC', 2, (.9, 1.0), {'tilt': 5}), ('SM_GS_TrashCan', 1, (1.0, 1.0)), ('SM_DN_Scrub0', 3, (.9, 1.4), PLANT))},
        {'kind': 'groves', 'set': 'Wrecks', 'spacing': 22.0, 'chance': .3, 'count': (1, 1), 'spread': 2.0, 'max_slope': 13.0,
         'weight': lambda p, x, y: beside_streets(2.5, 14.0)(p, x, y) * (1.0 if ardent_out(p, x, y) else 0.0),
         'kit': (('SM_GS_CoveredCar', 1, (1.0, 1.0), {'solid': True, 'block': .9, 'block_h': 1.3, 'tilt': 3, 'as': 'car'}),),
         'margins': {'building': 1.0, 'path': .8, 'car': 45.0}},
        dict(FENCE, kind='runs', set='Fences', spacing=26.0, chance=.6, count=(3, 6), heading='street', weight=within('YARD', 95.0)),
        {'kind': 'groves', 'set': 'Rail Yard', 'spacing': 16.0, 'chance': .85, 'count': (3, 6), 'spread': 2.2,
         'weight': within('YARD', 95.0), 'kit': INDUSTRY},
        {'kind': 'groves', 'set': 'Quarry', 'spacing': 14.0, 'chance': .8, 'count': (3, 7), 'spread': 3.0, 'max_slope': 30.0,
         'weight': within('QUARRY', 115.0),
         'kit': (('SM_GS_Boulder', 3, (.5, 1.2), ROCK), ('SM_GS_Stone', 5, (1.2, 2.6), ROCK), ('SM_GS_Compressor', 1, (1.0, 1.0)),
                 ('SM_GS_Generator', 1, (1.0, 1.0)), ('SM_GS_BarrelC', 2, (.9, 1.0)), ('SM_GS_ToolCart', 1, (1.0, 1.0)))},
        {'kind': 'groves', 'set': 'Old Shore', 'spacing': 18.0, 'chance': .7, 'count': (2, 5), 'spread': 3.0, 'max_slope': 24.0, 'rim': .97,
         'weight': ardent_shore,
         'kit': (('SM_DN_Boat', 3, (1.0, 1.0), {'solid': True, 'block': .8, 'align': .9, 'tilt': 5, 'yaw': 'random'}), ('SM_GS_LogA', 2, (.7, 1.0), LOG),
                 ('SM_GS_BarrelC', 2, (.9, 1.0), {'tilt': 10}), ('SM_GS_Bucket', 1, (1.0, 1.0), {'tilt': 30}), ('SM_GS_Stone', 3, (.6, 1.4), ROCK))},
        {'kind': 'groves', 'set': 'Junk', 'spacing': 30.0, 'chance': .45, 'count': (3, 8), 'spread': 3.5,
         'weight': lambda p, x, y: (1.0 if math.hypot(x - p.TOWN[0], y - p.TOWN[1]) < 170.0 else 0.35) * (1.0 if ardent_out(p, x, y) else 0.0),
         'kit': JUNK + (('SM_GS_BarrelC', 2, (.9, 1.0), {'tilt': 12}), ('SM_GS_JerrycanC', 2, (1.0, 1.0), {'tilt': 25}),
                        ('SM_GS_CrateC', 1, (.9, 1.0), {'tilt': 10}), ('SM_GS_HandTruck', 1, (1.0, 1.0), {'tilt': 8}))},
        {'kind': 'groves', 'set': 'Dead Wood', 'spacing': 28.0, 'chance': .65, 'count': (2, 6), 'spread': 6.0, 'max_slope': 28.0,
         'weight': lambda p, x, y: off_streets(6.0, 26.0)(p, x, y) * (1.0 if ardent_out(p, x, y) else 0.0), 'kit': DEAD},
        {'kind': 'scatter', 'set': 'Rocks', 'spacing': 7.0, 'chance': .5, 'patch': 30.0, 'rim': .985, 'max_slope': 42.0,
         'weight': lambda p, x, y: max(0.15, min(1.0, (p.rim(x, y) - .65) * 3.0)), 'kit': BARE_ROCKS},
        {'kind': 'scatter', 'set': 'Scrub', 'spacing': 2.0, 'chance': .7, 'patch': 22.0, 'patch_cut': .25, 'max_slope': 34.0,
         'weight': lambda p, x, y: 1.0 if ardent_out(p, x, y) else 0.0, 'kit': DRY},
    ],
}

# ================================================================ the Threshold (level 10): an airless moon, deep space

STATION = (('SM_GS_MilCrate', 3, (.95, 1.05)), ('SM_GS_PlasticCrateA', 2, (.95, 1.05)), ('SM_GS_PlasticCrateB', 2, (.95, 1.05)),
           ('SM_GS_ToolChest', 2, (.95, 1.05)), ('SM_GS_Toolbox', 1, (.95, 1.05)), ('SM_GS_Generator', 2, (.95, 1.05)),
           ('SM_GS_Compressor', 2, (.95, 1.05)), ('SM_GS_PropaneTank', 2, (.95, 1.05)), ('SM_GS_GasBottle', 3, (.95, 1.05)),
           ('SM_GS_StorageCart', 1, (.95, 1.05)), ('SM_GS_UtilityBoxA', 2, (.95, 1.05)), ('SM_GS_UtilityBoxB', 1, (.95, 1.05)),
           ('SM_GS_PowerBox', 2, (.95, 1.05)), ('SM_TN_Drum', 3, (1.6, 2.6)), ('SM_GS_DuctVent', 1, (.95, 1.05)),
           ('SM_GS_Searchlight', 1, (.95, 1.05)), ('SM_GS_MedicalBox', 1, (.95, 1.05)), ('SM_TN_Beacon', 1, (1.0, 1.0)))
REGOLITH = (('SM_GS_Boulder', 2, (.35, 1.3), ROCK), ('SM_GS_Stone', 6, (.6, 2.8), ROCK))
# Flat, clear ground 8 to 45 m from a road, found with the planner: the south-west corner of each 4 by 3 array.
ARRAYS = ((-238.0, -48.0), (-64.0, -126.0), (-76.0, 78.0), (-388.0, 162.0), (92.0, 30.0))


def threshold_arrays(plan):
    """Solar panels in rows of four by three, by the Lodge, the Concourse and the Antenna Field."""
    return [('SM_TN_Solar', cx + i * 6.0, cy + j * 11.0, 0.0, 1.0, None, {'solid': True, 'radius': 2.4, 'box': True, 'block': .95, 'block_h': 3.1})
            for cx, cy in ARRAYS for i in range(4) for j in range(3)]


RECIPES['L_Threshold'] = {
    'exclude': lambda plan, x, y: plan.in_cut(x, y, 3.0) or plan.on_pad(x, y, 3.0),
    'water': None,
    'buildings': ('SM_TN_Module',),
    'layers': [
        {'kind': 'points', 'set': 'Arrays', 'rows': threshold_arrays, 'margins': {'placed': .3, 'path': .8}},
        {'kind': 'yards', 'set': 'Yards', 'chance': .7, 'clusters': (1, 2), 'items': (2, 5), 'gap': (.2, .6), 'kit': STATION},
        {'kind': 'groves', 'set': 'Antennas', 'spacing': 22.0, 'chance': .8, 'count': (1, 3), 'spread': 6.0,
         'weight': lambda p, x, y: 1.0 if math.hypot(x + 400.0, y - 10.0) < 95.0 else 0.08,
         'kit': (('SM_TN_Dish', 4, (.7, 1.1)), ('SM_TN_Truss', 1, (.5, .8)), ('SM_TN_TrussFallen', 1, (.6, 1.0), {'yaw': 'random'}),
                 ('SM_TN_Drum', 2, (1.6, 2.4)))},
        {'kind': 'groves', 'set': 'Earthward Cargo', 'spacing': 15.0, 'chance': .85, 'count': (3, 6), 'spread': 2.0,
         'weight': within('EARTH_PAD', 20.0, 85.0),
         'kit': MILITARY + (('SM_GS_PlasticCrateA', 2, (1.0, 1.0)), ('SM_TN_Drum', 2, (1.8, 2.4)))},
        {'kind': 'groves', 'set': 'Archeward Cargo', 'spacing': 15.0, 'chance': .8, 'count': (2, 5), 'spread': 2.4,
         'weight': within('ARCHE_PAD', 20.0, 85.0),
         'kit': (('SM_AN_Urn', 5, (.5, 1.0)), ('SM_AV_Crystal0', 2, (.4, .8), {'align': .6}), ('SM_AV_Crystal1', 1, (.4, .6), {'align': .6}),
                 ('SM_AN_Bench', 1, (1.0, 1.0)))},
        {'kind': 'edges', 'set': 'Roadside', 'paths': ('road', 'lane'), 'step': (9.0, 15.0), 'chance': .8, 'offset': (.4, 1.6), 'tries': 4,
         'kit': (('SM_TN_Beacon', 3, (1.0, 1.0)), ('SM_GS_PowerBox', 2, (1.0, 1.0)), ('SM_GS_UtilityBoxA', 2, (1.0, 1.0)),
                 ('SM_TN_Drum', 2, (1.8, 2.4)), ('SM_GS_PlasticCrateA', 2, (1.0, 1.0)), ('SM_GS_GasBottle', 1, (1.0, 1.0)))},
        {'kind': 'groves', 'set': 'Wreckage', 'spacing': 60.0, 'chance': .45, 'count': (2, 5), 'spread': 5.0,
         'weight': off_streets(10.0, 30.0),
         'kit': (('SM_TN_TrussFallen', 2, (.5, .9), {'yaw': 'random'}), ('SM_GS_PlasticCrateB', 2, (1.0, 1.0), {'tilt': 20}),
                 ('SM_GS_DuctStraight', 1, (1.0, 1.0), {'yaw': 'random', 'tilt': 10}), ('SM_GS_PipeStraight', 2, (1.0, 1.0), {'yaw': 'random'}),
                 ('SM_GS_Stone', 3, (1.0, 2.0), ROCK))},
        {'kind': 'scatter', 'set': 'Boulders', 'spacing': 6.0, 'chance': .55, 'patch': 28.0, 'rim': .99, 'max_slope': 45.0,
         'weight': lambda p, x, y: max(0.25, min(1.0, (p.rim(x, y) - .55) * 2.5)), 'kit': REGOLITH},
        {'kind': 'scatter', 'set': 'Regolith', 'spacing': 1.9, 'chance': .6, 'patch': 18.0, 'patch_cut': .25, 'max_slope': 38.0,
         'open_under': 45.0, 'kit': (('SM_GS_Stone', 1, (.12, .4), PEBBLE),)},
    ],
}

# ================================================================ the First Ones' cities on Arche

URN = ('SM_AN_Urn', 4, (.45, 1.0))
BENCH = ('SM_AN_Bench', 2, (1.0, 1.0))
ARCHE_HOME = (URN, ('SM_AN_Urn', 2, (.3, .45)), BENCH, ('SM_AV_Crystal0', 2, (.3, .55), {'solid': False, 'align': .5}))
RUBBLE = (('SM_GS_Stone', 5, (.7, 1.9), ROCK), ('SM_GS_Boulder', 2, (.4, .9), ROCK), ('SM_AN_ColumnBroken', 1, (.45, .8), {'tilt': 3}))
CRYSTALS = (('SM_AV_Crystal0', 5, (.5, 1.2), {'align': .6}), ('SM_AV_Crystal1', 3, (.5, 1.0), {'align': .6}),
            ('SM_AV_Crystal2', 1, (.4, .8), {'align': .5}))
ARCHE_COVER = (('SM_GV_Grass', 12, (.9, 1.5), dict(COVER, cull=7000)), ('SM_GS_Stone', 2, (.2, .4), PEBBLE),
               ('SM_AV_Crystal0', 1, (.2, .4), {'solid': False, 'align': .7, 'shadow': False, 'loose': True}))
COLUMN = ('SM_AN_Column', 1, (.5, .72), {'solid': True, 'block': .8})


def vessels(*materials):
    """The market's wares: the First Ones' own urns, and the treasure pack's pots and urns in the level's own glaze and
    metal (so they keep to its palette)."""
    out = [('SM_AN_Urn', 5, (.3, 1.0)), BENCH]
    for k, short in enumerate(('SM_ClayPot_01', 'SM_ClayPot_02', 'SM_ClayPot_03a', 'SM_ClayPot_03e', 'SM_Urn_02', 'SM_Urn_04a',
                               'SM_WaterPot_01a', 'SM_Urn_01a')):
        out.append((short, 2, (1.0, 1.5), {'material': materials[k % len(materials)], 'solid': k < 2}))
    return tuple(out)


def arche_like(exclude, lanterns=True, columns=(COLUMN,), court_chance=.5, colonnade_spacing=60.0, market=None, wares=None, extra=()):
    layers = [
        {'kind': 'courts', 'set': 'Courts', 'spacing': 64.0, 'chance': court_chance, 'weight': beside_streets(7.0, 60.0),
         'centre': ('SM_AN_Basin', 1, (.5, .78), {'solid': True, 'block': .9, 'block_h': 1.0}),
         'rings': (((BENCH,), 1.5, (2, 4), 'in'), ((URN,), .45, (2, 4), None))},
        {'kind': 'runs', 'set': 'Colonnades', 'spacing': colonnade_spacing, 'chance': .6, 'count': (3, 5), 'pitch': 8.0, 'module': COLUMN, 'kit': columns,
         'heading': 'street', 'radius': 1.3, 'weight': beside_streets(5.0, 40.0), 'max_drop': 1.5},
        {'kind': 'yards', 'set': 'Yards', 'chance': .65, 'clusters': (1, 2), 'items': (2, 4), 'gap': (.25, .7), 'kit': ARCHE_HOME},
        {'kind': 'edges', 'set': 'Streets', 'paths': ('road', 'lane'), 'step': (8.0, 13.0), 'chance': .8, 'offset': (.3, 1.3), 'tries': 4,
         'kit': (('SM_AN_Urn', 3, (.7, 1.0)), ('SM_AN_Bench', 3, (1.0, 1.0)))},
    ]
    if lanterns:
        layers.append({'kind': 'edges', 'set': 'Lanterns', 'paths': ('road', 'lane'), 'step': (24.0, 28.0), 'offset': (.8, 1.6), 'tries': 6,
                       'kit': (('SM_AN_Lantern', 1, (1.0, 1.0), {'solid': True, 'trunk': .2}),)})
    if market:
        layers.append({'kind': 'groves', 'set': 'Market', 'spacing': 9.0, 'chance': .85, 'count': (3, 7), 'spread': 1.5,
                       'weight': market, 'kit': wares, 'margins': {'placed': .03}})
    layers += list(extra) + [
        {'kind': 'groves', 'set': 'Rubble', 'spacing': 28.0, 'chance': .5, 'count': (3, 7), 'spread': 3.5, 'max_slope': 26.0,
         'weight': off_streets(4.0, 18.0), 'kit': RUBBLE},
        {'kind': 'groves', 'set': 'Crystals', 'spacing': 30.0, 'chance': .5, 'count': (3, 9), 'spread': 3.5, 'max_slope': 30.0,
         'weight': off_streets(6.0, 24.0), 'kit': CRYSTALS},
        {'kind': 'scatter', 'set': 'Rocks', 'spacing': 7.0, 'chance': .5, 'patch': 30.0, 'rim': .985, 'max_slope': 42.0,
         'weight': lambda p, x, y: max(0.12, min(1.0, (p.rim(x, y) - .65) * 3.0)), 'kit': BARE_ROCKS},
        {'kind': 'scatter', 'set': 'Grass', 'spacing': 1.75, 'chance': .8, 'patch': 26.0, 'patch_cut': .15, 'max_slope': 32.0,
         'open_under': 45.0, 'kit': ARCHE_COVER},
    ]
    return {'exclude': exclude, 'water': 0.0, 'buildings': ('SM_AN_House', 'SM_AN_Hall'), 'layers': layers}


RECIPES['L_Arche'] = arche_like(
    lambda plan, x, y: plan.in_water(x, y, 1.5) or plan.in_chasm(x, y, 3.0),
    columns=(COLUMN, ('SM_AN_ColumnBroken', 2, (.5, .72), {'solid': True, 'block': .8})), court_chance=.5, colonnade_spacing=40.0,
    extra=({'kind': 'groves', 'set': 'Crystal Garden', 'spacing': 10.0, 'chance': .8, 'count': (2, 6), 'spread': 3.0,
            'weight': lambda p, x, y: 1.0 if math.hypot(x - 170.0, y - 250.0) < 100.0 else 0.0, 'kit': CRYSTALS},))
RECIPES['L_Hesper'] = arche_like(
    lambda plan, x, y: plan.off_edge(x, y, 6.0) or plan.in_pool(x, y, 1.5) or plan.on_wall(x, y, 4.0) or plan.on_rock(x, y, 1.0),
    market=within('MARKET', 14.0, 70.0), wares=vessels('/Game/Hesper/Materials/MI_HS_Glaze', '/Game/Hesper/Materials/MI_HS_Bronze'),
    extra=({'kind': 'scatter', 'set': 'Reeds', 'spacing': 1.6, 'chance': .8, 'patch': 10.0, 'patch_cut': .2, 'open_under': 45.0,
            'zones': lambda p: [(40.0, -235.0, 95.0)], 'kit': (('SM_GV_Reeds', 5, (.8, 1.3), COVER), ('SM_GV_Grass', 3, (.9, 1.3), COVER))},
           {'kind': 'groves', 'set': 'Amber Garden', 'spacing': 12.0, 'chance': .75, 'count': (2, 5), 'spread': 3.0,
            'weight': within('GALLERIES', 95.0), 'kit': CRYSTALS}))
RECIPES['L_Asteria'] = arche_like(
    lambda plan, x, y: plan.in_rift(x, y, 3.0) or plan.in_pool(x, y, 1.5) or plan.on_rock(x, y, 1.0),
    lanterns=False,
    market=within('MARKET', 14.0, 70.0), wares=vessels('/Game/Asteria/Materials/MI_AS_Glaze', '/Game/Asteria/Materials/MI_AS_Silver'))


# ================================================================ Fallow (level 13): the city given back, bright spring

FLOWERS = (('SM_GS_DandelionA', 4, (.9, 1.4), COVER), ('SM_GS_DandelionB', 4, (.9, 1.4), COVER), ('SM_GS_DandelionC', 3, (.9, 1.4), COVER),
           ('SM_GS_PeriwinkleA', 3, (.9, 1.3), COVER), ('SM_GS_PeriwinkleB', 3, (.9, 1.3), COVER), ('SM_GS_PeriwinkleC', 2, (.9, 1.3), COVER),
           ('SM_GS_PeriwinkleD', 2, (.9, 1.3), COVER), ('SM_GS_SorrelA', 2, (.8, 1.2), COVER), ('SM_GS_SorrelC', 2, (.8, 1.2), COVER),
           ('SM_GS_HerbA', 2, (.8, 1.2), COVER), ('SM_GS_HerbC', 2, (.8, 1.2), COVER), ('SM_GS_HerbD', 2, (.8, 1.2), COVER),
           ('SM_GV_Flowers', 4, (.8, 1.2), COVER), ('SM_GS_WeedA', 1, (.8, 1.2), COVER), ('SM_GS_WeedC', 1, (.8, 1.2), COVER))
FERNS = tuple(('SM_GS_Fern' + c, 2, (1.0, 1.7), COVER) for c in 'ABCD') + (('SM_GV_Mushrooms', 1, (.9, 1.4), COVER),)
ROOTS = (('SM_GS_RootsA', 2, (.8, 1.2), DRIFT), ('SM_GS_RootsB', 2, (.8, 1.2), DRIFT), ('SM_GS_RootC', 1, (.8, 1.2), DRIFT),
         ('SM_GS_RootD', 1, (.8, 1.2), DRIFT), ('SM_GS_RootMatA', 2, (.8, 1.3), DRIFT), ('SM_GS_RootMatB', 2, (.8, 1.3), DRIFT))
STREET = (('SM_GS_Hydrant', 3, (1.0, 1.0)), ('SM_GS_TrashCan', 3, (.95, 1.05), {'tilt': 6}), ('SM_GS_BarrierA', 2, (1.0, 1.0)),
          ('SM_GS_BarrierB', 2, (1.0, 1.0)), ('SM_GS_Tyre', 2, (1.0, 1.0), {'align': 1.0, 'tilt': 20}), ('SM_GS_PlanterC', 3, (.9, 1.1)),
          ('SM_GS_UtilityBoxA', 2, (.95, 1.05)), ('SM_GS_UtilityBoxB', 1, (.95, 1.05)), ('SM_GS_PowerBox', 1, (.95, 1.05)),
          ('SM_GS_Manhole', 2, (1.0, 1.0), {'solid': False, 'align': 1.0}), ('SM_GS_PlasticCrateB', 1, (.9, 1.1), {'tilt': 12}),
          ('SM_GS_Carton', 1, (.8, 1.2), {'tilt': 10}), ('SM_GS_ShrubD', 3, (.6, 1.0), PLANT), ('SM_GS_NettleD', 2, (.9, 1.3), COVER),
          ('SM_GS_NettleE', 2, (.9, 1.3), COVER))


def fallow_out(plan, x, y):
    """Open city ground: out of the Cut, the Lido's pool, the Bowl, the cutting, the Mast's pad and the Close."""
    return not (plan.in_cut(x, y, 3.0) or plan.in_lido(x, y, 3.0) or plan.in_bowl(x, y, 3.0) or plan.in_cutting(x, y, plan.SHORE + 2.0) or
                plan.in_mast(x, y, 2.0) or plan.in_ring(x, y, 5.0))


def fallow_park(plan, x, y):
    return 1.0 if plan.in_park(x, y) and not plan.in_lido(x, y, 4.0) else 0.0


def fallow_green(plan, x, y):
    """Flower cover is thickest in the park, the square's orchard and along the streets' edges; thinner in the blocks."""
    if not fallow_out(plan, x, y):
        return 0.0
    d = near_paths(plan, x, y)
    edge = 1.0 if .2 < d < 6.0 else .45
    return max(edge, fallow_park(plan, x, y), 1.0 if math.hypot(x - plan.ORCHARD[0], y - plan.ORCHARD[1]) < 40.0 else 0.0)


RECIPES['L_Fallow'] = {
    'exclude': lambda plan, x, y: not fallow_out(plan, x, y),
    'water': None,
    'buildings': ('SM_FN_Block', 'SM_HN_House', 'SM_DN_House', 'SM_DN_Store', 'SM_GN_Ruin', 'SM_GN_Lab'),
    # the tramway's knots and their landings, the Lido's rim where the footbridge lands, the signal bridge's head, the
    # Bowl's stair head and relay, the Assembly's front
    'keep': lambda p: [(p.cut_x(p.TRAM_Y) - p.CUT_RIM - 8.0, p.TRAM_Y, 12.0), (p.cut_x(p.TRAM_Y) + p.CUT_RIM + 8.0, p.TRAM_Y, 12.0),
                       (p.cut_x(p.CUT_STEPS_Y) - 14.0, p.CUT_STEPS_Y, 18.0), (p.LIDO[0], p.LIDO[1] + p.LIDO_R + 6.0, 10.0),
                       (p.WALK_SHORE[0], p.WALK_SHORE[1] - 6.0, 12.0), (p.GATE[0] - 12.0, p.GATE[1], 16.0)] +
                      [(p.polar(p.BOWL, p.BOWL_STAIR_BEARING, p.BOWL_R + 6.0) + (12.0,))],
    'layers': [
        {'kind': 'yards', 'set': 'Yards', 'chance': .75, 'clusters': (1, 3), 'items': (2, 5), 'gap': (.2, .6), 'kit': HOUSEHOLD,
         'themes': (('household', 4, (1, 1), {'kit': HOUSEHOLD}), ('garden', 4, (1, 1), {'kit': GARDENING}), ('workshop', 1, (1, 1), {'kit': WORKSHOP}))},
        {'kind': 'edges', 'set': 'Kerbside', 'paths': ('road', 'track'), 'step': (7.0, 12.0), 'chance': .85, 'offset': (.4, 1.8), 'tries': 4, 'kit': STREET},
        {'kind': 'groves', 'set': 'Wrecks', 'spacing': 24.0, 'chance': .35, 'count': (1, 1), 'spread': 2.0, 'max_slope': 13.0,
         'weight': lambda p, x, y: beside_streets(2.0, 12.0, ('road',))(p, x, y) * (1.0 if fallow_out(p, x, y) else 0.0),
         'kit': (CAR,), 'margins': {'building': 1.0, 'path': .6, 'car': 30.0}},
        dict(BARRIERS, kind='runs', set='Order Barriers', spacing=60.0, chance=.5, count=(3, 5), heading='street',
             weight=lambda p, x, y: beside_streets(.5, 5.0, ('road',))(p, x, y) * (1.0 if x > p.CUT_X + 30.0 else 0.0)),
        dict(FENCE, kind='runs', set='Fences', spacing=34.0, chance=.5, count=(3, 7), heading='street',
             weight=lambda p, x, y: off_streets(6.0, 14.0)(p, x, y) * (0.0 if p.in_park(x, y) else 1.0)),
        {'kind': 'groves', 'set': 'Order Posts', 'spacing': 70.0, 'chance': .5, 'count': (3, 6), 'spread': 2.5,
         'weight': lambda p, x, y: beside_streets(1.5, 8.0, ('road',))(p, x, y) * (1.0 if x > p.CUT_X + 20.0 and fallow_out(p, x, y) else 0.0), 'kit': MILITARY},
        {'kind': 'groves', 'set': 'Park', 'spacing': 16.0, 'chance': .7, 'count': (2, 5), 'spread': 4.0, 'max_slope': 20.0, 'weight': fallow_park,
         'kit': SHRUBS + (('SM_GS_StumpA', 1, (.8, 1.1), ROCK), ('SM_GS_LogA', 1, (.8, 1.1), LOG), SAPLING)},
        {'kind': 'groves', 'set': 'Undergrowth', 'spacing': 9.0, 'chance': .75, 'count': (3, 7), 'spread': 3.0, 'max_slope': 30.0, 'rim': .97,
         'weight': lambda p, x, y: off_streets(3.0, 10.0)(p, x, y) * (1.0 if fallow_out(p, x, y) else 0.0),
         'kit': SHRUBS + (SAPLING, ('SM_GS_ShrubA', 2, (1.1, 1.6), PLANT), ('SM_GS_ShrubB', 2, (1.1, 1.6), PLANT))},
        {'kind': 'groves', 'set': 'Dead Wood', 'spacing': 22.0, 'chance': .6, 'count': (2, 5), 'spread': 4.0, 'max_slope': 28.0,
         'weight': lambda p, x, y: off_streets(5.0, 16.0)(p, x, y) * (1.0 if fallow_out(p, x, y) else 0.0), 'kit': DEADWOOD + ROOTS},
        {'kind': 'groves', 'set': 'Junk', 'spacing': 30.0, 'chance': .45, 'count': (3, 7), 'spread': 3.5,
         'weight': lambda p, x, y: (0.0 if p.in_park(x, y) else 1.0) * (1.0 if fallow_out(p, x, y) else 0.0), 'kit': JUNK},
        {'kind': 'scatter', 'set': 'Moss Rocks', 'spacing': 9.0, 'chance': .45, 'patch': 30.0, 'rim': .985, 'max_slope': 42.0,
         'weight': lambda p, x, y: max(0.2, min(1.0, (p.rim(x, y) - .6) * 3.0)) * (1.0 if fallow_out(p, x, y) else 0.0), 'kit': MOSSROCKS},
        {'kind': 'scatter', 'set': 'Ferns', 'spacing': 3.2, 'chance': .6, 'patch': 26.0, 'patch_cut': .35, 'max_slope': 36.0, 'open_under': 30.0,
         'weight': lambda p, x, y: off_streets(2.0, 9.0)(p, x, y) * (1.0 if fallow_out(p, x, y) else 0.0), 'kit': FERNS},
        {'kind': 'scatter', 'set': 'Flowers', 'spacing': 1.7, 'chance': .8, 'patch': 18.0, 'patch_cut': .2, 'max_slope': 34.0, 'open_under': 50.0,
         'weight': fallow_green, 'kit': FLOWERS},
        {'kind': 'scatter', 'set': 'Square Grass', 'spacing': 2.4, 'chance': .55, 'patch': 14.0, 'patch_cut': .3, 'max_slope': 30.0, 'open_under': 50.0,
         'weight': lambda p, x, y: (1.0 if near_paths(p, x, y) > .3 and fallow_out(p, x, y) and any(math.hypot(x - px, y - py) < r for px, py, r, _h in p.PADS) else 0.0),
         'kit': (GRASS,) + WEEDS},
    ],
}


# ================================================================ Eschatia (level 14): the far terraces, under the rings

SPIRES = (('SM_ZV_Spire0', 4, (.5, 1.0), {'solid': True, 'block': .7, 'align': .3}), ('SM_AV_Crystal2', 4, (.6, 1.2), {'align': .5}),
          ('SM_AV_Crystal1', 4, (.6, 1.2), {'align': .6}), ('SM_AV_Crystal0', 3, (.6, 1.3), {'align': .6}))


def eschatia_out(plan, x, y):
    """Where nothing is dressed: the ramps and their sides, the lift bays, the Tarn, the cliffs, the Keystone Court."""
    return (plan.on_ramp(x, y, 5.0) is not None or any(plan.in_bay(k, x, y) for k in range(4)) or plan.in_tarn(x, y, 4.0)
            or plan.near_cliff(x, y, 2.5) or plan.in_ring(x, y, 5.0))


def eschatia_cliff_foot(plan, x, y):
    """1 in the band 3 to 12 m out from a cliff's foot (crystal grows thick where the terraces meet), else 0."""
    for k in range(4):
        d = plan.edge_x(k, y) - x
        if 3.0 < d < 12.0:
            return 1.0
    return 0.0


def eschatia_recipe():
    recipe = arche_like(eschatia_out, court_chance=.6, colonnade_spacing=44.0, extra=(
        {'kind': 'groves', 'set': 'Cliff Crystal', 'spacing': 6.0, 'chance': .85, 'count': (3, 7), 'spread': 2.5, 'max_slope': 30.0,
         'weight': eschatia_cliff_foot, 'kit': SPIRES},
        {'kind': 'groves', 'set': 'Pale Crystal', 'spacing': 18.0, 'chance': .6, 'count': (3, 8), 'spread': 3.0, 'max_slope': 30.0,
         'weight': lambda p, x, y: off_streets(4.0, 30.0)(p, x, y) * (1.0 if p.in_pale(x, y) else .25), 'kit': CRYSTALS},
    ))
    layers = []
    for layer in recipe['layers']:
        if layer['set'] in ('Grass', 'Rubble'):
            continue      # the level's own scatter is the grass (in its twilight and crystal looks); unwoven stone never lies as rubble
        if layer['kind'] == 'edges':
            layer = dict(layer, paths=('road', 'track'))
        layers.append(layer)
    recipe['layers'] = layers
    recipe['water'] = None
    recipe['buildings'] = ('SM_AN_House', 'SM_AN_Hall', 'SM_YN_Gallery', 'SM_ZN_Tally', 'SM_ZN_Bower')
    # the lifts' feet and heads, the Stack Bound's thread and both its ends, where she links up to the Hanging Bound,
    # the Tarn's walk, the Closing Stone, Serith on each terrace
    recipe['keep'] = lambda p: ([(p.lift_spot(k)[0] - 5.0, p.lift_spot(k)[1], 8.0) for k in range(4)] + [(p.bay_back(k) + 5.0, p.LIFT_Y[k], 8.0) for k in range(4)]
                                + [(p.RINGSTONE[0], p.RINGSTONE[1], 18.0), (p.STACK_HEAD[0], p.STACK_HEAD[1], 14.0),
                                   ((p.RINGSTONE[0] + p.STACK_HEAD[0]) / 2.0, (p.RINGSTONE[1] + p.STACK_HEAD[1]) / 2.0, 22.0),
                                   (p.HANG_STAND[0], p.HANG_STAND[1], 12.0), (p.TARN[0], p.TARN[1] + p.TARN_R + 8.0, 12.0),
                                   (p.CLOSESTONE[0], p.CLOSESTONE[1], 14.0), (p.SERITH_1[0], p.SERITH_1[1], 9.0), (p.SERITH_2[0], p.SERITH_2[1], 9.0),
                                   (p.SERITH_3[0], p.SERITH_3[1], 9.0), (p.SERITH_SEAT[0], p.SERITH_SEAT[1], 10.0)]
                                + [(p.RISE_X[k] + p.RAMP_TOP + 6.0, p.RAMP_Y[k], 10.0) for k in range(4)]
                                + [(p.RISE_X[k] - p.RAMP_FOOT - 6.0, p.RAMP_Y[k], 10.0) for k in range(4)])
    return recipe


RECIPES['L_Eschatia'] = eschatia_recipe()


# ================================================================ Mneme (level 15): the moon of the eleven, under the galaxy's arm

WRECKAGE = (('SM_XN_Debris0', 4, (.6, 1.2), {'align': .8, 'tilt': 14, 'sink_frac': .12, 'yaw': 'random'}),
            ('SM_XN_Debris1', 3, (.6, 1.1), {'align': .5, 'tilt': 20, 'sink_frac': .15, 'yaw': 'random'}),
            ('SM_XN_Debris2', 3, (.6, 1.1), {'align': .9, 'tilt': 10, 'sink_frac': .10, 'yaw': 'random'}),
            ('SM_XN_Debris3', 3, (.8, 1.1), {'tilt': 12, 'sink_frac': .10}), ('SM_XN_Debris4', 2, (.8, 1.1), {'align': 1.0, 'sink': .05, 'yaw': 'random'}),
            ('SM_XN_Debris5', 3, (.8, 1.1), {'tilt': 10, 'sink_frac': .08}), ('SM_GS_PipeStraight', 2, (1.0, 1.0), {'yaw': 'random', 'align': 1.0}),
            ('SM_GS_DuctStraight', 1, (1.0, 1.0), {'yaw': 'random', 'tilt': 10}), ('SM_TN_TrussFallen', 1, (.4, .7), {'yaw': 'random'}))
SURVEY = (('SM_GS_PlasticCrateA', 3, (.95, 1.05)), ('SM_GS_PlasticCrateB', 3, (.95, 1.05)), ('SM_XN_Debris5', 3, (.9, 1.0)), ('SM_GS_ToolChest', 2, (.95, 1.05)),
          ('SM_GS_Toolbox', 2, (.95, 1.05)), ('SM_GS_Generator', 2, (.95, 1.05)), ('SM_GS_GasBottle', 2, (.95, 1.05)), ('SM_GS_PropaneTank', 1, (.95, 1.05)),
          ('SM_GS_StorageCart', 1, (.95, 1.05)), ('SM_GS_PowerBox', 2, (.95, 1.05)), ('SM_GS_MedicalBox', 1, (.95, 1.05)), ('SM_TN_Drum', 2, (1.6, 2.4)),
          ('SM_GS_JerrycanA', 1, (.95, 1.05)), ('SM_GS_Searchlight', 1, (.95, 1.05)))
VIGIL_CAMP = (('SM_AN_Urn', 5, (.5, 1.0)), ('SM_AN_Bench', 2, (1.0, 1.0)), ('SM_AN_Lantern', 2, (1.0, 1.0), {'solid': True, 'trunk': .2}),
              ('SM_AV_Crystal0', 2, (.4, .8), {'align': .6}), ('SM_AV_Crystal1', 1, (.4, .6), {'align': .6}), ('SM_ZV_Shard1', 3, (.8, 1.4), PEBBLE))
ICE_ROCK = (('SM_XV_IceRock0', 5, (.7, 1.6), ROCK), ('SM_XV_IceRock1', 4, (.7, 1.5), ROCK), ('SM_XV_IceRock2', 2, (.6, 1.3), ROCK),
            ('SM_XV_Penitent0', 2, (.7, 1.2), {'solid': True, 'block': .6, 'align': .2}))
# The Compact's two camps north of the Rift: the Just's east of the survey road, the Vigil's west of it (x, y, radius).
JUST_CAMP = (-226.0, 78.0, 56.0)
VIGIL_CAMP_AT = (-226.0, -78.0, 56.0)
# Sets that are gone years later: Content/Python/physis_mneme_level.dress_tags() gives their actors the tag MnemeBefore.
MNEME_BEFORE_SETS = ('Witness Camp', 'Just Camp', 'Vigil Camp', 'Roadside')


def mneme_out(plan, x, y):
    """Where nothing is dressed: the Rift and its lips, the Keel, the Headland's top, the Hold's bank, ramp and deck, the
    Mirror, and the road itself (no rubble on the road)."""
    return (plan.near_edge(x, y, 3.0) or plan.on_head(x, y, 2.0) or plan.in_mirror(x, y, 6.0) or near_paths(plan, x, y, ('road',)) < .6
            or (plan.BANK[0] - 4.0 <= x <= plan.BANK[1] + 4.0 and plan.BANK_RAMP[2] - 6.0 <= y <= plan.DECK[3] + 6.0))


def mneme_wrecks(lo, hi):
    """Weight: 1 between lo and hi metres from a wreck's middle (its debris yard), fading to 0 at hi + 20."""
    def weight(plan, x, y):
        d = min(math.hypot(x - wx, y - wy) for _n, wx, wy, _yaw, _size in plan.WRECKS)
        return 0.0 if d < lo else 1.0 if d < hi else max(0.0, 1.0 - (d - hi) / 20.0)
    return weight


def mneme_camp(camp):
    return lambda plan, x, y: 1.0 if math.hypot(x - camp[0], y - camp[1]) < camp[2] and near_paths(plan, x, y) > 3.0 else 0.0


RECIPES['L_Mneme'] = {
    'exclude': mneme_out,
    'water': None,
    'buildings': ('SM_XN_Shelter', 'SM_XN_Locker', 'SM_XN_Rollroom'),
    'skip_meshes': ('SM_XV_Frost', 'SM_KT_Sky'),
    # the Ward's hold and where she stands for it, both bridges' ends at the Rift, the Keel's foot, the years' landing
    'keep': lambda p: [(p.MIRROR_SOCKET[0], p.MIRROR_SOCKET[1], 16.0), (p.MIRROR_RELAY[0], p.MIRROR_RELAY[1], 12.0),
                       (p.MIRROR[0], p.MIRROR[1] + p.MIRROR_R + 8.0, 12.0), (p.RIFT_S - 8.0, p.RIFT_Y, 12.0), (p.RIFT_N + 8.0, p.RIFT_Y, 12.0),
                       (p.RIFT_S - 4.0, (p.RIFT_OUT[1] + p.RIFT_OUT[2]) / 2.0, 10.0), (p.KEEL[0][0] - 8.0, p.KEEL_Y, 14.0),
                       (p.BANK_RAMP[0] + 4.0, p.BANK_RAMP[2] - 6.0, 10.0), (p.MEMORIAL[0], p.MEMORIAL[1], p.MEMORIAL_R + 20.0),
                       (p.MEMORIAL_ARRIVE[0], p.MEMORIAL_ARRIVE[1], 12.0), (p.SIEGE[0], p.SIEGE[1], 22.0), (p.HARROW[0], p.HARROW[1], 22.0)],
    'layers': [
        {'kind': 'yards', 'set': 'Witness Camp', 'chance': .8, 'clusters': (1, 3), 'items': (2, 5), 'gap': (.2, .6), 'kit': SURVEY},
        {'kind': 'groves', 'set': 'Witness Camp', 'spacing': 11.0, 'chance': .8, 'count': (2, 5), 'spread': 2.0, 'weight': within('LEE', 14.0, 58.0),
         'kit': SURVEY},
        {'kind': 'groves', 'set': 'Just Camp', 'spacing': 10.0, 'chance': .85, 'count': (3, 6), 'spread': 2.0, 'weight': mneme_camp(JUST_CAMP),
         'kit': MILITARY + (('SM_GS_Generator', 1, (.95, 1.05)), ('SM_TN_Drum', 2, (1.6, 2.2)), ('SM_GS_BarrierA', 2, (1.0, 1.0)))},
        {'kind': 'groves', 'set': 'Vigil Camp', 'spacing': 10.0, 'chance': .8, 'count': (2, 5), 'spread': 2.4, 'weight': mneme_camp(VIGIL_CAMP_AT),
         'kit': VIGIL_CAMP},
        {'kind': 'edges', 'set': 'Roadside', 'paths': ('road',), 'step': (26.0, 34.0), 'chance': .9, 'offset': (1.0, 2.0), 'tries': 6,
         'kit': (('SM_XN_Beacon', 1, (1.0, 1.0), {'solid': True, 'trunk': .2}),)},
        {'kind': 'edges', 'set': 'Roadside', 'paths': ('road', 'track'), 'step': (14.0, 24.0), 'chance': .55, 'offset': (.8, 2.4), 'tries': 4,
         'kit': (('SM_GS_PlasticCrateA', 2, (1.0, 1.0)), ('SM_XN_Debris5', 2, (.9, 1.0)), ('SM_TN_Drum', 1, (1.6, 2.2)), ('SM_GS_PowerBox', 1, (1.0, 1.0)),
                 ('SM_XN_Debris3', 2, (.8, 1.0)))},
        {'kind': 'groves', 'set': 'Debris Yards', 'spacing': 8.0, 'chance': .8, 'count': (3, 8), 'spread': 3.0, 'max_slope': 30.0,
         'weight': mneme_wrecks(8.0, 46.0), 'kit': WRECKAGE},
        {'kind': 'groves', 'set': 'Far Debris', 'spacing': 34.0, 'chance': .5, 'count': (2, 5), 'spread': 4.5, 'max_slope': 30.0,
         'weight': off_streets(6.0, 26.0), 'kit': WRECKAGE},
        {'kind': 'scatter', 'set': 'Ice Rock', 'spacing': 6.0, 'chance': .55, 'patch': 28.0, 'rim': .99, 'max_slope': 45.0,
         'weight': lambda p, x, y: max(0.15, min(1.0, (p.rim(x, y) - .55) * 2.6)), 'kit': ICE_ROCK},
        {'kind': 'scatter', 'set': 'Ice Chips', 'spacing': 2.1, 'chance': .5, 'patch': 18.0, 'patch_cut': .3, 'max_slope': 38.0, 'open_under': 30.0,
         'kit': (('SM_XV_IceRock0', 1, (.10, .30), PEBBLE), ('SM_ZV_Shard0', 1, (.5, 1.0), PEBBLE))},
    ],
}
