"""Builds level 10, the Threshold, the Reckoning (`threshold:` operations). Tools/threshold/README.md is the contract.

Run order: materials, import, audio, map_art, blueprints, level (physis_threshold_level.py); then the Blueprint logic
(Tools/blueprint_logic/threshold_logic.py); then scenario and portal (physis_threshold_scenario.py). In the open editor
the operations run through Saved/Threshold/run/live.sh.

The Threshold is a human station on an airless moon: its own meshes (SM_TT_, SM_TN_, SM_TP_) wear MI_TH_*, instances of
the Grove's masters on the Grove's scans graded for hard vacuum light (white paint, bare steel, gold foil, concrete,
grey regolith). Borrowed meshes keep their own looks (the Conclave's barricades, lattices and AL, the Hedge's machines,
Kathodos's stair and First Ones, Halcyon's past stair and echoes), except the scanned boulders and stones, which wear
the moon's grey. Two masters are new:
  M_TH_Sky   the sky on the sky dome, drawn from the view direction alone: black, the galaxy's band with its dust and its
             bright core, dense hard stars, the Threshold's white sun (SunDir), and two named stars, the Sun (Earth's,
             north-west) and Arche's (north-east)
  M_TH_Ward  the Vigil's ward-light standing in the air: Hesper's tone master in a luminous violet (BP_Unison sets its
             strength, custom primitive data 0)

  slot            look
  CN_Lacquer      white painted panels (the paint scan)   CN_Metal  bare steel (the plate-steel scan)
  CN_Gold         gold foil                                 CN_White  cast concrete (the slab scan)
  CN_Black        dark rock                                 CN_Blue   solar cells (dark blue glass)
  CN_Cloth        canvas, painted                           CN_Bark   dark composite
  CN_Plaster      dust                CN_Glow  light       CN_Glass  glass          CN_Ground  regolith

Operations: materials, shade_materials, import, import:PREFIX, audio, blueprints, map_art, level, level:PART, save,
scenario, portal, exec:PATH.
"""
import json
import pathlib
import re

import unreal

import physis_conclave_tools as cn
import physis_gameplay_tools as game
import physis_grove_tools as gt

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
ART = ROOT / 'Art/Meshes/Threshold'
THRESHOLD = '/Game/Threshold'
MESHES = THRESHOLD + '/Meshes'
MATS = THRESHOLD + '/Materials'
AUDIO = THRESHOLD + '/Audio'
LEVEL = '/Game/Levels/L_Threshold'
FOLDER = 'Threshold'
CM = 100.0
library = unreal.EditorAssetLibrary
lib = unreal.MaterialEditingLibrary

PANEL_REF = (.70, .70, .69)
STEEL_REF = (.56, .56, .56)
CONCRETE_REF = (.42, .415, .405)
ROCK_REF = (.13, .128, .125)
REGOLITH_REF = (.18, .178, .172)
GLOW_STRENGTH = 24.0
BREAKUP = (('MacroScale', 3000.0), ('MacroVariation', .32))
SCAN_TINT = (.74, 1.1, 1.8)       # the Grove's brown rocks, greyed to the moon's (the scan's own colour is brown)
BORROWED = ('SM_GS_Boulder', 'SM_GS_Stone')
WARD = (.62, .30, 1.0)


def surface(name, set_name, ref, paint=False, balance=.92, metal=False, tint=(1.0, 1.0, 1.0), tile=None, rough_scale=1.0, extra=()):
    """An M_GRSurface instance on a Grove texture set, graded toward `ref`."""
    row = gt.sets().get(set_name, {})
    scalars = [('Tile', (tile or row.get('tile_m') or 2.0) * CM), ('Paint', 1.0 if paint else 0.0), ('Balance', balance),
               ('MetalScale', 1.0 if metal else 0.0), ('RustLo', 2.0), ('RustHi', 3.0), ('RoughScale', rough_scale)] + list(extra)
    vectors = [('ScanMean', tuple(row.get('colour') or (.3, .3, .3))), ('Reference', tuple(ref)), ('Tint', tint)]
    return gt.instance(name, unreal.load_asset(gt.MATS + '/M_GRSurface'), scalars, vectors,
                       [('ScanColour', gt.scan_texture(set_name, 'D')), ('ScanNormal', gt.scan_texture(set_name, 'N')),
                        ('ScanMasks', gt.scan_texture(set_name, 'ARM'))], folder=MATS)


def plain(name, rough, metal, tint=(1.0, 1.0, 1.0)):
    return gt.instance(name, unreal.load_asset(gt.MATS + '/M_GRPlain'), [('Roughness', rough), ('Metallic', metal)], [('Tint', tint)], folder=MATS)


SLOT_MATERIAL = {'CN_Lacquer': 'MI_TH_Panel', 'CN_Metal': 'MI_TH_Steel', 'CN_Gold': 'MI_TH_Foil', 'CN_White': 'MI_TH_Concrete', 'CN_Black': 'MI_TH_Rock',
                 'CN_Blue': 'MI_TH_Solar', 'CN_Cloth': 'MI_TH_Cloth', 'CN_Bark': 'MI_TH_Composite', 'CN_Plaster': 'MI_TH_Dust', 'CN_Red': 'MI_TH_Red',
                 'CN_Glow': 'MI_TH_Glow', 'CN_Glass': 'MI_TH_Glass', 'CN_Ground': 'MI_TH_Ground'}


def materials():
    made = [surface('MI_TH_Panel', 'SPaint', PANEL_REF, paint=True, balance=.3).get_name(),
            surface('MI_TH_Steel', 'SSteelPlates', STEEL_REF, balance=.9, metal=True, rough_scale=.8).get_name(),
            surface('MI_TH_Concrete', 'SConcreteSlab', CONCRETE_REF, balance=.9).get_name(),
            surface('MI_TH_Rock', 'SRock', ROCK_REF, balance=.95, extra=BREAKUP).get_name(),
            surface('MI_TH_Cloth', 'SCanvas', (.3, .3, .3), paint=True, balance=.3).get_name(),
            surface('MI_TH_Ground', 'SRock', REGOLITH_REF, balance=.93, tile=6.0, tint=(.96, .96, .97), extra=BREAKUP).get_name(),
            surface('MI_TH_Solar', 'SSolar', (.03, .05, .09), balance=.85, rough_scale=.5).get_name(),
            plain('MI_TH_Foil', .22, 1.0, (1.0, .80, .45)).get_name(), plain('MI_TH_Composite', .7, 0.0).get_name(), plain('MI_TH_Dust', .95, 0.0).get_name(), plain('MI_TH_Red', .6, 0.0).get_name(),
            plain('MI_TH_Amber', .55, 0.0, (1.0, .52, .1)).get_name()]
    gt.instance('MI_TH_Glow', unreal.load_asset(gt.MATS + '/M_GRGlow'), [('Strength', GLOW_STRENGTH)], folder=MATS)
    gt.instance('MI_TH_Glass', unreal.load_asset(cn.MATS + '/M_CNGlass'), [('Opacity', .38), ('FresnelOpacity', .95), ('Roughness', .05)],
                [('Tint', (.8, .86, .92))], folder=MATS)
    borrowed = {}
    for stem in BORROWED:
        mesh = unreal.load_asset(gt.SCANS + '/' + stem)
        if mesh is None:
            continue
        mi = gt.instance('MI_TH_Scan_' + stem[6:], mesh.get_material(0), [('Moss', 0.0), ('DetailAmount', .45)], [('Tint', SCAN_TINT), ('DetailMean', (.16, .16, .16))],
                         folder=MATS)
        borrowed[stem] = mi.get_name()
    return {'instances': made + ['MI_TH_Glow', 'MI_TH_Glass'], 'borrowed': borrowed, 'shade': shade_materials(), 'relinked': relink()}


# ---------------------------------------------------------------- the new masters

def ward_master(force=True):
    """M_TH_Ward: Hesper's tone master (physis_hesper_tools.tone_master) in the Vigil's luminous violet: thin in the
    middle, bright at its rims, slow bands rising through it."""
    import physis_hesper_tools as H
    keep = H.MATS
    H.MATS = MATS
    try:
        return H.tone_master('M_TH_Ward', WARD, base=.2, rim=.6, bands=.3, speed=.2, glow=3.5, force=force)
    finally:
        H.MATS = keep


SKY_CODE = '''float3 d = normalize(-V);
float up = d.z;
float3 col = SkyBase.rgb;
// the galaxy: a band round a great circle, brightest toward its core, broken by dark lanes of dust
float3 g = normalize(float3(0.22, 0.42, 0.88));
float lat = dot(d, g);
float band = exp(-pow(lat / 0.17, 2.0));
float3 core = normalize(float3(-0.55, -0.62, 0.56));
float bulge = pow(saturate(dot(d, core) * 0.5 + 0.5), 7.0);
float n1 = sin(d.x * 23.0 + d.y * 17.0 + 1.3) * sin(d.y * 29.0 - d.z * 13.0 + 0.7) * sin(d.z * 19.0 + d.x * 11.0);
float n2 = sin(d.x * 61.0 - d.z * 47.0) * sin(d.y * 53.0 + d.x * 37.0) * sin(d.z * 71.0 - d.y * 41.0);
float dust = saturate(0.55 + 0.9 * n1 + 0.35 * n2 - 0.6 * exp(-pow(lat / 0.035, 2.0)));
float glowband = band * (0.35 + 0.65 * bulge) * dust;
col += BandColour.rgb * glowband + CoreColour.rgb * band * bulge * dust;
// the stars: three layers of cells on the sphere, one star in a share of them, many more along the band
float3 stars = 0;
for (int L = 0; L < 3; L++)
{
    float sc = 170.0 * (1.0 + L * 1.7);
    float3 p = d * sc;
    float3 c = floor(p);
    float3 f = frac(p);
    float h = frac(sin(dot(c, float3(127.1, 311.7, 74.7)) + L * 17.0) * 43758.5453);
    float h2 = frac(h * 91.37 + 0.123);
    float3 o = float3(frac(h * 13.1), frac(h * 7.7), frac(h * 3.3)) * 0.6 + 0.2;
    float r = length(f - o);
    float dens = (0.07 + 0.3 * band * dust) / (1.0 + L * 0.4);
    float on = step(1.0 - dens, h2);
    float size = 0.09 + 0.08 * frac(h * 5.1);
    float b = on * saturate(1.0 - r / size);
    b = b * b * (0.25 + 2.0 * pow(frac(h * 51.3), 4.0));
    float3 tint = lerp(float3(1.0, 0.82, 0.66), float3(0.74, 0.86, 1.0), frac(h * 29.0));
    stars += b * tint / (1.0 + L * 0.6);
}
col += stars * StarGain * Stars;
// the two named stars: the Sun (Earth's, warm) and Arche's (cold), each a hard point with a little glare
float ms = dot(d, normalize(SolDir.xyz));
float ma = dot(d, normalize(ArcheDir.xyz));
col += float3(1.0, 0.86, 0.62) * NamedGain * (smoothstep(0.9999975, 0.999999, ms) + 0.004 * pow(saturate(ms), 80000.0));
col += float3(0.70, 0.84, 1.0) * NamedGain * (smoothstep(0.9999975, 0.999999, ma) + 0.004 * pow(saturate(ma), 80000.0));
// the Threshold's own sun: a white disc with a tight glare
float m = dot(d, normalize(SunDir.xyz));
float disc = smoothstep(cos(SunSize * 1.15), cos(SunSize), m);
col += SunColour.rgb * (SunGain * disc + GlareGain * pow(saturate(m), 6000.0) + GlareGain * 0.002 * pow(saturate(m), 300.0));
// below the horizon only the crater's rim and the moon's own dark ground
col = lerp(SkyBase.rgb * 0.5, col, smoothstep(-0.06, 0.0, up));
return col;'''


def sky_master(force=True):
    """M_TH_Sky: the deep sky on SM_TT_Sky (unlit, a sky material), drawn from the view direction alone. SunDir points at
    the sun (the level sets it to match the sunlight); Stars scales the stars (1)."""
    from physis_center_tools import node
    path = MATS + '/M_TH_Sky'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_TH_Sky', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    for key in ('is_sky', 'b_is_sky'):
        try:
            m.set_editor_property(key, True)
            break
        except Exception:
            pass
    stars = node(m, unreal.MaterialExpressionScalarParameter, -1200, 600, parameter_name='Stars', default_value=1.0, use_custom_primitive_data=True,
                 primitive_data_index=0)
    sky = gt.custom(m, SKY_CODE, [('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -400)), ('Stars', stars),
                                  ('SkyBase', gt.vector(m, 'SkyBase', (.00012, .00014, .0002), -1200, -300)),
                                  ('BandColour', gt.vector(m, 'BandColour', (.03, .03, .036), -1200, -220)),
                                  ('CoreColour', gt.vector(m, 'CoreColour', (.06, .048, .034), -1200, -140)),
                                  ('StarGain', gt.scalar(m, 'StarGain', 24.0, -1200, -60)),
                                  ('SolDir', gt.vector(m, 'SolDir', (.63, -.75, .2), -1200, 20)),
                                  ('ArcheDir', gt.vector(m, 'ArcheDir', (.6, .76, .25), -1200, 100)),
                                  ('NamedGain', gt.scalar(m, 'NamedGain', 400.0, -1200, 180)),
                                  ('SunDir', gt.vector(m, 'SunDir', (-.35, .86, .37), -1200, 260)), ('SunSize', gt.scalar(m, 'SunSize', .0075, -1200, 340)),
                                  ('SunColour', gt.vector(m, 'SunColour', (1.0, .98, .95), -1200, 420)), ('SunGain', gt.scalar(m, 'SunGain', 4000.0, -1200, 500)),
                                  ('GlareGain', gt.scalar(m, 'GlareGain', 30.0, -1200, 580))], -600, 0, gt.FLOAT3)
    lib.connect_material_property(sky, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    return 'built'


def shade_materials():
    return {'M_TH_Ward': ward_master(), 'M_TH_Sky': sky_master()}


# ---------------------------------------------------------------- import

NO_COLLISION = ('SM_TT_Sky', 'SM_TN_LogPlate', 'SM_TN_Drum', 'SM_TN_Core', 'SM_TN_Ear')
BOX_MESHES = ('SM_TN_Beacon', 'SM_TN_Cache', 'SM_TN_Console', 'SM_TN_Lamp', 'SM_TN_Barricade', 'SM_TP_')
HARD_LODS = ((1.0, 1.0), (.5, .3), (.25, .12), (.12, .04))
TERRAIN_LODS = ((1.0, 1.0), (.5, .45), (.25, .2))


def apply_slots(mesh):
    unknown = []
    stem = mesh.get_name()
    for index, slot in enumerate(mesh.get_editor_property('static_materials')):
        name = cn.slot_name(slot)
        want = 'M_TH_Sky' if stem == 'SM_TT_Sky' else SLOT_MATERIAL.get(name)
        material = unreal.load_asset(MATS + '/' + want) if want and library.does_asset_exist(MATS + '/' + want) else None
        if material is None:
            unknown.append('%s -> %s' % (name, want))
            continue
        if slot.get_editor_property('material_interface') != material:
            mesh.set_material(index, material)
    return unknown


def import_meshes(prefix=''):
    made, unknown, failed, notes = [], {}, [], []
    for path in sorted(ART.glob(prefix + '*.fbx')):
        stem = path.stem
        if re.search(r'_LOD\d$', stem):
            continue
        game.import_file(str(path), MESHES, cn.import_options())
        mesh = unreal.load_asset(MESHES + '/' + stem)
        if mesh is None:
            failed.append(stem)
            continue
        missing = apply_slots(mesh)
        if missing:
            unknown[stem] = missing
        cn.collision(mesh, 'box' if stem.startswith(BOX_MESHES) else 'none' if stem.startswith(NO_COLLISION) else 'complex')
        chain = TERRAIN_LODS if stem.startswith('SM_TT_Terrain') else None if stem.startswith('SM_TT_') else HARD_LODS
        if chain is not None:
            why = cn.apply_lods(mesh, chain)
            if why:
                notes.append('%s: %s' % (stem, why))
        game.save(mesh)
        made.append(stem)
    return {'meshes': len(made), 'failed': failed, 'unknown_slots': unknown, 'lods': notes}


def relink():
    count = 0
    for path in library.list_assets(MESHES, False) if library.does_directory_exist(MESHES) else []:
        mesh = unreal.load_asset(path)
        if isinstance(mesh, unreal.StaticMesh):
            apply_slots(mesh)
            game.save(mesh)
            count += 1
    return count


def import_audio():
    sounds, voices, loops = 0, 0, []
    music_class = unreal.load_asset(cn.MUSIC_CLASS)
    for path in sorted((ROOT / 'Art/Audio/Threshold').glob('*.wav')):
        if path.stem.endswith('_Excerpt'):
            continue
        game.import_file(str(path), AUDIO)
        wave = unreal.load_asset(AUDIO + '/' + path.stem)
        if wave is None:
            continue
        looping = path.stem.startswith(('S_Music_', 'S_Amb_'))
        wave.set_editor_property('looping', looping)
        if path.stem.startswith('S_Amb_') and music_class is not None:
            wave.set_editor_property('sound_class_object', music_class)
        game.save(wave)
        if looping:
            loops.append(path.stem)
        sounds += 1
    for path in sorted((ROOT / 'Art/Audio/Threshold/Voice').glob('*.wav')):
        game.import_file(str(path), AUDIO + '/Voice')
        voices += 1
    return {'sounds': sounds, 'voices': voices, 'looping': loops}


# ---------------------------------------------------------------- Blueprints

NEW_BLUEPRINTS = ('BP_ThresholdDirector', 'BP_ThresholdCurrent')


def blueprints():
    """The Threshold's own Blueprints (Tools/blueprint_logic/threshold_logic.py writes their graphs). Everything else it
    plays with is another level's and shared."""
    made = []
    for name in NEW_BLUEPRINTS:
        if library.does_asset_exist(game.BLUEPRINTS + '/' + name):
            continue
        bp = cn.new_blueprint(name)
        if name == 'BP_ThresholdCurrent':
            gt.shape(bp, unreal.load_asset(cn.MESHES + '/SM_CN_Current'))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        game.save(bp)
        made.append(name)
    return {'made': made, 'shared': [name for name in ('BP_LinkNode', 'BP_SettleBarrier', 'BP_Trace', 'BP_Weave', 'BP_Unison', 'BP_AbilitySocket',
                                                       'BP_Stilled', 'BP_SitWith', 'BP_Requirement', 'BP_Switch')
                                     if library.does_asset_exist(game.BLUEPRINTS + '/' + name)]}


def map_art():
    game.import_file(str(ROOT / 'Art/UI/T_UI_MapThreshold.png'), '/Game/UI')
    texture = unreal.load_asset('/Game/UI/T_UI_MapThreshold')
    if texture is None:
        raise RuntimeError('Art/UI/T_UI_MapThreshold.png did not import')
    texture.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    texture.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property('never_stream', True)
    texture.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    for axis in ('address_x', 'address_y'):
        texture.set_editor_property(axis, unreal.TextureAddress.TA_CLAMP)
    game.save(texture)
    return {'map': [texture.blueprint_get_size_x(), texture.blueprint_get_size_y()]}


# ---------------------------------------------------------------- dispatcher

def _module(name):
    import importlib
    module = importlib.import_module(name)
    importlib.reload(module)
    return module


def execute(operation):
    _module('physis_threshold_plan')        # the editor keeps modules loaded: every operation starts from the plan and text on disk
    _module('physis_threshold_lore')
    if operation.startswith('exec:'):
        scope = dict(globals())
        exec(open(operation.split(':', 1)[1]).read(), scope)
        return json.dumps(scope.get('RESULT'), default=str)
    if operation == 'materials':
        return json.dumps(materials(), default=str)
    if operation == 'shade_materials':
        return json.dumps(shade_materials(), default=str)
    if operation == 'import' or operation.startswith('import:'):
        return json.dumps(import_meshes(operation.partition(':')[2]), default=str)
    if operation == 'audio':
        return json.dumps(import_audio(), default=str)
    if operation == 'blueprints':
        return json.dumps(blueprints(), default=str)
    if operation == 'map_art':
        return json.dumps(map_art(), default=str)
    if operation == 'level':
        return json.dumps(_module('physis_threshold_level').build_level(), default=str)
    if operation.startswith('level:'):
        return json.dumps(_module('physis_threshold_level').execute(operation.split(':', 1)[1]), default=str)
    if operation == 'save':
        _module('physis_threshold_level').save_level()
        return json.dumps({'saved': LEVEL})
    if operation == 'scenario':
        _module('physis_threshold_lore')
        return json.dumps(_module('physis_threshold_scenario').place(_module('physis_threshold_level').Ground()), default=str)
    if operation == 'portal':
        return json.dumps(_module('physis_threshold_scenario').portal(), default=str)
    raise ValueError('unknown threshold operation ' + operation)
