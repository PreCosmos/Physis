"""Gameplay for level 9, Asteria, the City of Hidden Stars (GAME_ROADMAP.md "Level 9"). Still Points, the people, the
Moonbridge (Reweave) and the dark at its far end (Dissonance), the Moon Pools' restless causeway, the Lantern Galleries'
veils, the Sky Stair, the Night Road, the Orrery and Caedra, the Veiled (Sit With), the Hall of Charts, the Night Within
(Caedra's mind: the reading room, the Stair of Lamps, the roof, the Averted), caches, sealed vaults, the Night Ward and
Arche's animals by region, the lamps that light when the Shroud lifts, Divinity Rays, tutorials and voices. Run through
`asteria:scenario` (place) and `asteria:portal` (the Center's sanctum current).

Asteria teaches nothing new: every lock in it is an ability learned elsewhere, and every piece that plays it is another
level's Blueprint, used as it is: BP_Weave (Kathodos's Reweave), BP_Unison (Hesper's tone, worn here as the Shroud's
dark, M_AS_Umbra), BP_Stilled and BP_SitWith (Morrow's Sit With, the Veiled worn in M_AS_Veiled).

Positions are plan metres (physis_asteria_plan: x north, y east); Place's methods take centimetres. Everything placed
here is labelled 'Scene ...' in the outliner folder AsteriaScene (the level build owns the folder Asteria).

Progress tokens (BP_Physis Flags):
  ,asteria, ,at_asteria,  arrived / saves load here     ,aeon_a,  Aeon met     ,as_bridge,  the Moonbridge rewoven
  ,as_mem1-3, ,as_mems,  the three memories (Ithe, Corrah, Hollin)     ,as_stair,  the Sky Stair rewoven
  ,as_inner,  Caedra sat with (BP_AsteriaDirector takes her in: ,as_in,)     ,as_room1-3,  the Night Within's memories
  ,as_still,  the Averted stops     ,averted,  sat with (the director brings her out: ,as_out,, and the stars come out)
  ,caedra,  Caedra in person     ,as_ring, then Aeon's keepsake
  side requests ,ithril, ,as_stone1-3, ,as_stones, ,wend, ,lens,;  caches ,as_cache1-5,;  seals ,as_seal1-2,
  augmentation ,aug_hp12, (2026-11-21: the other four gifts are keepsakes with Divinity: ,as_firstchart, ,as_sight, ,as_firstlens, ,as_ring,)
Encounter rooms 901-999. Tags for BP_AsteriaDirector: AsteriaScar (hidden once the Averted is sat with: the Shroud's
violet light), AsteriaBloom (shown then: the city's lamps, the causeway whole), AsteriaRoom1-2 (the Night Within's dark
doors), AsteriaWay (the walk to where the night fell, shown with ,as_room3,), AsteriaSky, AsteriaMoon, AsteriaHush.
Every BP_Unison here hides itself once ,averted, is held. Markers: TargetPoint tags AsteriaArrival (here), AsteriaReturn
(in the Center), AsteriaInner (the reading room) and AsteriaCourt (where she comes back out).

This module stands on Arche's scenario (physis_arche_scenario: its Place with Arche's animals and weaves, pack(), the
roadside pieces), loaded a second time under another name, which stands on the Grove's (physis_grove_scenario);
Asteria's folder, meshes, voices, enemies and Still Point rule are put in their globals.
"""
import importlib.util
import math
import pathlib
import random
import types

import unreal

import physis_quest_hints
import physis_story_rays

import physis_asteria_lore as lore
import physis_asteria_plan as plan
import physis_asteria_tools as T
from physis_lore import image_name, voice_name

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
_spec = importlib.util.spec_from_file_location('physis_asteria_arche', ROOT / 'Content/Python/physis_arche_scenario.py')
ar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ar)
base = ar.base

ASTERIA = '/Game/Asteria'
MESHES = ASTERIA + '/Meshes'
VOICES = ASTERIA + '/Audio/Voice'
LEVEL = '/Game/Levels/L_Asteria'
CENTER_LEVEL = '/Game/Levels/L_CenterOfTheUniverse'
FOLDER = 'AsteriaScene'
M = 100.0
SERENE = (.55, .85, 1.0)
VIOLET = (.62, .38, 1.0)
MOON = (.62, .72, 1.0)
EMBER = (1.0, .45, .34)
STAR = (.85, .9, 1.0)
UMBRA_MATERIAL = ASTERIA + '/Materials/M_AS_Umbra'
# The Center: the temple's top tier, 16 m south-west of the Heartbloom (the Conclave's current is north, the Grove's
# east, Arche's west, Halcyon's north-west, Hesper's north-east, Morrow's south-east; south is the sanctum's Still
# Point); she comes back 11 m out from it.
TEMPLE = (76000.0, 0.0)
SANCTUM = 3400.0 + 600.0
PORTAL = (TEMPLE[0] - 1131.0, TEMPLE[1] - 1131.0, SANCTUM + 35.0)
RETURN = (TEMPLE[0] - 778.0, TEMPLE[1] - 778.0, SANCTUM + 120.0)
INNER_X = 1000.0   # plan metres: east of this is the Night Within
INNER_FLOOR = plan.INNER_Z * M


def mesh_asset(name):
    """A mesh by its name alone: Asteria's own (SM_Y[TNEP]_), Hesper's (SM_S[TNE]_), Morrow's (SM_O*), Arche's (SM_A*),
    the Conclave's (SM_C*), a scan (SM_GS_) or the Grove's."""
    if name.startswith('/'):
        return base.asset(name)
    if name.startswith(('SM_YT_', 'SM_YN_', 'SM_YE_', 'SM_YP_')):
        return base.asset(MESHES + '/' + name)
    if name.startswith(('SM_ST_', 'SM_SN_', 'SM_SE_')):
        return base.asset('/Game/Hesper/Meshes/' + name)
    if name.startswith('SM_O'):
        return base.asset('/Game/Morrow/Meshes/' + name)
    if name.startswith('SM_A'):
        return base.asset('/Game/Arche/Meshes/' + name)
    if name.startswith('SM_C'):
        return base.asset('/Game/Conclave/Meshes/' + name)
    if name.startswith('SM_GS_'):
        return base.asset('/Game/Grove/Scans/' + name)
    return base.asset('/Game/Grove/Meshes/' + name)


base.FOLDER, base.LEVEL, base.VOICES, base.STILL_UNTIL, base.mesh_asset = FOLDER, LEVEL, VOICES, ',averted,', mesh_asset
ar.mesh_asset = mesh_asset
ar.lore = types.SimpleNamespace(ARCHE_ENEMIES=lore.ASTERIA_ENEMIES, MESSAGES=lore.MESSAGES)
# Caedra's grief is living, in the game's sense: (BP_TrainingDrone.Animal, reach cm) as Morrow's grief-shapes.
ar.ANIMALS = {**ar.ANIMALS, 7: (6, 800.0), 14: (1, 230.0), 15: (5, 350.0)}
cm, turned, component, props, wrap, asset, cls, sub = base.cm, base.turned, base.component, base.props, base.wrap, base.asset, base.cls, base.sub


STAIR_LENGTHS, STAIR_STEP = 7, 110.0        # the Stair of Lamps: seven 8 m lengths, each rising 1.1 m
STAIR_RISE = STAIR_LENGTHS * STAIR_STEP     # the roof and where the night fell stand this far over the reading room


def inner_z(x):
    """The Night Within's floor (cm) at Unreal x (cm): the reading room's, the Stair of Lamps' slope, then the roof's."""
    foot = (plan.STAIR_IN[0] - plan.STAIR_HALF[0]) * M
    t = min(max((x - foot) / (STAIR_LENGTHS * 800.0), 0.0), 1.0)
    return INNER_FLOOR + STAIR_RISE * t


class Place(ar.Place):
    def __init__(self, ground):
        super().__init__(ground)
        self.unisons = []
        self.veiled = []

    def floor(self, x, y):
        if x / M > INNER_X:
            return inner_z(x)
        return self.g.at(x, y)

    def ok(self, x, y, clear, still):
        mx, my = x / M, y / M
        if mx > INNER_X:
            return not (still and any(math.hypot(x - sx, y - sy) < still for sx, sy in self.stills))
        if plan.rim(mx, my) > .9 or plan.in_rift(mx, my, 4.0) or plan.in_pool(mx, my, 2.0) or plan.on_rock(mx, my, 2.0):
            return False
        if any(math.hypot(x - sx, y - sy) < r + clear for sx, sy, r in self.solids):
            return False
        return not (still and any(math.hypot(x - sx, y - sy) < still for sx, sy in self.stills))

    def umbra(self, label, place, yaw=0.0, scale=(1.0, 1.0, 1.0), mesh='SM_SN_Unison', hold=0.0, give='', done='', need='', hide=',averted,',
              folder='Umbra'):
        """BP_Unison (Hesper's) as the Shroud's dark standing at `place` (cm: the middle of its foot), in M_AS_Umbra.
        Inside her note it thins and lets her through; a shell (hold > 0) breaks for good once her note has covered it
        `hold` s. The actor stands at the middle of the shape's box, the shape below it."""
        figure = mesh_asset(mesh)
        box = figure.get_bounding_box() if figure else None
        size = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
        half = [(box.max.x - box.min.x) / 2 * size[0], (box.max.y - box.min.y) / 2 * size[1], (box.max.z - box.min.z) / 2 * size[2]] if box else [300, 600, 600]
        actor = self.spawn('BP_Unison', label, (place[0], place[1], place[2] + half[2]), None, folder, Need=need, Hide=hide, Give=give, Done=done,
                           Hold=float(hold), HalfX=float(half[0]), HalfY=float(half[1]), HalfZ=float(half[2]))
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        shape = component(actor, 'Shape')
        shape.set_static_mesh(figure)
        shape.set_relative_scale3d(unreal.Vector(*size))
        shape.set_relative_location(unreal.Vector(0, 0, -half[2]), False, False)
        dark = asset(UMBRA_MATERIAL, True)
        for slot in range(shape.get_num_materials()):
            shape.set_material(slot, dark)
        shape.set_editor_property('cast_shadow', False)
        shape.set_collision_profile_name('BlockAll')
        glow = component(actor, 'Glow')
        if glow is not None:
            glow.set_light_color(unreal.LinearColor(VIOLET[0], VIOLET[1], VIOLET[2], 1.0))
        self.unisons.append(label)
        return actor

    def shell(self, label, x, y, z=None, give='', done='', hold=3.0, scale=1.0, need='', folder='Shells'):
        """A shell of the dark round what stands at (x, y): breaks for good once her note has covered it `hold` s."""
        z = self.floor(x, y) - 10.0 if z is None else z
        return self.umbra(label, (x, y, z), 0.0, (scale, scale, scale), 'SM_SN_Shell', hold, give, done, need, folder=folder)

    def still(self, row, folder='Veiled', show='', hide='', pages=(), step=0.0, key=None, hold=4.0, radius=320.0, z=None):
        """BP_Stilled (Morrow's): one of the Veiled (a lore.VEILED row), a memory, or the kneeling Averted. Sitting with
        it within `radius` cm for `hold` s wakes it: the veil lifts, it says its text, gives its token. With `pages` it
        is the spoken stage: a page every `step` s of sitting, and it wakes after the last."""
        rkey, name, mesh, (x, y), yaw, voice, kind, narration, speech, after, give, need, denied = row
        px, py = cm(x, y)
        z = self.floor(px, py) if z is None else z
        done = lore.veiled_text(row) if not pages else ''
        actor = self.spawn('BP_Stilled', 'Veiled ' + rkey, (px, py, z), None, folder, Show=show, Hide=hide, Need=need, Give=give, Done=wrap(done),
                           Denied=wrap(denied), Key=(key if key is not None else (rkey if speech else '')), Pages='|'.join(wrap(p) for p in pages),
                           Step=float(step), Hold=float(hold), Radius=float(radius))
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        shape = component(actor, 'Shape')
        if shape is not None:
            figure = mesh_asset(mesh) if mesh else None
            shape.set_static_mesh(figure)
            if figure is not None:
                for slot in range(shape.get_num_materials()):
                    shape.set_material(slot, None)
                shape.set_collision_profile_name('BlockAll' if mesh.startswith('SM_YP_') else 'NoCollision')
        self.veiled.append(rkey)
        return actor


def pack(p, label, x, y, levels, room=0, spread=700.0, z=None):
    return ar.pack(p, label, x, y, levels, room, spread, z)


def cache(p, n, title, x, y, z=None):
    token = ',as_cache%d,' % n
    z = p.floor(x, y) if z is None else z
    p.relic('Night Cache %d' % n, (x, y, z + 110), token, lore.MESSAGES['cache'], divinity=40.0, mesh='SM_AN_Cache', scale=1.3)
    p.light('Night Glow %d' % n, (x, y, z + 160), SERENE, 1500, 500, 'Items')
    p.site(title, x, y, 2, token)


def dress(p, label, rows, folder, origin=(0.0, 0.0)):
    for k, (mesh, x, y, yaw, scale, solid) in enumerate(rows):
        px, py = cm(origin[0] + x, origin[1] + y)
        p.mesh('%s %d' % (label, k), mesh, (px, py, p.g.at(px, py) - 3), yaw, scale, folder, solid=solid)


def veiled_row(key):
    return next(row for row in lore.VEILED if row[0] == key)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def stand_at(p, x, y, z=None):
    return (x, y, (p.floor(x, y) if z is None else z) + 96.0)


# ---------------------------------------------------------------- the city

def gate(p):
    gx, gy = cm(*plan.GATE)
    floor = p.g.at(gx, gy)
    p.spawn('BP_AsteriaCurrent', 'Current Home', (gx, gy, floor + 25), None, 'Gate', Need='', Dest=2, Radius=180.0)
    p.solids.append((gx, gy, 500))
    p.light('Gate Glow', (gx, gy, floor + 600), SERENE, 9000, 2800, 'Gate')
    x, y = cm(*plan.GATE_STILL)
    p.check('Moon Gate', x, y, lore.QUEST_ARRIVE, 800.0)
    p.marks['Arrival'] = p.at(x, y, 120)
    p.marker('Arrival', p.marks['Arrival'], 'AsteriaArrival', 'Gate')
    for k, side in enumerate((-1, 1)):
        ax, ay = cm(plan.GATE[0] + 18.0, plan.GATE[1] + side * 9.0)
        p.mesh('Moon Gate Pier %d' % k, 'SM_AN_Obelisk', (ax, ay, p.g.at(ax, ay) - 10), 0.0, 1.6, 'Gate', solid=150)
    fx, fy = cm(plan.GATE[0] + 18.0, plan.GATE[1])
    p.mesh('Moon Gate', 'SM_AN_GateFrame', (fx, fy, p.g.at(fx, fy) - 30), 0.0, 1.0, 'Gate')
    dress(p, 'Gate', (('SM_AN_Lantern', -8.0, 12.0, 0.0, 1.0, 40), ('SM_AN_Lantern', 12.0, 14.0, 0.0, 1.0, 40), ('SM_AN_Bench', -14.0, -8.0, 30.0, 1.0, 130),
                      ('SM_AN_Urn', 10.0, -14.0, 0.0, 1.0, 60), ('SM_AN_Column', -18.0, 16.0, 0.0, 1.0, 90)), 'Gate', plan.GATE)
    cache(p, 1, 'Moon Gate Cache', *cm(-470.0, -14.0))


def way(p):
    pack(p, 'Lamplit Way', *cm(-424.0, 46.0), (1, 1, 2), 901, 600)
    p.encounter('Lamplit Way', *cm(-424.0, 46.0), 901, ',as_road,', 'The Ward\'s patrol is down. The way to the House of Lamps is clear.')
    pack(p, 'Way North', *cm(-352.0, 34.0), (1, 2), 0, 600)
    pack(p, 'Hall Lane', *cm(-372.0, 140.0), (2, 2, 1), 0, 700)


HOUSE_DRESS = (('SM_AN_Bench', 8.0, -8.0, 20.0, 1.0, 130), ('SM_AN_Bench', 9.0, 8.0, -20.0, 1.0, 130), ('SM_AN_Basin', 16.0, 0.0, 0.0, 1.0, 380),
               ('SM_AN_Lantern', 12.0, 14.0, 0.0, 1.0, 40), ('SM_AN_Lantern', 12.0, -14.0, 0.0, 1.0, 40), ('SM_AN_Urn', -2.0, 20.0, 0.0, 1.0, 60),
               ('SM_AN_Lantern', 4.0, 18.0, 0.0, 1.0, 40), ('SM_AN_Lantern', 4.0, -18.0, 0.0, 1.0, 40))


def house(p):
    hx, hy = plan.HOUSE
    p.check('House of Lamps', *cm(*plan.HOUSE_STILL), 'The House of Lamps. Speak to Aeon.').set_editor_property('Until', ',as_house,')
    x, y = cm(hx - 16.0, hy)
    p.mesh('House of Lamps', 'SM_AN_Hall', (x, y, p.g.at(x, y) - 20), 0.0, 1.0, 'House', solid=1100)
    dress(p, 'House', HOUSE_DRESS, 'House', plan.HOUSE)
    # The only lamps lit in Asteria: small, hooded, ice blue.
    for k, (dx, dy) in enumerate(((12.0, 14.0), (12.0, -14.0), (4.0, 18.0), (4.0, -18.0))):
        lx, ly = cm(hx + dx, hy + dy)
        p.light('House Lamp %d' % k, (lx, ly, p.g.at(lx, ly) + 300), SERENE, 1800, 1100, 'House')
    p.light('House Door', (x + 900, y, p.g.at(x, y) + 350), SERENE, 3000, 1600, 'House')
    for row in lore.PEOPLE:
        if row[5][0] < -250.0:
            p.solids.append((row[5][0] * M, row[5][1] * M, 250))


def rift(p):
    """The Moonbridge: Kathodos's Span (32 m, deck at its pivot) over the 26 m Rift, unwoven until she reweaves it (for
    good: ,as_bridge,); the Shroud's dark stands across its far end, so it is crossed only inside her note. The barrier
    she remembers."""
    my = plan.RIFT_CROSS_Y * M
    mx = plan.rift_x(plan.RIFT_CROSS_Y) * M
    south, north = plan.BRIDGE_SOUTH[0] * M - 300.0, plan.BRIDGE_NORTH[0] * M + 300.0
    zs, zn = p.g.at(south, my), p.g.at(north, my)
    deck = max(zs, zn) + 5.0
    pitch = math.degrees(math.atan2(zn - zs, north - south))
    span = p.weave('The Moonbridge', 'SM_AN_Span', (mx, my, (zs + zn) / 2 + 5.0), 0.0, give=',as_bridge,', done=lore.MESSAGES['bridge'], need=',reweave,',
                   mark=(0.0, 0.0, 260.0), range_m=60.0, drift=700.0, stand=stand_at(p, south - 900.0, my), folder='Rift')
    span.set_actor_rotation(unreal.Rotator(0, pitch, 0), False)
    p.light('Moonbridge Scar', (mx, my, deck + 500), VIOLET, 2600, 2200, 'Rift', ('AsteriaScar',))
    # The dark at the far end: 8 m deep over the bridge's last 3 m and the rim beyond, 16 m across.
    ux = north + 150.0
    p.umbra('Moonbridge Dark', (ux, my, p.g.at(ux, my) - 120.0), 0.0, (8.0 / 6.0, 16.0 / 12.0, 9.0 / 12.0), folder='Rift')
    p.light('Moonbridge Dark Light', (ux - 300.0, my, p.g.at(ux, my) + 600.0), VIOLET, 3000, 1800, 'Rift', ('AsteriaScar',))
    for k, x in enumerate((south - 300.0, north + 600.0)):
        p.light('Bridge Abutment %d' % k, (x, my + 400.0, p.g.at(x, my) + 300), SERENE if k == 0 else VIOLET, 1200, 800, 'Rift')
    # The ramp out of the Rift, lit at its foot and its head.
    for k, along in enumerate((-6.0, -60.0)):
        x, y = cm(plan.rift_x(plan.RIFT_RAMP_Y) - plan.RIFT_FLOOR + along, plan.RIFT_RAMP_Y)
        p.mesh('Ramp Lantern %d' % k, 'SM_AN_Lantern', (x, y + 500.0, p.g.at(x, y + 500.0) - 5.0), 0.0, 1.0, 'Rift')
        p.light('Ramp Light %d' % k, (x, y + 500.0, p.g.at(x, y + 500.0) + 330.0), SERENE, 1800, 1800, 'Rift')
    pack(p, 'Rift South', *cm(-200.0, 60.0), (1, 2), 0, 600)


def market(p):
    mx_, my_ = cm(*plan.MARKET)
    p.check('Star Market', mx_, my_, lore.QUEST_THREE).set_editor_property('Until', ',as_mems,')
    dress(p, 'Market', (('SM_AN_Basin', 0.0, 14.0, 0.0, 1.0, 380), ('SM_AN_Bench', 8.0, -10.0, 10.0, 1.0, 130), ('SM_AN_Bench', -8.0, -11.0, -10.0, 1.0, 130),
                        ('SM_AN_Lantern', 12.0, -12.0, 0.0, 1.0, 40), ('SM_AN_Lantern', -12.0, 12.0, 0.0, 1.0, 40), ('SM_AN_Urn', 14.0, 6.0, 0.0, 1.0, 60),
                        ('SM_AN_Obelisk', -16.0, -2.0, 0.0, 1.0, 120)), 'Market', plan.MARKET)
    for k, (level, x, y) in enumerate(((2, -40.0, 30.0), (2, -36.0, -14.0), (1, -48.0, 8.0))):
        p.enemy(level, 'Market %d' % k, x * M, y * M, 902)
    p.encounter('Star Market', -42.0 * M, 8.0 * M, 902, ',as_market,', 'The Star Market is clear.')
    for label, (x, y), levels in (('Pool Walk', (-40.0, -84.0), (1, 2)), ('Gallery Walk', (-30.0, 110.0), (1, 1, 3)), ('Night Road', (40.0, 30.0), (2, 3))):
        pack(p, label, *cm(x, y), levels, 0, 700)
    cache(p, 2, 'Star Market Cache', *cm(-60.0, 40.0))


def pools(p):
    """The Moon Pools: the far pool deep, Ithe Veiled on its island; three slabs of restless causeway (Reweave: each
    holds 12 s) from the east bank to the island. Once the Shroud lifts the causeway stands whole."""
    p.check('Moon Pools', *cm(*plan.POOLS_STILL), lore.QUEST_THREE).set_editor_property('Until', ',as_mems,')
    surface = plan.pool_surface(3) * M
    top = surface + 40.0
    ix, iy = plan.ISLAND
    bank_y = plan.POOLS[3][1] + plan.POOLS[3][3]           # the far pool's east bank (y)
    edge_y = iy + plan.ISLAND_RADIUS - .5
    n = 3
    slabs = [bank_y - (k + .5) * (bank_y - edge_y) / n for k in range(n)]
    for k, y in enumerate(slabs):
        sx, sy = cm(ix, y)
        before = slabs[k - 1] if k else bank_y + 2.0
        p.weave('Causeway %d' % k, 'SM_AN_Causeway', (sx, sy, top), 90.0, hold=12.0, need=',reweave,', hide=',averted,', mark=(0.0, 0.0, 180.0),
                range_m=16.0, drift=200.0, stand=(sx, before * M, top + 96.0), folder='Pools')
        whole = p.mesh('Causeway Whole %d' % k, 'SM_AN_Causeway', (sx, sy, top), 90.0, 1.0, 'Pools', tags=('AsteriaBloom',))
        whole.set_actor_hidden_in_game(True)
    p.still(veiled_row('Ithe'), z=surface + 100.0)
    p.light('Ithe Light', (ix * M, iy * M, surface + 600.0), MOON, 1600, 1600, 'Pools')
    for k, (level, x, y) in enumerate(((5, 30.0, -232.0), (2, 50.0, -210.0), (1, 14.0, -250.0))):
        p.enemy(level, 'Pool Guard %d' % k, x * M, y * M, 911)
    p.encounter('Pool Guards', 34.0 * M, -228.0 * M, 911, ',as_pools,', 'The Ward at the pools is down.')
    cache(p, 3, 'Moon Pools Cache', *cm(-50.0, -230.0))
    dress(p, 'Pools', (('SM_AN_Bench', 30.0, -184.0, 90.0, 1.0, 130), ('SM_AN_Lantern', 20.0, -186.0, 0.0, 1.0, 40), ('SM_AN_Urn', 52.0, -222.0, 0.0, 1.0, 60),
                       ('SM_AN_Lantern', 96.0, -282.0, 0.0, 1.0, 40)), 'Pools')


GALLERY_RING = 26.0


def galleries(p):
    """The Lantern Galleries: colonnades in a ring round the lamp-makers' court, Corrah Veiled at her bench in it, and
    the Shroud's dark closing every way in through the ring (a maze she walks through inside her note)."""
    p.check('Lantern Galleries', *cm(*plan.GALLERY_STILL), lore.QUEST_THREE).set_editor_property('Until', ',as_mems,')
    cx, cy = plan.COURT
    for k in range(16):
        a = math.radians(k * 22.5)
        x, y = cm(cx + math.cos(a) * (GALLERY_RING + 8.0), cy + math.sin(a) * (GALLERY_RING + 8.0))
        p.mesh('Gallery Column %d' % k, 'SM_AN_Column', (x, y, p.g.at(x, y) - 20), math.degrees(a), 1.0, 'Galleries', solid=90)
    for k in range(8):
        a = math.radians(k * 45.0 + 11.25)
        x, y = cm(cx + math.cos(a) * GALLERY_RING, cy + math.sin(a) * GALLERY_RING)
        if k % 2 == 0:
            p.mesh('Gallery Arch %d' % k, 'SM_AN_Arch', (x, y, p.g.at(x, y) - 20), math.degrees(a), 1.0, 'Galleries', solid=0)
        p.umbra('Gallery Dark %d' % k, (x, y, p.g.at(x, y) - 100.0), math.degrees(a), (.8, 11.0 / 12.0, .8), folder='Galleries')
    for k in range(8):
        a = math.radians(k * 45.0 + 33.75)
        x, y = cm(cx + math.cos(a) * GALLERY_RING, cy + math.sin(a) * GALLERY_RING)
        p.mesh('Gallery Wall %d' % k, 'SM_AN_Wall', (x, y, p.g.at(x, y) - 40), math.degrees(a), (1.0, 1.12, .9), 'Galleries')
    bx, by = cm(cx - 1.0, cy - 1.5)
    p.mesh('Corrah\'s Bench', 'SM_AN_Pedestal', (bx, by, p.g.at(bx, by) - 5), 30.0, 1.0, 'Galleries', solid=120)
    p.still(veiled_row('Corrah'))
    p.light('Court Dark', (cx * M, cy * M, p.g.at(cx * M, cy * M) + 900.0), VIOLET, 3200, 2600, 'Galleries', ('AsteriaScar',))
    gx, gy = cm(plan.GALLERIES[0] - 30.0, plan.GALLERIES[1] - 30.0)
    for k, level in enumerate((5, 4, 1)):
        a = k * 2.1
        p.enemy(level, 'Gallery Guard %d' % k, gx + math.cos(a) * 700.0, gy + math.sin(a) * 700.0, 921)
    p.encounter('Gallery Guard', gx, gy, 921, ',as_galleries,', 'The Ward at the Galleries is down.')
    cache(p, 4, 'Lantern Galleries Cache', *cm(plan.GALLERIES[0] - 40.0, plan.GALLERIES[1] + 70.0))
    pack(p, 'Galleries South', *cm(-10.0, 230.0), (3, 4), 0, 700)


def rock(p):
    """The Watch Rock: the Sky Stair (Kathodos's grand stair, rewoven for good: ,as_stair,) up its south-west face;
    Hollin Veiled on the top, facing the Orrery; Wend's lens beside him."""
    p.check('Watch Rock', *cm(*plan.ROCK_STILL), lore.QUEST_THREE).set_editor_property('Until', ',as_mems,')
    sx, sy = cm(*plan.STAIR_AT)
    z = plan.STAIR_Z * M
    ux, uy = math.cos(math.radians(plan.STAIR_BEARING)), math.sin(math.radians(plan.STAIR_BEARING))
    p.weave('The Sky Stair', 'SM_AN_Stair', (sx, sy, z), plan.STAIR_YAW, give=',as_stair,', need=',reweave,', mark=(-400.0, 0.0, 900.0), range_m=60.0,
            drift=600.0, stand=stand_at(p, sx + ux * 2400.0, sy + uy * 2400.0), folder='Rock')
    p.light('Sky Stair Scar', (sx, sy, z + 900), VIOLET, 2400, 2000, 'Rock', ('AsteriaScar',))
    top = plan.ROCK_TOP * M
    p.still(veiled_row('Hollin'), z=top)
    hx, hy = cm(*plan.HOLLIN)
    p.light('Hollin Light', (hx, hy, top + 500.0), MOON, 1600, 1500, 'Rock')
    lx, ly = cm(plan.HOLLIN[0] - 6.0, plan.HOLLIN[1] + 4.0)
    p.relic('Wend\'s Lens', (lx, ly, top + 100.0), ',lens,', lore.MESSAGES['lens'], ',wend,', mesh='SM_YN_Lens', scale=2.0)
    gx, gy = cm(plan.ROCK[0] - 50.0, plan.ROCK[1] - 50.0)
    for k, level in enumerate((5, 3, 2)):
        a = k * 2.1
        p.enemy(level, 'Rock Guard %d' % k, gx + math.cos(a) * 700.0, gy + math.sin(a) * 700.0, 931)
    p.encounter('Rock Guard', gx, gy, 931, ',as_rock,', 'The Ward at the Watch Rock is down.')
    cache(p, 5, 'Watch Rock Cache', *cm(plan.ROCK[0] + 30.0, plan.ROCK[1] - 40.0))


ROAD_DARK = (262.0, 292.0, 322.0, 352.0)


def road(p):
    """The Night Road: walls on both sides from the market's road to the court, and the dark across it four times."""
    p.check('Night Road', *cm(*plan.ROAD_STILL), 'The Night Road. The Orrery is at its end.')
    x = plan.ROAD_SOUTH
    k = 0
    while x < plan.COURT_GATE[0] - 8.0:
        for side in (-1, 1):
            wx, wy = cm(x + 6.0, side * 11.5)
            p.mesh('Road Wall %d %s' % (k, 'E' if side > 0 else 'W'), 'SM_AN_Wall', (wx, wy, p.g.at(wx, wy) - 60), 90.0 * side, (1.0, 1.0, 1.0), 'Road')
        x += 12.0
        k += 1
    for k, vx in enumerate(ROAD_DARK):           # an arch 15 m before each dark (Kathodos's gate frame: a 10 m opening)
        ax, ay = cm(vx - 15.0, 0.0)
        p.mesh('Road Arch %d' % k, 'SM_AN_GateFrame', (ax, ay, p.g.at(ax, ay) - 30), 180.0, 1.0, 'Road')
    for k, vx in enumerate(ROAD_DARK):
        px, py = cm(vx, 0.0)
        p.umbra('Road Dark %d' % k, (px, py, p.g.at(px, py) - 100.0), 0.0, (1.0, 23.0 / 12.0, 1.0), folder='Road')
        p.light('Road Dark Light %d' % k, (px - 400.0, py, p.g.at(px, py) + 700.0), VIOLET, 2600, 2000, 'Road', ('AsteriaScar',))
    for k, (level, x, y) in enumerate(((5, 278.0, 3.0), (2, 306.0, -4.0), (5, 338.0, 2.0), (1, 300.0, 5.0), (4, 356.0, -3.0))):
        p.enemy(level, 'Road Guard %d' % k, x * M, y * M, 941)
    p.encounter('Road Guard', 300.0 * M, 0.0, 941, ',as_roadguard,', 'The Night Road is clear. The Orrery is ahead.')
    pack(p, 'Night Road Stalker', *cm(300.0, 80.0), (5,), 0, 700)   # level 5 in a loose pack: a Crest Stalker


WALL_SLOTS = 17


def orrery(p):
    """The Orrery's court: its ring wall with the gate open to the Night Road, the Orrery at its north side, Caedra
    Veiled before its door. With the three memories, sitting with her takes Physis into the Night Within."""
    cx, cy = cm(*plan.ORRERY)
    radius = plan.COURT_WALL * M
    floor = p.g.at(cx, cy)
    for k in range(WALL_SLOTS):
        bearing = 180.0 + k * 360.0 / WALL_SLOTS
        b = math.radians(bearing)
        x, y = cx + math.cos(b) * radius, cy + math.sin(b) * radius
        if k == 0:
            p.mesh('Court Gate', 'SM_AN_GateFrame', (x, y, p.g.at(x, y) - 30), bearing, 1.0, 'Orrery')
        else:
            p.mesh('Court Wall %d' % k, 'SM_AN_Wall', (x, y, p.g.at(x, y) - 60), bearing, (1, 1.02, 1.06), 'Orrery')
    p.check('Orrery', *cm(*plan.COURT_STILL), lore.QUEST_COURT)
    tx, ty = cm(*plan.TOWER)
    base_z = p.g.at(tx, ty) - 40
    p.mesh('The Orrery', 'SM_YN_Orrery', (tx, ty, base_z), 180.0, 1.0, 'Orrery', solid=1100)
    p.mesh('The Shroud', 'SM_YN_Shroud', (tx, ty, base_z), 180.0, 1.0, 'Orrery', collide=False, tags=('AsteriaScar',))
    p.mesh('Orrery Door Shut', 'SM_YN_OrreryDoor0', (tx, ty, base_z), 180.0, 1.0, 'Orrery', collide=False, tags=('AsteriaScar',))
    p.mesh('Orrery Door Open', 'SM_YN_OrreryDoor1', (tx, ty, base_z), 180.0, 1.0, 'Orrery', collide=False, tags=('AsteriaBloom',)).set_actor_hidden_in_game(True)
    door = (tx - 1150.0, ty, p.g.at(tx, ty))
    p.switch('Orrery Door', door, 180.0, 'SM_AN_Pedestal', False, (.01, .01, .01), 'Orrery', Need=',averted,', Give=',as_dooropen,',
             Denied=lore.MESSAGES['orrery_shut'], Done=lore.MESSAGES['door'])
    p.relic('The Shroud\'s Heart', (tx - 1500.0, ty - 900.0, floor + 115), ',aug_hp12,', lore.MESSAGES['heart'], ',averted,', heal=True, mesh='SM_AN_Seedstone',
            scale=2.0)
    p.light('Shroud Light', (tx, ty, floor + 4200), VIOLET, 12000, 6000, 'Orrery', ('AsteriaScar',))
    p.light('Armillary Light', (tx, ty, floor + 3200), SERENE, 6000, 3000, 'Orrery', ('AsteriaBloom',)).set_actor_hidden_in_game(True)
    p.light('Orrery Door Light', (tx - 1300.0, ty, floor + 500), VIOLET, 2000, 1400, 'Orrery', ('AsteriaScar',))
    p.still(veiled_row('CaedraVeiled'), hide=',averted,', radius=360.0)
    vx, vy = cm(*plan.CAEDRA)
    p.require('Memories', (vx, vy, floor + 300), (',as_mem1,', ',as_mem2,', ',as_mem3,'), ',as_mems,', lore.MESSAGES['memories'])
    p.marker('Court Return', (vx - 600.0, vy - 300.0, floor + 120), 'AsteriaCourt', 'Orrery')
    for k, (level, bearing, r) in enumerate(((5, 60.0, 1900.0), (5, 300.0, 1900.0), (3, 120.0, 1500.0), (1, 240.0, 1500.0))):
        b = math.radians(bearing)
        p.enemy(level, 'Court Guard %d' % k, cx + math.cos(b) * r, cy + math.sin(b) * r, 951, floor)
    p.encounter('Court Guard', cx, cy, 951, ',as_court,', 'The Ward in the Orrery\'s court is down. Caedra stands before the door.', z=floor)
    for k, bearing in enumerate((90.0, 270.0)):
        b = math.radians(bearing)
        p.pickup(0, 'Court Capsule %d' % k, cx + math.cos(b) * 2600.0, cy + math.sin(b) * 2600.0, floor)


def hall(p):
    """The Hall of Charts: three star-stones before its door, each in a shell of the dark; with all three clear the
    Hall's blade can be taken. A Siegeframe walks before it."""
    lx, ly = cm(*plan.HALL)
    floor = p.g.at(lx, ly)
    p.mesh('Hall of Charts', 'SM_AN_Hall', (lx - 600.0, ly, floor - 20), 0.0, 1.0, 'Hall', solid=1100)
    for k in range(3):
        sx, sy = lx + 900.0, ly + (k - 1) * 600.0
        z = p.g.at(sx, sy)
        p.mesh('Star-stone %d' % (k + 1), 'SM_YN_StarStone', (sx, sy, z - 10), 180.0, 1.0, 'Hall', solid=100)
        p.shell('Star-stone Shell %d' % (k + 1), sx, sy, z - 20, ',as_stone%d,' % (k + 1), lore.MESSAGES['stone'], 3.0, .8, folder='Hall')
    p.require('Hall Stones', (lx, ly, floor + 600), (',as_stone1,', ',as_stone2,', ',as_stone3,'), ',as_stones,', lore.MESSAGES['stones'])
    p.relic('The First Chart', (lx + 300.0, ly, floor + 115), ',as_firstchart,', lore.MESSAGES['blade'], ',as_stones,', divinity=60.0, mesh='SM_AN_Tablet',
            scale=1.2)
    p.site('Hall of Charts', lx, ly, 0, ',as_firstchart,')
    # The dark across the colonnade's front and both long sides (tag AsteriaHall: gone with ,as_stones,).
    hx_ = lx - 600.0
    for label, (bx, by), yaw, wide in (('Front', (hx_ + 1045.0, ly), 0.0, 14.4), ('East', (hx_ - 30.0, ly + 715.0), 90.0, 21.6),
                                       ('West', (hx_ - 30.0, ly - 715.0), 90.0, 21.6)):
        p.mesh('Hall Dark ' + label, 'SM_YN_UmbraDoor', (bx, by, floor - 20), yaw, (1.0, wide / 2.2, 2.4), 'Hall', tags=('AsteriaHall',))
    for k, (dx, dy, yaw) in enumerate(((-300.0, -350.0, 20.0), (-300.0, 350.0, -20.0), (-650.0, -200.0, 8.0), (-650.0, 200.0, -8.0))):
        p.mesh('Hall Chart %d' % k, 'SM_AN_Tablet', (hx_ + dx, ly + dy, floor + 40), yaw, 1.0, 'Hall', solid=60)
    p.enemy(6, 'Hall Siegeframe', lx + 1800.0, ly - 2200.0, 961)
    p.encounter('Hall Siegeframe', lx + 1800.0, ly - 2200.0, 961, ',as_siege,', 'The Siegeframe is still.')
    pack(p, 'Hall Leviathan', *cm(-300.0, 225.0), (6,), 0, 900)   # level 6 in a loose pack: the Leviathan


def sealed(p):
    """Vaults for abilities learned elsewhere: Sit With (Morrow) and Resonance Link (the Grove) both open already."""
    for n, ((x, y), ability) in enumerate(((plan.SEALED_SIT, ',sitwith,'), (plan.SEALED_LINK, ',resonance,')), 1):
        px, py = cm(x, y)
        yaw = math.degrees(math.atan2(-py, -px))
        door = p.spawn('BP_AbilitySocket', 'Sealed Vault %d' % n, (px, py, p.g.at(px, py) - 10), None, 'Sealed', Ability=ability, Give=',as_seal%d,' % n,
                       Radius=900.0, Hold=0.0, Solid=True, Message='The vault\'s seal opens.')
        door.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = p.reskin(door, 'SM_AN_VaultDoor')
        if part:
            part.set_collision_profile_name('BlockAll')
        back = turned(-420.0, 0.0, yaw)
        p.mesh('Sealed Cell %d' % n, 'SM_AN_House1', (px + back[0], py + back[1], p.g.at(px, py) - 20), yaw, (.7, .9, .8), 'Sealed', solid=500)
        entry = lore.ASTERIA_GATES[0]
        p.scan(entry[0], entry[1], entry[2], (px + turned(300.0, 0.0, yaw)[0], py + turned(300.0, 0.0, yaw)[1], None), True, 'Sealed')
        p.site('Sealed Vault %d' % n, px, py, 1, ',as_seal%d,' % n)
        front = turned(250.0, 0.0, yaw)
        p.relic('Sealed Vault %d Cache' % n, (px + front[0], py + front[1], p.g.at(px, py) + 110), ',as_sealgift%d,' % n,
                'The vault held a pilgrim\'s store. Divinity +80.', ',as_seal%d,' % n, divinity=80.0, mesh='SM_AN_Cache', scale=1.5)


CROWD = ((-420.0, 24.0), (-362.0, -6.0), (-226.0, 14.0), (-84.0, -14.0), (-56.0, 18.0), (-34.0, -96.0), (-18.0, 124.0), (62.0, 7.0), (152.0, -6.0),
         (196.0, 252.0), (404.0, -30.0), (398.0, 32.0))


def crowd(p):
    """Twelve more of the Veiled where the Shroud caught them in the streets (BP_Stilled). Their Need is never held, so
    sitting with one says lore.MESSAGES['waiting']; their Give is ,averted,, so they thaw where they stand when the
    Shroud lifts."""
    for k, (x, y) in enumerate(CROWD):
        yaw = heading((x, y), plan.TOWER)
        row = ('Crowd%02d' % k, 'One of the Veiled', 'SM_YP_Veiled%d' % (k % 3), (x, y), yaw, '', 'firstone', '', '', '', ',averted,', ',as_never,',
               lore.MESSAGES['waiting'])
        p.still(row, 'Veiled', radius=300.0)


def lamps(p):
    """The city's lamps, dark under the Shroud: every lantern the level scattered and the set pieces' own get a light
    that shows once the Averted is sat with (AsteriaBloom)."""
    rows = base.read_json(T.ART / 'scatter.json').get('SM_AN_Lantern', []) if hasattr(base, 'read_json') else []
    if not rows:
        import json
        rows = json.loads((T.ART / 'scatter.json').read_text()).get('SM_AN_Lantern', [])
    made = 0
    for k, row in enumerate(rows):
        light = p.light('Lamp %02d' % k, (row[0], row[1], row[2] + 330.0), SERENE, 1800, 1500, 'Lamps', ('AsteriaBloom',))
        light.set_actor_hidden_in_game(True)
        made += 1
    for label, (x, y) in (('Market', plan.MARKET), ('Pools', plan.POOLS_STILL), ('Galleries', plan.COURT), ('Rock', plan.ROCK_STILL),
                          ('Road', plan.ROAD_STILL), ('Court', plan.ORRERY), ('Gate', plan.GATE)):
        lx, ly = cm(x, y)
        light = p.light('Lamp ' + label, (lx, ly, p.g.at(lx, ly) + 900.0), STAR, 5000, 5000, 'Lamps', ('AsteriaBloom',))
        light.set_actor_hidden_in_game(True)
        made += 1
    return made


# ---------------------------------------------------------------- the Night Within

def within(p):
    """Caedra's mind: the reading room on its island, the Stair of Lamps in the air, the roof, and where the night fell,
    in a row along x 1.6 km north of the Orrery. Its dark doors (AsteriaRoom1-2) open as she sits with the memories;
    the walk to where the night fell (AsteriaWay) shows when the third is sat with."""
    z0 = INNER_FLOOR
    kx, ky = cm(*plan.STUDY)
    p.mesh('Study Island', 'SM_YN_Island', (kx, ky, z0 - 40), 0.0, (1.25, 1.25, 1.0), 'Within')
    p.mesh('Reading Room', 'SM_YN_Study', (kx, ky, z0 + 5), 0.0, 1.0, 'Within')
    for k, (dx, dy) in enumerate(((-450.0, -450.0), (450.0, 450.0))):
        p.light('Study Lamp %d' % k, (kx + dx, ky + dy, z0 + 200), SERENE, 700, 900, 'Within')
    p.light('Study Oculus', (kx, ky, z0 + 330), MOON, 600, 900, 'Within')
    sx, sy = cm(*plan.INNER_STILL)
    still = p.spawn('BP_Checkpoint', 'Still Point The Night Within', (sx, sy, z0 + 110), folder='Still Points', Radius=500.0, Objective=lore.QUEST_WITHIN)
    still.set_editor_property('Until', ',averted,')
    p.stills.append((sx, sy))
    p.marks['Still Point The Night Within'] = (sx, sy, z0 + 110)
    p.marker('Within Arrival', (sx, sy, z0 + 120), 'AsteriaInner', 'Within')
    for key, mesh, (x, y, lift), yaw, scale, narration, give in lore.MEMORIES:
        row = (key, key, mesh, (x, y), yaw, '', '', narration, '', '', give, '', '')
        p.still(row, 'Within', hold=3.5, radius=260.0 if key != 'Scope' else 500.0, z=inner_z(x * M) + 5 + lift)
    p.mesh('Study Dark Door', 'SM_YN_UmbraDoor', (kx + 720.0, ky, z0 + 5), 0.0, 1.0, 'Within', tags=('AsteriaRoom1',))
    # The Stair of Lamps: seven lengths of 8 m in the air from the reading room's door; the fourth holds her lamp.
    hall0 = (plan.STAIR_IN[0] - plan.STAIR_HALF[0]) * M
    # Each length is pitched to climb 1.1 m (and stretched by 1/cos so the lengths still meet): she climbs the stair
    # Caedra never finished, 7.7 m from the reading room to the roof.
    pitch = math.degrees(math.atan2(STAIR_STEP, 800.0))
    stretch = 1.0 / math.cos(math.radians(pitch))
    for k in range(STAIR_LENGTHS):
        x = hall0 + (k * 8.0 + 4.0) * M
        p.mesh('Stair of Lamps %d' % k, 'SM_YN_Gallery1' if k == 3 else 'SM_YN_Gallery0', (x, 0.0, inner_z(x) + 5), 0.0, (stretch, 1.0, 1.0), 'Within',
               pitch=pitch)
        p.light('Gallery Lamp %d' % k, (x, 0.0, inner_z(x) + 250), SERENE if k == 3 else MOON, 500 if k == 3 else 200, 700, 'Within')
    end = (plan.STAIR_IN[0] + plan.STAIR_HALF[0]) * M
    z0 = INNER_FLOOR + STAIR_RISE          # from here on: the roof's height
    p.mesh('Stair Dark Door', 'SM_YN_UmbraDoor', (end - 40.0, 0.0, z0 + 5), 0.0, (1.0, 2.4, 1.2), 'Within', tags=('AsteriaRoom2',))
    for k, (dx, dy) in enumerate(((-1200.0, 80.0), (300.0, -90.0), (1600.0, 60.0))):
        sx_ = plan.STAIR_IN[0] * M + dx
        p.enemy(14, 'Stair Shape %d' % k, sx_, dy, 971, inner_z(sx_))
    # The roof: a wide island in the dark, the walk to it from the stair's end.
    fx, fy, fr = plan.ROOF_IN
    p.mesh('Stair Walk', 'SM_YN_Walk', (end + 400.0, 0.0, z0), 0.0, 1.0, 'Within')
    p.mesh('Roof Island', 'SM_YN_Island', (fx * M, fy * M, z0), 0.0, (fr / 10.0, fr / 10.0, 1.6), 'Within')
    p.light('Roof Moon', (fx * M, fy * M, z0 + 1500), MOON, 2400, 6000, 'Within')
    for k, (level, dx, dy) in enumerate(((14, -10.0, 14.0), (14, 8.0, -18.0), (15, 20.0, 10.0), (14, 26.0, -6.0))):
        p.enemy(level, 'Roof Shape %d' % k, (fx + dx) * M, (fy + dy) * M, 972, z0)
    # The way to where the night fell, and the night as she remembers it: a court of the Orrery on an island, the Averted.
    cx, cy, cr = plan.NIGHT_IN
    edge0, edge1 = fx + fr - 2.0, cx - cr + 2.0
    n = max(1, int(math.ceil((edge1 - edge0) / 9.5)))
    for k in range(n):
        x = edge0 + (k + .5) * (edge1 - edge0) / n
        walk = p.mesh('Way %d' % k, 'SM_YN_Walk', (x * M, 0.0, z0), 0.0, ((edge1 - edge0) / n / 10.0 + .05, 1.0, 1.0), 'Within', tags=('AsteriaWay',))
        walk.set_actor_hidden_in_game(True)
    p.mesh('Night Island', 'SM_YN_Island', (cx * M, cy * M, z0), 0.0, (cr / 10.0, cr / 10.0, 1.3), 'Within')
    for k, y in enumerate((-18.0, 18.0)):
        p.mesh('Remembered Column %d' % k, 'SM_AN_Column', ((cx + 14.0) * M, y * M, z0), 0.0, 1.4, 'Within')
    p.mesh('Remembered Arch', 'SM_AN_GateFrame', ((cx + 20.0) * M, 0.0, z0 - 20.0), 180.0, 1.0, 'Within')
    p.enemy(7, 'The Averted', (cx - 2.0) * M, cy * M, 973, z0)
    p.encounter('The Averted', (cx - 2.0) * M, cy * M, 973, ',as_still,', lore.MESSAGES['still'], lore.QUEST_SIT, z=z0)
    kneel = ('Averted', 'The Averted', 'SM_YP_Averted', (cx - 2.0, cy), 180, '', '', '', '', '', ',averted,', '', '')
    stage = p.still(kneel, 'Within', show=',as_still,', hide=',averted,', pages=lore.stage_pages(lore.STAGE), step=lore.STAGE_STEP,
                    key='CaedraStage', radius=900.0)
    stage.set_editor_property('Times', stage_times())
    p.light('Averted Light', ((cx - 2.0) * M, cy * M, z0 + 450), VIOLET, 4000, 3000, 'Within')


def stage_times():
    """BP_Stilled.Times for Caedra's stage: when each page starts, in seconds of sitting, and last when the stage ends.
    A voiced page lasts its recording and half a second more; a narration page its reading at three words a second and
    a second more; never less than STAGE_STEP. (With one fixed step every new page stopped the recording still playing.)"""
    import wave
    starts, t = [], 0.0
    for k, (who, line) in enumerate(lore.STAGE):
        starts.append(t)
        length = len(line.split()) / 3.0 + 1.0
        clip = ROOT / 'Art/Audio/Asteria/Voice' / (voice_name(lore.person_key('CaedraStage', k)) + '.wav')
        if who and clip.exists():
            with wave.open(str(clip)) as w:
                length = w.getnframes() / float(w.getframerate()) + 0.5
        t += max(lore.STAGE_STEP, length)
    starts.append(t)
    return '|'.join('%.2f' % v for v in starts)


# ---------------------------------------------------------------- the city between the set pieces

SAFE = ((plan.GATE, 55.0), (plan.HOUSE, 75.0), (plan.ORRERY, plan.COURT_WALL + 10.0))
PATROLS = ((1, 1, 2), (2, 2), (1, 3), (2, 3), (3, 4), (2, 4))


def life(p):
    """The Ward's patrols on the roads and shoals of Arche's animals out in the open ground, harder toward the Orrery,
    and Kathodos's roadside pieces (shrines, houses, courts) between. Seeded."""
    rng = random.Random(9)
    made, dressed = 0, 0
    for row in lore.PEOPLE:
        p.solids.append((row[5][0] * M, row[5][1] * M, 450.0))
    for name, kind, half, points in plan.PATHS:
        for k, (x, y, head) in enumerate(ar.along(points, 85.0, 40.0)):
            if any(math.hypot(x - sx, y - sy) < r for (sx, sy), r in SAFE) or plan.in_rift(x, y, 10.0) or plan.ROAD_SOUTH < x < plan.COURT_GATE[0] and abs(y) < 20:
                continue
            hard = min(len(PATROLS) - 1, max(0, int((x + 520.0) / 150.0)))
            pack(p, 'Patrol %s %d' % (name, k), x * M, y * M, rng.choice(PATROLS[max(0, hard - 1):hard + 1]), 0, 500)
            made += 1
            if k % 2 == 1:
                piece = rng.choice(sorted(ar.ROADSIDE))
                side = rng.choice((-1, 1))
                ox, oy = x - math.sin(head) * side * (half + 9.0), y + math.cos(head) * side * (half + 9.0)
                if plan.in_rift(ox, oy, 10.0) or plan.in_pool(ox, oy, 6.0) or plan.on_rock(ox, oy, 6.0) or plan.rim(ox, oy) > .88:
                    continue
                if any(math.hypot(ox * M - sx, oy * M - sy) < r + 900 for sx, sy, r in p.solids):
                    continue
                rows = [(mesh, fx * math.cos(head) - sy * math.sin(head), fx * math.sin(head) + sy * math.cos(head), yaw + math.degrees(head), scale, solid)
                        for mesh, fx, sy, yaw, scale, solid, _lit in ar.ROADSIDE[piece]]
                dress(p, 'Roadside %s %d' % (name, k), rows, 'Roadside', (ox, oy))
                p.solids.append((ox * M, oy * M, 600.0))
                dressed += 1
    p.life = {'patrols': made, 'roadside': dressed}


# ---------------------------------------------------------------- people

def person(p, row):
    key, speaker, mesh, voice, kind, (x, y), yaw = row[:7]
    show, hide, greeting, topics, give, quest, reward = row[7:]
    pages = lore.conversation_pages(row)
    starts, first = [], len(greeting)
    for _, answer in topics:
        starts.append(first)
        first += len(answer)
    px, py = cm(x, y)
    npc = p.spawn('BP_NPC', 'Person ' + key, (px, py, p.g.at(px, py)), None, 'People', Speaker=speaker, Key=key,
                  Pages='|'.join(wrap(page) for page in pages), Asks='|'.join(label for label, _ in topics), Starts='|'.join(str(s) for s in starts),
                  Greet=len(greeting), Show=show, Hide=hide, Give=give, Quest=quest, RewardDivinity=float(reward.get('divinity', 0.0)),
                  RewardHeal=bool(reward.get('heal', False)), Note=reward.get('note', ''), Face=kind == 'firstone', Bob=0.0)
    npc.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
    body, shape, view = component(npc, 'Body'), component(npc, 'Shape'), component(npc, 'Look')
    for name in ('Lower', 'Upper', 'Head'):
        part = component(npc, name)
        if part:
            part.set_static_mesh(None)
    if view:
        view.set_child_actor_class(None)
    if body:
        body.set_skinned_asset_and_update(None, True)
    figure = mesh_asset(mesh) or mesh_asset('SM_AP_Serene1')
    if shape:
        shape.set_static_mesh(figure)
    p.people.append((key, figure.get_name() if figure else 'MISSING'))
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


# ---------------------------------------------------------------- passes

ATTACHED = ('Wend\'s Lens', 'The Shroud\'s Heart', 'The First Chart', 'Night Cache')


def scans(p):
    for category, title, body, (x, y, z), important in lore.ASTERIA_SCANS:
        if title in ATTACHED:
            continue
        p.scan(category, title, body, (x * M, y * M, z if z is not None or x <= INNER_X else INNER_FLOOR + 150), important)


def voices(p):
    for category, title, body in lore.asteria_entries() + [('Story',) + tuple(lore.ARRIVAL_LINE), ('Story',) + tuple(lore.WITHIN_LINE)]:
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
    for index, (message, at, scale) in enumerate(lore.ASTERIA_TUTORIALS):
        px, py = at[0] * M, at[1] * M
        z = at[2] if len(at) > 2 and at[2] is not None else p.floor(px, py) + 160
        p.spawn('BP_TutorialTrigger', 'Tutorial %02d' % (index + 1), (px, py, z), scale, 'Tutorial', Message=message)


def sound_scape(p):
    """The crater's night everywhere, the Shroud's hum by the Orrery (faded once the Averted is sat with: tags AsteriaScar,
    AsteriaHush), still water at the Moon Pools, the Night Within's hush (Tools/build_physis_asteria_audio.py, then
    asteria:audio; Hesper's and Arche's beds until then)."""
    placed = []

    def ambient(label, sounds, place_, radius, volume, tags=()):
        wave = next((asset(path, True) for path in sounds if asset(path, True) is not None), None)
        if wave is None:
            return
        actor = sub().spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(*place_))
        actor.set_actor_label('Scene Sound ' + label)
        actor.set_folder_path(FOLDER + '/Sound')
        comp = actor.get_component_by_class(unreal.AudioComponent)
        comp.set_editor_property('sound', wave)
        comp.set_editor_property('volume_multiplier', volume)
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
    ambient('Night', (ASTERIA + '/Audio/S_Amb_Asteria', '/Game/Arche/Audio/S_Amb_Arche'), (0, 0, 3000), 0, .45)
    ambient('Shroud', (ASTERIA + '/Audio/S_Amb_Shroud', '/Game/Arche/Audio/S_Amb_Lens'), (plan.TOWER[0] * M, plan.TOWER[1] * M, 9000), 18000, .8,
            ('AsteriaScar', 'AsteriaHush'))
    ambient('Moon Pools', (ASTERIA + '/Audio/S_Amb_Pools', '/Game/Arche/Audio/S_Amb_Cistern'), (plan.POOLS_AT[0] * M, plan.POOLS_AT[1] * M, 5000), 9000, .6)
    ambient('Night Within', (ASTERIA + '/Audio/S_Amb_Within', '/Game/Morrow/Audio/S_Amb_Morning'), (plan.STAIR_IN[0] * M, 0, INNER_FLOOR + 300), 22000, .7)
    return placed


def regrade_all():
    """Kathodos's meshes in L_Asteria wear their night twins (physis_asteria_tools.regrade)."""
    swapped = 0
    for actor in sub().get_all_level_actors():
        if str(actor.get_folder_path()).startswith(FOLDER):
            swapped += T.regrade(actor)
    return swapped


def arrival_off():
    for actor in sub().get_all_level_actors():
        if actor.get_class().get_name() == 'BP_Awakening_C':
            actor.set_editor_property('TestArrival', False)


def place(ground, save=True):
    base.MISSING.clear()
    base.open_level(LEVEL)
    removed = base.clear()
    p = Place(ground)
    gate(p)
    way(p)
    house(p)
    rift(p)
    market(p)
    pools(p)
    galleries(p)
    rock(p)
    road(p)
    orrery(p)
    hall(p)
    sealed(p)
    lamped = lamps(p)
    within(p)
    life(p)
    people(p)
    scans(p)
    voices(p)
    crowd(p)
    tutorials(p)
    rays = base.divinity_rays(p)
    story_rays = physis_story_rays.place(LEVEL)  # the main story's green rays (physis_story_rays.py)
    physis_quest_hints.place(LEVEL)  # hints at the quests' obstacles (physis_quest_hints.py)
    sounds = sound_scape(p)
    regraded = regrade_all()
    arrival_off()
    if save:
        base.save_level(LEVEL)
    return {'level': LEVEL, 'removed': removed, 'placed': p.count, 'enemies': p.enemies, 'rays': rays, 'sounds': sounds, 'people': p.people,
            'veiled': p.veiled, 'unset': p.unset, 'unvoiced': len(p.unvoiced), 'umbra': len(p.unisons), 'lamps': lamped, 'regraded': regraded,
            'unrigged': sorted(set(p.unrigged)), 'uncut': sorted(set(p.uncut)), 'missing_assets': sorted(base.MISSING)[:60],
            'missing_count': len(base.MISSING), 'life': getattr(p, 'life', None), 'marks': {name: [round(v) for v in spot] for name, spot in p.marks.items()}}


# ---------------------------------------------------------------- the Center's sanctum current

def portal():
    """The current to Asteria in the Center's sanctum, shown once the Unrisen has been sat with: a targeted spawn into
    L_CenterOfTheUniverse that replaces only its own earlier actors (labels 'Asteria Current...')."""
    base.open_level(CENTER_LEVEL)
    dirty = [pkg.get_name() for pkg in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError('unsaved changes in %s: save or discard them before asteria:portal' % ', '.join(dirty))
    actors = sub()
    removed = 0
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith('Asteria Current'):
            actors.destroy_actor(actor)
            removed += 1
    current = actors.spawn_actor_from_class(cls('BP_AsteriaCurrent'), unreal.Vector(*PORTAL))
    current.set_actor_label('Asteria Current')
    current.set_folder_path('Center/Asteria')
    props(current, Need=',unrisen,', Dest=1, Radius=180.0)
    back = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*RETURN))
    back.set_actor_label('Asteria Current Return')
    back.set_folder_path('Center/Asteria')
    back.set_editor_property('tags', ['AsteriaReturn'])
    arrival_off()
    base.save_level(CENTER_LEVEL)
    return {'level': CENTER_LEVEL, 'current': list(PORTAL), 'return': list(RETURN), 'removed': removed}
