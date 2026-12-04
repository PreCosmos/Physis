"""Builds level 9, Asteria, the City of Hidden Stars, on Arche (`asteria:` operations). Tools/asteria/README.md is the
contract.

Run order: materials, import, audio, map_art, blueprints, level (physis_asteria_level.py); then the Blueprint logic
(Tools/blueprint_logic/asteria_logic.py); then scenario and portal (physis_asteria_scenario.py). In the open editor the
operations run through Saved/Asteria/run/live.sh.

Asteria is on Arche: it stands on Kathodos's meshes (SM_AN_, SM_AV_, the animals), Hesper's Unison meshes and the
Grove's material masters and scans; nothing new is downloaded. What makes it the night is the grading: MI_AS_* are
Arche's MI_AR_* graded for moonlight (pale cool stone, black basalt, silver), and every Arche material on a mesh placed
in L_Asteria is swapped for its MI_AS_ twin (regrade()). Four masters are new:
  M_AS_Umbra    the Shroud's dark standing in the air: Hesper's tone master in a dark violet, mostly opaque, with slow
                bands of violet rising through it; its strength the component's custom primitive data 0 (BP_Unison sets it)
  M_AS_Veiled   a First One's own colours (the vertex colour) under the Shroud's dark with violet sparks in it; custom
                primitive data 0 is the veil (1 Veiled .. 0 woken), which BP_Stilled lowers as they wake
  M_AS_Sky      the night sky on the sky dome, drawn from the view direction alone: a deep blue-black, the moon, and
                the stars (and the galaxy's band) by custom primitive data 0 (0 under the Shroud .. 1 lifted), with the
                Shroud's slow violet veil over the zenith while they are hidden
  M_AS_UmbraBody  (an instance) the Umbra-shapes' bodies: near-black, a little glossy

  slot            look
  CN_White STONE  the slab-concrete scan graded to moon-pale stone    CN_Black ROCK  the rock scan graded to basalt
  CN_Metal ALLOY  the plate-steel scan graded to silver               CN_Lacquer     enamel (vertex colour paint)
  CN_Gold         electrum      CN_Red  the AL's red     CN_Blue  glaze     CN_Cloth  the canvas scan, painted
  CN_Plaster      lichen (the Umbra-shapes: M_AS_UmbraBody)          CN_Bark  dark wood       CN_Glow  light
  CN_Glass        crystal, cool                   CN_Ground  the terrain             CN_Water  the Moon Pools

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
ART = ROOT / 'Art/Meshes/Asteria'
ASTERIA = '/Game/Asteria'
MESHES = ASTERIA + '/Meshes'
MATS = ASTERIA + '/Materials'
AUDIO = ASTERIA + '/Audio'
LEVEL = '/Game/Levels/L_Asteria'
FOLDER = 'Asteria'
CM = 100.0
library = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary

STONE_REF = (.56, .57, .60)
ROCK_REF = (.11, .11, .13)
SILVER_REF = (.55, .56, .58)
DUST_REF = (.30, .30, .32)
GLOW_STRENGTH = 24.0
BREAKUP = (('MacroScale', 4000.0), ('MacroVariation', .38))
SCAN_TINT = (.78, .82, .95)       # the Grove's brown rocks, cooled to the crater's basalt
GROUND_TINT = (.70, .72, .80)
BORROWED = ('SM_GS_Boulder', 'SM_GS_Stone', 'SM_GS_CliffC', 'SM_GS_CliffA', 'SM_GS_CliffB')
UMBRA = (.30, .14, .70)
VEIL = (.018, .012, .035)
LAMP = (.55, .85, 1.0)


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


SLOT_MATERIAL = {'CN_Bark': 'MI_AS_Wood', 'CN_White': 'MI_AS_Stone', 'CN_Black': 'MI_AS_Rock', 'CN_Metal': 'MI_AS_Silver', 'CN_Lacquer': 'MI_AS_Enamel',
                 'CN_Gold': 'MI_AS_Electrum', 'CN_Red': 'MI_AS_Red', 'CN_Blue': 'MI_AS_Glaze', 'CN_Cloth': 'MI_AS_Cloth', 'CN_Plaster': 'MI_AS_Lichen',
                 'CN_Glow': 'MI_AS_Glow', 'CN_Glass': 'MI_AS_Crystal', 'CN_Ground': 'MI_AS_Ground', 'CN_Water': 'MI_AS_Pool'}
# Arche's materials and their night twins: regrade() swaps one for the other on whatever is placed in L_Asteria.
TWINS = {'MI_AR_Stone': 'MI_AS_Stone', 'MI_AR_Rock': 'MI_AS_Rock', 'MI_AR_Alloy': 'MI_AS_Silver', 'MI_AR_Enamel': 'MI_AS_Enamel',
         'MI_AR_Electrum': 'MI_AS_Electrum', 'MI_AR_Tile': 'MI_AS_Glaze', 'MI_AR_Cloth': 'MI_AS_Cloth', 'MI_AR_Lichen': 'MI_AS_Lichen',
         'MI_AR_Crystal': 'MI_AS_Crystal', 'MI_AR_Ground': 'MI_AS_Ground', 'MI_AR_Scan_Boulder': 'MI_AS_Scan_Boulder',
         'MI_AR_Scan_Stone': 'MI_AS_Scan_Stone', 'MI_AR_Scan_CliffC': 'MI_AS_Scan_CliffC', 'MI_AR_FrostGrass': 'MI_AS_NightGrass',
         'MI_AR_Hide': 'MI_AS_Hide'}


def materials():
    made = [surface('MI_AS_Stone', 'SConcreteSlab', STONE_REF, balance=.9, tint=(.95, .97, 1.04)).get_name(),
            surface('MI_AS_Rock', 'SRock', ROCK_REF, balance=.95, extra=BREAKUP).get_name(),
            surface('MI_AS_Silver', 'SSteelPlates', SILVER_REF, balance=.9, metal=True, rough_scale=.7).get_name(),
            surface('MI_AS_Enamel', 'SPaint', (.6, .6, .64), paint=True, balance=.3).get_name(),
            surface('MI_AS_Cloth', 'SCanvas', (.5, .5, .55), paint=True, balance=.3).get_name(),
            surface('MI_AS_Wood', 'SPlanks', (.12, .08, .055), paint=True, balance=.55).get_name(),
            surface('MI_AS_Ground', 'SRock', DUST_REF, balance=.9, tile=7.0, tint=GROUND_TINT, extra=BREAKUP).get_name(),
            plain('MI_AS_Electrum', .3, 1.0, (1.0, .92, .78)).get_name(), plain('MI_AS_Red', .6, 0.0).get_name(),
            plain('MI_AS_Glaze', .14, 0.0, (.5, .7, 2.2)).get_name(), plain('MI_AS_Lichen', .9, 0.0, (.75, .85, .8)).get_name(),
            plain('MI_AS_Hide', .42, 0.0).get_name(), plain('MI_AS_UmbraBody', .28, 0.0, (.7, .6, .95)).get_name()]
    gt.instance('MI_AS_Glow', unreal.load_asset(gt.MATS + '/M_GRGlow'), [('Strength', GLOW_STRENGTH)], folder=MATS)
    gt.instance('MI_AS_Crystal', unreal.load_asset(cn.MATS + '/M_CNGlass'), [('Opacity', .42), ('FresnelOpacity', .95), ('Roughness', .06)],
                [('Tint', (.72, .82, 1.0))], folder=MATS)
    water = unreal.load_asset(cn.MATS + '/M_CNWater')
    gt.instance('MI_AS_Pool', water, [('Ripple', .06), ('RippleSpeed', .25), ('Clarity', 400.0), ('MaxOpacity', .94), ('TintDepth', 300.0),
                                      ('FoamStrength', .02), ('FoamWidth', 1.0), ('Roughness', .01)],
                [('WaterColour', (.02, .03, .05)), ('BodyColour', (.004, .006, .012)), ('FoamColour', (.6, .65, .75))], folder=MATS)
    borrowed = {}
    for stem in BORROWED:
        mesh = unreal.load_asset(gt.SCANS + '/' + stem)
        if mesh is None:
            continue
        mi = gt.instance('MI_AS_Scan_' + stem[6:], mesh.get_material(0), [('Moss', 0.0), ('DetailAmount', .5)], [('Tint', SCAN_TINT), ('DetailMean', (.2, .14, .08))],
                         folder=MATS)
        borrowed[stem] = mi.get_name()
    grass = gt.instance('MI_AS_NightGrass', unreal.load_asset(gt.MATS + '/M_GRLeaf'), [('Part', 1.0), ('WindAmount', .8), ('Flutter', .3), ('Gain', .7)],
                        [('WarmTint', (.75, .9, 1.05))],
                        [('Sheet', gt.scan_texture('LGrass', 'D')), ('SheetNormal', gt.scan_texture('LGrass', 'N')),
                         ('SheetMasks', gt.scan_texture('LGrass', 'ARM'))], folder=MATS)
    return {'instances': made + ['MI_AS_Glow', 'MI_AS_Crystal', 'MI_AS_Pool', grass.get_name()], 'borrowed': borrowed, 'shade': shade_materials(),
            'relinked': relink()}


# ---------------------------------------------------------------- the new masters

def umbra_master(force=True):
    """M_AS_Umbra: Hesper's tone master (physis_hesper_tools.tone_master) in the Shroud's dark violet: dense, faintly
    lit at its rims, slow bands rising through it."""
    import physis_hesper_tools as H
    keep = H.MATS
    H.MATS = MATS
    try:
        return H.tone_master('M_AS_Umbra', UMBRA, base=.62, rim=.3, bands=.22, speed=.12, glow=.55, force=force)
    finally:
        H.MATS = keep


VEILED_CODE = (gt.cn.value_noise('na', 'LP / 18.0 + Rnd * 7.3') + gt.cn.value_noise('nb', 'LP / 3.0 + Rnd * 3.1') + '''float3 own = VC.rgb * (1.0 + 0.08 * (na - 0.5));
float f = saturate(F * (0.85 + 0.3 * (na - 0.5)));
float3 col = lerp(own, VeilColour.rgb * (0.8 + 0.4 * nb), f);
float spark = pow(saturate(nb * 1.25 - 0.25), 9.0) * (0.6 + 0.4 * sin(T * 0.9 + na * 20.0));
Glow = SparkColour.rgb * spark * f * SparkGain;
float peak = max(col.r, max(col.g, col.b));
col *= min(1.0, 0.9 / max(peak, 0.0001));
return float4(col, lerp(0.7, 0.22, f));''')


def veiled_master(force=True):
    """M_AS_Veiled: a First One's own colours under the Shroud's dark, violet sparks caught in it. Custom primitive
    data 0 is the veil (1 Veiled .. 0 woken), which BP_Stilled lowers as they wake."""
    path = MATS + '/M_AS_Veiled'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_AS_Veiled', MATS, used_with_instanced_static_meshes=True)
    amount = gt.node(m, unreal.MaterialExpressionScalarParameter, -1200, 500, parameter_name='Veil', default_value=1.0, use_custom_primitive_data=True,
                     primitive_data_index=0)
    surf = gt.cg.custom_outputs(gt.custom(m, VEILED_CODE, [
        ('VC', gt.node(m, unreal.MaterialExpressionVertexColor, -1200, -300)), ('LP', gt.node(m, unreal.MaterialExpressionLocalPosition, -1200, -200)),
        ('Rnd', cn.object_random(m, -1400, -100)), ('T', gt.node(m, unreal.MaterialExpressionTime, -1200, 0)), ('F', amount),
        ('VeilColour', gt.vector(m, 'VeilColour', VEIL, -1200, 300)), ('SparkColour', gt.vector(m, 'SparkColour', UMBRA, -1200, 380)),
        ('SparkGain', gt.scalar(m, 'SparkGain', 6.0, -1200, 460))], -700, -200, gt.FLOAT4), [('Glow', gt.FLOAT3)])
    lib.connect_material_property(cn.mask(m, surf, 'rgb', -350, -250), '', gt.PROP.MP_BASE_COLOR)
    lib.connect_material_property(cn.mask(m, surf, 'a', -350, -130), '', gt.PROP.MP_ROUGHNESS)
    lib.connect_material_property(surf, 'Glow', gt.PROP.MP_EMISSIVE_COLOR)
    lib.connect_material_property(gt.scalar(m, 'Specular', .5, -350, 100), '', gt.PROP.MP_SPECULAR)
    gt.finish(m)
    return 'built'


SKY_CODE = '''float3 d = normalize(-V);
float up = d.z;
float3 col = SkyHigh.rgb + SkyLow.rgb * pow(1.0 - saturate(up), 4.0);
// the stars: three layers of cells on the sphere, one star in a share of them, more along the galaxy's band
float3 g = normalize(float3(0.35, -0.6, 0.72));
float band = exp(-pow(dot(d, g) / 0.2, 2.0));
float3 stars = 0;
for (int L = 0; L < 3; L++)
{
    float sc = 160.0 * (1.0 + L * 1.8);
    float3 p = d * sc;
    float3 c = floor(p);
    float3 f = frac(p);
    float h = frac(sin(dot(c, float3(127.1, 311.7, 74.7)) + L * 17.0) * 43758.5453);
    float h2 = frac(h * 91.37 + 0.123);
    float3 o = float3(frac(h * 13.1), frac(h * 7.7), frac(h * 3.3)) * 0.6 + 0.2;
    float r = length(f - o);
    float dens = (0.045 + 0.12 * band) / (1.0 + L * 0.5);
    float on = step(1.0 - dens, h2);
    float size = 0.1 + 0.09 * frac(h * 5.1);
    float b = on * saturate(1.0 - r / size);
    b = b * b * (0.3 + 1.7 * pow(frac(h * 51.3), 3.0)) * (0.8 + 0.2 * sin(T * (1.0 + 3.0 * h) + h * 40.0));
    float3 tint = lerp(float3(1.0, 0.78, 0.6), float3(0.72, 0.85, 1.0), frac(h * 29.0));
    stars += b * tint / (1.0 + L * 0.7);
}
float neb = band * (0.55 + 0.45 * sin(d.x * 23.0 + d.y * 17.0) * sin(d.y * 31.0 - d.z * 13.0));
float above = smoothstep(-0.02, 0.06, up);
col += (stars * StarGain + neb * BandColour.rgb) * S * above;
// the moon: a disc with a soft halo, always (the Shroud could not hide it)
float3 md = normalize(MoonDir.xyz);
float m = dot(d, md);
float disc = smoothstep(cos(MoonSize * 1.08), cos(MoonSize), m);
float shade = 0.82 + 0.18 * sin(d.x * 300.0) * sin(d.y * 270.0 + d.z * 190.0);
col += MoonColour.rgb * MoonGain * disc * shade + MoonColour.rgb * HaloGain * pow(saturate(m), 220.0) + MoonColour.rgb * HaloGain * 0.08 * pow(saturate(m), 12.0);
// the Shroud's veil over the zenith while the stars are hidden
float a = atan2(d.y, d.x);
float sh = saturate(up * 1.4) * (0.55 + 0.45 * sin(a * 5.0 + T * 0.04 + up * 9.0)) * (0.6 + 0.4 * sin(a * 3.0 - T * 0.03 - up * 6.0));
col = col * (1.0 - 0.6 * (1.0 - S) * saturate(up + 0.2)) + ShroudColour.rgb * sh * (1.0 - S) * above;
// below the horizon: the dark land beyond the rim (the rim hides most of it)
col = lerp(SkyLow.rgb * 0.3, col, smoothstep(-0.08, 0.0, up));
return col;'''


def sky_master(force=True):
    """M_AS_Sky: the night sky on SM_YT_Sky (unlit, a sky material: no fog or aerial perspective over it), drawn from
    the view direction alone. Custom primitive data 0 is the stars (0 under the Shroud .. 1 lifted; the director
    raises it); MoonDir points at the moon (the level sets it to match the moonlight)."""
    from physis_center_tools import node
    path = MATS + '/M_AS_Sky'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_AS_Sky', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    for key in ('is_sky', 'b_is_sky'):
        try:
            m.set_editor_property(key, True)
            break
        except Exception:
            pass
    stars = node(m, unreal.MaterialExpressionScalarParameter, -1200, 600, parameter_name='Stars', default_value=0.0, use_custom_primitive_data=True,
                 primitive_data_index=0)
    sky = gt.custom(m, SKY_CODE, [('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -400)), ('T', node(m, unreal.MaterialExpressionTime, -1200, -300)),
                                  ('S', stars), ('SkyHigh', gt.vector(m, 'SkyHigh', (.0012, .0018, .0042), -1200, -200)),
                                  ('SkyLow', gt.vector(m, 'SkyLow', (.006, .008, .016), -1200, -120)),
                                  ('StarGain', gt.scalar(m, 'StarGain', 7.0, -1200, -40)), ('BandColour', gt.vector(m, 'BandColour', (.022, .024, .038), -1200, 40)),
                                  ('MoonDir', gt.vector(m, 'MoonDir', (-.55, .35, .6), -1200, 120)), ('MoonSize', gt.scalar(m, 'MoonSize', .018, -1200, 200)),
                                  ('MoonColour', gt.vector(m, 'MoonColour', (.85, .9, 1.0), -1200, 280)), ('MoonGain', gt.scalar(m, 'MoonGain', 3.0, -1200, 360)),
                                  ('HaloGain', gt.scalar(m, 'HaloGain', .25, -1200, 440)),
                                  ('ShroudColour', gt.vector(m, 'ShroudColour', (.010, .004, .022), -1200, 520))], -600, 0, gt.FLOAT3)
    lib.connect_material_property(sky, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    return 'built'


def lamp_master(force=True):
    """M_AS_LampGlow: a lamp of the city. M_GRGlow's light (the vertex colour times Strength) times MPC_Grove's Heal,
    which BP_AsteriaDirector keeps at 0 under the Shroud and raises with the stars: the lamps are dark until the
    Shroud lifts, then light with the sky."""
    path = MATS + '/M_AS_LampGlow'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_AS_LampGlow', MATS, used_with_instanced_static_meshes=True)
    glow = gt.custom(m, 'return VC.rgb * Strength * saturate(Heal);', [
        ('VC', gt.node(m, unreal.MaterialExpressionVertexColor, -900, -100)), ('Strength', gt.scalar(m, 'Strength', GLOW_STRENGTH, -900, 50)),
        ('Heal', gt.mpc_value(m, 'Heal', -900, 150))], -500, 0, gt.FLOAT3)
    lib.connect_material_property(glow, '', gt.PROP.MP_EMISSIVE_COLOR)
    lib.connect_material_property(gt.node(m, unreal.MaterialExpressionConstant3Vector, -500, -200, constant=unreal.LinearColor(.02, .02, .03, 1.0)),
                                  '', gt.PROP.MP_BASE_COLOR)
    lib.connect_material_property(gt.scalar(m, 'Roughness', .35, -500, 200), '', gt.PROP.MP_ROUGHNESS)
    gt.finish(m)
    return 'built'


# Kathodos's pieces whose lights are the city's lamps: dark until the Shroud lifts (not the House of Lamps, nor the
# lanterns on the Rift's ramp, which show a fallen player the way out).
LAMP_MESHES = ('SM_AN_Lantern', 'SM_AN_House', 'SM_AN_Hall')
LAMP_KEEP = ('House of Lamps', 'Ramp Lantern')


def lamp_twin(material, mesh_name, label=''):
    """M_AS_LampGlow for Arche's glow on one of the city's lamps (or None)."""
    if material is None or material.get_name() != 'MI_AR_Glow' or not mesh_name.startswith(LAMP_MESHES) or any(k in label for k in LAMP_KEEP):
        return None
    return unreal.load_asset(MATS + '/M_AS_LampGlow')


def shade_materials():
    return {'M_AS_Umbra': umbra_master(), 'M_AS_Veiled': veiled_master(), 'M_AS_Sky': sky_master(), 'M_AS_LampGlow': lamp_master()}


# ---------------------------------------------------------------- import

NO_COLLISION = ('SM_YE_', 'SM_YN_Lens', 'SM_YT_Pool', 'SM_YT_Sky', 'SM_YN_Chart', 'SM_YN_Shroud', 'SM_YN_OrreryDoor')
BOX_MESHES = ('SM_YN_UmbraDoor', 'SM_YN_Scope', 'SM_YN_StarStone', 'SM_YP_')
HARD_LODS = ((1.0, 1.0), (.5, .3), (.25, .12), (.12, .04))
TERRAIN_LODS = ((1.0, 1.0), (.5, .45), (.25, .2))


def apply_slots(mesh):
    unknown = []
    stem = mesh.get_name()
    for index, slot in enumerate(mesh.get_editor_property('static_materials')):
        name = cn.slot_name(slot)
        want = SLOT_MATERIAL.get(name)
        if stem == 'SM_YT_Sky':
            want = 'M_AS_Sky'
        elif stem.startswith(('SM_YP_Veiled', 'SM_YP_Averted')) and name != 'CN_Glow':
            want = 'M_AS_Veiled'
        elif stem.startswith('SM_YE_') and name == 'CN_Plaster':
            want = 'MI_AS_UmbraBody'
        elif stem == 'SM_YN_UmbraDoor':
            want = 'M_AS_Umbra'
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
        chain = TERRAIN_LODS if stem.startswith('SM_YT_Terrain') else None if stem.startswith('SM_YT_') else HARD_LODS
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


_twins = {}


def twin(material):
    """The night twin of an Arche material (or None)."""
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
    """Swaps every Arche material on the actor's mesh components for its night twin (the meshes stay Kathodos's)."""
    swapped = 0
    for part in actor.get_components_by_class(unreal.StaticMeshComponent):
        if part.get_editor_property('static_mesh') is None:
            continue
        for slot in range(part.get_num_materials()):
            material = part.get_material(slot)
            new = twin(material) or lamp_twin(material, part.get_editor_property('static_mesh').get_name(), actor.get_actor_label())
            if new is not None and new != material:
                part.set_material(slot, new)
                swapped += 1
    return swapped


def import_audio():
    sounds, voices, loops = 0, 0, []
    music_class = unreal.load_asset(cn.MUSIC_CLASS)
    for path in sorted((ROOT / 'Art/Audio/Asteria').glob('*.wav')):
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
    for path in sorted((ROOT / 'Art/Audio/Asteria/Voice').glob('*.wav')):
        game.import_file(str(path), AUDIO + '/Voice')
        voices += 1
    return {'sounds': sounds, 'voices': voices, 'looping': loops}


# ---------------------------------------------------------------- Blueprints

NEW_BLUEPRINTS = ('BP_AsteriaDirector', 'BP_AsteriaCurrent')


def blueprints():
    """Asteria's own Blueprints (Tools/blueprint_logic/asteria_logic.py writes their graphs). Everything else it plays
    with is another level's and shared: BP_Weave (Kathodos), BP_Unison (Hesper), BP_Stilled and BP_SitWith (Morrow)."""
    made = []
    for name in NEW_BLUEPRINTS:
        if library.does_asset_exist(game.BLUEPRINTS + '/' + name):
            continue
        bp = cn.new_blueprint(name)
        if name == 'BP_AsteriaCurrent':
            gt.shape(bp, unreal.load_asset(cn.MESHES + '/SM_CN_Current'))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        game.save(bp)
        made.append(name)
    return {'made': made, 'shared': [name for name in ('BP_Weave', 'BP_Unison', 'BP_Stilled', 'BP_SitWith')
                                     if library.does_asset_exist(game.BLUEPRINTS + '/' + name)]}


def map_art():
    game.import_file(str(ROOT / 'Art/UI/T_UI_MapAsteria.png'), '/Game/UI')
    texture = unreal.load_asset('/Game/UI/T_UI_MapAsteria')
    if texture is None:
        raise RuntimeError('Art/UI/T_UI_MapAsteria.png did not import')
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
        return json.dumps(_module('physis_asteria_level').build_level(), default=str)
    if operation.startswith('level:'):
        return json.dumps(_module('physis_asteria_level').execute(operation.split(':', 1)[1]), default=str)
    if operation == 'save':
        _module('physis_asteria_level').save_level()
        return json.dumps({'saved': LEVEL})
    if operation == 'scenario':
        _module('physis_asteria_lore')
        return json.dumps(_module('physis_asteria_scenario').place(_module('physis_asteria_level').Ground()), default=str)
    if operation == 'portal':
        return json.dumps(_module('physis_asteria_scenario').portal(), default=str)
    raise ValueError('unknown asteria operation ' + operation)
