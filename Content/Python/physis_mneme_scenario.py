"""Gameplay for level 15, Mneme, the Moon of the Eleven (GAME_ROADMAP.md "Level 15"; Tools/mneme/README.md is the
contract). Still Points, the witnesses' camp at the Lee, the Rift's two half bridges (Trace Reading, then Reweave),
the Stay's two Roots (the Hold on the Petrel's deck: Trace Reading, Light Step, Settle; the Ward on the Mirror:
Reweave, Dissonance, Resonance Link's flow), the Breach, the Keel's six locks in the order she learned them, the
Engine Deck and the Surety, the Heart (the stage with Roth and Serith: Sit With; then the three acts of The Weight:
BP_Weight), and the epilogue's places: Cassian's memorial on the same plain years later, the Edge and the Cosmoforms,
the way on and the five small universes. Also the strongroom and the echoes, the flag locker, caches, sealed vaults,
the Compact between the set pieces, lights, Divinity Rays, tutorials and voices. Run through `mneme:scenario` (place)
and `mneme:portal` (the Center's sanctum current).

Only BP_Weight is new. Every other piece is another level's Blueprint used as it is (BP_SettleBarrier, BP_LinkNode,
BP_Trace, BP_Weave, BP_Unison, BP_AbilitySocket, BP_Stilled, BP_Switch, BP_Requirement).

Positions are plan metres (physis_mneme_plan: x north, y east); Place's methods take centimetres. Everything placed
here is labelled 'Scene ...' in the outliner folder MnemeScene. Visibility by time: an actor tagged MnemeBefore is
hidden once ,after,; MnemeAfter shown then; MnemeEdge shown only while she is at the Edge (the Edge hangs EDGE_Z over
the plain, and a black disc under its floor hides the moon from there).

This module stands on the Threshold's scenario, loaded a second time under another name, as Eschatia's does.
"""
import importlib.util
import math
import pathlib
import random
import types

import unreal

import physis_quest_hints
import physis_story_rays

import physis_mneme_lore as lore
import physis_mneme_plan as plan
import physis_mneme_tools as T
from physis_lore import image_name, voice_name

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
_spec = importlib.util.spec_from_file_location('physis_mneme_threshold', ROOT / 'Content/Python/physis_threshold_scenario.py')
th = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(th)
ast, ar, base = th.ast, th.ar, th.base

MNEME = '/Game/Mneme'
MESHES = MNEME + '/Meshes'
VOICES = MNEME + '/Audio/Voice'
LEVEL = '/Game/Levels/L_Mneme'
CENTER_LEVEL = '/Game/Levels/L_CenterOfTheUniverse'
FOLDER = 'MnemeScene'
M = 100.0
ROSE = (1.0, .42, .55)           # the Stay's light
AMBER = (1.0, .66, .30)          # the Order's lamps (the Just's machines)
VIOLET = (.62, .42, 1.0)         # the Watch's lamps (the Vigil's machines)
LAMP = (1.0, .84, .62)           # the witnesses' lanterns: warm white
SILVER = (.80, .85, .95)         # Trace Reading
GOLD = (1.0, .86, .58)           # Reweave's pearl gold
DAY = (1.0, .93, .80)            # the memorial's lamps, years later
CHARGED_MATERIAL = MNEME + '/Materials/M_MN_Charged'
# The Center: the temple's top tier, 16 m from the Heartbloom on bearing 180 (south); she comes back 11 m out.
TEMPLE = (76000.0, 0.0)
SANCTUM = 3400.0 + 600.0
_B = math.radians(180.0)
PORTAL = (TEMPLE[0] + math.cos(_B) * 1600.0, TEMPLE[1] + math.sin(_B) * 1600.0, SANCTUM + 35.0)
RETURN = (TEMPLE[0] + math.cos(_B) * 1100.0, TEMPLE[1] + math.sin(_B) * 1100.0, SANCTUM + 120.0)
LOOKS = {'Kairos': ('/Game/Conclave/People/Kairos/BP_Kairos',), 'Maren': ('/Game/Conclave/People/Maren/BP_Maren',),
         'Roth': ('/Game/Conclave/People/Roth/BP_Roth',)}
STAND_INS = {'Roth': 'SM_XP_Roth'}       # the figure that stands in while a MetaHuman is not built
ROAM = {'CassianWaitM': 200.0, 'MarenMneme': 240.0, 'VaelunMneme': 200.0, 'CassianStone': 240.0, 'MarenAfterM': 260.0, 'VaelunAfterM': 220.0,
        'RothAfterM': 220.0, 'SerithAfterM': 220.0}
OWN = ('SM_XT_', 'SM_XN_', 'SM_XP_', 'SM_XE_', 'SM_XV_')
EDGE_Z = plan.EDGE_Z * M
HEAD = plan.HEAD_Z * M

_threshold_mesh = th.mesh_asset


def mesh_asset(name):
    """A mesh by its name alone: Mneme's own, Eschatia's (SM_Z*, its woven bridge), Fallow's, Aithra's, or another
    level's through the Threshold's lookup."""
    if name.startswith('/'):
        return base.asset(name)
    if name.startswith(OWN):
        return base.asset(MESHES + '/' + name)
    if name.startswith('SM_Z') or name in ('SM_AW_Bridge', 'SM_AW_Closestone'):
        return base.asset('/Game/Eschatia/Meshes/' + name)
    if name.startswith('SM_F'):
        return base.asset('/Game/Fallow/Meshes/' + name)
    if name.startswith('SM_K'):
        return base.asset('/Game/Aithra/Meshes/' + name)
    return _threshold_mesh(name)


base.FOLDER, base.LEVEL, base.VOICES, base.STILL_UNTIL, base.mesh_asset = FOLDER, LEVEL, VOICES, ',stay,', mesh_asset
ar.mesh_asset = ast.mesh_asset = th.mesh_asset = mesh_asset
ar.lore = types.SimpleNamespace(ARCHE_ENEMIES=lore.MNEME_ENEMIES, MESSAGES=lore.MESSAGES)
ar.ANIMALS = {}            # every enemy here is a machine or AL: a tool
ast.UMBRA_MATERIAL = CHARGED_MATERIAL
ast.VIOLET = ROSE
th.lore = lore
cm, turned, component, props, wrap, asset, cls, sub = base.cm, base.turned, base.component, base.props, base.wrap, base.asset, base.cls, base.sub
polar, heading = plan.polar, plan.heading
JUST = (1, 2, 3, 4, 5)       # rows of lore.MNEME_ENEMIES: Compact Wasp, Lancet, Burl, Palisade, Thresher (6 the Harrow)
VIGIL = (7, 8, 9, 10, 11)    # Compact Mite, Lancer, Bulwark, Hunter, Reaver (12 the Siegeframe; 13 the Surety)


def spanned(mesh, metres, axis='y'):
    """The scale that makes a mesh `metres` long along one of its axes."""
    found = mesh_asset(mesh)
    if found is None:
        return 1.0
    box = found.get_bounding_box()
    size = {'x': box.max.x - box.min.x, 'y': box.max.y - box.min.y, 'z': box.max.z - box.min.z}[axis]
    return metres * M / max(size, 1.0)


def tag(actor, *tags):
    if actor is not None:
        actor.set_editor_property('tags', list(actor.get_editor_property('tags')) + list(tags))
    return actor


def hidden(actor):
    if actor is not None:
        actor.set_actor_hidden_in_game(True)
    return actor


class Place(th.Place):
    def __init__(self, ground):
        super().__init__(ground)
        self.weaves = []
        self.voiced = set()

    def floor(self, x, y):
        return self.g.at(x, y)

    def ok(self, x, y, clear, still):
        mx, my = x / M, y / M
        if plan.rim(mx, my) > .9 or plan.near_edge(mx, my, 4.0) or plan.on_head(mx, my, 2.0):
            return False
        if any(math.hypot(x - sx, y - sy) < r + clear for sx, sy, r in self.solids):
            return False
        return not (still and any(math.hypot(x - sx, y - sy) < still for sx, sy in self.stills))

    def barricade(self, label, x, y, yaw, give='', z=None, folder='Barricades', wide=1.0):
        """BP_SettleBarrier as one of the Order's barricades (Aithra's SM_KN_Barricade, 8 m along its local y), sunk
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
        """BP_Weave (Kathodos's) with the Vigil's block-cut span (SM_AW_Bridge in /Game/Eschatia/Meshes)."""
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

    def stay_shell(self, label, x, y, z, radius_m, give, done, folder, hold=3.0):
        """BP_Unison as the Stay's light standing round (x, y): a shell `radius_m` in radius (Hesper's SM_SN_Shell)."""
        return self.shell(label, x, y, z, give, done, hold, spanned('SM_SN_Shell', 2.0 * radius_m), folder=folder)

    def wide_lattice(self, label, place, yaw, give, metres, folder, tall=1.0):
        """The Watch's lattice across a way `metres` wide (Light Step opens it for good)."""
        k = spanned('SM_CN_Lattice', metres)
        return self.lattice(label, place, yaw, give, max(700.0, metres * 60.0), lore.MESSAGES['lattice'], (1.0, k, max(1.0, tall)), folder)

    def voice(self, title, image=False):
        """One BP_LogVoice for a recorded line, once."""
        if title in self.voiced:
            return True
        found = asset(VOICES + '/' + voice_name(title), True)
        if found is None:
            self.unvoiced.append(title)
            return False
        self.voiced.add(title)
        values = dict(Title=title, Voice=found)
        if image:
            values['Image'] = asset('/Game/UI/Log/' + image_name(title), True)
        self.spawn('BP_LogVoice', 'Voice ' + title, base.VOICE_SPOT, None, 'Voices', **values)
        return True


def pack(p, label, x, y, levels, room=0, spread=700.0, z=None):
    return base.pack(p, label, x, y, levels, room, spread, z)


def cache(p, n, title, x, y, z=None):
    token = ',mn_cache%d,' % n
    z = p.floor(x, y) if z is None else z
    p.mesh('Compact Cache Stand %d' % n, 'SM_XN_Debris5', (x, y, z - 3), 20.0 * n, 1.0, 'Items', solid=70)
    p.relic('Compact Cache %d' % n, (x + 130.0, y, z + 110), token, lore.MESSAGES['cache'], divinity=40.0, mesh='SM_AN_Cache', scale=1.2)
    p.light('Cache Glow %d' % n, (x + 130.0, y, z + 160), (.55, .85, 1.0), 1300, 500, 'Items')
    p.site(title, x, y, 2, token)


def dress(p, label, rows, folder, origin=(0.0, 0.0), tags=()):
    for k, (mesh, x, y, yaw, scale, solid) in enumerate(rows):
        px, py = cm(origin[0] + x, origin[1] + y)
        p.mesh('%s %d' % (label, k), mesh, (px, py, p.g.at(px, py) - 3), yaw, scale, folder, solid=solid, tags=tags)


def scar(p, label, x, y, colour=ROSE, z=None, folder='Compact Lights', intensity=2400, radius=1400):
    """One of the Compact's lamps or of the Stay's lights: out once the Stay is undone."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 380), colour, intensity, radius, folder, ('MnemeScar',))


def lamp(p, label, x, y, z=None, folder='Lamps', intensity=1800, radius=1200, colour=LAMP, tags=('MnemeBefore',)):
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 260), colour, intensity, radius, folder, tags)


def stand_at(p, x, y, z=None):
    return (x, y, (p.floor(x, y) if z is None else z) + 96.0)


def keel_z(x):
    """The Keel's floor at plan x, cm (inside a Cleft: the stage the Cleft breaks)."""
    for a, b in plan.KEEL_CLEFTS:
        if a <= x <= b:
            return plan.keel_profile(a) * M
    return plan.keel_profile(x) * M


def stage_times(stage, key):
    """BP_Stilled.Times / BP_Weight.Times: when each page starts, in seconds, and last when the stage ends. A voiced
    page lasts its recording and half a second more; a narration page with a recording the same; one without, its
    reading at three words a second and a second more; never less than lore.STAGE_STEP."""
    import wave
    starts, t = [], 0.0
    for k, (who, line) in enumerate(stage):
        starts.append(t)
        length = len(line.split()) / 3.0 + 1.0
        clip = ROOT / 'Art/Audio/Mneme/Voice' / (voice_name(lore.person_key(key, k)) + '.wav')
        if clip.exists():
            with wave.open(str(clip)) as w:
                length = w.getnframes() / float(w.getframerate()) + 0.5
        t += max(lore.STAGE_STEP, length)
    starts.append(t)
    return '|'.join('%.2f' % v for v in starts)


def staged(p, stage, key):
    """The voices of a stage's pages."""
    for k in range(len(stage)):
        p.voice(lore.person_key(key, k))


# ---------------------------------------------------------------- south of the Rift

def landing(p):
    gx, gy = cm(*plan.LANDING)
    floor = p.g.at(gx, gy)
    p.spawn('BP_MnemeCurrent', 'Current Home', (gx, gy, floor + 25), None, 'Fall', Need='', Hide=',after,', Dest=2, Radius=180.0)
    p.solids.append((gx, gy, 500))
    p.light('Current Glow', (gx, gy, floor + 600), (1.0, .8, .45), 6000, 2400, 'Fall')
    x, y = cm(*plan.LANDING_STILL)
    p.check('The Fall', x, y, lore.QUEST_ARRIVE, 800.0)
    p.marks['Arrival'] = p.at(x, y, 120)
    p.marker('Arrival', p.marks['Arrival'], 'MnemeArrival', 'Fall')
    dress(p, 'Fall', (('SM_XN_Beacon', -10.0, -16.0, 0.0, 1.0, 40), ('SM_XN_Beacon', 18.0, 14.0, 0.0, 1.0, 40), ('SM_XN_Debris0', -16.0, 12.0, 30.0, 1.0, 200),
                      ('SM_XN_Debris3', 14.0, -12.0, 80.0, 1.0, 80)), 'Fall', plan.LANDING)
    for k, (dx, dy) in enumerate(((-10.0, -16.0), (18.0, 14.0))):
        lamp(p, 'Fall Lamp %d' % k, *cm(plan.LANDING[0] + dx, plan.LANDING[1] + dy), z=None, intensity=2200, tags=())
    cache(p, 1, 'Fall Cache', *cm(-492.0, -28.0))


def lee(p):
    """The Lee: the witnesses' camp in the lee of the Plover's hull (Cassian, Aeon, Kairos, Maren, Vaelun)."""
    p.check('The Witnesses\' Lee', *cm(*plan.LEE_STILL), 'The Lee. Cassian is at the shelters.')
    dress(p, 'Lee', (('SM_XN_Shelter', -8.0, -16.0, 20.0, 1.0, 500), ('SM_XN_Shelter', 12.0, -18.0, 100.0, 1.0, 500), ('SM_XN_Shelter', 18.0, 6.0, 200.0, 1.0, 500),
                     ('SM_XN_Crawler', -18.0, 8.0, 60.0, 1.0, 350), ('SM_XN_Debris5', 2.0, 10.0, 0.0, 1.0, 80), ('SM_XN_Debris5', 5.0, 12.0, 40.0, 1.0, 80),
                     ('SM_XN_Beacon', -4.0, 0.0, 0.0, 1.0, 40), ('SM_XN_Debris3', 10.0, 4.0, 0.0, 1.0, 80)), 'Lee', plan.LEE, tags=('MnemeBefore',))
    for k, (dx, dy) in enumerate(((-4.0, 0.0), (6.0, -10.0), (12.0, 10.0))):
        lamp(p, 'Lee Lamp %d' % k, *cm(plan.LEE[0] + dx, plan.LEE[1] + dy))
    cache(p, 2, 'Lee Cache', *cm(plan.LEE[0] - 30.0, plan.LEE[1] - 22.0))


def locker(p):
    """The Curlew's flag locker: its doorway latticed by the Watch (Light Step: ,mn_locker,), the Tern's nameplate
    inside (Cassian's request)."""
    kx, ky = cm(*plan.LOCKER)
    kz = p.g.at(kx, ky)
    yaw = -90.0
    p.mesh('Flag Locker', 'SM_XN_Locker', (kx, ky, kz - 10), yaw, 1.0, 'Locker', solid=0)
    door = (kx, ky - 300.0)
    p.lattice('Locker Lattice', (door[0], door[1], kz + 20.0), yaw, ',mn_locker,', 600.0, lore.MESSAGES['lattice'], (1.0, 1.0, 1.0), 'Locker')
    p.relic('The Tern\'s Nameplate', (kx, ky, kz + 120.0), ',mn_plate,', lore.MESSAGES['plate'], ',mn_ask_plate,', mesh='SM_XN_Plate', scale=1.6)
    p.solids.append((kx, ky, 500))
    p.marks['Locker door'] = stand_at(p, door[0], door[1] - 300.0)
    scar(p, 'Locker Lattice Light', door[0], door[1], VIOLET, intensity=1200, radius=800, folder='Locker')
    cache(p, 3, 'Curlew Cache', *cm(plan.LOCKER[0] - 26.0, plan.LOCKER[1] + 22.0))


# ---------------------------------------------------------------- the Rift

def rift(p):
    """The Rift, the map's barrier: the humans' gantry from the south lip to the pier stands only in the past (Trace
    Reading: ,mn_rift1,); the Vigil's span from the pier to the north lip is unwoven (Reweave: ,mn_rift2,)."""
    y = plan.RIFT_Y * M
    deck = plan.PLAIN_LOW * M
    p.check('The Rift', *cm(*plan.RIFT_STILL), 'The Rift. Two half bridges, and a pier between them.')
    p.trace('Rift Gantry', 'SM_XN_Gantry', (plan.GANTRY_X * M, y, deck), 0.0, give=',mn_rift1,', done=wrap(lore.MESSAGES['rift1']), range_m=40.0, folder='Rift')
    p.light('Rift Gantry Light', (plan.GANTRY_X * M, y, deck + 380.0), SILVER, 1100, 900, 'Rift')
    p.weave('Rift Span', 'SM_ZN_Bridge', (plan.SPAN_X * M, y, deck), 0.0, give=',mn_rift2,', done=lore.MESSAGES['rift2'], mark=(0.0, 0.0, 250.0), range_m=45.0,
            drift=600.0, folder='Rift')
    p.light('Rift Span Light', (plan.SPAN_X * M, y, deck + 380.0), GOLD, 1100, 900, 'Rift')
    scar(p, 'Rift Glow', -299.0 * M, y, ROSE, z=deck, intensity=5000, radius=2200, folder='Rift')
    for side, x in (('S', plan.RIFT_S - 3.0), ('N', plan.RIFT_N + 3.0)):
        for e in (-1.0, 1.0):
            px, py = x * M, y + e * 500.0
            p.mesh('Rift Beacon %s%s' % (side, 'E' if e > 0 else 'W'), 'SM_XN_Beacon', (px, py, p.g.at(px, py) - 5), 0.0, 1.0, 'Rift', solid=40)
    floor = (plan.PLAIN_LOW - plan.RIFT_DEPTH) * M
    p.marks['Rift south'] = ((plan.RIFT_S - 1.5) * M, y, deck + 96.0)
    p.marks['Rift gantry'] = (plan.GANTRY_X * M, y, deck + 96.0)
    p.marks['Rift under gantry'] = (plan.GANTRY_X * M, y, floor + 96.0)
    p.marks['Pier'] = (-299.0 * M, y, deck + 96.0)
    p.marks['Rift span'] = (plan.SPAN_X * M, y, deck + 96.0)
    p.marks['Rift north'] = ((plan.RIFT_N + 4.0) * M, y, deck + 96.0)
    p.marks['Rift floor'] = (-296.0 * M, -6000.0, floor + 96.0)
    p.marks['Rift out foot'] = ((plan.RIFT_S + 3.0) * M, (plan.RIFT_OUT[0] + 2.0) * M, floor + 96.0 + 90.0)
    p.marks['Rift out top'] = ((plan.RIFT_S + 3.0) * M, (plan.RIFT_OUT[1] + 4.0) * M, deck + 96.0)
    p.marks['Rift out south'] = ((plan.RIFT_S - 6.0) * M, (plan.RIFT_OUT[1] + 4.0) * M, deck + 96.0)
    hx, hy = cm(-262.0, -62.0)
    pack(p, 'Rift Compact', hx, hy, (1, 7, 2, 8), 1501, 700)
    p.encounter('Rift Compact', hx, hy, 1501, ',mn_g1,', 'The Compact at the Rift\'s north side is down.')
    scar(p, 'Rift Compact Light', hx, hy, AMBER)


def crossing(p):
    p.check('The Wreck Field', *cm(*plan.CROSSING_STILL), 'The Wreck Field. East, the Hold. West, the Ward. North, the Tern.')
    hx, hy = cm(-150.0, -36.0)
    pack(p, 'Field Compact', hx, hy, (3, 9, 2, 10), 1511, 700)
    p.encounter('Field Compact', hx, hy, 1511, ',mn_g2,', 'The Compact on the field is down.')
    scar(p, 'Field Compact Light', hx, hy, VIOLET)


# ---------------------------------------------------------------- the two Roots

def hold(p):
    """Root 1, the Hold: the Petrel's deck. The gangway from the bank stands only in the past (Trace Reading:
    ,mn_h_walk,); the Watch's lattice across the deck (Light Step: ,mn_h_lat,); the Order's barricade over the breaker
    (Settle: ,mn_h_wall,); the dial (,mn_root1,). The Vigil's machines guard the Just's work."""
    top = (plan.HOLD_GROUND + plan.HOLD_UP) * M
    px, py = cm(*plan.PETREL)
    p.check('The Hold', *cm(*plan.HOLD_STILL), 'The Hold. The Petrel\'s deck is above the bank.')
    p.mesh('The Petrel', 'SM_XN_PetrelDeck', (px, py, top), 0.0, 1.0, 'Hold')
    gx, gy = cm(*plan.HOLD_GANTRY)
    p.trace('Hold Gangway', 'SM_XN_Gantry', (gx, gy, top), 90.0, give=',mn_h_walk,', done=wrap(lore.MESSAGES['h_walk']), range_m=40.0, folder='Hold')
    p.light('Hold Gangway Light', (gx, gy, top + 380.0), SILVER, 1100, 900, 'Hold')
    lx, ly = cm(*plan.HOLD_LATTICE)
    p.wide_lattice('Hold Lattice', (lx, ly, top - 10.0), 90.0, ',mn_h_lat,', 16.5, 'Hold', tall=1.3)
    wx, wy = cm(*plan.HOLD_WALL)
    p.barricade('Hold Breaker', wx, wy, 90.0, ',mn_h_wall,', z=top - 10.0, folder='Hold', wide=2.05)
    bx, by = cm(*plan.HOLD_BREAKER)
    p.switch('Hold Dial', (bx, by, top), -90.0, 'SM_ZN_Dial', True, None, 'Hold', Need=',mn_h_wall,', Give=',mn_root1,',
             Denied=lore.MESSAGES['dial_wall'], Done=lore.MESSAGES['root1'], Reach=300.0)
    p.mesh('Hold Drum', 'SM_XN_Drum', (bx + 450.0, by + 250.0, top), 200.0, 1.0, 'Hold', tags=('MnemeBefore',))
    scar(p, 'Hold Drum Light', bx + 450.0, by + 250.0, ROSE, z=top + 200.0, intensity=6000, radius=2000, folder='Hold')
    p.marks['Bank foot'] = (px, (plan.BANK_RAMP[2] - 4.0) * M, plan.HOLD_GROUND * M + 96.0)
    p.marks['Bank top'] = (px, (plan.BANK[3] - 2.0) * M, top + 96.0)
    p.marks['Hold gangway'] = (gx, gy, top + 96.0)
    p.marks['Hold gap'] = (gx, gy, plan.HOLD_GROUND * M + 96.0)
    p.marks['Hold deck'] = (px, (plan.DECK[2] + 3.0) * M, top + 96.0)
    p.marks['Hold lattice'] = (lx, ly - 260.0, top + 96.0)
    p.marks['Hold between'] = (lx, ly + 500.0, top + 96.0)
    p.marks['Hold wall'] = (wx, wy - 350.0, top + 96.0)
    p.marks['Hold dial'] = (bx, by - 220.0, top + 96.0)
    ex, ey = cm(-92.0, 232.0)
    for k, (dx, dy, level) in enumerate(((0.0, 0.0, 11), (8.0, -10.0, 9), (-6.0, -14.0, 7), (12.0, 6.0, 8))):
        p.enemy(level, 'Hold Compact %d' % k, ex + dx * M, ey + dy * M, 1521)
    p.encounter('Hold Compact', ex, ey, 1521, ',mn_gh,', 'The Watch under the Hold is down.')
    scar(p, 'Hold Compact Light', ex, ey, VIOLET)
    sx, sy = cm(*plan.SIEGE)
    p.enemy(12, 'Hold Siegeframe', sx, sy, 1581)
    p.encounter('Hold Siegeframe', sx, sy, 1581, ',mn_siege,', 'The Siegeframe is still.')


def ward(p):
    """Root 2, the Ward: the Mirror. The walk from the east rim to the islet is unwoven (Reweave: ,mn_w_walk,); the
    lens's hold stands in the Stay's light (Dissonance: ,mn_w_field,); the hold itself is carried by Resonance Link
    from the islet to the hung stone and into the Ringstone on the rim (,mn_root2,). The Just's machines guard the
    Vigil's work."""
    sx, sy = plan.MIRROR
    deck = plan.MIRROR_GROUND * M
    cx, cy = cm(sx, sy)
    p.check('The Mirror', *cm(*plan.MIRROR_STILL), 'The Mirror. The Ward stands on its islet.')
    p.mesh('The Islet', 'SM_ZN_Islet', (cx, cy, (plan.MIRROR_GROUND - plan.MIRROR_DEPTH) * M - 10.0), 0.0, 1.0, 'Ward')
    bx, by = cm(sx, sy + plan.ISLET_R + 8.0)
    p.weave('Mirror Walk', 'SM_ZN_Bridge', (bx, by, deck), 90.0, give=',mn_w_walk,', done=lore.MESSAGES['w_walk'], mark=(0.0, 0.0, 250.0), range_m=45.0,
            drift=600.0, folder='Ward')
    p.light('Mirror Walk Light', (bx, by, deck + 380.0), GOLD, 1100, 900, 'Ward')
    p.mesh('Ward Lens', 'SM_ZN_Bound', (cx - 330.0, cy - 60.0, deck), 30.0, 1.0, 'Ward', tags=('MnemeBefore',))
    scar(p, 'Ward Lens Light', cx - 330.0, cy - 60.0, ROSE, z=deck + 300.0, intensity=5000, radius=1800, folder='Ward')
    hx, hy = cx + 60.0, cy - 250.0
    p.stay_shell('Ward Light', hx, hy, deck - 10.0, 3.0, ',mn_w_field,', lore.MESSAGES['w_field'], 'Ward')
    source = p.node('Ward Hold', (hx, hy, deck + 230.0), 1, 'power', need=',mn_w_field,', reach_m=70.0, range_m=75.0, folder='Ward')
    rx, ry = cm(*plan.MIRROR_RELAY)
    rz = (plan.MIRROR_GROUND + plan.RELAY_UP) * M
    p.mesh('Ward Relay Stone', 'SM_ZN_StepStone', (rx, ry, rz), 40.0, 1.0, 'Ward')
    relay = p.node('Ward Relay Knot', (rx, ry, rz + 300.0), 3, 'power', reach_m=75.0, range_m=75.0, folder='Ward')
    wx, wy = cm(*plan.MIRROR_SOCKET)
    p.mesh('The Ringstone', 'SM_AN_Obelisk', (wx + 140.0, wy, deck - 5.0), 0.0, 1.0, 'Ward', solid=120)
    socket = p.node('Ringstone Socket', (wx, wy, deck + 300.0), 2, 'power', give=',mn_root2,', done=lore.MESSAGES['root2'], range_m=75.0, folder='Ward')
    p.flow('Ward Hold', [source, relay, socket])
    p.marks['Mirror rim'] = (cx, cy + (plan.MIRROR_R + 3.0) * M, deck + 96.0)
    p.marks['Mirror walk'] = (bx, by, deck + 96.0)
    p.marks['Islet'] = (cx, cy + (plan.ISLET_R - 2.0) * M, deck + 96.0)
    p.marks['Ward edge'] = (hx, hy + 430.0, deck + 96.0)
    p.marks['Ward hold'] = (hx + 150.0, hy + 120.0, deck + 96.0)
    p.marks['Ringstone'] = (wx - 300.0, wy + 300.0, deck + 96.0)
    p.marks['Mirror floor'] = (cx + 1200.0, cy, (plan.MIRROR_GROUND - plan.MIRROR_DEPTH) * M + 150.0)
    ex, ey = cm(2.0, -214.0)
    for k, (dx, dy, level) in enumerate(((0.0, 0.0, 5), (10.0, -8.0, 3), (-6.0, 12.0, 1), (14.0, 6.0, 2), (4.0, 14.0, 4))):
        p.enemy(level, 'Ward Compact %d' % k, ex + dx * M, ey + dy * M, 1531)
    p.encounter('Ward Compact', ex, ey, 1531, ',mn_gw,', 'The Order at the Mirror is down.')
    scar(p, 'Ward Compact Light', ex, ey, AMBER)
    qx, qy = cm(*plan.HARROW)
    p.enemy(6, 'Mirror Harrow', qx, qy, 1582)
    p.encounter('Mirror Harrow', qx, qy, 1582, ',mn_harrow,', 'The Harrow is still.')


def roots(p):
    bx, by = cm(*plan.BREACH)
    p.require('The Roots', (bx - 1200.0, by, plan.PLAIN_HIGH * M + 900.0), (',mn_root1,', ',mn_root2,'), ',mn_roots,', lore.MESSAGES['roots'])


# ---------------------------------------------------------------- the Breach and the Keel

def veil(p, label, x, y, z, wide, tall, tag_, folder):
    """A hanging of the Stay's light across a way (Eschatia's SM_ZN_Veil: 6 m by 6.4), an unseen wall in it, a light."""
    p.mesh(label, 'SM_ZN_Veil', (x, y, z - 5), 0.0, (1.0, wide / 6.0, tall / 6.4), folder, tags=(tag_,))
    blocker = p.mesh(label + ' Wall', '/Engine/BasicShapes/Cube', (x, y, z + tall * 50.0), 0.0, (.4, wide * 1.02, tall),
                     folder, shadow=False, tags=(tag_,))
    hidden(blocker)
    p.light(label + ' Light', (x - 200.0, y, z + 400.0), ROSE, 5000, 1600, folder, (tag_,))


def breach(p):
    """The Breach: the Tern's stern across the Keel's foot, its opening veiled until both Roots are stilled."""
    bx, by = plan.KEEL[0][0] * M, plan.KEEL_Y * M
    floor = plan.PLAIN_HIGH * M
    p.check('The Breach', *cm(*plan.BREACH_STILL), 'The Breach. The Tern\'s keel climbs to the Stay.')
    p.mesh('The Tern\'s Stern', 'SM_XN_TernHull', (bx, by, floor), 0.0, 1.0, 'Breach')
    veil(p, 'Breach Veil', bx - 100.0, by, floor, 10.0, 9.0, 'MnemeVeil', 'Breach')
    p.marks['Breach outside'] = (bx - 1000.0, by, floor + 96.0)
    p.marks['Breach inside'] = (bx + 500.0, by, keel_z(205.0) + 96.0)
    hx, hy = cm(146.0, -44.0)
    for k, (dx, dy, level) in enumerate(((0.0, 0.0, 5), (10.0, 8.0, 11), (-8.0, 12.0, 3), (12.0, -8.0, 9), (-4.0, -12.0, 2))):
        p.enemy(level, 'Breach Compact %d' % k, hx + dx * M, hy + dy * M, 1541)
    p.encounter('Breach Compact', hx, hy, 1541, ',mn_g3,', 'The Compact at the Breach is down.')
    scar(p, 'Breach Compact Light', hx, hy, AMBER)
    cache(p, 5, 'Breach Cache', *cm(170.0, 40.0))


def keel(p):
    """The Keel: six locks, one for each ability, in the order she learned them: Settle (,mn_k1,), Light Step
    (,mn_k2,), Resonance Link (a knot over the first Cleft), Trace Reading (,mn_k4,), Dissonance (,mn_k5,), Reweave
    (,mn_k6,). The Tern's ribs stand over it; its sides are faced with her hull."""
    y = plan.KEEL_Y * M
    x0, x1 = plan.KEEL[0][0], plan.KEEL[-1][0]
    n = 0
    x = x0 + 8.0
    while x < x1 - 2.0:
        if not any(a - 1.0 < x < b + 1.0 for a, b in plan.KEEL_CLEFTS):
            p.mesh('Keel Rib %02d' % n, 'SM_XN_Rib', (x * M, y, keel_z(x)), 0.0, 1.0, 'Keel')
        n += 1
        x += 12.0
    x, n = x0 + 6.0, 0
    while x < x1:
        if not any(a - 6.0 < x < b + 6.0 for a, b in plan.KEEL_CLEFTS):
            top = max(keel_z(x - 6.0), keel_z(x + 6.0)) + 55.0
            for side, yaw in ((-1.0, 90.0), (1.0, -90.0)):
                p.mesh('Keel Wall %02d%s' % (n, 'E' if side > 0 else 'W'), 'SM_XN_HullWall', (x * M, y + side * (plan.KEEL_HALF + .95) * M, top - 900.0), yaw, 1.0, 'Keel')
        n += 1
        x += 12.0
    # 1 Settle
    bx = plan.KEEL_SETTLE_X
    p.barricade('Keel Order', bx * M, y, 0.0, ',mn_k1,', z=keel_z(bx) - 30.0, folder='Keel', wide=1.2)
    scar(p, 'Keel Order Light', bx * M, y, AMBER, z=keel_z(bx), intensity=3000, radius=1400, folder='Keel')
    p.marks['Keel foot'] = ((x0 + 5.0) * M, y, keel_z(x0 + 5.0) + 96.0)
    p.marks['Keel wall'] = ((bx - 3.5) * M, y, keel_z(bx - 3.5) + 96.0)
    # 2 Light Step
    lx = plan.KEEL_STEP_X
    p.wide_lattice('Keel Lattice', (lx * M, y, keel_z(lx) - 20.0), 0.0, ',mn_k2,', 10.5, 'Keel', tall=1.5)
    scar(p, 'Keel Lattice Light', lx * M, y, VIOLET, z=keel_z(lx), intensity=3000, radius=1400, folder='Keel')
    p.marks['Keel lattice'] = ((lx - 2.6) * M, y, keel_z(lx) + 96.0)
    p.marks['Keel between'] = ((lx + 4.0) * M, y, keel_z(lx) + 96.0)
    # 3 Resonance Link
    a, b = plan.KEEL_CLEFTS[0]
    stage = keel_z(a)
    far = p.anchor('Keel Knot', plan.KEEL_KNOT_X * M, y, stage, range_m=26.0, lift=380.0, folder='Keel')
    near = p.anchor('Keel Knot Back', (a - 3.0) * M, y, stage, range_m=26.0, lift=380.0, folder='Keel')
    p.chain('Keel', ((a - 1.5) * M, y, stage + 96.0), [far])
    p.chain('Keel back', ((b + 1.5) * M, y, stage + 96.0), [near])
    p.light('Keel Knot Light', (plan.KEEL_KNOT_X * M, y, stage + 500.0), (.45, 1.0, .6), 900, 800, 'Keel')
    p.marks['Keel lip 1'] = ((a - 1.5) * M, y, stage + 96.0)
    p.marks['Keel cleft 1'] = ((a + b) / 2.0 * M, y, plan.PLAIN_HIGH * M + 96.0)
    p.marks['Keel far 1'] = ((b + 2.0) * M, y, stage + 96.0)
    # 4 Trace Reading
    a, b = plan.KEEL_CLEFTS[1]
    stage = keel_z(a)
    p.trace('Keel Gantry', 'SM_XN_Gantry', (plan.KEEL_TRACE_X * M, y, stage), 0.0, give=',mn_k4,', done=wrap(lore.MESSAGES['k4']), range_m=40.0, folder='Keel')
    p.light('Keel Gantry Light', (plan.KEEL_TRACE_X * M, y, stage + 380.0), SILVER, 1100, 900, 'Keel')
    p.marks['Keel lip 2'] = ((a - 1.5) * M, y, stage + 96.0)
    p.marks['Keel gantry'] = (plan.KEEL_TRACE_X * M, y, stage + 96.0)
    p.marks['Keel cleft 2'] = (plan.KEEL_TRACE_X * M, y, plan.PLAIN_HIGH * M + 96.0)
    p.marks['Keel far 2'] = ((b + 2.0) * M, y, stage + 96.0)
    # 5 Dissonance
    nx = plan.KEEL_NOTE_X
    p.stay_shell('Keel Light', nx * M, y, keel_z(nx) - 10.0, 7.0, ',mn_k5,', lore.MESSAGES['k5'], 'Keel')
    scar(p, 'Keel Light Glow', nx * M, y, ROSE, z=keel_z(nx), intensity=6000, radius=2200, folder='Keel')
    p.marks['Keel light'] = ((nx - 9.3) * M, y, keel_z(nx - 9.3) + 96.0)
    p.marks['Keel past light'] = ((nx + 9.5) * M, y, keel_z(nx + 9.5) + 96.0)
    # 6 Reweave
    a, b = plan.KEEL_CLEFTS[2]
    stage = keel_z(a)
    p.weave('Keel Span', 'SM_ZN_Bridge', (plan.KEEL_WEAVE_X * M, y, stage), 0.0, give=',mn_k6,', done=lore.MESSAGES['k6'], mark=(0.0, 0.0, 250.0), range_m=45.0,
            drift=600.0, folder='Keel')
    p.light('Keel Span Light', (plan.KEEL_WEAVE_X * M, y, stage + 380.0), GOLD, 1100, 900, 'Keel')
    p.marks['Keel lip 3'] = ((a - 1.5) * M, y, stage + 96.0)
    p.marks['Keel span'] = (plan.KEEL_WEAVE_X * M, y, stage + 96.0)
    p.marks['Keel far 3'] = ((b + 2.0) * M, y, stage + 96.0)
    p.marks['Keel head'] = ((x1 + 4.0) * M, y, HEAD + 96.0)
    gx = 219.0     # on the first stage, before the barricade: nothing fights her on a Cleft's lip
    for k, (dx, dy, level) in enumerate(((0.0, -2.0, 1), (2.0, 2.0, 7), (-2.0, 1.0, 2), (3.0, -1.0, 8))):
        p.enemy(level, 'Keel Compact %d' % k, (gx + dx) * M, y + dy * M, 1551, keel_z(gx))
    p.encounter('Keel Compact', gx * M, y, 1551, ',mn_gk,', 'The Compact on the Keel is down.', z=keel_z(gx))


# ---------------------------------------------------------------- the Engine Deck and the Heart

def court(p):
    """The Engine Deck: its floor and bulwarks, the Surety (MnemeSurety) and its guard (,surety,), the Surety's Bond,
    the Heart's gate and veil (MnemeHeartVeil: gone once the Surety is down)."""
    kx, ky = cm(*plan.COURT)
    p.check('The Engine Deck', *cm(*plan.DECK_STILL), 'The Engine Deck. The Heart is beyond it.', z=HEAD)
    p.mesh('Engine Deck Floor', 'SM_XN_CourtFloor', (kx, ky, HEAD), 0.0, 1.0, 'Court')
    ring = plan.HEART_GATE[0] - plan.COURT[0]
    slots = 18
    for k in range(slots):
        bearing = k * 360.0 / slots
        off = abs(((bearing - 180.0) + 180.0) % 360.0 - 180.0)
        if off < 16.0 or abs(((bearing) + 180.0) % 360.0 - 180.0) < 12.0:
            continue        # the Keel's head (south) and the Heart's gate (north)
        b = math.radians(bearing)
        x, y = kx + math.cos(b) * ring * M, ky + math.sin(b) * ring * M
        p.mesh('Deck Bulwark %02d' % k, 'SM_XN_HullWall', (x, y, HEAD - 30), bearing + 180.0, 1.0, 'Court')
    gx, gy = cm(*plan.HEART_GATE)
    p.mesh('Heart Gate', 'SM_ZN_Gate', (gx, gy, HEAD - 20), 0.0, 1.0, 'Court')
    veil(p, 'Heart Veil', gx, gy, HEAD, 6.0, 6.4, 'MnemeHeartVeil', 'Court')
    p.marks['Heart gate outside'] = (gx - 900.0, gy, HEAD + 96.0 + 15.0)
    p.marks['Heart gate inside'] = (gx + 400.0, gy, HEAD + 96.0)
    boss = p.enemy(13, 'The Surety', kx + 400.0, ky, 1571, HEAD + 15.0)
    tag(boss, 'MnemeSurety')
    for k, (b, r, level) in enumerate(((70.0, 1900.0, 1), (290.0, 1900.0, 7), (180.0, 1500.0, 2), (0.0, 1200.0, 8))):
        a = math.radians(b)
        p.enemy(level, 'Deck Compact %d' % k, kx + math.cos(a) * r, ky + math.sin(a) * r, 1571, HEAD + 15.0)
    p.encounter('The Surety', kx, ky, 1571, ',surety,', lore.MESSAGES['surety'], lore.QUEST_SIT, z=HEAD + 15.0)
    p.relic('The Surety\'s Bond', (kx + 300.0, ky + 1300.0, HEAD + 130.0), ',aug_hp24,', lore.MESSAGES['bond'], ',surety,', heal=True, mesh='SM_XN_Bond', scale=1.6)
    for k, (dx, dy) in enumerate(((-24.0, -12.0), (-24.0, 12.0), (20.0, -18.0), (20.0, 18.0))):
        px, py = kx + dx * M, ky + dy * M
        p.mesh('Deck Beacon %d' % k, 'SM_XN_Beacon', (px, py, HEAD), 0.0, 1.0, 'Court', solid=40)
        scar(p, 'Deck Beacon Light %d' % k, px, py, ROSE if k > 1 else AMBER, z=HEAD + 200.0, intensity=1800, radius=1200, folder='Court')
    p.marks['Court'] = (kx - 2200.0, ky + 600.0, HEAD + 96.0 + 15.0)
    p.marks['Court seat'] = (kx + 200.0, ky + 500.0, HEAD + 96.0 + 15.0)


def heart(p):
    """The Heart: the Stay; the stage where she sits with Roth and Serith together (BP_Stilled, shown at ,surety,: the
    last line gives ,mn_sat,); then the three acts of The Weight (BP_Weight): Roth and Serith in either order, then
    the others, through the Stay."""
    hx, hy = cm(*plan.HEART)
    p.mesh('The Stay', 'SM_XN_Stay', (hx, hy, HEAD - 5.0), 180.0, 1.0, 'Heart', tags=('MnemeBefore',))
    scar(p, 'Stay Light', hx, hy, ROSE, z=HEAD + 600.0, intensity=12000, radius=3600, folder='Heart')
    p.solids.append((hx, hy, 500))
    row = (lore.STAGE_KEY, 'Roth', '', lore.SEAT, 0.0, '', 'human', '', '', '', ',mn_sat,', ',surety,', lore.MESSAGES.get('stage_wait', ''))
    stage = p.still(row, 'Heart', show=',surety,', hide=',mn_sat,', pages=lore.stage_pages(), step=lore.STAGE_STEP, key=lore.STAGE_KEY, hold=4.0,
                    radius=380.0, z=HEAD, done='')
    stage.set_editor_property('Times', stage_times(lore.STAGE, lore.STAGE_KEY))
    staged(p, lore.STAGE, lore.STAGE_KEY)
    sx, sy = cm(*lore.SEAT)
    p.mesh('Heart Seat', 'SM_XN_Debris5', (sx - 60.0, sy, HEAD - 3), 0.0, 1.0, 'Heart', solid=0, tags=('MnemeBefore',))
    p.marks['Seat'] = (sx - 140.0, sy, HEAD + 96.0)
    acts = (('Roth', plan.ROTH_SPOT, ',mn_sat,', ',mn_roth,', 'weight_wait', 330.0), ('Serith', plan.SERITH_SPOT, ',mn_sat,', ',mn_serith,', 'weight_wait', 330.0),
            ('Others', plan.OTHERS, ',mn_both,', ',mn_all,', 'weight_others_wait', 520.0))
    p.weights = {}
    for name, (x, y), need, give, denied, radius in acts:
        key, lines = lore.WEIGHT[name]
        act = p.spawn('BP_Weight', 'Weight ' + name, (x * M, y * M, HEAD + 100.0), None, 'Heart', Show=',mn_sat,', Hide=give, Need=need, Give=give,
                      Denied=wrap(lore.MESSAGES[denied]), Key=key, Pages='|'.join(wrap(page) for page in lore.weight_pages(name)),
                      Times=stage_times(lines, key), Radius=radius, Fall=2.0)
        staged(p, lines, key)
        p.weights[name] = give
    p.marks['Weight Roth'] = (plan.ROTH_SPOT[0] * M - 200.0, plan.ROTH_SPOT[1] * M - 60.0, HEAD + 96.0)
    p.marks['Weight Serith'] = (plan.SERITH_SPOT[0] * M - 200.0, plan.SERITH_SPOT[1] * M + 60.0, HEAD + 96.0)
    p.marks['Weight Others'] = (plan.OTHERS[0] * M - 420.0, plan.OTHERS[1] * M, HEAD + 96.0)


# ---------------------------------------------------------------- the epilogue

def memorial(p):
    """Years later: Cassian's memorial on the field. Ten stones stand (MnemeAfter); the Tern's lies on its sledge until
    she sets it by hand with him (BP_Switch, Need ,mn_cassian_m,: ,mn_stone,; MnemeSledge then MnemeStone); then a
    current stands in the ring's middle (to the Edge)."""
    mx, my = cm(*plan.MEMORIAL)
    ground = p.g.at(mx, my)
    p.check('The Field', *cm(plan.MEMORIAL_ARRIVE[0] - 14.0, plan.MEMORIAL_ARRIVE[1] - 10.0), 'The Field, in the middle of the eleven.')
    spot = cm(*plan.MEMORIAL_ARRIVE)
    p.marks['Memorial'] = p.at(spot[0], spot[1], 120)
    p.marker('Memorial', p.marks['Memorial'], 'MnemeMemorialSpot', 'Memorial')
    for name, x, y, yaw in plan.memorial_stones():
        px, py = cm(x, y)
        last = name == 'Tern'
        stone = p.mesh('Memorial Stone ' + name, 'SM_XN_Stone', (px, py, p.g.at(px, py) - 5), yaw, 1.0, 'Memorial', solid=90,
                       tags=('MnemeStone' if last else 'MnemeAfter',))
        hidden(stone)
        if last:
            a = math.radians(yaw)
            sx, sy = px + math.cos(a) * 500.0, py + math.sin(a) * 500.0
            hidden(p.mesh('Last Stone Sledge', 'SM_XN_Sledge', (sx, sy, p.g.at(sx, sy) - 3), yaw + 90.0, 1.0, 'Memorial', solid=0, tags=('MnemeSledge',)))
            hidden(p.mesh('Last Stone Lying', 'SM_XN_Stone', (sx, sy, p.g.at(sx, sy) + 70.0), yaw + 90.0, 1.0, 'Memorial', collide=False, tags=('MnemeSledge',)))
            tx, ty = px + math.cos(a) * 260.0, py + math.sin(a) * 260.0 + 160.0
            switch = p.switch('Last Stone', (tx, ty, p.g.at(tx, ty)), yaw, 'SM_XN_Tools', False, None, 'Memorial', Need=',mn_cassian_m,', Give=',mn_stone,',
                              Denied=lore.MESSAGES['stone_wait'], Done=lore.MESSAGES['stone'], Reach=340.0)
            hidden(tag(switch, 'MnemeAfter'))
            p.marks['Last stone'] = (tx + math.cos(a) * 200.0, ty + math.sin(a) * 200.0, p.g.at(tx, ty) + 96.0)
    for k, b in enumerate((315.0, 45.0, 135.0, 225.0)):
        lx, ly = polar(plan.MEMORIAL, b, plan.MEMORIAL_R + 6.0)
        hidden(p.mesh('Memorial Lantern %d' % k, 'SM_AN_Lantern', (lx * M, ly * M, p.g.at(lx * M, ly * M) - 5), 0.0, 1.0, 'Memorial', solid=30, tags=('MnemeAfter',)))
        hidden(lamp(p, 'Memorial Lamp %d' % k, lx * M, ly * M, colour=DAY, intensity=1200, tags=('MnemeAfter',)))
    p.spawn('BP_MnemeCurrent', 'Current Edge', (mx, my, ground + 25), None, 'Memorial', Need=',mn_stone,', Hide=',mn_edge_gone,', Dest=3, Radius=180.0)
    hidden(p.light('Edge Current Glow', (mx, my, ground + 600), (1.0, .8, .45), 6000, 2400, 'Memorial', ('MnemeStone',)))
    p.marks['Memorial middle'] = (mx - 600.0, my, ground + 96.0)


def edge(p):
    """The Edge: its floor (EDGE_Z over the plain), a black disc under it that hides the moon, the Cosmoforms, the
    stage before them (BP_Stilled, narration: gives ,mn_shown,), the way on (closed until then: MnemeWay), and along
    it the five places where she makes a small universe (BP_Switch, each needing the one before; the universes are
    MnemeCosmos1..5, grown by the director)."""
    z0 = EDGE_Z
    hidden(p.mesh('Edge Floor', 'SM_XN_EdgeFloor', (plan.EDGE[0] * M, plan.EDGE[1] * M, z0), 0.0, 1.0, 'Edge', shadow=False, tags=('MnemeEdge',)))
    under = p.mesh('Edge Under', '/Engine/BasicShapes/Cylinder', (0.0, 0.0, z0 - 900.0), 0.0, (12000.0, 12000.0, .1), 'Edge', collide=False, shadow=False,
                   tags=('MnemeEdge',))
    if under is not None:
        black = asset(MNEME + '/Materials/M_MN_Void', True)
        if black is not None:
            under.static_mesh_component.set_material(0, black)
        hidden(under)
    spot = cm(*plan.EDGE_ARRIVE)
    p.marks['Edge'] = (spot[0], spot[1], z0 + 120.0)
    p.marker('Edge', p.marks['Edge'], 'MnemeEdgeSpot', 'Edge')
    back = p.spawn('BP_MnemeCurrent', 'Current Memorial', (spot[0] - 2500.0, spot[1], z0 + 25.0), None, 'Edge', Need=',physis_done,', Hide='', Dest=4, Radius=180.0)
    tints = ((.55, .80, 1.0), (1.0, .82, .55), (.70, 1.0, .82), (.92, .66, 1.0), (1.0, .96, .90))
    for k, (x, y, height) in enumerate(plan.COSMOFORMS):
        form = p.mesh('Cosmoform %d' % k, 'SM_XP_Cosmoform%d' % k, (x * M, y * M, z0 - 1500.0), heading((x, y), plan.EDGE_SEAT), 1.0, 'Edge', collide=False,
                      shadow=False, tags=('MnemeEdge',))
        if form is not None:
            part = form.static_mesh_component
            part.set_mobility(unreal.ComponentMobility.MOVABLE)
            for i, v in enumerate(tints[k]):
                part.set_default_custom_primitive_data_float(i, v)
            hidden(form)
        hidden(p.light('Cosmoform Light %d' % k, (x * M * .8, y * M * .8, z0 + 900.0), tints[k], 9000, 6000, 'Edge', ('MnemeEdge',)))
    row = (lore.EDGE_KEY, '', '', plan.EDGE_SEAT, 0.0, '', '', '', '', '', ',mn_shown,', ',mn_edge,', '')
    stage = p.still(row, 'Edge', show=',mn_edge,', hide=',mn_shown,', pages=lore.edge_pages(), step=lore.STAGE_STEP, key=lore.EDGE_KEY, hold=4.0,
                    radius=600.0, z=z0, done='')
    stage.set_editor_property('Times', stage_times(lore.EDGE_STAGE, lore.EDGE_KEY))
    staged(p, lore.EDGE_STAGE, lore.EDGE_KEY)
    p.marks['Edge seat'] = (plan.EDGE_SEAT[0] * M - 200.0, plan.EDGE_SEAT[1] * M, z0 + 96.0)
    wx, wy = plan.BETWEEN[0] * M, plan.BETWEEN[1] * M
    way = p.mesh('Way Wall', '/Engine/BasicShapes/Cube', (wx, wy, z0 + 400.0), 0.0, (.4, 14.0, 8.0), 'Edge', shadow=False, tags=('MnemeWay',))
    hidden(way)
    p.marks['Way'] = (wx - 600.0, wy, z0 + 96.0)
    p.marks['Way open'] = (wx + 600.0, wy, z0 + 96.0)
    need = ',mn_shown,'
    for k, (x, y) in enumerate(plan.MAKES, 1):
        give = ',mn_made%d,' % k
        side = -1.0 if k % 2 else 1.0
        sw = p.switch('Make %d' % k, (x * M, y * M, z0 + 90.0), 180.0, 'SM_XN_Cosmos', False, (.12, .12, .12), 'Edge', Need=need, Give=give,
                      Denied=lore.MESSAGES.get('make_wait', ''), Done=lore.MESSAGES['made%d' % k], Reach=360.0)
        hidden(tag(sw, 'MnemeEdge'))
        cosmos = p.mesh('Cosmos %d' % k, 'SM_XN_Cosmos', (x * M + 150.0, y * M + side * 260.0, z0 + 170.0), 40.0 * k, .02, 'Edge', collide=False, shadow=False,
                        tags=('MnemeCosmos%d' % k,))
        if cosmos is not None:
            part = cosmos.static_mesh_component
            part.set_mobility(unreal.ComponentMobility.MOVABLE)
            for i, v in enumerate(tints[k - 1]):
                part.set_default_custom_primitive_data_float(i, v)
            part.set_default_custom_primitive_data_float(3, float(k))
            hidden(cosmos)
        hidden(p.light('Cosmos Light %d' % k, (x * M + 150.0, y * M + side * 260.0, z0 + 170.0), tints[k - 1], 2600, 1500, 'Edge', ('MnemeCosmos%d' % k,)))
        p.marks['Make %d' % k] = (x * M - 180.0, y * M, z0 + 96.0)
        need = give


# ---------------------------------------------------------------- the strongroom, the echoes, sealed vaults

def rollroom(p):
    """The Albatross's strongroom: the fleet's three echoes (Trace Reading: ,mn_echo1-3,), the requirement of all
    three (,mn_record,) that takes the door away, the Roll inside (Health)."""
    bx, by = cm(*plan.ROLLROOM)
    ground = p.g.at(bx, by)
    p.mesh('The Strongroom', 'SM_XN_Rollroom', (bx, by, ground - 20), -90.0, 1.0, 'Roll', solid=700)
    door = (bx, by - 500.0)
    p.mesh('Strongroom Door', 'SM_XN_RollDoor', (door[0], door[1], ground - 10), -90.0, 1.0, 'Roll', tags=('MnemeRoll',))
    p.relic('The Roll', (bx, by - 330.0, ground + 130.0), ',aug_hp23,', lore.MESSAGES['roll'], ',mn_record,', heal=True, mesh='SM_XN_Roll', scale=1.6)
    p.site('The Roll', bx, by, 0, ',aug_hp23,')
    p.light('Roll Light', (bx, by - 800.0, ground + 380.0), SILVER, 900, 700, 'Roll')
    p.marks['Roll door'] = (bx, by - 900.0, p.g.at(bx, by - 900.0) + 96.0)
    for key, mesh, (x, y), _z, yaw, text, token in lore.ECHOES:
        ex, ey = cm(x, y)
        p.trace('Echo ' + key, mesh, (ex, ey, p.g.at(ex, ey)), yaw, give=token, done=wrap(text), range_m=12.0, folder='Echoes')
        p.light('Echo Light ' + key, (ex, ey, p.g.at(ex, ey) + 400.0), SILVER, 900, 600, 'Echoes')
        p.marks['Echo ' + key] = stand_at(p, ex + 300.0, ey + 300.0)
    p.require('Fleet Record', (bx, by, ground + 900.0), (',mn_echo1,', ',mn_echo2,', ',mn_echo3,'), ',mn_record,', lore.MESSAGES['record'])
    cache(p, 4, 'Albatross Cache', *cm(plan.ROLLROOM[0] + 22.0, plan.ROLLROOM[1] - 26.0))


def sealed(p):
    """Vaults for abilities learned elsewhere: Resonance Link (the Grove) and Dissonance (Hesper) both open already."""
    for n, ((x, y), ability) in enumerate(((plan.SEALED_LINK, ',resonance,'), (plan.SEALED_NOTE, ',dissonance,')), 1):
        px, py = cm(x, y)
        yaw = plan.heading((x, y), plan.LEE if n == 1 else (70.0, -8.0))
        door = p.spawn('BP_AbilitySocket', 'Sealed Vault %d' % n, (px, py, p.g.at(px, py) - 10), None, 'Sealed', Ability=ability, Give=',mn_seal%d,' % n,
                       Radius=900.0, Hold=0.0, Solid=True, Message='The vault\'s seal opens.')
        door.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = p.reskin(door, 'SM_AN_VaultDoor')
        if part:
            part.set_collision_profile_name('BlockAll')
        for side in (-1.0, 1.0):
            off = turned(-120.0, side * 420.0, yaw)
            p.mesh('Sealed Column %d%s' % (n, 'E' if side > 0 else 'W'), 'SM_AN_Column', (px + off[0], py + off[1], p.g.at(px, py) - 10), yaw, 1.0, 'Sealed', solid=80)
        entry = lore.MNEME_GATES[0]
        p.scan(entry[0], entry[1], entry[2], (px + turned(300.0, 0.0, yaw)[0], py + turned(300.0, 0.0, yaw)[1], None), True, 'Sealed')
        p.site('Sealed Vault %d' % n, px, py, 1, ',mn_seal%d,' % n)
        front = turned(250.0, 0.0, yaw)
        p.relic('Sealed Vault %d Cache' % n, (px + front[0], py + front[1], p.g.at(px, py) + 110), ',mn_sealgift%d,' % n,
                'The vault held the Compact\'s store. Divinity +80.', ',mn_seal%d,' % n, divinity=80.0, mesh='SM_AN_Cache', scale=1.5)


# ---------------------------------------------------------------- the Compact between the set pieces

SAFE = ((plan.CROSSING, 46.0), (plan.MEMORIAL, 44.0), (plan.HOLD_STILL, 40.0), (plan.MIRROR_STILL, 40.0), (plan.PETREL, 50.0), (plan.MIRROR, 46.0),
        (plan.ROLLROOM, 34.0), (plan.BREACH, 46.0), (plan.SEALED_NOTE, 26.0), (plan.SIEGE, 40.0), (plan.HARROW, 40.0))
PATROLS = ((1, 7), (2, 8), (1, 8, 3), (9, 2, 7), (4, 10), (5, 9, 1), (11, 3, 7))


def life(p):
    """The Compact's patrols along the road and the tracks north of the Rift, the Just's and the Vigil's machines in
    one pack, harder toward the Tern; none south of the Rift, none on the Keel. Seeded."""
    rng = random.Random(15)
    made = 0
    for row in lore.PEOPLE:
        p.solids.append((row[5][0] * M, row[5][1] * M, 450.0))
    for name, kind, half, points in plan.PATHS:
        for k, (x, y, head) in enumerate(ar.along(points, 85.0, 45.0)):
            if x < plan.RIFT_N + 30.0 or x > plan.KEEL[0][0] - 30.0 or any(math.hypot(x - sx, y - sy) < r for (sx, sy), r in SAFE) \
                    or plan.near_edge(x, y, 10.0):
                continue
            hard = min(len(PATROLS) - 1, max(0, int((x - plan.RIFT_N) / 80.0)))
            levels = rng.choice(PATROLS[max(0, hard - 1):hard + 2])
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
    built = None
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
        figure = mesh_asset(STAND_INS.get(mesh, mesh))
        if shape and figure:
            shape.set_static_mesh(figure)
            shown = figure.get_name()
    p.people.append((key, shown))
    for k in range(len(pages)):
        p.voice(lore.person_key(key, k))
    return npc


def people(p):
    p.people = []
    for row in lore.PEOPLE:
        person(p, row)


# ---------------------------------------------------------------- passes

ATTACHED = ('The Surety\'s Bond', 'The Roll', 'The Tern\'s Nameplate', 'Compact Cache')


def scans(p):
    for category, title, body, (x, y, z), important in lore.MNEME_SCANS:
        if title in ATTACHED:
            continue
        p.scan(category, title, body, (x * M, y * M, z), important)


def voices(p):
    for category, title, body in lore.mneme_entries() + [('Story',) + tuple(lore.ARRIVAL_LINE)]:
        p.voice(title, image=True)
    for title, text, speaker, kind in lore.voiced_lines():
        p.voice(title)
    for stage, key in ((lore.YEARS, lore.YEARS_KEY), (lore.CLOSING, lore.CLOSING_KEY)):
        staged(p, stage, key)


def tutorials(p):
    for index, (message, (x, y), scale) in enumerate(lore.MNEME_TUTORIALS):
        px, py = x * M, y * M
        p.spawn('BP_TutorialTrigger', 'Tutorial %02d' % (index + 1), (px, py, p.floor(px, py) + 160), scale, 'Tutorial', Message=message)


def sound_scape(p):
    """The moon's near silence everywhere until the years pass (MnemeIceSound); the Stay's hum at the Rift, the two
    Roots, the Keel and the Stay (faded when it is undone: MnemeHush); the living plain, silent until ,after,
    (MnemeAfterSound: not auto-activated, the director fades it in); the Edge's tone (MnemeEdgeSound, the same)."""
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
    A = MNEME + '/Audio/'
    ambient('Ice', (A + 'S_Bed_MnemeIce',), (0, 0, 5000), 0, .5, ('MnemeIceSound',))
    for label, (x, y), radius, z in (('Rift', (-299.0, plan.RIFT_Y), 7000, plan.PLAIN_LOW * M), ('Hold', plan.HOLD_BREAKER, 8000, (plan.HOLD_GROUND + plan.HOLD_UP) * M),
                                     ('Ward', plan.MIRROR, 8000, plan.MIRROR_GROUND * M), ('Keel', (plan.KEEL_NOTE_X, 0.0), 8000, 48.0 * M),
                                     ('Stay', plan.HEART, 12000, HEAD)):
        ambient(label, (A + 'S_Bed_MnemeStay',), (x * M, y * M, z + 400.0), radius, .7, ('MnemeScar', 'MnemeHush'))
    ambient('After', (A + 'S_Bed_MnemeAfter',), (0, 0, 5000), 0, .6, ('MnemeAfterSound',), auto=False)
    ambient('Weight', (A + 'S_WeightHold',), (0, 0, 5000), 0, .5, ('MnemeWeightSound',), auto=False)
    ambient('Edge', (A + 'S_Bed_MnemeEdge',), (0, 0, EDGE_Z), 0, .6, ('MnemeEdgeSound',), auto=False)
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
    p.people, p.unvoiced = [], []
    landing(p)
    lee(p)
    locker(p)
    rift(p)
    crossing(p)
    hold(p)
    ward(p)
    roots(p)
    breach(p)
    keel(p)
    court(p)
    heart(p)
    memorial(p)
    edge(p)
    rollroom(p)
    sealed(p)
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
            'traces': len(p.traces), 'weaves': p.weaves, 'unset': p.unset, 'unvoiced': p.unvoiced[:30], 'weights': p.weights,
            'unvoiced_count': len(p.unvoiced), 'wards': len(p.unisons), 'knots_raised': raised, 'missing_assets': sorted(base.MISSING)[:60],
            'missing_count': len(base.MISSING), 'life': getattr(p, 'life', None), 'marks': {name: [round(v) for v in spot] for name, spot in p.marks.items()}}


# ---------------------------------------------------------------- the Center's sanctum current

def portal():
    """The current to Mneme in the Center's sanctum, shown once Eschatia's Pale is drawn in: a targeted spawn into
    L_CenterOfTheUniverse that replaces only its own earlier actors (labels 'Mneme Current...')."""
    base.open_level(CENTER_LEVEL)
    dirty = [pkg.get_name() for pkg in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError('unsaved changes in %s: save or discard them before mneme:portal' % ', '.join(dirty))
    actors = sub()
    removed = 0
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith('Mneme Current'):
            actors.destroy_actor(actor)
            removed += 1
    current = actors.spawn_actor_from_class(cls('BP_MnemeCurrent'), unreal.Vector(*PORTAL))
    current.set_actor_label('Mneme Current')
    current.set_folder_path('Center/Mneme')
    props(current, Need=',pale,', Hide='', Dest=1, Radius=180.0)
    back = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*RETURN))
    back.set_actor_label('Mneme Current Return')
    back.set_folder_path('Center/Mneme')
    back.set_editor_property('tags', ['MnemeReturn'])
    arrival_off()
    base.save_level(CENTER_LEVEL)
    return {'level': CENTER_LEVEL, 'current': [round(v) for v in PORTAL], 'return': [round(v) for v in RETURN], 'removed': removed}
