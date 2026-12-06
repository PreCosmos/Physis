"""Gameplay for level 13, Fallow, the City Given Back (GAME_ROADMAP.md "Level 13"; Tools/fallow/README.md is the
contract). Still Points, the returners' camp and Roth's horns, the Cut (the tramway's knots: Resonance Link), the three
Repeaters (the Lido's: the footbridge standing only in the past, the Order's barricade and Settle, the breaker; the
Bowl's: the lattice and Light Step, the feed carried by Resonance Link to the earthing post; the Station's: the signal
bridge's span rewoven, the carrier and Dissonance, the breaker), the Mast's climb (Settle, Trace Reading, Light Step,
Dissonance, Resonance Link) and its four horns, the Close and the Adjutant, the Assembly (Roth's stage at the Redoubt's
door: Sit With; the Cipher: Settle), the Clockhouse and the city's echoes, the seed kiosk, caches, sealed vaults, the
Order by region, lights, Divinity Rays, tutorials and voices. Run through `fallow:scenario` (place) and `fallow:portal`
(the Center's sanctum current).

Fallow teaches nothing new: every lock is an ability learned elsewhere, and every piece that plays it is another
level's Blueprint used as it is (BP_SettleBarrier, BP_LinkNode, BP_Trace, BP_Weave, BP_Unison, BP_AbilitySocket,
BP_Stilled, BP_Platform, BP_Switch, BP_Requirement).

Positions are plan metres (physis_fallow_plan: x north, y east); Place's methods take centimetres. Everything placed
here is labelled 'Scene ...' in the outliner folder FallowScene (the level build owns the folder Fallow). Tokens, rooms
and tags are listed in Tools/fallow/README.md.

This module stands on the Threshold's scenario (its Place with traces, shells, lattices and stilled stages), loaded a
second time under another name, which stands on Asteria's, Arche's and the Grove's; Fallow's folder, meshes, voices,
enemies and Still Point rule are put in their globals.
"""
import importlib.util
import json
import math
import pathlib
import random
import types

import unreal

import physis_quest_hints
import physis_story_rays

import physis_fallow_lore as lore
import physis_fallow_plan as plan
import physis_fallow_tools as T
from physis_lore import image_name, voice_name

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
_spec = importlib.util.spec_from_file_location('physis_fallow_threshold', ROOT / 'Content/Python/physis_threshold_scenario.py')
th = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(th)
ast, ar, base = th.ast, th.ar, th.base

FALLOW = '/Game/Fallow'
MESHES = FALLOW + '/Meshes'
VOICES = FALLOW + '/Audio/Voice'
LEVEL = '/Game/Levels/L_Fallow'
CENTER_LEVEL = '/Game/Levels/L_CenterOfTheUniverse'
FOLDER = 'FallowScene'
M = 100.0
AMBER = (1.0, .62, .18)          # the Standing Order's lamps
SIGNAL = (1.0, .10, .08)         # the Cipher's carrier: signal red
LAMP = (1.0, .85, .62)           # the camp's lanterns
SILVER = (.80, .85, .95)
CHARGED_MATERIAL = FALLOW + '/Materials/M_FA_Charged'
STEEL_LOOK = FALLOW + '/Materials/MI_FA_Steel'
# The Center: the temple's top tier, 16 m from the Heartbloom on bearing 112.5 (east-south-east); she comes back 11 m
# out on the same bearing.
TEMPLE = (76000.0, 0.0)
SANCTUM = 3400.0 + 600.0
_B = math.radians(112.5)
PORTAL = (TEMPLE[0] + math.cos(_B) * 1600.0, TEMPLE[1] + math.sin(_B) * 1600.0, SANCTUM + 35.0)
RETURN = (TEMPLE[0] + math.cos(_B) * 1100.0, TEMPLE[1] + math.sin(_B) * 1100.0, SANCTUM + 120.0)
LOOKS = {'Maren': ('/Game/Conclave/People/Maren/BP_Maren',)}
# Who walks about, and how far from where they stand (cm): BP_NPC's own Roam.
ROAM = {'MarenFallow': 260.0, 'MarenRecord': 260.0, 'MarenAfter': 260.0, 'CassianQuiet': 200.0}
OWN = ('SM_FT_', 'SM_FN_', 'SM_FP_', 'SM_FE_', 'SM_FV_')

_threshold_mesh = th.mesh_asset


def mesh_asset(name):
    """A mesh by its name alone: Fallow's own, Ardent's (SM_D*), or another level's through the Threshold's lookup."""
    if name.startswith('/'):
        return base.asset(name)
    if name.startswith(OWN) or name == 'SM_AW_SignalSpan':
        return base.asset(MESHES + '/' + name)
    if name.startswith('SM_D'):
        return base.asset('/Game/Ardent/Meshes/' + name)
    return _threshold_mesh(name)


base.FOLDER, base.LEVEL, base.VOICES, base.STILL_UNTIL, base.mesh_asset = FOLDER, LEVEL, VOICES, ',cipher,', mesh_asset
ar.mesh_asset = ast.mesh_asset = th.mesh_asset = mesh_asset
ar.lore = types.SimpleNamespace(ARCHE_ENEMIES=lore.FALLOW_ENEMIES, MESSAGES=lore.MESSAGES)
ar.ANIMALS = {}            # every enemy here is a machine
ast.UMBRA_MATERIAL = CHARGED_MATERIAL
ast.VIOLET = SIGNAL
th.lore = lore             # Place.still reads lore.stilled_text only without pages
cm, turned, component, props, wrap, asset, cls, sub = base.cm, base.turned, base.component, base.props, base.wrap, base.asset, base.cls, base.sub
polar, heading = plan.polar, plan.heading


class Place(th.Place):
    def __init__(self, ground):
        super().__init__(ground)
        self.weaves = []

    def floor(self, x, y):
        return self.g.at(x, y)

    def ok(self, x, y, clear, still):
        mx, my = x / M, y / M
        if plan.rim(mx, my) > .9 or plan.in_cut(mx, my, 4.0) or plan.in_lido(mx, my, 3.0) or plan.in_bowl(mx, my, 4.0) or plan.in_ring(mx, my, 3.0) \
                or plan.in_cutting(mx, my, 4.0) or plan.in_mast(mx, my, 2.0):
            return False
        if any(math.hypot(x - sx, y - sy) < r + clear for sx, sy, r in self.solids):
            return False
        return not (still and any(math.hypot(x - sx, y - sy) < still for sx, sy in self.stills))

    def barricade(self, label, x, y, yaw, give='', z=None, folder='Barricades'):
        """BP_SettleBarrier as one of the Order's barricades (SM_FN_Barricade, amber, 8 m along its local y), sunk 40 cm
        into the ground, or standing on a deck whose top is z."""
        floor = self.g.at(x, y) - 40 if z is None else z
        actor = self.spawn('BP_SettleBarrier', 'Barricade ' + label, (x, y, floor), None, folder, Give=give)
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = self.reskin(actor, 'SM_FN_Barricade')
        if part:
            part.set_collision_profile_name('BlockAll')
        return actor

    def weave(self, label, mesh, place, yaw=0.0, give='', done='', hold=0.0, need=',reweave,', mark=(0.0, 0.0, 200.0), range_m=45.0, drift=600.0,
              folder='Weaves'):
        """BP_Weave (Kathodos's) with Fallow's own block-cut mesh (SM_AW_<Name> in /Game/Fallow/Meshes)."""
        actor = self.spawn('BP_Weave', label, place, None, folder, Need=need, Hide='', Give=give, Done=done, Hold=float(hold), Loom='', Limit=1,
                           Range=range_m * M, Drift=float(drift))
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        shape = component(actor, 'Shape')
        blocks = mesh_asset('SM_AW_' + mesh[6:])
        shape.set_static_mesh(blocks if blocks is not None else mesh_asset(mesh))
        for slot in range(shape.get_num_materials()):
            shape.set_material(slot, None)
        if blocks is not None:
            box = blocks.get_bounds().box_extent
            longest = 2 * max(box.x, box.y, box.z)
            reach = max(float(drift), .34 * longest)
            actor.set_editor_property('Drift', reach)
            shape.set_editor_property('bounds_scale', min(12.0, 1.5 + 4.0 * reach / longest))
        else:
            self.unset.append((label, 'no SM_AW_ blocks for ' + mesh))
        for name in ('Mark', 'Glow'):
            part = component(actor, name)
            if part:
                part.set_editor_property('relative_location', unreal.Vector(*mark))
        self.weaves.append(label)
        return actor

    def steel_flight(self, label, place, yaw, folder):
        """One of Halcyon's flights (SM_HN_Flight) standing as the Mast's steel stair: its pivot the middle of its run at
        its foot's height (cm)."""
        actor = self.mesh(label, 'SM_HN_Flight', place, yaw, 1.0, folder)
        look = asset(STEEL_LOOK, True)
        part = actor.static_mesh_component if actor is not None else None
        if part is not None and look is not None:
            for slot in range(part.get_num_materials()):
                part.set_material(slot, look)
        return actor


def pack(p, label, x, y, levels, room=0, spread=700.0, z=None):
    return base.pack(p, label, x, y, levels, room, spread, z)


def cache(p, n, title, x, y, z=None):
    token = ',fa_cache%d,' % n
    z = p.floor(x, y) if z is None else z
    p.mesh('Order Cache Stand %d' % n, 'SM_GS_MilCrate', (x, y, z - 3), 20.0 * n, 1.0, 'Items', solid=70)
    p.relic('Order Cache %d' % n, (x + 130.0, y, z + 110), token, lore.MESSAGES['cache'], divinity=40.0, mesh='SM_FN_Cache', scale=1.2)
    p.light('Cache Glow %d' % n, (x + 130.0, y, z + 160), (.55, .85, 1.0), 1300, 500, 'Items')
    p.site(title, x, y, 2, token)


def dress(p, label, rows, folder, origin=(0.0, 0.0)):
    for k, (mesh, x, y, yaw, scale, solid) in enumerate(rows):
        px, py = cm(origin[0] + x, origin[1] + y)
        p.mesh('%s %d' % (label, k), mesh, (px, py, p.g.at(px, py) - 3), yaw, scale, folder, solid=solid)


def scar(p, label, x, y, colour=AMBER, z=None, folder='Order', intensity=2400, radius=1400):
    """One of the Order's lights (its lamps amber, the Cipher's carrier red): out once the Cipher is settled."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 380), colour, intensity, radius, folder, ('FallowScar',))


def lamp(p, label, x, y, z=None, folder='Lamps', intensity=1800, radius=1200):
    """One of the camp's lanterns: warm, and it stays."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 260), LAMP, intensity, radius, folder)


def stand_at(p, x, y, z=None):
    return (x, y, (p.floor(x, y) if z is None else z) + 96.0)


def horn(p, label, spot, yaw):
    """One of the Assembly's public-address horns (SM_FN_Horn): Roth speaks through it."""
    x, y = cm(*spot)
    post = p.mesh('Horn ' + label, lore.HORN, (x, y, p.g.at(x, y) - 5), yaw, 1.0, 'Horns', solid=40)
    p.light('Horn Light ' + label, (x, y, p.g.at(x, y) + 520.0), SIGNAL, 700, 450, 'Horns', ('FallowScar',))
    return post


def repeater(p, label, x, y, z, yaw, folder):
    """A Repeater (SM_FN_Repeater) and its red lamp (out once the Cipher is settled)."""
    p.mesh(label + ' Repeater', 'SM_FN_Repeater', (x, y, z), yaw, 1.0, folder)
    scar(p, label + ' Repeater Light', x, y, SIGNAL, z=z + 500.0, intensity=5000, radius=1800, folder=folder)


# ---------------------------------------------------------------- the south

def verge(p):
    gx, gy = cm(*plan.VERGE)
    floor = p.g.at(gx, gy)
    p.spawn('BP_FallowCurrent', 'Current Home', (gx, gy, floor + 25), None, 'Verge', Need='', Dest=2, Radius=180.0)
    p.solids.append((gx, gy, 500))
    p.light('Current Glow', (gx, gy, floor + 600), (1.0, .8, .45), 6000, 2400, 'Verge')
    x, y = cm(*plan.VERGE_STILL)
    p.check('The Verge', x, y, lore.QUEST_ARRIVE, 800.0)
    p.marks['Arrival'] = p.at(x, y, 120)
    p.marker('Arrival', p.marks['Arrival'], 'FallowArrival', 'Verge')
    dress(p, 'Verge', (('SM_GS_BarrierA', 18.0, 10.0, 200.0, 1.0, 120), ('SM_GS_BarrierB', 20.0, 4.0, 190.0, 1.0, 120), ('SM_FN_Bench', -14.0, 12.0, 20.0, 1.0, 100),
                       ('SM_FN_Car0', 22.0, -12.0, 35.0, 1.0, 260), ('SM_FN_Lamp', -8.0, -16.0, 0.0, 1.0, 30), ('SM_FN_BusStop', -16.0, -6.0, 90.0, 1.0, 200),
                       ('SM_GS_TrashCan', -12.0, -9.0, 0.0, 1.0, 40)), 'Verge', plan.VERGE)
    cache(p, 1, 'Verge Cache', *cm(-470.0, 24.0))


def parkway(p):
    """The Order's first posts on the Parkway: its barriers, a tram left across the road."""
    px, py = cm(-420.0, 52.0)
    p.mesh('Parkway Tram', 'SM_FN_Tram', (px, py, p.g.at(px, py) - 5), 28.0, 1.0, 'Parkway', solid=700)
    dress(p, 'Parkway', (('SM_GS_BarrierA', -398.0, 50.0, 80.0, 1.0, 120), ('SM_GS_BarrierB', -396.0, 44.0, 95.0, 1.0, 120),
                         ('SM_FN_Car1', -366.0, 36.0, 250.0, 1.0, 260), ('SM_FN_Car2', -372.0, 46.0, 70.0, 1.0, 240), ('SM_GS_Searchlight', -390.0, 56.0, 200.0, 1.0, 60)),
          'Parkway')
    scar(p, 'Parkway Order Light', *cm(-392.0, 46.0))


def square(p):
    """Orchard Square: the returners' camp in front of the old tram depot, the dry fountain, the orchard, the seed kiosk
    (latticed: Tiller's request), the first of Roth's horns."""
    p.check('Orchard Square', *cm(*plan.SQUARE_STILL), 'Orchard Square. Cassian is at the old tram depot.')
    hx, hy = cm(*plan.DEPOT)
    p.mesh('Tram Depot', 'SM_DN_Station', (hx, hy, p.g.at(hx, hy) - 20), 60.0, 1.0, 'Square', solid=1100)
    dress(p, 'Camp', (('SM_DN_Tent', 10.0, 12.0, 30.0, 1.0, 300), ('SM_DN_Tent', 16.0, 2.0, 80.0, 1.0, 300), ('SM_GS_Lantern', 8.0, 6.0, 0.0, 1.0, 0),
                      ('SM_GS_CrateA', 13.0, 8.0, 20.0, 1.0, 60), ('SM_GS_CrateB', 12.0, 9.5, 50.0, 1.0, 60), ('SM_GS_Generator', 18.0, 9.0, 120.0, 1.0, 90),
                      ('SM_GS_JerrycanA', 17.0, 10.5, 0.0, 1.0, 0), ('SM_GS_WateringCan', 6.0, 10.0, 0.0, 1.0, 0)), 'Square', plan.DEPOT)
    for k, (dx, dy) in enumerate(((8.0, 6.0), (14.0, 10.0), (4.0, 14.0))):
        lamp(p, 'Camp Lantern %d' % k, *cm(plan.DEPOT[0] + dx, plan.DEPOT[1] + dy))
    fx, fy = cm(plan.SQUARE[0] + 6.0, plan.SQUARE[1] - 10.0)
    p.mesh('Square Fountain', 'SM_FN_Fountain', (fx, fy, p.g.at(fx, fy) - 5), 0.0, 1.0, 'Square', solid=330)
    p.mesh('Square Fountain Water', 'SM_FT_Disc', (fx, fy, p.g.at(fx, fy) + 45.0), 0.0, (2.5, 2.5, 1.0), 'Square', collide=False, shadow=False)
    dress(p, 'Square', (('SM_FN_Bench', -6.0, 12.0, 0.0, 1.0, 100), ('SM_FN_Bench', 14.0, 16.0, 180.0, 1.0, 100), ('SM_FN_Statue', -12.0, -8.0, 40.0, 1.0, 150),
                        ('SM_FN_Planter', 2.0, 8.0, 0.0, 1.0, 110), ('SM_FN_Planter', 16.0, -4.0, 0.0, 1.0, 110), ('SM_FN_Lamp', -18.0, 4.0, 0.0, 1.0, 30),
                        ('SM_FN_Lamp', 22.0, 10.0, 0.0, 1.0, 30)), 'Square', plan.SQUARE)
    # the seed kiosk: its doorway faces +x in the mesh; turned toward the square
    kx, ky = cm(*plan.KIOSK)
    kz = p.g.at(kx, ky)
    yaw = plan.heading(plan.KIOSK, plan.SQUARE)
    p.mesh('Seed Kiosk', 'SM_FN_Kiosk', (kx, ky, kz - 10), yaw, 1.0, 'Square', solid=0)
    a = math.radians(yaw)
    door = (kx + math.cos(a) * 300.0, ky + math.sin(a) * 300.0)
    p.lattice('Kiosk Lattice', (door[0], door[1], kz + 20.0), yaw, ',fa_kiosk,', 600.0, lore.MESSAGES['lattice'], (1.0, .7, .35), 'Square')
    p.relic('The Seed Tin', (kx, ky, kz + 120.0), ',fa_seed,', lore.MESSAGES['seed'], ',tiller_f,', mesh='SM_FN_SeedTin', scale=1.6)
    p.solids.append((kx, ky, 500))
    p.marks['Kiosk door'] = stand_at(p, door[0] + math.cos(a) * 300.0, door[1] + math.sin(a) * 300.0)
    horn(p, 'Square', plan.HORN_SQUARE, 0.0)
    for row in lore.PEOPLE:
        if row[5][0] < -230.0:
            p.solids.append((row[5][0] * M, row[5][1] * M, 250))
    cache(p, 2, 'Square Cache', *cm(-340.0, 60.0))


# ---------------------------------------------------------------- the Cut

def cut(p):
    """The Cut: the bridges were blown, and the tramway's middle pier still stands. A knot hangs over the pier's top and
    another over each bank (Resonance Link carries her: the map's barrier, never changed). The steps climb the south wall
    in the west; the Order holds the north bank."""
    y = plan.TRAM_Y
    mx = plan.cut_x(y)
    px, py = cm(mx, y)
    bed = p.g.at(px, py)
    zs, zn = p.g.at(*cm(mx - plan.CUT_RIM - 2.0, y)), p.g.at(*cm(mx + plan.CUT_RIM + 2.0, y))
    top = (zs + zn) / 2.0
    pier = p.mesh('Tramway Pier', 'SM_FN_Pier', (px, py, top - (plan.CUT_DEPTH + .3) * M), 0.0, 1.0, 'Cut')
    south = cm(mx - plan.CUT_RIM - 5.0, y)
    north = cm(mx + plan.CUT_RIM + 5.0, y)
    k_south = p.anchor('Cut Knot South', south[0], south[1], range_m=27.0, lift=380.0, folder='Cut')
    k_pier = p.anchor('Cut Knot Pier', px, py, top, range_m=27.0, lift=380.0, folder='Cut')
    k_north = p.anchor('Cut Knot North', north[0], north[1], range_m=27.0, lift=380.0, folder='Cut')
    p.chain('Cut', stand_at(p, south[0] - 500.0, south[1]), [k_pier, k_north])
    p.chain('Cut back', stand_at(p, north[0] + 500.0, north[1]), [k_pier, k_south])
    for k, (sx_, sy_) in enumerate(((south[0], south[1] - 300.0), (north[0], north[1] + 300.0))):
        p.mesh('Tram Mast %d' % k, 'SM_FN_TramMast', (sx_, sy_, p.g.at(sx_, sy_) - 10), 0.0, 1.0, 'Cut', solid=40)
        p.light('Tram Mast Light %d' % k, (sx_, sy_, p.g.at(sx_, sy_) + 500.0), (.45, 1.0, .6), 900, 800, 'Cut')
    p.marks['Cut south'] = stand_at(p, south[0] - 300.0, south[1])
    p.marks['Cut pier'] = (px, py, top + 96.0)
    p.marks['Cut north'] = stand_at(p, north[0] + 300.0, north[1])
    p.marks['Cut bed'] = stand_at(p, *cm(mx, y + 14.0))
    bx, by = cm(mx + plan.CUT_RIM + 26.0, y - 18.0)
    pack(p, 'Bank Order', bx, by, (2, 1, 1, 3), 1301, 700)
    p.encounter('Bank Order', bx, by, 1301, ',fa_bank,', 'The Order on the Cut\'s north bank is down.')
    scar(p, 'Bank Order Light', *cm(mx + plan.CUT_RIM + 20.0, y - 10.0))


def crossing(p):
    mx_, my_ = cm(*plan.CROSSING)
    p.check('The Crossing', mx_, my_, lore.QUEST_FOUR)
    horn(p, 'Crossing', plan.HORN_CROSSING, 180.0)
    dress(p, 'Crossing', (('SM_FN_Tram', 14.0, -14.0, 100.0, 1.0, 700), ('SM_FN_Bench', 14.0, 9.0, 10.0, 1.0, 100), ('SM_FN_BusStop', -16.0, -12.0, 45.0, 1.0, 200),
                          ('SM_FN_Lamp', 6.0, 8.0, 0.0, 1.0, 30), ('SM_GS_Hydrant', -6.0, 10.0, 0.0, 1.0, 30)), 'Crossing', plan.CROSSING)
    cache(p, 3, 'Crossing Cache', *cm(-60.0, 48.0))
    rx, ry = cm(*plan.CROSSING)
    p.require('The Repeaters', (rx, ry, p.g.at(rx, ry) + 900.0), (',fa_rep1,', ',fa_rep2,', ',fa_rep3,'), ',fa_quiet,', lore.MESSAGES['quiet'])


# ---------------------------------------------------------------- the Repeaters

def lido_repeater(p):
    """The Lido Repeater: on the Rock in the drained pool. The footbridge from the east rim stands only in the past
    (Trace Reading: ,fa_walk,), the Order's barricade stands over the breaker (Settle: ,fa_lwall,), the breaker
    (,fa_rep1,)."""
    p.check('Founders\' Park', *cm(*plan.LIDO_STILL), 'Founders\' Park. The first Repeater is on the Rock in the Lido.')
    sx, sy = plan.LIDO
    deck = plan.LIDO_Z * M
    cx, cy = cm(sx, sy)
    p.mesh('The Rock', 'SM_FN_Rock', (cx, cy, (plan.LIDO_Z - plan.LIDO_DEPTH) * M - 10.0), 0.0, 1.0, 'Lido')
    bx, by = cm(sx, sy + plan.ROCK_R + 8.0)
    p.trace('Lido Footbridge', 'SM_FN_Footbridge', (bx, by, deck), 90.0, give=',fa_walk,', done=wrap(lore.MESSAGES['walk']), range_m=42.0, folder='Lido')
    p.light('Footbridge Light', (cx, cy + (plan.LIDO_R + 2.0) * M, deck + 380.0), SILVER, 1100, 900, 'Lido')
    repeater(p, 'Lido', cx - 150.0, cy - 100.0, deck, 30.0, 'Lido')
    vx, vy = cx - 250.0, cy + 150.0
    wall = p.barricade('Lido Breaker', vx, vy + 110.0, 90.0, ',fa_lwall,', z=deck - 10.0, folder='Lido')
    if wall is not None:
        wall.set_actor_scale3d(unreal.Vector(1.0, .45, 1.0))
    p.switch('Lido Breaker', (vx, vy, deck), 90.0, 'SM_FN_Breaker', True, None, 'Lido', Need=',fa_lwall,', Give=',fa_rep1,',
             Denied=lore.MESSAGES['breaker_wall'], Done=lore.MESSAGES['rep1'], Reach=300.0)
    p.marks['Lido rim'] = (cx, cy + (plan.LIDO_R + 3.0) * M, deck + 96.0)
    p.marks['Lido bridge'] = (bx, by, deck + 96.0)
    p.marks['Rock'] = (cx, cy + (plan.ROCK_R - 2.0) * M, deck + 96.0)
    p.marks['Lido breaker'] = (vx, vy + 260.0, deck + 96.0)
    p.marks['Lido floor'] = (cx + 1200.0, cy, (plan.LIDO_Z - plan.LIDO_DEPTH) * M + 150.0)
    dress(p, 'Park', (('SM_FN_Bandstand', 44.0, 36.0, 0.0, 1.0, 450), ('SM_FN_Bench', 30.0, 44.0, 200.0, 1.0, 100), ('SM_FN_Bench', 34.0, -30.0, 20.0, 1.0, 100),
                      ('SM_FN_Statue', -36.0, 30.0, 120.0, 1.0, 150), ('SM_FN_Lamp', 26.0, 30.0, 0.0, 1.0, 30), ('SM_FN_Bench', -30.0, -34.0, 300.0, 1.0, 100)),
          'Lido', plan.LIDO)
    for k, (dx, dy, level) in enumerate(((30.0, 34.0, 2), (36.0, 18.0, 1), (24.0, 50.0, 1), (40.0, 40.0, 5), (10.0, 52.0, 3))):
        p.enemy(level, 'Park Order %d' % k, (sx + dx) * M, (sy + dy) * M, 1311)
    p.encounter('Park Order', *cm(sx + 30.0, sy + 36.0), 1311, ',fa_lg,', 'The Order in Founders\' Park is down.')
    scar(p, 'Park Order Light', *cm(sx + 28.0, sy + 40.0))


def bowl_repeater(p):
    """The Bowl Repeater: the grand stair down from the rim in two flights (and the stagehands' ramp winding round the
    tiers); on the stage the Repeater, the Order's lattice across the stage front (Light Step: ,fa_blat,), then its feed
    ('power') carried by Resonance Link from the stage to the lighting mast on the rim and into the tram feeder's earthing
    post (,fa_rep2,)."""
    p.check('The Bowl', *cm(*plan.BOWL_STILL), 'The Bowl. The second Repeater is on the stage.')
    qx, qy = plan.BOWL
    rim = plan.BOWL_RIM_Z * M
    b = plan.BOWL_STAIR_BEARING
    for k, (r_, depth) in enumerate(plan.BOWL_STAIRS):
        sx_, sy_ = cm(*plan.polar(plan.BOWL, b, r_))
        p.mesh('Bowl Stair %d' % k, 'SM_FN_BowlStair', (sx_, sy_, rim - depth * M), b, 1.0, 'Bowl')
    p.marks['Bowl rim'] = stand_at(p, *cm(*plan.polar(plan.BOWL, b, plan.BOWL_R + 7.0)))
    mid = plan.polar(plan.BOWL, b, plan.BOWL_STAIRS[0][0] - 12.5)
    p.marks['Bowl tier'] = (mid[0] * M, mid[1] * M, rim - 10.0 * M + 96.0)
    p.marks['Bowl stage'] = stand_at(p, *cm(*plan.polar(plan.BOWL, b, 14.0)))
    cx, cy = cm(qx, qy)
    floor = p.g.at(cx, cy)
    back = plan.polar(plan.BOWL, b + 180.0, 9.0)
    p.mesh('Stage Shell', 'SM_FN_StageShell', (back[0] * M, back[1] * M, floor - 5), b, 1.0, 'Bowl')
    repeater(p, 'Bowl', cx, cy, floor - 5, 30.0, 'Bowl')
    lat = plan.polar(plan.BOWL, b, 6.0)
    p.lattice('Bowl Lattice', (lat[0] * M, lat[1] * M, floor + 20.0), b, ',fa_blat,', 700.0, lore.MESSAGES['lattice'], (1.0, .7, .35), 'Bowl')
    src = plan.polar(plan.BOWL, b, 4.0)
    source = p.node('Stage Feed', (src[0] * M, src[1] * M, floor + 230.0), 1, 'power', need=',fa_blat,', reach_m=78.0, range_m=80.0, folder='Bowl')
    # the relay stands on the second tier beside the stair's landing, in sight of the stage below and, by its height, of
    # the earthing post beyond the rim (a relay on the rim itself lost the thread: the rim's edge hid the stage)
    rl = plan.polar(plan.polar(plan.BOWL, b, 43.0), b + 90.0, 7.0)
    tx, ty = cm(*rl)
    tz = rim - 10.0 * M
    p.mesh('Lighting Mast', 'SM_FN_TramMast', (tx + 150.0, ty, tz - 15), 0.0, 2.6, 'Bowl', solid=60)
    relay = p.node('Lighting Mast Relay', (tx, ty, tz + 2000.0), 3, 'power', reach_m=95.0, range_m=95.0, folder='Bowl')
    wx, wy = cm(*plan.BOWL_EARTH)
    p.mesh('Earthing Post', 'SM_GS_PowerBox', (wx + 120.0, wy, p.g.at(wx, wy) - 5), 0.0, 1.5, 'Bowl', solid=80)
    socket = p.node('Earthing Post Socket', (wx, wy, p.g.at(wx, wy) + 300.0), 2, 'power', give=',fa_rep2,', done=lore.MESSAGES['rep2'], range_m=95.0,
                    folder='Bowl')
    p.flow('Bowl Feed', [source, relay, socket])
    p.marks['Bowl lattice'] = stand_at(p, *cm(*plan.polar(plan.BOWL, b, 11.0)))
    p.marks['Bowl relay'] = (mid[0] * M, mid[1] * M, rim - 10.0 * M + 96.0)
    p.marks['Bowl earth'] = stand_at(p, wx + 500.0, wy + 300.0)
    scar(p, 'Bowl Glow', cx, cy, SIGNAL, intensity=7000, radius=2600, folder='Bowl')
    for k, (bb, r, level) in enumerate(((0.0, 16.0, 4), (120.0, 15.0, 3), (300.0, 17.0, 4), (60.0, 18.0, 1), (170.0, 12.0, 5))):
        ex, ey = plan.polar(plan.BOWL, bb, r)
        p.enemy(level, 'Bowl Order %d' % k, ex * M, ey * M, 1321, p.g.at(ex * M, ey * M))
    p.encounter('Bowl Order', cx, cy, 1321, ',fa_bg,', 'The Order in the Bowl is down.')
    scar(p, 'Bowl Order Light', *cm(qx - 10.0, qy + 12.0))


def station_repeater(p):
    """The Station Repeater: on the signal cabin's deck in the cutting. The signal bridge runs out from the street; its
    last span fell (Reweave knits it for good: ,fa_span,); on the deck the Repeater sealed in the Cipher's carrier
    (Dissonance: ,fa_sfield,) with its breaker inside it (,fa_rep3,)."""
    p.check('Central Station', *cm(*plan.STATION_STILL), 'Central Station. The third Repeater is on the signal cabin, out over the tracks.')
    floor = plan.CUTTING_Z * M
    deck = plan.CABIN_Z * M
    hx, hy = cm(*plan.SHED)
    p.mesh('Train Shed', 'SM_FN_Shed', (hx, hy, floor - 10), 0.0, 1.0, 'Station')
    wx = plan.WALK_SHORE[0]
    for k in range(plan.WALK_SECTIONS):
        px, py = cm(wx, plan.WALK_SHORE[1] + 6.0 + 12.0 * k)
        p.mesh('Signal Bridge %d' % k, 'SM_FN_Walk', (px, py, deck - plan.WALK_UP * M), 90.0, 1.0, 'Station')
    end = plan.WALK_SHORE[1] + 12.0 * plan.WALK_SECTIONS
    tx, ty = cm(wx, end + 8.0)
    p.weave('Signal Span', 'SM_FN_SignalSpan', (tx, ty, deck), 90.0, give=',fa_span,', done=lore.MESSAGES['span'], mark=(0.0, 0.0, 250.0), range_m=45.0,
            drift=600.0, folder='Station')
    p.marks['Bridge head'] = (wx * M, (plan.WALK_SHORE[1] + 2.0) * M, deck + 96.0)
    p.marks['Bridge end'] = (wx * M, (end - 3.0) * M, deck + 96.0)
    p.marks['Span'] = (tx, ty, deck + 96.0)
    cx, cy = cm(*plan.CABIN)
    p.mesh('Signal Cabin', 'SM_FN_Cabin', (cx, cy, floor - 10.0), 0.0, 1.0, 'Station')
    rx, ry = cx + 150.0, cy - 50.0
    repeater(p, 'Station', rx, ry, deck, 30.0, 'Station')
    p.shell('Cabin Carrier', rx, ry, deck - 10.0, ',fa_sfield,', 'The carrier round the Repeater breaks.', 3.0, 1.1, folder='Station')
    vx, vy = rx - 180.0, ry + 60.0
    p.switch('Station Breaker', (vx, vy, deck), 180.0, 'SM_FN_Breaker', True, None, 'Station', Need=',fa_sfield,', Give=',fa_rep3,',
             Denied=lore.MESSAGES['breaker_field'], Done=lore.MESSAGES['rep3'], Reach=300.0)
    p.marks['Cabin'] = (cx, cy - (plan.CABIN_R - 1.2) * M, deck + 96.0)
    p.marks['Station breaker'] = (vx - 120.0, vy - 200.0, deck + 96.0)
    p.marks['Cutting'] = (cx + 2500.0, cy, floor + 150.0)
    # rolling stock left on the tracks, a second tram at the street
    dress(p, 'Station', (('SM_DN_Wagon', -40.0, -14.0, 0.0, 1.0, 600), ('SM_DN_Wagon', -26.0, -14.0, 0.0, 1.0, 600), ('SM_DN_RailWreck', 30.0, 16.0, 4.0, 1.0, 700),
                         ('SM_DN_Wagon', 56.0, -16.0, 0.0, 1.0, 600)), 'Station', plan.CUTTING)
    sx, sy = plan.WALK_SHORE[0], plan.WALK_SHORE[1] - 22.0
    for k, (dx, dy, level) in enumerate(((-12.0, 0.0, 2), (8.0, -10.0, 3), (-20.0, -14.0, 1), (14.0, 4.0, 5), (-4.0, -20.0, 1))):
        p.enemy(level, 'Station Order %d' % k, (sx + dx) * M, (sy + dy) * M, 1331)
    p.encounter('Station Order', *cm(sx, sy), 1331, ',fa_sg,', 'The Order at Central Station is down.')
    scar(p, 'Station Order Light', *cm(sx - 6.0, sy - 4.0))


# ---------------------------------------------------------------- the Mast

def mast(p):
    """The climb up the Mast's west face to the Crown. Section 0 real, the Order's barricade across lane B (Settle:
    ,fa_mbar,); 1 only in the past (Trace Reading; Need ,fa_mbar,); 2 real, a lattice across lane B (Light Step:
    ,fa_mlat,); on the third gallery's landing the Cipher's carrier (Dissonance: ,fa_mfield,); 3 fallen: a knot outside
    the fourth gallery's landing (Resonance Link; Need ,fa_mfield,); 4 real. On the Crown the four horns and their guard
    (,fa_horns,); the service lift down."""
    p.check('Exchange Square', *cm(*plan.MAST_STILL), 'Exchange Square. The Mast\'s four horns hold the Close\'s shutter down.')
    kx, ky = cm(*plan.MAST)
    floor = plan.MAST_Z * M
    p.mesh('The Mast', 'SM_FN_Mast', (kx, ky, floor - 5), 0.0, 1.0, 'Mast')
    for k, z in enumerate(plan.DECKS):
        p.mesh('Mast Gallery %d' % (k + 1), 'SM_FN_Deck', (kx, ky, floor + z * M), 0.0, 1.0, 'Mast')
    p.mesh('The Crown', 'SM_FN_Crown', (kx, ky, floor + plan.CROWN * M), 0.0, 1.0, 'Mast')
    lx0, lx1, ly0, ly1 = plan.LANDING
    mx0, mx1, my0, my1 = plan.MID
    land_c = ((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
    mid_c = ((mx0 + mx1) / 2.0, (my0 + my1) / 2.0)
    levels = (0.0,) + plan.DECKS + (plan.CROWN,)
    lx_, ly_ = cm(*land_c)
    FALLEN, PAST = 3, 1
    for k in range(5):
        if k != FALLEN:          # the fallen section's flights went, and its mid-landing with them
            mx_, my_ = cm(*mid_c)
            p.mesh('Mast Mid Landing %d' % k, 'SM_FN_LandingMid', (mx_, my_, floor + (levels[k] + plan.FLIGHT_RISE) * M), 0.0, 1.0, 'Mast')
        if k >= 1:
            p.mesh('Mast Landing %d' % k, 'SM_FN_Landing', (lx_, ly_, floor + levels[k] * M), 0.0, 1.0, 'Mast')
    p.mesh('Mast Landing 5', 'SM_FN_Landing', (lx_, ly_, floor + plan.CROWN * M), 0.0, 1.0, 'Mast')
    # Each flight's walking surface is a hidden ramp along its treads' nosings (the open treads cannot be climbed on
    # foot). A past flight's ramp is attached to it and the director makes it solid only while the flight is
    # (tag FallowTraceRamp).
    pitch = math.degrees(math.atan2(.75, 1.0))

    def ramp(label, place, yaw, trace=None):
        a = math.radians(yaw)
        lx, lz = -.88, 3.11           # the slab's centre in the flight's frame (m); its top runs from (-4.71, .3) to (2.89, 6.0)
        at = (place[0] + math.cos(a) * lx * M, place[1] + math.sin(a) * lx * M, place[2] + lz * M)
        slab = p.mesh(label, '/Engine/BasicShapes/Cube', at, yaw, (9.5, 2.3, .1), 'Mast', shadow=False, pitch=pitch,
                      tags=('FallowTraceRamp',) if trace is not None else ())
        if slab is None:
            return None
        slab.set_actor_hidden_in_game(True)
        if trace is not None:
            slab.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)   # a static child does not attach to a movable BP
            slab.attach_to_actor(trace, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            slab.set_actor_enable_collision(False)
            if slab.get_attach_parent_actor() is None:
                unreal.log_warning('%s did not attach to its past flight: it will never bear her' % label)
        return slab

    for section in range(5):
        for lane in 'AB':
            fx, fy, fz, yaw = plan.flight(section, lane)
            place = (fx * M, fy * M, floor + fz * M)
            label = 'Mast Flight %d%s' % (section, lane)
            if section == PAST:
                past = p.trace(label, 'SM_HN_Flight', place, yaw, need=',fa_mbar,', range_m=30.0, folder='Mast')
                ramp(label + ' Ramp', place, yaw, past)
            elif section == FALLEN:
                continue
            else:
                p.steel_flight(label, place, yaw, 'Mast')
                ramp(label + ' Ramp', place, yaw)

    # The barricade and the lattice stand across lane B's flights, 4 m below the gallery above: the flight's rails close
    # its sides, the next flight up is 5 m overhead, and they are too tall to jump (on a landing they could be walked
    # round at the switchback: Ardent's and Aithra's review, 2026-11-22).
    def on_lane_b(section, x):
        return floor + (([0.0] + list(plan.DECKS))[section] + plan.FLIGHT_RISE + max(0.0, min(plan.FLIGHT_RISE, (x - (plan.STAIR_X1 - plan.FLIGHT_RUN)) * .75))) * M
    gate_x = plan.STAIR_X1 - 4.0
    lane_b = plan.LANE_B * M
    # section 0: the barricade across lane B's flight
    bar = p.barricade('Mast', gate_x * M, lane_b, 0.0, ',fa_mbar,', z=on_lane_b(0, gate_x - .5) - 20.0, folder='Mast')
    if bar is not None:
        bar.set_actor_scale3d(unreal.Vector(1.0, .4, 1.0))           # 3.2 m: across the flight and its rails
    p.marks['Mast wall'] = ((gate_x - 3.0) * M, lane_b, on_lane_b(0, gate_x - 3.0) + 110.0)
    # section 2: the lattice across lane B's flight
    p.lattice('Mast Lattice', (gate_x * M, lane_b, on_lane_b(2, gate_x - .25) - 20.0), 0.0, ',fa_mlat,', 600.0, lore.MESSAGES['lattice'], (1.0, .7, .35), 'Mast')
    p.marks['Mast lattice'] = ((gate_x - 2.2) * M, lane_b, on_lane_b(2, gate_x - 2.2) + 110.0)
    # the third gallery's landing: the Cipher's carrier
    p.shell('Mast Carrier', lx_, ly_, floor + plan.DECKS[2] * M - 10.0, ',fa_mfield,', 'The carrier on the gallery\'s landing breaks.', 3.0, .55, folder='Mast')
    # section 3: the knot outside the fourth gallery's landing (she lands on the landing, linking from the third's)
    p.anchor('Mast Knot', lx_, ly_ - 790.0, floor + plan.DECKS[3] * M, need=',fa_mfield,', range_m=40.0, lift=250.0, perch=(0.0, 790.0), folder='Mast')
    # the Crown: four horns (the sidearm alone), their guard
    crown = floor + plan.CROWN * M
    entry = lore.FALLOW_GATES[1]
    for k, (sx_, sy_) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        dx, dy = kx + sx_ * 900.0, ky + sy_ * 900.0
        p.target('Mast Horn %d' % k, 'SM_FN_CrownHorn', (dx, dy, crown + 30.0), 1351, 6, 1.0, entry, math.degrees(math.atan2(-sy_, -sx_)), 'Mast', True)
        p.light('Mast Horn Light %d' % k, (dx, dy, crown + 300.0), SIGNAL, 1500, 700, 'Mast', ('FallowGate',))
    for k, (dx, dy, level) in enumerate(((600.0, 0.0, 5), (0.0, 700.0, 1), (0.0, -700.0, 1))):
        p.enemy(level, 'Crown Order %d' % k, kx + dx, ky + dy, 1351, crown)
    p.encounter('Crown', kx, ky, 1351, ',fa_horns,', lore.MESSAGES['horns'], lore.QUEST_GATE, z=crown)
    lx2, ly2 = cm(*plan.LIFT)
    lift = p.spawn('BP_Platform', 'Service Lift', (lx2, ly2, floor + plan.CROWN / 2.0 * M - 35.0), None, 'Mast', AmpX=0.0, AmpY=0.0, AmpZ=plan.CROWN / 2.0 * M,
                   Period=50.0, Need=',fa_horns,')
    p.reskin(lift, 'SM_FN_Lift')
    for name, at in (('Mast foot', (kx + 150.0, ky - 1630.0, floor + 96.0)), ('Gallery 1', (lx_, ly_ + 100.0, floor + plan.DECKS[0] * M + 96.0)),
                     ('Gallery 2', (lx_, ly_ + 100.0, floor + plan.DECKS[1] * M + 96.0)), ('Gallery 3', (lx_, ly_ + 100.0, floor + plan.DECKS[2] * M + 96.0)),
                     ('Gallery 4', (lx_, ly_ + 100.0, floor + plan.DECKS[3] * M + 96.0)), ('Crown landing', (lx_, ly_ + 100.0, crown + 96.0)),
                     ('Crown', (kx - 600.0, ky - 600.0, crown + 96.0)), ('Lift top', (lx2, ly2, crown + 96.0))):
        p.marks[name] = at
    scar(p, 'Mast Glow', kx, ky, SIGNAL, z=floor + 600.0, intensity=6000, radius=3000, folder='Mast')
    for k, (dx, dy, level) in enumerate(((-26.0, 30.0, 4), (-34.0, 18.0, 2), (-22.0, 42.0, 1), (-40.0, 34.0, 3))):
        p.enemy(level, 'Exchange Order %d' % k, kx + dx * M, ky + dy * M, 1381)
    p.encounter('Exchange Order', kx - 3000.0, ky + 3000.0, 1381, ',fa_xg,', 'The Order on Exchange Square is down.')
    cache(p, 4, 'Exchange Cache', *cm(plan.MAST[0] - 30.0, plan.MAST[1] - 26.0))


# ---------------------------------------------------------------- the Close

def close(p):
    """The Close: the precinct wall (its gate south, the Assembly north), the gate's shutter (FallowGate: up once the
    Mast's horns stop), the court, the Adjutant (FallowAdjutant) and its guard (,adjutant,), the Cipher's light on it
    (FallowFeed: out once all three Repeaters are silent), the Adjutant's Seal, Roth's horns."""
    p.check('Capitol Avenue', *cm(*plan.CLOSE_STILL), 'Capitol Avenue. The Close\'s shutter is down while the Mast\'s horns sound.')
    kx, ky = cm(*plan.CLOSE)
    floor = plan.CLOSE_Z * M
    p.mesh('The Close Floor', 'SM_FN_CloseFloor', (kx, ky, floor), 0.0, 1.0, 'Close')
    slots = 22
    for k in range(slots):
        bearing = k * 360.0 / slots
        if abs(((bearing - 180.0) + 180.0) % 360.0 - 180.0) < 12.0 or abs(((bearing - 0.0) + 180.0) % 360.0 - 180.0) < 12.0:
            continue        # the gate (south) and the Assembly (north)
        b = math.radians(bearing)
        x, y = kx + math.cos(b) * plan.RING_R * M, ky + math.sin(b) * plan.RING_R * M
        p.mesh('Precinct Wall %02d' % k, 'SM_FN_Wall', (x, y, floor - 30), bearing + 180.0, 1.0, 'Close')
    gx, gy = cm(*plan.GATE)
    p.mesh('Close Gate', 'SM_FN_Gate', (gx, gy, floor - 20), 0.0, 1.0, 'Close')
    p.mesh('Close Shutter', 'SM_FN_Shutter', (gx, gy, floor - 5), 0.0, 1.0, 'Close', tags=('FallowGate',))
    p.light('Shutter Light', (gx - 200.0, gy, floor + 400.0), SIGNAL, 5000, 1600, 'Close', ('FallowGate',))
    horn(p, 'Gate', plan.HORN_GATE, 0.0)
    horn(p, 'Court', plan.HORN_COURT, 300.0)
    p.marks['Gate outside'] = (gx - 900.0, gy, floor + 96.0)
    p.marks['Gate inside'] = (gx + 900.0, gy, floor + 96.0)
    for k, (dx, dy, level) in enumerate(((-30.0, -16.0, 5), (-34.0, 14.0, 4), (-22.0, 0.0, 2), (-40.0, -2.0, 1))):
        p.enemy(level, 'Gate Order %d' % k, gx + dx * M, gy + dy * M, 1341)
    p.encounter('Gate Order', gx - 3000.0, gy, 1341, ',fa_gg,', 'The Order at the Close\'s gate is down.')
    scar(p, 'Gate Order Light', gx - 2400.0, gy - 800.0)
    boss = p.enemy(7, 'The Adjutant', kx + 600.0, ky, 1361, floor)
    if boss is not None:
        boss.set_editor_property('tags', list(boss.get_editor_property('tags')) + ['FallowAdjutant'])
    p.light('Cipher Feed', (kx + 600.0, ky, floor + 700.0), SIGNAL, 30000, 3200, 'Close', ('FallowFeed',))
    for k, (b, r, level) in enumerate(((60.0, 1800.0, 1), (300.0, 1800.0, 1), (180.0, 2000.0, 2))):
        a = math.radians(b)
        p.enemy(level, 'Close Order %d' % k, kx + math.cos(a) * r, ky + math.sin(a) * r, 1361, floor)
    p.encounter('The Adjutant', kx, ky, 1361, ',adjutant,', lore.MESSAGES['adjutant'], lore.QUEST_ROTH, z=floor)
    p.relic('The Adjutant\'s Seal', (kx + 800.0, ky + 1000.0, floor + 115.0), ',aug_hp20,', lore.MESSAGES['seal'], ',adjutant,', heal=True,
            mesh='SM_FN_Seal', scale=1.6)
    dress(p, 'Close', (('SM_FN_Statue', -6.0, -22.0, 90.0, 1.0, 150), ('SM_FN_Statue', -6.0, 22.0, 270.0, 1.0, 150), ('SM_FN_Planter', -20.0, -12.0, 0.0, 1.0, 110),
                       ('SM_FN_Planter', -20.0, 12.0, 0.0, 1.0, 110), ('SM_FN_Bench', 14.0, -24.0, 90.0, 1.0, 100), ('SM_FN_Bench', 14.0, 24.0, 270.0, 1.0, 100)),
          'Close', plan.CLOSE)
    p.marks['Close'] = (kx - 2000.0, ky + 800.0, floor + 96.0)


def assembly(p):
    """The Assembly's hall in the precinct's north wall: its door (FallowHall, gone once the Adjutant falls), the
    Redoubt's blast door in its north wall (a prop: it never opens), Roth's stage at the door (BP_Stilled: its last line
    gives ,fa_roth,), and the Cipher under its carrier (BP_SettleBarrier, tag FallowCipher: the director keeps it out of
    reach until ,fa_roth,; Settle gives ,cipher,)."""
    cx, cy = cm(*plan.ASSEMBLY)
    floor = plan.CLOSE_Z * M
    p.mesh('The Assembly', 'SM_FN_Assembly', (cx, cy, floor - 10), 180.0, 1.0, 'Assembly')
    # the doorway is at the front's -y end in the mesh; turned 180, at +y on the south face (x = ASSEMBLY - 5)
    dx, dy = cx - 500.0, cy + (8.0 - 2.1) * M
    p.mesh('Assembly Door', 'SM_FN_AssemblyDoor', (dx, dy, floor), 0.0, 1.0, 'Assembly', tags=('FallowHall',))
    seat = cm(*lore.ROTH_SEAT)
    p.mesh('Redoubt Door', 'SM_FN_RedoubtDoor', (cx + 440.0, seat[1], floor + 15.0), 180.0, 1.0, 'Assembly')
    p.light('Redoubt Door Light', (cx + 300.0, seat[1], floor + 300.0), LAMP, 1500, 800, 'Assembly')
    voice = lore.SPEAKERS['Roth'][1]
    row = (lore.STAGE_KEY, 'Roth', None, lore.ROTH_SEAT, 180.0, voice, 'human', '', '', '', ',fa_roth,', ',adjutant,', lore.MESSAGES.get('roth_wait', 'The door does not answer.'))
    stage = p.still(row, 'Assembly', show=',adjutant,', hide=',fa_roth,', pages=lore.stage_pages(), step=lore.STAGE_STEP, key=lore.STAGE_KEY, hold=4.0,
                    radius=320.0, z=floor + 15.0, done='')
    try:
        stage.set_editor_property('Times', stage_times())
    except Exception:
        unreal.log_warning('BP_Stilled has no Times: Roth\'s stage keeps one step')
    kx, ky = cm(*lore.CIPHER_SPOT)
    p.mesh('The Cipher', 'SM_FN_Cipher', (kx, ky, floor + 15.0), 180.0, 1.0, 'Assembly')
    seal = p.spawn('BP_SettleBarrier', 'Barricade Cipher', (kx, ky, floor + 13.0), None, 'Assembly', Give=',cipher,')
    seal.set_actor_rotation(unreal.Rotator(0, 0, 180.0), False)
    seal.set_actor_scale3d(unreal.Vector(1.06, 1.06, 1.03))
    part = p.reskin(seal, 'SM_FN_Cipher', asset(CHARGED_MATERIAL, True))
    if part:
        part.set_collision_profile_name('NoCollision')
        look = asset(CHARGED_MATERIAL, True)
        for slot in range(part.get_num_materials()):
            part.set_material(slot, look)
        part.set_default_custom_primitive_data_float(0, 1.0)
        part.set_mobility(unreal.ComponentMobility.MOVABLE)
    seal.set_editor_property('tags', list(seal.get_editor_property('tags')) + ['FallowCipher'])
    p.light('Cipher Light', (kx - 150.0, ky, floor + 330.0), SIGNAL, 1600, 700, 'Assembly', ('FallowScar',))
    p.marks['Assembly door'] = (dx - 300.0, dy, floor + 96.0)
    p.marks['Redoubt'] = (seat[0] - 120.0, seat[1] + 80.0, floor + 96.0 + 15.0)
    p.marks['Cipher'] = (kx - 330.0, ky + 60.0, floor + 96.0 + 15.0)
    p.cipher = (kx, ky, floor + 13.0)


def stage_times():
    """BP_Stilled.Times for Roth's stage (Asteria's method): when each page starts, in seconds of sitting, and last when
    the stage ends. A voiced page lasts its recording and half a second more; a narration page its reading at three
    words a second and a second more; never less than STAGE_STEP."""
    import wave
    starts, t = [], 0.0
    for k, (who, line) in enumerate(lore.STAGE):
        starts.append(t)
        length = len(line.split()) / 3.0 + 1.0
        clip = ROOT / 'Art/Audio/Fallow/Voice' / (voice_name(lore.person_key(lore.STAGE_KEY, k)) + '.wav')
        if who and clip.exists():
            with wave.open(str(clip)) as w:
                length = w.getnframes() / float(w.getframerate()) + 0.5
        t += max(lore.STAGE_STEP, length)
    starts.append(t)
    return '|'.join('%.2f' % v for v in starts)


def road_lights(p):
    """The Order's posts in amber along Capitol Avenue (FallowScar)."""
    for k, (x, y) in enumerate(((60.0, 0.0), (160.0, -8.0), (250.0, -4.0))):
        scar(p, 'Avenue Order Light %d' % k, *cm(x, y))


# ---------------------------------------------------------------- the Clockhouse

def clockhouse(p):
    """The Clockhouse: the city's three echoes in the Old Quarter (Trace Reading: ,fa_echo1-3,), the requirement of all
    three (,fa_record,) that takes the door away, the Founders' Clock inside (Health), a Harrow in the lanes."""
    p.check('Old Quarter', *cm(*plan.CLOCK_STILL), 'The Old Quarter. Maren wants the city remembered.')
    bx, by = cm(*plan.CLOCKHOUSE)
    ground = p.g.at(bx, by)
    p.mesh('The Clockhouse', 'SM_HN_Clocktower', (bx, by, ground - 20), 0.0, 1.0, 'Clockhouse', solid=600)
    door = (bx + 620.0, by)
    p.mesh('Clockhouse Door', 'SM_FN_ClockDoor', (door[0], door[1], p.g.at(*door) - 10), 0.0, 1.0, 'Clockhouse', tags=('FallowClock',))
    p.relic('The Founders\' Clock', (door[0] + 110.0, door[1], p.g.at(*door) + 130.0), ',aug_hp19,', lore.MESSAGES['clock'], ',fa_record,', heal=True,
            mesh='SM_FN_Clock', scale=1.6)
    p.site('The Founders\' Clock', bx, by, 0, ',aug_hp19,')
    p.marks['Clock door'] = (door[0] + 400.0, door[1], p.g.at(door[0] + 400.0, door[1]) + 96.0)
    for key, mesh, (x, y), _z, yaw, text, token in lore.ECHOES:
        ex, ey = cm(x, y)
        p.trace('Echo ' + key, mesh, (ex, ey, p.g.at(ex, ey)), yaw, give=token, done=wrap(text), range_m=12.0, folder='Echoes')
        p.light('Echo Light ' + key, (ex, ey, p.g.at(ex, ey) + 400.0), SILVER, 900, 600, 'Echoes')
        p.marks['Echo ' + key] = stand_at(p, ex + 300.0, ey + 300.0)
    p.require('City Record', (bx, by, ground + 900.0), (',fa_echo1,', ',fa_echo2,', ',fa_echo3,'), ',fa_record,', lore.MESSAGES['record'])
    p.enemy(6, 'Quarter Harrow', bx + 2600.0, by + 3000.0, 1371)
    p.encounter('Quarter Harrow', bx + 2600.0, by + 3000.0, 1371, ',fa_harrow,', 'The Harrow is still.')


def sealed(p):
    """Vaults for abilities learned elsewhere: Resonance Link (the Grove) and Dissonance (Hesper) both open already."""
    for n, ((x, y), ability) in enumerate(((plan.SEALED_LINK, ',resonance,'), (plan.SEALED_NOTE, ',dissonance,')), 1):
        px, py = cm(x, y)
        yaw = math.degrees(math.atan2(-py, -px))
        door = p.spawn('BP_AbilitySocket', 'Sealed Vault %d' % n, (px, py, p.g.at(px, py) - 10), None, 'Sealed', Ability=ability, Give=',fa_seal%d,' % n,
                       Radius=900.0, Hold=0.0, Solid=True, Message='The vault\'s seal opens.')
        door.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = p.reskin(door, 'SM_CN_VaultDoor')
        if part:
            part.set_collision_profile_name('BlockAll')
        back = turned(-420.0, 0.0, yaw)
        p.mesh('Sealed Cell %d' % n, 'SM_GN_Bunker', (px + back[0], py + back[1], p.g.at(px, py) - 20), yaw, (.6, .6, .6), 'Sealed', solid=500)
        entry = lore.FALLOW_GATES[0]
        p.scan(entry[0], entry[1], entry[2], (px + turned(300.0, 0.0, yaw)[0], py + turned(300.0, 0.0, yaw)[1], None), True, 'Sealed')
        p.site('Sealed Vault %d' % n, px, py, 1, ',fa_seal%d,' % n)
        front = turned(250.0, 0.0, yaw)
        p.relic('Sealed Vault %d Cache' % n, (px + front[0], py + front[1], p.g.at(px, py) + 110), ',fa_sealgift%d,' % n,
                'The vault held the Order\'s store. Divinity +80.', ',fa_seal%d,' % n, divinity=80.0, mesh='SM_FN_Cache', scale=1.5)


# ---------------------------------------------------------------- the Order between the set pieces

SAFE = ((plan.VERGE, 55.0), (plan.SQUARE, 90.0), (plan.DEPOT, 40.0), (plan.CLOSE, plan.RING_R + 6.0), (plan.ORCHARD, 34.0), (plan.KIOSK, 30.0),
        (plan.MAST, plan.MAST_PAD + 4.0))
PATROLS = ((1, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5))


def life(p):
    """The Order's patrols along the streets and paths, harder toward the Close. Seeded."""
    rng = random.Random(13)
    made = 0
    for row in lore.PEOPLE:
        p.solids.append((row[5][0] * M, row[5][1] * M, 450.0))
    for name, kind, half, points in plan.PATHS:
        for k, (x, y, head) in enumerate(ar.along(points, 85.0, 45.0)):
            if any(math.hypot(x - sx, y - sy) < r for (sx, sy), r in SAFE) or plan.in_cut(x, y, 10.0) or plan.in_cutting(x, y, 4.0) or plan.in_lido(x, y, 8.0):
                continue
            hard = min(len(PATROLS) - 1, max(0, int((x + 520.0) / 160.0)))
            levels = rng.choice(PATROLS[max(0, hard - 1):hard + 1])
            pack(p, 'Patrol %s %d' % (name, k), x * M, y * M, levels, 0, 500)
            made += 1
    p.life = {'patrols': made}


# ---------------------------------------------------------------- people

def inside_hall(x, y):
    return abs(x - plan.ASSEMBLY[0]) < 6.0 and abs(y - plan.ASSEMBLY[1]) < 9.0


def person(p, row):
    key, speaker, mesh, voice, kind, (x, y), yaw = row[:7]
    show, hide, greeting, topics, give, quest, reward = row[7:]
    pages = lore.conversation_pages(row)
    starts, first = [], len(greeting)
    for _, answer in topics:
        starts.append(first)
        first += len(answer)
    px, py = cm(x, y)
    z = p.g.at(px, py)
    if inside_hall(x, y):
        z = plan.CLOSE_Z * M + 15.0
    npc = p.spawn('BP_NPC', 'Person ' + key, (px, py, z), None, 'People', Speaker=speaker, Key=key,
                  Pages='|'.join(wrap(page) for page in pages), Asks='|'.join(label for label, _ in topics), Starts='|'.join(str(s) for s in starts),
                  Greet=len(greeting), Show=show, Hide=hide, Give=give, Quest=quest, RewardDivinity=float(reward.get('divinity', 0.0)),
                  RewardHeal=bool(reward.get('heal', False)), Note=reward.get('note', ''), Face=kind in ('human', 'robot', 'mechanoid'), Bob=0.0)
    if key in ROAM:
        try:
            npc.set_editor_property('Roam', ROAM[key])
        except Exception:
            unreal.log_warning('BP_NPC has no Roam: %s stays where it stands' % key)
    npc.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
    body, shape, view = component(npc, 'Body'), component(npc, 'Shape'), component(npc, 'Look')
    for name in ('Lower', 'Upper', 'Head'):
        part = component(npc, name)
        if part:
            part.set_static_mesh(None)
    shown = 'MISSING'
    if mesh in LOOKS:
        built = next((made for made in (asset(path, True) for path in LOOKS[mesh]) if made is not None), None)
        if built is not None and view is not None:
            view.set_relative_scale3d(unreal.Vector(1, 1, 1))
            view.set_child_actor_class(built.generated_class())
            if body:
                body.set_skinned_asset_and_update(None, True)
            if shape:
                shape.set_static_mesh(None)
            shown = built.get_name()
    else:
        if view:
            view.set_child_actor_class(None)
        if body:
            body.set_skinned_asset_and_update(None, True)
        figure = mesh_asset(mesh)
        if shape and figure:
            shape.set_static_mesh(figure)
            shown = figure.get_name()
            if mesh == lore.HORN or kind == 'radio':
                shape.set_visibility(False)       # the horn (or the door's intercom) stands as its own mesh: the speaker is only a voice
    p.people.append((key, shown))
    for k in range(len(pages)):
        title = lore.person_key(key, k)
        voice_asset = asset(VOICES + '/' + voice_name(title), True)
        if voice_asset is not None:
            p.spawn('BP_LogVoice', 'Voice ' + title, base.VOICE_SPOT, None, 'Voices', Title=title, Voice=voice_asset)
        else:
            p.unvoiced.append(title)
    return npc


def people(p):
    p.people, p.unvoiced = [], []
    for row in lore.PEOPLE:
        person(p, row)
    # the stage's lines, heard as they are sat through (BP_Stilled plays the Logbook voice of its Key's pages)
    for k in range(len(lore.STAGE)):
        title = lore.person_key(lore.STAGE_KEY, k)
        voice_asset = asset(VOICES + '/' + voice_name(title), True)
        if voice_asset is not None:
            p.spawn('BP_LogVoice', 'Voice ' + title, base.VOICE_SPOT, None, 'Voices', Title=title, Voice=voice_asset)
        elif lore.STAGE[k][0]:
            p.unvoiced.append(title)


# ---------------------------------------------------------------- passes

ATTACHED = ('The Adjutant\'s Seal', 'The Founders\' Clock', 'The Seed Tin', 'Order Cache')


def scans(p):
    for category, title, body, (x, y, z), important in lore.FALLOW_SCANS:
        if title in ATTACHED:
            continue
        p.scan(category, title, body, (x * M, y * M, z), important)


def voices(p):
    for category, title, body in lore.fallow_entries() + [('Story',) + tuple(lore.ARRIVAL_LINE)]:
        voice = asset(VOICES + '/' + voice_name(title), True)
        if voice is None:
            p.unvoiced.append(title)
            continue
        p.spawn('BP_LogVoice', 'Voice ' + title, base.VOICE_SPOT, None, 'Voices', Title=title, Voice=voice, Image=asset('/Game/UI/Log/' + image_name(title), True))
    for title, text, speaker, kind in lore.voiced_lines():
        voice = asset(VOICES + '/' + voice_name(title), True)
        if voice is None:
            p.unvoiced.append(title)
            continue
        p.spawn('BP_LogVoice', 'Voice ' + title, base.VOICE_SPOT, None, 'Voices', Title=title, Voice=voice)


def tutorials(p):
    for index, (message, (x, y), scale) in enumerate(lore.FALLOW_TUTORIALS):
        px, py = x * M, y * M
        z = p.floor(px, py)
        if inside_hall(x, y) or plan.in_ring(x, y):
            z = plan.CLOSE_Z * M
        elif plan.in_cutting(x, y) or (abs(x - plan.WALK_SHORE[0]) < 4.0 and plan.WALK_SHORE[1] - 2.0 < y < plan.CABIN[1] + 8.0):
            z = plan.CABIN_Z * M
        elif plan.in_lido(x, y, 2.0):
            z = plan.LIDO_Z * M
        p.spawn('BP_TutorialTrigger', 'Tutorial %02d' % (index + 1), (px, py, z + 160), scale, 'Tutorial', Message=message)


def sound_scape(p):
    """Spring air everywhere, always; the Cipher's hum near the Repeaters, the Mast and the Close (faded when the Cipher
    is settled: tag FallowHush); the full chorus, silent until then (FallowClearSound: not auto-activated, the director
    fades it in); the stream in the Cut, always."""
    placed = []

    def ambient(label, sounds, place_, radius, volume, tags=(), auto=True):
        wave = next((asset(path, True) for path in sounds if asset(path, True) is not None), None)
        if wave is None:
            return
        actor = sub().spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(*place_))
        actor.set_actor_label('Scene Sound ' + label)
        actor.set_folder_path(FOLDER + '/Sound')
        comp = actor.get_component_by_class(unreal.AudioComponent)
        comp.set_editor_property('sound', wave)
        comp.set_editor_property('volume_multiplier', volume)
        comp.set_editor_property('auto_activate', auto)
        if radius:
            comp.set_editor_property('override_attenuation', True)
            settings = comp.get_editor_property('attenuation_overrides')
            settings.set_editor_property('falloff_distance', radius)
            settings.set_editor_property('attenuation_shape_extents', unreal.Vector(radius * .3, 0, 0))
            comp.set_editor_property('attenuation_overrides', settings)
        else:
            comp.set_editor_property('allow_spatialization', False)
        if tags:
            actor.set_editor_property('tags', list(tags))
        p.note(actor)
        placed.append('%s (%s)' % (label, wave.get_name()))
    ambient('Spring', (FALLOW + '/Audio/S_Amb_Fallow',), (0, 0, 5000), 0, .5)
    for label, (x, y), radius, z in (('Mast', plan.MAST, 14000, plan.MAST_Z * M + 3000.0), ('Lido Repeater', plan.LIDO, 7000, None),
                                     ('Bowl Repeater', plan.BOWL, 8000, None), ('Station Repeater', plan.CABIN, 7000, plan.CABIN_Z * M),
                                     ('Close', plan.CLOSE, 9000, None)):
        ambient(label, (FALLOW + '/Audio/S_Amb_Cipher',), (x * M, y * M, (p.floor(x * M, y * M) if z is None else z) + 400.0), radius, .7,
                ('FallowScar', 'FallowHush'))
    ambient('Clear', (FALLOW + '/Audio/S_Amb_Clear',), (0, 0, 5000), 0, .6, ('FallowClearSound',), auto=False)
    bx, by = plan.cut_x(plan.TRAM_Y) * M, plan.TRAM_Y * M
    ambient('Cut', ('/Game/Grove/Audio/S_Amb_Stream', '/Game/Halcyon/Audio/S_Amb_Sea'), (bx, by, p.floor(bx, by) + 200.0), 7000, .6)
    return placed


def arrival_off():
    for actor in sub().get_all_level_actors():
        if actor.get_class().get_name() == 'BP_Awakening_C':
            actor.set_editor_property('TestArrival', False)


def place(ground, save=True):
    base.MISSING.clear()
    base.open_level(LEVEL)
    removed = base.clear()
    p = Place(ground)
    verge(p)
    parkway(p)
    square(p)
    cut(p)
    crossing(p)
    lido_repeater(p)
    bowl_repeater(p)
    station_repeater(p)
    mast(p)
    close(p)
    assembly(p)
    road_lights(p)
    clockhouse(p)
    sealed(p)
    cache(p, 5, 'Bowl Cache', *cm(30.0, 226.0))
    life(p)
    people(p)
    scans(p)
    voices(p)
    tutorials(p)
    rays = base.divinity_rays(p)
    story_rays = physis_story_rays.place(LEVEL)  # the main story's green rays (physis_story_rays.py)
    physis_quest_hints.place(LEVEL)  # hints at the quests' obstacles (physis_quest_hints.py)
    sounds = sound_scape(p)
    raised = p.fit()
    arrival_off()
    if save:
        base.save_level(LEVEL)
    return {'level': LEVEL, 'removed': removed, 'placed': p.count, 'enemies': p.enemies, 'rays': rays, 'sounds': sounds, 'people': p.people,
            'traces': len(p.traces), 'weaves': p.weaves, 'unset': p.unset, 'unvoiced': p.unvoiced[:20], 'cipher': [round(v) for v in p.cipher],
            'unvoiced_count': len(p.unvoiced), 'wards': len(p.unisons), 'knots_raised': raised, 'missing_assets': sorted(base.MISSING)[:60],
            'missing_count': len(base.MISSING), 'life': getattr(p, 'life', None), 'marks': {name: [round(v) for v in spot] for name, spot in p.marks.items()}}


# ---------------------------------------------------------------- the Center's sanctum current

def portal():
    """The current to Fallow in the Center's sanctum, shown once the Mantle has opened: a targeted spawn into
    L_CenterOfTheUniverse that replaces only its own earlier actors (labels 'Fallow Current...')."""
    base.open_level(CENTER_LEVEL)
    dirty = [pkg.get_name() for pkg in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError('unsaved changes in %s: save or discard them before fallow:portal' % ', '.join(dirty))
    actors = sub()
    removed = 0
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith('Fallow Current'):
            actors.destroy_actor(actor)
            removed += 1
    current = actors.spawn_actor_from_class(cls('BP_FallowCurrent'), unreal.Vector(*PORTAL))
    current.set_actor_label('Fallow Current')
    current.set_folder_path('Center/Fallow')
    props(current, Need=',mantle,', Dest=1, Radius=180.0)
    back = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*RETURN))
    back.set_actor_label('Fallow Current Return')
    back.set_folder_path('Center/Fallow')
    back.set_editor_property('tags', ['FallowReturn'])
    arrival_off()
    base.save_level(CENTER_LEVEL)
    return {'level': CENTER_LEVEL, 'current': [round(v) for v in PORTAL], 'return': [round(v) for v in RETURN], 'removed': removed}
