"""Gameplay for level 14, Eschatia, the Far Terraces (GAME_ROADMAP.md "Level 14"; Tools/eschatia/README.md is the
contract). Still Points, the Serene's hamlet on the Sill, the Long Stair's four Rises (the Pale's Edge: Dissonance;
the Cleft and the bridge that stands only in the past: Trace Reading; the Cleft and the knot: Resonance Link; the
Watch's gate: Settle, then Light Step), the lifts beside them (once the Keystone is turned), the Watch (Serith's
stage: Sit With; the Closing Stone: Reweave), the Keystone Court and the Warder, the three Bounds (the Stack: Trace
Reading, Light Step, Resonance Link's flow; the Tarn: Reweave, Settle; the Hanging Bound: Resonance Link, Dissonance),
the Tally House and the mountain's echoes, the song bower, caches, sealed vaults, the Watch by terrace, lights,
Divinity Rays, tutorials and voices. Run through `eschatia:scenario` (place) and `eschatia:portal` (the Center's
sanctum current).

Eschatia teaches nothing new: every lock is an ability learned elsewhere, and every piece that plays it is another
level's Blueprint used as it is (BP_SettleBarrier, BP_LinkNode, BP_Trace, BP_Weave, BP_Unison, BP_AbilitySocket,
BP_Stilled, BP_Platform, BP_Switch, BP_Requirement).

Positions are plan metres (physis_eschatia_plan: x north, y east); Place's methods take centimetres. Everything placed
here is labelled 'Scene ...' in the outliner folder EschatiaScene (the level build owns the folder Eschatia). Tokens,
rooms and tags are listed in Tools/eschatia/README.md.

This module stands on the Threshold's scenario (its Place with traces, shells, lattices and stilled stages), loaded a
second time under another name, which stands on Asteria's, Arche's and the Grove's; Eschatia's folder, meshes, voices,
enemies and Still Point rule are put in their globals.
"""
import importlib.util
import json
import math
import pathlib
import random
import types

import unreal

import physis_story_rays

import physis_eschatia_lore as lore
import physis_eschatia_plan as plan
import physis_eschatia_tools as T
from physis_lore import image_name, voice_name

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
_spec = importlib.util.spec_from_file_location('physis_eschatia_threshold', ROOT / 'Content/Python/physis_threshold_scenario.py')
th = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(th)
ast, ar, base = th.ast, th.ar, th.base

ESCHATIA = '/Game/Eschatia'
MESHES = ESCHATIA + '/Meshes'
VOICES = ESCHATIA + '/Audio/Voice'
LEVEL = '/Game/Levels/L_Eschatia'
CENTER_LEVEL = '/Game/Levels/L_CenterOfTheUniverse'
FOLDER = 'EschatiaScene'
M = 100.0
VIOLET = (.62, .42, 1.0)         # the Watch's lamps: the Vigil's violet
PALE = (.86, .92, 1.0)           # the Pale: bone white
LAMP = (.62, .82, 1.0)           # the Serene's lamps: ice blue
HEARTH = (1.0, .78, .52)         # the remnant's own fire, on the Watch
SILVER = (.80, .85, .95)
GOLD = (1.0, .86, .58)           # Reweave's pearl gold
CHARGED_MATERIAL = ESCHATIA + '/Materials/M_ES_Charged'
# The Center: the temple's top tier, 16 m from the Heartbloom on bearing 292.5 (west-north-west); she comes back 11 m
# out on the same bearing.
TEMPLE = (76000.0, 0.0)
SANCTUM = 3400.0 + 600.0
_B = math.radians(292.5)
PORTAL = (TEMPLE[0] + math.cos(_B) * 1600.0, TEMPLE[1] + math.sin(_B) * 1600.0, SANCTUM + 35.0)
RETURN = (TEMPLE[0] + math.cos(_B) * 1100.0, TEMPLE[1] + math.sin(_B) * 1100.0, SANCTUM + 120.0)
LOOKS = {}
# Who walks about, and how far from where they stand (cm): BP_NPC's own Roam.
ROAM = {'AeonWaitE': 220.0, 'AeonAfterE': 220.0, 'VaelunRecord': 200.0, 'VaelunAfter': 200.0, 'IoneSung': 240.0, 'SerithAfter': 200.0}
OWN = ('SM_ZT_', 'SM_ZN_', 'SM_ZP_', 'SM_ZE_', 'SM_ZV_')
WOVEN = ('SM_AW_Bridge', 'SM_AW_Closestone')

_threshold_mesh = th.mesh_asset


def mesh_asset(name):
    """A mesh by its name alone: Eschatia's own, Ardent's (SM_D*), or another level's through the Threshold's lookup."""
    if name.startswith('/'):
        return base.asset(name)
    if name.startswith(OWN) or name in WOVEN:
        return base.asset(MESHES + '/' + name)
    if name.startswith('SM_F'):
        return base.asset('/Game/Fallow/Meshes/' + name)
    if name.startswith('SM_K'):
        return base.asset('/Game/Aithra/Meshes/' + name)
    return _threshold_mesh(name)


base.FOLDER, base.LEVEL, base.VOICES, base.STILL_UNTIL, base.mesh_asset = FOLDER, LEVEL, VOICES, ',pale,', mesh_asset
ar.mesh_asset = ast.mesh_asset = th.mesh_asset = mesh_asset
ar.lore = types.SimpleNamespace(ARCHE_ENEMIES=lore.ESCHATIA_ENEMIES, MESSAGES=lore.MESSAGES)
ar.ANIMALS = {}            # every enemy here is AL: a tool
ast.UMBRA_MATERIAL = CHARGED_MATERIAL
ast.VIOLET = PALE
th.lore = lore             # Place.still reads lore.stilled_text only without pages
cm, turned, component, props, wrap, asset, cls, sub = base.cm, base.turned, base.component, base.props, base.wrap, base.asset, base.cls, base.sub
polar, heading = plan.polar, plan.heading


def spanned(mesh, metres, axis='y'):
    """The scale that makes a mesh `metres` long along one of its axes."""
    found = mesh_asset(mesh)
    if found is None:
        return 1.0
    box = found.get_bounding_box()
    size = {'x': box.max.x - box.min.x, 'y': box.max.y - box.min.y, 'z': box.max.z - box.min.z}[axis]
    return metres * M / max(size, 1.0)


class Place(th.Place):
    def __init__(self, ground):
        super().__init__(ground)
        self.weaves = []

    def floor(self, x, y):
        return self.g.at(x, y)

    def ok(self, x, y, clear, still):
        mx, my = x / M, y / M
        if plan.rim(mx, my) > .9 or plan.in_tarn(mx, my, 4.0) or plan.in_ring(mx, my, 3.0) or plan.near_cliff(mx, my, 4.0) \
                or plan.on_ramp(mx, my, 4.0) is not None or any(plan.in_bay(k, mx, my) for k in range(4)):
            return False
        if any(math.hypot(x - sx, y - sy) < r + clear for sx, sy, r in self.solids):
            return False
        return not (still and any(math.hypot(x - sx, y - sy) < still for sx, sy in self.stills))

    def barricade(self, label, x, y, yaw, give='', z=None, folder='Barricades', wide=1.0):
        """BP_SettleBarrier as one of the Watch's ward-walls (Aithra's SM_KN_Barricade, 8 m along its local y), sunk
        40 cm into the ground, or standing on a surface whose top is z."""
        floor = self.g.at(x, y) - 40 if z is None else z
        actor = self.spawn('BP_SettleBarrier', 'Barricade ' + label, (x, y, floor), None, folder, Give=give)
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = self.reskin(actor, 'SM_KN_Barricade')
        if part:
            part.set_collision_profile_name('BlockAll')
        if wide != 1.0:
            actor.set_actor_scale3d(unreal.Vector(1.0, wide, 1.0))
        return actor

    def weave(self, label, mesh, place, yaw=0.0, give='', done='', hold=0.0, need=',reweave,', mark=(0.0, 0.0, 200.0), range_m=45.0, drift=600.0,
              folder='Weaves'):
        """BP_Weave (Kathodos's) with Eschatia's own block-cut mesh (SM_AW_<Name> in /Game/Eschatia/Meshes)."""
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

    def pale_shell(self, label, x, y, z, radius_m, give, done, folder, hold=3.0):
        """BP_Unison as the Pale standing round (x, y): a shell `radius_m` in radius (Hesper's SM_SN_Shell, scaled)."""
        return self.shell(label, x, y, z, give, done, hold, spanned('SM_SN_Shell', 2.0 * radius_m), folder=folder)

    def wide_lattice(self, label, place, yaw, give, metres, folder, tall=1.0):
        """The Watch's lattice across a way `metres` wide (Light Step opens it for good)."""
        k = spanned('SM_CN_Lattice', metres)
        return self.lattice(label, place, yaw, give, max(700.0, metres * 60.0), lore.MESSAGES['lattice'], (1.0, k, max(1.0, tall)), folder)


def pack(p, label, x, y, levels, room=0, spread=700.0, z=None):
    return base.pack(p, label, x, y, levels, room, spread, z)


def cache(p, n, title, x, y, z=None):
    token = ',es_cache%d,' % n
    z = p.floor(x, y) if z is None else z
    p.mesh('Watch Cache Stand %d' % n, 'SM_AN_Pedestal', (x, y, z - 3), 20.0 * n, 1.0, 'Items', solid=70)
    p.relic('Watch Cache %d' % n, (x + 130.0, y, z + 110), token, lore.MESSAGES['cache'], divinity=40.0, mesh='SM_AN_Cache', scale=1.2)
    p.light('Cache Glow %d' % n, (x + 130.0, y, z + 160), (.55, .85, 1.0), 1300, 500, 'Items')
    p.site(title, x, y, 2, token)


def dress(p, label, rows, folder, origin=(0.0, 0.0)):
    for k, (mesh, x, y, yaw, scale, solid) in enumerate(rows):
        px, py = cm(origin[0] + x, origin[1] + y)
        p.mesh('%s %d' % (label, k), mesh, (px, py, p.g.at(px, py) - 3), yaw, scale, folder, solid=solid)


def scar(p, label, x, y, colour=VIOLET, z=None, folder='Watch Lights', intensity=2400, radius=1400):
    """One of the Watch's lamps (violet) or of the Pale's lights (bone white): out once the Pale is drawn in."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 380), colour, intensity, radius, folder, ('EschatiaScar',))


def lamp(p, label, x, y, z=None, folder='Lamps', intensity=1800, radius=1200, colour=LAMP):
    """One of the Serene's lamps (ice blue), or the remnant's fire: it stays."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 260), colour, intensity, radius, folder)


def stand_at(p, x, y, z=None):
    return (x, y, (p.floor(x, y) if z is None else z) + 96.0)


def ramp_z(k, x):
    """The Long Stair's floor at plan x on Rise k, cm."""
    return plan.ramp_profile(k, x) * M


def bound(p, label, x, y, z, yaw, folder):
    """One of the Pale's Bounds (SM_ZN_Bound) and its light (out once the Pale is drawn in)."""
    p.mesh(label + ' Bound', 'SM_ZN_Bound', (x, y, z), yaw, 1.0, folder)
    scar(p, label + ' Bound Light', x, y, PALE, z=z + 300.0, intensity=5000, radius=1800, folder=folder)


# ---------------------------------------------------------------- the Sill

def landing(p):
    gx, gy = cm(*plan.LANDING)
    floor = p.g.at(gx, gy)
    p.spawn('BP_EschatiaCurrent', 'Current Home', (gx, gy, floor + 25), None, 'Landing', Need='', Dest=2, Radius=180.0)
    p.solids.append((gx, gy, 500))
    p.light('Current Glow', (gx, gy, floor + 600), (1.0, .8, .45), 6000, 2400, 'Landing')
    x, y = cm(*plan.LANDING_STILL)
    p.check('The Landing', x, y, lore.QUEST_ARRIVE, 800.0)
    p.marks['Arrival'] = p.at(x, y, 120)
    p.marker('Arrival', p.marks['Arrival'], 'EschatiaArrival', 'Landing')
    dress(p, 'Landing', (('SM_AN_Bench', -14.0, 12.0, 20.0, 1.0, 100), ('SM_AN_Lantern', -8.0, -16.0, 0.0, 1.0, 30), ('SM_AN_Lantern', 16.0, 12.0, 0.0, 1.0, 30),
                         ('SM_AN_Urn', -12.0, -9.0, 0.0, 1.0, 40), ('SM_AN_Obelisk', 20.0, -14.0, 30.0, 1.0, 120)), 'Landing', plan.LANDING)
    for k, (dx, dy) in enumerate(((-8.0, -16.0), (16.0, 12.0))):
        lamp(p, 'Landing Lamp %d' % k, *cm(plan.LANDING[0] + dx, plan.LANDING[1] + dy))
    cache(p, 1, 'Landing Cache', *cm(-476.0, 14.0))


def sill(p):
    """The Sill: the Serene's hamlet outside the Pale (Aeon and Vaelun wait here), Ione's terrace garden."""
    p.check('The Sill', *cm(*plan.SILL_STILL), 'The Sill. Aeon is at the Serene\'s houses.')
    dress(p, 'Sill', (('SM_AN_House0', -6.0, -22.0, 60.0, 1.0, 700), ('SM_AN_House1', 16.0, -18.0, 110.0, 1.0, 700), ('SM_AN_House0', 22.0, 8.0, 200.0, 1.0, 700),
                      ('SM_AN_Basin', 4.0, 0.0, 0.0, 1.0, 260), ('SM_AN_Bench', -4.0, 8.0, 0.0, 1.0, 100), ('SM_AN_Bench', 10.0, 10.0, 180.0, 1.0, 100),
                      ('SM_AN_Lantern', -10.0, 2.0, 0.0, 1.0, 30), ('SM_AN_Lantern', 12.0, -6.0, 0.0, 1.0, 30), ('SM_AN_Urn', 0.0, -8.0, 0.0, 1.0, 40),
                      ('SM_AN_Urn', 8.0, 14.0, 0.0, 1.0, 40)), 'Sill', plan.SILL)
    fx, fy = cm(plan.SILL[0] + 4.0, plan.SILL[1])
    p.mesh('Sill Basin Water', 'SM_KT_Disc', (fx, fy, p.g.at(fx, fy) + 45.0), 0.0, (2.0, 2.0, 1.0), 'Sill', collide=False, shadow=False)
    for k, (dx, dy) in enumerate(((-10.0, 2.0), (12.0, -6.0), (2.0, 12.0))):
        lamp(p, 'Sill Lamp %d' % k, *cm(plan.SILL[0] + dx, plan.SILL[1] + dy))
    dress(p, 'Garden', (('SM_AN_Bench', -6.0, -8.0, 40.0, 1.0, 100), ('SM_AN_Lantern', 6.0, -10.0, 0.0, 1.0, 30), ('SM_AN_Urn', -8.0, 6.0, 0.0, 1.0, 40),
                        ('SM_AN_Basin', 10.0, 8.0, 0.0, .7, 180)), 'Sill', plan.GARDEN)
    lamp(p, 'Garden Lamp', *cm(plan.GARDEN[0] + 6.0, plan.GARDEN[1] - 10.0))
    for row in lore.PEOPLE:
        if row[5][0] < plan.RISE_X[0]:
            p.solids.append((row[5][0] * M, row[5][1] * M, 250))
    cache(p, 2, 'Garden Cache', *cm(plan.GARDEN[0] - 26.0, plan.GARDEN[1] + 20.0))


# ---------------------------------------------------------------- the Long Stair

def lift(p, k):
    """The lift beside Rise k: BP_Platform in its bay, from the lower terrace to the upper (once the Keystone is turned);
    a slab of Arche's causeway bridges the last step onto the upper terrace."""
    lx, ly = cm(*plan.lift_spot(k))
    low, high = plan.TERRACE_Z[k] * M, plan.TERRACE_Z[k + 1] * M
    half = (high - low) / 2.0
    # the car is one of the Vigil's hung stones (flat top 3 m in radius, pivot at the top: Aithra's caged lift opens on
    # one side only, and here she steps on from the south and off to the north)
    car = p.spawn('BP_Platform', 'Lift %d' % (k + 1), (lx, ly, low + half), None, 'Lifts', AmpX=0.0, AmpY=0.0, AmpZ=half, Period=22.0, Need=',es_key,')
    p.reskin(car, 'SM_ZN_StepStone')
    back = plan.bay_back(k) * M
    p.mesh('Lift Head %d' % (k + 1), 'SM_AN_Causeway', (back + 230.0, ly, high), 0.0, 1.0, 'Lifts')
    scar(p, 'Lift Lamp %d' % (k + 1), lx - 500.0, ly, PALE, z=low, intensity=900, radius=700, folder='Lifts')
    p.marks['Lift %d foot' % (k + 1)] = (lx - 600.0, ly, low + 96.0)
    p.marks['Lift %d car' % (k + 1)] = (lx, ly, low + 110.0)
    p.marks['Lift %d head' % (k + 1)] = (back + 500.0, ly, high + 96.0)


def rise_marks(p, k):
    X, Y = plan.RISE_X[k], plan.RAMP_Y[k]
    n = k + 1
    p.marks['Rise %d foot' % n] = ((X - plan.RAMP_FOOT - 4.0) * M, Y * M, plan.TERRACE_Z[k] * M + 96.0)
    p.marks['Rise %d shelf' % n] = ((X - 15.5) * M, Y * M, ramp_z(k, X - 15.5) + 96.0)
    p.marks['Rise %d mouth' % n] = ((X + 2.5) * M, Y * M, ramp_z(k, X + 2.5) + 96.0)
    p.marks['Rise %d head' % n] = ((X + plan.RAMP_TOP + 5.0) * M, Y * M, plan.TERRACE_Z[k + 1] * M + 96.0)
    for side in (-1.0, 1.0):          # a lantern either side of the ramp's foot and of its head
        for where, x in (('Foot', X - plan.RAMP_FOOT - 2.0), ('Head', X + plan.RAMP_TOP + 2.0)):
            px, py = cm(x, Y + side * 7.0)
            p.mesh('Rise %d %s Lantern %s' % (n, where, 'E' if side > 0 else 'W'), 'SM_AN_Lantern', (px, py, p.g.at(px, py) - 5), 0.0, 1.0, 'Rises', solid=30)
    scar(p, 'Rise %d Lamp' % n, *cm(X + plan.RAMP_TOP + 2.0, Y + 7.0), colour=PALE, intensity=1400, radius=1000, folder='Rises')
    # The cutting's sides are faced with Arche's battered wall panels (12 m long, 9 m tall, their faces inward), their
    # tops a low kerb on the upper terrace; where the Shelf stands whole (no Cleft) its sides are faced too.
    runs = [(X + 6.0 + 12.0 * i, plan.TERRACE_Z[k + 1] * M + 55.0) for i in range(3)]
    if k not in plan.CLEFT:
        runs += [(X - 10.0, (plan.TERRACE_Z[k] + plan.SHELF_UP) * M + 45.0), (X - 6.0, (plan.TERRACE_Z[k] + plan.SHELF_UP) * M + 45.0)]
    for i, (x, top) in enumerate(runs):
        for side, yaw in ((-1.0, 90.0), (1.0, -90.0)):
            p.mesh('Rise %d Wall %d%s' % (n, i, 'E' if side > 0 else 'W'), 'SM_AN_Wall', (x * M, (Y + side * (plan.RAMP_HALF + .95)) * M, top - 900.0), yaw, 1.0, 'Rises')


def rise1(p):
    """Rise 1: the Pale's Edge across the cutting (Dissonance: ,es_edge,). The map's barrier."""
    X, Y = plan.RISE_X[0], plan.RAMP_Y[0]
    rise_marks(p, 0)
    x = X + 6.0
    p.pale_shell('The Pale\'s Edge', x * M, Y * M, ramp_z(0, x) - 10.0, 7.0, ',es_edge,', lore.MESSAGES['edge'], 'Rises')
    scar(p, 'Edge Glow', x * M, Y * M, PALE, z=ramp_z(0, x), intensity=6000, radius=2200, folder='Rises')
    p.marks['Edge'] = ((x - 9.5) * M, Y * M, ramp_z(0, x - 9.5) + 96.0)
    p.check('The Orchard Terrace', *cm(*plan.T1_STILL), 'The Orchard Terrace. The Long Stair goes on up.')
    hx, hy = cm(X + 78.0, Y - 34.0)
    pack(p, 'First Rise Watch', hx, hy, (1, 1, 2, 3), 1401, 700)
    p.encounter('First Rise Watch', hx, hy, 1401, ',es_g1,', 'The Watch at the head of the First Rise is down.')
    scar(p, 'First Rise Watch Light', hx, hy)


def rise2(p):
    """Rise 2: the Cleft in the Shelf; the bridge stands only in the past (Trace Reading: ,es_walk,)."""
    X, Y = plan.RISE_X[1], plan.RAMP_Y[1]
    rise_marks(p, 1)
    deck = (plan.TERRACE_Z[1] + plan.SHELF_UP) * M
    p.trace('Rise 2 Bridge', 'SM_ZN_Bridge', ((X - 8.0) * M, Y * M, deck), 0.0, give=',es_walk,', done=wrap(lore.MESSAGES['walk']), range_m=40.0, folder='Rises')
    p.light('Rise 2 Bridge Light', ((X - 8.0) * M, Y * M, deck + 380.0), SILVER, 1100, 900, 'Rises')
    p.marks['Rise 2 bridge'] = ((X - 8.0) * M, Y * M, deck + 96.0)
    p.marks['Rise 2 cleft'] = ((X - 8.0) * M, Y * M, plan.TERRACE_Z[1] * M + 96.0)
    p.check('The Tarn Terrace', *cm(*plan.T2_STILL), 'The Tarn Terrace. The Long Stair goes on up.')
    hx, hy = cm(X + 70.0, Y + 40.0)
    pack(p, 'Second Rise Watch', hx, hy, (2, 3, 1, 4), 1411, 700)
    p.encounter('Second Rise Watch', hx, hy, 1411, ',es_g2,', 'The Watch at the head of the Second Rise is down.')
    scar(p, 'Second Rise Watch Light', hx, hy)


def rise3(p):
    """Rise 3: the Cleft in the Shelf; a knot over the cutting's mouth and one back over the Shelf (Resonance Link)."""
    X, Y = plan.RISE_X[2], plan.RAMP_Y[2]
    rise_marks(p, 2)
    shelf = (plan.TERRACE_Z[2] + plan.SHELF_UP) * M
    far = p.anchor('Rise 3 Knot', (X + 3.0) * M, Y * M, ramp_z(2, X + 3.0), range_m=26.0, lift=380.0, folder='Rises')
    near = p.anchor('Rise 3 Knot Back', (X - 18.0) * M, Y * M, shelf, range_m=26.0, lift=380.0, folder='Rises')
    p.chain('Rise 3', ((X - 15.5) * M, Y * M, shelf + 96.0), [far])
    p.chain('Rise 3 back', ((X + 5.0) * M, Y * M, ramp_z(2, X + 5.0) + 96.0), [near])
    p.light('Rise 3 Knot Light', ((X + 3.0) * M, Y * M, ramp_z(2, X + 3.0) + 500.0), (.45, 1.0, .6), 900, 800, 'Rises')
    p.marks['Rise 3 cleft'] = ((X - 8.0) * M, Y * M, plan.TERRACE_Z[2] * M + 96.0)
    p.check('The High Terrace', *cm(*plan.T3_STILL), 'The High Terrace. The Watch is above.')
    hx, hy = cm(X + 74.0, Y - 44.0)
    pack(p, 'Third Rise Watch', hx, hy, (3, 4, 2, 5), 1421, 700)
    p.encounter('Third Rise Watch', hx, hy, 1421, ',es_g3,', 'The Watch at the head of the Third Rise is down.')
    scar(p, 'Third Rise Watch Light', hx, hy)


def rise4(p):
    """Rise 4, the Watch's gate: the ward-wall across the cutting (Settle: ,es_gbar,), then the lattice (Light Step:
    ,es_glat,). Its guard holds the ramp's foot."""
    X, Y = plan.RISE_X[3], plan.RAMP_Y[3]
    rise_marks(p, 3)
    bx = X + 8.0
    p.barricade('Watch Gate', bx * M, Y * M, 0.0, ',es_gbar,', z=ramp_z(3, bx - .5) - 30.0, folder='Rises', wide=1.2)
    lx = X + 19.0
    p.wide_lattice('Watch Gate Lattice', (lx * M, Y * M, ramp_z(3, lx - .5) - 20.0), 0.0, ',es_glat,', 10.5, 'Rises', tall=1.5)
    p.marks['Gate wall'] = ((bx - 3.5) * M, Y * M, ramp_z(3, bx - 3.5) + 96.0)
    p.marks['Gate between'] = ((bx + 4.0) * M, Y * M, ramp_z(3, bx + 4.0) + 96.0)
    p.marks['Gate lattice'] = ((lx - 2.6) * M, Y * M, ramp_z(3, lx - 2.6) + 96.0)
    scar(p, 'Watch Gate Glow', bx * M, Y * M, VIOLET, z=ramp_z(3, bx), intensity=4000, radius=1600, folder='Rises')
    gx, gy = cm(X - plan.RAMP_FOOT - 26.0, Y + 6.0)
    for k, (dx, dy, level) in enumerate(((0.0, -12.0, 5), (-8.0, 10.0, 4), (8.0, 4.0, 2), (-14.0, -4.0, 1))):
        p.enemy(level, 'Gate Watch %d' % k, gx + dx * M, gy + dy * M, 1431)
    p.encounter('Gate Watch', gx, gy, 1431, ',es_g4,', 'The Watch at the gate is down.')
    scar(p, 'Gate Watch Light', gx, gy)


# ---------------------------------------------------------------- the Watch

def watch(p):
    """The Watch: the remnant's court (their houses, their fire), Serith's seat (BP_Stilled: she asks; the last line
    gives ,es_asked,), and the Closing Stone (BP_Weave, Need ,es_drawn,: gives ,pale,)."""
    p.check('The Watch', *cm(*plan.WATCH_STILL), 'The Watch. Serith is at her seat.')
    floor = plan.WATCH_Z * M
    dress(p, 'Watch', (('SM_AN_House1', 6.0, -30.0, 80.0, 1.0, 700), ('SM_AN_House0', 26.0, -24.0, 130.0, 1.0, 700), ('SM_AN_House0', 4.0, 30.0, 280.0, 1.0, 700),
                       ('SM_AN_House1', 26.0, 26.0, 230.0, 1.0, 700), ('SM_AN_Bench', 10.0, -8.0, 30.0, 1.0, 100), ('SM_AN_Bench', 8.0, 12.0, 150.0, 1.0, 100),
                       ('SM_AN_Urn', -6.0, -14.0, 0.0, 1.0, 40), ('SM_AN_Urn', -4.0, 16.0, 0.0, 1.0, 40), ('SM_AN_Basin', 2.0, -2.0, 0.0, .8, 200),
                       ('SM_AN_Column', -16.0, -10.0, 0.0, 1.0, 80), ('SM_AN_Column', -16.0, 10.0, 0.0, 1.0, 80)), 'Watch', plan.WATCH)
    hx, hy = cm(plan.WATCH[0] + 2.0, plan.WATCH[1] - 2.0)
    lamp(p, 'Watch Fire', hx, hy, z=floor, intensity=5000, radius=2200, colour=HEARTH)
    for k, (dx, dy) in enumerate(((10.0, -24.0), (20.0, 20.0), (-10.0, 0.0))):
        lamp(p, 'Watch Lamp %d' % k, *cm(plan.WATCH[0] + dx, plan.WATCH[1] + dy), z=floor, colour=HEARTH, intensity=1400, radius=1000)
    voice, kind = lore.SPEAKERS['Serith'][1], lore.SPEAKERS['Serith'][2]
    row = (lore.STAGE_KEY, 'Serith', 'SM_ZP_Serith', lore.SERITH_SEAT, 180.0, voice, kind, '', '', '', ',es_asked,', ',es_t4,',
           lore.MESSAGES.get('stage_wait', 'Serith is not at her seat yet.'))
    stage = p.still(row, 'Watch', show=',es_t4,', hide=',es_asked,', pages=lore.stage_pages(), step=lore.STAGE_STEP, key=lore.STAGE_KEY, hold=4.0,
                    radius=340.0, z=floor, done='')
    try:
        stage.set_editor_property('Times', stage_times())
    except Exception:
        unreal.log_warning('BP_Stilled has no Times: Serith\'s stage keeps one step')
    sx, sy = cm(*lore.SERITH_SEAT)
    p.mesh('Serith\'s Seat', 'SM_AN_Bench', (sx + 90.0, sy, floor - 3), 90.0, 1.0, 'Watch', solid=0)
    p.marks['Seat'] = (sx - 200.0, sy + 40.0, floor + 96.0)
    kx, ky = cm(*plan.CLOSESTONE)
    yaw = plan.heading(plan.CLOSESTONE, plan.WATCH)
    p.weave('Closing Stone', 'SM_ZN_Closestone', (kx, ky, floor - 5.0), yaw, give=',pale,', done=lore.MESSAGES['pale'], need=',es_drawn,', mark=(0.0, 0.0, 380.0),
            range_m=40.0, drift=500.0, folder='Watch')
    p.light('Closing Stone Light', (kx, ky, floor + 500.0), GOLD, 1500, 1100, 'Watch')
    p.solids.append((kx, ky, 500))
    a = math.radians(yaw)
    p.marks['Closing Stone'] = (kx + math.cos(a) * 700.0, ky + math.sin(a) * 700.0, floor + 96.0)
    p.close = (kx, ky, floor)
    for row in lore.PEOPLE:
        if row[5][0] > plan.RISE_X[3] + plan.RAMP_TOP:
            p.solids.append((row[5][0] * M, row[5][1] * M, 250))
    cache(p, 5, 'Watch Cache', *cm(plan.WATCH[0] - 12.0, plan.WATCH[1] + 44.0), z=floor)


def stage_times():
    """BP_Stilled.Times for Serith's stage (Asteria's method): when each page starts, in seconds of sitting, and last
    when the stage ends. A voiced page lasts its recording and half a second more; a narration page its reading at
    three words a second and a second more; never less than STAGE_STEP."""
    import wave
    starts, t = [], 0.0
    for k, (who, line) in enumerate(lore.STAGE):
        starts.append(t)
        length = len(line.split()) / 3.0 + 1.0
        clip = ROOT / 'Art/Audio/Eschatia/Voice' / (voice_name(lore.person_key(lore.STAGE_KEY, k)) + '.wav')
        if who and clip.exists():
            with wave.open(str(clip)) as w:
                length = w.getnframes() / float(w.getframerate()) + 0.5
        t += max(lore.STAGE_STEP, length)
    starts.append(t)
    return '|'.join('%.2f' % v for v in starts)


def court(p):
    """The Keystone Court: its wall and gate (south), the veil in the gate (EschatiaVeil: gone once Serith has asked),
    the Warder (EschatiaWarder) and its guard (,warder,), the Keystone and its dial (Need ,warder,: ,es_key,), the
    Warder's Sigil."""
    kx, ky = cm(*plan.COURT)
    floor = plan.WATCH_Z * M
    p.mesh('Keystone Court Floor', 'SM_ZN_CourtFloor', (kx, ky, floor), 0.0, 1.0, 'Court')
    slots = 22
    for k in range(slots):
        bearing = k * 360.0 / slots
        if abs(((bearing - 180.0) + 180.0) % 360.0 - 180.0) < 12.0:
            continue        # the gate (south)
        b = math.radians(bearing)
        x, y = kx + math.cos(b) * plan.RING_R * M, ky + math.sin(b) * plan.RING_R * M
        p.mesh('Court Wall %02d' % k, 'SM_AN_Wall', (x, y, floor - 30), bearing + 180.0, 1.05, 'Court')
    gx, gy = cm(*plan.GATE)
    p.mesh('Court Gate', 'SM_ZN_Gate', (gx, gy, floor - 20), 0.0, 1.0, 'Court')
    p.mesh('Court Veil', 'SM_ZN_Veil', (gx, gy, floor - 5), 0.0, 1.0, 'Court', tags=('EschatiaVeil',))
    blocker = p.mesh('Court Veil Wall', '/Engine/BasicShapes/Cube', (gx, gy, floor + 320.0), 0.0, (.4, 6.2, 6.4), 'Court', shadow=False, tags=('EschatiaVeil',))
    if blocker is not None:
        blocker.set_actor_hidden_in_game(True)
    p.light('Veil Light', (gx - 200.0, gy, floor + 400.0), PALE, 5000, 1600, 'Court', ('EschatiaVeil',))
    p.marks['Court gate outside'] = (gx - 900.0, gy, floor + 96.0)
    p.marks['Court gate inside'] = (gx + 900.0, gy, floor + 96.0 + 15.0)
    sx, sy = cm(*plan.KEYSTONE)
    p.mesh('The Keystone', 'SM_ZN_Keystone', (sx, sy, floor + 10.0), 180.0, 1.0, 'Court')
    scar(p, 'Keystone Light', sx, sy, PALE, z=floor + 500.0, intensity=9000, radius=3000, folder='Court')
    dx, dy = sx - 520.0, sy
    p.switch('Keystone Dial', (dx, dy, floor + 15.0), 180.0, 'SM_ZN_Dial', True, None, 'Court', Need=',warder,', Give=',es_key,',
             Denied=lore.MESSAGES['dial_wait'], Done=lore.MESSAGES['key'], Reach=300.0)
    p.marks['Keystone dial'] = (dx - 220.0, dy, floor + 96.0 + 15.0)
    boss = p.enemy(7, 'The Warder', kx - 200.0, ky, 1471, floor + 15.0)
    if boss is not None:
        boss.set_editor_property('tags', list(boss.get_editor_property('tags')) + ['EschatiaWarder'])
    for k, (b, r, level) in enumerate(((70.0, 1900.0, 1), (290.0, 1900.0, 1), (180.0, 1700.0, 2))):
        a = math.radians(b)
        p.enemy(level, 'Court Watch %d' % k, kx + math.cos(a) * r, ky + math.sin(a) * r, 1471, floor + 15.0)
    p.encounter('The Warder', kx, ky, 1471, ',warder,', lore.MESSAGES['warder'], lore.QUEST_KEY, z=floor + 15.0)
    p.relic('The Warder\'s Sigil', (kx + 300.0, ky + 1300.0, floor + 130.0), ',aug_hp22,', lore.MESSAGES['sigil'], ',warder,', heal=True,
            mesh='SM_ZN_Sigil', scale=1.6)
    dress(p, 'Court', (('SM_AN_Obelisk', -8.0, -24.0, 90.0, 1.0, 120), ('SM_AN_Obelisk', -8.0, 24.0, 270.0, 1.0, 120), ('SM_AN_Lantern', -24.0, -10.0, 0.0, 1.0, 30),
                       ('SM_AN_Lantern', -24.0, 10.0, 0.0, 1.0, 30)), 'Court', plan.COURT)
    p.marks['Court'] = (kx - 2200.0, ky + 600.0, floor + 96.0 + 15.0)


# ---------------------------------------------------------------- the three Bounds

def bound_stack(p):
    """Bound 3, the Stack: the bridge from the Watch's rim stands only in the past (Trace Reading, Need ,es_key,:
    ,es_b3walk,); a lattice across the Stack's top (Light Step: ,es_b3lat,); the Bound's hold carried by Resonance Link
    from the Stack to the hanging stone and into the Ringstone on the rim (,es_bound3,)."""
    sx, sy = plan.STACK
    cx, cy = cm(sx, sy)
    top = plan.WATCH_Z * M
    p.mesh('The Stack', 'SM_ZN_Stack', (cx, cy, plan.TERRACE_Z[3] * M - 30.0), 0.0, 1.0, 'Stack')
    head = plan.stack_head()
    bx = (head - 7.0) * M
    p.trace('Stack Bridge', 'SM_ZN_Bridge', (bx, cy, top), 0.0, give=',es_b3walk,', done=wrap(lore.MESSAGES['b3walk']), need=',es_key,', range_m=40.0, folder='Stack')
    p.light('Stack Bridge Light', (bx, cy, top + 380.0), SILVER, 1100, 900, 'Stack')
    p.wide_lattice('Stack Lattice', (cx + 100.0, cy, top - 10.0), 0.0, ',es_b3lat,', 13.0, 'Stack', tall=1.3)
    bound(p, 'Stack', cx - 330.0, cy + 230.0, top, 30.0, 'Stack')      # east of the hold: clear of the line to the relay stone
    source = p.node('Stack Hold', (cx - 300.0, cy - 160.0, top + 230.0), 1, 'power', need=',es_b3lat,', reach_m=70.0, range_m=75.0, folder='Stack')
    rx, ry = cm(*plan.STACK_RELAY)
    rz = (plan.TERRACE_Z[3] + plan.RELAY_UP) * M
    p.mesh('Relay Stone', 'SM_ZN_StepStone', (rx, ry, rz), 40.0, 1.0, 'Stack')
    relay = p.node('Relay Stone Knot', (rx, ry, rz + 300.0), 3, 'power', reach_m=75.0, range_m=75.0, folder='Stack')
    wx, wy = cm(*plan.RINGSTONE)
    p.mesh('The Ringstone', 'SM_AN_Obelisk', (wx + 140.0, wy, top - 5.0), 0.0, 1.0, 'Stack', solid=120)
    socket = p.node('Ringstone Socket', (wx, wy, top + 300.0), 2, 'power', give=',es_bound3,', done=lore.MESSAGES['bound3'], range_m=75.0, folder='Stack')
    p.flow('Stack Hold', [source, relay, socket])
    p.marks['Stack head'] = ((head + 3.0) * M, cy, top + 96.0)
    p.marks['Stack bridge'] = (bx, cy, top + 96.0)
    p.marks['Stack near'] = (cx + 400.0, cy, top + 96.0)
    p.marks['Stack far'] = (cx - 200.0, cy - 320.0, top + 96.0)
    p.marks['Ringstone'] = (wx - 400.0, wy + 300.0, top + 96.0)
    gx, gy = cm(head + 22.0, sy - 16.0)
    for k, (dx, dy, level) in enumerate(((0.0, 0.0, 5), (8.0, -10.0, 3), (-4.0, -16.0, 1), (12.0, 6.0, 2))):
        p.enemy(level, 'Stack Watch %d' % k, gx + dx * M, gy + dy * M, 1461, top)
    p.encounter('Stack Watch', gx, gy, 1461, ',es_gb3,', 'The Watch on the rim by the Stack is down.', z=top)
    scar(p, 'Stack Watch Light', gx, gy, z=top)


def bound_tarn(p):
    """Bound 2, the Tarn: the walk from the east rim to the islet is unwoven (Reweave, Need ,es_key,: ,es_cause,); on
    the islet the Watch's ward-wall over the dial (Settle: ,es_b2wall,), the dial (,es_bound2,)."""
    sx, sy = plan.TARN
    deck = plan.TARN_Z * M
    cx, cy = cm(sx, sy)
    p.mesh('The Islet', 'SM_ZN_Islet', (cx, cy, (plan.TARN_Z - plan.TARN_DEPTH) * M - 10.0), 0.0, 1.0, 'Tarn')
    bx, by = cm(sx, sy + plan.ISLET_R + 8.0)
    p.weave('Tarn Walk', 'SM_ZN_Bridge', (bx, by, deck), 90.0, give=',es_cause,', done=lore.MESSAGES['cause'], need=',es_key,', mark=(0.0, 0.0, 250.0), range_m=45.0,
            drift=600.0, folder='Tarn')
    p.light('Tarn Walk Light', (bx, by, deck + 380.0), GOLD, 1100, 900, 'Tarn')
    bound(p, 'Tarn', cx - 150.0, cy - 100.0, deck, 30.0, 'Tarn')
    vx, vy = cx - 250.0, cy + 150.0
    p.barricade('Tarn Dial', vx, vy + 110.0, 90.0, ',es_b2wall,', z=deck - 10.0, folder='Tarn', wide=.45)
    p.switch('Tarn Dial', (vx, vy, deck), 90.0, 'SM_ZN_Dial', True, None, 'Tarn', Need=',es_b2wall,', Give=',es_bound2,',
             Denied=lore.MESSAGES['dial_wall'], Done=lore.MESSAGES['bound2'], Reach=300.0)
    p.marks['Tarn rim'] = (cx, cy + (plan.TARN_R + 3.0) * M, deck + 96.0)
    p.marks['Tarn walk'] = (bx, by, deck + 96.0)
    p.marks['Islet'] = (cx, cy + (plan.ISLET_R - 2.0) * M, deck + 96.0)
    p.marks['Tarn dial'] = (vx, vy + 260.0, deck + 96.0)
    p.marks['Tarn floor'] = (cx + 1200.0, cy, (plan.TARN_Z - plan.TARN_DEPTH) * M + 150.0)
    for k, (dx, dy, level) in enumerate(((10.0, 40.0, 2), (-6.0, 46.0, 3), (18.0, 52.0, 1), (0.0, 58.0, 5), (-14.0, 38.0, 4))):
        p.enemy(level, 'Tarn Watch %d' % k, (sx + dx) * M, (sy + dy) * M, 1451)
    p.encounter('Tarn Watch', *cm(sx + 4.0, sy + 46.0), 1451, ',es_gb2,', 'The Watch at the Tarn is down.')
    scar(p, 'Tarn Watch Light', *cm(sx + 4.0, sy + 46.0))


def bound_hanging(p):
    """Bound 1, the Hanging Bound: a knot over the stepping stone and one over the hanging stone (Resonance Link, Need
    ,es_key,), a knot on the ground to come down by; on the stone the Bound sealed in the Pale (Dissonance:
    ,es_b1field,), the dial inside it (,es_bound1,)."""
    ground = plan.TERRACE_Z[1] * M
    cx, cy = cm(*plan.HANG)
    top = ground + plan.HANG_UP * M
    p.mesh('The Hanging Stone', 'SM_ZN_Hanging', (cx, cy, top), 0.0, 1.0, 'Hanging')
    qx, qy = cm(*plan.STEP_STONE)
    mid = ground + plan.STEP_UP * M
    p.mesh('The Stepping Stone', 'SM_ZN_StepStone', (qx, qy, mid), 70.0, 1.0, 'Hanging')
    gx, gy = cm(*plan.HANG_STAND)
    k_ground = p.anchor('Hanging Knot Ground', gx, gy, range_m=27.0, lift=380.0, folder='Hanging')
    k_step = p.anchor('Hanging Knot Step', qx, qy, mid, need=',es_key,', range_m=27.0, lift=380.0, folder='Hanging')
    k_top = p.anchor('Hanging Knot Top', cx - 420.0, cy, top, need=',es_key,', range_m=27.0, lift=380.0, folder='Hanging')
    p.chain('Hanging', (gx - 300.0, gy, ground + 96.0), [k_step, k_top])
    p.chain('Hanging back', (cx - 300.0, cy, top + 96.0), [k_step, k_ground])
    rx, ry = cx + 150.0, cy - 50.0
    bound(p, 'Hanging', rx, ry, top, 30.0, 'Hanging')
    p.pale_shell('Hanging Bound Pale', rx, ry, top - 10.0, 3.3, ',es_b1field,', lore.MESSAGES['b1field'], 'Hanging')
    vx, vy = rx - 180.0, ry + 60.0
    p.switch('Hanging Dial', (vx, vy, top), 180.0, 'SM_ZN_Dial', True, None, 'Hanging', Need=',es_b1field,', Give=',es_bound1,',
             Denied=lore.MESSAGES['dial_field'], Done=lore.MESSAGES['bound1'], Reach=300.0)
    p.marks['Hanging stand'] = (gx - 300.0, gy, ground + 96.0)
    p.marks['Stepping stone'] = (qx, qy, mid + 96.0)
    p.marks['Hanging stone'] = (cx - 420.0, cy, top + 96.0)
    p.marks['Hanging dial'] = (vx - 120.0, vy - 200.0, top + 96.0)
    ex, ey = cm(plan.HANG_STAND[0] + 4.0, plan.HANG_STAND[1] - 30.0)
    for k, (dx, dy, level) in enumerate(((0.0, 0.0, 2), (10.0, -8.0, 1), (-6.0, -14.0, 3), (14.0, 4.0, 5))):
        p.enemy(level, 'Hanging Watch %d' % k, ex + dx * M, ey + dy * M, 1441)
    p.encounter('Hanging Watch', ex, ey, 1441, ',es_gb1,', 'The Watch under the Hanging Bound is down.')
    scar(p, 'Hanging Watch Light', ex, ey)


def bounds(p):
    rx, ry = cm(*plan.WATCH_STILL)
    p.require('The Bounds', (rx, ry, plan.WATCH_Z * M + 900.0), (',es_bound1,', ',es_bound2,', ',es_bound3,'), ',es_drawn,', lore.MESSAGES['drawn'])


# ---------------------------------------------------------------- the Tally House, the bower, the Old Steps

def tally(p):
    """The Tally House: the mountain's three echoes (Trace Reading: ,es_echo1-3,), the requirement of all three
    (,es_record,) that takes the door away, the Count inside (Health)."""
    bx, by = cm(*plan.TALLY)
    ground = p.g.at(bx, by)
    p.mesh('The Tally House', 'SM_ZN_Tally', (bx, by, ground - 20), -90.0, 1.0, 'Tally', solid=700)
    door = (bx, by - 500.0)
    p.mesh('Tally House Door', 'SM_ZN_TallyDoor', (door[0], door[1], ground - 10), -90.0, 1.0, 'Tally', tags=('EschatiaTally',))
    p.relic('The Count', (bx, by - 330.0, ground + 130.0), ',aug_hp21,', lore.MESSAGES['count'], ',es_record,', heal=True, mesh='SM_ZN_Count', scale=1.6)
    p.site('The Count of Eleven', bx, by, 0, ',aug_hp21,')
    p.light('Tally Light', (bx, by - 800.0, ground + 380.0), SILVER, 900, 700, 'Tally')
    p.marks['Tally door'] = (bx, by - 900.0, p.g.at(bx, by - 900.0) + 96.0)
    for key, mesh, (x, y), _z, yaw, text, token in lore.ECHOES:
        ex, ey = cm(x, y)
        p.trace('Echo ' + key, mesh, (ex, ey, p.g.at(ex, ey)), yaw, give=token, done=wrap(text), range_m=12.0, folder='Echoes')
        p.light('Echo Light ' + key, (ex, ey, p.g.at(ex, ey) + 400.0), SILVER, 900, 600, 'Echoes')
        p.marks['Echo ' + key] = stand_at(p, ex + 300.0, ey + 300.0)
    p.require('Vigil Record', (bx, by, ground + 900.0), (',es_echo1,', ',es_echo2,', ',es_echo3,'), ',es_record,', lore.MESSAGES['record'])
    cache(p, 3, 'Tally Cache', *cm(plan.TALLY[0] + 22.0, plan.TALLY[1] - 26.0))


def bower(p):
    """The song bower: its doorway (toward the path) latticed by the Watch (Light Step: ,es_bower,), the song bowl
    inside (Ione's request)."""
    kx, ky = cm(*plan.BOWER)
    kz = p.g.at(kx, ky)
    yaw = 90.0
    p.mesh('Song Bower', 'SM_ZN_Bower', (kx, ky, kz - 10), yaw, 1.0, 'Bower', solid=0)
    door = (kx, ky + 300.0)
    p.lattice('Bower Lattice', (door[0], door[1], kz + 20.0), yaw, ',es_bower,', 600.0, lore.MESSAGES['lattice'], (1.0, 1.0, 1.0), 'Bower')
    p.relic('The Song Bowl', (kx, ky, kz + 120.0), ',es_bowl,', lore.MESSAGES['bowl'], ',ione_e,', mesh='SM_ZN_Bowl', scale=1.6)
    p.solids.append((kx, ky, 500))
    p.marks['Bower door'] = stand_at(p, door[0], door[1] + 300.0)
    scar(p, 'Bower Lattice Light', door[0], door[1], intensity=1200, radius=800, folder='Bower')
    cache(p, 4, 'Bower Cache', *cm(plan.BOWER[0] + 24.0, plan.BOWER[1] - 18.0))


def old_steps(p):
    """The Old Steps: a Watch Siegeframe walks them (avoidable)."""
    bx, by = cm(*plan.OLD_STEPS)
    dress(p, 'Old Steps', (('SM_AN_Column', -10.0, -8.0, 0.0, 1.0, 80), ('SM_AN_Column', -10.0, 8.0, 0.0, 1.0, 80), ('SM_AN_Arch', 0.0, 0.0, 90.0, 1.0, 0),
                           ('SM_AN_Urn', 8.0, -6.0, 0.0, 1.0, 40)), 'Old Steps', plan.OLD_STEPS)
    p.enemy(6, 'Steps Siegeframe', bx + 1400.0, by + 1800.0, 1481)
    p.encounter('Steps Siegeframe', bx + 1400.0, by + 1800.0, 1481, ',es_siege,', 'The Siegeframe is still.')


def sealed(p):
    """Vaults for abilities learned elsewhere: Resonance Link (the Grove) and Dissonance (Hesper) both open already."""
    for n, ((x, y), ability) in enumerate(((plan.SEALED_LINK, ',resonance,'), (plan.SEALED_NOTE, ',dissonance,')), 1):
        px, py = cm(x, y)
        yaw = plan.heading((x, y), plan.SILL if n == 1 else plan.T2_STILL)
        door = p.spawn('BP_AbilitySocket', 'Sealed Vault %d' % n, (px, py, p.g.at(px, py) - 10), None, 'Sealed', Ability=ability, Give=',es_seal%d,' % n,
                       Radius=900.0, Hold=0.0, Solid=True, Message='The vault\'s seal opens.')
        door.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = p.reskin(door, 'SM_AN_VaultDoor')
        if part:
            part.set_collision_profile_name('BlockAll')
        for side in (-1.0, 1.0):
            off = turned(-120.0, side * 420.0, yaw)
            p.mesh('Sealed Column %d%s' % (n, 'E' if side > 0 else 'W'), 'SM_AN_Column', (px + off[0], py + off[1], p.g.at(px, py) - 10), yaw, 1.0, 'Sealed', solid=80)
        entry = lore.ESCHATIA_GATES[0]
        p.scan(entry[0], entry[1], entry[2], (px + turned(300.0, 0.0, yaw)[0], py + turned(300.0, 0.0, yaw)[1], None), True, 'Sealed')
        p.site('Sealed Vault %d' % n, px, py, 1, ',es_seal%d,' % n)
        front = turned(250.0, 0.0, yaw)
        p.relic('Sealed Vault %d Cache' % n, (px + front[0], py + front[1], p.g.at(px, py) + 110), ',es_sealgift%d,' % n,
                'The vault held the Watch\'s store. Divinity +80.', ',es_seal%d,' % n, divinity=80.0, mesh='SM_AN_Cache', scale=1.5)


# ---------------------------------------------------------------- the Watch between the set pieces

SAFE = ((plan.LANDING, 60.0), (plan.SILL, 90.0), (plan.GARDEN, 40.0), (plan.WATCH, 64.0), (plan.COURT, plan.RING_R + 6.0), (plan.BOWER, 30.0),
        (plan.TALLY, 34.0), (plan.CLOSESTONE, 30.0), (plan.SERITH_1, 26.0), (plan.SERITH_2, 26.0), (plan.SERITH_3, 26.0))
PATROLS = ((1, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5))


def life(p):
    """The Watch's patrols along the Long Stair and the walks, harder toward the summit; none on the Sill. Seeded."""
    rng = random.Random(14)
    made = 0
    for row in lore.PEOPLE:
        p.solids.append((row[5][0] * M, row[5][1] * M, 450.0))
    for name, kind, half, points in plan.PATHS:
        for k, (x, y, head) in enumerate(ar.along(points, 85.0, 45.0)):
            if x < plan.RISE_X[0] + plan.RAMP_TOP + 10.0 or any(math.hypot(x - sx, y - sy) < r for (sx, sy), r in SAFE) or plan.in_tarn(x, y, 10.0) \
                    or plan.on_ramp(x, y, 12.0) is not None or plan.near_cliff(x, y, 8.0):
                continue
            hard = min(len(PATROLS) - 1, max(0, plan.terrace_of(x, y) + 1))
            levels = rng.choice(PATROLS[max(0, hard - 1):hard + 1])
            pack(p, 'Patrol %s %d' % (name, k), x * M, y * M, levels, 0, 500)
            made += 1
    p.life = {'patrols': made}

# ---------------------------------------------------------------- people

def raised(x, y):
    """The top (cm) of what stands at plan (x, y) above the ground, or None: the hanging stone, the Stack, the islet."""
    if math.hypot(x - plan.HANG[0], y - plan.HANG[1]) < plan.HANG_R:
        return (plan.TERRACE_Z[1] + plan.HANG_UP) * M
    if math.hypot(x - plan.STACK[0], y - plan.STACK[1]) < plan.STACK_R:
        return plan.WATCH_Z * M
    if math.hypot(x - plan.TARN[0], y - plan.TARN[1]) < plan.ISLET_R:
        return plan.TARN_Z * M
    if plan.in_ring(x, y, -6.0):
        return plan.WATCH_Z * M + 15.0
    return None


def person(p, row):
    key, speaker, mesh, voice, kind, (x, y), yaw = row[:7]
    show, hide, greeting, topics, give, quest, reward = row[7:]
    pages = lore.conversation_pages(row)
    starts, first = [], len(greeting)
    for _, answer in topics:
        starts.append(first)
        first += len(answer)
    px, py = cm(x, y)
    z = p.g.at(px, py) if raised(x, y) is None else raised(x, y)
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
            if kind == 'radio':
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

ATTACHED = ('The Warder\'s Sigil', 'The Count of Eleven', 'The Song Bowl', 'Watch Cache')


def scans(p):
    for category, title, body, (x, y, z), important in lore.ESCHATIA_SCANS:
        if title in ATTACHED:
            continue
        p.scan(category, title, body, (x * M, y * M, z), important)


def voices(p):
    for category, title, body in lore.eschatia_entries() + [('Story',) + tuple(lore.ARRIVAL_LINE)]:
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
    for index, (message, (x, y), scale) in enumerate(lore.ESCHATIA_TUTORIALS):
        px, py = x * M, y * M
        z = p.floor(px, py) if raised(x, y) is None else raised(x, y)
        p.spawn('BP_TutorialTrigger', 'Tutorial %02d' % (index + 1), (px, py, z + 160), scale, 'Tutorial', Message=message)


def sound_scape(p):
    """The mountain's thin air everywhere, always; the Pale's tone at the Edge, the three Bounds and the Keystone (faded
    when the Pale is drawn in: tag EschatiaHush); the living night, silent until then (EschatiaClearSound: not
    auto-activated, the director fades it in)."""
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
    ambient('Air', (ESCHATIA + '/Audio/S_Amb_Eschatia',), (0, 0, 5000), 0, .5)
    for label, (x, y), radius, z in (('Edge', (plan.RISE_X[0], plan.RAMP_Y[0]), 8000, None), ('Hanging Bound', plan.HANG, 7000, (plan.TERRACE_Z[1] + plan.HANG_UP) * M),
                                     ('Tarn Bound', plan.TARN, 7000, plan.TARN_Z * M), ('Stack Bound', plan.STACK, 7000, plan.WATCH_Z * M),
                                     ('Keystone', plan.KEYSTONE, 10000, plan.WATCH_Z * M)):
        ambient(label, (ESCHATIA + '/Audio/S_Amb_Pale',), (x * M, y * M, (p.floor(x * M, y * M) if z is None else z) + 400.0), radius, .7,
                ('EschatiaScar', 'EschatiaHush'))
    ambient('Living', (ESCHATIA + '/Audio/S_Amb_Living',), (0, 0, 5000), 0, .6, ('EschatiaClearSound',), auto=False)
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
    landing(p)
    sill(p)
    for k in range(4):
        lift(p, k)
    rise1(p)
    rise2(p)
    rise3(p)
    rise4(p)
    watch(p)
    court(p)
    bound_stack(p)
    bound_tarn(p)
    bound_hanging(p)
    bounds(p)
    tally(p)
    bower(p)
    old_steps(p)
    sealed(p)
    life(p)
    people(p)
    scans(p)
    voices(p)
    tutorials(p)
    rays = base.divinity_rays(p)
    story_rays = physis_story_rays.place(LEVEL)  # the main story's green rays (physis_story_rays.py)
    sounds = sound_scape(p)
    raised = p.fit()
    arrival_off()
    if save:
        base.save_level(LEVEL)
    return {'level': LEVEL, 'removed': removed, 'placed': p.count, 'enemies': p.enemies, 'rays': rays, 'sounds': sounds, 'people': p.people,
            'traces': len(p.traces), 'weaves': p.weaves, 'unset': p.unset, 'unvoiced': p.unvoiced[:20], 'close': [round(v) for v in p.close],
            'unvoiced_count': len(p.unvoiced), 'wards': len(p.unisons), 'knots_raised': raised, 'missing_assets': sorted(base.MISSING)[:60],
            'missing_count': len(base.MISSING), 'life': getattr(p, 'life', None), 'marks': {name: [round(v) for v in spot] for name, spot in p.marks.items()}}


# ---------------------------------------------------------------- the Center's sanctum current

def portal():
    """The current to Eschatia in the Center's sanctum, shown once Fallow's Cipher is settled: a targeted spawn into
    L_CenterOfTheUniverse that replaces only its own earlier actors (labels 'Eschatia Current...')."""
    base.open_level(CENTER_LEVEL)
    dirty = [pkg.get_name() for pkg in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError('unsaved changes in %s: save or discard them before eschatia:portal' % ', '.join(dirty))
    actors = sub()
    removed = 0
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith('Eschatia Current'):
            actors.destroy_actor(actor)
            removed += 1
    current = actors.spawn_actor_from_class(cls('BP_EschatiaCurrent'), unreal.Vector(*PORTAL))
    current.set_actor_label('Eschatia Current')
    current.set_folder_path('Center/Eschatia')
    props(current, Need=',cipher,', Dest=1, Radius=180.0)
    back = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*RETURN))
    back.set_actor_label('Eschatia Current Return')
    back.set_folder_path('Center/Eschatia')
    back.set_editor_property('tags', ['EschatiaReturn'])
    arrival_off()
    base.save_level(CENTER_LEVEL)
    return {'level': CENTER_LEVEL, 'current': [round(v) for v in PORTAL], 'return': [round(v) for v in RETURN], 'removed': removed}
