"""The level of Mneme (`mneme:level`): L_Mneme's land, the Mirror's ice, light, the three skies and the scatter, from
Tools/build_physis_mneme.py's height.bin and scatter.json. Everything placed here goes in the outliner folder Mneme
(the scenario's is MnemeScene, the dressing pass's MnemeDressing), so a rebuild replaces only its own actors.

The look (author, 2026-11-26): the first engagement's site, a wreck field and a small ice moon under the galaxy's arm.
Realistic deep space: no atmosphere actor and no fog before the end. The sky is a dome in MI_MN_Sky (the galaxy's disc
across the north, stars, a small hard sun), which a real-time sky light gathers. One directional light, the sun (tag
MnemeSun): hard-edged, cold white, low in the south-south-east. Exposure is held.

Time tags: an actor carries at most one of MnemeBefore (hidden once ,after,), MnemeAfter (hidden in game from the
start; shown once ,after,) and MnemeEdge (hidden from the start; shown only at the Edge). Nothing here is tagged
MnemeWorld: the director never hides the moon (at the Edge the scenario's black disc under the floor hides it, the
Edge's dome is smaller than the other two and so stands inside them, and the director dims MnemeSun).
  before  the deep-space dome (MnemeBefore), the frost growth (scatter keys <mesh>@before)
  after   the day-sky dome, a thin haze (ExponentialHeightFog), the grass and flowers (<mesh>@after): all MnemeAfter;
          the terrain tiles (tag MnemeTerrain) turn frost to turf as custom primitive data float 0 goes 0 to 1
  edge    the Edge's dome and its one dim light (MnemeEdge)
No post-process stylisation.
"""
import json
import math
import struct

import unreal

import physis_mneme_plan as plan
import physis_mneme_tools as T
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
    """Art/Meshes/Mneme/height.bin (float32 metres, index i * ny + j, i along x) with height.json."""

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
# The light is kept in the range the other levels' lamps and glows were made for (Eschatia's key is 1.5 lux at EV 1):
# the far sun is 5 lux and the exposure is held near EV 2.2, where sunlit frost stands a little over twice middle grey
# (bright, not clipped) and the sky's emissive values (physis_mneme_tools) read as stars and a galaxy.
SUN_LUX = 5.0                      # BP_MnemeDirector: SUN_AFTER once ,after,; SUN_EDGE while she is at the Edge
SUN_AFTER = 6.5
SUN_EDGE = 0.0
SUN_COLOUR = (.93, .96, 1.0)       # cold white
SUN_AFTER_COLOUR = (1.0, .95, .86)  # the same sun through air (the director may set it with the intensity)
SUN_PITCH = -plan.SUN_ELEVATION
SUN_YAW = (plan.SUN_BEARING + 180.0) % 360.0
SUN_ANGLE = .12                    # degrees: a far sun is small, its shadows hard
SKY_LUX = 1.0
SKY_RADIUS = 30000.0               # metres: the before and after domes
EDGE_SKY_RADIUS = 24000.0          # the Edge's dome stands inside them
EDGE_LUX = 1.2                     # the Edge's key: dim, cool, from the Cosmoforms' side (north), shining south and down
EDGE_COLOUR = (.70, .80, 1.0)
EXPOSURE = (2.9, 3.2)              # EV100, nearly fixed
POST_CHANGES = {'bloom_intensity': .6, 'auto_exposure_bias': 0.0, 'vignette_intensity': .25, 'auto_exposure_min_brightness': EXPOSURE[0],
                'auto_exposure_max_brightness': EXPOSURE[1]}
# Years later: thin air. Low and light, so that at the Edge (2 km up) nothing of it is left.
FOG = {'fog_density': .006, 'fog_height_falloff': .08, 'start_distance': 1500.0, 'fog_max_opacity': .55, 'fog_cutoff_distance': 2500000.0}
FOG_COLOUR, FOG_BRIGHT = (.55, .70, .95), .25
FOG_GLOW, FOG_GLOW_BRIGHT = (1.0, .92, .78), .5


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


def skies(failed):
    """Aithra's dome (SM_KT_Sky) three times: the deep-space sky (MnemeBefore), the day sky of years later (MnemeAfter,
    hidden until then) and the Edge's (MnemeEdge, hidden until she is there; smaller, so it stands inside the others).
    Custom primitive data 0 (`Open`) starts at 0 on each."""
    dome = unreal.load_asset('/Game/Aithra/Meshes/SM_KT_Sky')
    made = []
    for label, look_name, radius, tag, hide in (('Outer Arm Sky', 'MI_MN_Sky', SKY_RADIUS, 'MnemeBefore', False),
                                               ('Day Sky', 'MI_MN_SkyAfter', SKY_RADIUS * .98, 'MnemeAfter', True),
                                               ('Edge Sky', 'MI_MN_SkyEdge', EDGE_SKY_RADIUS, 'MnemeEdge', True)):
        look_ = unreal.load_asset(T.MATS + '/' + look_name)
        if dome is None or look_ is None:
            failed.append('sky: SM_KT_Sky or %s missing' % look_name)
            continue
        actor = gl.mesh_actor(label, dome, (0, 0, 0), (0, 0, 0), radius * CM / 100.0, folder=FOLDER + '/Light', collide=False, shadow=False, tags=(tag,))
        part = actor.static_mesh_component
        part.set_mobility(unreal.ComponentMobility.MOVABLE)
        part.set_material(0, look_)
        part.set_default_custom_primitive_data_float(0, 0.0)
        quiet(part, failed, bounds_scale=1.0)
        if hide:
            actor.set_actor_hidden_in_game(True)
        made.append(label)
    return made


def directional(label, lux, colour, pitch, yaw, tags, failed, angle=.53, shadows=True, scatter=.6, priority=0, place=(0, 0, 30000)):
    light = spawn(unreal.DirectionalLight, label, place, (0, pitch, yaw), tags=tags)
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
    domes = skies(failed)
    directional('Far Sun', SUN_LUX, SUN_COLOUR, SUN_PITCH, SUN_YAW, ('MnemeSun',), failed, angle=SUN_ANGLE, scatter=1.0, priority=2)
    edge = directional('Edge Light', EDGE_LUX, EDGE_COLOUR, -32.0, 180.0, ('MnemeEdge',), failed, angle=8.0, scatter=0.0, priority=1,
                       place=(0, 0, plan.EDGE_Z * CM + 30000))
    edge.set_actor_hidden_in_game(True)
    light = spawn(unreal.SkyLight, 'Sky Light', (0, 0, 20000))
    sc = light.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in (('real_time_capture', True), ('intensity', SKY_LUX), ('lower_hemisphere_is_black', False)):
        cn.try_set(sc, key, value, failed)
    # the haze of years later (MnemeAfter): hidden in game until then
    fog = spawn(unreal.ExponentialHeightFog, 'After Haze', (0, 0, plan.PLAIN_LOW * CM), tags=('MnemeAfter',))
    haze = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    for key, value in FOG.items():
        cn.try_set(haze, key, value, failed)
    cn.try_set(haze, 'fog_inscattering_luminance', gt.linear(tuple(c * FOG_BRIGHT for c in FOG_COLOUR)), failed)
    cn.try_set(haze, 'sky_atmosphere_ambient_contribution_color_scale', gt.linear((0.0, 0.0, 0.0)), failed)
    cn.try_set(haze, 'directional_inscattering_luminance', gt.linear(tuple(c * FOG_GLOW_BRIGHT for c in FOG_GLOW)), failed)
    cn.try_set(haze, 'directional_inscattering_exponent', 8.0, failed)
    cn.try_set(haze, 'directional_inscattering_start_distance', 3000.0, failed)
    for key, value in gl.VOLUMETRIC:
        cn.try_set(haze, key, value, failed)
    fog.set_actor_hidden_in_game(True)
    volume = spawn(unreal.PostProcessVolume, 'Mneme Look')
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
    return {'sun': [SUN_PITCH, SUN_YAW, SUN_LUX], 'domes': domes, 'exposure': EXPOSURE, 'failed': failed}


# ---------------------------------------------------------------- level file

def open_level(prefixes=(FOLDER,)):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError('stop Play before building Mneme')
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != LEVEL:
        dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if dirty:
            raise RuntimeError('unsaved changes in %s: save or discard them before mneme:level' % ', '.join(dirty))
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


FOLDERS = (('SM_X', T.MESHES), ('SM_Z', '/Game/Eschatia/Meshes'), ('SM_GS_', gt.SCANS), ('SM_GV_', gt.MESHES), ('SM_GN_', gt.MESHES), ('SM_GE_', gt.MESHES),
           ('SM_GT_', gt.MESHES), ('SM_H', '/Game/Halcyon/Meshes'), ('SM_D', '/Game/Ardent/Meshes'), ('SM_O', '/Game/Morrow/Meshes'),
           ('SM_C', '/Game/Conclave/Meshes'), ('SM_A', '/Game/Arche/Meshes'), ('SM_T', '/Game/Threshold/Meshes'), ('SM_S', '/Game/Hesper/Meshes'),
           ('SM_Y', '/Game/Asteria/Meshes'), ('SM_K', '/Game/Aithra/Meshes'), ('SM_F', '/Game/Fallow/Meshes'), ('SM_MN_', '/Game/Arche/Meshes'))


def mesh(name):
    if name == 'SM_AW_Bridge':
        return unreal.load_asset('/Game/Eschatia/Meshes/SM_AW_Bridge')
    for prefix, folder in FOLDERS:
        if name.startswith(prefix):
            return unreal.load_asset(folder + '/' + name)
    return unreal.load_asset(T.MESHES + '/' + name)


def terrain():
    """The twelve tiles, tagged MnemeTerrain: the director sets custom primitive data float T.AFTER_DATA (0) on each
    tile's StaticMeshComponent from 0 to 1 once ,after, (frost to turf on the vertex-R ground)."""
    missing = []
    for i in range(plan.TILES_X):
        for j in range(plan.TILES_Y):
            name = 'SM_XT_Terrain_%d_%d' % (i, j)
            actor = gl.mesh_actor('Terrain %d %d' % (i, j), mesh(name), (0, 0, 0), folder=FOLDER + '/Terrain', tags=('MnemeTerrain',))
            if actor is None:
                missing.append(name)
                continue
            part = actor.static_mesh_component
            part.set_default_custom_primitive_data_float(T.AFTER_DATA, 0.0)
    return {'tiles': plan.TILES_X * plan.TILES_Y, 'missing': missing}


def water(g):
    """The Mirror: a sheet of ice on the sink's floor (Aithra's disc in MI_MN_Sheet; without collision: she stands on
    the ground 4 cm under it)."""
    made = []
    disc = mesh('SM_KT_Disc')
    if disc is not None:
        floor = (plan.MIRROR_GROUND - plan.MIRROR_DEPTH) * CM
        r = plan.MIRROR_R - 4.0
        actor = gl.mesh_actor('Mirror Ice', disc, (plan.MIRROR[0] * CM, plan.MIRROR[1] * CM, floor + 4.0), scale=(r, r, 1.0), folder=FOLDER + '/Water',
                              collide=False, shadow=False)
        look_ = unreal.load_asset(T.MATS + '/MI_MN_Sheet')
        if look_ is not None:
            actor.static_mesh_component.set_material(0, look_)
        made.append('Mirror Ice')
    return {'made': made}


# mesh: (collides, cull distance cm (0 never), casts shadow). Art/Meshes/Mneme/scatter_rules.json (written by
# Tools/mneme_meshes/land.py's RULES) wins over these; what neither names takes its prefix's rule, then the default.
RULES = {'SM_KT_Disc': (False, 14000, False), 'SM_GV_Grass': (False, 6500, False), 'SM_GV_Flowers': (False, 7000, False), 'SM_GV_Bush': (False, 16000, True),
         'SM_GV_Sapling': (False, 22000, True), 'SM_GV_Reeds': (False, 12000, False), 'SM_GV_Lily': (False, 12000, False),
         'SM_GV_Mushrooms': (False, 5000, False), 'SM_GS_Stone': (False, 25000, True)}
PREFIX_RULES = (('SM_GS_Fern', (False, 9000, False)), ('SM_GS_Dandelion', (False, 6000, False)), ('SM_GS_Periwinkle', (False, 6000, False)),
                ('SM_GS_Sorrel', (False, 6000, False)), ('SM_GS_Herb', (False, 6000, False)), ('SM_GS_Nettle', (False, 8000, False)),
                ('SM_GS_Weed', (False, 7000, False)), ('SM_GS_Shrub', (False, 16000, True)), ('SM_GS_Moss', (False, 12000, False)),
                ('SM_CV_Flowers', (False, 7000, False)), ('SM_FV_Meadow', (False, 7000, False)),
                ('SM_XV_Frost', (False, 6500, False)), ('SM_XV_Penitent', (True, 30000, True)), ('SM_XV_IceSpire', (True, 0, True)),
                ('SM_XV_IceRock', (True, 25000, True)), ('SM_ZV_Shard', (False, 7000, False)), ('SM_ZV_Float', (False, 0, False)),
                ('SM_XN_Debris', (True, 30000, True)), ('SM_XN_Wreck', (True, 0, True)), ('SM_XN_Beacon', (True, 40000, True)))
# never in the ray-traced scene (their cards and feathers cost too much there)
PLANTS = ('SM_GV_', 'SM_GS_Fern', 'SM_GS_Dandelion', 'SM_GS_Periwinkle', 'SM_GS_Sorrel', 'SM_GS_Herb', 'SM_GS_Nettle', 'SM_GS_Weed', 'SM_GS_Shrub',
          'SM_GS_Moss', 'SM_CV_', 'SM_FV_', 'SM_XV_Frost', 'SM_ZV_Shard', 'SM_KT_Disc')
RULE_DEFAULT = (True, 0, True)
OVERRIDES = {'SM_GS_Boulder': 'MI_MN_Scan_Boulder', 'SM_GS_Stone': 'MI_MN_Scan_Stone'}
TAGS = {}
SET_TAG = {'': (), 'before': ('MnemeBefore',), 'after': ('MnemeAfter',)}      # the scatter key's suffix -> the actor's one time tag


def rule(name, written):
    if name in written:
        return tuple(written[name])
    if name in RULES:
        return RULES[name]
    for prefix, value in PREFIX_RULES:
        if name.startswith(prefix):
            return value
    return RULE_DEFAULT


# Nothing tall stands under the Ward's hold (the islet to the hung stone to the Ringstone), on the line from the rim
# where the walk starts to the islet, or within 14 m of the Ringstone: a carried flow breaks when anything stands
# between her and the node it comes from.
TALL = ('SM_GV_Oak', 'SM_GV_Beech', 'SM_GV_Birch', 'SM_GV_Pine', 'SM_GV_Snag', 'SM_GV_Sapling', 'SM_CV_FruitTree', 'SM_XV_IceSpire', 'SM_XV_Penitent',
        'SM_XV_IceRock', 'SM_ZV_Float', 'SM_ZV_Spire', 'SM_XN_Wreck', 'SM_XN_Beacon', 'SM_XN_Debris', 'SM_YN_Island', 'SM_KN_Island', 'SM_SN_Spire',
        'SM_AV_CrystalGreat')
_b = math.radians(plan.MIRROR_BRIDGE_BEARING)
RIM_STAND = (plan.MIRROR[0] + math.cos(_b) * (plan.MIRROR_R + 6.0), plan.MIRROR[1] + math.sin(_b) * (plan.MIRROR_R + 6.0))
SIGHT_LINES = ((plan.MIRROR, plan.MIRROR_RELAY, 9.0), (plan.MIRROR_RELAY, plan.MIRROR_SOCKET, 10.0), (plan.MIRROR, plan.MIRROR_SOCKET, 9.0),
               (RIM_STAND, plan.MIRROR, 8.0), (RIM_STAND, plan.MIRROR_SOCKET, 8.0), (RIM_STAND, plan.MIRROR_RELAY, 8.0))

# What the scenario stands up itself: never scattered, whatever scatter.json holds.
SKIP = ('SM_XN_PetrelDeck', 'SM_XN_TernHull', 'SM_XN_Rib', 'SM_XN_HullWall', 'SM_XN_Stay', 'SM_XN_Drum', 'SM_XN_CourtFloor', 'SM_XN_Gantry', 'SM_XN_Stone',
        'SM_XN_Sledge', 'SM_XN_Tools', 'SM_XN_EdgeFloor', 'SM_XN_Cosmos', 'SM_XN_Locker', 'SM_XN_Rollroom', 'SM_XN_RollDoor', 'SM_XP_', 'SM_XE_')


def in_sight_line(x, y):
    if math.hypot(x - plan.MIRROR_SOCKET[0], y - plan.MIRROR_SOCKET[1]) < 14.0:
        return True
    for (ax, ay), (bx, by), half in SIGHT_LINES:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < half:
            return True
    return False


def scatter():
    """The instanced scatter (Tools/mneme_meshes/land.py layout()). A key is a mesh's name (always there), <mesh>@before
    (its actor tagged MnemeBefore: hidden once ,after,) or <mesh>@after (tagged MnemeAfter and hidden in game from the
    start). One actor a key; no actor carries more than one time tag."""
    data = gt.read_json(T.ART / 'scatter.json')
    rules_file = T.ART / 'scatter_rules.json'
    written = json.loads(rules_file.read_text()) if rules_file.exists() else {}
    counts, failed, missing, sets = {}, [], [], {'': 0, 'before': 0, 'after': 0}
    for key, rows in sorted(data.items()):
        name, _, where = key.partition('@')
        if name.startswith(SKIP):
            continue
        if where not in SET_TAG:
            failed.append('unknown set in key ' + key)
            where = ''
        asset = mesh(name)
        if asset is None:
            missing.append(key)
            continue
        collide, cull, shadow = rule(name, written)
        placed = [tuple(row) for row in rows if not (name.startswith(TALL) and in_sight_line(row[0] / CM, row[1] / CM))]
        if not placed:
            continue
        label = 'Scatter ' + name[6:] + {'': '', 'before': ' Before', 'after': ' After'}[where]
        actor = gl.instanced(label, asset, placed, bool(collide), cull, bool(shadow), FOLDER + '/Scatter' + {'': '', 'before': '/Before', 'after': '/After'}[where],
                             failed, rt=not name.startswith(PLANTS), tags=tuple(TAGS.get(name, ())) + SET_TAG[where], hidden=where == 'after')
        override = OVERRIDES.get(name)
        material = unreal.load_asset(T.MATS + '/' + override) if override else None
        if material is not None:
            for part in actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
                for slot in range(max(1, part.get_num_materials())):
                    part.set_material(slot, material)
        counts[key] = len(placed)
        sets[where] += len(placed)
    return {'instances': counts, 'total': sum(counts.values()), 'always': sets[''], 'before': sets['before'], 'after': sets['after'], 'missing': missing,
            'failed': sorted(set(failed))}


def start(g):
    """Where editor play starts (the Fall), and the level's directors: BP_Awakening marks an open-world level for the
    shared graphs (TestArrival off); BP_MnemeDirector marks Mneme and runs what is its own."""
    x, y = plan.LANDING_STILL[0] * CM, plan.LANDING_STILL[1] * CM
    sub = actors()
    if not any(isinstance(actor, unreal.PlayerStart) for actor in sub.get_all_level_actors()):
        player = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, g.at(x, y) + 120), unreal.Rotator(0, 0, 0))
        player.set_actor_label('Physis Arrives')
        player.set_folder_path(FOLDER)
    made = []
    lx, ly = plan.LANDING[0] * CM, plan.LANDING[1] * CM
    for name, label in (('BP_Awakening', 'Awakening Director'), ('BP_MnemeDirector', 'Mneme Director')):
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


# The dressing pass's sets that are gone years later (Tools/dressing/recipes.py MNEME_BEFORE_SETS): the three camps
# and the roadside's beacons and crates.
BEFORE_SETS = ('Witness Camp', 'Just Camp', 'Vigil Camp', 'Roadside')


def dress_tags():
    """After the dressing pass (apply:L_Mneme): gives the actors of BEFORE_SETS in the folder MnemeDressing the tag
    MnemeBefore, so the director hides the camps once ,after,. Run as `mneme:level:dress_tags` with L_Mneme open."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != LEVEL:
        raise RuntimeError('open %s first' % LEVEL)
    tagged = {}
    for actor in actors().get_all_level_actors():
        folder = str(actor.get_folder_path())
        for name in BEFORE_SETS:
            if folder == '%sDressing/%s' % (FOLDER, name) or folder.startswith('%sDressing/%s/' % (FOLDER, name)):
                tags = [str(t) for t in actor.get_editor_property('tags')]
                if 'MnemeBefore' not in tags:
                    actor.set_editor_property('tags', tags + ['MnemeBefore'])
                tagged[name] = tagged.get(name, 0) + 1
    return {'tagged': tagged}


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
    elif part == 'terrain':
        report = {'removed': open_level((FOLDER + '/Terrain',)), 'terrain': terrain()}
    elif part == 'water':
        report = {'removed': open_level((FOLDER + '/Water',)), 'water': water(Ground())}
    elif part == 'dress_tags':
        report = dress_tags()
    elif part == 'start':
        report = {'removed': open_level((FOLDER + '/Director',)), 'start': start(Ground())}
    else:
        raise ValueError('unknown mneme level part ' + part)
    save_level()
    return report
