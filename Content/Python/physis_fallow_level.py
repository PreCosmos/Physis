"""The level of Fallow (`fallow:level`): L_Fallow's land, water, light, blossom and scatter, from
Tools/build_physis_fallow.py's height.bin and scatter.json. Everything placed here goes in the outliner folder Fallow
(the scenario's is FallowScene, the dressing pass's FallowDressing), so a rebuild replaces only its own actors.

The look (author, 2026-11-23): an overgrown ruin in bright spring. Realistic: a real atmosphere, a clear late-morning
sun 56 degrees up in the south-south-east, fair-weather cloud, a thin bright haze with the sun in it under the trees,
wet leaves and puddles from the night's rain, the ground's own green light thrown back into every shadow (Lumen).
Exposure is held in a narrow range. Blossom falls on shells that follow Physis (SM_FT_Petals, tag FallowPetals), hidden
until the Cipher is settled; then BP_FallowDirector shows it and warms the sun a little (tag FallowSun). No
post-process stylisation.
"""
import json
import math
import struct

import unreal

import physis_fallow_plan as plan
import physis_fallow_tools as T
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
    """Art/Meshes/Fallow/height.bin (float32 metres, index i * ny + j, i along x) with height.json."""

    def __init__(self):
        meta = json.loads((T.ART / 'height.json').read_text())
        self.half_x, self.half_y, self.cell = float(meta['half_x']), float(meta['half_y']), float(meta['cell'])
        self.nx, self.ny = int(meta['nx']), int(meta['ny'])
        self.water = float(meta.get('cutting_z', plan.CUTTING_Z))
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

SUN_LUX = 16.0                     # a clear spring sun (BP_FallowDirector raises it to 18 once the Cipher is settled)
SUN_PITCH = -plan.SUN_ELEVATION
SUN_YAW = (plan.SUN_BEARING + 180.0) % 360.0
SUN_COLOUR = (1.0, .96, .88)
SKY_LUX = 1.0
SKY_LUMINANCE = (2.2, 2.2, 2.2)     # the atmosphere's sky_luminance_factor: under a narrow exposure a physical sky reads dark (Ardent, 2026-11-21)
EXPOSURE = (1.7, 2.3)              # EV100: open sun near 2.2, under the trees a little lower
POST_CHANGES = {'bloom_intensity': .5, 'auto_exposure_bias': 0.0, 'vignette_intensity': .25, 'auto_exposure_min_brightness': EXPOSURE[0],
                'auto_exposure_max_brightness': EXPOSURE[1], 'local_exposure_shadow_contrast_scale': .8, 'local_exposure_highlight_contrast_scale': .85}
FOG = {'fog_density': .008, 'fog_height_falloff': .12, 'start_distance': 300.0, 'fog_max_opacity': .55, 'fog_cutoff_distance': 0.0}
FOG_COLOUR, FOG_BRIGHT = (.62, .72, .86), .55
FOG_SUN, FOG_SUN_BRIGHT = (1.0, .92, .74), 1.4


def spawn(cls, label, place=(0, 0, 0), rot=(0, 0, 0), folder=FOLDER + '/Light', tags=()):
    actor = actors().spawn_actor_from_class(cls, unreal.Vector(*place), unreal.Rotator(*rot))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    if tags:
        actor.set_editor_property('tags', list(tags))
    return actor


def petals(g, failed):
    """SM_FT_Petals at the Verge (the director keeps it on Physis every frame; hidden until the Cipher is settled)."""
    shells = unreal.load_asset(T.MESHES + '/SM_FT_Petals')
    if shells is None:
        failed.append('SM_FT_Petals not imported')
        return None
    x, y = plan.VERGE_STILL[0] * CM, plan.VERGE_STILL[1] * CM
    actor = gl.mesh_actor('Petals', shells, (x, y, g.at(x, y) + 100.0), folder=FOLDER + '/Light', collide=False, shadow=False, tags=('FallowPetals',))
    part = actor.static_mesh_component
    part.set_mobility(unreal.ComponentMobility.MOVABLE)
    look_ = unreal.load_asset(T.MATS + '/MI_FA_Petals')
    if look_ is not None:
        part.set_material(0, look_)
    for key, value in (('cast_shadow', False), ('affect_distance_field_lighting', False), ('affect_dynamic_indirect_lighting', False),
                       ('visible_in_ray_tracing', False), ('translucency_sort_priority', 50), ('bounds_scale', 2.0)):
        cn.try_set(part, key, value, failed)
    actor.set_actor_hidden_in_game(True)
    return actor


def look(g=None):
    failed = []
    sky = spawn(unreal.SkyAtmosphere, 'Atmosphere')
    sa = sky.get_component_by_class(unreal.SkyAtmosphereComponent)
    # Washed air after rain: Epic's clear-day aerosols, a little more aerial perspective so the hills go blue.
    for key, value in (('mie_scattering_scale', .004), ('mie_anisotropy', .8), ('mie_absorption_scale', .00044),
                       ('multi_scattering_factor', 1.0), ('rayleigh_scattering_scale', .0331), ('aerial_pespective_view_distance_scale', 3.0)):
        cn.try_set(sa, key, value, failed)
    cn.try_set(sa, 'sky_luminance_factor', gt.linear(SKY_LUMINANCE), failed)
    cn.try_set(sa, 'ground_albedo', unreal.Color(r=70, g=100, b=50, a=255), failed)
    sun = spawn(unreal.DirectionalLight, 'Sun', (0, 0, 30000), (0, SUN_PITCH, SUN_YAW), tags=('FallowSun',))
    comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity', SUN_LUX)
    comp.set_light_color(gt.linear(SUN_COLOUR))
    for key, value in (('atmosphere_sun_light', True), ('light_source_angle', .53), ('forward_shading_priority', 1),
                       ('dynamic_shadow_distance_movable_light', 16000.0), ('dynamic_shadow_cascades', 4), ('contact_shadow_length', .05),
                       ('indirect_lighting_intensity', 1.2), ('volumetric_scattering_intensity', 1.2), ('cast_cloud_shadows', True),
                       ('cloud_shadow_strength', .5), ('cloud_scattered_luminance_scale', gt.linear((1.0, 1.0, 1.0)))):
        cn.try_set(comp, key, value, failed)
    light = spawn(unreal.SkyLight, 'Sky Light', (0, 0, 20000))
    sc = light.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in (('real_time_capture', True), ('intensity', SKY_LUX), ('lower_hemisphere_is_black', False)):
        cn.try_set(sc, key, value, failed)
    # Fair-weather cloud: the engine's volumetric cloud with its default material, kept thin and high.
    try:
        cloud = spawn(unreal.VolumetricCloud, 'Clouds', (0, 0, 0))
        cc = cloud.get_component_by_class(unreal.VolumetricCloudComponent)
        for key, value in (('layer_bottom_altitude', 3.0), ('layer_height', 4.0), ('view_sample_count_scale', .35), ('shadow_view_sample_count_scale', .3), ('reflection_view_sample_count_scale_value', .25),
                           ('tracing_max_distance', 40.0)):
            cn.try_set(cc, key, value, failed)
    except Exception as error:
        failed.append('clouds: %s' % error)
    fog = spawn(unreal.ExponentialHeightFog, 'Spring Haze', (0, 0, 2500))
    haze = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    for key, value in FOG.items():
        cn.try_set(haze, key, value, failed)
    cn.try_set(haze, 'fog_inscattering_luminance', gt.linear(tuple(c * FOG_BRIGHT for c in FOG_COLOUR)), failed)
    cn.try_set(haze, 'directional_inscattering_luminance', gt.linear(tuple(c * FOG_SUN_BRIGHT for c in FOG_SUN)), failed)
    cn.try_set(haze, 'directional_inscattering_exponent', 8.0, failed)
    cn.try_set(haze, 'directional_inscattering_start_distance', 1500.0, failed)
    cn.try_set(haze, 'enable_volumetric_fog', True, failed)        # shafts of sun under the trees
    cn.try_set(haze, 'volumetric_fog_scattering_distribution', .7, failed)
    cn.try_set(haze, 'volumetric_fog_extinction_scale', .6, failed)
    cn.try_set(haze, 'volumetric_fog_distance', 5000.0, failed)
    volume = spawn(unreal.PostProcessVolume, 'Fallow Look')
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
        petals(g, failed)
    return {'sun': [SUN_PITCH, SUN_YAW], 'failed': failed}


# ---------------------------------------------------------------- level file

def open_level(prefixes=(FOLDER,)):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError('stop Play before building Fallow')
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != LEVEL:
        dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if dirty:
            raise RuntimeError('unsaved changes in %s: save or discard them before fallow:level' % ', '.join(dirty))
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


FOLDERS = (('SM_GS_', gt.SCANS), ('SM_GV_', gt.MESHES), ('SM_GN_', gt.MESHES), ('SM_GE_', gt.MESHES), ('SM_GT_', gt.MESHES),
           ('SM_H', '/Game/Halcyon/Meshes'), ('SM_D', '/Game/Ardent/Meshes'), ('SM_O', '/Game/Morrow/Meshes'), ('SM_C', '/Game/Conclave/Meshes'),
           ('SM_A', '/Game/Arche/Meshes'), ('SM_T', '/Game/Threshold/Meshes'))


def mesh(name):
    for prefix, folder in FOLDERS:
        if name.startswith(prefix):
            return unreal.load_asset(folder + '/' + name)
    return unreal.load_asset(T.MESHES + '/' + name)


def terrain():
    missing = []
    for i in range(plan.TILES_X):
        for j in range(plan.TILES_Y):
            name = 'SM_FT_Terrain_%d_%d' % (i, j)
            if gl.mesh_actor('Terrain %d %d' % (i, j), mesh(name), (0, 0, 0), folder=FOLDER + '/Terrain') is None:
                missing.append(name)
    return {'tiles': plan.TILES_X * plan.TILES_Y, 'missing': missing}


def water(g):
    """The stream in the Cut and the lily pool on the Lido's floor (both without collision: she wades)."""
    made = []
    disc = mesh('SM_FT_Disc')
    if disc is not None:
        floor = (plan.LIDO_Z - plan.LIDO_DEPTH) * CM
        r = plan.LIDO_R - 4.5
        gl.mesh_actor('Lido Pool', disc, (plan.LIDO[0] * CM, plan.LIDO[1] * CM, floor + 35.0), scale=(r, r, 1.0), folder=FOLDER + '/Water',
                      collide=False, shadow=False)
        made.append('Lido Pool')
    stream = mesh('SM_FT_Canal')
    if stream is not None:
        actor = gl.mesh_actor('Cut Stream', stream, (0, 0, 0), folder=FOLDER + '/Water', collide=False, shadow=False)
        look_ = unreal.load_asset(T.MATS + '/MI_FA_Stream')
        if look_ is not None:
            actor.static_mesh_component.set_material(0, look_)
        made.append('Cut Stream')
    return {'made': made}


# mesh: (collides, cull distance cm (0 never), casts shadow). Art/Meshes/Fallow/scatter_rules.json (written by
# Tools/fallow_meshes/land.py's RULES) wins over these; what neither names takes its prefix's rule, then the default.
RULES = {'SM_FT_Disc': (False, 14000, False), 'SM_GV_Grass': (False, 6500, False), 'SM_GV_Flowers': (False, 7000, False), 'SM_GV_Bush': (False, 16000, True),
         'SM_GV_Sapling': (False, 22000, True), 'SM_GV_Reeds': (False, 12000, False), 'SM_GV_Lily': (False, 12000, False),
         'SM_GV_Mushrooms': (False, 5000, False), 'SM_GS_Stone': (False, 25000, True)}
PREFIX_RULES = (('SM_GS_Fern', (False, 9000, False)), ('SM_GS_Dandelion', (False, 6000, False)), ('SM_GS_Periwinkle', (False, 6000, False)),
                ('SM_GS_Sorrel', (False, 6000, False)), ('SM_GS_Herb', (False, 6000, False)), ('SM_GS_Nettle', (False, 8000, False)),
                ('SM_GS_Weed', (False, 7000, False)), ('SM_GS_Shrub', (False, 16000, True)), ('SM_CV_Flowers', (False, 7000, False)),
                ('SM_FV_Meadow', (False, 7000, False)), ('SM_FV_Ivy', (False, 30000, True)), ('SM_FV_Wisteria', (False, 25000, True)),
                ('SM_FV_Blossom', (True, 0, True)))
PLANTS = ('SM_GV_', 'SM_GS_Fern', 'SM_GS_Dandelion', 'SM_GS_Periwinkle', 'SM_GS_Sorrel', 'SM_GS_Herb', 'SM_GS_Nettle', 'SM_GS_Weed', 'SM_GS_Shrub',
          'SM_CV_', 'SM_FV_', 'SM_FT_Disc')     # never in the ray-traced scene (their cards cost too much there)
RULE_DEFAULT = (True, 0, True)
OVERRIDES = {'SM_GS_Boulder': 'MI_FA_Scan_Boulder', 'SM_GS_Stone': 'MI_FA_Scan_Stone'}
TAGS = {}
# The flowering trees are the Grove's scanned trees in blossom (mesh, scale, leaf slot's look), not Fallow's own solid ones.
SUBSTITUTE = {'SM_FV_Blossom0': ('SM_GV_Birch', 1.2, 'MI_FA_Blossom'), 'SM_FV_Blossom1': ('SM_GV_Beech', .85, 'MI_FA_Blossom')}


def rule(name, written):
    if name in written:
        return tuple(written[name])
    if name in RULES:
        return RULES[name]
    for prefix, value in PREFIX_RULES:
        if name.startswith(prefix):
            return value
    return RULE_DEFAULT


def scatter():
    """The instanced scatter (Tools/fallow_meshes/land.py layout())."""
    data = gt.read_json(T.ART / 'scatter.json')
    rules_file = T.ART / 'scatter_rules.json'
    written = json.loads(rules_file.read_text()) if rules_file.exists() else {}
    counts, failed, missing = {}, [], []
    for name, rows in sorted(data.items()):
        swap = SUBSTITUTE.get(name)
        asset = mesh(swap[0] if swap else name)
        if asset is None:
            missing.append(name)
            continue
        collide, cull, shadow = rule(name, written)
        placed = [tuple(row) for row in rows]
        if swap:
            placed = [tuple(row[:6]) + tuple(v * swap[1] for v in row[6:9]) for row in placed]
        actor = gl.instanced('Scatter ' + name[6:], asset, placed, bool(collide), cull, bool(shadow), FOLDER + '/Scatter', failed,
                             rt=not name.startswith(PLANTS), tags=TAGS.get(name, ()))
        if swap:
            bloom = unreal.load_asset(T.MATS + '/' + swap[2])
            for part in actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
                names = [str(n) for n in part.get_material_slot_names()]
                for slot, slot_name in enumerate(names):
                    if bloom is not None and 'Leaf' in slot_name:
                        part.set_material(slot, bloom)
        override = OVERRIDES.get(name)
        material = unreal.load_asset(T.MATS + '/' + override) if override else None
        if material is not None:
            for part in actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
                for slot in range(max(1, part.get_num_materials())):
                    part.set_material(slot, material)
        counts[name] = len(placed)
    return {'instances': counts, 'total': sum(counts.values()), 'missing': missing, 'failed': sorted(set(failed))}


def start(g):
    """Where editor play starts (the Verge), and the level's directors: BP_Awakening marks an open-world level for
    the shared graphs (TestArrival off); BP_FallowDirector marks Fallow and runs what is its own."""
    x, y = plan.VERGE_STILL[0] * CM, plan.VERGE_STILL[1] * CM
    sub = actors()
    if not any(isinstance(actor, unreal.PlayerStart) for actor in sub.get_all_level_actors()):
        player = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, g.at(x, y) + 120), unreal.Rotator(0, 0, 0))
        player.set_actor_label('Physis Arrives')
        player.set_folder_path(FOLDER)
    made = []
    lx, ly = plan.VERGE[0] * CM, plan.VERGE[1] * CM
    for name, label in (('BP_Awakening', 'Awakening Director'), ('BP_FallowDirector', 'Fallow Director')):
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
        raise ValueError('unknown fallow level part ' + part)
    save_level()
    return report
