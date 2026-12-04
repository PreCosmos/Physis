"""The level of Eschatia (`eschatia:level`): L_Eschatia's land, water, light, sky, the Pale's dome and the scatter, from
Tools/build_physis_eschatia.py's height.bin and scatter.json. Everything placed here goes in the outliner folder
Eschatia (the scenario's is EschatiaScene, the dressing pass's EschatiaDressing), so a rebuild replaces only its own
actors.

The look (author, 2026-11-25): under a ringed sky at twilight. Realistic, and plainly not Earth: no atmosphere actor;
the sky is a dome in M_ES_Sky (the after-glow in the south-west, stars, Arche's rings across the south with the
planet's shadow on them, a moon), which a real-time sky light gathers. Two directional lights: the rings' light (the
key: pale, soft-edged, from the south, casting the shadows) and the after-glow (low, rose-amber, from the south-west,
no shadows). A thin violet haze lies in the low ground. Exposure is held. The Pale is a dome of faint light over the
mountain (tag EschatiaPale) until the end; then a small one over the Watch (EschatiaBloom), and seed-lights rise round
Physis (SM_FT_Petals in MI_ES_Motes, tag EschatiaMotes). No post-process stylisation.
"""
import json
import math
import struct

import unreal

import physis_eschatia_plan as plan
import physis_eschatia_tools as T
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
    """Art/Meshes/Eschatia/height.bin (float32 metres, index i * ny + j, i along x) with height.json."""

    def __init__(self):
        meta = json.loads((T.ART / 'height.json').read_text())
        self.half_x, self.half_y, self.cell = float(meta['half_x']), float(meta['half_y']), float(meta['cell'])
        self.nx, self.ny = int(meta['nx']), int(meta['ny'])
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

RING_LUX = 1.5                     # the rings' light: the key (BP_EschatiaDirector raises it to RING_AFTER once the Pale is small)
RING_AFTER = 1.9
RING_COLOUR = (.86, .84, 1.0)
RING_PITCH = -46.0
RING_YAW = (plan.RING_BEARING - 14.0 + 180.0) % 360.0
GLOW_LUX = .9                      # the after-glow, low in the south-west
GLOW_COLOUR = (1.0, .52, .34)
GLOW_PITCH = -plan.DUSK_ELEVATION
GLOW_YAW = (plan.DUSK_BEARING + 180.0) % 360.0
SKY_LUX = 1.6
SKY_RADIUS = 30000.0               # metres
EXPOSURE = (.9, 1.1)               # EV100, nearly fixed: the eye does not adapt twilight into day
POST_CHANGES = {'bloom_intensity': .75, 'auto_exposure_bias': 0.0, 'vignette_intensity': .3, 'auto_exposure_min_brightness': EXPOSURE[0],
                'auto_exposure_max_brightness': EXPOSURE[1]}
FOG = {'fog_density': .004, 'fog_height_falloff': .06, 'start_distance': 800.0, 'fog_max_opacity': .7, 'fog_cutoff_distance': 2500000.0}   # the dome (30 km) is never fogged
FOG_LOW = {'fog_density': .018, 'fog_height_falloff': .25, 'fog_height_offset': 2600.0}   # the haze lying on the lower terraces
FOG_COLOUR, FOG_BRIGHT = (.30, .22, .52), .10
FOG_GLOW, FOG_GLOW_BRIGHT = (1.0, .50, .34), .30


def spawn(cls, label, place=(0, 0, 0), rot=(0, 0, 0), folder=FOLDER + '/Light', tags=()):
    actor = actors().spawn_actor_from_class(cls, unreal.Vector(*place), unreal.Rotator(*rot))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    if tags:
        actor.set_editor_property('tags', list(tags))
    return actor


def quiet(part, failed, **more):
    """A mesh that is only seen: no shadow, no part in distance fields, Lumen or ray tracing."""
    values = dict(cast_shadow=False, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False, visible_in_ray_tracing=False)
    values.update(more)
    for key, value in values.items():
        cn.try_set(part, key, value, failed)


def sky(failed):
    """Aithra's dome (SM_KT_Sky) round the mountain in MI_ES_Sky, tag EschatiaSky; custom primitive data 0 starts at 0."""
    dome = unreal.load_asset('/Game/Aithra/Meshes/SM_KT_Sky')
    look_ = unreal.load_asset(T.MATS + '/MI_ES_Sky')
    if dome is None or look_ is None:
        failed.append('sky: SM_KT_Sky or MI_ES_Sky missing')
        return None
    actor = gl.mesh_actor('Ringed Sky', dome, (0, 0, 0), (0, 0, 0), SKY_RADIUS * CM / 100.0, folder=FOLDER + '/Light', collide=False, shadow=False,
                          tags=('EschatiaSky',))
    part = actor.static_mesh_component
    part.set_mobility(unreal.ComponentMobility.MOVABLE)
    part.set_material(0, look_)
    part.set_default_custom_primitive_data_float(0, 0.0)
    quiet(part, failed, bounds_scale=1.0)
    return actor


def pale(failed):
    """The Pale: a sphere of faint light centred under the Watch (EschatiaPale: gone at the end) and the small one that
    is left (EschatiaBloom: shown then)."""
    ball = unreal.load_asset('/Engine/BasicShapes/Sphere')
    look_ = unreal.load_asset(T.MATS + '/M_ES_Dome')
    made = []
    for label, radius, tag, hidden in (('The Pale', plan.PALE_R, 'EschatiaPale', False), ('The Pale Drawn In', plan.PALE_SMALL_R, 'EschatiaBloom', True)):
        cx, cy = plan.PALE_CENTRE[0] * CM, plan.PALE_CENTRE[1] * CM
        scale = radius * CM / 50.0
        actor = gl.mesh_actor(label, ball, (cx, cy, plan.TERRACE_Z[0] * CM), scale=(scale, scale, scale), folder=FOLDER + '/Light', collide=False, shadow=False,
                              tags=(tag,))
        part = actor.static_mesh_component
        part.set_mobility(unreal.ComponentMobility.MOVABLE)
        if look_ is not None:
            part.set_material(0, look_)
        part.set_default_custom_primitive_data_float(0, 1.0)
        quiet(part, failed, translucency_sort_priority=-10)
        if hidden:
            actor.set_actor_hidden_in_game(True)
        made.append(label)
    return made


def motes(g, failed):
    """Fallow's shells (SM_FT_Petals) at the Landing in MI_ES_Motes (the director keeps them on Physis every frame;
    hidden until the Pale is small)."""
    shells = unreal.load_asset('/Game/Fallow/Meshes/SM_FT_Petals')
    if shells is None:
        failed.append('SM_FT_Petals missing')
        return None
    x, y = plan.LANDING_STILL[0] * CM, plan.LANDING_STILL[1] * CM
    actor = gl.mesh_actor('Seed Lights', shells, (x, y, g.at(x, y) + 100.0), folder=FOLDER + '/Light', collide=False, shadow=False, tags=('EschatiaMotes',))
    part = actor.static_mesh_component
    part.set_mobility(unreal.ComponentMobility.MOVABLE)
    look_ = unreal.load_asset(T.MATS + '/MI_ES_Motes')
    if look_ is not None:
        part.set_material(0, look_)
    quiet(part, failed, translucency_sort_priority=50, bounds_scale=2.0)
    actor.set_actor_hidden_in_game(True)
    return actor


def directional(label, lux, colour, pitch, yaw, tags, failed, angle=.53, shadows=True, scatter=.6, priority=0):
    light = spawn(unreal.DirectionalLight, label, (0, 0, 30000), (0, pitch, yaw), tags=tags)
    comp = light.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity', lux)
    comp.set_light_color(gt.linear(colour))
    for key, value in (('atmosphere_sun_light', False), ('light_source_angle', angle), ('forward_shading_priority', priority), ('cast_shadows', shadows),
                       ('dynamic_shadow_distance_movable_light', 20000.0), ('dynamic_shadow_cascades', 4), ('contact_shadow_length', .04),
                       ('indirect_lighting_intensity', 1.3), ('volumetric_scattering_intensity', scatter)):
        cn.try_set(comp, key, value, failed)
    return light


def look(g=None):
    failed = []
    sky(failed)
    made = pale(failed)
    directional('Ring Light', RING_LUX, RING_COLOUR, RING_PITCH, RING_YAW, ('EschatiaRing',), failed, angle=6.0, scatter=.5, priority=2)
    directional('After Glow', GLOW_LUX, GLOW_COLOUR, GLOW_PITCH, GLOW_YAW, ('EschatiaGlow',), failed, angle=3.0, shadows=False, scatter=1.6, priority=1)
    light = spawn(unreal.SkyLight, 'Sky Light', (0, 0, 20000))
    sc = light.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in (('real_time_capture', True), ('intensity', SKY_LUX), ('lower_hemisphere_is_black', False)):
        cn.try_set(sc, key, value, failed)
    fog = spawn(unreal.ExponentialHeightFog, 'Dusk Haze', (0, 0, 0))
    haze = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    for key, value in FOG.items():
        cn.try_set(haze, key, value, failed)
    cn.try_set(haze, 'fog_inscattering_luminance', gt.linear(tuple(c * FOG_BRIGHT for c in FOG_COLOUR)), failed)
    cn.try_set(haze, 'sky_atmosphere_ambient_contribution_color_scale', gt.linear((0.0, 0.0, 0.0)), failed)
    cn.try_set(haze, 'directional_inscattering_luminance', gt.linear(tuple(c * FOG_GLOW_BRIGHT for c in FOG_GLOW)), failed)
    cn.try_set(haze, 'directional_inscattering_exponent', 6.0, failed)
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
    volume = spawn(unreal.PostProcessVolume, 'Eschatia Look')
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
        motes(g, failed)
    return {'ring': [RING_PITCH, RING_YAW], 'glow': [GLOW_PITCH, GLOW_YAW], 'pale': made, 'failed': failed}


# ---------------------------------------------------------------- level file

def open_level(prefixes=(FOLDER,)):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError('stop Play before building Eschatia')
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != LEVEL:
        dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if dirty:
            raise RuntimeError('unsaved changes in %s: save or discard them before eschatia:level' % ', '.join(dirty))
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


FOLDERS = (('SM_Z', T.MESHES), ('SM_GS_', gt.SCANS), ('SM_GV_', gt.MESHES), ('SM_GN_', gt.MESHES), ('SM_GE_', gt.MESHES), ('SM_GT_', gt.MESHES),
           ('SM_H', '/Game/Halcyon/Meshes'), ('SM_D', '/Game/Ardent/Meshes'), ('SM_O', '/Game/Morrow/Meshes'), ('SM_C', '/Game/Conclave/Meshes'),
           ('SM_A', '/Game/Arche/Meshes'), ('SM_T', '/Game/Threshold/Meshes'), ('SM_S', '/Game/Hesper/Meshes'), ('SM_Y', '/Game/Asteria/Meshes'),
           ('SM_K', '/Game/Aithra/Meshes'), ('SM_F', '/Game/Fallow/Meshes'))


def mesh(name):
    if name in ('SM_AW_Bridge', 'SM_AW_Closestone'):
        return unreal.load_asset(T.MESHES + '/' + name)
    for prefix, folder in FOLDERS:
        if name.startswith(prefix):
            return unreal.load_asset(folder + '/' + name)
    return unreal.load_asset(T.MESHES + '/' + name)


def terrain():
    missing = []
    for i in range(plan.TILES_X):
        for j in range(plan.TILES_Y):
            name = 'SM_ZT_Terrain_%d_%d' % (i, j)
            if gl.mesh_actor('Terrain %d %d' % (i, j), mesh(name), (0, 0, 0), folder=FOLDER + '/Terrain') is None:
                missing.append(name)
    return {'tiles': plan.TILES_X * plan.TILES_Y, 'missing': missing}


def water(g):
    """The pool on the Tarn's floor (without collision: she wades)."""
    made = []
    disc = mesh('SM_KT_Disc')
    if disc is not None:
        floor = (plan.TARN_Z - plan.TARN_DEPTH) * CM
        r = plan.TARN_R - 4.5
        actor = gl.mesh_actor('Tarn Pool', disc, (plan.TARN[0] * CM, plan.TARN[1] * CM, floor + 35.0), scale=(r, r, 1.0), folder=FOLDER + '/Water',
                              collide=False, shadow=False)
        look_ = unreal.load_asset(T.MATS + '/MI_ES_Water')
        if look_ is not None:
            actor.static_mesh_component.set_material(0, look_)
        made.append('Tarn Pool')
    return {'made': made}


# mesh: (collides, cull distance cm (0 never), casts shadow). Art/Meshes/Eschatia/scatter_rules.json (written by
# Tools/eschatia_meshes/land.py's RULES) wins over these; what neither names takes its prefix's rule, then the default.
RULES = {'SM_KT_Disc': (False, 14000, False), 'SM_GV_Grass': (False, 6500, False), 'SM_GV_Flowers': (False, 7000, False), 'SM_GV_Bush': (False, 16000, True),
         'SM_GV_Sapling': (False, 22000, True), 'SM_GV_Reeds': (False, 12000, False), 'SM_GV_Lily': (False, 12000, False),
         'SM_GV_Mushrooms': (False, 5000, False), 'SM_GS_Stone': (False, 25000, True)}
PREFIX_RULES = (('SM_GS_Fern', (False, 9000, False)), ('SM_GS_Dandelion', (False, 6000, False)), ('SM_GS_Periwinkle', (False, 6000, False)),
                ('SM_GS_Sorrel', (False, 6000, False)), ('SM_GS_Herb', (False, 6000, False)), ('SM_GS_Nettle', (False, 8000, False)),
                ('SM_GS_Weed', (False, 7000, False)), ('SM_GS_Shrub', (False, 16000, True)), ('SM_CV_Flowers', (False, 7000, False)),
                ('SM_ZV_Shard', (False, 7000, False)), ('SM_ZV_Glow', (False, 9000, False)), ('SM_ZV_Float', (False, 0, False)),
                ('SM_ZV_Spire', (True, 0, True)), ('SM_AV_Crystal', (False, 30000, True)))
PLANTS = ('SM_GV_', 'SM_GS_Fern', 'SM_GS_Dandelion', 'SM_GS_Periwinkle', 'SM_GS_Sorrel', 'SM_GS_Herb', 'SM_GS_Nettle', 'SM_GS_Weed', 'SM_GS_Shrub',
          'SM_CV_', 'SM_ZV_Shard', 'SM_ZV_Glow', 'SM_KT_Disc')     # never in the ray-traced scene (their cards cost too much there)
RULE_DEFAULT = (True, 0, True)
OVERRIDES = {'SM_GS_Boulder': 'MI_ES_Scan_Boulder', 'SM_GS_Stone': 'MI_ES_Scan_Stone'}
TAGS = {}


def rule(name, written):
    if name in written:
        return tuple(written[name])
    if name in RULES:
        return RULES[name]
    for prefix, value in PREFIX_RULES:
        if name.startswith(prefix):
            return value
    return RULE_DEFAULT


# Nothing tall stands under the Stack Bound's thread (the Stack to the relay stone to the Ringstone) or within 12 m of the
# Ringstone: a carried flow breaks when anything stands between her and the node it comes from.
TALL = ('SM_GV_Oak', 'SM_GV_Beech', 'SM_GV_Birch', 'SM_GV_Pine', 'SM_GV_Snag', 'SM_GV_Sapling', 'SM_CV_FruitTree', 'SM_ZV_Spire', 'SM_AV_CrystalGreat',
        'SM_ZV_Float', 'SM_YN_Island', 'SM_SN_Spire')
SIGHT_LINES = ((plan.STACK, plan.STACK_RELAY, 9.0), (plan.STACK_RELAY, plan.RINGSTONE, 10.0), (plan.STACK_HEAD, plan.RINGSTONE, 8.0),
               (plan.STACK_HEAD, plan.STACK_RELAY, 9.0))


SKIP = ('SM_AN_Wall',)       # the scenario faces each cutting with its own run of panels


def in_sight_line(x, y):
    if math.hypot(x - plan.RINGSTONE[0], y - plan.RINGSTONE[1]) < 14.0:
        return True
    for (ax, ay), (bx, by), half in SIGHT_LINES:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < half:
            return True
    return False


def scatter():
    """The instanced scatter (Tools/eschatia_meshes/land.py layout()). A key is a mesh's name, or <mesh>@pale for what
    stands inside the Pale: each plant's leaf slots then take the crystal copy of its own leaf material (T.leaf_looks),
    and the twilight copy outside."""
    data = gt.read_json(T.ART / 'scatter.json')
    rules_file = T.ART / 'scatter_rules.json'
    written = json.loads(rules_file.read_text()) if rules_file.exists() else {}
    counts, failed, missing, leafed = {}, [], [], {}
    for key, rows in sorted(data.items()):
        name, _, where = key.partition('@')
        if name in SKIP:
            continue
        asset = mesh(name)
        if asset is None:
            missing.append(key)
            continue
        collide, cull, shadow = rule(name, written)
        placed = [tuple(row) for row in rows if not (name.startswith(TALL) and in_sight_line(row[0] / CM, row[1] / CM))]
        label = 'Scatter ' + name[6:] + (' Pale' if where else '')
        actor = gl.instanced(label, asset, placed, bool(collide), cull, bool(shadow), FOLDER + '/Scatter', failed,
                             rt=not name.startswith(PLANTS), tags=TAGS.get(name, ()))
        parts = actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        override = OVERRIDES.get(name)
        material = unreal.load_asset(T.MATS + '/' + override) if override else None
        for part in parts:
            for slot in range(max(1, part.get_num_materials())):
                if material is not None:
                    part.set_material(slot, material)
                    continue
                looks = T.leaf_looks(part.get_material(slot))
                if looks is not None:
                    part.set_material(slot, looks[1] if where == 'pale' else looks[0])
                    leafed[key] = leafed.get(key, 0) + 1
        counts[key] = len(placed)
    return {'instances': counts, 'total': sum(counts.values()), 'missing': missing, 'leaf_slots': leafed, 'failed': sorted(set(failed))}


def start(g):
    """Where editor play starts (the Landing), and the level's directors: BP_Awakening marks an open-world level for
    the shared graphs (TestArrival off); BP_EschatiaDirector marks Eschatia and runs what is its own."""
    x, y = plan.LANDING_STILL[0] * CM, plan.LANDING_STILL[1] * CM
    sub = actors()
    if not any(isinstance(actor, unreal.PlayerStart) for actor in sub.get_all_level_actors()):
        player = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, g.at(x, y) + 120), unreal.Rotator(0, 0, 0))
        player.set_actor_label('Physis Arrives')
        player.set_folder_path(FOLDER)
    made = []
    lx, ly = plan.LANDING[0] * CM, plan.LANDING[1] * CM
    for name, label in (('BP_Awakening', 'Awakening Director'), ('BP_EschatiaDirector', 'Eschatia Director')):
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
        raise ValueError('unknown eschatia level part ' + part)
    save_level()
    return report
