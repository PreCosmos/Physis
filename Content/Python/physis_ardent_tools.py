"""Builds level 11, Ardent, the Burning Plain (`ardent:` operations). Tools/ardent/README.md is the contract.

Run order: textures, materials, import, weave_materials, import:SM_AW_, audio, map_art, blueprints, level
(physis_ardent_level.py); then the Blueprint logic (Tools/blueprint_logic/ardent_logic.py); then scenario and portal
(physis_ardent_scenario.py). In the open editor the operations run through Saved/Ardent/run/live.sh.

Ardent's own meshes (SM_DT_, SM_DN_, SM_DP_, SM_DE_) wear MI_AD_*, instances of the Grove's masters on the Grove's
scans graded for a desert at noon (sun-bleached paint and render, galvanised steel, warm concrete, red sandstone,
worn corrugated iron, silvered timber). The ground is the Grove's layered ground shader with Ardent's layers: sand for
what is left, hardpan in patches, desert pavement, trodden earth, gravel, the roads' asphalt, the Pan's salt (Ardent's
own texture, T_AD_Salt), the forced cracks glowing magenta (drained by MPC_Grove Heal at the end) and red rock on the
slopes. Borrowed meshes keep their own looks (the Hedge's machines, Halcyon's past stair and echoes, the Conclave's
lattices and crates, Kathodos's caches) except the scanned boulders and stones, which take the basin's red.
New masters: M_AD_Beam (the Forge's beam: an unlit additive column of light, brightest where it is seen through its
middle).

  slot            look
  CN_Lacquer      painted steel (the paint scan, vertex colour)   CN_Metal  galvanised steel   CN_Gold  brass
  CN_White        cast concrete           CN_Black  sandstone      CN_Blue  mirror glass (MI_AD_Mirror)
  CN_Cloth        canvas, scrub           CN_Bark   weathered timber        CN_Plaster  adobe render
  CN_Red          worn corrugated iron    CN_Glow   light          CN_Glass  glass     CN_Water  the Pan's water
  CN_Ground       the layered ground

Operations: textures, materials, shade_materials, weave_materials, import, import:PREFIX, audio, blueprints, map_art,
level, level:PART, save, scenario, portal, exec:PATH.
"""
import json
import pathlib
import re

import unreal

import physis_conclave_tools as cn
import physis_gameplay_tools as game
import physis_grove_tools as gt

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
ART = ROOT / 'Art/Meshes/Ardent'
ARDENT = '/Game/Ardent'
MESHES = ARDENT + '/Meshes'
MATS = ARDENT + '/Materials'
AUDIO = ARDENT + '/Audio'
TEXTURES = ARDENT + '/Textures'
LEVEL = '/Game/Levels/L_Ardent'
FOLDER = 'Ardent'
CM = 100.0
library = unreal.EditorAssetLibrary
lib = unreal.MaterialEditingLibrary

PAINT_REF = (.72, .70, .66)
STEEL_REF = (.56, .56, .55)
CONCRETE_REF = (.56, .52, .46)
SANDSTONE_REF = (.42, .25, .15)
RENDER_REF = (.64, .52, .40)
TIMBER_REF = (.38, .30, .22)
RUST_REF = (.48, .24, .11)
GLOW_STRENGTH = 24.0
BREAKUP = (('MacroScale', 3000.0), ('MacroVariation', .30))
SCAN_TINT = (1.25, .92, .78)      # the Grove's brown rocks, reddened to the basin's sandstone
BORROWED = ('SM_GS_Boulder', 'SM_GS_Stone')
FORCED = (1.0, .1, .38)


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


SLOT_MATERIAL = {'CN_Lacquer': 'MI_AD_Paint', 'CN_Metal': 'MI_AD_Steel', 'CN_Gold': 'MI_AD_Brass', 'CN_White': 'MI_AD_Concrete', 'CN_Black': 'MI_AD_Rock',
                 'CN_Blue': 'MI_AD_Mirror', 'CN_Cloth': 'MI_AD_Canvas', 'CN_Bark': 'MI_AD_Timber', 'CN_Plaster': 'MI_AD_Render', 'CN_Red': 'MI_AD_Corrugated',
                 'CN_Glow': 'MI_AD_Glow', 'CN_Glass': 'MI_AD_Glass', 'CN_Water': 'MI_AD_Water', 'CN_Ground': 'MI_AD_Ground'}
OWN_LOOK = {'SM_DT_Brine': 'MI_AD_Brine', 'SM_DN_Beam': 'MI_AD_Beam'}

# The ground's nine layers (the Grove's M_GRGround's parameter names): (layer, texture set or Ardent's own, tile m,
# look (tint RGB, saturation)). The Grove's names stay; at Ardent Forest is the sand, Litter the hardpan patches,
# Grass the desert pavement, Moss the Pan's salt.
GROUND = (('Forest', 'GSand', 3.2, (1.28, 1.02, .82, .75)), ('Litter', 'GDirt', 3.0, (1.05, .86, .68, .7)),
          ('Grass', 'GGravel', 2.6, (1.12, .95, .78, .55)), ('Gravel', 'GGravel', 2.2, (1.0, .9, .8, .6)),
          ('Dirt', 'GDirt', 3.0, (.95, .8, .64, .75)), ('Asphalt', 'GAsphalt', 4.0, (2.4, 2.3, 2.15, .2)),
          ('Moss', 'T_AD_Salt', 6.0, (1.0, 1.0, 1.0, .5)), ('Blight', 'GBlight', 3.0, (.62, .5, .52, .6)), ('Rock', 'GRock', 7.0, (1.15, .92, .82, .8)))


def ground_material():
    """MI_AD_Ground: the Grove's M_GRGround with Ardent's layers (GROUND) and its forced cracks glowing magenta."""
    textures, scalars, vectors = [], [], []
    rows = gt.sets()
    for key, set_name, tile, look in GROUND:
        if set_name.startswith('T_AD_'):
            colour, normal = unreal.load_asset('%s/%s_D' % (TEXTURES, set_name)), unreal.load_asset('%s/%s_N' % (TEXTURES, set_name))
            mean = (.84, .82, .79)
        else:
            colour, normal = gt.scan_texture(set_name, 'D'), gt.scan_texture(set_name, 'N')
            mean = tuple(rows.get(set_name, {}).get('colour') or (.2, .15, .1))
        if colour is not None:
            textures.append((key + 'Colour', colour))
        if normal is not None:
            textures.append((key + 'Normal', normal))
        scalars.append((key + 'Tile', tile * CM))
        vectors += [(key + 'Look', look), (key + 'Mean', mean)]
    scalars += [('RockMoss', 0.0), ('Water', -100000.0), ('BlightGlowStrength', 1.6), ('RockSlopeFrom', .62), ('RockSlopeTo', 1.0), ('Breakup', .9),
                ('MacroVariation', .26)]
    vectors += [('BlightGlow', FORCED), ('RockMossColour', (.05, .04, .03))]
    return gt.instance('MI_AD_Ground', unreal.load_asset(gt.MATS + '/M_GRGround'), scalars, vectors, textures, folder=MATS)


def materials():
    made = [surface('MI_AD_Paint', 'SPaint', PAINT_REF, paint=True, balance=.3).get_name(),
            surface('MI_AD_Steel', 'SSteelPlates', STEEL_REF, balance=.9, metal=True, rough_scale=.85).get_name(),
            surface('MI_AD_Concrete', 'SConcreteOld', CONCRETE_REF, balance=.9).get_name(),
            surface('MI_AD_Rock', 'SRock', SANDSTONE_REF, balance=.95, tint=(1.1, .95, .85), extra=BREAKUP).get_name(),
            surface('MI_AD_Canvas', 'SCanvas', (.5, .45, .35), paint=True, balance=.3).get_name(),
            surface('MI_AD_Timber', 'SWood', TIMBER_REF, paint=True, balance=.45).get_name(),
            surface('MI_AD_Render', 'SConcreteCracked', RENDER_REF, paint=True, balance=.4, tile=2.5).get_name(),
            surface('MI_AD_Corrugated', 'SCorrugated', RUST_REF, paint=True, balance=.55, metal=True, rough_scale=1.1).get_name(),
            plain('MI_AD_Brass', .3, 1.0, (1.0, .78, .45)).get_name(), plain('MI_AD_Mirror', .015, 1.0, (.98, .98, .98)).get_name()]
    gt.instance('MI_AD_Glow', unreal.load_asset(gt.MATS + '/M_GRGlow'), [('Strength', GLOW_STRENGTH)], folder=MATS)
    gt.instance('MI_AD_Brine', unreal.load_asset(gt.MATS + '/M_GRGlow'), [('Strength', 3.0)], folder=MATS)
    gt.instance('MI_AD_Glass', unreal.load_asset(cn.MATS + '/M_CNGlass'), [('Opacity', .5), ('FresnelOpacity', .9), ('Roughness', .05)],
                [('Tint', (.55, .52, .48))], folder=MATS)
    gt.instance('MI_AD_Water', unreal.load_asset(cn.MATS + '/M_CNWater'), [('Ripple', .18), ('RippleSpeed', .35), ('Clarity', 2000.0), ('MaxOpacity', .55),
                                                                         ('TintDepth', 600.0), ('FoamStrength', 0.0), ('FoamWidth', 1.0), ('Roughness', .02)],
                [('WaterColour', (.10, .14, .15)), ('BodyColour', (.04, .06, .065)), ('FoamColour', (.8, .8, .78))], folder=MATS)
    ground_material()
    borrowed = {}
    for stem in BORROWED:
        mesh = unreal.load_asset(gt.SCANS + '/' + stem)
        if mesh is None:
            continue
        mi = gt.instance('MI_AD_Scan_' + stem[6:], mesh.get_material(0), [('Moss', 0.0), ('DetailAmount', .45)], [('Tint', SCAN_TINT), ('DetailMean', (.2, .14, .1))],
                         folder=MATS)
        borrowed[stem] = mi.get_name()
    return {'instances': made + ['MI_AD_Glow', 'MI_AD_Brine', 'MI_AD_Glass', 'MI_AD_Water', 'MI_AD_Ground'], 'borrowed': borrowed,
            'shade': shade_materials(), 'relinked': relink()}


# ---------------------------------------------------------------- the beam

BEAM_CODE = '''float3 n = normalize(N);
float3 v = normalize(V);
float facing = abs(dot(n, v));
float core = pow(facing, Falloff);
float h = saturate(LP.z / Height);
float ends = smoothstep(0.0, 0.05, h) * (1.0 - 0.35 * smoothstep(0.85, 1.0, h));
float flicker = 0.94 + 0.06 * sin(Time * 9.0 + LP.z * 0.003);
return BeamColour.rgb * Intensity * core * ends * flicker;'''


def beam_master(force=True):
    """M_AD_Beam: the Forge's beam on SM_DN_Beam: unlit, additive, two-sided; bright where the column is seen through its
    middle, thin at its edges, a little alive."""
    from physis_center_tools import node
    path = MATS + '/M_AD_Beam'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_AD_Beam', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_ADDITIVE, two_sided=True)
    beam = gt.custom(m, BEAM_CODE, [('N', node(m, unreal.MaterialExpressionVertexNormalWS, -1200, -400)),
                                    ('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -300)),
                                    ('LP', node(m, unreal.MaterialExpressionLocalPosition, -1200, -200)),
                                    ('Time', node(m, unreal.MaterialExpressionTime, -1200, -100)),
                                    ('BeamColour', gt.vector(m, 'BeamColour', (1.0, .96, .88), -1200, 0)),
                                    ('Intensity', gt.scalar(m, 'Intensity', 60.0, -1200, 80)),
                                    ('Falloff', gt.scalar(m, 'Falloff', 2.5, -1200, 160)),
                                    ('Height', gt.scalar(m, 'Height', 6600.0, -1200, 240))], -600, 0, gt.FLOAT3)
    lib.connect_material_property(beam, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance('MI_AD_Beam', m, [('Intensity', 60.0)], folder=MATS)
    return 'built'


def forced_master(force=True):
    """M_AD_Forced: forced Divinity standing in the air round a Draw or a door (BP_Unison wears it): Hesper's tone master
    (physis_hesper_tools.tone_master) in the Grove's sick magenta, thin in the middle, bright at its rims, slow bands
    rising through it (BP_Unison sets its strength, custom primitive data 0)."""
    import physis_hesper_tools as H
    keep = H.MATS
    H.MATS = MATS
    try:
        return H.tone_master('M_AD_Forced', FORCED, base=.22, rim=.65, bands=.35, speed=.25, glow=3.5, force=force)
    finally:
        H.MATS = keep


def shade_materials():
    return {'M_AD_Beam': beam_master(), 'M_AD_Forced': forced_master()}


def weave_materials():
    """A _W copy of each look the woven meshes wear (SM_AW_RoadDeck, SM_AW_QuarryStair), on Arche's weave masters (the
    block motion as world position offset, two-sided)."""
    masters = {'M_GRSurface': '/Game/Arche/Materials/M_AR_SurfaceWeave', 'M_GRPlain': '/Game/Arche/Materials/M_AR_PlainWeave'}
    made, failed = [], []
    for look in ('MI_AD_Concrete', 'MI_AD_Steel', 'MI_AD_Rock', 'MI_AD_Paint'):
        mi = unreal.load_asset(MATS + '/' + look)
        if mi is None:
            failed.append(look + ': missing')
            continue
        master = masters.get(mi.get_base_material().get_name())
        if master is None or not library.does_asset_exist(master):
            failed.append('%s: no weave master for %s' % (look, mi.get_base_material().get_name()))
            continue
        path = MATS + '/' + look + '_W'
        if library.does_asset_exist(path):
            library.delete_asset(path)
        copy = library.duplicate_asset(MATS + '/' + look, path)
        lib.set_material_instance_parent(copy, unreal.load_asset(master))
        lib.update_material_instance(copy)
        game.save(copy)
        made.append(look + '_W')
    return {'made': made, 'failed': failed}


# ---------------------------------------------------------------- import

NO_COLLISION = ('SM_DT_PanWater', 'SM_DT_Brine', 'SM_DN_Beam', 'SM_DN_HelioMirror', 'SM_DN_Tuft', 'SM_DN_Scrub', 'SM_DN_Cell', 'SM_DN_Heart',
                'SM_DN_Bell', 'SM_DN_Waybill', 'SM_DN_Pole', 'SM_DE_')
BOX_MESHES = ('SM_DN_Valve', 'SM_DN_Cache', 'SM_DN_Barricade', 'SM_DN_Tannoy', 'SM_DN_Lorry', 'SM_DN_Wagon', 'SM_DN_Drive', 'SM_DN_Boat', 'SM_DN_Sign',
              'SM_DN_CellRack', 'SM_DN_Console', 'SM_DN_HelioPost', 'SM_DN_GateDoor', 'SM_DN_ControlDoor', 'SM_DP_')
HARD_LODS = ((1.0, 1.0), (.5, .3), (.25, .12), (.12, .04))
TERRAIN_LODS = ((1.0, 1.0), (.5, .45), (.25, .2))


def apply_slots(mesh, suffix=''):
    unknown = []
    stem = mesh.get_name()
    for index, slot in enumerate(mesh.get_editor_property('static_materials')):
        name = cn.slot_name(slot)
        want = OWN_LOOK.get(stem) or SLOT_MATERIAL.get(name)
        if want and suffix and library.does_asset_exist(MATS + '/' + want + suffix):
            want += suffix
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
        missing = apply_slots(mesh, '_W' if stem.startswith('SM_AW_') else '')
        if missing:
            unknown[stem] = missing
        cn.collision(mesh, 'box' if stem.startswith(BOX_MESHES) else 'none' if stem.startswith(NO_COLLISION) else 'complex')
        # SM_AW_: a thing in blocks (Reweave): no reduced levels, a reduction would join one block's faces to another's.
        chain = TERRAIN_LODS if stem.startswith('SM_DT_Terrain') else None if stem.startswith(('SM_DT_', 'SM_AW_', 'SM_DN_Beam')) else HARD_LODS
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
            apply_slots(mesh, '_W' if mesh.get_name().startswith('SM_AW_') else '')
            game.save(mesh)
            count += 1
    return count


def import_textures():
    made = []
    for path in sorted((ROOT / 'Art/Textures/Ardent').glob('*.png')):
        game.import_file(str(path), TEXTURES)
        texture = unreal.load_asset(TEXTURES + '/' + path.stem)
        if texture is None:
            continue
        gt.settle_texture(texture, 'N' if path.stem.endswith('_N') else 'DH')
        made.append(path.stem)
    return {'textures': made}


def import_audio():
    sounds, voices, loops = 0, 0, []
    music_class = unreal.load_asset(cn.MUSIC_CLASS)
    for path in sorted((ROOT / 'Art/Audio/Ardent').glob('*.wav')):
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
    for path in sorted((ROOT / 'Art/Audio/Ardent/Voice').glob('*.wav')):
        game.import_file(str(path), AUDIO + '/Voice')
        voices += 1
    return {'sounds': sounds, 'voices': voices, 'looping': loops}


# ---------------------------------------------------------------- Blueprints

NEW_BLUEPRINTS = ('BP_ArdentDirector', 'BP_ArdentCurrent')


def blueprints():
    """Ardent's own Blueprints (Tools/blueprint_logic/ardent_logic.py writes their graphs). Everything else it plays with
    is another level's and shared."""
    made = []
    for name in NEW_BLUEPRINTS:
        if library.does_asset_exist(game.BLUEPRINTS + '/' + name):
            continue
        bp = cn.new_blueprint(name)
        if name == 'BP_ArdentCurrent':
            gt.shape(bp, unreal.load_asset(cn.MESHES + '/SM_CN_Current'))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        game.save(bp)
        made.append(name)
    return {'made': made, 'shared': [name for name in ('BP_LinkNode', 'BP_SettleBarrier', 'BP_Trace', 'BP_Weave', 'BP_Unison', 'BP_AbilitySocket',
                                                       'BP_Stilled', 'BP_SitWith', 'BP_Requirement', 'BP_Switch', 'BP_Platform', 'BP_Hazard')
                                     if library.does_asset_exist(game.BLUEPRINTS + '/' + name)]}


def map_art():
    game.import_file(str(ROOT / 'Art/UI/T_UI_MapArdent.png'), '/Game/UI')
    texture = unreal.load_asset('/Game/UI/T_UI_MapArdent')
    if texture is None:
        raise RuntimeError('Art/UI/T_UI_MapArdent.png did not import')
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
    _module('physis_ardent_plan')        # the editor keeps modules loaded: every operation starts from the plan and text on disk
    _module('physis_ardent_lore')
    if operation.startswith('exec:'):
        scope = dict(globals())
        exec(open(operation.split(':', 1)[1]).read(), scope)
        return json.dumps(scope.get('RESULT'), default=str)
    if operation == 'textures':
        return json.dumps(import_textures(), default=str)
    if operation == 'materials':
        return json.dumps(materials(), default=str)
    if operation == 'shade_materials':
        return json.dumps(shade_materials(), default=str)
    if operation == 'weave_materials':
        return json.dumps(weave_materials(), default=str)
    if operation == 'import' or operation.startswith('import:'):
        return json.dumps(import_meshes(operation.partition(':')[2]), default=str)
    if operation == 'audio':
        return json.dumps(import_audio(), default=str)
    if operation == 'blueprints':
        return json.dumps(blueprints(), default=str)
    if operation == 'map_art':
        return json.dumps(map_art(), default=str)
    if operation == 'level':
        return json.dumps(_module('physis_ardent_level').build_level(), default=str)
    if operation.startswith('level:'):
        return json.dumps(_module('physis_ardent_level').execute(operation.split(':', 1)[1]), default=str)
    if operation == 'save':
        _module('physis_ardent_level').save_level()
        return json.dumps({'saved': LEVEL})
    if operation == 'scenario':
        return json.dumps(_module('physis_ardent_scenario').place(_module('physis_ardent_level').Ground()), default=str)
    if operation == 'portal':
        return json.dumps(_module('physis_ardent_scenario').portal(), default=str)
    raise ValueError('unknown ardent operation ' + operation)
