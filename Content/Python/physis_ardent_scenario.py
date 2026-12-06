"""Gameplay for level 11, Ardent, the Burning Plain (GAME_ROADMAP.md "Level 11"). Still Points, the people and Calder's
loudspeakers, the Rent (the Salt Road rewoven across it for a while), the three Draws (the Pan Draw: Trace Reading over
the sinkhole, Settle, the valve; the Quarry Draw: the forced field and Dissonance, the valve, the conveyor's stair
rewoven to climb out; the Yard Draw: the shed's lattice and Light Step, the flow carried by Resonance Link to the old
well), the Mirror Field, the Works' gate, the Forge and the Crucible in the beam, the tower's climb (Settle, Trace
Reading, Light Step, Resonance Link, Dissonance), the Crown's four drives, the lift, the control room and Calder's
stage (Sit With), the Boathouse and the lake's echoes, caches, sealed vaults, the Kiln Guard by region, the scar and
bloom lights, Divinity Rays, tutorials and voices. Run through `ardent:scenario` (place) and `ardent:portal` (the
Center's sanctum current).

Ardent teaches nothing new: every lock in it is an ability learned elsewhere, and every piece that plays it is another
level's Blueprint, used as it is: BP_SettleBarrier and BP_LinkNode (the Grove's), BP_Trace (Halcyon's), BP_Weave
(Kathodos's, here with Ardent's own block-cut meshes, SM_AW_RoadDeck and SM_AW_QuarryStair), BP_Unison (Hesper's, worn
as the Draw's forced field, M_AD_Forced), BP_AbilitySocket (the Conclave's lattice), BP_Stilled (Morrow's: Calder's
stage), BP_Platform (the lift), BP_Hazard (the beam's pit), BP_Switch (the valves), BP_Requirement.

Positions are plan metres (physis_ardent_plan: x north, y east); Place's methods take centimetres. Everything placed
here is labelled 'Scene ...' in the outliner folder ArdentScene (the level build owns the folder Ardent).

Progress tokens (BP_Physis Flags):
  ,ardent, ,at_ardent,  arrived / saves load here     ,marr_a,  Marr met     ,ad_rent,  the Rent first crossed
  ,ad_panbar, ,ad_draw1,  the Pan Draw's barricade, its valve     ,ad_qfield, ,ad_draw2,  the Quarry Draw's field, its valve
  ,ad_qstair,  the quarry's stair rewoven     ,ad_shed, ,ad_draw3,  the shed's lattice, the Yard Draw's flow delivered
  ,ad_gate,  all three: the gate fails     ,ad_forge,  the Crucible seen mending in the beam     ,ad_tbar, ,ad_tlat, ,ad_tfield,
  the tower's barricade, lattice and forced field     ,ad_crown,  the four drives stopped     ,crucible,  the Crucible falls
  ,kiln,  Calder lets go (Still Point travel: ,travel,)     ,ardent_done,  Marr's reward
  side requests ,petra_a, ,ad_echo1-3, ,ad_lake, ,tally_a, ,ad_signal, ,ad_waybill,;  caches ,ad_cache1-5,;  seals ,ad_seal1-2,
  augmentations ,aug_hp15, (the Regatta Bell) ,aug_hp16, (the Crucible's Heart)
Encounter rooms 1101-1199. Tags for BP_ArdentDirector: ArdentScar (hidden once the Kiln stops: the aimed mirrors, the
Kiln Guard's and the forced lights, the brine), ArdentBloom (shown then: the stowed mirrors, the pool, the road across
the Rent), ArdentGate (the gate's doors, hidden at ,ad_gate,), ArdentBeam (the beam and its light, hidden at ,ad_crown,),
ArdentControl (the control room's door, hidden at ,crucible,), ArdentLake (the boathouse's doors, hidden at ,ad_lake,),
ArdentWater (the Pan's water, which the director raises), ArdentCrucible (the Crucible, which the beam mends),
ArdentHush (the Kiln's sound, faded at ,kiln,), ArdentWaterSound (the water's sound, faded in then). Markers: TargetPoint
tags ArdentArrival (here) and ArdentReturn (in the Center).

This module stands on the Threshold's scenario (its Place with traces, shells, lattices and stilled stages), loaded a
second time under another name, which stands on Asteria's, Arche's and the Grove's; Ardent's folder, meshes, voices,
enemies and Still Point rule are put in their globals. No animals live at Ardent.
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

import physis_ardent_lore as lore
import physis_ardent_plan as plan
import physis_ardent_tools as T
from physis_lore import image_name, voice_name

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
_spec = importlib.util.spec_from_file_location('physis_ardent_threshold', ROOT / 'Content/Python/physis_threshold_scenario.py')
th = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(th)
ast, ar, base = th.ast, th.ar, th.base

ARDENT = '/Game/Ardent'
MESHES = ARDENT + '/Meshes'
VOICES = ARDENT + '/Audio/Voice'
LEVEL = '/Game/Levels/L_Ardent'
CENTER_LEVEL = '/Game/Levels/L_CenterOfTheUniverse'
FOLDER = 'ArdentScene'
M = 100.0
AMBER = (1.0, .62, .18)
FORCED = (1.0, .10, .38)
WHITE = (1.0, .96, .88)
LAMP = (1.0, .85, .65)
SILVER = (.80, .85, .95)
FORCED_MATERIAL = ARDENT + '/Materials/M_AD_Forced'
STEEL_LOOK = ARDENT + '/Materials/MI_AD_Steel'
# The Center: the temple's top tier, 16 m from the Heartbloom on bearing 157.5 (south-south-east: between Morrow's
# current, south-east, and the sanctum's Still Point, south); she comes back 11 m out on the same bearing.
TEMPLE = (76000.0, 0.0)
SANCTUM = 3400.0 + 600.0
_B = math.radians(157.5)
PORTAL = (TEMPLE[0] + math.cos(_B) * 1600.0, TEMPLE[1] + math.sin(_B) * 1600.0, SANCTUM + 35.0)
RETURN = (TEMPLE[0] + math.cos(_B) * 1100.0, TEMPLE[1] + math.sin(_B) * 1100.0, SANCTUM + 120.0)
LOOKS = {'Marr': ('/Game/Conclave/People/Marr/BP_Marr',), 'Petra': ('/Game/Conclave/People/Petra/BP_Petra',),
         'Calder': ('/Game/Conclave/People/Calder/BP_Calder',)}
# Who walks about, and how far from where they stand (cm): BP_NPC's own Roam, which wins over the plan baked into
# BP_NPC (Tools/blueprint_logic/smooth_logic.py ROAMERS, keyed by level and row). Tally and the loudspeakers stay;
# Calder stays at the console.
ROAM = {'MarrA': 280.0, 'MarrWait': 280.0, 'PetraA': 260.0, 'PetraLake': 260.0, 'CalderDone': 220.0, 'MarrKiln': 220.0}


_threshold_mesh = th.mesh_asset


def mesh_asset(name):
    """A mesh by its name alone: Ardent's own (SM_D[TNPE]_, its woven SM_AW_RoadDeck and SM_AW_QuarryStair), or another
    level's through the Threshold's lookup."""
    if name.startswith('/'):
        return base.asset(name)
    if name.startswith(('SM_DT_', 'SM_DN_', 'SM_DP_', 'SM_DE_')) or name in ('SM_AW_RoadDeck', 'SM_AW_QuarryStair'):
        return base.asset(MESHES + '/' + name)
    return _threshold_mesh(name)


base.FOLDER, base.LEVEL, base.VOICES, base.STILL_UNTIL, base.mesh_asset = FOLDER, LEVEL, VOICES, ',kiln,', mesh_asset
ar.mesh_asset = ast.mesh_asset = th.mesh_asset = mesh_asset
ar.lore = types.SimpleNamespace(ARCHE_ENEMIES=lore.ARDENT_ENEMIES, MESSAGES=lore.MESSAGES)
ar.ANIMALS = {}            # every enemy here is a machine
ast.UMBRA_MATERIAL = FORCED_MATERIAL
ast.VIOLET = FORCED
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
        if plan.rim(mx, my) > .9 or plan.in_rent(mx, my, 4.0) or plan.in_sink(mx, my, 3.0) or plan.in_quarry(mx, my, 4.0) or plan.in_works(mx, my, 3.0):
            return False
        if any(math.hypot(x - sx, y - sy) < r + clear for sx, sy, r in self.solids):
            return False
        return not (still and any(math.hypot(x - sx, y - sy) < still for sx, sy in self.stills))

    def barricade(self, label, x, y, yaw, give='', z=None, folder='Barricades'):
        """BP_SettleBarrier as one of the Kiln Guard's barricades (SM_DN_Barricade, amber, 8 m along its local y), sunk
        40 cm into the ground, or standing on a deck whose top is z."""
        floor = self.g.at(x, y) - 40 if z is None else z
        actor = self.spawn('BP_SettleBarrier', 'Barricade ' + label, (x, y, floor), None, folder, Give=give)
        actor.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = self.reskin(actor, 'SM_DN_Barricade')
        if part:
            part.set_collision_profile_name('BlockAll')
        return actor

    def weave(self, label, mesh, place, yaw=0.0, give='', done='', hold=0.0, need=',reweave,', mark=(0.0, 0.0, 200.0), range_m=45.0, drift=600.0,
              folder='Weaves', hide=''):
        """BP_Weave (Kathodos's) with Ardent's own block-cut mesh (SM_AW_<Name> in /Game/Ardent/Meshes): `mesh` standing
        at `place` (cm, its pivot) once rewoven; with hold > 0 it holds that long and comes apart again."""
        actor = self.spawn('BP_Weave', label, place, None, folder, Need=need, Hide=hide, Give=give, Done=done, Hold=float(hold), Loom='', Limit=1,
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
        """One of Halcyon's flights (SM_HN_Flight) standing as the tower's steel stair: its pivot the middle of its run at
        its foot's height (cm)."""
        actor = self.mesh(label, 'SM_HN_Flight', place, yaw, 1.0, folder)
        look = asset(STEEL_LOOK, True)
        part = actor.static_mesh_component if actor is not None else None
        if part is not None and look is not None:
            for slot in range(part.get_num_materials()):
                part.set_material(slot, look)
        return actor


def pack(p, label, x, y, levels, room=0, spread=700.0, z=None):
    """Machines round a point (the Grove's pack: no animal shoals here)."""
    return base.pack(p, label, x, y, levels, room, spread, z)


def cache(p, n, title, x, y, z=None):
    token = ',ad_cache%d,' % n
    z = p.floor(x, y) if z is None else z
    p.mesh('Works Cache Locker %d' % n, 'SM_DN_Cache', (x, y, z - 3), 0.0, 1.0, 'Items', solid=60)
    p.relic('Works Cache %d' % n, (x + 120.0, y, z + 110), token, lore.MESSAGES['cache'], divinity=40.0, mesh='SM_AN_Cache', scale=1.2)
    p.light('Cache Glow %d' % n, (x + 120.0, y, z + 160), (.55, .85, 1.0), 1300, 500, 'Items')
    p.site(title, x, y, 2, token)


def dress(p, label, rows, folder, origin=(0.0, 0.0)):
    for k, (mesh, x, y, yaw, scale, solid) in enumerate(rows):
        px, py = cm(origin[0] + x, origin[1] + y)
        p.mesh('%s %d' % (label, k), mesh, (px, py, p.g.at(px, py) - 3), yaw, scale, folder, solid=solid)


def scar(p, label, x, y, colour=AMBER, z=None, folder='Kiln Guard', intensity=2400, radius=1400):
    """One of the Kiln's lights (the Kiln Guard's amber, the forced magenta): out once the Kiln stops."""
    z = p.floor(x, y) if z is None else z
    return p.light(label, (x, y, z + 380), colour, intensity, radius, folder, ('ArdentScar',))


def stand_at(p, x, y, z=None):
    return (x, y, (p.floor(x, y) if z is None else z) + 96.0)


def tannoy(p, label, spot, yaw):
    x, y = cm(*spot)
    return p.mesh('Tannoy ' + label, 'SM_DN_Tannoy', (x, y, p.g.at(x, y) - 5), yaw, 1.0, 'Tannoys', solid=40)


# ---------------------------------------------------------------- the south

def pump_house(p):
    gx, gy = cm(*plan.PUMP_HOUSE)
    floor = p.g.at(gx, gy)
    p.mesh('The Pump House', 'SM_DN_PumpHouse', (gx + 1800.0, gy - 1200.0, p.g.at(gx + 1800.0, gy - 1200.0) - 20), 0.0, 1.0, 'Pump House', solid=900)
    p.spawn('BP_ArdentCurrent', 'Current Home', (gx, gy, floor + 25), None, 'Pump House', Need='', Dest=2, Radius=180.0)
    p.solids.append((gx, gy, 500))
    p.light('Current Glow', (gx, gy, floor + 600), (1.0, .8, .45), 6000, 2400, 'Pump House')
    x, y = cm(*plan.PUMP_STILL)
    p.check('Pump House', x, y, lore.QUEST_ARRIVE, 800.0)
    p.marks['Arrival'] = p.at(x, y, 120)
    p.marker('Arrival', p.marks['Arrival'], 'ArdentArrival', 'Pump House')
    dress(p, 'Pump House', (('SM_DN_Sign', 18.0, 10.0, 200.0, 1.0, 60), ('SM_CN_Crate', -14.0, 12.0, 20.0, 1.0, 120), ('SM_GS_BarrelA', -12.0, 15.0, 0.0, 1.0, 60),
                            ('SM_DN_Pole', 22.0, -10.0, 0.0, 1.0, 30)), 'Pump House', plan.PUMP_HOUSE)
    cache(p, 1, 'Pump House Cache', *cm(-470.0, -16.0))


def salt_road(p):
    """The lorries where they stopped, a sign, a broken telegraph line."""
    for k, (x, y, yaw) in enumerate(((-452.0, 30.0, 30.0), (-402.0, -4.0, 200.0), (-362.0, 14.0, 160.0), (-212.0, -44.0, 10.0))):
        px, py = cm(x, y)
        p.mesh('Cell Lorry %d' % k, 'SM_DN_Lorry', (px, py, p.g.at(px, py) - 5), yaw, 1.0, 'Salt Road', solid=500)
        p.solids.append((px, py, 600))
    dress(p, 'Salt Road', (('SM_DN_Sign', -440.0, 30.0, 110.0, 1.0, 60), ('SM_GS_BarrierA', -398.0, 8.0, 80.0, 1.0, 120),
                           ('SM_GS_BarrierB', -396.0, 12.0, 60.0, 1.0, 120)), 'Salt Road')


def town(p):
    """Ardent: the square, the store, the station, the town's water tower, the Wise's camp, the first loudspeaker."""
    p.check('Ardent', *cm(*plan.TOWN_STILL), 'Ardent. Commodore Marr is at the station.')
    for label, mesh, (x, y), yaw, solid in (('Company Store', 'SM_DN_Store', plan.STORE, 90.0, 900),
                                            ('Station', 'SM_DN_Station', plan.STATION, 90.0 - 52.0, 0),
                                            ('Town Water Tower', 'SM_DN_WaterTower', plan.WATER_TOWER_TOWN, 0.0, 400)):
        px, py = cm(x, y)
        p.mesh(label, mesh, (px, py, p.g.at(px, py) - 15), yaw, 1.0, 'Town', solid=solid)
        if solid:
            p.solids.append((px, py, solid))
    cx, cy = cm(*plan.CAMP)
    for k, (dx, dy, yaw) in enumerate(((0.0, 0.0, 90.0), (5.0, 6.0, 120.0), (-4.0, 7.0, 60.0))):
        tx, ty = cx + dx * M, cy + dy * M
        p.mesh('Wise Tent %d' % k, 'SM_DN_Tent', (tx, ty, p.g.at(tx, ty) - 3), yaw, 1.0, 'Camp', solid=250)
    dress(p, 'Camp', (('SM_CN_Crate', 6.0, -4.0, 10.0, 1.0, 100), ('SM_GS_JerrycanA', 7.0, -2.0, 30.0, 1.0, 0), ('SM_GS_AmmoBox', 4.0, -6.0, 0.0, 1.0, 0)),
          'Camp', plan.CAMP)
    tannoy(p, 'Town', plan.TANNOY_TOWN, 0.0)
    dress(p, 'Square', (('SM_GS_CoveredCar', 8.0, -14.0, 80.0, 1.0, 300), ('SM_GS_BarrelA', -6.0, 12.0, 0.0, 1.0, 60),
                        ('SM_GS_Aircon', 12.0, 18.0, 180.0, 1.0, 80), ('SM_GS_HandTruck', -8.0, -10.0, 40.0, 1.0, 0)),
          'Town', plan.TOWN)
    for row in lore.PEOPLE:
        if row[5][0] < -230.0:
            p.solids.append((row[5][0] * M, row[5][1] * M, 250))
    cache(p, 2, 'Town Cache', *cm(-336.0, 30.0))


# ---------------------------------------------------------------- the Rent

def rent(p):
    """The Rent: the Salt Road's span rewoven across it holds 30 s, then the draw pulls it apart again (the barrier
    she remembers). The first crossing gives ,ad_rent,. Once the Kiln stops the road stays (ArdentBloom). The rail
    bridge lies in the bed; the ramp climbs the south wall in the east."""
    y = plan.ROAD_CROSS_Y
    mx = plan.rent_x(y)
    zs, zn = p.g.at(*cm(mx - plan.RENT_RIM - 1.0, y)), p.g.at(*cm(mx + plan.RENT_RIM + 1.0, y))
    deck = (zs + zn) / 2.0
    px, py = cm(mx, y)
    # hide=',kiln,': once the Kiln stops the whole road (ArdentBloom) stands here, and the restless deck goes.
    p.weave('Rent Road', 'SM_DN_RoadDeck', (px, py, deck), 0.0, give=',ad_rent,', done=lore.MESSAGES['rent'], hold=30.0, mark=(0.0, 0.0, 300.0), hide=',kiln,',
            range_m=55.0, drift=700.0, folder='Rent')
    road = p.mesh('Rent Road Whole', 'SM_DN_RoadDeck', (px, py, deck), 0.0, 1.0, 'Rent', tags=('ArdentBloom',))
    road.set_actor_hidden_in_game(True)
    road.set_actor_enable_collision(False)
    p.marks['Rent south'] = stand_at(p, *cm(mx - plan.RENT_RIM - 6.0, y))
    p.marks['Rent north'] = stand_at(p, *cm(mx + plan.RENT_RIM + 6.0, y))
    p.marks['Rent bed'] = stand_at(p, *cm(mx, y + 14.0))
    rx, ry = cm(plan.rent_x(plan.RAIL_CROSS_Y), plan.RAIL_CROSS_Y)
    p.mesh('Rail Bridge Wreck', 'SM_DN_RailWreck', (rx, ry, p.g.at(rx, ry) - 50), 90.0 + 8.0, 1.0, 'Rent', solid=0)
    for k, along in enumerate((-6.0, -40.0)):
        x, y2 = cm(plan.rent_x(plan.RENT_RAMP_Y) - plan.RENT_FLOOR + along, plan.RENT_RAMP_Y + 5.0)
        p.light('Ramp Light %d' % k, (x, y2, p.g.at(x, y2) + 400.0), LAMP, 1500, 1500, 'Rent')
    # The Kiln Guard holds the north rim.
    pack(p, 'Rim Guard', *cm(mx + plan.RENT_RIM + 24.0, y + 20.0), (2, 1, 1, 3), 1101, 700)
    p.encounter('Rim Guard', *cm(mx + plan.RENT_RIM + 24.0, y + 20.0), 1101, ',ad_rim,', 'The Kiln Guard at the Rent is down.')
    scar(p, 'Rim Guard Light', *cm(mx + plan.RENT_RIM + 20.0, y + 12.0))


def junction(p):
    mx_, my_ = cm(*plan.JUNCTION)
    p.check('Junction', mx_, my_, lore.QUEST_DRAWS)
    tannoy(p, 'Junction', plan.TANNOY_JUNCTION, 180.0)
    dress(p, 'Junction', (('SM_DN_Sign', 12.0, -12.0, 140.0, 1.0, 60), ('SM_CN_Crate', 14.0, 9.0, 10.0, 1.0, 120), ('SM_DN_Lorry', -18.0, -16.0, 45.0, 1.0, 500)),
          'Junction', plan.JUNCTION)
    cache(p, 3, 'Junction Cache', *cm(-60.0, 40.0))


# ---------------------------------------------------------------- the Draws

def pan_draw(p):
    """The Pan Draw: the lake's old pier out over the salt to the sinkhole's rim, its last span only in the past
    (Trace Reading), the caisson in the sinkhole with the Draw on it, the Kiln Guard's barricade across the pier's end
    (Settle), the valve beyond the Draw (,ad_draw1,)."""
    p.check('White Pan', *cm(*plan.PAN_STILL), 'The White Pan. The Pan Draw is in the sinkhole at the end of the old pier.')
    sx, sy = plan.SINK
    deck = plan.SINK_PLATFORM_Z * M
    # the pier, from the shore to the sinkhole's rim (y -100 to -172), 12 m a section
    for k in range(6):
        cy = -106.0 - 12.0 * k
        px, py = cm(sx, cy)
        p.mesh('Pier %d' % k, 'SM_DN_Pier', (px, py, deck - plan.PIER_UP * M), 90.0, 1.0, 'Pan Draw')
    gap = -172.0 - (sy + plan.DRAW_HEAD_R)
    span_y = (-172.0 + sy + plan.DRAW_HEAD_R) / 2.0
    tx, ty = cm(sx, span_y)
    p.trace('Pier Span', 'SM_DN_PierSpan', (tx, ty, deck), 90.0, give='', range_m=40.0, folder='Pan Draw')
    p.marks['Pier end'] = (tx, ty + (abs(gap) / 2.0 + 4.0) * M, deck + 96.0)
    # the caisson and the Draw
    cx, cy = cm(sx, sy)
    p.mesh('Pan Caisson', 'SM_DN_Caisson', (cx, cy, (plan.PAN_Z - plan.SINK_DEPTH) * M - 10.0), 0.0, 1.0, 'Pan Draw')
    p.mesh('Pan Draw Head', 'SM_DN_DrawHead', (cx, cy - 50.0, deck), 0.0, .7, 'Pan Draw')
    bx, by = cm(sx, sy + plan.DRAW_HEAD_R - 2.0)
    p.barricade('Pan Valve', bx, by, 90.0, ',ad_panbar,', z=deck - 20.0, folder='Pan Draw')
    vx, vy = cm(sx + 4.2, sy - 1.5)
    p.switch('Pan Draw Valve', (vx, vy, deck), 180.0, 'SM_DN_Valve', True, None, 'Pan Draw', Need=',ad_panbar,', Give=',ad_draw1,',
             Denied=lore.MESSAGES['valve_shut'], Done=lore.MESSAGES['draw1'], Reach=300.0)
    p.marks['Pan caisson'] = (cx, cy + (plan.DRAW_HEAD_R - 1.0) * M, deck + 96.0)
    p.marks['Pan valve'] = (vx - 150.0, vy, deck + 96.0)
    scar(p, 'Sinkhole Glow', cx, cy, FORCED, z=(plan.PAN_Z - plan.SINK_DEPTH) * M + 100.0, intensity=9000, radius=3200, folder='Pan Draw')
    scar(p, 'Pan Draw Light', cx, cy + 300.0, AMBER, z=deck, folder='Pan Draw')
    for k, (dx, dy, level) in enumerate(((-24.0, 30.0, 2), (16.0, 40.0, 1), (30.0, 12.0, 1), (-30.0, 0.0, 5), (10.0, 58.0, 3))):
        p.enemy(level, 'Pan Guard %d' % k, (sx + dx) * M, (sy + dy) * M, 1111)
    p.encounter('Pan Guard', *cm(sx, sy + 40.0), 1111, ',ad_pg,', 'The Kiln Guard on the Pan is down.')


def quarry_draw(p):
    """The Quarry Draw: the conveyor's stair from the rim to the second bench rewoven for good (Reweave: the way back
    up), a steel stair from there to the floor, the haul road choked by a rockfall at its head; at the floor the Draw in
    its forced field (Dissonance breaks it), the valve (,ad_draw2,)."""
    p.check('Quarry', *cm(*plan.QUARRY_STILL), 'The Quarry. The Quarry Draw is at the bottom of the pit.')
    qx, qy = plan.QUARRY
    rim = plan.QUARRY_RIM_Z * M
    # Both stand in the slots land.py cuts on their bearing (plan.QUARRY_STAIR_*): the woven flight from the pit's edge
    # to the second bench, the steel one from its foot to the floor.
    tx, ty = cm(*plan.QUARRY_STAIR_TOP)
    p.weave('Quarry Stair', 'SM_DN_QuarryStair', (tx, ty, rim), plan.QUARRY_STAIR_BEARING, give=',ad_qstair,', done=lore.MESSAGES['stair'],
            mark=(-900.0, 0.0, 150.0), range_m=60.0, drift=700.0, folder='Quarry')
    lx, ly = cm(*plan.polar(plan.QUARRY, plan.QUARRY_STAIR_BEARING, plan.QUARRY_STEEL_TOP))
    p.mesh('Quarry Stair Lower', 'SM_DN_QuarryStair', (lx, ly, rim - 2 * plan.BENCH * M), plan.QUARRY_STAIR_BEARING, 1.0, 'Quarry')
    p.marks['Quarry rim'] = stand_at(p, *cm(*plan.polar(plan.QUARRY, plan.QUARRY_STAIR_BEARING, plan.QUARRY_R + 7.0)))
    p.marks['Quarry bench'] = (lx + math.cos(math.radians(plan.QUARRY_STAIR_BEARING)) * 120.0, ly + math.sin(math.radians(plan.QUARRY_STAIR_BEARING)) * 120.0,
                               rim - 2 * plan.BENCH * M + 96.0)
    p.marks['Quarry floor'] = stand_at(p, *cm(*plan.polar(plan.QUARRY, plan.QUARRY_STAIR_BEARING, 14.0)))
    cv = plan.polar(plan.QUARRY, plan.QUARRY_STAIR_BEARING + 30.0, plan.QUARRY_R + 2.0)
    p.mesh('Quarry Conveyor', 'SM_DN_Conveyor', (cv[0] * M, cv[1] * M, rim + 50.0), plan.QUARRY_STAIR_BEARING + 30.0, 1.0, 'Quarry')
    head = plan.polar(plan.QUARRY, plan.HAUL_BLOCK_BEARING, plan.QUARRY_R - 4.0)
    for k in range(7):
        a = k * 1.7
        bx, by = cm(head[0] + math.cos(a) * 3.0, head[1] + math.sin(a) * 3.0)
        p.mesh('Haul Rockfall %d' % k, 'SM_GS_Boulder', (bx, by, p.g.at(bx, by) - 40), k * 47.0, 1.6 + .25 * (k % 3), 'Quarry', solid=0)
    cx, cy = cm(qx, qy)
    floor = p.g.at(cx, cy)
    p.mesh('Quarry Draw Head', 'SM_DN_DrawHead', (cx, cy, floor - 5), 30.0, 1.0, 'Quarry')
    p.shell('Quarry Field', cx, cy, floor - 10.0, ',ad_qfield,', 'The forced field round the Draw breaks.', 3.0, 1.1, folder='Quarry')
    vx, vy = cm(qx - 6.5, qy - 2.0)
    p.switch('Quarry Draw Valve', (vx, vy, p.g.at(vx, vy)), 0.0, 'SM_DN_Valve', True, None, 'Quarry', Need=',ad_qfield,', Give=',ad_draw2,',
             Denied=lore.MESSAGES['field_first'], Done=lore.MESSAGES['draw2'], Reach=300.0)
    p.marks['Quarry valve'] = stand_at(p, vx - 200.0, vy)
    scar(p, 'Quarry Glow', cx, cy, FORCED, intensity=7000, radius=2600, folder='Quarry')
    for k, (b, r, level) in enumerate(((0.0, 20.0, 4), (120.0, 18.0, 3), (240.0, 22.0, 4), (60.0, 26.0, 1), (300.0, 14.0, 5))):
        ex, ey = plan.polar(plan.QUARRY, b, r)
        p.enemy(level, 'Quarry Guard %d' % k, ex * M, ey * M, 1121, p.g.at(ex * M, ey * M))
    p.encounter('Quarry Guard', cx, cy, 1121, ',ad_qg,', 'The Kiln Guard in the quarry is down.')
    scar(p, 'Quarry Guard Light', *cm(qx - 10.0, qy + 12.0))


def rails(p):
    """The cell line, 12 m a section, along plan.RAILS."""
    made = 0
    for points in plan.RAILS:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            yaw = math.degrees(math.atan2(by - ay, bx - ax))
            n = max(1, int(round(length / 12.0)))
            for k in range(n):
                t = (k + .5) / n
                x, y = cm(ax + (bx - ax) * t, ay + (by - ay) * t)
                p.mesh('Rail %03d' % made, 'SM_DN_Rail', (x, y, p.g.at(x, y) - 8), yaw, (length / n / 12.0, 1.0, 1.0), 'Rails', collide=False, shadow=False)
                made += 1
    return made


def yard_draw(p):
    """The Yard Draw: the cell shed's ends latticed (Light Step opens one for good), the Draw inside it a source of its
    flow ('surge'), the yard's water tower a relay, the old well its socket: carried there, the flow goes back down
    (,ad_draw3,). Tally's waybill in the signal box (its own lattice)."""
    p.check('Rail Yard', *cm(*plan.YARD_STILL), 'The Rail Yard. The Yard Draw is under the cell shed.')
    sx, sy = cm(*plan.SHED)
    floor = p.g.at(sx, sy)
    p.mesh('Cell Shed', 'SM_DN_Shed', (sx, sy, floor - 10), plan.SHED_YAW, 1.0, 'Yard')
    a = math.radians(plan.SHED_YAW)
    ux, uy = math.cos(a), math.sin(a)
    for k, end in enumerate((-1, 1)):
        ex, ey = sx + ux * end * 2030.0, sy + uy * end * 2030.0
        # across the end's opening (the lattice is passed along its local x): 13.8 m wide over the 13.24 m between the end
        # columns, 9 m tall to the ridge (review, 2026-11-22: it stood along the shed's axis and closed nothing)
        lat = p.lattice('Shed Lattice %d' % k, (ex, ey, floor + 10.0), plan.SHED_YAW, ',ad_shed,', 700.0, lore.MESSAGES['lattice'], (1.0, 2.3, 1.8), 'Yard')
    p.mesh('Yard Draw Head', 'SM_DN_DrawHead', (sx, sy, floor + 15), plan.SHED_YAW, .8, 'Yard')
    for k, d in enumerate((-12.0, 12.0)):
        p.mesh('Shed Cell Rack %d' % k, 'SM_DN_CellRack', (sx + ux * d * M + uy * 400.0, sy + uy * d * M - ux * 400.0, floor + 20), plan.SHED_YAW, 1.0, 'Yard', solid=0)
    source = p.node('Yard Draw', (sx + ux * 600.0, sy + uy * 600.0, floor + 250.0), 1, 'surge', need='', reach_m=50.0, range_m=60.0, folder='Yard')   # beside the Draw's head, on the tower's side; its flow stretches 50 m
    tx, ty = cm(*plan.YARD_TOWER)
    p.mesh('Yard Water Tower', 'SM_DN_WaterTower', (tx, ty, p.g.at(tx, ty) - 15), 0.0, 1.0, 'Yard', solid=400)
    relay = p.node('Yard Tower Relay', (tx, ty, p.g.at(tx, ty) + 1950.0), 3, 'surge', reach_m=55.0, range_m=70.0, folder='Yard')   # over the tank's roof
    wx, wy = cm(*plan.WELL)
    p.mesh('Old Well', 'SM_DN_Well', (wx, wy, p.g.at(wx, wy) - 5), 0.0, 1.0, 'Yard', solid=200)
    socket = p.node('Old Well Socket', (wx, wy, p.g.at(wx, wy) + 300.0), 2, 'surge', give=',ad_draw3,', done=lore.MESSAGES['draw3'], range_m=70.0, folder='Yard')
    p.flow('Yard Draw', [source, relay, socket])
    p.marks['Shed inside'] = (sx + ux * 1200.0, sy + uy * 1200.0, floor + 96.0)
    p.marks['Shed end'] = (sx + ux * 2600.0, sy + uy * 2600.0, p.g.at(sx + ux * 2600.0, sy + uy * 2600.0) + 96.0)
    p.marks['Shed out'] = (sx + ux * 3000.0, sy + uy * 3000.0, p.g.at(sx + ux * 3000.0, sy + uy * 3000.0) + 96.0)
    p.marks['Well'] = stand_at(p, wx + 500.0, wy + 300.0)
    scar(p, 'Shed Glow', sx, sy, FORCED, intensity=5000, radius=2200, folder='Yard')
    # wagons on the siding and the main line
    for k, (x, y, yaw) in enumerate(((210.0, 136.0, 120.0), (198.0, 161.0, 112.0), (110.0, 226.0, 196.0), (60.0, 200.0, 200.0))):
        wx2, wy2 = cm(x, y)
        p.mesh('Cell Wagon %d' % k, 'SM_DN_Wagon', (wx2, wy2, p.g.at(wx2, wy2) + 20), yaw, 1.0, 'Yard', solid=700)
    # the signal box (a small house), latticed, Tally's waybill inside
    bx, by = cm(plan.YARD[0] - 16.0, plan.YARD[1] - 24.0)
    p.mesh('Signal Box', 'SM_DN_House2', (bx, by, p.g.at(bx, by) - 20), 40.0, .8, 'Yard', solid=0)
    door = (bx + math.cos(math.radians(40.0)) * 260.0, by + math.sin(math.radians(40.0)) * 260.0)
    # The waybill lies on the veranda (it was inside the solid box), 1.6 m out from the box's centre; lattices close the
    # veranda in front (3.9 m out) and on both sides (2.2 m off its axis), so it is out of a relic's 1.7 m reach from
    # outside them until a Light Step opens them (review, 2026-11-22). Local x is the box's front (yaw 40).
    fa, fx_, fy_ = math.radians(40.0), math.cos(math.radians(40.0)), math.sin(math.radians(40.0))
    box = lambda ax, ay: (bx + fx_ * ax * M - fy_ * ay * M, by + fy_ * ax * M + fx_ * ay * M)
    front = box(3.9, 0.0)
    p.lattice('Signal Box Lattice', (front[0], front[1], p.g.at(*front) + 10.0), 40.0, ',ad_signal,', 600.0, lore.MESSAGES['lattice'], (1.0, .75, .56), 'Yard')
    for k, side in enumerate((-2.2, 2.2)):
        at = box(2.3, side)
        p.lattice('Signal Box Lattice %d' % (k + 1), (at[0], at[1], p.g.at(*at) + 10.0), 130.0, ',ad_signal,', 600.0, lore.MESSAGES['lattice'], (1.0, .54, .56), 'Yard')
    case = box(1.6, 0.0)
    p.relic('Tally\'s Waybill', (case[0], case[1], p.g.at(*case) + 100.0), ',ad_waybill,', lore.MESSAGES['waybill'], ',tally_a,', mesh='SM_DN_Waybill', scale=2.0)
    for k, (dx, dy, level) in enumerate(((-20.0, -30.0, 2), (10.0, -40.0, 3), (-34.0, 10.0, 1), (24.0, 20.0, 5), (-6.0, 34.0, 1))):
        p.enemy(level, 'Yard Guard %d' % k, (plan.YARD[0] + dx) * M, (plan.YARD[1] + dy) * M, 1131)
    p.encounter('Yard Guard', *cm(*plan.YARD), 1131, ',ad_yg,', 'The Kiln Guard in the yard is down.')
    scar(p, 'Yard Guard Light', *cm(plan.YARD[0] - 10.0, plan.YARD[1] - 6.0))


def mirror_field(p):
    p.check('Mirror Field', *cm(*plan.FIELD_STILL), 'The Mirror Field. The Kiln\'s gate is shut while any Draw runs.')
    cache(p, 4, 'Mirror Field Cache', *cm(190.0, -96.0))


# ---------------------------------------------------------------- the Kiln

def works(p):
    """The Works' ring wall (its gate south, the control room north), the gate's doors (ArdentGate) and the requirement
    of all three Draws that takes them away (,ad_gate,)."""
    kx, ky = cm(*plan.KILN)
    floor = plan.FORGE_Z * M
    slots = 22
    for k in range(slots):
        bearing = k * 360.0 / slots
        rel = ((bearing - 180.0) + 180.0) % 360.0 - 180.0
        if abs(rel) < 12.0 or abs(((bearing - 0.0) + 180.0) % 360.0 - 180.0) < 12.0:
            continue        # the gate (south) and the control room (north)
        b = math.radians(bearing)
        x, y = kx + math.cos(b) * plan.WORKS_R * M, ky + math.sin(b) * plan.WORKS_R * M
        p.mesh('Works Wall %02d' % k, 'SM_DN_WorksWall', (x, y, floor - 30), bearing + 180.0, 1.0, 'Works')
    gx, gy = cm(*plan.GATE)
    p.mesh('Works Gate', 'SM_DN_Gate', (gx, gy, floor - 20), 0.0, 1.0, 'Works')
    doors = p.mesh('Works Gate Doors', 'SM_DN_GateDoor', (gx, gy, floor - 5), 0.0, 1.0, 'Works', tags=('ArdentGate',))
    p.require('The Draws', (gx - 400.0, gy, floor + 600.0), (',ad_draw1,', ',ad_draw2,', ',ad_draw3,'), ',ad_gate,', lore.MESSAGES['gate'])
    p.light('Gate Seal', (gx - 200.0, gy, floor + 400.0), FORCED, 6000, 1800, 'Works', ('ArdentGate',))
    tannoy(p, 'Gate', lore.TANNOY_GATE, 0.0)
    p.marks['Gate outside'] = (gx - 900.0, gy, floor + 96.0)
    p.marks['Gate inside'] = (gx + 900.0, gy, floor + 96.0)
    for k, (dx, dy, level) in enumerate(((-30.0, -16.0, 5), (-34.0, 14.0, 4), (-22.0, 0.0, 2), (-40.0, -2.0, 1))):
        p.enemy(level, 'Gate Guard %d' % k, gx + dx * M, gy + dy * M, 1141)
    p.encounter('Gate Guard', gx - 3000.0, gy, 1141, ',ad_gg,', 'The Kiln Guard at the gate is down.')
    scar(p, 'Gate Guard Light', gx - 2400.0, gy - 800.0)


def forge(p):
    """The Forge: its floor, the tower, the beam (ArdentBeam) and its burning pit (BP_Hazard: off with ,ad_crown,), the
    Crucible (ArdentCrucible) and its guard (,crucible,), the Crucible's Heart, the tannoy."""
    kx, ky = cm(*plan.KILN)
    floor = plan.FORGE_Z * M
    p.mesh('The Forge', 'SM_DN_Forge', (kx, ky, floor), 0.0, 1.0, 'Forge')
    p.mesh('Kiln Tower', 'SM_DN_Tower', (kx, ky, floor - 5), 0.0, 1.0, 'Tower')
    beam = p.mesh('The Beam', 'SM_DN_Beam', (kx, ky, floor - 145.0), 0.0, 1.0, 'Forge', collide=False, shadow=False, tags=('ArdentBeam', 'ArdentScar'))
    look = asset(ARDENT + '/Materials/MI_AD_Beam', True)
    if beam is not None and look is not None:
        beam.static_mesh_component.set_material(0, look)
    p.light('Beam Light', (kx, ky, floor + 300.0), WHITE, 60000, 6000, 'Forge', ('ArdentBeam', 'ArdentScar'))
    p.light('Beam Light High', (kx, ky, floor + 3000.0), WHITE, 30000, 5000, 'Forge', ('ArdentBeam', 'ArdentScar'))
    p.spawn('BP_Hazard', 'Beam Pit', (kx, ky, floor - 120.0), (plan.PIT_R * 2.0, plan.PIT_R * 2.0, 1.0), 'Forge', Deep=False, Off=',ad_crown,', Period=0.0,
            Offset=0.0)
    crucible = p.enemy(7, 'The Crucible', kx + 900.0, ky, 1161, floor)
    if crucible is not None:
        crucible.set_editor_property('tags', list(crucible.get_editor_property('tags')) + ['ArdentCrucible'])
    for k, (b, r, level) in enumerate(((60.0, 1800.0, 1), (300.0, 1800.0, 1), (180.0, 2000.0, 2))):
        a = math.radians(b)
        p.enemy(level, 'Forge Guard %d' % k, kx + math.cos(a) * r, ky + math.sin(a) * r, 1161, floor)
    p.encounter('The Crucible', kx, ky, 1161, ',crucible,', lore.MESSAGES['crucible'], lore.QUEST_CALDER, z=floor)
    p.relic('The Crucible\'s Heart', (kx + 800.0, ky + 1000.0, floor + 115.0), ',aug_hp16,', lore.MESSAGES['heart'], ',crucible,', heal=True, mesh='SM_DN_Heart',
            scale=1.4)
    tannoy(p, 'Forge', lore.TANNOY_FORGE, 300.0)
    p.marks['Forge'] = (kx - 2000.0, ky + 800.0, floor + 96.0)


def tower(p):
    """The climb up the tower's west face to the Crown: the decks, the landings, the stair flights. Section 0 real (the
    Kiln Guard's barricade on the first deck's landing: Settle), 1 only in the past (Trace Reading), 2 real (a lattice
    on the third deck's landing: Light Step), 3 fallen (a knot over the fourth deck's landing: Resonance Link), 4 real
    (a forced field on the Crown's landing: Dissonance). On the Crown, the four drives and their guard (,ad_crown,); the
    lift down."""
    kx, ky = cm(*plan.KILN)
    floor = plan.FORGE_Z * M
    for k, z in enumerate(plan.DECKS):
        p.mesh('Tower Deck %d' % (k + 1), 'SM_DN_Deck', (kx, ky, floor + z * M), 0.0, 1.0, 'Tower')
    p.mesh('The Crown', 'SM_DN_Crown', (kx, ky, floor + plan.CROWN * M), 0.0, 1.0, 'Tower')
    lx0, lx1, ly0, ly1 = plan.LANDING
    mx0, mx1, my0, my1 = plan.MID
    land_c = ((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
    mid_c = ((mx0 + mx1) / 2.0, (my0 + my1) / 2.0)
    levels = (0.0,) + plan.DECKS + (plan.CROWN,)
    for k in range(5):
        if k < 5:
            mx_, my_ = cm(*mid_c)
            p.mesh('Tower Mid Landing %d' % k, 'SM_DN_LandingMid', (mx_, my_, floor + (levels[k] + plan.FLIGHT_RISE) * M), 0.0, 1.0, 'Tower')
        if k >= 1:
            lx_, ly_ = cm(*land_c)
            p.mesh('Tower Landing %d' % k, 'SM_DN_Landing', (lx_, ly_, floor + levels[k] * M), 0.0, 1.0, 'Tower')
    lx_, ly_ = cm(*land_c)
    p.mesh('Tower Landing 5', 'SM_DN_Landing', (lx_, ly_, floor + plan.CROWN * M), 0.0, 1.0, 'Tower')
    # Each flight's walking surface is a hidden ramp along its treads' nosings: on the flight's own open, thin treads the
    # capsule catches on the next tread and cannot climb (walked in Play, 2026-11-22). The flight keeps its collision for
    # its rails. A past flight's ramp is attached to it and the director makes it solid only while the flight is.
    pitch = math.degrees(math.atan2(.75, 1.0))

    def ramp(label, place, yaw, trace=None):
        a = math.radians(yaw)
        lx, lz = -.88, 3.11           # the slab's centre in the flight's frame (m); its top runs from (-4.71, .3) to (2.89, 6.0)
        at = (place[0] + math.cos(a) * lx * M, place[1] + math.sin(a) * lx * M, place[2] + lz * M)
        slab = p.mesh(label, '/Engine/BasicShapes/Cube', at, yaw, (9.5, 2.3, .1), 'Tower', shadow=False, pitch=pitch,
                      tags=('ArdentTraceRamp',) if trace is not None else ())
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
            label = 'Tower Flight %d%s' % (section, lane)
            if section == 1:
                # the past flights show only once the barricade below them is settled
                past = p.trace(label, 'SM_HN_Flight', place, yaw, need=',ad_tbar,', range_m=30.0, folder='Tower')
                ramp(label + ' Ramp', place, yaw, past)
            elif section == 3:
                continue
            else:
                p.steel_flight(label, place, yaw, 'Tower')
                ramp(label + ' Ramp', place, yaw)
    # The barricade and the lattice stand across lane B's flights, 4 m below the first and the third decks: the flight's
    # rails close its sides, the next flight up is 5 m overhead, and they are too tall to jump. On the decks' landings
    # (where they stood until 2026-11-22) she simply walked round them at the switchback. The past flights above the
    # barricade need ,ad_tbar,, and the knot needs ,ad_tlat, (seen from as low as the second deck, it could be linked
    # past the lattice), so the climb keeps its order whatever she tries.
    def on_lane_b(section, x):
        return floor + (([0.0] + list(plan.DECKS))[section] + plan.FLIGHT_RISE + max(0.0, min(plan.FLIGHT_RISE, (x - (plan.STAIR_X1 - plan.FLIGHT_RUN)) * .75))) * M
    gate_x = plan.STAIR_X1 - 4.0
    bar = p.barricade('Tower', gate_x * M, plan.LANE_B * M, 0.0, ',ad_tbar,', z=on_lane_b(0, gate_x - .5) - 20.0, folder='Tower')
    if bar is not None:
        bar.set_actor_scale3d(unreal.Vector(1.0, .4, 1.0))           # 3.2 m: across the flight and its rails
    p.lattice('Tower Lattice', (gate_x * M, plan.LANE_B * M, on_lane_b(2, gate_x - .25) - 20.0), 0.0, ',ad_tlat,', 600.0, lore.MESSAGES['lattice'], (1.0, .55, 1.0), 'Tower')
    # section 3: the knot outside the fourth deck's landing (she lands on the landing, linking from the third's)
    p.anchor('Tower Knot', lx_, ly_ - 790.0, floor + plan.DECKS[3] * M, need=',ad_tlat,', range_m=40.0, lift=250.0, perch=(0.0, 790.0), folder='Tower')   # far enough out that the sight line from the third deck's landing clears the fourth's edge
    # section 4: the forced field on the Crown's landing
    p.shell('Crown Field', lx_, ly_, floor + plan.CROWN * M - 10.0, ',ad_tfield,', 'The forced field on the Crown\'s landing breaks.', 3.0, .55, folder='Tower')
    # the Crown: four drives (the sidearm alone), their guard
    crown = floor + plan.CROWN * M
    entry = lore.ARDENT_GATES[1]
    for k, (sx_, sy_) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        dx, dy = kx + sx_ * 900.0, ky + sy_ * 900.0
        p.target('Crown Drive %d' % k, 'SM_DN_Drive', (dx, dy, crown + 30.0), 1151, 6, 1.0, entry, math.degrees(math.atan2(-sy_, -sx_)), 'Tower', True)
        p.light('Crown Drive Light %d' % k, (dx, dy, crown + 300.0), AMBER, 1500, 700, 'Tower', ('ArdentBeam',))
    for k, (dx, dy, level) in enumerate(((600.0, 0.0, 5), (0.0, 700.0, 1), (0.0, -700.0, 1))):
        p.enemy(level, 'Crown Guard %d' % k, kx + dx, ky + dy, 1151, crown)
    p.encounter('Crown', kx, ky, 1151, ',ad_crown,', lore.MESSAGES['crown'], lore.QUEST_CRUCIBLE, z=crown)
    # the lift: from the Forge's floor to the Crown once the drives are stopped (BP_Platform: home halfway up)
    lx2, ly2 = cm(*plan.LIFT)
    lift = p.spawn('BP_Platform', 'Goods Lift', (lx2, ly2, floor + plan.CROWN / 2.0 * M - 35.0), None, 'Tower', AmpX=0.0, AmpY=0.0, AmpZ=plan.CROWN / 2.0 * M,
                   Period=50.0, Need=',ad_crown,')
    p.reskin(lift, 'SM_DN_Lift')
    for name, at in (('Tower foot', (kx + 150.0, ky - 1630.0, floor + 96.0)), ('Deck 1', (lx_, ly_ + 100.0, floor + plan.DECKS[0] * M + 96.0)),
                     ('Deck 2', (lx_, ly_ + 100.0, floor + plan.DECKS[1] * M + 96.0)), ('Deck 3', (lx_, ly_ + 100.0, floor + plan.DECKS[2] * M + 96.0)),
                     ('Deck 4', (lx_, ly_ + 100.0, floor + plan.DECKS[3] * M + 96.0)), ('Crown landing', (lx_, ly_ + 100.0, crown + 96.0)),
                     ('Crown', (kx - 600.0, ky - 600.0, crown + 96.0)), ('Lift top', (lx2, ly2, crown + 96.0))):
        p.marks[name] = at


def control(p):
    """The control room in the Works' north wall: its door (ArdentControl, gone once the Crucible falls), the console,
    Calder's stage (BP_Stilled: a spoken stage; its last line gives ,kiln,)."""
    cx, cy = cm(*plan.CONTROL)
    floor = plan.FORGE_Z * M
    p.mesh('Control Room', 'SM_DN_Control', (cx, cy, floor - 10), 180.0, 1.0, 'Control')
    # the doorway is at the front's -y end in the mesh; turned 180, at +y on the south face (x = CONTROL - 5)
    dx, dy = cx - 500.0, cy + (8.0 - 2.1) * M
    p.mesh('Control Room Door', 'SM_DN_ControlDoor', (dx, dy, floor), 0.0, 1.0, 'Control', tags=('ArdentControl',))
    kx, ky = cm(plan.CONTROL[0] - 3.4, 2.0)
    p.mesh('Master Console', 'SM_DN_Console', (kx, ky, floor + 15.0), 0.0, 1.0, 'Control')
    seat = cm(*lore.CALDER_SEAT)
    row = ('Console', 'Calder', None, lore.CALDER_SEAT, 180.0, 'bm_lewis', 'human', '', '', '', ',kiln,', ',crucible,',
           'Calder does not look round. "Leave me be. Someone has to hold it."')
    stage = p.still(row, 'Control', show=',crucible,', hide=',kiln,', pages=lore.stage_pages(), step=lore.STAGE_STEP, key='Console', hold=4.0,
                    radius=320.0, z=floor + 15.0, done='')
    try:
        stage.set_editor_property('Times', stage_times())
    except Exception:
        unreal.log_warning('BP_Stilled has no Times yet: Calder\'s stage keeps one step, and each page stops the recording still playing')
    p.marks['Control door'] = (dx - 300.0, dy, floor + 96.0)
    p.marks['Console'] = (seat[0] + 80.0, seat[1] - 80.0, floor + 96.0)   # beside him on the operator's side, clear of the chair and the desk


def stage_times():
    """BP_Stilled.Times for Calder's stage (Asteria's method, physis_asteria_scenario.stage_times): when each page starts,
    in seconds of sitting, and last when the stage ends. A voiced page lasts its recording and half a second more; a
    narration page its reading at three words a second and a second more; never less than STAGE_STEP. (With the fixed
    step every new page stopped the recording still playing: five of Calder's six lines run 6.9 to 13 s.)"""
    import wave
    starts, t = [], 0.0
    for k, (who, line) in enumerate(lore.STAGE):
        starts.append(t)
        length = len(line.split()) / 3.0 + 1.0
        clip = ROOT / 'Art/Audio/Ardent/Voice' / (voice_name(lore.person_key('Console', k)) + '.wav')
        if who and clip.exists():
            with wave.open(str(clip)) as w:
                length = w.getnframes() / float(w.getframerate()) + 0.5
        t += max(lore.STAGE_STEP, length)
    starts.append(t)
    return '|'.join('%.2f' % v for v in starts)


def kiln_lights(p):
    """The Kiln Guard's posts in amber along the Kiln Road (ArdentScar)."""
    for k, (x, y) in enumerate(((60.0, -10.0), (160.0, -14.0), (240.0, -8.0))):
        scar(p, 'Kiln Road Light %d' % k, *cm(x, y))


# ---------------------------------------------------------------- the Boathouse

def boathouse(p):
    """The Boathouse: the lake's three echoes on the old shore (Trace Reading: ,ad_echo1-3,), the requirement of all
    three (,ad_lake,) that takes the doors away, the Regatta Bell inside (Health), a Harrow on the shore."""
    p.check('Boathouse', *cm(*plan.BOAT_STILL), 'The old shore. Petra wants the lake remembered.')
    bx, by = cm(*plan.BOATHOUSE)
    ground = p.g.at(bx, by)
    p.mesh('The Boathouse', 'SM_DN_Boathouse', (bx, by, ground - 20), 90.0, 1.0, 'Boathouse')
    # turned 90: its -x end (the doors, the slipway) faces -y, toward the old lake
    p.mesh('Boathouse Doors', 'SM_DN_BoatDoor', (bx, by - 800.0, ground - 20 + 140.0), 90.0, 1.0, 'Boathouse', tags=('ArdentLake',))
    p.relic('The Regatta Bell', (bx, by + 200.0, ground - 20 + 140.0 + 120.0), ',aug_hp15,', lore.MESSAGES['bell'], ',ad_lake,', heal=True, mesh='SM_DN_Bell',
            scale=1.6)
    p.site('The Regatta Bell', bx, by, 0, ',aug_hp15,')
    p.marks['Boathouse slip'] = (bx, by - 1600.0, p.g.at(bx, by - 1600.0) + 96.0)
    p.mesh('Stranded Boat', 'SM_DN_Boat', (bx - 1400.0, by - 2400.0, p.g.at(bx - 1400.0, by - 2400.0) - 5), 30.0, 1.0, 'Boathouse', solid=150)
    for key, mesh, (x, y), _z, yaw, text, token in lore.ECHOES:
        ex, ey = cm(x, y)
        p.trace('Echo ' + key, mesh, (ex, ey, p.g.at(ex, ey)), yaw, give=token, done=wrap(text), range_m=12.0, folder='Echoes')
        p.light('Echo Light ' + key, (ex, ey, p.g.at(ex, ey) + 400.0), SILVER, 900, 600, 'Echoes')
        p.marks['Echo ' + key] = stand_at(p, ex + 300.0, ey + 300.0)
    p.require('Lake Record', (bx, by, ground + 900.0), (',ad_echo1,', ',ad_echo2,', ',ad_echo3,'), ',ad_lake,', lore.MESSAGES['lake'])
    p.enemy(6, 'Shore Harrow', bx + 2600.0, by + 3000.0, 1171)
    p.encounter('Shore Harrow', bx + 2600.0, by + 3000.0, 1171, ',ad_harrow,', 'The Harrow is still.')


def sealed(p):
    """Vaults for abilities learned elsewhere: Trace Reading (Halcyon) and Reweave (Arche) both open already."""
    for n, ((x, y), ability) in enumerate(((plan.SEALED_TRACE, ',trace,'), (plan.SEALED_WEAVE, ',reweave,')), 1):
        px, py = cm(x, y)
        yaw = math.degrees(math.atan2(-py, -px))
        door = p.spawn('BP_AbilitySocket', 'Sealed Vault %d' % n, (px, py, p.g.at(px, py) - 10), None, 'Sealed', Ability=ability, Give=',ad_seal%d,' % n,
                       Radius=900.0, Hold=0.0, Solid=True, Message='The vault\'s seal opens.')
        door.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        part = p.reskin(door, 'SM_CN_VaultDoor')
        if part:
            part.set_collision_profile_name('BlockAll')
        back = turned(-420.0, 0.0, yaw)
        p.mesh('Sealed Cell %d' % n, 'SM_DN_House2', (px + back[0], py + back[1], p.g.at(px, py) - 20), yaw, (.8, .8, .8), 'Sealed', solid=500)
        entry = lore.ARDENT_GATES[0]
        p.scan(entry[0], entry[1], entry[2], (px + turned(300.0, 0.0, yaw)[0], py + turned(300.0, 0.0, yaw)[1], None), True, 'Sealed')
        p.site('Sealed Vault %d' % n, px, py, 1, ',ad_seal%d,' % n)
        front = turned(250.0, 0.0, yaw)
        p.relic('Sealed Vault %d Cache' % n, (px + front[0], py + front[1], p.g.at(px, py) + 110), ',ad_sealgift%d,' % n,
                'The vault held a company store. Divinity +80.', ',ad_seal%d,' % n, divinity=80.0, mesh='SM_AN_Cache', scale=1.5)


# ---------------------------------------------------------------- the Kiln Guard between the set pieces

SAFE = ((plan.PUMP_HOUSE, 55.0), (plan.TOWN, 85.0), (plan.STATION, 30.0), (plan.KILN, plan.WORKS_R + 6.0), (plan.CAMP, 30.0))
PATROLS = ((1, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5))


def life(p):
    """The Kiln Guard's patrols along the roads and tracks, harder toward the Kiln. Seeded."""
    rng = random.Random(11)
    made = 0
    for row in lore.PEOPLE:
        p.solids.append((row[5][0] * M, row[5][1] * M, 450.0))
    for name, kind, half, points in plan.PATHS:
        for k, (x, y, head) in enumerate(ar.along(points, 85.0, 45.0)):
            if any(math.hypot(x - sx, y - sy) < r for (sx, sy), r in SAFE) or plan.in_rent(x, y, 10.0) or plan.in_pan(x, y, 2.0):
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
    if key == 'CalderConsole':
        z = plan.FORGE_Z * M + 15.0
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
            if mesh == 'SM_DN_Tannoy':
                shape.set_visibility(False)       # the tannoy itself stands as its own mesh: the speaker is only a voice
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

ATTACHED = ('The Crucible\'s Heart', 'The Regatta Bell', 'Tally\'s Waybill', 'Works Cache')


def scans(p):
    for category, title, body, (x, y, z), important in lore.ARDENT_SCANS:
        if title in ATTACHED:
            continue
        p.scan(category, title, body, (x * M, y * M, z), important)


def voices(p):
    for category, title, body in lore.ardent_entries() + [('Story',) + tuple(lore.ARRIVAL_LINE)]:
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
    for index, (message, (x, y), scale) in enumerate(lore.ARDENT_TUTORIALS):
        px, py = x * M, y * M
        z = p.floor(px, py)
        if 'Calder' in message or 'barricade' in message:
            z = plan.FORGE_Z * M
        p.spawn('BP_TutorialTrigger', 'Tutorial %02d' % (index + 1), (px, py, z + 160), scale, 'Tutorial', Message=message)


def sound_scape(p):
    """The basin everywhere; the Kiln near the Works and at the Draws (faded when the Kiln stops: tags ArdentScar,
    ArdentHush); the water over the Pan, silent until then (ArdentWaterSound: not auto-activated, the director fades it in)."""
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
    ambient('Basin', (ARDENT + '/Audio/S_Amb_Ardent',), (0, 0, 5000), 0, .5)
    for label, (x, y), radius in (('Kiln', plan.KILN, 16000), ('Pan Draw', plan.SINK, 7000), ('Quarry Draw', plan.QUARRY, 8000), ('Yard Draw', plan.SHED, 7000)):
        ambient(label, (ARDENT + '/Audio/S_Amb_Kiln',), (x * M, y * M, p.floor(x * M, y * M) + 400.0), radius, .7, ('ArdentScar', 'ArdentHush'))
    ambient('Water', (ARDENT + '/Audio/S_Amb_Water',), (plan.PAN[0] * M, plan.PAN[1] * M, plan.PAN_Z * M + 200.0), 20000, .6, ('ArdentWaterSound',), auto=False)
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
    pump_house(p)
    salt_road(p)
    town(p)
    rent(p)
    junction(p)
    pan_draw(p)
    quarry_draw(p)
    railed = rails(p)
    yard_draw(p)
    mirror_field(p)
    works(p)
    forge(p)
    tower(p)
    control(p)
    kiln_lights(p)
    boathouse(p)
    sealed(p)
    cache(p, 5, 'Quarry Cache', *cm(30.0, 236.0))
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
            'sat_with': p.veiled, 'traces': len(p.traces), 'weaves': p.weaves, 'rails': railed, 'unset': p.unset, 'unvoiced': p.unvoiced[:20],
            'unvoiced_count': len(p.unvoiced), 'wards': len(p.unisons), 'knots_raised': raised, 'missing_assets': sorted(base.MISSING)[:60],
            'missing_count': len(base.MISSING), 'life': getattr(p, 'life', None), 'marks': {name: [round(v) for v in spot] for name, spot in p.marks.items()}}


# ---------------------------------------------------------------- the Center's sanctum current

def portal():
    """The current to Ardent in the Center's sanctum, shown once the Reckoning is done: a targeted spawn into
    L_CenterOfTheUniverse that replaces only its own earlier actors (labels 'Ardent Current...')."""
    base.open_level(CENTER_LEVEL)
    dirty = [pkg.get_name() for pkg in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError('unsaved changes in %s: save or discard them before ardent:portal' % ', '.join(dirty))
    actors = sub()
    removed = 0
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith('Ardent Current'):
            actors.destroy_actor(actor)
            removed += 1
    current = actors.spawn_actor_from_class(cls('BP_ArdentCurrent'), unreal.Vector(*PORTAL))
    current.set_actor_label('Ardent Current')
    current.set_folder_path('Center/Ardent')
    props(current, Need=',reckoning,', Dest=1, Radius=180.0)
    back = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*RETURN))
    back.set_actor_label('Ardent Current Return')
    back.set_folder_path('Center/Ardent')
    back.set_editor_property('tags', ['ArdentReturn'])
    arrival_off()
    base.save_level(CENTER_LEVEL)
    return {'level': CENTER_LEVEL, 'current': [round(v) for v in PORTAL], 'return': [round(v) for v in RETURN], 'removed': removed}
