"""Builds level 12, Fallow, the City Under the Storm (`fallow:` operations). Tools/fallow/README.md is the contract.

Run order: textures, materials, import, weave_materials, import:SM_AW_, audio, map_art, blueprints, level
(physis_fallow_level.py); then the Blueprint logic (Tools/blueprint_logic/fallow_logic.py); then scenario and portal
(physis_fallow_scenario.py). In the open editor the operations run through Saved/Fallow/run/live.sh.

Everything at Fallow is wet. Its own meshes (SM_FT_, SM_FN_, SM_FP_, SM_FE_) wear MI_FA_*, instances of the Grove's
masters on the Grove's scans graded dark and smooth (rain-dark dressed stone, black basalt, silver alloy, the Vigil's
enamel). Kathodos's meshes, which the city is built of, wear the same looks as twins of Arche's (TWINS; regrade()
swaps them on whatever is placed in L_Fallow). The ground is the Grove's layered ground shader with Fallow's layers:
dark heath earth, moss in patches, wet turf, trodden mud, gravel, the roads' flagstones and the Mirror Court's paving
(Fallow's own texture, T_FA_Flag), the charged seams glowing violet (drained by MPC_Grove Heal at the end) and basalt
on the slopes.
New masters: M_FA_Bolt (the Standing Bolt: an unlit additive column, a hard writhing core and a soft sheath),
M_FA_Charged (an Anchor's charge standing in the air: Hesper's tone master in violet), M_FA_Storm (the sky: a dome
drawn from the view direction, an overcast deck driven by the wind, lit from inside by lightning, which tears open
from the zenith when the Mantle opens) and M_FA_Rain (the rain: streaks on shells that follow Physis).

  slot            look
  CN_Lacquer      the Vigil's enamel (the paint scan, vertex colour)   CN_Metal  silver alloy   CN_Gold  electrum
  CN_White        dressed pale stone      CN_Black  basalt         CN_Blue  glazed tile
  CN_Cloth        heather and fern        CN_Bark   wet timber     CN_Plaster  lime render
  CN_Red          verdigris bronze        CN_Glow   light          CN_Glass  crystal    CN_Water  standing water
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
ART = ROOT / 'Art/Meshes/Fallow'
FALLOW = '/Game/Fallow'
MESHES = FALLOW + '/Meshes'
MATS = FALLOW + '/Materials'
AUDIO = FALLOW + '/Audio'
TEXTURES = FALLOW + '/Textures'
LEVEL = '/Game/Levels/L_Fallow'
FOLDER = 'Fallow'
CM = 100.0
library = unreal.EditorAssetLibrary
lib = unreal.MaterialEditingLibrary

CONCRETE_REF = (.50, .50, .48)
ROCK_REF = (.22, .21, .19)
STEEL_REF = (.34, .33, .32)
PAINT_REF = (.36, .42, .36)
RENDER_REF = (.58, .54, .48)
TIMBER_REF = (.26, .20, .14)
RUST_REF = (.30, .16, .09)
GLOW_STRENGTH = 24.0
BREAKUP = (('MacroScale', 3000.0), ('MacroVariation', .30))
WET = .8                          # it rained in the night: surfaces are a little smoother than dry
SCAN_TINT = (.62, .66, .56)       # the Grove's rocks, greened a little
BORROWED = ('SM_GS_Boulder', 'SM_GS_Stone')
CHARGE = (1.0, .10, .08)          # the Cipher's signal red
BLOSSOM_TINT = (4.6, 2.9, 16.0)    # over the leaf atlas's green: pink-white
BLOSSOM_GAIN = 1.8


def surface(name, set_name, ref, paint=False, balance=.92, metal=False, tint=(1.0, 1.0, 1.0), tile=None, rough_scale=1.0, extra=()):
    """An M_GRSurface instance on a Grove texture set, graded toward `ref`, wet (its roughness scaled by WET)."""
    row = gt.sets().get(set_name, {})
    scalars = [('Tile', (tile or row.get('tile_m') or 2.0) * CM), ('Paint', 1.0 if paint else 0.0), ('Balance', balance),
               ('MetalScale', 1.0 if metal else 0.0), ('RustLo', 2.0), ('RustHi', 3.0), ('RoughScale', rough_scale * WET)] + list(extra)
    vectors = [('ScanMean', tuple(row.get('colour') or (.3, .3, .3))), ('Reference', tuple(ref)), ('Tint', tint)]
    return gt.instance(name, unreal.load_asset(gt.MATS + '/M_GRSurface'), scalars, vectors,
                       [('ScanColour', gt.scan_texture(set_name, 'D')), ('ScanNormal', gt.scan_texture(set_name, 'N')),
                        ('ScanMasks', gt.scan_texture(set_name, 'ARM'))], folder=MATS)


def plain(name, rough, metal, tint=(1.0, 1.0, 1.0)):
    return gt.instance(name, unreal.load_asset(gt.MATS + '/M_GRPlain'), [('Roughness', rough), ('Metallic', metal)], [('Tint', tint)], folder=MATS)


SLOT_MATERIAL = {'CN_Lacquer': 'MI_FA_Paint', 'CN_Metal': 'MI_FA_Steel', 'CN_Gold': 'MI_FA_Brass', 'CN_White': 'MI_FA_Concrete', 'CN_Black': 'MI_FA_Rock',
                 'CN_Blue': 'MI_FA_Tile', 'CN_Cloth': 'MI_FA_Leaf', 'CN_Bark': 'MI_FA_Timber', 'CN_Plaster': 'MI_FA_Render', 'CN_Red': 'MI_FA_Rust',
                 'CN_Glow': 'MI_FA_Glow', 'CN_Glass': 'MI_FA_Glass', 'CN_Water': 'MI_FA_Water', 'CN_Ground': 'MI_FA_Ground'}
OWN_LOOK = {'SM_FT_Canal': 'MI_FA_Stream', 'SM_FT_Petals': 'MI_FA_Petals'}
# No twins at Fallow: the borrowed meshes are Earth's and keep their own looks.
TWINS = {}
_twins = {}

# The ground's nine layers (the Grove's M_GRGround's parameter names): (layer, texture set or Fallow's own, tile m,
# look (tint RGB, saturation)). At Fallow Forest is leaf-mould under the growth, Litter last year's leaves in patches,
# Grass the spring meadow, Asphalt the streets, Moss (uv v) the paving of the Lido, the cutting's ballast and the Close.
GROUND = (('Forest', 'GForest', 3.2, (.85, .9, .8, .9)), ('Litter', 'GLitter', 3.0, (.8, .82, .7, .85)),
          ('Grass', 'GGrass', 2.6, (.62, .80, .42, 1.0)), ('Gravel', 'GGravel', 2.2, (.9, .9, .88, .6)),
          ('Dirt', 'GDirt', 3.0, (.66, .6, .52, .85)), ('Asphalt', 'GAsphalt', 4.0, (1.15, 1.17, 1.2, .3)),
          ('Moss', 'T_FA_Flag', 6.0, (.52, .56, .46, .7)), ('Blight', 'GBlight', 3.0, (.6, .42, .4, .6)), ('Rock', 'GRock', 7.0, (.5, .52, .46, .6)))


def ground_material():
    """MI_FA_Ground: the Grove's M_GRGround with Fallow's layers (GROUND) and its charged seams glowing violet."""
    textures, scalars, vectors = [], [], []
    rows = gt.sets()
    for key, set_name, tile, look in GROUND:
        if set_name.startswith('T_FA_') and not library.does_asset_exist('%s/%s_D' % (TEXTURES, set_name)):
            set_name = 'GAsphalt'          # no texture of Fallow's own: the Grove's asphalt, paler
        if set_name.startswith('T_FA_'):
            colour, normal = unreal.load_asset('%s/%s_D' % (TEXTURES, set_name)), unreal.load_asset('%s/%s_N' % (TEXTURES, set_name))
            mean = (.45, .46, .48)
        else:
            colour, normal = gt.scan_texture(set_name, 'D'), gt.scan_texture(set_name, 'N')
            mean = tuple(rows.get(set_name, {}).get('colour') or (.2, .15, .1))
        if colour is not None:
            textures.append((key + 'Colour', colour))
        if normal is not None:
            textures.append((key + 'Normal', normal))
        scalars.append((key + 'Tile', tile * CM))
        vectors += [(key + 'Look', look), (key + 'Mean', mean)]
    scalars += [('RockMoss', .7), ('Water', -100000.0), ('BlightGlowStrength', 2.2), ('RockSlopeFrom', .75), ('RockSlopeTo', 1.1), ('Breakup', .9),
                ('MacroVariation', .26)]
    vectors += [('BlightGlow', CHARGE), ('RockMossColour', (.06, .10, .035))]
    return gt.instance('MI_FA_Ground', unreal.load_asset(gt.MATS + '/M_GRGround'), scalars, vectors, textures, folder=MATS)


def materials():
    made = [surface('MI_FA_Paint', 'SPaint', PAINT_REF, paint=True, balance=.3).get_name(),
            surface('MI_FA_Steel', 'SSteelPlates', STEEL_REF, balance=.9, metal=True, rough_scale=1.0).get_name(),
            surface('MI_FA_Concrete', 'SConcreteOld', CONCRETE_REF, balance=.9, tint=(1.0, 1.0, .97), extra=BREAKUP).get_name(),
            surface('MI_FA_Rock', 'SRock', ROCK_REF, balance=.95, tint=(.95, 1.0, .92), extra=BREAKUP).get_name(),
            surface('MI_FA_Leaf', 'SCanvas', (.16, .26, .10), paint=True, balance=.3, rough_scale=1.3).get_name(),
            surface('MI_FA_Timber', 'SWood', TIMBER_REF, paint=True, balance=.45).get_name(),
            surface('MI_FA_Render', 'SConcreteCracked', RENDER_REF, paint=True, balance=.4, tile=2.5).get_name(),
            surface('MI_FA_Rust', 'SCorrugated' if 'SCorrugated' in gt.sets() else 'SSteelPlates', RUST_REF, paint=True, balance=.55, metal=True,
                    rough_scale=1.2).get_name(),
            plain('MI_FA_Brass', .32, 1.0, (.9, .72, .42)).get_name(), plain('MI_FA_Tile', .10, 0.0, (.42, .66, .70)).get_name()]
    for name in ('MI_FA_Leaf',):
        leaf = unreal.load_asset(MATS + '/' + name)
        try:
            overrides = leaf.get_editor_property('base_property_overrides')
            overrides.set_editor_property('override_two_sided', True)
            overrides.set_editor_property('two_sided', True)
            leaf.set_editor_property('base_property_overrides', overrides)
            lib.update_material_instance(leaf)
            game.save(leaf)
        except Exception as error:
            unreal.log_warning('MI_FA_Leaf not two-sided: %s' % error)
    gt.instance('MI_FA_Glow', unreal.load_asset(gt.MATS + '/M_GRGlow'), [('Strength', GLOW_STRENGTH)], folder=MATS)
    gt.instance('MI_FA_Glass', unreal.load_asset(cn.MATS + '/M_CNGlass'), [('Opacity', .82), ('FresnelOpacity', .97), ('Roughness', .08)],
                [('Tint', (.10, .13, .13))], folder=MATS)
    water = unreal.load_asset(cn.MATS + '/M_CNWater')
    gt.instance('MI_FA_Water', water, [('Ripple', .12), ('RippleSpeed', .5), ('Clarity', 260.0), ('MaxOpacity', .78), ('TintDepth', 200.0),
                                       ('FoamStrength', 0.0), ('FoamWidth', 1.0), ('Roughness', .02)],
                [('WaterColour', (.05, .075, .06)), ('BodyColour', (.02, .03, .022)), ('FoamColour', (.7, .72, .75))], folder=MATS)
    gt.instance('MI_FA_Stream', water, [('Ripple', .45), ('RippleSpeed', 1.4), ('Clarity', 180.0), ('MaxOpacity', .9), ('TintDepth', 110.0),
                                        ('FoamStrength', .25), ('FoamWidth', 2.0), ('Roughness', .06)],
                [('WaterColour', (.07, .10, .08)), ('BodyColour', (.03, .045, .032)), ('FoamColour', (.75, .78, .74))], folder=MATS)
    blossom()
    ground_material()
    borrowed = {}
    for stem in BORROWED:
        mesh = unreal.load_asset(gt.SCANS + '/' + stem)
        if mesh is None:
            continue
        mi = gt.instance('MI_FA_Scan_' + stem[6:], mesh.get_material(0), [('Moss', .8), ('DetailAmount', .45)], [('Tint', SCAN_TINT), ('DetailMean', (.2, .14, .1))],
                         folder=MATS)
        borrowed[stem] = mi.get_name()
    return {'instances': made + ['MI_FA_Glow', 'MI_FA_Glass', 'MI_FA_Water', 'MI_FA_Stream', 'MI_FA_Ground'], 'borrowed': borrowed,
            'shade': shade_materials(), 'relinked': relink()}


def blossom():
    """MI_FA_Blossom: the Grove's broadleaf cards as cherry blossom (the flowering trees are the Grove's scanned birch and
    beech wearing it: physis_fallow_level.SUBSTITUTE)."""
    path = MATS + '/MI_FA_Blossom'
    if library.does_asset_exist(path):
        library.delete_asset(path)
    copy = library.duplicate_asset('/Game/Grove/Materials/MI_GR_Leaf_LBroadleaf', path)
    for key, value in (('Gain', BLOSSOM_GAIN), ('AlbedoVariation', .22), ('SubsurfaceStrength', 1.4), ('Sick', 0.0)):
        lib.set_material_instance_scalar_parameter_value(copy, key, value)
    for key, value in (('WarmTint', BLOSSOM_TINT), ('SubsurfaceTint', (1.0, .78, .86))):
        lib.set_material_instance_vector_parameter_value(copy, key, unreal.LinearColor(value[0], value[1], value[2], 1.0))
    lib.update_material_instance(copy)
    game.save(copy)
    return copy


def twin(material):
    """The wet twin of an Arche material (or None)."""
    if material is None:
        return None
    name = material.get_name()
    if name not in TWINS:
        return None
    if name not in _twins:
        path = MATS + '/' + TWINS[name]
        _twins[name] = unreal.load_asset(path) if library.does_asset_exist(path) else None
    return _twins[name]


def regrade(actor):
    """Swaps every Arche material on the actor's mesh components for its wet twin (the meshes stay Kathodos's)."""
    swapped = 0
    for part in actor.get_components_by_class(unreal.StaticMeshComponent):
        if part.get_editor_property('static_mesh') is None:
            continue
        for slot in range(part.get_num_materials()):
            material = part.get_material(slot)
            new = twin(material)
            if new is not None and new != material:
                part.set_material(slot, new)
                swapped += 1
    return swapped


# ---------------------------------------------------------------- the Bolt, the sky and the rain

NOISE = '''struct NZ
{
    float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
    float n(float2 p)
    {
        float2 i = floor(p);
        float2 f = frac(p);
        f = f * f * (3.0 - 2.0 * f);
        return lerp(lerp(h(i), h(i + float2(1.0, 0.0)), f.x), lerp(h(i + float2(0.0, 1.0)), h(i + float2(1.0, 1.0)), f.x), f.y);
    }
    float fbm(float2 p)
    {
        float a = 0.5;
        float s = 0.0;
        for (int k = 0; k < 5; k++) { s += a * n(p); p = p * 2.03 + 17.0; a *= 0.5; }
        return s;
    }
};
NZ nz;
'''

PETAL_CODE = NOISE + '''float2 uv = UV;
float column = floor(uv.x);
float r = nz.h(float2(column, 3.0));
// one petal to a column: it falls slowly, sways across its column and turns (its width breathes)
float fall = uv.y * Rows * (0.7 + 0.6 * r) + T * Speed * (0.6 + 0.8 * r) + r * 7.0;
float y = frac(fall);
float sway = 0.28 * sin(fall * 6.0 + r * 40.0 + T * (0.6 + r));
float turn = 0.45 + 0.55 * abs(sin(T * (1.5 + 2.0 * r) + r * 20.0));
float fx = abs(frac(uv.x) - 0.5 - sway);
float fy = abs(y - 0.5);
float petal = smoothstep(Width * turn, Width * turn * 0.4, fx) * smoothstep(Length, Length * 0.4, fy);
float fade = smoothstep(0.0, 0.12, UV.y) * smoothstep(1.0, 0.8, UV.y);
return petal * fade * step(1.0 - Density, nz.h(float2(column, 9.0)));'''


def _cpd(m, name, index, x, y):
    from physis_center_tools import node
    return node(m, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=0.0, use_custom_primitive_data=True,
                primitive_data_index=index)


def charged_master(force=True):
    """M_FA_Charged: an Anchor's charge standing in the air round it, or across a landing (BP_Unison wears it): Hesper's
    tone master (physis_hesper_tools.tone_master) in the Mantle's violet, thin in the middle, bright at its rims, slow
    bands rising through it (BP_Unison sets its strength, custom primitive data 0)."""
    import physis_hesper_tools as H
    keep = H.MATS
    H.MATS = MATS
    try:
        return H.tone_master('M_FA_Charged', CHARGE, base=.22, rim=.65, bands=.35, speed=.6, glow=3.5, force=force)
    finally:
        H.MATS = keep


def petal_master(force=True):
    """M_FA_Petals: the blossom on SM_FT_Petals' shells (unlit, translucent, two-sided): one petal to a column of the
    shell's uv, falling slowly, swaying and turning. Its colour is set near a sunlit white surface's luminance."""
    from physis_center_tools import node
    path = MATS + '/M_FA_Petals'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_FA_Petals', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True)
    petal = gt.custom(m, PETAL_CODE, [('UV', node(m, unreal.MaterialExpressionTextureCoordinate, -1200, -300)), ('T', node(m, unreal.MaterialExpressionTime, -1200, -200)),
                                      ('Rows', gt.scalar(m, 'Rows', 1.6, -1200, -20)), ('Speed', gt.scalar(m, 'Speed', .16, -1200, 60)),
                                      ('Width', gt.scalar(m, 'Width', .11, -1200, 140)), ('Length', gt.scalar(m, 'Length', .012, -1200, 220)),
                                      ('Density', gt.scalar(m, 'Density', .30, -1200, 300))], -600, 0, gt.FLOAT1)
    amount = gt.scalar(m, 'Opacity', .9, -600, 200)
    mult = node(m, unreal.MaterialExpressionMultiply, -300, 100)
    lib.connect_material_expressions(petal, '', mult, 'A')
    lib.connect_material_expressions(amount, '', mult, 'B')
    lib.connect_material_property(mult, '', unreal.MaterialProperty.MP_OPACITY)
    lib.connect_material_property(gt.vector(m, 'PetalColour', (3.4, 2.7, 2.9), -600, -200), '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance('MI_FA_Petals', m, [], folder=MATS)
    return 'built'


def shade_materials():
    return {'M_FA_Charged': charged_master(), 'M_FA_Petals': petal_master()}


def weave_materials():
    """A _W copy of each look the woven meshes wear (SM_AW_WalkSpan, SM_AW_Keystone), on Arche's weave masters (the
    block motion as world position offset, two-sided)."""
    masters = {'M_GRSurface': '/Game/Arche/Materials/M_AR_SurfaceWeave', 'M_GRPlain': '/Game/Arche/Materials/M_AR_PlainWeave'}
    made, failed = [], []
    for look in ('MI_FA_Steel', 'MI_FA_Paint', 'MI_FA_Concrete', 'MI_FA_Timber', 'MI_FA_Rust', 'MI_FA_Brass'):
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

NO_COLLISION = ('SM_FT_Canal', 'SM_FT_Disc', 'SM_FT_Petals', 'SM_FV_', 'SM_FN_Clock', 'SM_FN_Seal', 'SM_FN_SeedTin', 'SM_FE_')
BOX_MESHES = ('SM_FN_Breaker', 'SM_FN_Barricade', 'SM_FN_CrownHorn', 'SM_FN_ClockDoor', 'SM_FN_AssemblyDoor', 'SM_FN_Shutter', 'SM_FN_Car', 'SM_FN_Planter',
              'SM_FN_Pier', 'SM_FP_')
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
        cn.collision(mesh, 'box' if stem.startswith(BOX_MESHES) and stem != 'SM_FN_ClockDoor_' else 'none' if stem.startswith(NO_COLLISION) or stem == 'SM_FN_Clock' else 'complex')
        # SM_AW_: a thing in blocks (Reweave): no reduced levels, a reduction would join one block's faces to another's.
        chain = TERRAIN_LODS if stem.startswith('SM_FT_Terrain') else None if stem.startswith(('SM_FT_', 'SM_AW_')) else HARD_LODS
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
    for path in sorted((ROOT / 'Art/Textures/Fallow').glob('*.png')):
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
    for path in sorted((ROOT / 'Art/Audio/Fallow').glob('*.wav')):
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
    for path in sorted((ROOT / 'Art/Audio/Fallow/Voice').glob('*.wav')):
        game.import_file(str(path), AUDIO + '/Voice')
        voices += 1
    return {'sounds': sounds, 'voices': voices, 'looping': loops}


# ---------------------------------------------------------------- Blueprints

NEW_BLUEPRINTS = ('BP_FallowDirector', 'BP_FallowCurrent')


def blueprints():
    """Fallow's own Blueprints (Tools/blueprint_logic/fallow_logic.py writes their graphs). Everything else it plays with
    is another level's and shared."""
    made = []
    for name in NEW_BLUEPRINTS:
        if library.does_asset_exist(game.BLUEPRINTS + '/' + name):
            continue
        bp = cn.new_blueprint(name)
        if name == 'BP_FallowCurrent':
            gt.shape(bp, unreal.load_asset(cn.MESHES + '/SM_CN_Current'))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        game.save(bp)
        made.append(name)
    return {'made': made, 'shared': [name for name in ('BP_LinkNode', 'BP_SettleBarrier', 'BP_Trace', 'BP_Weave', 'BP_Unison', 'BP_AbilitySocket',
                                                       'BP_Stilled', 'BP_SitWith', 'BP_Requirement', 'BP_Switch', 'BP_Platform', 'BP_Hazard')
                                     if library.does_asset_exist(game.BLUEPRINTS + '/' + name)]}


def map_art():
    game.import_file(str(ROOT / 'Art/UI/T_UI_MapFallow.png'), '/Game/UI')
    texture = unreal.load_asset('/Game/UI/T_UI_MapFallow')
    if texture is None:
        raise RuntimeError('Art/UI/T_UI_MapFallow.png did not import')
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
    _module('physis_fallow_plan')        # the editor keeps modules loaded: every operation starts from the plan and text on disk
    _module('physis_fallow_lore')
    if operation.startswith('exec:'):
        scope = dict(globals())
        exec(open(operation.split(':', 1)[1]).read(), scope)
        return json.dumps(scope.get('RESULT'), default=str)
    if operation == 'textures':
        return json.dumps(import_textures(), default=str)
    if operation == 'blossom':
        return json.dumps({'made': blossom().get_name()}, default=str)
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
        return json.dumps(_module('physis_fallow_level').build_level(), default=str)
    if operation.startswith('level:'):
        return json.dumps(_module('physis_fallow_level').execute(operation.split(':', 1)[1]), default=str)
    if operation == 'save':
        _module('physis_fallow_level').save_level()
        return json.dumps({'saved': LEVEL})
    if operation == 'scenario':
        return json.dumps(_module('physis_fallow_scenario').place(_module('physis_fallow_level').Ground()), default=str)
    if operation == 'portal':
        return json.dumps(_module('physis_fallow_scenario').portal(), default=str)
    raise ValueError('unknown fallow operation ' + operation)
