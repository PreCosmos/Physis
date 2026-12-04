"""The level of Asteria (`asteria:level`): L_Asteria's land, pools, sky, light and scatter, from Tools/build_physis_asteria.py's
height.bin and scatter.json. Everything placed here goes in the outliner folder Asteria (the scenario's is
AsteriaScene), so a rebuild replaces only its own actors.

The look (author, 2026-11-19): realistic, night. Moonlight from the north-west, high and cold; no sun and no sky
atmosphere: the sky is SM_YT_Sky, a dome 30 km round the basin in M_AS_Sky (a deep blue-black, the moon, and the
stars hidden under the Shroud until BP_AsteriaDirector raises them, tag AsteriaSky). A thin cold haze in the low ground
and the Rift; the city's own lamps (the scenario's) carry the scene. Kathodos's meshes are regraded
(physis_asteria_tools.regrade) so its pale stone reads as moonlit. No post-process stylisation.
"""
import json
import math
import struct

import unreal

import physis_asteria_plan as plan
import physis_asteria_tools as T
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
    """Art/Meshes/Asteria/height.bin (float32 metres, index i * ny + j, i along x) with height.json."""

    def __init__(self):
        meta = json.loads((T.ART / 'height.json').read_text())
        self.half_x, self.half_y, self.cell = float(meta['half_x']), float(meta['half_y']), float(meta['cell'])
        self.nx, self.ny = int(meta['nx']), int(meta['ny'])
        self.water = float(meta.get('water', plan.WATER))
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

MOON_LUX = 1.1                     # moonlight (the game's exposure convention puts a day's sun at 15)
MOON_PITCH, MOON_YAW = -38.0, 150.0     # the light travels south-east and down: the moon stands high in the north-west
MOON_COLOUR = (.62, .72, 1.0)
LIFTED_LUX = 1.6                   # once the Shroud lifts the starlight adds to it (BP_AsteriaDirector)
SKY_RADIUS = 30000.0               # metres: the dome's radius
FOG = {'fog_density': .0016, 'fog_height_falloff': .09, 'start_distance': 1500.0, 'fog_max_opacity': .8, 'fog_cutoff_distance': 2500000.0}   # the dome (30 km) is never fogged
FOG_LOW = {'fog_density': .03, 'fog_height_falloff': .4, 'fog_height_offset': 2400.0}   # the haze lying in the low ground and the Rift
FOG_COLOUR, FOG_BRIGHT = (.20, .26, .42), .05
FOG_MOON, FOG_MOON_BRIGHT = (.60, .70, 1.0), .12
EXPOSURE = (.5, .5)                # EV100, fixed: the eye does not adapt the night into day (tuned from editor captures)
POST_CHANGES = {'bloom_intensity': .7, 'auto_exposure_bias': 0.0, 'vignette_intensity': .35, 'auto_exposure_min_brightness': EXPOSURE[0],
                'auto_exposure_max_brightness': EXPOSURE[1]}


def moon_direction():
    """The unit vector toward the moon (the opposite of the moonlight's travel)."""
    p, y = math.radians(MOON_PITCH), math.radians(MOON_YAW)
    return (-math.cos(p) * math.cos(y), -math.cos(p) * math.sin(y), -math.sin(p))


def spawn(cls, label, place=(0, 0, 0), rot=(0, 0, 0), folder=FOLDER + '/Light', tags=()):
    actor = actors().spawn_actor_from_class(cls, unreal.Vector(*place), unreal.Rotator(*rot))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    if tags:
        actor.set_editor_property('tags', list(tags))
    return actor


def sky(failed):
    """SM_YT_Sky round the basin in MI_AS_Sky (M_AS_Sky with the moon put where the moonlight comes from), tag
    AsteriaSky; custom primitive data 0 (the stars) starts at 0."""
    dome = unreal.load_asset(T.MESHES + '/SM_YT_Sky')
    if dome is None:
        failed.append('SM_YT_Sky not imported')
        return None
    md = moon_direction()
    mi = gt.instance('MI_AS_Sky', unreal.load_asset(T.MATS + '/M_AS_Sky'), [], [('MoonDir', md)], folder=T.MATS)
    actor = gl.mesh_actor('Night Sky', dome, (0, 0, 0), (0, 0, 0), SKY_RADIUS * CM / 100.0, folder=FOLDER + '/Light', collide=False, shadow=False,
                          tags=('AsteriaSky',))
    part = actor.static_mesh_component
    part.set_mobility(unreal.ComponentMobility.MOVABLE)
    part.set_material(0, mi)
    part.set_default_custom_primitive_data_float(0, 0.0)
    for key, value in (('cast_shadow', False), ('affect_distance_field_lighting', False), ('affect_dynamic_indirect_lighting', False),
                       ('visible_in_ray_tracing', False), ('bounds_scale', 1.0)):
        cn.try_set(part, key, value, failed)
    return actor


def look():
    failed = []
    sky(failed)
    moon = spawn(unreal.DirectionalLight, 'Moon', (0, 0, 30000), (0, MOON_PITCH, MOON_YAW), tags=('AsteriaMoon',))
    comp = moon.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity', MOON_LUX)
    comp.set_light_color(gt.linear(MOON_COLOUR))
    for key, value in (('atmosphere_sun_light', False), ('light_source_angle', .55), ('forward_shading_priority', 1),
                       ('dynamic_shadow_distance_movable_light', 30000.0), ('dynamic_shadow_cascades', 4), ('contact_shadow_length', .03),
                       ('indirect_lighting_intensity', 1.4), ('volumetric_scattering_intensity', 1.0)):
        cn.try_set(comp, key, value, failed)
    light = spawn(unreal.SkyLight, 'Sky Light', (0, 0, 20000))
    sc = light.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in (('real_time_capture', True), ('intensity', 2.2), ('lower_hemisphere_is_black', False)):
        cn.try_set(sc, key, value, failed)
    cn.try_set(sc, 'light_color', unreal.Color(r=150, g=175, b=255, a=255), failed)
    fog = spawn(unreal.ExponentialHeightFog, 'Haze', (0, 0, 0))
    haze = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    for key, value in FOG.items():
        cn.try_set(haze, key, value, failed)
    cn.try_set(haze, 'fog_inscattering_luminance', gt.linear(tuple(c * FOG_BRIGHT for c in FOG_COLOUR)), failed)
    cn.try_set(haze, 'sky_atmosphere_ambient_contribution_color_scale', gt.linear((0.0, 0.0, 0.0)), failed)
    cn.try_set(haze, 'directional_inscattering_luminance', gt.linear(tuple(c * FOG_MOON_BRIGHT for c in FOG_MOON)), failed)
    cn.try_set(haze, 'directional_inscattering_exponent', 10.0, failed)
    cn.try_set(haze, 'directional_inscattering_start_distance', 3000.0, failed)
    for key, value in gl.VOLUMETRIC:
        cn.try_set(haze, key, value, failed)
    try:
        layer = unreal.ExponentialHeightFogData()
        for key, value in FOG_LOW.items():
            layer.set_editor_property(key, value)
        haze.set_editor_property('second_fog_data', layer)
    except Exception as error:
        failed.append('second_fog_data: %s' % error)
    volume = spawn(unreal.PostProcessVolume, 'Asteria Look')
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
    return {'moon': [MOON_PITCH, MOON_YAW], 'moon_dir': [round(v, 3) for v in moon_direction()], 'failed': failed}


# ---------------------------------------------------------------- level file

def open_level(prefixes=(FOLDER,)):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError('stop Play before building Asteria')
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != LEVEL:
        dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if dirty:
            raise RuntimeError('unsaved changes in %s: save or discard them before asteria:level' % ', '.join(dirty))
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
    if name.startswith('SM_A'):
        return unreal.load_asset('/Game/Arche/Meshes/' + name)
    return unreal.load_asset(T.MESHES + '/' + name)


def terrain():
    missing = []
    for i in range(plan.TILES_X):
        for j in range(plan.TILES_Y):
            name = 'SM_YT_Terrain_%d_%d' % (i, j)
            if gl.mesh_actor('Terrain %d %d' % (i, j), mesh(name), (0, 0, 0), folder=FOLDER + '/Terrain') is None:
                missing.append(name)
    try:
        settings = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
        settings.set_editor_property('kill_z', -5000.0)
    except Exception:
        pass
    return {'tiles': plan.TILES_X * plan.TILES_Y, 'missing': missing}


def pools():
    """The Moon Pools' water: one sheet stretched over each pool at its surface (the terrain hides the edges)."""
    sheet = mesh('SM_YT_Pool')
    made = []
    for k, (x, y, hx, hy, rise, yaw) in enumerate(plan.POOLS):
        z = plan.pool_surface(k) * CM
        actor = gl.mesh_actor('Pool %d' % k, sheet, (x * CM, y * CM, z), (0, 0, yaw), (hx + 4.0, hy + 4.0, 1.0), folder=FOLDER + '/Water', collide=False,
                              shadow=False)
        if actor is not None:
            made.append(round(z))
    return {'pools': made}


# mesh: (collides, cull distance cm (0 never), casts shadow)
RULES = {'SM_GV_Grass': (False, 7000, False), 'SM_GS_Stone': (False, 25000, True), 'SM_AV_Crystal0': (False, 30000, True),
         'SM_AV_Crystal1': (True, 40000, True), 'SM_AN_Lantern': (True, 40000, True)}
RULE_DEFAULT = (True, 0, True)
OVERRIDES = {'SM_GS_Boulder': 'MI_AS_Scan_Boulder', 'SM_GS_Stone': 'MI_AS_Scan_Stone', 'SM_GS_CliffC': 'MI_AS_Scan_CliffC', 'SM_GV_Grass': 'MI_AS_NightGrass'}


def scatter():
    data = gt.read_json(T.ART / 'scatter.json')
    counts, failed, missing, swapped = {}, [], [], 0
    for name, rows in sorted(data.items()):
        asset = mesh(name)
        if asset is None:
            missing.append(name)
            continue
        collide, cull, shadow = RULES.get(name, RULE_DEFAULT)
        placed = [tuple(row) for row in rows]
        actor = gl.instanced('Scatter ' + name[6:], asset, placed, collide, cull, shadow, FOLDER + '/Scatter', failed, rt=not name.startswith('SM_GV_'))
        override = OVERRIDES.get(name)
        material = unreal.load_asset(T.MATS + '/' + override) if override else None
        for part in actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            for slot in range(max(1, part.get_num_materials())):
                if material is not None:
                    part.set_material(slot, material)
                else:
                    new = T.twin(part.get_material(slot)) or T.lamp_twin(part.get_material(slot), name)
                    if new is not None:
                        part.set_material(slot, new)
                        swapped += 1
        counts[name] = len(placed)
    return {'instances': counts, 'total': sum(counts.values()), 'missing': missing, 'regraded_slots': swapped, 'failed': sorted(set(failed))}


def start(g):
    """Where editor play starts (the Moon Gate), and the level's directors: BP_Awakening marks an open-world level for
    the shared graphs (TestArrival off); BP_AsteriaDirector marks Asteria and runs what is its own."""
    x, y = plan.GATE_STILL[0] * CM, plan.GATE_STILL[1] * CM
    sub = actors()
    if not any(isinstance(actor, unreal.PlayerStart) for actor in sub.get_all_level_actors()):
        player = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, g.at(x, y) + 120), unreal.Rotator(0, 0, 0))
        player.set_actor_label('Physis Arrives')
        player.set_folder_path(FOLDER)
    made = []
    lx, ly = plan.GATE[0] * CM, plan.GATE[1] * CM
    for name, label in (('BP_Awakening', 'Awakening Director'), ('BP_AsteriaDirector', 'Asteria Director')):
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
    report['pools'] = pools()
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
    elif part == 'pools':
        report = {'removed': open_level((FOLDER + '/Water',)), 'pools': pools()}
    elif part == 'start':
        report = {'removed': open_level((FOLDER + '/Director',)), 'start': start(Ground())}
    else:
        raise ValueError('unknown asteria level part ' + part)
    save_level()
    return report
