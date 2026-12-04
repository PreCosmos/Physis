"""The level of the Threshold (`threshold:level`): L_Threshold's land, sky, light and scatter, from
Tools/build_physis_threshold.py's height.bin and scatter.json. Everything placed here goes in the outliner folder
Threshold (the scenario's is ThresholdScene), so a rebuild replaces only its own actors.

The look (author, 2026-11-20): realistic, deep space. A white sun in the south-east, 34 degrees up (just clear of the
crater's rim from anywhere on the floor), hard and small, so every shadow is long and black; no sky atmosphere and no fog (there is almost no air); a sky light barely
there, so what the sun does not reach is lit only by what the sunlit ground throws back (Lumen). The sky is SM_TT_Sky, a
dome 30 km round the crater in M_TH_Sky: black, the galaxy, the stars, the sun's disc, the two named stars. Exposure
is fixed. No post-process stylisation.
"""
import json
import math
import struct

import unreal

import physis_threshold_plan as plan
import physis_threshold_tools as T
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
    """Art/Meshes/Threshold/height.bin (float32 metres, index i * ny + j, i along x) with height.json."""

    def __init__(self):
        meta = json.loads((T.ART / 'height.json').read_text())
        self.half_x, self.half_y, self.cell = float(meta['half_x']), float(meta['half_y']), float(meta['cell'])
        self.nx, self.ny = int(meta['nx']), int(meta['ny'])
        self.water = float(meta.get('water', plan.WATER))
        self.craters = [tuple(c) for c in meta.get('craters', [])]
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

SUN_LUX = 18.0                     # a vacuum sun, a little over the game's day (15): nothing in the way
SUN_PITCH, SUN_YAW = -34.0, 305.0  # the light travels north-west and down: the sun stands 34 degrees up in the south-east, over the rim
SUN_COLOUR = (1.0, .98, .95)
SKY_LUX = .12                      # starlight and the galaxy: almost nothing
SKY_RADIUS = 30000.0               # metres: the dome's radius
EXPOSURE = (2.6, 2.6)              # EV100, fixed: tuned from editor captures
POST_CHANGES = {'bloom_intensity': .45, 'auto_exposure_bias': 0.0, 'vignette_intensity': .25, 'auto_exposure_min_brightness': EXPOSURE[0],
                'auto_exposure_max_brightness': EXPOSURE[1]}
# The two named stars (unit vectors toward them): the Sun in the north-west, Arche's in the north-east.
SOL = (-25.0, 18.0)                # bearing from north (degrees, toward west negative), elevation
ARCHE_STAR = (50.0, 20.0)


def toward(bearing, elevation):
    b, e = math.radians(bearing), math.radians(elevation)
    return (math.cos(e) * math.cos(b), math.cos(e) * math.sin(b), math.sin(e))


def sun_direction():
    """The unit vector toward the sun (the opposite of the sunlight's travel)."""
    p, y = math.radians(SUN_PITCH), math.radians(SUN_YAW)
    return (-math.cos(p) * math.cos(y), -math.cos(p) * math.sin(y), -math.sin(p))


def spawn(cls, label, place=(0, 0, 0), rot=(0, 0, 0), folder=FOLDER + '/Light', tags=()):
    actor = actors().spawn_actor_from_class(cls, unreal.Vector(*place), unreal.Rotator(*rot))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    if tags:
        actor.set_editor_property('tags', list(tags))
    return actor


def sky(failed):
    """SM_TT_Sky round the crater in MI_TH_Sky (M_TH_Sky with the sun put where the sunlight comes from), tag ThresholdSky."""
    dome = unreal.load_asset(T.MESHES + '/SM_TT_Sky')
    if dome is None:
        failed.append('SM_TT_Sky not imported')
        return None
    mi = gt.instance('MI_TH_Sky', unreal.load_asset(T.MATS + '/M_TH_Sky'), [],
                     [('SunDir', sun_direction()), ('SolDir', toward(*SOL)), ('ArcheDir', toward(*ARCHE_STAR))], folder=T.MATS)
    actor = gl.mesh_actor('Deep Sky', dome, (0, 0, 0), (0, 0, 0), SKY_RADIUS * CM / 100.0, folder=FOLDER + '/Light', collide=False, shadow=False,
                          tags=('ThresholdSky',))
    part = actor.static_mesh_component
    part.set_mobility(unreal.ComponentMobility.MOVABLE)
    part.set_material(0, mi)
    part.set_default_custom_primitive_data_float(0, 1.0)
    for key, value in (('cast_shadow', False), ('affect_distance_field_lighting', False), ('affect_dynamic_indirect_lighting', False),
                       ('visible_in_ray_tracing', False), ('bounds_scale', 1.0)):
        cn.try_set(part, key, value, failed)
    return actor


def look():
    failed = []
    sky(failed)
    sun = spawn(unreal.DirectionalLight, 'Sun', (0, 0, 30000), (0, SUN_PITCH, SUN_YAW), tags=('ThresholdSun',))
    comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity', SUN_LUX)
    comp.set_light_color(gt.linear(SUN_COLOUR))
    for key, value in (('atmosphere_sun_light', False), ('light_source_angle', .53), ('forward_shading_priority', 1),
                       ('dynamic_shadow_distance_movable_light', 40000.0), ('dynamic_shadow_cascades', 4), ('contact_shadow_length', .05),
                       ('indirect_lighting_intensity', 1.2), ('volumetric_scattering_intensity', 0.0)):
        cn.try_set(comp, key, value, failed)
    light = spawn(unreal.SkyLight, 'Sky Light', (0, 0, 20000))
    sc = light.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in (('real_time_capture', True), ('intensity', SKY_LUX), ('lower_hemisphere_is_black', True)):
        cn.try_set(sc, key, value, failed)
    cn.try_set(sc, 'light_color', unreal.Color(r=200, g=210, b=255, a=255), failed)
    volume = spawn(unreal.PostProcessVolume, 'Threshold Look')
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
    return {'sun': [SUN_PITCH, SUN_YAW], 'sun_dir': [round(v, 3) for v in sun_direction()], 'failed': failed}


# ---------------------------------------------------------------- level file

def open_level(prefixes=(FOLDER,)):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError('stop Play before building the Threshold')
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != LEVEL:
        dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if dirty:
            raise RuntimeError('unsaved changes in %s: save or discard them before threshold:level' % ', '.join(dirty))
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
    if name.startswith('SM_C'):
        return unreal.load_asset('/Game/Conclave/Meshes/' + name)
    return unreal.load_asset(T.MESHES + '/' + name)


def terrain():
    missing = []
    for i in range(plan.TILES_X):
        for j in range(plan.TILES_Y):
            name = 'SM_TT_Terrain_%d_%d' % (i, j)
            if gl.mesh_actor('Terrain %d %d' % (i, j), mesh(name), (0, 0, 0), folder=FOLDER + '/Terrain') is None:
                missing.append(name)
    try:
        settings = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
        settings.set_editor_property('kill_z', -5000.0)
    except Exception:
        pass
    return {'tiles': plan.TILES_X * plan.TILES_Y, 'missing': missing}


# mesh: (collides, cull distance cm (0 never), casts shadow)
RULES = {'SM_GS_Stone': (False, 25000, True), 'SM_TN_Lamp': (True, 40000, True), 'SM_TN_Dish': (True, 60000, True), 'SM_TN_Truss': (True, 0, True),
         'SM_TN_TrussFallen': (True, 50000, True), 'SM_TN_Solar': (True, 50000, True)}
RULE_DEFAULT = (True, 0, True)
OVERRIDES = {'SM_GS_Boulder': 'MI_TH_Scan_Boulder', 'SM_GS_Stone': 'MI_TH_Scan_Stone'}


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
        actor = gl.instanced('Scatter ' + name[6:], asset, placed, collide, cull, shadow, FOLDER + '/Scatter', failed, rt=True)
        override = OVERRIDES.get(name)
        material = unreal.load_asset(T.MATS + '/' + override) if override else None
        if material is not None:
            for part in actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
                for slot in range(max(1, part.get_num_materials())):
                    part.set_material(slot, material)
        counts[name] = len(placed)
    return {'instances': counts, 'total': sum(counts.values()), 'missing': missing, 'failed': sorted(set(failed))}


def start(g):
    """Where editor play starts (the Landing), and the level's directors: BP_Awakening marks an open-world level for the
    shared graphs (TestArrival off); BP_ThresholdDirector marks the Threshold and runs what is its own."""
    x, y = plan.LANDING_STILL[0] * CM, plan.LANDING_STILL[1] * CM
    sub = actors()
    if not any(isinstance(actor, unreal.PlayerStart) for actor in sub.get_all_level_actors()):
        player = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, g.at(x, y) + 120), unreal.Rotator(0, 0, 0))
        player.set_actor_label('Physis Arrives')
        player.set_folder_path(FOLDER)
    made = []
    lx, ly = plan.LANDING[0] * CM, plan.LANDING[1] * CM
    for name, label in (('BP_Awakening', 'Awakening Director'), ('BP_ThresholdDirector', 'Threshold Director')):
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
    elif part == 'start':
        report = {'removed': open_level((FOLDER + '/Director',)), 'start': start(Ground())}
    else:
        raise ValueError('unknown threshold level part ' + part)
    save_level()
    return report
