"""The level of Aithra (`aithra:level`): L_Aithra's land, water, light, sky, rain and scatter, from
Tools/build_physis_aithra.py's height.bin and scatter.json. Everything placed here goes in the outliner folder Aithra
(the scenario's is AithraScene), so a rebuild replaces only its own actors.

The look (author, 2026-11-22): realistic, storm and rain. There is no atmosphere actor: the sky is SM_KT_Sky, a dome
30 km round the valley in M_AI_Storm (a low overcast driven by the wind, lit from inside by lightning), and the sky
light captures it, so the whole valley is lit by the cloud. A weak grey light comes down through the overcast; rain
falls on shells that follow Physis (SM_KT_Rain, tag AithraRain); a wet haze hides the crags a kilometre off; every
surface is wet (the materials) and water stands on the roads and the Mirror Court and runs in the Spate. Lightning is a
second directional light the director shows for an instant (tag AithraFlash). When the Mantle opens, BP_AithraDirector
tears the cloud open (the dome's custom primitive data 0), lets the overcast light fall and brings up a low sun under
the cloud from the west-south-west (tags AithraOvercast, AithraSun), and hides the rain and the rods' sparks
(AithraScar). Exposure moves in a narrow range, so the valley brightens as it would. No post-process stylisation.
"""
import json
import math
import struct

import unreal

import physis_aithra_plan as plan
import physis_aithra_tools as T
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
    """Art/Meshes/Aithra/height.bin (float32 metres, index i * ny + j, i along x) with height.json."""

    def __init__(self):
        meta = json.loads((T.ART / 'height.json').read_text())
        self.half_x, self.half_y, self.cell = float(meta['half_x']), float(meta['half_y']), float(meta['cell'])
        self.nx, self.ny = int(meta['nx']), int(meta['ny'])
        self.water = float(meta.get('court_z', plan.COURT_Z))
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

OVERCAST_LUX = 1.6                 # the grey light that comes down through the cloud while the Mantle stands
OVERCAST_AFTER = .35               # and what is left of it under the torn cloud (BP_AithraDirector lerps it)
OVERCAST_PITCH, OVERCAST_YAW = -72.0, (plan.SUN_BEARING + 180.0) % 360.0
OVERCAST_COLOUR = (.78, .84, .95)
SUN_LUX = 9.0                      # the low sun that comes in when the Mantle opens (0 until then)
SUN_PITCH = -plan.CLEAR_ELEVATION
SUN_YAW = (plan.CLEAR_BEARING + 180.0) % 360.0
SUN_COLOUR = (1.0, .80, .56)
FLASH_LUX = 14.0                   # lightning
FLASH_COLOUR = (.80, .86, 1.0)
SKY_LUX = 1.0
SKY_RADIUS = 30000.0               # metres
EXPOSURE = (.6, 2.4)               # EV100: the storm sits near 1, the opened sky near 2.4 (tuned from editor captures)
POST_CHANGES = {'bloom_intensity': .45, 'auto_exposure_bias': 0.0, 'vignette_intensity': .3, 'auto_exposure_min_brightness': EXPOSURE[0],
                'auto_exposure_max_brightness': EXPOSURE[1], 'local_exposure_shadow_contrast_scale': .85, 'local_exposure_highlight_contrast_scale': .8}
FOG = {'fog_density': .03, 'fog_height_falloff': .05, 'start_distance': 600.0, 'fog_max_opacity': .93, 'fog_cutoff_distance': 0.0}
FOG_COLOUR, FOG_BRIGHT = (.50, .53, .60), .34      # matches the dome's Haze at the horizon
FOG_SUN, FOG_SUN_BRIGHT = (1.0, .82, .60), .0


def spawn(cls, label, place=(0, 0, 0), rot=(0, 0, 0), folder=FOLDER + '/Light', tags=()):
    actor = actors().spawn_actor_from_class(cls, unreal.Vector(*place), unreal.Rotator(*rot))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    if tags:
        actor.set_editor_property('tags', list(tags))
    return actor


def sky(failed):
    """SM_KT_Sky round the valley in MI_AI_Storm (M_AI_Storm with the sun put where the low sun will come from), tag
    AithraSky; custom primitive data 0 (the opening) and 1 (lightning) start at 0."""
    dome = unreal.load_asset(T.MESHES + '/SM_KT_Sky')
    if dome is None:
        failed.append('SM_KT_Sky not imported')
        return None
    sd = plan.sun_dir(plan.CLEAR_ELEVATION, plan.CLEAR_BEARING)
    b = math.radians(plan.WIND_BEARING)
    wind = (-math.cos(b) * .03, -math.sin(b) * .03, 0.0)      # the deck moves away from where the wind comes from
    mi = gt.instance('MI_AI_Storm', unreal.load_asset(T.MATS + '/M_AI_Storm'), [], [('SunDir', sd), ('Wind', wind)], folder=T.MATS)
    actor = gl.mesh_actor('Storm Sky', dome, (0, 0, 0), (0, 0, 0), SKY_RADIUS * CM / 100.0, folder=FOLDER + '/Light', collide=False, shadow=False,
                          tags=('AithraSky',))
    part = actor.static_mesh_component
    part.set_mobility(unreal.ComponentMobility.MOVABLE)
    part.set_material(0, mi)
    part.set_default_custom_primitive_data_float(0, 0.0)
    part.set_default_custom_primitive_data_float(1, 0.0)
    for key, value in (('cast_shadow', False), ('affect_distance_field_lighting', False), ('affect_dynamic_indirect_lighting', False),
                       ('visible_in_ray_tracing', False), ('bounds_scale', 1.0)):
        cn.try_set(part, key, value, failed)
    return actor


def rain(g, failed):
    """SM_KT_Rain at the Lee (the director keeps it on Physis every frame; hidden in the Eye and once the Mantle opens)."""
    shells = unreal.load_asset(T.MESHES + '/SM_KT_Rain')
    if shells is None:
        failed.append('SM_KT_Rain not imported')
        return None
    x, y = plan.LEE_STILL[0] * CM, plan.LEE_STILL[1] * CM
    actor = gl.mesh_actor('Rain', shells, (x, y, g.at(x, y) + 100.0), folder=FOLDER + '/Light', collide=False, shadow=False, tags=('AithraRain',))
    part = actor.static_mesh_component
    part.set_mobility(unreal.ComponentMobility.MOVABLE)
    look_ = unreal.load_asset(T.MATS + '/MI_AI_Rain')
    if look_ is not None:
        part.set_material(0, look_)
    for key, value in (('cast_shadow', False), ('affect_distance_field_lighting', False), ('affect_dynamic_indirect_lighting', False),
                       ('visible_in_ray_tracing', False), ('translucency_sort_priority', 50), ('bounds_scale', 2.0)):
        cn.try_set(part, key, value, failed)
    return actor


def directional(label, lux, colour, pitch, yaw, tags, failed, angle=.53, shadows=True, scatter=.6, priority=0):
    light = spawn(unreal.DirectionalLight, label, (0, 0, 30000), (0, pitch, yaw), tags=tags)
    comp = light.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity', lux)
    comp.set_light_color(gt.linear(colour))
    for key, value in (('atmosphere_sun_light', False), ('light_source_angle', angle), ('forward_shading_priority', priority), ('cast_shadows', shadows),
                       ('dynamic_shadow_distance_movable_light', 40000.0), ('dynamic_shadow_cascades', 4), ('contact_shadow_length', .05),
                       ('indirect_lighting_intensity', 1.2), ('volumetric_scattering_intensity', scatter)):
        cn.try_set(comp, key, value, failed)
    return light


def look(g=None):
    failed = []
    sky(failed)
    directional('Overcast', OVERCAST_LUX, OVERCAST_COLOUR, OVERCAST_PITCH, OVERCAST_YAW, ('AithraOvercast',), failed, angle=12.0, scatter=.3, priority=2)
    directional('Low Sun', 0.0, SUN_COLOUR, SUN_PITCH, SUN_YAW, ('AithraSun',), failed, angle=.6, scatter=1.6, priority=3)
    flash = directional('Lightning', FLASH_LUX, FLASH_COLOUR, -58.0, 115.0, ('AithraFlash',), failed, angle=1.5, scatter=1.0)
    flash.set_actor_hidden_in_game(True)
    light = spawn(unreal.SkyLight, 'Sky Light', (0, 0, 20000))
    sc = light.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in (('real_time_capture', True), ('intensity', SKY_LUX), ('lower_hemisphere_is_black', False)):
        cn.try_set(sc, key, value, failed)
    # Two hazes, one shown at a time: the storm's (AithraScar: gone when the Mantle opens) and the clear air's after it
    # (AithraBloom: thin, warm toward the low sun, so the torn cloud and the blue above it are seen).
    for label, tag, values, colour, bright, sun_bright, hidden in (
            ('Rain Haze', 'AithraScar', FOG, FOG_COLOUR, FOG_BRIGHT, FOG_SUN_BRIGHT, False),
            ('Clear Haze', 'AithraBloom', dict(FOG, fog_density=.006, fog_max_opacity=.6, start_distance=1500.0), (.62, .66, .74), .5, .9, True)):
        fog = spawn(unreal.ExponentialHeightFog, label, (0, 0, 2000), tags=(tag,))
        haze = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
        for key, value in values.items():
            cn.try_set(haze, key, value, failed)
        cn.try_set(haze, 'fog_inscattering_luminance', gt.linear(tuple(c * bright for c in colour)), failed)
        cn.try_set(haze, 'directional_inscattering_luminance', gt.linear(tuple(c * sun_bright for c in FOG_SUN)), failed)
        cn.try_set(haze, 'directional_inscattering_exponent', 8.0, failed)
        cn.try_set(haze, 'enable_volumetric_fog', True, failed)
        cn.try_set(haze, 'volumetric_fog_scattering_distribution', .6, failed)
        cn.try_set(haze, 'volumetric_fog_extinction_scale', 1.2, failed)
        cn.try_set(haze, 'volumetric_fog_distance', 9000.0, failed)
        if hidden:
            fog.set_actor_hidden_in_game(True)
    volume = spawn(unreal.PostProcessVolume, 'Aithra Look')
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
    if g is not None:
        rain(g, failed)
    return {'overcast': [OVERCAST_PITCH, OVERCAST_YAW], 'sun': [SUN_PITCH, SUN_YAW], 'failed': failed}


# ---------------------------------------------------------------- level file

def open_level(prefixes=(FOLDER,)):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError('stop Play before building Aithra')
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != LEVEL:
        dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if dirty:
            raise RuntimeError('unsaved changes in %s: save or discard them before aithra:level' % ', '.join(dirty))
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
    if name.startswith(('SM_AN_', 'SM_AV_')):
        return unreal.load_asset('/Game/Arche/Meshes/' + name)
    return unreal.load_asset(T.MESHES + '/' + name)


def terrain():
    missing = []
    for i in range(plan.TILES_X):
        for j in range(plan.TILES_Y):
            name = 'SM_KT_Terrain_%d_%d' % (i, j)
            if gl.mesh_actor('Terrain %d %d' % (i, j), mesh(name), (0, 0, 0), folder=FOLDER + '/Terrain') is None:
                missing.append(name)
    return {'tiles': plan.TILES_X * plan.TILES_Y, 'missing': missing}


def water(g):
    """The rain standing on the Mirror Court, the pool at the Cistern's floor, and the torrent in the Spate (all without
    collision: she wades)."""
    made = []
    sheet = mesh('SM_KT_CourtWater')
    if sheet is not None:
        gl.mesh_actor('Court Water', sheet, (0, 0, (plan.COURT_Z + plan.COURT_WATER) * CM), folder=FOLDER + '/Water', collide=False, shadow=False)
        made.append('Court Water')
    disc = mesh('SM_KT_Disc')
    if disc is not None:
        floor = (plan.COURT_Z - plan.CISTERN_DEPTH) * CM
        r = plan.CISTERN_R - 4.5
        gl.mesh_actor('Cistern Pool', disc, (plan.CISTERN[0] * CM, plan.CISTERN[1] * CM, floor + 35.0), scale=(r, r, 1.0), folder=FOLDER + '/Water',
                      collide=False, shadow=False)
        made.append('Cistern Pool')
    torrent = mesh('SM_KT_Spate')
    if torrent is not None:
        actor = gl.mesh_actor('Spate Torrent', torrent, (0, 0, 0), folder=FOLDER + '/Water', collide=False, shadow=False)
        look_ = unreal.load_asset(T.MATS + '/MI_AI_Torrent')
        if look_ is not None:
            actor.static_mesh_component.set_material(0, look_)
        made.append('Spate Torrent')
    return {'made': made}


# mesh: (collides, cull distance cm (0 never), casts shadow)
RULES = {'SM_KN_Tuft': (False, 6000, False), 'SM_KN_Scrub0': (False, 26000, True), 'SM_KN_Scrub1': (False, 18000, True),
         'SM_GS_Stone': (False, 25000, True), 'SM_KN_Rod': (True, 0, True), 'SM_KN_RodSpark': (False, 0, False), 'SM_KT_Disc': (False, 14000, False),
         'SM_AN_Lantern': (True, 40000, True), 'SM_AV_Crystal0': (True, 30000, True), 'SM_AV_Crystal1': (True, 30000, True),
         'SM_AV_Crystal2': (True, 30000, True),
         # the Grove's plants: grass and ferns draw near her only and throw no shadow; trees always stand and shadow
         'SM_GV_Grass': (False, 6500, False), 'SM_GS_FernA': (False, 9000, False), 'SM_GS_FernB': (False, 9000, False),
         'SM_GS_FernC': (False, 9000, False), 'SM_GS_FernD': (False, 9000, False), 'SM_GV_Bush': (False, 16000, True),
         'SM_GV_Sapling': (False, 22000, True)}
PLANTS = ('SM_GV_', 'SM_GS_Fern')     # never in the ray-traced scene (their cards cost too much there)
RULE_DEFAULT = (True, 0, True)
OVERRIDES = {'SM_GS_Boulder': 'MI_AI_Scan_Boulder', 'SM_GS_Stone': 'MI_AI_Scan_Stone'}
TAGS = {'SM_KN_RodSpark': ('AithraScar',)}


def scatter():
    """The instanced scatter. Kathodos's meshes wear their wet twins (physis_aithra_tools.twin)."""
    data = gt.read_json(T.ART / 'scatter.json')
    counts, failed, missing, swapped = {}, [], [], 0
    for name, rows in sorted(data.items()):
        asset = mesh(name)
        if asset is None:
            missing.append(name)
            continue
        collide, cull, shadow = RULES.get(name, RULE_DEFAULT)
        placed = [tuple(row) for row in rows]
        actor = gl.instanced('Scatter ' + name[6:], asset, placed, collide, cull, shadow, FOLDER + '/Scatter', failed,
                             rt=not name.startswith(('SM_KN_Tuft', 'SM_KN_Scrub', 'SM_KT_Disc', 'SM_KN_RodSpark') + PLANTS), tags=TAGS.get(name, ()))
        override = OVERRIDES.get(name)
        material = unreal.load_asset(T.MATS + '/' + override) if override else None
        for part in actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            for slot in range(max(1, part.get_num_materials())):
                new = material or T.twin(part.get_material(slot))
                if new is not None and new != part.get_material(slot):
                    part.set_material(slot, new)
                    swapped += 1
        counts[name] = len(placed)
    return {'instances': counts, 'total': sum(counts.values()), 'missing': missing, 'regraded_slots': swapped, 'failed': sorted(set(failed))}


def start(g):
    """Where editor play starts (the Lee), and the level's directors: BP_Awakening marks an open-world level for
    the shared graphs (TestArrival off); BP_AithraDirector marks Aithra and runs what is its own."""
    x, y = plan.LEE_STILL[0] * CM, plan.LEE_STILL[1] * CM
    sub = actors()
    if not any(isinstance(actor, unreal.PlayerStart) for actor in sub.get_all_level_actors()):
        player = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, g.at(x, y) + 120), unreal.Rotator(0, 0, 0))
        player.set_actor_label('Physis Arrives')
        player.set_folder_path(FOLDER)
    made = []
    lx, ly = plan.LEE[0] * CM, plan.LEE[1] * CM
    for name, label in (('BP_Awakening', 'Awakening Director'), ('BP_AithraDirector', 'Aithra Director')):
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
    report['look'] = look(g)
    report['scatter'] = scatter()
    report['start'] = start(g)
    save_level()
    return report


def execute(part):
    if part == 'look':
        report = {'removed': open_level((FOLDER + '/Light',)), 'look': look(Ground())}
    elif part == 'scatter':
        report = {'removed': open_level((FOLDER + '/Scatter',)), 'scatter': scatter()}
    elif part == 'water':
        report = {'removed': open_level((FOLDER + '/Water',)), 'water': water(Ground())}
    elif part == 'start':
        report = {'removed': open_level((FOLDER + '/Director',)), 'start': start(Ground())}
    else:
        raise ValueError('unknown aithra level part ' + part)
    save_level()
    return report
