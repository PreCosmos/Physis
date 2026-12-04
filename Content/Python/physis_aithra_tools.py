"""Builds level 12, Aithra, the City Under the Storm (`aithra:` operations). Tools/aithra/README.md is the contract.

Run order: textures, materials, import, weave_materials, import:SM_AW_, audio, map_art, blueprints, level
(physis_aithra_level.py); then the Blueprint logic (Tools/blueprint_logic/aithra_logic.py); then scenario and portal
(physis_aithra_scenario.py). In the open editor the operations run through Saved/Aithra/run/live.sh.

Everything at Aithra is wet. Its own meshes (SM_KT_, SM_KN_, SM_KP_, SM_KE_) wear MI_AI_*, instances of the Grove's
masters on the Grove's scans graded dark and smooth (rain-dark dressed stone, black basalt, silver alloy, the Vigil's
enamel). Kathodos's meshes, which the city is built of, wear the same looks as twins of Arche's (TWINS; regrade()
swaps them on whatever is placed in L_Aithra). The ground is the Grove's layered ground shader with Aithra's layers:
dark heath earth, moss in patches, wet turf, trodden mud, gravel, the roads' flagstones and the Mirror Court's paving
(Aithra's own texture, T_AI_Flag), the charged seams glowing violet (drained by MPC_Grove Heal at the end) and basalt
on the slopes.
New masters: M_AI_Bolt (the Standing Bolt: an unlit additive column, a hard writhing core and a soft sheath),
M_AI_Charged (an Anchor's charge standing in the air: Hesper's tone master in violet), M_AI_Storm (the sky: a dome
drawn from the view direction, an overcast deck driven by the wind, lit from inside by lightning, which tears open
from the zenith when the Mantle opens) and M_AI_Rain (the rain: streaks on shells that follow Physis).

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
ART = ROOT / 'Art/Meshes/Aithra'
AITHRA = '/Game/Aithra'
MESHES = AITHRA + '/Meshes'
MATS = AITHRA + '/Materials'
AUDIO = AITHRA + '/Audio'
TEXTURES = AITHRA + '/Textures'
LEVEL = '/Game/Levels/L_Aithra'
FOLDER = 'Aithra'
CM = 100.0
library = unreal.EditorAssetLibrary
lib = unreal.MaterialEditingLibrary

STONE_REF = (.44, .45, .47)
BASALT_REF = (.085, .088, .10)
ALLOY_REF = (.56, .57, .59)
ENAMEL_REF = (.64, .65, .67)
RENDER_REF = (.42, .42, .41)
TIMBER_REF = (.20, .16, .12)
GLOW_STRENGTH = 24.0
BREAKUP = (('MacroScale', 3000.0), ('MacroVariation', .30))
WET = .45                         # every surface's roughness is scaled by this: it has rained for eleven years
SCAN_TINT = (.42, .44, .52)       # the Grove's brown rocks, darkened and cooled to the crags' wet basalt
BORROWED = ('SM_GS_Boulder', 'SM_GS_Stone')
CHARGE = (.55, .35, 1.0)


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


SLOT_MATERIAL = {'CN_Lacquer': 'MI_AI_Enamel', 'CN_Metal': 'MI_AI_Alloy', 'CN_Gold': 'MI_AI_Electrum', 'CN_White': 'MI_AI_Stone', 'CN_Black': 'MI_AI_Rock',
                 'CN_Blue': 'MI_AI_Tile', 'CN_Cloth': 'MI_AI_Leaf', 'CN_Bark': 'MI_AI_Timber', 'CN_Plaster': 'MI_AI_Render', 'CN_Red': 'MI_AI_Bronze',
                 'CN_Glow': 'MI_AI_Glow', 'CN_Glass': 'MI_AI_Crystal', 'CN_Water': 'MI_AI_Water', 'CN_Ground': 'MI_AI_Ground'}
OWN_LOOK = {'SM_KT_Spate': 'MI_AI_Torrent', 'SM_KN_Bolt': 'MI_AI_Bolt', 'SM_KT_Sky': 'MI_AI_Storm', 'SM_KT_Rain': 'MI_AI_Rain'}
# Arche's materials and their wet twins: regrade() swaps one for the other on whatever is placed in L_Aithra.
TWINS = {'MI_AR_Stone': 'MI_AI_Stone', 'MI_AR_Rock': 'MI_AI_Rock', 'MI_AR_Alloy': 'MI_AI_Alloy', 'MI_AR_Enamel': 'MI_AI_Enamel',
         'MI_AR_Electrum': 'MI_AI_Electrum', 'MI_AR_Tile': 'MI_AI_Tile', 'MI_AR_Cloth': 'MI_AI_Cloth', 'MI_AR_Lichen': 'MI_AI_Lichen',
         'MI_AR_Crystal': 'MI_AI_Crystal', 'MI_AR_Scan_Boulder': 'MI_AI_Scan_Boulder', 'MI_AR_Scan_Stone': 'MI_AI_Scan_Stone'}
_twins = {}

# The ground's nine layers (the Grove's M_GRGround's parameter names): (layer, texture set or Aithra's own, tile m,
# look (tint RGB, saturation)). The Grove's names stay; at Aithra Forest is the dark heath earth, Litter the moss in
# patches, Grass the wet turf, Asphalt the roads' flagstones, Moss the Mirror Court's paving.
GROUND = (('Forest', 'GMud', 3.2, (.40, .42, .38, .6)), ('Litter', 'GMoss', 3.0, (.30, .40, .26, .7)),
          ('Grass', 'GGrass', 2.6, (.26, .34, .20, .65)), ('Gravel', 'GGravel', 2.2, (.36, .37, .42, .5)),
          ('Dirt', 'GMud', 3.0, (.34, .32, .30, .6)), ('Asphalt', 'T_AI_Flag', 6.0, (.42, .44, .48, .5)),
          ('Moss', 'T_AI_Flag', 8.0, (.55, .57, .62, .5)), ('Blight', 'GBlight', 3.0, (.40, .38, .55, .6)), ('Rock', 'GRock', 7.0, (.30, .31, .37, .5)))


def ground_material():
    """MI_AI_Ground: the Grove's M_GRGround with Aithra's layers (GROUND) and its charged seams glowing violet."""
    textures, scalars, vectors = [], [], []
    rows = gt.sets()
    for key, set_name, tile, look in GROUND:
        if set_name.startswith('T_AI_'):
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
    scalars += [('RockMoss', .35), ('Water', -100000.0), ('BlightGlowStrength', 2.2), ('RockSlopeFrom', .62), ('RockSlopeTo', 1.0), ('Breakup', .9),
                ('MacroVariation', .26)]
    vectors += [('BlightGlow', CHARGE), ('RockMossColour', (.03, .05, .025))]
    return gt.instance('MI_AI_Ground', unreal.load_asset(gt.MATS + '/M_GRGround'), scalars, vectors, textures, folder=MATS)


def materials():
    made = [surface('MI_AI_Enamel', 'SPaint', ENAMEL_REF, paint=True, balance=.3).get_name(),
            surface('MI_AI_Alloy', 'SSteelPlates', ALLOY_REF, balance=.9, metal=True, rough_scale=.8).get_name(),
            surface('MI_AI_Stone', 'SConcreteOld', STONE_REF, balance=.9, tint=(.96, .98, 1.04)).get_name(),
            surface('MI_AI_Rock', 'SRock', BASALT_REF, balance=.95, tint=(.95, .97, 1.05), extra=BREAKUP).get_name(),
            surface('MI_AI_Leaf', 'SCanvas', (.10, .14, .08), paint=True, balance=.3, rough_scale=1.4).get_name(),
            surface('MI_AI_Cloth', 'SCanvas', (.30, .30, .36), paint=True, balance=.3, rough_scale=1.6).get_name(),
            surface('MI_AI_Timber', 'SWood', TIMBER_REF, paint=True, balance=.45).get_name(),
            surface('MI_AI_Render', 'SConcreteCracked', RENDER_REF, paint=True, balance=.4, tile=2.5).get_name(),
            plain('MI_AI_Electrum', .22, 1.0, (1.0, .86, .58)).get_name(), plain('MI_AI_Bronze', .35, 1.0, (.55, .8, .7)).get_name(),
            plain('MI_AI_Tile', .06, 0.0, (.32, .42, .70)).get_name(), plain('MI_AI_Lichen', .7, 0.0, (.45, .6, .45)).get_name()]
    gt.instance('MI_AI_Glow', unreal.load_asset(gt.MATS + '/M_GRGlow'), [('Strength', GLOW_STRENGTH)], folder=MATS)
    gt.instance('MI_AI_Crystal', unreal.load_asset(cn.MATS + '/M_CNGlass'), [('Opacity', .5), ('FresnelOpacity', .95), ('Roughness', .03)],
                [('Tint', (.62, .78, 1.0))], folder=MATS)
    water = unreal.load_asset(cn.MATS + '/M_CNWater')
    gt.instance('MI_AI_Water', water, [('Ripple', .30), ('RippleSpeed', 1.1), ('Clarity', 300.0), ('MaxOpacity', .80), ('TintDepth', 200.0),
                                       ('FoamStrength', 0.0), ('FoamWidth', 1.0), ('Roughness', .02)],
                [('WaterColour', (.035, .045, .055)), ('BodyColour', (.012, .016, .02)), ('FoamColour', (.7, .72, .75))], folder=MATS)
    gt.instance('MI_AI_Torrent', water, [('Ripple', .9), ('RippleSpeed', 3.2), ('Clarity', 120.0), ('MaxOpacity', .96), ('TintDepth', 80.0),
                                         ('FoamStrength', .6), ('FoamWidth', 3.0), ('Roughness', .12)],
                [('WaterColour', (.10, .11, .11)), ('BodyColour', (.05, .055, .05)), ('FoamColour', (.75, .76, .74))], folder=MATS)
    ground_material()
    borrowed = {}
    for stem in BORROWED:
        mesh = unreal.load_asset(gt.SCANS + '/' + stem)
        if mesh is None:
            continue
        mi = gt.instance('MI_AI_Scan_' + stem[6:], mesh.get_material(0), [('Moss', .5), ('DetailAmount', .45)], [('Tint', SCAN_TINT), ('DetailMean', (.2, .14, .1))],
                         folder=MATS)
        borrowed[stem] = mi.get_name()
    return {'instances': made + ['MI_AI_Glow', 'MI_AI_Crystal', 'MI_AI_Water', 'MI_AI_Torrent', 'MI_AI_Ground'], 'borrowed': borrowed,
            'shade': shade_materials(), 'relinked': relink()}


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

BOLT_CODE = NOISE + '''float3 n = normalize(N);
float3 v = normalize(V);
float facing = abs(dot(n, v));
float h = saturate(LP.z / Height);
// the core's place across the column wanders with height and time: a hard bright thread inside a soft sheath
float t = floor(Time * 14.0);
float wander = (nz.n(float2(LP.z * 0.004 + t * 3.1, t)) - 0.5) * 1.3 + (nz.n(float2(LP.z * 0.02 + t * 7.7, t + 9.0)) - 0.5) * 0.5;
float across = sqrt(saturate(1.0 - facing * facing)) * sign(dot(cross(n, v), float3(0.0, 0.0, 1.0)));
float core = exp(-pow((across - wander) / 0.09, 2.0));
float sheath = pow(facing, Falloff) * 0.18;
float ends = smoothstep(0.0, 0.03, h) * (1.0 - 0.3 * smoothstep(0.9, 1.0, h));
float flicker = 0.75 + 0.25 * nz.h(float2(t, 4.0));
return BoltColour.rgb * Intensity * (core * 3.0 + sheath) * ends * flicker;'''

STORM_CODE = NOISE + '''float3 d = normalize(-V);
float up = d.z;
float2 uv = d.xy / max(up + 0.18, 0.06);
float2 w = Wind.xy * T;
float base = nz.fbm(uv * 1.1 + w);
float fine = nz.fbm(uv * 3.7 + w * 2.3 + 40.0);
float cloud = base * 0.7 + fine * 0.3;
// the overcast: dark bellies, paler seams, lit from inside when lightning runs through it
float3 storm = lerp(CloudDark.rgb, CloudPale.rgb, smoothstep(0.32, 0.70, cloud));
storm *= 1.0 + F * FlashGain * (0.3 + 1.7 * smoothstep(0.42, 0.75, nz.fbm(uv * 0.5 + 11.0 + floor(T * 9.0))));
storm = lerp(Haze.rgb, storm, smoothstep(0.0, 0.22, up));
// the opening: the cloud tears from the zenith outward as S goes from 0 to 1, raggedly
float tear = smoothstep(0.0, 0.25, S * 1.9 - (1.0 - up) * 1.05 - (cloud - 0.5) * 1.1);
float3 sd = normalize(SunDir.xyz);
float m = saturate(dot(d, sd));
float3 clear = lerp(SkyLow.rgb, SkyHigh.rgb, saturate(up * 1.3)) + SunColour.rgb * (pow(m, 900.0) * 40.0 + pow(m, 14.0) * 0.5);
float edge = smoothstep(0.0, 0.5, tear) * (1.0 - smoothstep(0.5, 1.0, tear));
float3 lit = storm * (1.0 + S * 1.5) + SunColour.rgb * S * (0.5 * pow(m, 5.0) + 0.9 * edge);
float3 col = lerp(lit, clear, tear);
col = lerp(Haze.rgb * (1.0 + 2.0 * S), col, smoothstep(-0.05, 0.03, up));
return col;'''

RAIN_CODE = NOISE + '''float2 uv = UV;
uv.x += uv.y * Slant;
float column = floor(uv.x);
float r = nz.h(float2(column, 3.0));
float y = frac(uv.y * Rows * (0.6 + 0.8 * r) + T * Speed * (0.75 + 0.5 * r) + r * 7.0);
float fx = abs(frac(uv.x) - 0.5);
float line_ = smoothstep(Width, 0.0, fx);
float dash = smoothstep(0.0, 0.04, y) * smoothstep(Length, Length * 0.4, y);
float fade = smoothstep(0.0, 0.12, UV.y) * smoothstep(1.0, 0.8, UV.y);
return line_ * dash * fade * step(1.0 - Density, nz.h(float2(column, 9.0)));'''


def _cpd(m, name, index, x, y):
    from physis_center_tools import node
    return node(m, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=0.0, use_custom_primitive_data=True,
                primitive_data_index=index)


def bolt_master(force=True):
    """M_AI_Bolt: the Standing Bolt on SM_KN_Bolt: unlit, additive, two-sided: a hard thread that jumps about inside a
    soft sheath of light, fourteen times a second."""
    from physis_center_tools import node
    path = MATS + '/M_AI_Bolt'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_AI_Bolt', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_ADDITIVE, two_sided=True)
    bolt = gt.custom(m, BOLT_CODE, [('N', node(m, unreal.MaterialExpressionVertexNormalWS, -1200, -400)),
                                    ('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -300)),
                                    ('LP', node(m, unreal.MaterialExpressionLocalPosition, -1200, -200)),
                                    ('Time', node(m, unreal.MaterialExpressionTime, -1200, -100)),
                                    ('BoltColour', gt.vector(m, 'BoltColour', (.78, .84, 1.0), -1200, 0)),
                                    ('Intensity', gt.scalar(m, 'Intensity', 60.0, -1200, 80)),
                                    ('Falloff', gt.scalar(m, 'Falloff', 2.5, -1200, 160)),
                                    ('Height', gt.scalar(m, 'Height', 6600.0, -1200, 240))], -600, 0, gt.FLOAT3)
    lib.connect_material_property(bolt, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance('MI_AI_Bolt', m, [('Intensity', 60.0)], folder=MATS)
    return 'built'


def charged_master(force=True):
    """M_AI_Charged: an Anchor's charge standing in the air round it, or across a landing (BP_Unison wears it): Hesper's
    tone master (physis_hesper_tools.tone_master) in the Mantle's violet, thin in the middle, bright at its rims, slow
    bands rising through it (BP_Unison sets its strength, custom primitive data 0)."""
    import physis_hesper_tools as H
    keep = H.MATS
    H.MATS = MATS
    try:
        return H.tone_master('M_AI_Charged', CHARGE, base=.22, rim=.65, bands=.35, speed=.6, glow=3.5, force=force)
    finally:
        H.MATS = keep


def storm_master(force=True):
    """M_AI_Storm: the sky on SM_KT_Sky (unlit, a sky material), drawn from the view direction alone: the overcast deck
    moving with the wind. Custom primitive data 0 is the opening (0 the Mantle stands .. 1 open: the cloud tears from
    the zenith outward and a low sun shows; the director raises it), 1 is lightning (the director pulses it)."""
    from physis_center_tools import node
    path = MATS + '/M_AI_Storm'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_AI_Storm', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    for key in ('is_sky', 'b_is_sky'):
        try:
            m.set_editor_property(key, True)
            break
        except Exception:
            pass
    sky = gt.custom(m, STORM_CODE, [('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -400)), ('T', node(m, unreal.MaterialExpressionTime, -1200, -300)),
                                    ('S', _cpd(m, 'Open', 0, -1200, 600)), ('F', _cpd(m, 'Flash', 1, -1200, 680)),
                                    ('Wind', gt.vector(m, 'Wind', (.012, .03, 0.0), -1200, -200)),
                                    ('CloudDark', gt.vector(m, 'CloudDark', (.05, .055, .065), -1200, -120)),
                                    ('CloudPale', gt.vector(m, 'CloudPale', (.30, .32, .36), -1200, -40)),
                                    ('Haze', gt.vector(m, 'Haze', (.16, .17, .19), -1200, 40)),
                                    ('FlashGain', gt.scalar(m, 'FlashGain', 6.0, -1200, 120)),
                                    ('SunDir', gt.vector(m, 'SunDir', (-.5, -.75, .44), -1200, 200)),
                                    ('SunColour', gt.vector(m, 'SunColour', (1.0, .72, .42), -1200, 280)),
                                    ('SkyHigh', gt.vector(m, 'SkyHigh', (.10, .22, .50), -1200, 360)),
                                    ('SkyLow', gt.vector(m, 'SkyLow', (.55, .50, .42), -1200, 440))], -600, 0, gt.FLOAT3)
    lib.connect_material_property(sky, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    return 'built'


def rain_master(force=True):
    """M_AI_Rain: the rain on SM_KT_Rain's shells (unlit, translucent, two-sided): one streak to a column of the shell's
    uv, falling at its own speed, slanted by the wind."""
    from physis_center_tools import node
    path = MATS + '/M_AI_Rain'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_AI_Rain', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True)
    rain = gt.custom(m, RAIN_CODE, [('UV', node(m, unreal.MaterialExpressionTextureCoordinate, -1200, -300)), ('T', node(m, unreal.MaterialExpressionTime, -1200, -200)),
                                    ('Slant', gt.scalar(m, 'Slant', 1.2, -1200, -100)), ('Rows', gt.scalar(m, 'Rows', 2.0, -1200, -20)),
                                    ('Speed', gt.scalar(m, 'Speed', 2.6, -1200, 60)), ('Width', gt.scalar(m, 'Width', .028, -1200, 140)),
                                    ('Length', gt.scalar(m, 'Length', .22, -1200, 220)), ('Density', gt.scalar(m, 'Density', .75, -1200, 300))], -600, 0, gt.FLOAT1)
    amount = gt.scalar(m, 'Opacity', .24, -600, 200)
    mult = node(m, unreal.MaterialExpressionMultiply, -300, 100)
    lib.connect_material_expressions(rain, '', mult, 'A')
    lib.connect_material_expressions(amount, '', mult, 'B')
    lib.connect_material_property(mult, '', unreal.MaterialProperty.MP_OPACITY)
    lib.connect_material_property(gt.vector(m, 'RainColour', (.50, .54, .60), -600, -200), '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance('MI_AI_Rain', m, [], folder=MATS)
    return 'built'


def shade_materials():
    return {'M_AI_Bolt': bolt_master(), 'M_AI_Charged': charged_master(), 'M_AI_Storm': storm_master(), 'M_AI_Rain': rain_master()}


def weave_materials():
    """A _W copy of each look the woven meshes wear (SM_AW_WalkSpan, SM_AW_Keystone), on Arche's weave masters (the
    block motion as world position offset, two-sided)."""
    masters = {'M_GRSurface': '/Game/Arche/Materials/M_AR_SurfaceWeave', 'M_GRPlain': '/Game/Arche/Materials/M_AR_PlainWeave'}
    made, failed = [], []
    for look in ('MI_AI_Stone', 'MI_AI_Electrum', 'MI_AI_Tile'):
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

NO_COLLISION = ('SM_KT_CourtWater', 'SM_KT_Spate', 'SM_KT_Disc', 'SM_KT_Sky', 'SM_KT_Rain', 'SM_KN_Bolt', 'SM_KN_Tuft', 'SM_KN_Scrub', 'SM_KN_RodSpark',
                'SM_KN_Core', 'SM_KN_Gnomon', 'SM_KE_')
BOX_MESHES = ('SM_KN_Tine', 'SM_KN_Barricade', 'SM_KN_Vane', 'SM_KN_Rod', 'SM_KN_GnomonDoor', 'SM_KN_KeepDoor', 'SM_KP_')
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
        chain = TERRAIN_LODS if stem.startswith('SM_KT_Terrain') else None if stem.startswith(('SM_KT_', 'SM_AW_', 'SM_KN_Bolt', 'SM_KN_RodSpark')) else HARD_LODS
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
    for path in sorted((ROOT / 'Art/Textures/Aithra').glob('*.png')):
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
    for path in sorted((ROOT / 'Art/Audio/Aithra').glob('*.wav')):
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
    for path in sorted((ROOT / 'Art/Audio/Aithra/Voice').glob('*.wav')):
        game.import_file(str(path), AUDIO + '/Voice')
        voices += 1
    return {'sounds': sounds, 'voices': voices, 'looping': loops}


# ---------------------------------------------------------------- Blueprints

NEW_BLUEPRINTS = ('BP_AithraDirector', 'BP_AithraCurrent')


def blueprints():
    """Aithra's own Blueprints (Tools/blueprint_logic/aithra_logic.py writes their graphs). Everything else it plays with
    is another level's and shared."""
    made = []
    for name in NEW_BLUEPRINTS:
        if library.does_asset_exist(game.BLUEPRINTS + '/' + name):
            continue
        bp = cn.new_blueprint(name)
        if name == 'BP_AithraCurrent':
            gt.shape(bp, unreal.load_asset(cn.MESHES + '/SM_CN_Current'))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        game.save(bp)
        made.append(name)
    return {'made': made, 'shared': [name for name in ('BP_LinkNode', 'BP_SettleBarrier', 'BP_Trace', 'BP_Weave', 'BP_Unison', 'BP_AbilitySocket',
                                                       'BP_Stilled', 'BP_SitWith', 'BP_Requirement', 'BP_Switch', 'BP_Platform', 'BP_Hazard')
                                     if library.does_asset_exist(game.BLUEPRINTS + '/' + name)]}


def map_art():
    game.import_file(str(ROOT / 'Art/UI/T_UI_MapAithra.png'), '/Game/UI')
    texture = unreal.load_asset('/Game/UI/T_UI_MapAithra')
    if texture is None:
        raise RuntimeError('Art/UI/T_UI_MapAithra.png did not import')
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
    _module('physis_aithra_plan')        # the editor keeps modules loaded: every operation starts from the plan and text on disk
    _module('physis_aithra_lore')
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
        return json.dumps(_module('physis_aithra_level').build_level(), default=str)
    if operation.startswith('level:'):
        return json.dumps(_module('physis_aithra_level').execute(operation.split(':', 1)[1]), default=str)
    if operation == 'save':
        _module('physis_aithra_level').save_level()
        return json.dumps({'saved': LEVEL})
    if operation == 'scenario':
        return json.dumps(_module('physis_aithra_scenario').place(_module('physis_aithra_level').Ground()), default=str)
    if operation == 'portal':
        return json.dumps(_module('physis_aithra_scenario').portal(), default=str)
    raise ValueError('unknown aithra operation ' + operation)
