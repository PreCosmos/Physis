"""Gameplay for level 12, Aithra, the City Under the Storm (GAME_ROADMAP.md "Level 12"). Still Points, the people and
Sarel's voice-stones, the Spate (the old bridge standing only in the past), the three Anchors (the Cistern's: the walk's
last span rewoven, the Storm Ward's lattice and Light Step, the tine; the Theatre's: the Anchor's own charge and
Dissonance, the ward-wall and Settle, the tine; the Chime Court's: the cut ground line read by Trace Reading, the
charge carried by Resonance Link to the Earthing Basin), the Field of Rods, the Eye's gate, the Eye and the Thunderhead
in the Standing Bolt, the Spire's climb (Light Step, Resonance Link, Dissonance, Trace Reading, Settle), the Crown's
four vanes, the lift-stone, the Keeper's Room and the Mantle's keystone (Reweave), the Gnomon House and the sky's
echoes, the bell house, caches, sealed vaults, the Storm Ward by region, the lamps and the Ward's lights, Divinity
Rays, tutorials and voices. Run through `aithra:scenario` (place) and `aithra:portal` (the Center's sanctum current).

Aithra teaches nothing new: every lock in it is an ability learned elsewhere, and every piece that plays it is another
level's Blueprint, used as it is: BP_SettleBarrier and BP_LinkNode (the Grove's), BP_Trace (Halcyon's), BP_Weave
(Kathodos's, here with Aithra's own block-cut meshes, SM_AW_WalkSpan and SM_AW_Keystone), BP_Unison (Hesper's, worn
as an Anchor's charge, M_AI_Charged), BP_AbilitySocket (the Conclave's lattice), BP_Platform (the lift-stone),
BP_Hazard (the Bolt's hearth), BP_Switch (the tines), BP_Requirement. The city itself is Kathodos's meshes in their
wet twins (physis_aithra_tools.regrade).

Positions are plan metres (physis_aithra_plan: x north, y east); Place's methods take centimetres. Everything placed
here is labelled 'Scene ...' in the outliner folder AithraScene (the level build owns the folder Aithra).

Progress tokens (BP_Physis Flags):
  ,aithra, ,at_aithra,  arrived / saves load here     ,vaelun_a,  Vaelun met     ,ai_spate,  the old bridge first read
  ,ai_span, ,ai_clat, ,ai_anchor1,  the walk's span rewoven, the Cistern's lattice, its tine
  ,ai_tfield, ,ai_tbar, ,ai_anchor2,  the Theatre Anchor's charge, its ward-wall, its tine
  ,ai_line, ,ai_anchor3,  the ground line read, the Chime Anchor's charge gone to ground
  ,ai_gate,  all three: the veil fails     ,ai_eye,  the Thunderhead seen mending in the Bolt
  ,ai_slat, ,ai_sfield, ,ai_sbar,  the Spire's lattice, charge and ward-wall     ,ai_crown,  the four vanes stopped
  ,thunderhead,  the Thunderhead falls     ,ai_sarel,  Sarel has spoken     ,mantle,  the keystone rewoven: the Mantle opens
  ,aithra_done,  Vaelun's reward
  side requests ,neris_a, ,ai_echo1-3, ,ai_sky, ,tirren_a, ,ai_bell, ,ai_chime,;  caches ,ai_cache1-5,;  seals ,ai_seal1-2,
  augmentations ,aug_hp17, (the Gnomon) ,aug_hp18, (the Thunderhead's Core)
Encounter rooms 1201-1299. Tags for BP_AithraDirector: AithraScar (hidden once the Mantle opens: the Storm Ward's and
the charge's lights, the rods' sparks), AithraBloom (shown then: the sun's lights), AithraGate (the gate's veil, hidden
at ,ai_gate,), AithraBolt (the Bolt and its light, hidden at ,ai_crown,), AithraKeep (the Keeper's Room's door, hidden
at ,thunderhead,), AithraGnomon (the Gnomon House's door, hidden at ,ai_sky,), AithraThunderhead (the Thunderhead, which
the Bolt mends), AithraHush (the rain's and the Mantle's sound, faded at ,mantle,), AithraClearSound (faded in then).
Markers: TargetPoint tags AithraArrival (here) and AithraReturn (in the Center).

This module stands on the Threshold's scenario (its Place with traces, shells, lattices and stilled stages), loaded a
second time under another name, which stands on Asteria's, Arche's and the Grove's; Aithra's folder, meshes, voices,
enemies and Still Point rule are put in their globals. The storm drove Arche's animals out of the valley.
"""
import importlib.util
import json
import math
import pathlib
import random
import types

import unreal

import physis_story_rays

import physis_aithra_lore as lore
import physis_aithra_plan as plan
import physis_aithra_tools as T
from physis_lore import image_name, voice_name

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
_spec = importlib.util.spec_from_file_location('physis_aithra_threshold', ROOT / 'Content/Python/physis_threshold_scenario.py')
th = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(th)
ast, ar, base = th.ast, th.ar, th.base

AITHRA = '/Game/Aithra'
MESHES = AITHRA + '/Meshes'
VOICES = AITHRA + '/Audio/Voice'
LEVEL = '/Game/Levels/L_Aithra'
CENTER_LEVEL = '/Game/Levels/L_CenterOfTheUniverse'
FOLDER = 'AithraScene'
M = 100.0
WARD = (1.0, .16, .12)           # the Storm Ward's lights (AL): red
CHARGE = (.60, .45, 1.0)         # the Mantle's charge: violet
BOLT = (.80, .86, 1.0)
LAMP = (.55, .85, 1.0)           # the Serene's lamps: ice blue
SILVER = (.80, .85, .95)
SUNLIT = (1.0, .82, .55)
CHARGED_MATERIAL = AITHRA + '/Materials/M_AI_Charged'
ALLOY_LOOK = AITHRA + '/Materials/MI_AI_Alloy'
# The Center: the temple's top tier, 16 m from the Heartbloom on bearing 247.5 (west-south-west: between the
# south-west and the west currents); she comes back 11 m out on the same bearing.
TEMPLE = (76000.0, 0.0)
SANCTUM = 3400.0 + 600.0
_B = math.radians(247.5)
PORTAL = (TEMPLE[0] + math.cos(_B) * 1600.0, TEMPLE[1] + math.sin(_B) * 1600.0, SANCTUM + 35.0)
RETURN = (TEMPLE[0] + math.cos(_B) * 1100.0, TEMPLE[1] + math.sin(_B) * 1100.0, SANCTUM + 120.0)
LOOKS = {}                       # no MetaHumans at Aithra: its people are First Ones


_threshold_mesh = th.mesh_asset


def mesh_asset(name):
    """A mesh by its name alone: Aithra's own (SM_K[TNPE]_, its woven SM_AW_WalkSpan and SM_AW_Keystone), or another
    level's through the Threshold's lookup."""
    if name.startswith('/'):
        return base.asset(name)
    if name.startswith(('SM_KT_', 'SM_KN_', 'SM_KP_', 'SM_KE_')) or name in ('SM_AW_WalkSpan', 'SM_AW_Keystone'):
        return base.asset(MESHES + '/' + name)
    return _threshold_mesh(name)


base.FOLDER, base.LEVEL, base.VOICES, base.STILL_UNTIL, base.mesh_asset = FOLDER, LEVEL, VOICES, ',mantle,', mesh_asset
ar.mesh_asset = ast.mesh_asset = th.mesh_asset = mesh_asset
ar.lore = types.SimpleNamespace(ARCHE_ENEMIES=lore.AITHRA_ENEMIES, MESSAGES=lore.MESSAGES)
ar.ANIMALS = {}            # every enemy here is an AL: the storm drove the animals out
ast.UMBRA_MATERIAL = CHARGED_MATERIAL
ast.VIOLET = CHARGE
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
        if plan.rim(mx, my) > .9 or plan.in_spate(mx, my, 4.0) or plan.in_cistern(mx, my, 3.0) or plan.in_theatre(mx, my, 4.0) or plan.in_ring(mx, my, 3.0):
            return False
        if any(math.hypot(x - sx, y - sy) < r + clear for sx, sy, r in self.solids):
            return False
        return not (still and any(math.hypot(x - sx, y - sy) < still for sx, sy in self.stills))

    def barricade(self, label, x, y, yaw, give='', z=None, folder='Barricades'):
        """BP_SettleBarrier as one of the Storm Ward's ward-walls (SM_KN_Barricade, 8 m along its local y), sunk 40 cm
        into the ground, or standing on a gallery whose top is z."""
        floor = self.g.at(x, y) - 40 if z is None else z
        actor = self.spawn('BP_SettleBarrier', 'Barricade ' + label, (x, y, floor), None, folder, Give=give)
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = self.reskin(actor, 'SM_KN_Barricade')
        if part:
            part.set_collision_profile_name('BlockAll')
        return actor

    def weave(self, label, mesh, place, yaw=0.0, give='', done='', hold=0.0, need=',reweave,', mark=(0.0, 0.0, 200.0), range_m=45.0, drift=600.0,
              folder='Weaves'):
        """BP_Weave (Kathodos's) with Aithra's own block-cut mesh (SM_AW_<Name> in /Game/Aithra/Meshes): `mesh` standing
        at `place` (cm, its pivot) once rewoven; with hold > 0 it holds that long and comes apart again."""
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
        """One of Halcyon's flights (SM_HN_Flight) standing as the Spire's alloy stair: its pivot the middle of its run at
        its foot's height (cm)."""
        actor = self.mesh(label, 'SM_HN_Flight', place, yaw, 1.0, folder)
        look = asset(ALLOY_LOOK, True)
        part = actor.static_mesh_component if actor is not None else None
        if part is not None and look is not None:
            for slot in range(part.get_num_materials()):
                part.set_material(slot, look)
        return actor


def pack(p, label, x, y, levels, room=0, spread=700.0, z=None):
    """AL round a point (the Grove's pack: no animal shoals here)."""
    return base.pack(p, label, x, y, levels, room, spread, z)


def cache(p, n, title, x, y, z=None):
    token = ',ai_cache%d,' % n
    z = p.floor(x, y) if z is None else z
    p.mesh('Ward Cache Stand %d' % n, 'SM_AN_Pedestal', (x, y, z - 3), 0.0, .7, 'Items', solid=60)
    p.relic('Ward Cache %d' % n, (x + 120.0, y, z + 110), token, lore.MESSAGES['cache'], divinity=40.0, mesh='SM_AN_Cache', scale=1.2)
    p.light('Cache Glow %d' % n, (x + 120.0, y, z + 160), (.55, .85, 1.0), 1300, 500, 'Items')
    p.site(title, x, y, 2, token)


def dress(p, label, rows, folder, origin=(0.0, 0.0)):
    for k, (mesh, x, y, yaw, scale, solid) in enumerate(rows):
        px, py = cm(origin[0] + x, origin[1] + y)
        p.mesh('%s %d' % (label, k), mesh, (px, py, p.g.at(px, py) - 3), yaw, scale, folder, solid=solid)


def scar(p, label, x, y, colour=WARD, z=None, folder='Storm Ward', intensity=2400, radius=1400):
    """One of the Mantle's lights (the Storm Ward's red, the charge's violet): out once the Mantle opens."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 380), colour, intensity, radius, folder, ('AithraScar',))


def lamp(p, label, x, y, z=None, folder='Lamps', intensity=2600, radius=1500):
    """One of the Serene's lamps, lit at noon under the storm: ice blue, and it stays."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 330), LAMP, intensity, radius, folder)


def stand_at(p, x, y, z=None):
    return (x, y, (p.floor(x, y) if z is None else z) + 96.0)


def voice_stone(p, label, spot, yaw):
    """One of the Mantle's voice-stones (Kathodos's record stele): Sarel speaks through it."""
    x, y = cm(*spot)
    stone = p.mesh('Voice Stone ' + label, lore.STONE, (x, y, p.g.at(x, y) - 5), yaw, 1.0, 'Voice Stones', solid=60)
    p.light('Voice Stone Light ' + label, (x, y, p.g.at(x, y) + 430.0), CHARGE, 900, 500, 'Voice Stones')
    return stone


# ---------------------------------------------------------------- the south

def lee(p):
    gx, gy = cm(*plan.LEE)
    floor = p.g.at(gx, gy)
    hx, hy = gx + 1800.0, gy - 1400.0
    p.mesh('The Lee Hall', 'SM_AN_Hall', (hx, hy, p.g.at(hx, hy) - 20), 200.0, 1.0, 'Lee', solid=1200)
    p.spawn('BP_AithraCurrent', 'Current Home', (gx, gy, floor + 25), None, 'Lee', Need='', Dest=2, Radius=180.0)
    p.solids.append((gx, gy, 500))
    p.light('Current Glow', (gx, gy, floor + 600), (1.0, .8, .45), 6000, 2400, 'Lee')
    x, y = cm(*plan.LEE_STILL)
    p.check('The Lee', x, y, lore.QUEST_ARRIVE, 800.0)
    p.marks['Arrival'] = p.at(x, y, 120)
    p.marker('Arrival', p.marks['Arrival'], 'AithraArrival', 'Lee')
    dress(p, 'Lee', (('SM_AN_Obelisk', 18.0, 10.0, 200.0, 1.0, 60), ('SM_AN_Bench', -14.0, 12.0, 20.0, 1.0, 120), ('SM_AN_Urn', -12.0, 15.0, 0.0, 1.0, 60),
                     ('SM_AN_Lantern', 22.0, -10.0, 0.0, 1.0, 30), ('SM_AN_Lantern', -8.0, -16.0, 0.0, 1.0, 30)), 'Lee', plan.LEE)
    lamp(p, 'Lee Lamp 0', *cm(plan.LEE[0] + 22.0, plan.LEE[1] - 10.0))
    lamp(p, 'Lee Lamp 1', *cm(plan.LEE[0] - 8.0, plan.LEE[1] - 16.0))
    cache(p, 1, 'Lee Cache', *cm(-470.0, -16.0))


def rain_road(p):
    """The Storm Ward's first posts on the Rain Road, a fallen arch, the first of the lamps."""
    px, py = cm(-420.0, 14.0)
    p.mesh('Rain Road Arch', 'SM_AN_Arch', (px, py, p.g.at(px, py) - 30), 200.0, 1.0, 'Rain Road', solid=0)
    dress(p, 'Rain Road', (('SM_AN_Obelisk', -440.0, 30.0, 110.0, 1.0, 60), ('SM_AN_Bulwark', -398.0, 12.0, 80.0, 1.0, 200),
                           ('SM_AN_Bulwark', -366.0, -2.0, 250.0, 1.0, 200), ('SM_AN_ColumnBroken', -380.0, 24.0, 40.0, 1.0, 120)), 'Rain Road')
    scar(p, 'Rain Road Ward Light', *cm(-392.0, 6.0))


def town(p):
    """Lower Aithra: the square, the Hearth Hall, the bell and its house, the sky-readers' porch, the first voice-stone."""
    p.check('Lower Aithra', *cm(*plan.TOWN_STILL), 'Lower Aithra. Vaelun is at the Hearth Hall.')
    hx, hy = cm(*plan.HALL)
    p.mesh('Hearth Hall', 'SM_AN_Hall', (hx, hy, p.g.at(hx, hy) - 20), 90.0 - 52.0, 1.0, 'Town', solid=0)
    for k, (dx, dy) in enumerate(((-9.0, 0.0), (0.0, 0.0), (9.0, 0.0))):
        a = math.radians(90.0 - 52.0)
        lx, ly = hx + (dx * math.cos(a) - dy * math.sin(a)) * M, hy + (dx * math.sin(a) + dy * math.cos(a)) * M
        p.light('Hearth Hall Lamp %d' % k, (lx, ly, p.g.at(hx, hy) + 520.0), SUNLIT, 2200, 1500, 'Town')
    bx, by = cm(*plan.BELL_HOUSE)
    p.mesh('Storm Bell', 'SM_SN_Bell', (bx, by, p.g.at(bx, by) - 15), 30.0, 1.0, 'Town', solid=400)
    p.solids.append((bx, by, 400))
    # the bell house beside it: latticed by the Ward; the fair-weather chime inside (Tirren's request)
    kx, ky = bx + 700.0, by + 900.0
    kz = p.g.at(kx, ky)
    p.mesh('Bell House', 'SM_AN_House1', (kx, ky, kz - 20), 250.0, 1.0, 'Town', solid=0)
    door = (kx + math.cos(math.radians(250.0)) * 300.0, ky + math.sin(math.radians(250.0)) * 300.0)
    p.lattice('Bell House Lattice', (door[0], door[1], p.g.at(*door) + 30.0), 250.0, ',ai_bell,', 600.0, lore.MESSAGES['lattice'], (1.0, .5, .6), 'Town')
    p.relic('The Fair-Weather Chime', (kx, ky, kz + 130.0), ',ai_chime,', lore.MESSAGES['chime'], ',tirren_a,', mesh='SM_AN_Chime', scale=2.0)
    p.solids.append((kx, ky, 500))
    p.marks['Bell house door'] = stand_at(p, door[0] + math.cos(math.radians(250.0)) * 300.0, door[1] + math.sin(math.radians(250.0)) * 300.0)
    cx, cy = cm(*plan.PORCH)
    p.mesh('Sky-readers\' House', 'SM_AN_House0', (cx, cy, p.g.at(cx, cy) - 20), 70.0, 1.0, 'Porch', solid=500)
    dress(p, 'Porch', (('SM_AN_Bench', 6.0, -4.0, 10.0, 1.0, 100), ('SM_AN_Obelisk', 9.0, 1.0, 30.0, .7, 60), ('SM_AN_Urn', 4.0, -6.0, 0.0, 1.0, 40),
                       ('SM_AN_Lantern', 8.0, 7.0, 0.0, 1.0, 30)), 'Porch', plan.PORCH)
    lamp(p, 'Porch Lamp', *cm(plan.PORCH[0] + 8.0, plan.PORCH[1] + 7.0))
    voice_stone(p, 'Town', plan.STONE_TOWN, 0.0)
    dress(p, 'Square', (('SM_AN_Basin', 8.0, -14.0, 80.0, 1.0, 320), ('SM_AN_Bench', -6.0, 12.0, 0.0, 1.0, 100),
                        ('SM_AN_Bench', 12.0, 18.0, 180.0, 1.0, 100), ('SM_AN_Urn', -8.0, -10.0, 40.0, 1.0, 40), ('SM_AN_Lantern', 2.0, 8.0, 0.0, 1.0, 30),
                        ('SM_AN_Lantern', 14.0, -6.0, 0.0, 1.0, 30)), 'Town', plan.TOWN)
    px, py = cm(plan.TOWN[0] + 8.0, plan.TOWN[1] - 14.0)
    pool = p.mesh('Square Basin Water', 'SM_KT_Disc', (px, py, p.g.at(px, py) + 70.0), 0.0, (2.6, 2.6, 1.0), 'Town', collide=False, shadow=False)
    for k, (dx, dy) in enumerate(((2.0, 8.0), (14.0, -6.0), (-20.0, 2.0), (26.0, 12.0))):
        lamp(p, 'Town Lamp %d' % k, *cm(plan.TOWN[0] + dx, plan.TOWN[1] + dy))
    for row in lore.PEOPLE:
        if row[5][0] < -230.0:
            p.solids.append((row[5][0] * M, row[5][1] * M, 250))
    cache(p, 2, 'Town Cache', *cm(-336.0, 30.0))


# ---------------------------------------------------------------- the Spate

def spate(p):
    """The Spate: the Rain Road's bridge is gone, and stands only in the past (Trace Reading: it bears her while she
    reads; the barrier she remembers, never changed). The first reading gives ,ai_spate,. The steps climb the south
    wall in the east; the Storm Ward holds the north rim."""
    y = plan.BRIDGE_Y
    mx = plan.spate_x(y)
    zs, zn = p.g.at(*cm(mx - plan.SPATE_RIM - 1.0, y)), p.g.at(*cm(mx + plan.SPATE_RIM + 1.0, y))
    deck = (zs + zn) / 2.0
    px, py = cm(mx, y)
    p.trace('Old Bridge', 'SM_AN_Span', (px, py, deck), 0.0, give=',ai_spate,', done=wrap(lore.MESSAGES['spate']), range_m=45.0, folder='Spate')
    for k, side in enumerate((-1, 1)):
        ax, ay = cm(mx + side * (plan.SPATE_RIM + 3.0), y)
        p.mesh('Bridge Abutment %d' % k, 'SM_AN_Pedestal', (ax, ay - 420.0, p.g.at(ax, ay) - 20), 0.0, 1.4, 'Spate', solid=120)
        p.mesh('Bridge Abutment %d B' % k, 'SM_AN_Pedestal', (ax, ay + 420.0, p.g.at(ax, ay) - 20), 0.0, 1.4, 'Spate', solid=120)
        p.light('Bridge Light %d' % k, (ax, ay, p.g.at(ax, ay) + 420.0), SILVER, 1100, 900, 'Spate')
    p.marks['Spate south'] = stand_at(p, *cm(mx - plan.SPATE_RIM - 6.0, y))
    p.marks['Spate north'] = stand_at(p, *cm(mx + plan.SPATE_RIM + 6.0, y))
    p.marks['Spate bed'] = stand_at(p, *cm(mx, y + 14.0))
    for k, along in enumerate((-6.0, -40.0)):
        x, y2 = cm(plan.spate_x(plan.SPATE_RAMP_Y) - plan.SPATE_FLOOR + along, plan.SPATE_RAMP_Y + 5.0)
        p.light('Steps Light %d' % k, (x, y2, p.g.at(x, y2) + 400.0), LAMP, 1500, 1500, 'Spate')
    pack(p, 'Rim Ward', *cm(mx + plan.SPATE_RIM + 24.0, y + 20.0), (2, 1, 1, 3), 1201, 700)
    p.encounter('Rim Ward', *cm(mx + plan.SPATE_RIM + 24.0, y + 20.0), 1201, ',ai_rim,', 'The Storm Ward at the Spate is down.')
    scar(p, 'Rim Ward Light', *cm(mx + plan.SPATE_RIM + 20.0, y + 12.0))


def parting(p):
    mx_, my_ = cm(*plan.PARTING)
    p.check('The Parting', mx_, my_, lore.QUEST_ANCHORS)
    voice_stone(p, 'Parting', plan.STONE_PARTING, 180.0)
    dress(p, 'Parting', (('SM_AN_Obelisk', 12.0, -12.0, 140.0, 1.0, 60), ('SM_AN_Bench', 14.0, 9.0, 10.0, 1.0, 120), ('SM_AN_Arch', -18.0, -16.0, 45.0, 1.0, 0),
                         ('SM_AN_Lantern', 6.0, 6.0, 0.0, 1.0, 30)), 'Parting', plan.PARTING)
    lamp(p, 'Parting Lamp', *cm(plan.PARTING[0] + 6.0, plan.PARTING[1] + 6.0))
    cache(p, 3, 'Parting Cache', *cm(-60.0, 40.0))


# ---------------------------------------------------------------- the Anchors

def cistern_anchor(p):
    """The Cistern Anchor: the walk from the court's east steps out to the Cistern's rim, its last span unwoven (Reweave
    knits it for good: ,ai_span,), the island with the Anchor on it, the Storm Ward's lattice across the island's gap
    (Light Step: ,ai_clat,), the tine beyond the Anchor (,ai_anchor1,)."""
    p.check('Mirror Court', *cm(*plan.COURT_STILL), 'The Mirror Court. The first Anchor is on the island in the Cistern, at the end of the walk.')
    sx, sy = plan.CISTERN
    deck = plan.CISTERN_ISLAND_Z * M
    for k in range(6):
        cy = -106.0 - 12.0 * k
        px, py = cm(sx, cy)
        p.mesh('Walk %d' % k, 'SM_KN_Walk', (px, py, deck - plan.WALK_UP * M), 90.0, 1.0, 'Cistern')
        if k % 2 == 0:
            lamp(p, 'Walk Lamp %d' % k, px + 150.0, py, z=deck - 100.0, folder='Cistern', intensity=1500, radius=1000)
    gap = -172.0 - (sy + plan.ANCHOR_R)
    span_y = (-172.0 + sy + plan.ANCHOR_R) / 2.0
    tx, ty = cm(sx, span_y)
    p.weave('Walk Span', 'SM_KN_WalkSpan', (tx, ty, deck), 90.0, give=',ai_span,', done=lore.MESSAGES['span'], mark=(0.0, 0.0, 250.0), range_m=45.0,
            drift=600.0, folder='Cistern')
    p.marks['Walk end'] = (tx, ty + (abs(gap) / 2.0 + 4.0) * M, deck + 96.0)
    cx, cy = cm(sx, sy)
    p.mesh('Cistern Island', 'SM_KN_Island', (cx, cy, (plan.COURT_Z - plan.CISTERN_DEPTH) * M - 10.0), 0.0, 1.0, 'Cistern')
    p.mesh('Cistern Anchor', 'SM_KN_Anchor', (cx, cy - 50.0, deck), 0.0, .7, 'Cistern')
    bx, by = cm(sx, sy + plan.ANCHOR_R - 1.2)
    p.lattice('Cistern Lattice', (bx, by, deck + 10.0), 90.0, ',ai_clat,', 500.0, lore.MESSAGES['lattice'], (1.0, .75, .85), 'Cistern')
    vx, vy = cm(sx + 4.2, sy - 1.5)
    p.switch('Cistern Tine', (vx, vy, deck), 180.0, 'SM_KN_Tine', True, None, 'Cistern', Need=',ai_clat,', Give=',ai_anchor1,',
             Denied=lore.MESSAGES['tine_lattice'], Done=lore.MESSAGES['anchor1'], Reach=300.0)
    p.marks['Island'] = (cx, cy + (plan.ANCHOR_R - 3.2) * M, deck + 96.0)
    p.marks['Island gap'] = (cx, cy + (plan.ANCHOR_R + 1.5) * M, deck + 96.0)
    p.marks['Cistern tine'] = (vx - 150.0, vy, deck + 96.0)
    scar(p, 'Cistern Glow', cx, cy, CHARGE, z=(plan.COURT_Z - plan.CISTERN_DEPTH) * M + 100.0, intensity=9000, radius=3200, folder='Cistern')
    scar(p, 'Cistern Anchor Light', cx, cy - 50.0, CHARGE, z=deck + 300.0, intensity=5000, radius=1800, folder='Cistern')
    for k, (dx, dy, level) in enumerate(((-24.0, 30.0, 2), (16.0, 40.0, 1), (30.0, 12.0, 1), (-30.0, 0.0, 5), (10.0, 58.0, 3))):
        p.enemy(level, 'Court Ward %d' % k, (sx + dx) * M, (sy + dy) * M, 1211)
    p.encounter('Court Ward', *cm(sx, sy + 40.0), 1211, ',ai_cg,', 'The Storm Ward on the Mirror Court is down.')
    scar(p, 'Court Ward Light', *cm(sx + 14.0, sy + 44.0))
    # the court's own: a colonnade along its east steps, and a great arch where the path comes in
    for k in range(7):
        x, y = cm(-130.0 + k * 32.0, -108.0 + 4.0 * math.sin(k))
        p.mesh('Court Column %d' % k, 'SM_AN_ColumnBroken' if k in (2, 5) else 'SM_AN_Column', (x, y, p.g.at(x, y) - 20), k * 30.0, 1.0, 'Cistern', solid=130)


def theatre_anchor(p):
    """The Theatre Anchor: Kathodos's grand stair down from the rim in two flights (and the players' ramp winding round
    the tiers); on the stage the Anchor sealed in its own charge (Dissonance breaks it: ,ai_tfield,), the Storm Ward's
    ward-wall across the tine (Settle: ,ai_tbar,), the tine (,ai_anchor2,)."""
    p.check('Theatre of Winds', *cm(*plan.THEATRE_STILL), 'The Theatre of Winds. The second Anchor is on the stage.')
    qx, qy = plan.THEATRE
    rim = plan.THEATRE_RIM_Z * M
    b = plan.THEATRE_STAIR_BEARING
    for k, (r_, depth) in enumerate(plan.THEATRE_STAIRS):
        sx_, sy_ = cm(*plan.polar(plan.THEATRE, b, r_))
        p.mesh('Theatre Stair %d' % k, 'SM_AN_Stair', (sx_, sy_, rim - depth * M), b, 1.0, 'Theatre')
    p.marks['Theatre rim'] = stand_at(p, *cm(*plan.polar(plan.THEATRE, b, plan.THEATRE_R + 7.0)))
    mid = plan.polar(plan.THEATRE, b, plan.THEATRE_STAIRS[0][0] - 10.5)
    p.marks['Theatre tier'] = (mid[0] * M, mid[1] * M, rim - 12.0 * M + 96.0)
    p.marks['Theatre stage'] = stand_at(p, *cm(*plan.polar(plan.THEATRE, b, 14.0)))
    for k in range(8):
        cx_, cy_ = cm(*plan.polar(plan.THEATRE, k * 45.0 + 22.5, plan.THEATRE_R + 5.0))
        if abs(((k * 45.0 + 22.5 - b) + 180.0) % 360.0 - 180.0) < 20.0:
            continue
        p.mesh('Theatre Column %d' % k, 'SM_AN_Column', (cx_, cy_, p.g.at(cx_, cy_) - 20), k * 45.0, 1.0, 'Theatre', solid=130)
    cx, cy = cm(qx, qy)
    floor = p.g.at(cx, cy)
    p.mesh('Theatre Anchor', 'SM_KN_Anchor', (cx, cy, floor - 5), 30.0, 1.0, 'Theatre')
    p.shell('Theatre Charge', cx, cy, floor - 10.0, ',ai_tfield,', 'The charge round the Anchor breaks.', 3.0, 2.5, folder='Theatre')   # wide enough to hold the ward-wall and the tine inside it: the note comes first
    vx, vy = cm(qx - 6.5, qy - 2.0)
    p.barricade('Theatre Tine', vx - 110.0, vy, 0.0, ',ai_tbar,', folder='Theatre')
    p.switch('Theatre Tine', (vx, vy, p.g.at(vx, vy)), 0.0, 'SM_KN_Tine', True, None, 'Theatre', Need=',ai_tbar,', Give=',ai_anchor2,',
             Denied=lore.MESSAGES['tine_wall'], Done=lore.MESSAGES['anchor2'], Reach=300.0)
    p.marks['Theatre tine'] = stand_at(p, vx - 200.0, vy)
    p.marks['Theatre wall'] = stand_at(p, vx - 330.0, vy + 250.0)
    p.marks['Theatre charge'] = stand_at(p, cx - 1050.0, cy)
    scar(p, 'Theatre Glow', cx, cy, CHARGE, intensity=7000, radius=2600, folder='Theatre')
    for k, (bb, r, level) in enumerate(((0.0, 20.0, 4), (120.0, 18.0, 3), (240.0, 22.0, 4), (60.0, 26.0, 1), (300.0, 14.0, 5))):
        ex, ey = plan.polar(plan.THEATRE, bb, r)
        p.enemy(level, 'Theatre Ward %d' % k, ex * M, ey * M, 1221, p.g.at(ex * M, ey * M))
    p.encounter('Theatre Ward', cx, cy, 1221, ',ai_tg,', 'The Storm Ward in the Theatre is down.')
    scar(p, 'Theatre Ward Light', *cm(qx - 10.0, qy + 12.0))


def chime_anchor(p):
    """The Chime Anchor: under the open Chime Hall, a source of its charge ('surge') that wakes only once its cut ground
    line has been read between the hall and the Listening Column (Trace Reading: ,ai_line,); the column a relay, the
    Earthing Basin its socket: carried there, the charge goes to ground (,ai_anchor3,)."""
    p.check('Chime Court', *cm(*plan.CHIMES_STILL), 'The Chime Court. The third Anchor is under the Chime Hall.')
    sx, sy = cm(*plan.CHIME_HALL)
    floor = p.g.at(sx, sy)
    p.mesh('Chime Hall', 'SM_AN_Hall', (sx, sy, floor - 10), plan.CHIME_HALL_YAW, 1.0, 'Chimes')
    a = math.radians(plan.CHIME_HALL_YAW)
    ux, uy = math.cos(a), math.sin(a)
    p.mesh('Chime Anchor', 'SM_KN_Anchor', (sx, sy, floor + 55), plan.CHIME_HALL_YAW, .8, 'Chimes')
    for k in range(10):
        d = (-9.0 + k * 2.0) * M
        side = 520.0 if k % 2 else -520.0
        p.mesh('Hall Chime %d' % k, 'SM_AN_Chime', (sx + ux * d - uy * side, sy + uy * d + ux * side, floor + 760.0 + 40.0 * (k % 3)), k * 40.0, 1.6, 'Chimes',
               collide=False)
    lx, ly = cm(*plan.CHIME_LINE)
    line_yaw = plan.heading(plan.CHIME_HALL, plan.RELAY)
    p.trace('Ground Line', 'SM_AN_Causeway', (lx, ly, p.g.at(lx, ly) + 30.0), line_yaw, give=',ai_line,', done=wrap(lore.MESSAGES['line']), range_m=22.0,
            folder='Chimes')
    p.light('Ground Line Light', (lx, ly, p.g.at(lx, ly) + 380.0), SILVER, 900, 700, 'Chimes')
    # the source stands where the line left the hall, outside its colonnade on the column's side (a knot inside a mesh is never seen)
    to = math.radians(plan.heading(plan.CHIME_HALL, plan.RELAY))
    source = p.node('Chime Anchor', (sx + math.cos(to) * 1500.0, sy + math.sin(to) * 1500.0, p.g.at(sx + math.cos(to) * 1500.0, sy + math.sin(to) * 1500.0) + 280.0), 1, 'surge', need=',ai_line,', reach_m=50.0, range_m=60.0, folder='Chimes')
    tx, ty = cm(*plan.RELAY)
    p.mesh('Listening Column', 'SM_AN_Column', (tx, ty, p.g.at(tx, ty) - 15), 0.0, 1.5, 'Chimes', solid=220)
    relay = p.node('Listening Column Relay', (tx, ty, p.g.at(tx, ty) + 1950.0), 3, 'surge', reach_m=55.0, range_m=70.0, folder='Chimes')
    wx, wy = cm(*plan.EARTH)
    p.mesh('Earthing Basin', 'SM_AN_Basin', (wx, wy, p.g.at(wx, wy) - 5), 0.0, 1.0, 'Chimes', solid=320)
    p.mesh('Earthing Basin Water', 'SM_KT_Disc', (wx, wy, p.g.at(wx, wy) + 70.0), 0.0, (2.6, 2.6, 1.0), 'Chimes', collide=False, shadow=False)
    socket = p.node('Earthing Basin Socket', (wx, wy, p.g.at(wx, wy) + 300.0), 2, 'surge', give=',ai_anchor3,', done=lore.MESSAGES['anchor3'], range_m=70.0,
                    folder='Chimes')
    p.flow('Chime Anchor', [source, relay, socket])
    p.marks['Chime line'] = stand_at(p, lx - 400.0, ly - 300.0)
    p.marks['Chime hall'] = stand_at(p, sx - ux * 1500.0 - uy * 900.0, sy - uy * 1500.0 + ux * 900.0)
    p.marks['Earth'] = stand_at(p, wx + 500.0, wy + 300.0)
    scar(p, 'Chime Glow', sx, sy, CHARGE, intensity=5000, radius=2200, folder='Chimes')
    for k, (dx, dy, level) in enumerate(((-20.0, -30.0, 2), (10.0, -40.0, 3), (-34.0, 10.0, 1), (24.0, 20.0, 5), (-6.0, 34.0, 1))):
        p.enemy(level, 'Chime Ward %d' % k, (plan.CHIMES[0] + dx) * M, (plan.CHIMES[1] + dy) * M, 1231)
    p.encounter('Chime Ward', *cm(*plan.CHIMES), 1231, ',ai_hg,', 'The Storm Ward in the Chime Court is down.')
    scar(p, 'Chime Ward Light', *cm(plan.CHIMES[0] - 10.0, plan.CHIMES[1] - 6.0))


def rod_field(p):
    p.check('Field of Rods', *cm(*plan.RODS_STILL), 'The Field of Rods. The Eye\'s gate is veiled while any Anchor holds.')
    cache(p, 4, 'Field Cache', *cm(190.0, -96.0))


# ---------------------------------------------------------------- the Eye

def ring(p):
    """The ward ring (Kathodos's court walls; its gate south, the Keeper's Room north), the gate's veil (AithraGate) and
    the requirement of all three Anchors that takes it away (,ai_gate,)."""
    kx, ky = cm(*plan.SPIRE)
    floor = plan.EYE_Z * M
    slots = 22
    for k in range(slots):
        bearing = k * 360.0 / slots
        rel = ((bearing - 180.0) + 180.0) % 360.0 - 180.0
        if abs(rel) < 12.0 or abs(((bearing - 0.0) + 180.0) % 360.0 - 180.0) < 12.0:
            continue        # the gate (south) and the Keeper's Room (north)
        b = math.radians(bearing)
        x, y = kx + math.cos(b) * plan.RING_R * M, ky + math.sin(b) * plan.RING_R * M
        p.mesh('Ward Ring %02d' % k, 'SM_AN_Wall', (x, y, floor - 30), bearing + 180.0, 1.0, 'Eye')
    gx, gy = cm(*plan.GATE)
    p.mesh('Eye Gate', 'SM_AN_GateFrame', (gx, gy, floor - 20), 0.0, 1.0, 'Eye')
    p.mesh('Eye Gate Veil', 'SM_AN_Veil', (gx, gy, floor - 5), 0.0, 1.0, 'Eye', tags=('AithraGate',))
    p.require('The Anchors', (gx - 400.0, gy, floor + 600.0), (',ai_anchor1,', ',ai_anchor2,', ',ai_anchor3,'), ',ai_gate,', lore.MESSAGES['gate'])
    p.light('Gate Veil Light', (gx - 200.0, gy, floor + 400.0), CHARGE, 6000, 1800, 'Eye', ('AithraGate',))
    voice_stone(p, 'Gate', lore.STONE_GATE, 0.0)
    p.marks['Gate outside'] = (gx - 900.0, gy, floor + 96.0)
    p.marks['Gate inside'] = (gx + 900.0, gy, floor + 96.0)
    for k, (dx, dy, level) in enumerate(((-30.0, -16.0, 5), (-34.0, 14.0, 4), (-22.0, 0.0, 2), (-40.0, -2.0, 1))):
        p.enemy(level, 'Gate Ward %d' % k, gx + dx * M, gy + dy * M, 1241)
    p.encounter('Gate Ward', gx - 3000.0, gy, 1241, ',ai_gg,', 'The Storm Ward at the gate is down.')
    scar(p, 'Gate Ward Light', gx - 2400.0, gy - 800.0)


def eye(p):
    """The Eye: its floor, the Spire, the Standing Bolt (AithraBolt) and its hearth (BP_Hazard: off with ,ai_crown,), the
    Thunderhead (AithraThunderhead) and its guard (,thunderhead,), the Thunderhead's Core, the voice-stone."""
    kx, ky = cm(*plan.SPIRE)
    floor = plan.EYE_Z * M
    p.mesh('The Eye Floor', 'SM_KN_EyeFloor', (kx, ky, floor), 0.0, 1.0, 'Eye')
    p.mesh('The Spire', 'SM_KN_Spire', (kx, ky, floor - 5), 0.0, 1.0, 'Spire')
    bolt = p.mesh('The Standing Bolt', 'SM_KN_Bolt', (kx, ky, floor - 145.0), 0.0, 1.0, 'Eye', collide=False, shadow=False, tags=('AithraBolt', 'AithraScar'))
    look = asset(AITHRA + '/Materials/MI_AI_Bolt', True)
    if bolt is not None and look is not None:
        bolt.static_mesh_component.set_material(0, look)
    p.light('Bolt Light', (kx, ky, floor + 300.0), BOLT, 50000, 6000, 'Eye', ('AithraBolt', 'AithraScar'))
    p.light('Bolt Light High', (kx, ky, floor + 3000.0), BOLT, 26000, 5000, 'Eye', ('AithraBolt', 'AithraScar'))
    p.spawn('BP_Hazard', 'Bolt Hearth', (kx, ky, floor - 120.0), (plan.PIT_R * 2.0, plan.PIT_R * 2.0, 1.0), 'Eye', Deep=False, Off=',ai_crown,', Period=0.0,
            Offset=0.0)
    boss = p.enemy(7, 'The Thunderhead', kx + 900.0, ky, 1261, floor)
    if boss is not None:
        boss.set_editor_property('tags', list(boss.get_editor_property('tags')) + ['AithraThunderhead'])
    for k, (b, r, level) in enumerate(((60.0, 1800.0, 1), (300.0, 1800.0, 1), (180.0, 2000.0, 2))):
        a = math.radians(b)
        p.enemy(level, 'Eye Ward %d' % k, kx + math.cos(a) * r, ky + math.sin(a) * r, 1261, floor)
    p.encounter('The Thunderhead', kx, ky, 1261, ',thunderhead,', lore.MESSAGES['thunderhead'], lore.QUEST_SAREL, z=floor)
    p.relic('The Thunderhead\'s Core', (kx + 800.0, ky + 1000.0, floor + 115.0), ',aug_hp18,', lore.MESSAGES['core'], ',thunderhead,', heal=True,
            mesh='SM_KN_Core', scale=1.6)
    voice_stone(p, 'Eye', lore.STONE_EYE, 300.0)
    p.marks['Eye'] = (kx - 2000.0, ky + 800.0, floor + 96.0)


def spire(p):
    """The climb up the Spire's west face to the Crown: the galleries, the landings, the stair flights. Section 0 real
    (the Storm Ward's lattice on the first gallery's landing: Light Step), 1 fallen (a knot over the second gallery's
    landing: Resonance Link), 2 real (the Mantle's charge on the third gallery's landing: Dissonance), 3 only in the
    past (Trace Reading), 4 real (a ward-wall on the Crown's landing: Settle). On the Crown, the four vanes and their
    guard (,ai_crown,); the lift-stone down."""
    kx, ky = cm(*plan.SPIRE)
    floor = plan.EYE_Z * M
    for k, z in enumerate(plan.DECKS):
        p.mesh('Spire Gallery %d' % (k + 1), 'SM_KN_Deck', (kx, ky, floor + z * M), 0.0, 1.0, 'Spire')
    p.mesh('The Crown', 'SM_KN_Crown', (kx, ky, floor + plan.CROWN * M), 0.0, 1.0, 'Spire')
    lx0, lx1, ly0, ly1 = plan.LANDING
    mx0, mx1, my0, my1 = plan.MID
    land_c = ((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
    mid_c = ((mx0 + mx1) / 2.0, (my0 + my1) / 2.0)
    levels = (0.0,) + plan.DECKS + (plan.CROWN,)
    lx_, ly_ = cm(*land_c)
    for k in range(5):
        if k != 1:          # section 1's flights fell, and its mid-landing with them
            mx_, my_ = cm(*mid_c)
            p.mesh('Spire Mid Landing %d' % k, 'SM_KN_LandingMid', (mx_, my_, floor + (levels[k] + plan.FLIGHT_RISE) * M), 0.0, 1.0, 'Spire')
        if k >= 1:
            p.mesh('Spire Landing %d' % k, 'SM_KN_Landing', (lx_, ly_, floor + levels[k] * M), 0.0, 1.0, 'Spire')
    p.mesh('Spire Landing 5', 'SM_KN_Landing', (lx_, ly_, floor + plan.CROWN * M), 0.0, 1.0, 'Spire')
    # Each flight's walking surface is a hidden ramp along its treads' nosings: on the flight's own open, thin treads the
    # capsule catches on the next tread and cannot climb (found by the Ardent session walking its tower in Play,
    # 2026-11-22). The flight keeps its collision for its rails. A past flight's ramp is attached to it and the director
    # makes it solid only while the flight is (tag AithraTraceRamp).
    pitch = math.degrees(math.atan2(.75, 1.0))

    def ramp(label, place, yaw, trace=None):
        a = math.radians(yaw)
        lx, lz = -.88, 3.11           # the slab's centre in the flight's frame (m); its top runs from (-4.71, .3) to (2.89, 6.0)
        at = (place[0] + math.cos(a) * lx * M, place[1] + math.sin(a) * lx * M, place[2] + lz * M)
        slab = p.mesh(label, '/Engine/BasicShapes/Cube', at, yaw, (9.5, 2.3, .1), 'Spire', shadow=False, pitch=pitch,
                      tags=('AithraTraceRamp',) if trace is not None else ())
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
            label = 'Spire Flight %d%s' % (section, lane)
            if section == 3:
                # the past flights show only once the charge below them is broken
                past = p.trace(label, 'SM_HN_Flight', place, yaw, need=',ai_sfield,', range_m=30.0, folder='Spire')
                ramp(label + ' Ramp', place, yaw, past)
            elif section == 1:
                continue
            else:
                p.steel_flight(label, place, yaw, 'Spire')
                ramp(label + ' Ramp', place, yaw)
    # The lattice and the ward-wall stand across lane B's flights, 4 m below the first gallery and the Crown: the
    # flight's rails close its sides, the next flight up is 5 m overhead, and they are too tall to jump. On the
    # landings (where they stood at first, as in Ardent's tower) she could walk round them at the switchback. The knot
    # needs ,ai_slat, (it could be linked from below the lattice) and the past flights need ,ai_sfield, (the charge on
    # the third gallery's landing can be skirted), so the climb keeps its order whatever she tries.
    def on_lane_b(section, x):
        return floor + (([0.0] + list(plan.DECKS))[section] + plan.FLIGHT_RISE + max(0.0, min(plan.FLIGHT_RISE, (x - (plan.STAIR_X1 - plan.FLIGHT_RUN)) * .75))) * M
    gate_x = plan.STAIR_X1 - 4.0
    # section 0: the lattice across lane B's flight
    p.lattice('Spire Lattice', (gate_x * M, plan.LANE_B * M, on_lane_b(0, gate_x - .25) - 20.0), 0.0, ',ai_slat,', 600.0, lore.MESSAGES['lattice'], (1.0, .55, 1.0), 'Spire')
    p.marks['Spire lattice'] = ((gate_x - 2.2) * M, plan.LANE_B * M, on_lane_b(0, gate_x - 2.2) + 110.0)
    # section 1: the knot outside the second gallery's landing (she lands on the landing, linking from the first's)
    # (no chain for fit(): the lattice stands below where she links from, and would raise the knot)
    p.anchor('Spire Knot', lx_, ly_ - 790.0, floor + plan.DECKS[1] * M, need=',ai_slat,', range_m=40.0, lift=250.0, perch=(0.0, 790.0), folder='Spire')
    # section 2: the Mantle's charge on the third gallery's landing
    p.shell('Spire Charge', lx_, ly_, floor + plan.DECKS[2] * M - 10.0, ',ai_sfield,', 'The charge on the gallery\'s landing breaks.', 3.0, .55, folder='Spire')
    # section 4: the ward-wall across lane B's flight, 4 m below the Crown
    bar = p.barricade('Crown', gate_x * M, plan.LANE_B * M, 0.0, ',ai_sbar,', z=on_lane_b(4, gate_x - .5) - 20.0, folder='Spire')
    if bar is not None:
        bar.set_actor_scale3d(unreal.Vector(1.0, .4, 1.0))           # 3.2 m: across the flight and its rails
    p.marks['Spire wall'] = ((gate_x - 3.0) * M, plan.LANE_B * M, on_lane_b(4, gate_x - 3.0) + 110.0)
    # the Crown: four vanes (the sidearm alone), their guard
    crown = floor + plan.CROWN * M
    entry = lore.AITHRA_GATES[1]
    for k, (sx_, sy_) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        dx, dy = kx + sx_ * 900.0, ky + sy_ * 900.0
        p.target('Crown Vane %d' % k, 'SM_KN_Vane', (dx, dy, crown + 30.0), 1251, 6, 1.0, entry, math.degrees(math.atan2(-sy_, -sx_)), 'Spire', True)
        p.light('Crown Vane Light %d' % k, (dx, dy, crown + 300.0), WARD, 1500, 700, 'Spire', ('AithraBolt',))
    for k, (dx, dy, level) in enumerate(((600.0, 0.0, 5), (0.0, 700.0, 1), (0.0, -700.0, 1))):
        p.enemy(level, 'Crown Ward %d' % k, kx + dx, ky + dy, 1251, crown)
    p.encounter('Crown', kx, ky, 1251, ',ai_crown,', lore.MESSAGES['crown'], lore.QUEST_THUNDERHEAD, z=crown)
    # the lift-stone: from the Eye's floor to the Crown once the vanes are stopped (BP_Platform: home halfway up)
    lx2, ly2 = cm(*plan.LIFT)
    lift = p.spawn('BP_Platform', 'Lift-stone', (lx2, ly2, floor + plan.CROWN / 2.0 * M - 35.0), None, 'Spire', AmpX=0.0, AmpY=0.0, AmpZ=plan.CROWN / 2.0 * M,
                   Period=50.0, Need=',ai_crown,')
    p.reskin(lift, 'SM_KN_Lift')
    for name, at in (('Spire foot', (kx + 150.0, ky - 1630.0, floor + 96.0)), ('Gallery 1', (lx_, ly_ + 100.0, floor + plan.DECKS[0] * M + 96.0)),
                     ('Gallery 2', (lx_, ly_ + 100.0, floor + plan.DECKS[1] * M + 96.0)), ('Gallery 3', (lx_, ly_ + 100.0, floor + plan.DECKS[2] * M + 96.0)),
                     ('Gallery 4', (lx_, ly_ + 100.0, floor + plan.DECKS[3] * M + 96.0)), ('Crown landing', (lx_, ly_ + 100.0, crown + 96.0)),
                     ('Crown', (kx - 600.0, ky - 600.0, crown + 96.0)), ('Lift top', (lx2, ly2, crown + 96.0))):
        p.marks[name] = at


def keep(p):
    """The Keeper's Room in the ward ring's north wall: its door (AithraKeep, gone once the Thunderhead falls), Sarel's
    lamp, and the Mantle's keystone, unwoven (BP_Weave: it answers once Sarel has spoken, ,ai_sarel,, and gives ,mantle,)."""
    cx, cy = cm(*plan.KEEP)
    floor = plan.EYE_Z * M
    p.mesh('Keeper\'s Room', 'SM_KN_Keep', (cx, cy, floor - 10), 180.0, 1.0, 'Keep')
    # the doorway is at the front's -y end in the mesh; turned 180, at +y on the south face (x = KEEP - 5)
    dx, dy = cx - 500.0, cy + (8.0 - 2.1) * M
    p.mesh('Keeper\'s Room Door', 'SM_KN_KeepDoor', (dx, dy, floor), 0.0, 1.0, 'Keep', tags=('AithraKeep',))
    kx, ky = cm(*lore.KEYSTONE_SPOT)
    stone = p.weave('Keystone', 'SM_KN_Keystone', (kx, ky, floor + 15.0), 180.0, give=',mantle,', done='', need=',ai_sarel,', mark=(0.0, 0.0, 225.0),
                    range_m=14.0, drift=260.0, folder='Keep')
    p.light('Keystone Light', (kx - 150.0, ky, floor + 330.0), CHARGE, 1200, 600, 'Keep', ('AithraScar',))
    sx, sy = cm(*lore.SAREL_SPOT)
    p.light('Sarel\'s Lamp', (sx - 60.0, sy + 60.0, floor + 150.0), SUNLIT, 1800, 900, 'Keep')
    p.mesh('Sarel\'s Bench', 'SM_AN_Bench', (cx + 300.0, cy + 500.0, floor + 15.0), 90.0, 1.0, 'Keep', solid=0)
    p.marks['Keep door'] = (dx - 300.0, dy, floor + 96.0)
    p.marks['Keep'] = (sx - 160.0, sy + 120.0, floor + 96.0 + 15.0)
    p.marks['Keystone'] = (kx - 330.0, ky + 60.0, floor + 96.0 + 15.0)


def road_lights(p):
    """The Storm Ward's posts in red along the Spire Road (AithraScar), and the lamps along it."""
    for k, (x, y) in enumerate(((60.0, -10.0), (160.0, -14.0), (240.0, -8.0))):
        scar(p, 'Spire Road Ward Light %d' % k, *cm(x, y))
    for k, (x, y) in enumerate(((-20.0, 4.0), (110.0, -2.0), (210.0, 2.0))):
        lamp(p, 'Spire Road Lamp %d' % k, *cm(x, y))


# ---------------------------------------------------------------- the Gnomon House

def gnomon_house(p):
    """The Gnomon House: the sky's three echoes on the old steps (Trace Reading: ,ai_echo1-3,), the requirement of all
    three (,ai_sky,) that takes the door away, the Gnomon inside (Health), a Siegeframe on the steps."""
    p.check('Old Steps', *cm(*plan.LOGGIA_STILL), 'The old steps. Neris wants the sky remembered.')
    bx, by = cm(*plan.LOGGIA)
    ground = p.g.at(bx, by)
    scale = 1.5
    p.mesh('The Gnomon House', 'SM_AN_House1', (bx, by, ground - 20), 0.0, scale, 'Gnomon')
    # its doorway faces +x (north, toward the path), 3 m from its middle, times the scale
    p.mesh('Gnomon House Door', 'SM_KN_GnomonDoor', (bx + 300.0 * scale - 10.0, by, ground - 20), 0.0, scale, 'Gnomon', tags=('AithraGnomon',))
    p.relic('The Gnomon', (bx, by, ground + 130.0), ',aug_hp17,', lore.MESSAGES['gnomon'], ',ai_sky,', heal=True, mesh='SM_KN_Gnomon', scale=1.6)
    p.site('The Gnomon', bx, by, 0, ',aug_hp17,')
    p.marks['Gnomon door'] = (bx + 300.0 * scale + 300.0, by, p.g.at(bx + 300.0 * scale + 300.0, by) + 96.0)
    for key, mesh, (x, y), _z, yaw, text, token in lore.ECHOES:
        ex, ey = cm(x, y)
        p.trace('Echo ' + key, mesh, (ex, ey, p.g.at(ex, ey)), yaw, give=token, done=wrap(text), range_m=12.0, folder='Echoes')
        p.light('Echo Light ' + key, (ex, ey, p.g.at(ex, ey) + 400.0), SILVER, 900, 600, 'Echoes')
        p.marks['Echo ' + key] = stand_at(p, ex + 300.0, ey + 300.0)
    p.require('Sky Record', (bx, by, ground + 900.0), (',ai_echo1,', ',ai_echo2,', ',ai_echo3,'), ',ai_sky,', lore.MESSAGES['sky'])
    p.enemy(6, 'Steps Siegeframe', bx + 2600.0, by + 3000.0, 1271)
    p.encounter('Steps Siegeframe', bx + 2600.0, by + 3000.0, 1271, ',ai_siege,', 'The Siegeframe is still.')


def sealed(p):
    """Vaults for abilities learned elsewhere: Resonance Link (the Grove) and Dissonance (Hesper) both open already."""
    for n, ((x, y), ability) in enumerate(((plan.SEALED_LINK, ',resonance,'), (plan.SEALED_NOTE, ',dissonance,')), 1):
        px, py = cm(x, y)
        yaw = math.degrees(math.atan2(-py, -px))
        door = p.spawn('BP_AbilitySocket', 'Sealed Vault %d' % n, (px, py, p.g.at(px, py) - 10), None, 'Sealed', Ability=ability, Give=',ai_seal%d,' % n,
                       Radius=900.0, Hold=0.0, Solid=True, Message='The vault\'s seal opens.')
        door.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = p.reskin(door, 'SM_CN_VaultDoor')
        if part:
            part.set_collision_profile_name('BlockAll')
        back = turned(-420.0, 0.0, yaw)
        p.mesh('Sealed Cell %d' % n, 'SM_AN_House1', (px + back[0], py + back[1], p.g.at(px, py) - 20), yaw, (.8, .8, .8), 'Sealed', solid=500)
        entry = lore.AITHRA_GATES[0]
        p.scan(entry[0], entry[1], entry[2], (px + turned(300.0, 0.0, yaw)[0], py + turned(300.0, 0.0, yaw)[1], None), True, 'Sealed')
        p.site('Sealed Vault %d' % n, px, py, 1, ',ai_seal%d,' % n)
        front = turned(250.0, 0.0, yaw)
        p.relic('Sealed Vault %d Cache' % n, (px + front[0], py + front[1], p.g.at(px, py) + 110), ',ai_sealgift%d,' % n,
                'The vault held a keeper\'s store. Divinity +80.', ',ai_seal%d,' % n, divinity=80.0, mesh='SM_AN_Cache', scale=1.5)


# ---------------------------------------------------------------- the Storm Ward between the set pieces

SAFE = ((plan.LEE, 55.0), (plan.TOWN, 85.0), (plan.HALL, 34.0), (plan.SPIRE, plan.RING_R + 6.0), (plan.PORCH, 30.0), (plan.BELL_HOUSE, 30.0))
PATROLS = ((1, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5))


def life(p):
    """The Storm Ward's patrols along the roads and paths, harder toward the Eye. Seeded."""
    rng = random.Random(12)
    made = 0
    for row in lore.PEOPLE:
        p.solids.append((row[5][0] * M, row[5][1] * M, 450.0))
    for name, kind, half, points in plan.PATHS:
        for k, (x, y, head) in enumerate(ar.along(points, 85.0, 45.0)):
            if any(math.hypot(x - sx, y - sy) < r for (sx, sy), r in SAFE) or plan.in_spate(x, y, 10.0) or plan.in_court(x, y, 2.0):
                continue
            hard = min(len(PATROLS) - 1, max(0, int((x + 520.0) / 160.0)))
            levels = rng.choice(PATROLS[max(0, hard - 1):hard + 1])
            pack(p, 'Patrol %s %d' % (name, k), x * M, y * M, levels, 0, 500)
            made += 1
    p.life = {'patrols': made}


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
    z = p.g.at(px, py)
    if key == 'SarelKeep':
        z = plan.EYE_Z * M + 15.0
    npc = p.spawn('BP_NPC', 'Person ' + key, (px, py, z), None, 'People', Speaker=speaker, Key=key,
                  Pages='|'.join(wrap(page) for page in pages), Asks='|'.join(label for label, _ in topics), Starts='|'.join(str(s) for s in starts),
                  Greet=len(greeting), Show=show, Hide=hide, Give=give, Quest=quest, RewardDivinity=float(reward.get('divinity', 0.0)),
                  RewardHeal=bool(reward.get('heal', False)), Note=reward.get('note', ''), Face=kind in ('human', 'robot', 'mechanoid'), Bob=0.0)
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
            if mesh == lore.STONE:
                shape.set_visibility(False)       # the voice-stone itself stands as its own mesh: the speaker is only a voice
            if key.startswith('Tirren'):
                shape.set_relative_scale3d(unreal.Vector(.72, .72, .72))       # Tirren is eleven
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


# ---------------------------------------------------------------- passes

ATTACHED = ('The Thunderhead\'s Core', 'The Gnomon', 'The Fair-Weather Chime', 'Ward Cache')


def scans(p):
    for category, title, body, (x, y, z), important in lore.AITHRA_SCANS:
        if title in ATTACHED:
            continue
        p.scan(category, title, body, (x * M, y * M, z), important)


def voices(p):
    for category, title, body in lore.aithra_entries() + [('Story',) + tuple(lore.ARRIVAL_LINE)]:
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
    for index, (message, (x, y), scale) in enumerate(lore.AITHRA_TUTORIALS):
        px, py = x * M, y * M
        z = p.floor(px, py)
        if 'keystone' in message:
            z = plan.EYE_Z * M
        elif 'last span' in message or 'lattice' in message:
            z = plan.CISTERN_ISLAND_Z * M
        p.spawn('BP_TutorialTrigger', 'Tutorial %02d' % (index + 1), (px, py, z + 160), scale, 'Tutorial', Message=message)


def sound_scape(p):
    """The rain everywhere and the Mantle's charge near the Spire and at the Anchors (both faded when the Mantle opens: tag
    AithraHush); the dripping valley, silent until then (AithraClearSound: not auto-activated, the director fades it in);
    the torrent in the Spate, always."""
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
    ambient('Rain', (AITHRA + '/Audio/S_Amb_Aithra',), (0, 0, 5000), 0, .55, ('AithraHush',))
    for label, (x, y), radius in (('Spire', plan.SPIRE, 16000), ('Cistern Anchor', plan.CISTERN, 7000), ('Theatre Anchor', plan.THEATRE, 8000),
                                  ('Chime Anchor', plan.CHIME_HALL, 7000)):
        ambient(label, (AITHRA + '/Audio/S_Amb_Mantle',), (x * M, y * M, p.floor(x * M, y * M) + 400.0), radius, .7, ('AithraScar', 'AithraHush'))
    ambient('Clear', (AITHRA + '/Audio/S_Amb_Clear',), (0, 0, 5000), 0, .6, ('AithraClearSound',), auto=False)
    bx, by = plan.spate_x(plan.BRIDGE_Y) * M, plan.BRIDGE_Y * M
    ambient('Spate', ('/Game/Halcyon/Audio/S_Amb_Sea', '/Game/Grove/Audio/S_Amb_Stream', AITHRA + '/Audio/S_Amb_Clear'), (bx, by, p.floor(bx, by) + 200.0), 9000, .7)
    return placed


def arrival_off():
    for actor in sub().get_all_level_actors():
        if actor.get_class().get_name() == 'BP_Awakening_C':
            actor.set_editor_property('TestArrival', False)


def regrade_all():
    """Kathodos's meshes in L_Aithra wear their wet twins (physis_aithra_tools.regrade)."""
    swapped = 0
    for actor in sub().get_all_level_actors():
        if str(actor.get_folder_path()).startswith(FOLDER):
            swapped += T.regrade(actor)
    return swapped


def place(ground, save=True):
    base.MISSING.clear()
    base.open_level(LEVEL)
    removed = base.clear()
    p = Place(ground)
    lee(p)
    rain_road(p)
    town(p)
    spate(p)
    parting(p)
    cistern_anchor(p)
    theatre_anchor(p)
    chime_anchor(p)
    rod_field(p)
    ring(p)
    eye(p)
    spire(p)
    keep(p)
    road_lights(p)
    gnomon_house(p)
    sealed(p)
    cache(p, 5, 'Theatre Cache', *cm(30.0, 236.0))
    life(p)
    people(p)
    scans(p)
    voices(p)
    tutorials(p)
    rays = base.divinity_rays(p)
    story_rays = physis_story_rays.place(LEVEL)  # the main story's green rays (physis_story_rays.py)
    sounds = sound_scape(p)
    raised = p.fit()
    regraded = regrade_all()
    arrival_off()
    if save:
        base.save_level(LEVEL)
    return {'level': LEVEL, 'removed': removed, 'placed': p.count, 'enemies': p.enemies, 'rays': rays, 'sounds': sounds, 'people': p.people,
            'traces': len(p.traces), 'weaves': p.weaves, 'unset': p.unset, 'unvoiced': p.unvoiced[:20], 'regraded': regraded,
            'unvoiced_count': len(p.unvoiced), 'wards': len(p.unisons), 'knots_raised': raised, 'missing_assets': sorted(base.MISSING)[:60],
            'missing_count': len(base.MISSING), 'life': getattr(p, 'life', None), 'marks': {name: [round(v) for v in spot] for name, spot in p.marks.items()}}


# ---------------------------------------------------------------- the Center's sanctum current

def portal():
    """The current to Aithra in the Center's sanctum, shown once the Kiln has stopped: a targeted spawn into
    L_CenterOfTheUniverse that replaces only its own earlier actors (labels 'Aithra Current...')."""
    base.open_level(CENTER_LEVEL)
    dirty = [pkg.get_name() for pkg in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError('unsaved changes in %s: save or discard them before aithra:portal' % ', '.join(dirty))
    actors = sub()
    removed = 0
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith('Aithra Current'):
            actors.destroy_actor(actor)
            removed += 1
    current = actors.spawn_actor_from_class(cls('BP_AithraCurrent'), unreal.Vector(*PORTAL))
    current.set_actor_label('Aithra Current')
    current.set_folder_path('Center/Aithra')
    props(current, Need=',kiln,', Dest=1, Radius=180.0)
    back = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*RETURN))
    back.set_actor_label('Aithra Current Return')
    back.set_folder_path('Center/Aithra')
    back.set_editor_property('tags', ['AithraReturn'])
    arrival_off()
    base.save_level(CENTER_LEVEL)
    return {'level': CENTER_LEVEL, 'current': [round(v) for v in PORTAL], 'return': [round(v) for v in RETURN], 'removed': removed}
