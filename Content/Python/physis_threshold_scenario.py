"""Gameplay for level 10, the Threshold, the Reckoning (GAME_ROADMAP.md "Level 10"). Still Points, the people and the
delegates, the Cut (Settle, then Resonance Link along the cable car's pylons), the Earthward Dock (Trace Reading up the
gantry), the Archeward Dock (Reweave, then Dissonance round the beacon), the Mast (Trace Reading up the rock, Light Step
into the lamp room), the Long Gallery (Settle and Dissonance across it in turn), the Observatory's court and the Two
Commands, the table (two spoken stages, Maren at the wall, the echoes of 2187), the First Night Rooms, caches, sealed
vaults, both lines of machines by region, the station lights that come on at the Reckoning, Divinity Rays, tutorials
and voices. Run through `threshold:scenario` (place) and `threshold:portal` (the Center's sanctum current).

The Threshold teaches nothing new: every lock in it is an ability learned elsewhere, and every piece that plays it is
another level's Blueprint, used as it is: BP_LinkNode and BP_SettleBarrier (the Grove's), BP_Trace (Halcyon's), BP_Weave
(Kathodos's), BP_Unison (Hesper's, worn as the Vigil's ward-light, M_TH_Ward), BP_AbilitySocket (the Conclave's
lattice), BP_Stilled and BP_SitWith (Morrow's: the table's stages are spoken stages, sat through like the Unrisen's).

Positions are plan metres (physis_threshold_plan: x north, y east); Place's methods take centimetres. Everything placed
here is labelled 'Scene ...' in the outliner folder ThresholdScene (the level build owns the folder Threshold).

Progress tokens (BP_Physis Flags):
  ,threshold, ,at_threshold,  arrived / saves load here     ,aeon_t,  Aeon met     ,th_cut,  the cable car's power back
  ,th_dock1, ,th_dock2, ,th_mast,  the beacons and the Mast     ,th_called,  all three     ,th_commands,  the Two Commands down
  ,th_open,  the table laid     ,th_rk1,  the record     ,th_rk2,  Maren back     ,th_echo1-3, ,th_rk3,  the room read
  ,reckoning,  the Reckoning ends     ,threshold_done,  Aeon's reward
  side requests ,petra_t, ,th_log1-3, ,th_logs, ,ledger_t, ,th_drum,;  caches ,th_cache1-5,;  seals ,th_seal1-2,
  augmentations ,aug_hp13, ,aug_hp14,
Encounter rooms 1001-1099. Tags for BP_ThresholdDirector: ThresholdScar (hidden at the Reckoning: the lines' lights),
ThresholdBloom (shown then: the station's lights, the gantry bridge over the Cut), ThresholdDock1/2 and ThresholdMast
(shown with their tokens: the ships, the beacons' and the Mast's light), ThresholdShip1/2 (the ships, which the director
brings down), ThresholdEar (the dish, which it turns), ThresholdTable (shown with ,th_open,), ThresholdHush (the lines'
hum). Markers: TargetPoint tags ThresholdArrival (here) and ThresholdReturn (in the Center).

This module stands on Asteria's scenario (its Place with BP_Unison and BP_Stilled), loaded a second time under another
name, which stands on Arche's and the Grove's; the Threshold's folder, meshes, voices, enemies and Still Point rule are
put in their globals. No animals live on the Threshold: Arche's animal rule is emptied.
"""
import importlib.util
import math
import pathlib
import random
import types

import unreal

import physis_quest_hints
import physis_story_rays

import physis_threshold_lore as lore
import physis_threshold_plan as plan
import physis_threshold_tools as T
from physis_lore import image_name, voice_name

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
_spec = importlib.util.spec_from_file_location('physis_threshold_asteria', ROOT / 'Content/Python/physis_asteria_scenario.py')
ast = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ast)
ar = ast.ar
base = ast.base

THRESHOLD = '/Game/Threshold'
MESHES = THRESHOLD + '/Meshes'
VOICES = THRESHOLD + '/Audio/Voice'
LEVEL = '/Game/Levels/L_Threshold'
CENTER_LEVEL = '/Game/Levels/L_CenterOfTheUniverse'
FOLDER = 'ThresholdScene'
M = 100.0
STATION = (1.0, .86, .66)
AMBER = (1.0, .62, .18)
RED = (1.0, .18, .12)
VIOLET = (.62, .30, 1.0)
SILVER = (.80, .85, .95)
SERENE = (.55, .85, 1.0)
WARD_MATERIAL = THRESHOLD + '/Materials/M_TH_Ward'
TRACE_MATERIAL = '/Game/Halcyon/Materials/M_HA_Trace'
SHIPS = (('/Game/Cinematics/SM_Ship_Frigate', 1.0, 300.0, 90.0), ('/Game/Cinematics/SM_Ship_Vigil', .5, 590.0, -90.0))   # mesh, scale, keel below pivot (cm), yaw
# The Center: the temple's top tier, 16 m from the Heartbloom on bearing 202.5 (south-south-west: the Conclave's current is
# north, Hesper's north-east, the Grove's east, Morrow's south-east, Asteria's south-west, Arche's west, Halcyon's
# north-west; south is the sanctum's Still Point); she comes back 11 m out on the same bearing.
TEMPLE = (76000.0, 0.0)
SANCTUM = 3400.0 + 600.0
_B = math.radians(202.5)
PORTAL = (TEMPLE[0] + math.cos(_B) * 1600.0, TEMPLE[1] + math.sin(_B) * 1600.0, SANCTUM + 35.0)
RETURN = (TEMPLE[0] + math.cos(_B) * 1100.0, TEMPLE[1] + math.sin(_B) * 1100.0, SANCTUM + 120.0)
LOOKS = {'Kairos': ('/Game/Conclave/People/Kairos/BP_Kairos',), 'Petra': ('/Game/Conclave/People/Petra/BP_Petra',),
         'Marr': ('/Game/Conclave/People/Marr/BP_Marr',), 'Maren': ('/Game/Conclave/People/Maren/BP_Maren',)}


def mesh_asset(name):
    """A mesh by its name alone: the Threshold's own (SM_T[TNP]_), Halcyon's (SM_H*), Asteria's (SM_Y*), Hesper's
    (SM_S[TNE]_), Morrow's (SM_O*), Arche's (SM_A*), the Conclave's (SM_C*), a scan (SM_GS_) or the Grove's."""
    if name.startswith('/'):
        return base.asset(name)
    if name.startswith(('SM_TT_', 'SM_TN_', 'SM_TP_')):
        return base.asset(MESHES + '/' + name)
    if name.startswith('SM_H'):
        return base.asset('/Game/Halcyon/Meshes/' + name)
    if name.startswith('SM_Y'):
        return base.asset('/Game/Asteria/Meshes/' + name)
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


base.FOLDER, base.LEVEL, base.VOICES, base.STILL_UNTIL, base.mesh_asset = FOLDER, LEVEL, VOICES, ',reckoning,', mesh_asset
ar.mesh_asset = ast.mesh_asset = mesh_asset
ar.lore = types.SimpleNamespace(ARCHE_ENEMIES=lore.THRESHOLD_ENEMIES, MESSAGES=lore.MESSAGES)
ar.ANIMALS = {}            # every enemy here is a machine
ast.UMBRA_MATERIAL = WARD_MATERIAL
ast.VIOLET = VIOLET
cm, turned, component, props, wrap, asset, cls, sub = base.cm, base.turned, base.component, base.props, base.wrap, base.asset, base.cls, base.sub


def polar(c, bearing, r):
    """(x, y) metres: r metres from c along a bearing (degrees from north toward east)."""
    b = math.radians(bearing)
    return (c[0] + math.cos(b) * r, c[1] + math.sin(b) * r)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


class Place(ast.Place):
    def __init__(self, ground):
        super().__init__(ground)
        self.traces = []
        self.ships = []

    def floor(self, x, y):
        return self.g.at(x, y)

    def ok(self, x, y, clear, still):
        mx, my = x / M, y / M
        if plan.rim(mx, my) > .9 or plan.in_cut(mx, my, 4.0) or plan.on_rock(mx, my, 2.0) or plan.on_pad(mx, my, 2.0):
            return False
        if any(math.hypot(x - sx, y - sy) < r + clear for sx, sy, r in self.solids):
            return False
        return not (still and any(math.hypot(x - sx, y - sy) < still for sx, sy in self.stills))

    def trace(self, label, mesh, place, yaw=0.0, pitch=0.0, scale=1.0, give='', done='', need=',trace,', hide='', range_m=40.0, folder='Traces'):
        """BP_Trace (Halcyon's): `mesh` standing at `place` (cm, its pivot) as it stood in the past. It shows, and bears her
        weight, only while she reads within range_m of it."""
        actor = self.spawn('BP_Trace', label, place, None, folder, Need=need, Hide=hide, Give=give, Done=wrap(done), Range=range_m * M)
        actor.set_actor_rotation(unreal.Rotator(0, pitch, yaw), False)
        shape = component(actor, 'Shape')
        figure = mesh_asset(mesh)
        shape.set_static_mesh(figure)
        look = asset(TRACE_MATERIAL, True)
        for slot in range(shape.get_num_materials()):
            shape.set_material(slot, look)
        size = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
        shape.set_relative_scale3d(unreal.Vector(*size))
        shape.set_editor_property('cast_shadow', False)
        self.traces.append(label)
        return actor

    def shell(self, label, x, y, z=None, give='', done='', hold=3.0, scale=1.0, need='', folder='Shells'):
        """A shell of the Vigil's ward-light round what stands at (x, y): it breaks for good once her note has covered it
        `hold` s. (Asteria's shells hide once ,averted, is held, which it always is by now: these never hide.)"""
        z = self.floor(x, y) - 10.0 if z is None else z
        return self.umbra(label, (x, y, z), 0.0, (scale, scale, scale), 'SM_SN_Shell', hold, give, done, need, hide='', folder=folder)

    def barricade(self, label, x, y, yaw, give='', folder='Barricades'):
        """BP_SettleBarrier as one of the Picket's barricades (SM_TN_Barricade, amber, 8 m along its local y), sunk 40 cm."""
        actor = self.spawn('BP_SettleBarrier', 'Barricade ' + label, (x, y, self.g.at(x, y) - 40), None, folder, Give=give)
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        self.reskin(actor, 'SM_TN_Barricade')
        return actor

    def lattice(self, label, place, yaw, give='', radius=700.0, message='', scale=(1.0, 1.0, 1.0), folder='Lattices'):
        """BP_AbilitySocket as the Cordon's lattice: Light Step used within `radius` opens it for good."""
        actor = self.spawn('BP_AbilitySocket', label, place, None, folder, Ability=',lightstep,', Give=give, Radius=radius, Hold=0.0, Solid=True,
                           Message=message)
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = self.reskin(actor, 'SM_CN_Lattice')
        if part:
            part.set_collision_profile_name('BlockAll')
        actor.set_actor_scale3d(unreal.Vector(*scale))
        return actor

    def still(self, row, folder='Table', show='', hide='', pages=(), step=0.0, key=None, hold=4.0, radius=320.0, z=None, done=None):
        """BP_Stilled (Morrow's): with `pages`, one of the table's spoken stages (a page every `step` s of sitting within
        `radius` cm, the next movement's token after the last); without, someone sat with until they come back."""
        rkey, name, mesh, (x, y), yaw, voice, kind, narration, speech, after, give, need, denied = row
        px, py = cm(x, y)
        z = self.floor(px, py) if z is None else z
        text = (lore.stilled_text(row) if not pages else '') if done is None else done
        actor = self.spawn('BP_Stilled', 'Sat With ' + rkey, (px, py, z), None, folder, Show=show, Hide=hide, Need=need, Give=give, Done=wrap(text),
                           Denied=wrap(denied), Key=(key if key is not None else (rkey if speech else '')), Pages='|'.join(wrap(p) for p in pages),
                           Step=float(step), Hold=float(hold), Radius=float(radius))
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        shape = component(actor, 'Shape')
        if shape is not None:
            figure = mesh_asset(mesh) if mesh else None
            shape.set_static_mesh(figure)
            if figure is not None:
                shape.set_collision_profile_name('NoCollision')
        self.veiled.append(rkey)
        return actor

    def movable(self, actor):
        part = actor.static_mesh_component if hasattr(actor, 'static_mesh_component') else None
        if part is not None:
            part.set_mobility(unreal.ComponentMobility.MOVABLE)
        return actor


def pack(p, label, x, y, levels, room=0, spread=700.0, z=None):
    """Enemies round a point (the Grove's pack, never Arche's: no animal shoals here)."""
    return base.pack(p, label, x, y, levels, room, spread, z)


def cache(p, n, title, x, y, z=None):
    token = ',th_cache%d,' % n
    z = p.floor(x, y) if z is None else z
    p.mesh('Station Cache Locker %d' % n, 'SM_TN_Cache', (x, y, z - 3), 0.0, 1.0, 'Items', solid=60)
    p.relic('Station Cache %d' % n, (x + 120.0, y, z + 110), token, lore.MESSAGES['cache'], divinity=40.0, mesh='SM_AN_Cache', scale=1.2)
    p.light('Cache Glow %d' % n, (x + 120.0, y, z + 160), SERENE, 1300, 500, 'Items')
    p.site(title, x, y, 2, token)


def dress(p, label, rows, folder, origin=(0.0, 0.0)):
    for k, (mesh, x, y, yaw, scale, solid) in enumerate(rows):
        px, py = cm(origin[0] + x, origin[1] + y)
        p.mesh('%s %d' % (label, k), mesh, (px, py, p.g.at(px, py) - 3), yaw, scale, folder, solid=solid)


def scar(p, label, x, y, colour, z=None, folder='Lines', intensity=2400, radius=1400):
    """One of the lines' lights (amber for the Picket, red for the Cordon): out at the Reckoning."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 380), colour, intensity, radius, folder, ('ThresholdScar',))


def bloom(p, label, place, intensity=3000, radius=1800, colour=STATION, folder='Station Lights'):
    """One of the station's own lights, dark until the Reckoning."""
    light = p.light(label, place, colour, intensity, radius, folder, ('ThresholdBloom',))
    light.set_actor_hidden_in_game(True)
    return light


def stand_at(p, x, y, z=None):
    return (x, y, (p.floor(x, y) if z is None else z) + 96.0)


# ---------------------------------------------------------------- the south

def landing(p):
    gx, gy = cm(*plan.LANDING)
    floor = p.g.at(gx, gy)
    p.mesh('Landing Pad', 'SM_TN_Pad', (gx, gy, floor + 3), 0.0, (.55, .55, 1.0), 'Landing')
    p.spawn('BP_ThresholdCurrent', 'Current Home', (gx, gy, floor + 25), None, 'Landing', Need='', Dest=2, Radius=180.0)
    p.solids.append((gx, gy, 500))
    p.light('Landing Glow', (gx, gy, floor + 600), (1.0, .8, .45), 9000, 2800, 'Landing')
    x, y = cm(*plan.LANDING_STILL)
    p.check('Landing', x, y, lore.QUEST_ARRIVE, 800.0)
    p.marks['Arrival'] = p.at(x, y, 120)
    p.marker('Arrival', p.marks['Arrival'], 'ThresholdArrival', 'Landing')
    dress(p, 'Landing', (('SM_TN_Lamp', 14.0, 12.0, 180.0, 1.0, 40), ('SM_TN_Lamp', 14.0, -12.0, 180.0, 1.0, 40), ('SM_CN_Crate', -14.0, 10.0, 20.0, 1.0, 120),
                         ('SM_CN_Crate', -12.0, 13.0, 0.0, .8, 100), ('SM_TN_Truss', -18.0, -16.0, 0.0, .8, 160)), 'Landing', plan.LANDING)
    for k, (dx, dy) in enumerate(((14.0, 12.0), (14.0, -12.0))):
        lx, ly = cm(plan.LANDING[0] + dx + 1.0, plan.LANDING[1] + dy)
        bloom(p, 'Landing Lamp %d' % k, (lx, ly, p.g.at(lx, ly) + 430))
    cache(p, 1, 'Landing Cache', *cm(-470.0, -14.0))


def field(p):
    """The Antenna Field: pockets of both lines among the dishes, neither holding it."""
    pack(p, 'Field Picket', *cm(-430.0, -60.0), (8, 8, 9), 1001, 600)
    p.encounter('Field Picket', *cm(-430.0, -60.0), 1001, ',th_field1,', 'The Picket\'s pocket in the Antenna Field is down.')
    pack(p, 'Field Cordon', *cm(-400.0, 70.0), (1, 1, 2), 1002, 600)
    p.encounter('Field Cordon', *cm(-400.0, 70.0), 1002, ',th_field2,', 'The Cordon\'s pocket in the Antenna Field is down.')
    scar(p, 'Field Picket Light', *cm(-430.0, -60.0), AMBER)
    scar(p, 'Field Cordon Light', *cm(-400.0, 70.0), RED)


LODGE_AT = (plan.LODGE[0] - 12.0, plan.LODGE[1])


def lodge(p):
    p.check('Observers\' Lodge', *cm(*plan.LODGE_STILL), 'The Observers\' Lodge. Speak to Aeon.')
    x, y = cm(*LODGE_AT)
    p.mesh('Observers\' Lodge', 'SM_TN_Lodge', (x, y, p.g.at(x, y) - 10), 0.0, 1.0, 'Lodge', solid=1100)
    dress(p, 'Lodge', (('SM_TN_Lamp', 6.0, 12.0, 180.0, 1.0, 40), ('SM_TN_Lamp', 6.0, -10.0, 180.0, 1.0, 40), ('SM_CN_Crate', -2.0, 18.0, 15.0, 1.0, 120),
                       ('SM_CN_Crate', 0.0, 20.0, 40.0, .8, 100), ('SM_CN_PipeRack', -6.0, -18.0, 90.0, 1.0, 200), ('SM_TN_Dish', -24.0, 14.0, 160.0, .9, 300)),
          'Lodge', plan.LODGE)
    # The Wise brought power: the Lodge's lights burn from the start.
    for k, (dx, dy, dz) in enumerate(((10.0, 0.0, 300.0), (6.0, 12.0, 470.0), (6.0, -10.0, 470.0), (-2.0, 9.0, 350.0), (-2.0, -9.0, 350.0))):
        lx, ly = cm(LODGE_AT[0] + dx, LODGE_AT[1] + dy)
        p.light('Lodge Light %d' % k, (lx, ly, p.g.at(lx, ly) + dz), STATION, 2600, 1500, 'Lodge')
    for row in lore.PEOPLE:
        if row[5][0] < -250.0:
            p.solids.append((row[5][0] * M, row[5][1] * M, 250))


# ---------------------------------------------------------------- the Cut

def cut(p):
    """The Cut: the cable car's two pylons on its rims. The Picket's barricade sits over the power box at the south
    pylon's foot; settled (,th_cut,), the knots on both pylons light and she pulls across along them (Resonance Link),
    either way. The barrier she remembers. At the Reckoning the observers run their gantry bridge out across it."""
    sy = plan.CUT_CROSS_Y
    s_land, n_land = (plan.CUT_SOUTH[0] - 3.0, sy), (plan.CUT_NORTH[0] + 3.0, sy)
    for label, (x, y) in (('South', plan.PYLON_SOUTH), ('North', plan.PYLON_NORTH)):
        px, py = cm(x, y)
        p.mesh('Cable Pylon ' + label, 'SM_TN_Pylon', (px, py, p.g.at(px, py) - 10), 0.0, 1.0, 'Cut', solid=250)
    bx, by = cm(plan.PYLON_SOUTH[0] - 4.0, sy + 3.0)
    p.mesh('Cable Power Box', 'SM_CN_Crate', (bx, by, p.g.at(bx, by) - 5), 0.0, (1.2, 1.0, .9), 'Cut', solid=150)
    rx, ry = cm(plan.PYLON_SOUTH[0] - 7.0, sy + 3.0)
    p.barricade('Cable Power', rx, ry, 0.0, ',th_cut,', 'Cut')
    scar(p, 'Cable Power Light', rx - 200.0, ry, AMBER)
    knots = []
    for label, (x, y) in (('South', s_land), ('North', n_land)):
        kx, ky = cm(x, y)
        knots.append(p.anchor('Cut Knot ' + label, kx, ky, need=',th_cut,', range_m=55.0, lift=420.0, folder='Cut'))
        p.light('Cut Knot Glow ' + label, (kx, ky, p.g.at(kx, ky) + 470.0), (.25, 1.0, .7), 900, 600, 'Cut')
    start = cm(*s_land)
    p.chain('The Cut', (start[0], start[1], p.floor(*start) + 96.0), knots)
    p.marks['Cut south'] = stand_at(p, *cm(*s_land))
    p.marks['Cut north'] = stand_at(p, *cm(*n_land))
    # The gantry bridge, shown at the Reckoning (a second way home, not a change to the barrier).
    mx, my = cm(plan.cut_x(sy), sy)
    zs, zn = p.g.at(*cm(*plan.CUT_SOUTH)), p.g.at(*cm(*plan.CUT_NORTH))
    deck = p.mesh('Gantry Bridge', 'SM_TN_Bridge', (mx, my, (zs + zn) / 2 + 8.0), 0.0, 1.0, 'Cut', tags=('ThresholdBloom',))
    deck.set_actor_rotation(unreal.Rotator(0, math.degrees(math.atan2(zn - zs, (plan.CUT_NORTH[0] - plan.CUT_SOUTH[0]) * M)), 0), False)
    deck.set_actor_hidden_in_game(True)
    # The ramp out of the Cut, lit at its foot and its head.
    for k, along in enumerate((-6.0, -60.0)):
        x, y = cm(plan.cut_x(plan.CUT_RAMP_Y) - plan.CUT_FLOOR + along, plan.CUT_RAMP_Y)
        p.mesh('Ramp Lamp %d' % k, 'SM_TN_Lamp', (x, y + 500.0, p.g.at(x, y + 500.0) - 5.0), 180.0, 1.0, 'Cut')
        p.light('Ramp Light %d' % k, (x, y + 500.0, p.g.at(x, y + 500.0) + 430.0), STATION, 1800, 1800, 'Cut')
    # The Picket holds the far rim.
    pack(p, 'Rim Picket', *cm(plan.CUT_NORTH[0] + 22.0, sy + 18.0), (12, 9, 8), 1003, 700)
    p.encounter('Rim Picket', *cm(plan.CUT_NORTH[0] + 22.0, sy + 18.0), 1003, ',th_rim,', 'The Picket\'s post on the far rim is down.')
    scar(p, 'Rim Picket Light', *cm(plan.CUT_NORTH[0] + 18.0, sy + 10.0), AMBER)
    pack(p, 'Cut South', *cm(-200.0, 60.0), (1, 2), 0, 600)


def concourse(p):
    mx_, my_ = cm(*plan.CONCOURSE)
    p.check('Concourse', mx_, my_, lore.QUEST_THREE)
    dress(p, 'Concourse', (('SM_TN_Lamp', 12.0, -12.0, 180.0, 1.0, 40), ('SM_TN_Lamp', -12.0, 12.0, 0.0, 1.0, 40), ('SM_CN_Crate', 14.0, 9.0, 10.0, 1.0, 120),
                           ('SM_TN_Module1', -18.0, -16.0, 45.0, 1.0, 330), ('SM_CN_PipeRack', 16.0, -18.0, 90.0, 1.0, 200)), 'Concourse', plan.CONCOURSE)
    for k, (dx, dy) in enumerate(((12.0, -12.0), (-12.0, 12.0))):
        lx, ly = cm(plan.CONCOURSE[0] + dx, plan.CONCOURSE[1] + dy)
        bloom(p, 'Concourse Lamp %d' % k, (lx, ly, p.g.at(lx, ly) + 430))
    for label, (x, y), levels in (('Earthward Way', (-40.0, -84.0), (8, 9)), ('Archeward Way', (-30.0, 110.0), (1, 2, 3)), ('Gallery Way', (40.0, 30.0), (10, 2))):
        pack(p, label, *cm(x, y), levels, 0, 700)
    cache(p, 2, 'Concourse Cache', *cm(-60.0, 40.0))


# ---------------------------------------------------------------- the docks and the Mast

def gantry(p, label, centre, approach, folder):
    """A dock gantry at `centre` turned so its open (-x) side faces `approach`; returns (bearing out to the approach,
    ground cm, deck top cm)."""
    bearing = heading(centre, approach)
    gx, gy = cm(*centre)
    ground = p.g.at(gx, gy)
    p.mesh(label + ' Gantry', 'SM_TN_Gantry', (gx, gy, ground - 2), bearing - 180.0, 1.0, folder, solid=0)
    return bearing, ground, ground - 2 + 1202.0


def deck_point(centre, bearing, forward, deck):
    """A point on a gantry's deck `forward` metres along its +x (away from the approach)."""
    x, y = polar(centre, bearing + 180.0, forward)
    return (x * M, y * M, deck)


def ship(p, k, pad, tag):
    """The delegation's ship over its pad, hidden until its beacon is lit; the director brings it down out of the sky."""
    path, scale, keel, yaw = SHIPS[k]
    px, py = cm(*pad)
    z = p.g.at(px, py) + plan.BERTH_Z * M + keel * scale
    actor = p.mesh('Delegation Ship %d' % (k + 1), path, (px, py, z), yaw, scale, 'Ships', tags=(tag, 'ThresholdShip%d' % (k + 1)))
    p.movable(actor)
    actor.set_actor_hidden_in_game(True)
    p.ships.append(actor.get_actor_label())
    return actor


def earthward(p):
    """The Earthward Dock: the pad, the gantry, its stair standing only in the past (two of Halcyon's flights end to end
    up to the deck's open side), the beacon on the deck. Lit, it calls the Just's ship down."""
    p.check('Earthward Dock', *cm(*plan.EARTH_STILL), 'The Earthward Dock. Its gantry\'s stair is gone; the beacon is on the deck.')
    px, py = cm(*plan.EARTH_PAD)
    p.mesh('Earthward Pad', 'SM_TN_Pad', (px, py, p.g.at(px, py) + 3), 0.0, 1.0, 'Earthward')
    bearing, ground, deck = gantry(p, 'Earthward', plan.EARTH_GANTRY, (14.0, -226.0), 'Earthward')
    for k in range(2):
        r = 4.0 + plan.FLIGHT * (k + .5)
        fx, fy = polar(plan.EARTH_GANTRY, bearing, r)
        p.trace('Earthward Stair %d' % (2 - k), 'SM_HN_Flight', (fx * M, fy * M, ground + 600.0 * (1 - k)), bearing + 180.0, folder='Earthward')
    beacon = deck_point(plan.EARTH_GANTRY, bearing, 1.5, deck + 50.0)
    p.switch('Earthward Beacon', beacon, bearing + 180.0, 'SM_TN_Beacon', True, None, 'Earthward', Give=',th_dock1,', Done=lore.MESSAGES['dock1'], Reach=320.0)
    p.light('Earthward Beacon Light', (beacon[0], beacon[1], beacon[2] + 250.0), AMBER, 12000, 6000, 'Earthward', ('ThresholdDock1',)).set_actor_hidden_in_game(True)
    p.marks['Earthward deck'] = (beacon[0], beacon[1], deck + 96.0)
    fx, fy = polar(plan.EARTH_GANTRY, bearing, 4.0 + 2 * plan.FLIGHT + 2.0)
    p.marks['Earthward stair foot'] = (fx * M, fy * M, ground + 96.0)
    ship(p, 0, plan.EARTH_PAD, 'ThresholdDock1')
    for k in range(6):
        a = math.radians(k * 60.0)
        bloom(p, 'Earthward Pad Light %d' % k, (px + math.cos(a) * 1500.0, py + math.sin(a) * 1500.0, p.g.at(px, py) + 200.0), 2000, 1600)
    for k, (dx, dy, yaw) in enumerate(((-10.0, 12.0, 30.0), (18.0, 16.0, -20.0), (-20.0, -6.0, 80.0))):
        bx, by = cm(plan.EARTH_PAD[0] + dx, plan.EARTH_PAD[1] + 30.0 + dy)
        p.barricade('Earthward %d' % k, bx, by, yaw, '', 'Earthward')
    for k, (level, dx, dy) in enumerate(((12, -6.0, 24.0), (10, 10.0, 30.0), (9, -18.0, 10.0), (8, 4.0, -6.0), (8, 20.0, 4.0))):
        p.enemy(level, 'Earthward Guard %d' % k, (plan.EARTH_PAD[0] + dx) * M, (plan.EARTH_PAD[1] + dy) * M, 1011)
    p.encounter('Earthward Guard', px, py + 1800.0, 1011, ',th_ed,', 'The Picket at the Earthward Dock is down.')
    scar(p, 'Earthward Picket Light', px - 800.0, py + 2200.0, AMBER)
    cache(p, 3, 'Earthward Cache', *cm(-12.0, -244.0))


def archeward(p):
    """The Archeward Dock: the pad, the gantry, the Vigil's own stair up to its deck unwoven (Reweave), the beacon sealed
    in the Vigil's ward-light (Dissonance). Lit, it calls the Vigil's ship down."""
    p.check('Archeward Dock', *cm(*plan.ARCHE_STILL), 'The Archeward Dock. The Vigil unwove their stair to the beacon.')
    px, py = cm(*plan.ARCHE_PAD)
    p.mesh('Archeward Pad', 'SM_TN_Pad', (px, py, p.g.at(px, py) + 3), 0.0, 1.0, 'Archeward')
    bearing, ground, deck = gantry(p, 'Archeward', plan.ARCHE_GANTRY, (30.0, 234.0), 'Archeward')
    sx, sy = polar(plan.ARCHE_GANTRY, bearing, 4.0 + 9.0 - 1.0)
    ux, uy = math.cos(math.radians(bearing)), math.sin(math.radians(bearing))
    p.weave('Archeward Stair', 'SM_AN_Stair', (sx * M, sy * M, ground), bearing + 180.0, give=',th_stair2,', done=lore.MESSAGES['stair2'], need=',reweave,',
            mark=(-400.0, 0.0, 900.0), range_m=60.0, drift=600.0, stand=stand_at(p, (sx + ux * 22.0) * M, (sy + uy * 22.0) * M), folder='Archeward')
    beacon = deck_point(plan.ARCHE_GANTRY, bearing, 1.5, deck + 50.0)
    p.shell('Archeward Beacon Ward', beacon[0], beacon[1], deck, ',th_ward2,', lore.MESSAGES['ward'], 3.0, .5, folder='Archeward')
    p.switch('Archeward Beacon', beacon, bearing + 180.0, 'SM_TN_Beacon', True, None, 'Archeward', Need=',th_ward2,', Give=',th_dock2,',
             Denied=lore.MESSAGES['ward_first'], Done=lore.MESSAGES['dock2'], Reach=320.0)
    p.light('Archeward Beacon Light', (beacon[0], beacon[1], beacon[2] + 250.0), (.7, .8, 1.0), 12000, 6000, 'Archeward', ('ThresholdDock2',)).set_actor_hidden_in_game(True)
    scar(p, 'Archeward Ward Light', beacon[0], beacon[1], VIOLET, z=deck - 380.0 + 200.0)
    p.marks['Archeward deck'] = (beacon[0] - ux * 250.0, beacon[1] - uy * 250.0, deck + 96.0)
    p.marks['Archeward stair foot'] = stand_at(p, (sx + ux * 12.0) * M, (sy + uy * 12.0) * M)
    ship(p, 1, plan.ARCHE_PAD, 'ThresholdDock2')
    for k in range(6):
        a = math.radians(k * 60.0 + 30.0)
        bloom(p, 'Archeward Pad Light %d' % k, (px + math.cos(a) * 1500.0, py + math.sin(a) * 1500.0, p.g.at(px, py) + 200.0), 2000, 1600)
    for k, (level, dx, dy) in enumerate(((5, -6.0, -24.0), (3, 10.0, -30.0), (2, -18.0, -10.0), (1, 4.0, 6.0), (4, 20.0, -4.0))):
        p.enemy(level, 'Archeward Guard %d' % k, (plan.ARCHE_PAD[0] + dx) * M, (plan.ARCHE_PAD[1] + dy) * M, 1021)
    p.encounter('Archeward Guard', px, py - 1800.0, 1021, ',th_ad,', 'The Cordon at the Archeward Dock is down.')
    scar(p, 'Archeward Cordon Light', px - 800.0, py - 2200.0, RED)
    cache(p, 4, 'Archeward Cache', *cm(-8.0, 236.0))


def mast(p):
    """The Mast on its rock: the past stair up the south-west face (two flights end to end, read with Trace Reading),
    the lamp room's door closed by the Cordon's lattice (Light Step), the switch inside. Ledger's drum at the foot."""
    p.check('Mast', *cm(*plan.ROCK_STILL), 'The Mast. Its stair burned in the first battle; the Threshold remembers it.')
    foot = (plan.ROCK_TOP - 12.0) * M
    for k in range(2):
        fx, fy = plan.flight_centre(k)
        p.trace('Mast Stair %d' % (k + 1), 'SM_HN_Flight', (fx * M, fy * M, foot + 600.0 * k), plan.STAIR_BEARING + 180.0, folder='Mast')
    top = plan.ROCK_TOP * M
    mx, my = cm(*plan.MAST)
    p.mesh('The Mast', 'SM_TN_Mast', (mx, my, top - 5.0), plan.MAST_DOOR_YAW - 180.0, 1.0, 'Mast', solid=0)
    door = polar(plan.MAST, plan.MAST_DOOR_YAW, 2.5)
    p.lattice('Mast Lattice', (door[0] * M, door[1] * M, top + 25.0), plan.MAST_DOOR_YAW - 180.0, ',th_lattice,', 600.0,
              'The lattice opens as Physis steps through it as light.', (1.0, .52, .56), 'Mast')
    p.switch('Mast Lamp', (mx, my, top + 25.0), plan.MAST_DOOR_YAW, 'SM_TN_Beacon', True, None, 'Mast', Give=',th_mast,', Done=lore.MESSAGES['mast'],
             Reach=260.0)
    p.light('Mast Lamp Room', (mx, my, top + 280.0), RED, 900, 500, 'Mast', ('ThresholdScar',))
    p.light('Mast Light', (mx, my, top + 3650.0), (1.0, .9, .7), 30000, 12000, 'Mast', ('ThresholdMast',)).set_actor_hidden_in_game(True)
    p.marks['Mast stair foot'] = stand_at(p, *cm(*plan.STAIR_FOOT))
    p.marks['Mast lamp room'] = (mx, my, top + 96.0)
    dx, dy = cm(plan.STAIR_FOOT[0] - 4.0, plan.STAIR_FOOT[1] - 6.0)
    p.relic('The Ear\'s First Drum', (dx, dy, p.g.at(dx, dy) + 110.0), ',th_drum,', lore.MESSAGES['drum'], ',ledger_t,', mesh='SM_TN_Drum', scale=2.0)
    gx, gy = cm(plan.ROCK_STILL[0] + 26.0, plan.ROCK_STILL[1] + 12.0)
    for k, level in enumerate((5, 4, 1, 1)):
        a = k * 1.6
        p.enemy(level, 'Mast Guard %d' % k, gx + math.cos(a) * 700.0, gy + math.sin(a) * 700.0, 1031)
    p.encounter('Mast Guard', gx, gy, 1031, ',th_mg,', 'The Cordon at the Mast is down.')
    scar(p, 'Mast Cordon Light', gx, gy, RED)
    cache(p, 5, 'Mast Cache', *cm(plan.ROCK_STILL[0] - 20.0, plan.ROCK_STILL[1] + 26.0))


# ---------------------------------------------------------------- the Long Gallery and the Observatory

def gallery(p):
    """The Long Gallery: walls on both sides from the Concourse's road to the court, and the two lines across it in
    turn: the Picket's barricades (Settle) and the Cordon's ward-light (Dissonance)."""
    p.check('Long Gallery', *cm(*plan.GALLERY_STILL), 'The Long Gallery. The Observatory is at its end, and both lines across it.')
    x, k = plan.GALLERY_SOUTH + 6.0, 0
    while x <= plan.COURT_GATE[0] - 4.0:
        for side in (-1, 1):
            wx, wy = cm(x, side * plan.GALLERY_HALF)
            p.mesh('Gallery Wall %d %s' % (k, 'E' if side > 0 else 'W'), 'SM_TN_Wall', (wx, wy, p.g.at(wx, wy) - 30), 90.0, (1.0, 1.0, 1.0), 'Gallery')
        x += 12.0
        k += 1
    for n, gx in enumerate(plan.GALLERY_BARS):
        if n % 2 == 0:
            for j, y in enumerate((-8.0, 0.0, 8.0)):
                bx, by = cm(gx, y)
                p.barricade('Gallery Line %d %d' % (n, j), bx, by, 0.0, '', 'Gallery')
            scar(p, 'Gallery Picket Light %d' % n, *cm(gx - 4.0, 0.0), AMBER)
        else:
            px_, py_ = cm(gx, 0.0)
            p.umbra('Gallery Ward %d' % n, (px_, py_, p.g.at(px_, py_) - 100.0), 0.0, (1.5 / 6.0, 23.0 / 12.0, 6.5 / 12.0), hide=',reckoning,', folder='Gallery')
            scar(p, 'Gallery Cordon Light %d' % n, *cm(gx + 4.0, 0.0), RED)
        bloom(p, 'Gallery Lamp %d' % n, (*cm(gx + 6.0, 0.0), p.g.at(*cm(gx + 6.0, 0.0)) + 420.0), 2600, 2000)
    for k, (level, x, y) in enumerate(((12, 255.0, 3.0), (11, 252.0, -5.0), (5, 300.0, 4.0), (3, 305.0, -4.0), (12, 315.0, 2.0), (10, 318.0, -6.0),
                                       (5, 345.0, -2.0), (4, 344.0, 5.0))):
        p.enemy(level, 'Gallery Guard %d' % k, x * M, y * M, 1041)
    p.encounter('Gallery Guard', 300.0 * M, 0.0, 1041, ',th_gallery,', 'The Long Gallery is clear. The Observatory is ahead.')


WALL_SLOTS = 36


def observatory(p):
    """The Observatory's court: its ring wall with the gate open to the gallery, the Great Ear on its mount, the Listening
    Hall, the table under the Ear (shown with ,th_open,), and the Two Commands holding it."""
    cx, cy = cm(*plan.OBSERVATORY)
    radius = plan.COURT_WALL * M
    for k in range(WALL_SLOTS):
        bearing = 180.0 + (k + .5) * 360.0 / WALL_SLOTS
        if abs(((bearing - 180.0 + 180.0) % 360.0) - 180.0) < 11.0:
            continue
        b = math.radians(bearing)
        x, y = cx + math.cos(b) * radius * math.cos(math.radians(5.0)), cy + math.sin(b) * radius * math.cos(math.radians(5.0))
        p.mesh('Court Wall %d' % k, 'SM_TN_Wall', (x, y, p.g.at(x, y) - 30), bearing, (1.0, 1.02, 1.0), 'Observatory')
    p.check('Observatory', *cm(*plan.COURT_STILL), lore.QUEST_GALLERY)
    ex, ey = cm(*plan.EAR)
    ground = p.g.at(ex, ey)
    p.mesh('Great Ear Mount', 'SM_TN_EarMount', (ex, ey, ground - 10), 0.0, 1.0, 'Observatory', solid=900)
    dish = p.mesh('The Great Ear', 'SM_TN_Ear', (ex, ey, ground - 10 + 2200.0), 180.0, 1.0, 'Observatory', collide=False, tags=('ThresholdEar',))
    p.movable(dish)
    dish.set_actor_rotation(unreal.Rotator(0, 14.0, 180.0), False)
    hx, hy = cm(*plan.HALL)
    p.mesh('Listening Hall', 'SM_TN_Hall', (hx, hy, p.g.at(hx, hy) - 20), 90.0, 1.0, 'Observatory', solid=1600)
    for k in range(4):
        wx, wy = hx + (k - 1.5) * 650.0, hy + 1100.0
        bloom(p, 'Hall Window %d' % k, (wx, wy, p.g.at(wx, wy) + 300.0), 2400, 1400)
    for k, (dx, dy) in enumerate(((-14.0, -16.0), (-14.0, 16.0))):
        lx, ly = cm(plan.EAR[0] + dx, plan.EAR[1] + dy)
        bloom(p, 'Ear Floodlight %d' % k, (lx, ly, ground + 900.0), 30000, 4000)
    # The table under the Ear, with its lamps (shown once the table is laid).
    tx, ty = cm(*plan.TABLE)
    tz = p.g.at(tx, ty)
    p.mesh('The Table', 'SM_TN_Table', (tx, ty, tz - 3), 0.0, 1.0, 'Table')
    for k in range(4):
        a = math.radians(45.0 + k * 90.0)
        lamp = p.light('Table Lamp %d' % k, (tx + math.cos(a) * 900.0, ty + math.sin(a) * 900.0, tz + 380.0), STATION, 2200, 1600, 'Table', ('ThresholdTable',))
        lamp.set_actor_hidden_in_game(True)
    # The Two Commands and their guard.
    for k, (level, x, y) in enumerate(((14, 456.0, -22.0), (7, 456.0, 22.0), (12, 428.0, -32.0), (5, 428.0, 32.0), (9, 410.0, -20.0), (2, 410.0, 20.0))):
        p.enemy(level, 'Court Guard %d' % k, x * M, y * M, 1051, p.g.at(x * M, y * M))
    p.encounter('Two Commands', cx, cy, 1051, ',th_commands,', lore.MESSAGES['commands'], z=p.g.at(cx, cy))
    scar(p, 'Marshal Light', *cm(456.0, -22.0), AMBER, intensity=5000, radius=2600)
    scar(p, 'Precept Light', *cm(456.0, 22.0), RED, intensity=5000, radius=2600)
    p.relic('The Commands\' Core', (*cm(452.0, 34.0), p.g.at(*cm(452.0, 34.0)) + 115.0), ',aug_hp13,', lore.MESSAGES['heart'], ',th_commands,', heal=True,
            mesh='SM_TN_Core', scale=1.5)
    p.require('The Call', (cx, cy, p.g.at(cx, cy) + 600.0), (',th_dock1,', ',th_dock2,', ',th_mast,'), ',th_called,', lore.MESSAGES['called'])
    p.require('Table Laid', (cx, cy, p.g.at(cx, cy) + 700.0), (',th_called,', ',th_commands,'), ',th_open,', lore.MESSAGES['open'])
    for k, bearing in enumerate((90.0, 270.0)):
        b = math.radians(bearing)
        p.pickup(0, 'Court Capsule %d' % k, cx + math.cos(b) * 2600.0, cy + math.sin(b) * 2600.0, p.g.at(cx, cy))


def table(p):
    """The Reckoning's four movements: the record and the answer (spoken stages at her place), Maren at the court's
    wall (sat with until she comes back), and the echoes of 2187 round the table (Trace Reading)."""
    (cx, cy), yaw = plan.chair('Physis')
    tz = p.floor(*cm(*plan.TABLE))
    one = ('ReckoningOne', 'The Record', None, (cx, cy), yaw, '', '', '', '', '', ',th_rk1,', ',th_open,', '')
    stage = p.still(one, 'Table', show=',th_open,', hide=',th_rk1,', pages=lore.stage_pages(lore.STAGE_ONE), step=lore.STAGE_STEP, key='Reckoning1',
                    radius=260.0, z=tz)
    stage.set_editor_property('Times', stage_times('Reckoning1', lore.STAGE_ONE))
    two = ('ReckoningTwo', 'The Answer', None, (cx, cy), yaw, '', '', '', '', '', ',reckoning,', ',th_rk3,', '')
    stage = p.still(two, 'Table', show=',th_rk3,', hide=',reckoning,', pages=lore.stage_pages(lore.STAGE_TWO), step=lore.STAGE_STEP, key='Reckoning2',
                    radius=260.0, z=tz)
    stage.set_editor_property('Times', stage_times('Reckoning2', lore.STAGE_TWO))
    p.still(lore.WALL, 'Table', show=',th_rk1,', hide=',th_rk2,', key='MarenAtWall', hold=4.0, radius=320.0)
    for key, mesh, (x, y), lift, yaw_, line, token in lore.ECHOES:
        ex, ey = cm(x, y)
        p.trace('Echo ' + key, mesh, (ex, ey, p.floor(ex, ey) + (lift or 0.0)), yaw_, give=token, done=line, need=',th_rk2,', range_m=30.0, folder='Echoes')
    ox, oy = cm(lore.ECHOES[0][2][0] + 1.0, lore.ECHOES[0][2][1] + .5)
    p.trace('Echo Console', 'SM_TN_Console', (ox, oy, p.floor(ox, oy)), lore.ECHOES[0][4], need=',th_rk2,', range_m=30.0, folder='Echoes')
    p.require('The Room', (*cm(*plan.TABLE), tz + 600.0), (',th_echo1,', ',th_echo2,', ',th_echo3,'), ',th_rk3,', lore.MESSAGES['room'])
    p.marks['Table place'] = stand_at(p, *cm(cx, cy))
    p.marks['Maren at the wall'] = stand_at(p, *cm(*plan.PARAPET))


def stage_times(key, stage):
    """BP_Stilled.Times for one of the table's stages (Asteria's stage_times(), 2026-11-21): when each page starts, in
    seconds of sitting, and last when the stage ends. A voiced page lasts its recording and half a second more, a
    narration page its reading at three words a second and a second more; never less than lore.STAGE_STEP. (With one
    fixed step every new page stopped the recording still playing.)"""
    import wave
    starts, t = [], 0.0
    for k, (who, line) in enumerate(stage):
        starts.append(t)
        length = len(line.split()) / 3.0 + 1.0
        clip = ROOT / 'Art/Audio/Threshold/Voice' / (voice_name(lore.person_key(key, k)) + '.wav')
        if who and clip.exists():
            with wave.open(str(clip)) as w:
                length = w.getnframes() / float(w.getframerate()) + 0.5
        t += max(lore.STAGE_STEP, length)
    starts.append(t)
    return '|'.join('%.2f' % v for v in starts)


# ---------------------------------------------------------------- the First Night Rooms

def rooms(p):
    """The First Night Rooms: three log-plates of 2187 (one behind the Picket's barricade, Settle; one in the Cordon's
    ward-light, Dissonance; one only in the past, Trace Reading); with all three home the rooms open (Health)."""
    rx, ry = cm(*plan.ROOMS)
    floor = p.g.at(rx, ry)
    p.mesh('First Night Rooms', 'SM_TN_Rooms', (rx, ry, floor - 20), 0.0, 1.0, 'Rooms', solid=1300)
    # The Picket's plate: behind a barricade; it can be taken once the barricade is settled.
    lx, ly = rx + 1600.0, ry - 900.0
    p.barricade('Log-plate', lx - 250.0, ly, 0.0, ',th_logbar,', 'Rooms')
    p.relic('Log-plate (the Picket\'s)', (lx + 150.0, ly, p.g.at(lx, ly) + 120.0), ',th_log1,', lore.MESSAGES['log'], ',th_logbar,', mesh='SM_TN_LogPlate', scale=1.8)
    scar(p, 'Rooms Picket Light', lx, ly - 500.0, AMBER)
    # The Cordon's plate, in a shell of ward-light: the shell breaking is the plate taken.
    sx, sy = rx + 1600.0, ry + 900.0
    p.mesh('Log-plate (the Cordon\'s)', 'SM_TN_LogPlate', (sx, sy, p.g.at(sx, sy) + 120.0), 0.0, 1.8, 'Rooms', collide=False)
    p.shell('Log-plate Ward', sx, sy, None, ',th_log2,', lore.MESSAGES['log'], 3.0, .45, folder='Rooms')
    scar(p, 'Rooms Cordon Light', sx, sy + 500.0, RED)
    # The third plate, on a shelf that stands only in the past.
    tx, ty = rx + 1100.0, ry
    p.trace('Log-plate Shelf', 'SM_HN_Shelf', (tx, ty, p.g.at(tx, ty) - 5.0), 0.0, give=',th_log3,', done=lore.MESSAGES['log'], range_m=30.0, folder='Rooms')
    p.require('Log-plates', (rx, ry, floor + 800.0), (',th_log1,', ',th_log2,', ',th_log3,'), ',th_logs,', lore.MESSAGES['logs'])
    p.relic('The Observers\' Cell', (rx + 750.0, ry, floor + 115.0), ',aug_hp14,', lore.MESSAGES['cell'], ',th_logs,', heal=True, mesh='SM_TN_Core', scale=1.2)
    p.site('First Night Rooms', rx, ry, 0, ',aug_hp14,')
    p.enemy(13, 'Rooms Harrow', rx + 2400.0, ry - 2600.0, 1061)
    p.encounter('Rooms Harrow', rx + 2400.0, ry - 2600.0, 1061, ',th_harrow,', 'The Harrow is still.')
    p.enemy(6, 'Rooms Siegeframe', rx + 2600.0, ry + 2400.0, 1062)
    p.encounter('Rooms Siegeframe', rx + 2600.0, ry + 2400.0, 1062, ',th_siege,', 'The Siegeframe is still.')


def sealed(p):
    """Vaults for abilities learned elsewhere: Light Step (the Conclave) and Dissonance (Hesper) both open already."""
    for n, ((x, y), ability) in enumerate(((plan.SEALED_LIGHT, ',lightstep,'), (plan.SEALED_DISS, ',dissonance,')), 1):
        px, py = cm(x, y)
        yaw = math.degrees(math.atan2(-py, -px))
        door = p.spawn('BP_AbilitySocket', 'Sealed Vault %d' % n, (px, py, p.g.at(px, py) - 10), None, 'Sealed', Ability=ability, Give=',th_seal%d,' % n,
                       Radius=900.0, Hold=0.0, Solid=True, Message='The vault\'s seal opens.')
        door.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = p.reskin(door, 'SM_CN_VaultDoor')
        if part:
            part.set_collision_profile_name('BlockAll')
        back = turned(-420.0, 0.0, yaw)
        p.mesh('Sealed Cell %d' % n, 'SM_TN_Module1', (px + back[0], py + back[1], p.g.at(px, py) - 20), yaw, (.9, .9, .8), 'Sealed', solid=500)
        entry = lore.THRESHOLD_GATES[0]
        p.scan(entry[0], entry[1], entry[2], (px + turned(300.0, 0.0, yaw)[0], py + turned(300.0, 0.0, yaw)[1], None), True, 'Sealed')
        p.site('Sealed Vault %d' % n, px, py, 1, ',th_seal%d,' % n)
        front = turned(250.0, 0.0, yaw)
        p.relic('Sealed Vault %d Cache' % n, (px + front[0], py + front[1], p.g.at(px, py) + 110), ',th_sealgift%d,' % n,
                'The vault held an observer\'s store. Divinity +80.', ',th_seal%d,' % n, divinity=80.0, mesh='SM_AN_Cache', scale=1.5)


def lamps(p):
    """The station's lights, dark since the observers left: every lamp the level scattered gets a light at its head
    that comes on at the Reckoning (ThresholdBloom)."""
    import json
    rows = json.loads((T.ART / 'scatter.json').read_text()).get('SM_TN_Lamp', [])
    for k, row in enumerate(rows):
        a = math.radians(row[4])
        bloom(p, 'Lamp %02d' % k, (row[0] + math.cos(a) * 105.0, row[1] + math.sin(a) * 105.0, row[2] + 430.0), 2600, 1700)
    return len(rows)


# ---------------------------------------------------------------- the lines between the set pieces

SAFE = ((plan.LANDING, 55.0), (plan.LODGE, 75.0), (plan.OBSERVATORY, plan.COURT_WALL + 10.0))
PATROLS = ((1, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5))


def life(p):
    """The two lines' patrols along the roads, the Picket's on the Earthward (west) side of the station and the
    Cordon's on the Archeward (east), harder toward the Observatory. Seeded."""
    rng = random.Random(10)
    made = 0
    for row in lore.PEOPLE:
        p.solids.append((row[5][0] * M, row[5][1] * M, 450.0))
    for name, kind, half, points in plan.PATHS:
        for k, (x, y, head) in enumerate(ar.along(points, 90.0, 45.0)):
            if any(math.hypot(x - sx, y - sy) < r for (sx, sy), r in SAFE) or plan.in_cut(x, y, 10.0):
                continue
            if plan.GALLERY_SOUTH - 10.0 < x < plan.COURT_GATE[0] and abs(y) < 20.0:
                continue
            hard = min(len(PATROLS) - 1, max(0, int((x + 520.0) / 160.0)))
            levels = rng.choice(PATROLS[max(0, hard - 1):hard + 1])
            if y < -5.0 or (abs(y) <= 5.0 and k % 2 == 0):
                levels = tuple(lore.PICKET[level - 1] for level in levels)     # the Picket's ranks
            pack(p, 'Patrol %s %d' % (name, k), x * M, y * M, levels, 0, 500)
            made += 1
    p.life = {'patrols': made}


# ---------------------------------------------------------------- people

# Keys an earlier level's people already use: BP_NPC remembers a greeting as heard by ',met_<Key>,', and her flags travel with her, so
# these rows keep their own token (BP_NPC.MetKey; Tools/blueprint_logic/met_keys.py, 2026-11-29).
MET_KEYS = {'KairosDone': 'KairosDoneThreshold', 'AeonDone': 'AeonDoneThreshold', 'PetraThanks': 'PetraThanksThreshold', 'LedgerThanks': 'LedgerThanksThreshold'}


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
    npc = p.spawn('BP_NPC', 'Person ' + key, (px, py, z), None, 'People', Speaker=speaker, Key=key, MetKey=MET_KEYS.get(key, ''),
                  Pages='|'.join(wrap(page) for page in pages), Asks='|'.join(label for label, _ in topics), Starts='|'.join(str(s) for s in starts),
                  Greet=len(greeting), Show=show, Hide=hide, Give=give, Quest=quest, RewardDivinity=float(reward.get('divinity', 0.0)),
                  RewardHeal=bool(reward.get('heal', False)), Note=reward.get('note', ''), Face=kind in ('human', 'robot'), Bob=0.0)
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

ATTACHED = ('The Ear\'s First Drum', 'The Commands\' Core', 'The Observers\' Cell', 'Station Cache')


def scans(p):
    for category, title, body, (x, y, z), important in lore.THRESHOLD_SCANS:
        if title in ATTACHED:
            continue
        p.scan(category, title, body, (x * M, y * M, z), important)


def voices(p):
    for category, title, body in lore.threshold_entries() + [('Story',) + tuple(lore.ARRIVAL_LINE)]:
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
    for index, (message, (x, y), scale) in enumerate(lore.THRESHOLD_TUTORIALS):
        px, py = x * M, y * M
        p.spawn('BP_TutorialTrigger', 'Tutorial %02d' % (index + 1), (px, py, p.floor(px, py) + 160), scale, 'Tutorial', Message=message)


def sound_scape(p):
    """The station everywhere; the two lines' machines at the Cut's far rim and along the Long Gallery (faded at the
    Reckoning: tags ThresholdScar, ThresholdHush); the Ear's court."""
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
    ambient('Station', (THRESHOLD + '/Audio/S_Amb_Threshold',), (0, 0, 5000), 0, .5)
    for label, (x, y), radius in (('Lines Gallery', (300.0, 0.0), 16000), ('Lines Cut', (plan.CUT_NORTH[0] + 20.0, 20.0), 9000),
                                  ('Lines Earthward', plan.EARTH_PAD, 9000), ('Lines Archeward', plan.ARCHE_PAD, 9000)):
        ambient(label, (THRESHOLD + '/Audio/S_Amb_Lines',), (x * M, y * M, p.floor(x * M, y * M) + 400.0), radius, .7, ('ThresholdScar', 'ThresholdHush'))
    ambient('The Ear', (THRESHOLD + '/Audio/S_Amb_Ear',), (plan.EAR[0] * M, plan.EAR[1] * M, p.floor(*cm(*plan.EAR)) + 1500.0), 14000, .7)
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
    field(p)
    lodge(p)
    cut(p)
    concourse(p)
    earthward(p)
    archeward(p)
    mast(p)
    gallery(p)
    observatory(p)
    table(p)
    rooms(p)
    sealed(p)
    lamped = lamps(p)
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
            'sat_with': p.veiled, 'traces': len(p.traces), 'unset': p.unset, 'unvoiced': p.unvoiced[:20], 'unvoiced_count': len(p.unvoiced),
            'wards': len(p.unisons), 'lamps': lamped, 'ships': p.ships, 'knots_raised': raised, 'missing_assets': sorted(base.MISSING)[:60],
            'missing_count': len(base.MISSING), 'life': getattr(p, 'life', None), 'marks': {name: [round(v) for v in spot] for name, spot in p.marks.items()}}


# ---------------------------------------------------------------- the Center's sanctum current

def portal():
    """The current to the Threshold in the Center's sanctum, shown once the Averted has been sat with: a targeted spawn
    into L_CenterOfTheUniverse that replaces only its own earlier actors (labels 'Threshold Current...')."""
    base.open_level(CENTER_LEVEL)
    dirty = [pkg.get_name() for pkg in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError('unsaved changes in %s: save or discard them before threshold:portal' % ', '.join(dirty))
    actors = sub()
    removed = 0
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith('Threshold Current'):
            actors.destroy_actor(actor)
            removed += 1
    current = actors.spawn_actor_from_class(cls('BP_ThresholdCurrent'), unreal.Vector(*PORTAL))
    current.set_actor_label('Threshold Current')
    current.set_folder_path('Center/Threshold')
    props(current, Need=',averted,', Dest=1, Radius=180.0)
    back = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*RETURN))
    back.set_actor_label('Threshold Current Return')
    back.set_folder_path('Center/Threshold')
    back.set_editor_property('tags', ['ThresholdReturn'])
    arrival_off()
    base.save_level(CENTER_LEVEL)
    return {'level': CENTER_LEVEL, 'current': [round(v) for v in PORTAL], 'return': [round(v) for v in RETURN], 'removed': removed}
