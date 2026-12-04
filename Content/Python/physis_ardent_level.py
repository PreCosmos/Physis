"""The level of Ardent (`ardent:level`): L_Ardent's land, water, light and scatter, from Tools/build_physis_ardent.py's
height.bin and scatter.json. Everything placed here goes in the outliner folder Ardent (the scenario's is ArdentScene),
so a rebuild replaces only its own actors.

The look (author, 2026-11-20): realistic, harsh noon. A white sun 76 degrees up in the south-south-east, small and
hard, so shadows are short and black under everything; a real atmosphere with more dust in it than Earth's other
skies here, so the sky is pale and bleached toward the horizon; a warm haze over the far basin; the ground's own light
thrown back into every shadow (Lumen). Exposure is fixed, tuned from editor captures. When the Kiln stops,
BP_ArdentDirector shows the stowed mirrors (tag ArdentBloom) instead of the aimed ones (ArdentScar), raises the Pan's
water (tag ArdentWater) and lets the sinkhole's brine become a pool. No post-process stylisation.
"""
import json
import math
import struct

import unreal

import physis_ardent_plan as plan
import physis_ardent_tools as T
import physis_conclave_tools as cn
import physis_gameplay_tools as game
import physis_grove_level as gl
import physis_grove_tools as gt

CM = T.CM
FOLDER = T.FOLDER
LEVEL = T.LEVEL
library = unreal.EditorAssetLibrary


def actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


class Ground:
    """Art/Meshes/Ardent/height.bin (float32 metres, index i * ny + j, i along x) with height.json."""

    def __init__(self):
        meta = json.loads((T.ART / 'height.json').read_text())
        self.half_x, self.half_y, self.cell = float(meta['half_x']), float(meta['half_y']), float(meta['cell'])
        self.nx, self.ny = int(meta['nx']), int(meta['ny'])
        self.water = float(meta.get('pan_z', plan.PAN_Z))
        self.h = struct.unpack('<%df' % (self.nx * self.ny), (T.ART / 'height.bin').read_bytes()[:self.nx * self.ny * 4])

    def metres(self, x, y):
        fx, fy = (x + self.half_x) / self.cell, (y + self.half_y) / self.cell
        i, j = max(0, min(int(math.floor(fx)), self.nx - 2)), max(0, min(int(math.floor(fy)), self.ny - 2))
        u, v = min(max(fx - i, 0.0), 1.0), min(max(fy - j, 0.0), 1.0)
        h, n = self.h, self.ny
        return h[i * n + j] * (1 - u) * (1 - v) + h[(i + 1) * n + j] * u * (1 - v) + h[i * n + j + 1] * (1 - u) * v + h[(i + 1) * n + j + 1] * u * v

    def at(self, x, y):
        """Ground height in cm at Unreal (x, y) in cm."""
        return self.metres(x / CM, y / CM) * CM


# ---------------------------------------------------------------- the look

SUN_LUX = 18.0                     # noon: a little over the game's day (15)
SUN_PITCH = -plan.SUN_ELEVATION     # the light travels down and north-north-west: the sun stands high in the south-south-east
SUN_YAW = (plan.SUN_BEARING + 180.0) % 360.0
SUN_COLOUR = (1.0, .98, .94)
SKY_LUX = 1.0
SKY_LUMINANCE = (3.0, 3.0, 3.0)     # the atmosphere's sky_luminance_factor (see look())
EXPOSURE = (2.1, 2.1)              # EV100, fixed (tuned from editor captures: mid-grey under an 18 lux sun sits near 2.2)
POST_CHANGES = {'bloom_intensity': .35, 'auto_exposure_bias': 0.0, 'vignette_intensity': .18, 'auto_exposure_min_brightness': EXPOSURE[0],
                'auto_exposure_max_brightness': EXPOSURE[1], 'local_exposure_shadow_contrast_scale': .85, 'local_exposure_highlight_contrast_scale': .8}
FOG = {'fog_density': .01, 'fog_height_falloff': .1, 'start_distance': 2000.0, 'fog_max_opacity': .75, 'fog_cutoff_distance': 0.0}
FOG_COLOUR, FOG_BRIGHT = (.78, .70, .58), .58
FOG_SUN, FOG_SUN_BRIGHT = (1.0, .92, .78), .35


def spawn(cls, label, place=(0, 0, 0), rot=(0, 0, 0), folder=FOLDER + '/Light', tags=()):
    actor = actors().spawn_actor_from_class(cls, unreal.Vector(*place), unreal.Rotator(*rot))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    if tags:
        actor.set_editor_property('tags', list(tags))
    return actor


def look():
    failed = []
    sky = spawn(unreal.SkyAtmosphere, 'Atmosphere')
    sa = sky.get_component_by_class(unreal.SkyAtmosphereComponent)
    # Dust: three times the aerosols of a clear day, Epic's absorption (at five times it the noon sky went navy), and
    # aerial perspective six times as deep, so the cliffs a kilometre off fade into a pale haze. The sky's own light is
    # tripled: under the fixed exposure the ground is tuned to, a physical sky read as dusk (captures, 2026-11-21).
    for key, value in (('mie_scattering_scale', .03), ('mie_anisotropy', .8), ('mie_absorption_scale', .00044),
                       ('multi_scattering_factor', 1.0), ('rayleigh_scattering_scale', .0331), ('aerial_pespective_view_distance_scale', 6.0)):
        cn.try_set(sa, key, value, failed)
    cn.try_set(sa, 'sky_luminance_factor', gt.linear(SKY_LUMINANCE), failed)
    cn.try_set(sa, 'ground_albedo', unreal.Color(r=120, g=96, b=72, a=255), failed)
    cn.try_set(sa, 'mie_scattering', gt.linear((.86, .80, .72)), failed)
    sun = spawn(unreal.DirectionalLight, 'Sun', (0, 0, 30000), (0, SUN_PITCH, SUN_YAW), tags=('ArdentSun',))
    comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity', SUN_LUX)
    comp.set_light_color(gt.linear(SUN_COLOUR))
    for key, value in (('atmosphere_sun_light', True), ('light_source_angle', .53), ('forward_shading_priority', 1),
                       ('dynamic_shadow_distance_movable_light', 40000.0), ('dynamic_shadow_cascades', 4), ('contact_shadow_length', .05),
                       ('indirect_lighting_intensity', 1.2), ('volumetric_scattering_intensity', .6)):
        cn.try_set(comp, key, value, failed)
    light = spawn(unreal.SkyLight, 'Sky Light', (0, 0, 20000))
    sc = light.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in (('real_time_capture', True), ('intensity', SKY_LUX), ('lower_hemisphere_is_black', False)):
        cn.try_set(sc, key, value, failed)
    fog = spawn(unreal.ExponentialHeightFog, 'Dust Haze', (0, 0, 0))
    haze = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    for key, value in FOG.items():
        cn.try_set(haze, key, value, failed)
    cn.try_set(haze, 'fog_inscattering_luminance', gt.linear(tuple(c * FOG_BRIGHT for c in FOG_COLOUR)), failed)
    cn.try_set(haze, 'directional_inscattering_luminance', gt.linear(tuple(c * FOG_SUN_BRIGHT for c in FOG_SUN)), failed)
    cn.try_set(haze, 'directional_inscattering_exponent', 6.0, failed)
    cn.try_set(haze, 'directional_inscattering_start_distance', 3000.0, failed)
    cn.try_set(haze, 'enable_volumetric_fog', False, failed)
    volume = spawn(unreal.PostProcessVolume, 'Ardent Look')
    volume.set_editor_property('unbound', True)
    settings = volume.settings
    for key, value in gl.POST:
        try:
            settings.set_editor_property(key, POST_CHANGES.get(key, value))
        except Exception as error:
            failed.append('%s: %s' % (key, error))
    blendables = unreal.WeightedBlendables()   # no post-process material
    blendables.set_editor_property('array', [])
    settings.set_editor_property('weighted_blendables', blendables)
    volume.set_editor_property('settings', settings)
    return {'sun': [SUN_PITCH, SUN_YAW], 'failed': failed}


# ---------------------------------------------------------------- level file

def open_level(prefixes=(FOLDER,)):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError('stop Play before building Ardent')
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != LEVEL:
        dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if dirty:
            raise RuntimeError('unsaved changes in %s: save or discard them before ardent:level' % ', '.join(dirty))
        if library.does_asset_exist(LEVEL):
            les.load_level(LEVEL)
        elif not les.new_level(LEVEL):
            raise RuntimeError('could not create ' + LEVEL)
    sub = actors()
    removed = 0
    for actor in sub.get_all_level_actors():
        folder = str(actor.get_folder_path())
        if not isinstance(actor, unreal.WorldSettings) and any(folder == p or folder.startswith(p + '/') for p in prefixes):
            sub.destroy_actor(actor)
            removed += 1
    return removed


def save_level():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    path = world.get_path_name().split('.')[0]
    if path != LEVEL:
        raise RuntimeError('%s is open, not %s: nothing saved' % (path, LEVEL))
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()


def mesh(name):
    if name.startswith('SM_GS_'):
        return unreal.load_asset(gt.SCANS + '/' + name)
    if name.startswith('SM_GV_'):
        return unreal.load_asset(gt.MESHES + '/' + name)
    if name == 'SM_DN_HelioStowed':
        return unreal.load_asset(T.MESHES + '/SM_DN_HelioMirror')
    return unreal.load_asset(T.MESHES + '/' + name)


def terrain():
    missing = []
    for i in range(plan.TILES_X):
        for j in range(plan.TILES_Y):
            name = 'SM_DT_Terrain_%d_%d' % (i, j)
            if gl.mesh_actor('Terrain %d %d' % (i, j), mesh(name), (0, 0, 0), folder=FOLDER + '/Terrain') is None:
                missing.append(name)
    return {'tiles': plan.TILES_X * plan.TILES_Y, 'missing': missing}


def water(g):
    """The Pan's water (hidden under the crust until the Kiln stops: tags ArdentBloom, ArdentWater; the director raises
    it), the sinkhole's forced brine at its floor (ArdentScar) and the clear pool that takes its place (ArdentBloom)."""
    made = []
    sheet = mesh('SM_DT_PanWater')
    if sheet is not None:
        pan = gl.mesh_actor('Pan Water', sheet, (0, 0, (plan.PAN_Z - .3) * CM), folder=FOLDER + '/Water', collide=False, shadow=False,
                            tags=('ArdentBloom', 'ArdentWater'))
        pan.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        pan.set_actor_hidden_in_game(True)
        made.append('Pan Water')
    disc = mesh('SM_DT_Brine')
    if disc is not None:
        floor = (plan.PAN_Z - plan.SINK_DEPTH) * CM
        r = (plan.SINK_R - 4.5) * 1.0
        brine = gl.mesh_actor('Sinkhole Brine', disc, (plan.SINK[0] * CM, plan.SINK[1] * CM, floor + 35.0), scale=(r, r, 1.0), folder=FOLDER + '/Water',
                              collide=False, shadow=False, tags=('ArdentScar',))
        pool = gl.mesh_actor('Sinkhole Pool', disc, (plan.SINK[0] * CM, plan.SINK[1] * CM, floor + 60.0), scale=(r, r, 1.0), folder=FOLDER + '/Water',
                             collide=False, shadow=False, tags=('ArdentBloom',))
        pool.static_mesh_component.set_material(0, unreal.load_asset(T.MATS + '/MI_AD_Water'))
        pool.set_actor_hidden_in_game(True)
        made += [brine.get_actor_label(), pool.get_actor_label()]
    return {'made': made}


# mesh: (collides, cull distance cm (0 never), casts shadow)
RULES = {'SM_DN_Tuft': (False, 6000, False), 'SM_DN_Scrub0': (False, 26000, True), 'SM_DN_Scrub1': (False, 18000, True), 'SM_DN_Pole': (False, 40000, True),
         'SM_GS_Stone': (False, 25000, True), 'SM_DN_HelioMirror': (False, 0, True), 'SM_DN_HelioStowed': (False, 0, True), 'SM_DN_HelioPost': (True, 30000, True)}
RULE_DEFAULT = (True, 0, True)
OVERRIDES = {'SM_GS_Boulder': 'MI_AD_Scan_Boulder', 'SM_GS_Stone': 'MI_AD_Scan_Stone'}
RULES.update({'SM_GS_StumpA': (True, 30000, True), 'SM_GS_StumpB': (True, 30000, True), 'SM_GS_LogA': (True, 30000, True)})
TAGS = {'SM_DN_HelioMirror': ('ArdentScar',), 'SM_DN_HelioStowed': ('ArdentBloom',)}


def scatter():
    data = gt.read_json(T.ART / 'scatter.json')
    counts, failed, missing = {}, [], []
    for name, rows in sorted(data.items()):
        asset = mesh(name)
        if asset is None:
            missing.append(name)
            continue
        collide, cull, shadow = RULES.get(name, RULE_DEFAULT)
        placed = [tuple(row) for row in rows]
        actor = gl.instanced('Scatter ' + name[6:], asset, placed, collide, cull, shadow, FOLDER + '/Scatter', failed, rt=not name.startswith(('SM_DN_Tuft', 'SM_DN_Scrub')),
                             tags=TAGS.get(name, ()), hidden=name == 'SM_DN_HelioStowed')
        override = OVERRIDES.get(name)
        material = unreal.load_asset(T.MATS + '/' + override) if override else None
        if material is not None:
            for part in actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
                for slot in range(max(1, part.get_num_materials())):
                    part.set_material(slot, material)
        counts[name] = len(placed)
    return {'instances': counts, 'total': sum(counts.values()), 'missing': missing, 'failed': sorted(set(failed))}


def start(g):
    """Where editor play starts (the Pump House), and the level's directors: BP_Awakening marks an open-world level for
    the shared graphs (TestArrival off); BP_ArdentDirector marks Ardent and runs what is its own."""
    x, y = plan.PUMP_STILL[0] * CM, plan.PUMP_STILL[1] * CM
    sub = actors()
    if not any(isinstance(actor, unreal.PlayerStart) for actor in sub.get_all_level_actors()):
        player = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, g.at(x, y) + 120), unreal.Rotator(0, 0, 0))
        player.set_actor_label('Physis Arrives')
        player.set_folder_path(FOLDER)
    made = []
    lx, ly = plan.PUMP_HOUSE[0] * CM, plan.PUMP_HOUSE[1] * CM
    for name, label in (('BP_Awakening', 'Awakening Director'), ('BP_ArdentDirector', 'Ardent Director')):
        blueprint = unreal.load_asset(game.BLUEPRINTS + '/' + name)
        if blueprint is None:
            continue
        actor = sub.spawn_actor_from_class(blueprint.generated_class(), unreal.Vector(lx, ly, g.at(lx, ly)))
        actor.set_actor_label(label)
        actor.set_folder_path(FOLDER + '/Director')
        if name == 'BP_Awakening':
            actor.set_editor_property('TestArrival', False)
        made.append(label)
    return {'directors': made}


def build_level():
    report = {'removed': open_level()}
    g = Ground()
    report['terrain'] = terrain()
    report['water'] = water(g)
    report['look'] = look()
    report['scatter'] = scatter()
    report['start'] = start(g)
    save_level()
    return report


def execute(part):
    if part == 'look':
        report = {'removed': open_level((FOLDER + '/Light',)), 'look': look()}
    elif part == 'scatter':
        report = {'removed': open_level((FOLDER + '/Scatter',)), 'scatter': scatter()}
    elif part == 'water':
        report = {'removed': open_level((FOLDER + '/Water',)), 'water': water(Ground())}
    elif part == 'start':
        report = {'removed': open_level((FOLDER + '/Director',)), 'start': start(Ground())}
    else:
        raise ValueError('unknown ardent level part ' + part)
    save_level()
    return report
