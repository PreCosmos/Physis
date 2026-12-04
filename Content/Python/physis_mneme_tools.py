"""Builds level 15, Mneme, the Moon of the Eleven (`mneme:` operations). Tools/mneme/README.md is the contract.

Run order: textures, materials, import, audio, map_art, blueprints, level (physis_mneme_level.py); then the Blueprint
logic (Tools/blueprint_logic/mneme_logic.py); then scenario and portal (physis_mneme_scenario.py). In the open editor
the operations run through Saved/Mneme/run/live.sh.

Mneme is an ice moon in the outer arm under a small far sun. Its own meshes (SM_XT_, SM_XN_, SM_XP_, SM_XE_, SM_XV_)
wear MI_MN_*: instances of the Grove's masters on the Grove's scans (scorched hull ceramic, charred metal, steel, the
Just's grey-green, survey orange) and of Mneme's own masters:
  M_MN_Ice        the level's main surface: clear blue ice with depth (cracks and trapped bubbles seen at four depths
                  along the eye's ray into it, deep blue face on and pale at a glancing angle, frost on upward faces)
  M_MN_Ground     the Grove's layered ground with Mneme's layers; vertex R ground is frost until custom primitive data 0
                  (`After`) is 1, then living turf; the Stay's seams (vertex A) glow rose and drain with MPC_Grove Heal
  M_MN_Charged    the Stay's light standing in the air (Hesper's tone master in rose white)
  M_MN_FrostFlower the frost flowers (two-sided, a little light in them)
  M_MN_Sky, M_MN_SkyAfter, M_MN_SkyEdge   the three skies, each on its own dome
  M_MN_Cosmos     a small universe in a sphere (colour: custom primitive data floats 0-2, a seed in float 3)
  M_MN_Cosmoform  a figure of light (colour: custom primitive data floats 0-2)
  M_MN_Void       plain unlit black (the disc under the Edge's floor that hides the moon)
  M_MN_EdgeFloor  the Edge's floor: near-black glass with faint rings

  slot            look
  CN_White        scorched hull ceramic   CN_Black  charred metal   CN_Glass  clear blue ice   CN_Blue  deep ice
  CN_Plaster      frost and packed snow   CN_Metal  bare steel      CN_Gold   bronze           CN_Lacquer grey-green
  CN_Red          survey orange           CN_Cloth  fabric          CN_Bark   weathered wood   CN_Glow  light
  CN_Water        the Mirror's sheet      CN_Ground the layered ground

Operations: textures, materials, leaves, shade_materials, weave_materials, import, import:PREFIX, relink, audio,
blueprints, map_art, level, level:PART, save, scenario, portal, exec:PATH.
"""
import json
import math
import pathlib
import re

import unreal

import physis_conclave_ground as cg
import physis_conclave_tools as cn
import physis_gameplay_tools as game
import physis_grove_tools as gt

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
ART = ROOT / 'Art/Meshes/Mneme'
MNEME = '/Game/Mneme'
MESHES = MNEME + '/Meshes'
MATS = MNEME + '/Materials'
AUDIO = MNEME + '/Audio'
TEXTURES = MNEME + '/Textures'
LEVEL = '/Game/Levels/L_Mneme'
FOLDER = 'Mneme'
CM = 100.0
library = unreal.EditorAssetLibrary
lib = unreal.MaterialEditingLibrary

HULL_REF = (.56, .55, .52)        # scorched off-white ceramic
CHAR_REF = (.045, .045, .05)
STEEL_REF = (.50, .51, .54)
LACQUER_REF = (.24, .30, .26)     # Home Command grey-green
ORANGE_REF = (.82, .30, .05)      # survey orange
TIMBER_REF = (.26, .22, .19)
CLOTH_REF = (.40, .40, .42)
GLOW_STRENGTH = 30.0
BREAKUP = (('MacroScale', 3000.0), ('MacroVariation', .30))
SCAN_TINT = (.72, .86, 1.05)      # the Grove's brown rocks as dirty ice
BORROWED = ('SM_GS_Boulder', 'SM_GS_Stone')
CHARGE = (1.0, .42, .55)          # the Stay: rose
AFTER_DATA = 0                    # custom primitive data index of `After` on the terrain tiles (0 frost .. 1 turf)
COSMOS_DATA = (0, 3)              # M_MN_Cosmos / M_MN_Cosmoform: colour in floats 0-2; M_MN_Cosmos a seed in float 3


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


SLOT_MATERIAL = {'CN_Lacquer': 'MI_MN_Lacquer', 'CN_Metal': 'MI_MN_Steel', 'CN_Gold': 'MI_MN_Bronze', 'CN_White': 'MI_MN_Hull', 'CN_Black': 'MI_MN_Char',
                 'CN_Blue': 'MI_MN_DeepIce', 'CN_Cloth': 'MI_MN_Cloth', 'CN_Bark': 'MI_MN_Timber', 'CN_Plaster': 'MI_MN_Frost', 'CN_Red': 'MI_MN_Orange',
                 'CN_Glow': 'MI_MN_Glow', 'CN_Glass': 'MI_MN_Ice', 'CN_Water': 'MI_MN_Sheet', 'CN_Ground': 'MI_MN_Ground'}
# Whole meshes in one look, whatever their slots say (by name prefix).
OWN_LOOK = (('SM_XV_Frost', 'MI_MN_FrostFlower'), ('SM_XN_Cosmos', 'MI_MN_Cosmos'), ('SM_XP_Cosmoform', 'MI_MN_Cosmoform'),
            ('SM_XN_EdgeFloor', 'MI_MN_EdgeFloor'), ('SM_XP_KairosLight', 'MI_MN_Lightform'))
TWINS = {}
_twins = {}


def own_look(stem):
    return next((look for prefix, look in OWN_LOOK if stem.startswith(prefix)), None)


def own_texture(words, kind):
    """The first of Mneme's own textures T_MN_<word>_<kind> that exists (the mesh fork names them), or None."""
    for word in words:
        path = '%s/T_MN_%s_%s' % (TEXTURES, word, kind)
        if library.does_asset_exist(path):
            return unreal.load_asset(path)
    return None


# The ground's nine layers (the Grove's M_GRGround's parameter names): (layer, Mneme's own texture words, the Grove
# set used without one, tile m, look (tint RGB, saturation)). At Mneme Forest is frost and packed snow (what is left
# where no weight is painted), Litter bare ice showing through it in patches, Grass (vertex R times After) the turf of
# years later, Dirt (vertex G) and Asphalt (uv u) the survey road's packed ice, Gravel (vertex B) rubble and scree,
# Moss (uv v) deck plating, Blight (1 - vertex A) the Stay's seams, Rock (by slope) blue ice.
GROUND = (('Forest', ('Frost', 'Snow'), 'GSand', 7.0, (1.0, 1.0, 1.0, 1.0)), ('Litter', ('Ice', 'IceClear'), 'GRock', 11.0, (1.0, 1.0, 1.0, 1.0)),
          ('Grass', (), 'GGrass', 2.6, (.50, .58, .40, .9)), ('Gravel', ('Scree', 'Rubble'), 'GGravel', 2.4, (1.15, 1.25, 1.4, .25)),
          ('Dirt', ('Frost', 'Road'), 'GDirt', 5.0, (.80, .82, .86, .9)), ('Asphalt', ('Frost', 'Road'), 'GAsphalt', 3.0, (.70, .72, .77, .9)),
          ('Moss', ('Deck', 'DeckPlate'), 'SDeckPlate', 3.0, (.62, .64, .68, .4)), ('Blight', (), 'GBlight', 3.0, (1.0, .7, .78, .3)),
          ('Rock', ('Ice', 'IceClear'), 'GRock', 14.0, (.66, .80, .98, 1.0)))
# The layers' roughness in the ground's code: (as the Grove's code writes it, as Mneme wants it).
GROUND_ROUGH = (('float rough = lerp(0.88, 0.86, wLitter);', 'float rough = lerp(0.82, 0.16, wLitter);'),
                ('rough = lerp(rough, 0.78, wRock);', 'rough = lerp(rough, 0.12, wRock);'),
                ('rough = lerp(rough, 0.70, t); g = lerp(g, gAsphalt, t);', 'rough = lerp(rough, 0.45, t); g = lerp(g, gAsphalt, t);'))


def ground_code():
    """The Grove's ground code with three changes: vertex R is turf only as far as After (custom primitive data 0) has
    risen; ice is glossy where the Grove's rock and litter were matt; sheer ice keeps a little of its own blue in shade."""
    code = gt.ground_code()
    done = []
    for old, new in (('float wGrass = VC.r,', 'float wGrass = VC.r * saturate(After),'),) + GROUND_ROUGH:
        if old in code:
            code = code.replace(old, new)
            done.append(old[:28])
    code = code.replace('Normal = normalize(lerp(top, rn, wRock));',
                        'Glow += IceDeep.rgb * wRock * IceGlow;\nNormal = normalize(lerp(top, rn, wRock));')
    return code, done


def ground_master(force=True):
    """M_MN_Ground and MI_MN_Ground: gt.material_ground()'s graph with Mneme's layers and code."""
    from physis_center_tools import node, param
    path = MATS + '/M_MN_Ground'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_MN_Ground', MATS, tangent_space_normal=False)
    table = gt.sets()
    vc = node(m, unreal.MaterialExpressionVertexColor, -2000, -600)
    inputs = [('VC', vc), ('VA', (vc, 'A')),
              ('UV', node(m, unreal.MaterialExpressionTextureCoordinate, -2000, -500, coordinate_index=0)),
              ('WP', node(m, unreal.MaterialExpressionWorldPosition, -2000, -400)),
              ('VN', node(m, unreal.MaterialExpressionVertexNormalWS, -2000, -300)),
              ('T', node(m, unreal.MaterialExpressionTime, -2000, -200)), ('Heal', gt.mpc_value(m, 'Heal', -2000, -100)),
              ('After', _cpd(m, 'After', AFTER_DATA, -2000, 0))]
    used = {}
    for i, (key, words, set_name, tile, look) in enumerate(GROUND):
        colour, normal = own_texture(words, 'D'), own_texture(words, 'N')
        mean = (.5, .52, .55)
        if colour is None or normal is None:
            colour, normal = gt.scan_texture(set_name, 'D'), gt.scan_texture(set_name, 'N')
            mean = tuple(table.get(set_name, {}).get('colour') or (.2, .15, .1))
            used[key] = set_name
        else:
            used[key] = colour.get_name()
        tc = gt.texture_object(m, key + 'Colour', colour, 'D', -3000, -1600 + i * 330)
        tn = gt.texture_object(m, key + 'Normal', normal, 'N', -3000, -1450 + i * 330)
        cg.shared_sampler(tc)
        cg.shared_sampler(tn)
        inputs += [('Tex' + key, tc), ('Tex%sN' % key, tn), ('Tile' + key, gt.scalar(m, key + 'Tile', tile * CM, -2600, -1600 + i * 330)),
                   ('Look' + key, (param(m, key + 'Look', tuple(look), -2600, -1500 + i * 330), 'RGBA')),
                   ('Mean' + key, gt.vector(m, key + 'Mean', mean, -2600, -1400 + i * 330))]
    names = {'Sharp': 'BlendSharpness', 'MacroVar': 'MacroVariation', 'NormalK': 'NormalStrength', 'RockK': 'RockNormalStrength',
             'GlowK': 'BlightGlowStrength', 'RockLo': 'RockSlopeFrom', 'RockHi': 'RockSlopeTo'}
    for i, (name, value) in enumerate((('Sharp', 2.0), ('RockLo', .70), ('RockHi', 1.05), ('MacroVar', .18), ('Water', -100000.0), ('WetDark', .5),
                                       ('WetRough', .3), ('NormalK', .8), ('RockK', .7), ('GlowK', 1.8), ('RockMoss', .30), ('Breakup', .35),
                                       ('IceGlow', 0.0))):
        inputs.append((name, gt.scalar(m, names.get(name, name), value, -2000, 100 + i * 80)))
    inputs.append(('BlightGlow', gt.vector(m, 'BlightGlow', CHARGE, -2000, 1250)))
    inputs.append(('RockMossColour', gt.vector(m, 'RockMossColour', (.80, .86, .94), -2000, 1350)))    # at Mneme the ledges' "moss" is rime
    inputs.append(('IceDeep', gt.vector(m, 'IceDeep', (.10, .38, .80), -2000, 1450)))
    code, patched = ground_code()
    ground = cg.custom_outputs(gt.custom(m, code, inputs, -1200, -300, gt.FLOAT4), [('Normal', gt.FLOAT3), ('Glow', gt.FLOAT3)])
    lib.connect_material_property(cn.mask(m, ground, 'rgb', -700, -350), '', unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(cn.mask(m, ground, 'a', -700, -230), '', unreal.MaterialProperty.MP_ROUGHNESS)
    lib.connect_material_property(ground, 'Normal', unreal.MaterialProperty.MP_NORMAL)
    lib.connect_material_property(ground, 'Glow', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.connect_material_property(gt.scalar(m, 'Specular', .5, -700, 0), '', unreal.MaterialProperty.MP_SPECULAR)
    gt.finish(m)
    gt.instance('MI_MN_Ground', m, [], folder=MATS)
    return {'layers': used, 'patched': patched}


def materials():
    made = [surface('MI_MN_Char', 'SGraphite', CHAR_REF, balance=.9, metal=True, rough_scale=1.2, extra=BREAKUP).get_name(),
            surface('MI_MN_Steel', 'SSteelPlates', STEEL_REF, balance=.9, metal=True, rough_scale=.85).get_name(),
            surface('MI_MN_Lacquer', 'SPaint', LACQUER_REF, paint=True, balance=.3).get_name(),
            surface('MI_MN_Cloth', 'SCanvas', CLOTH_REF, paint=True, balance=.3, rough_scale=1.6).get_name(),
            surface('MI_MN_Timber', 'SWood', TIMBER_REF, paint=True, balance=.45).get_name(),
            surface('MI_MN_Deck', 'SDeckPlate', (.30, .31, .33), balance=.9, metal=True).get_name(),
            plain('MI_MN_Bronze', .38, 1.0, (.80, .52, .26)).get_name()]
    cloth = unreal.load_asset(MATS + '/MI_MN_Cloth')
    try:
        overrides = cloth.get_editor_property('base_property_overrides')
        overrides.set_editor_property('override_two_sided', True)
        overrides.set_editor_property('two_sided', True)
        cloth.set_editor_property('base_property_overrides', overrides)
        lib.update_material_instance(cloth)
        game.save(cloth)
    except Exception as error:
        unreal.log_warning('MI_MN_Cloth not two-sided: %s' % error)
    gt.instance('MI_MN_Glow', unreal.load_asset(gt.MATS + '/M_GRGlow'), [('Strength', GLOW_STRENGTH)], folder=MATS)
    borrowed = {}
    for stem in BORROWED:
        mesh = unreal.load_asset(gt.SCANS + '/' + stem)
        if mesh is None:
            continue
        mi = gt.instance('MI_MN_Scan_' + stem[6:], mesh.get_material(0), [('Moss', 0.0), ('DetailAmount', .35)], [('Tint', SCAN_TINT), ('DetailMean', (.2, .14, .1))],
                         folder=MATS)
        borrowed[stem] = mi.get_name()
    shade = shade_materials()
    return {'instances': made + ['MI_MN_Glow'], 'borrowed': borrowed, 'shade': shade, 'relinked': relink()}


def leaf_looks(material):
    """Mneme has no second look for plants: the after-set wears the Grove's own leaves in daylight. Kept so that code
    written for Eschatia's tools finds the name; always None."""
    return None


def leaves():
    """Nothing to remove at Mneme (no _Live or _Pale copies are made)."""
    return []


def twin(material):
    return None


def regrade(actor):
    """The dressing pass asks every level for this; Mneme regrades nothing."""
    return 0


# ---------------------------------------------------------------- masters of Mneme's own

NOISE = '''struct NZ
{
    uint hu(uint x) { x ^= x >> 16; x *= 0x7feb352dU; x ^= x >> 15; x *= 0x846ca68bU; x ^= x >> 16; return x; }
    float h(float2 p) { int2 q = int2(floor(p * 16.0 + 0.5)); return float(hu(uint(q.x) * 0x9E3779B1U ^ hu(uint(q.y) + 0x85EBCA6BU)) >> 8) / 16777216.0; }
    float h3(float3 p) { int3 q = int3(floor(p * 16.0 + 0.5)); return float(hu(uint(q.x) * 0x9E3779B1U ^ hu(uint(q.y) * 0xC2B2AE35U ^ hu(uint(q.z) + 0x27D4EB2FU))) >> 8) / 16777216.0; }
    float n(float2 p)
    {
        float2 i = floor(p);
        float2 f = frac(p);
        f = f * f * (3.0 - 2.0 * f);
        return lerp(lerp(h(i), h(i + float2(1.0, 0.0)), f.x), lerp(h(i + float2(0.0, 1.0)), h(i + float2(1.0, 1.0)), f.x), f.y);
    }
    float n3(float3 p)
    {
        float3 i = floor(p);
        float3 f = frac(p);
        f = f * f * (3.0 - 2.0 * f);
        float a = lerp(lerp(h3(i), h3(i + float3(1, 0, 0)), f.x), lerp(h3(i + float3(0, 1, 0)), h3(i + float3(1, 1, 0)), f.x), f.y);
        float b = lerp(lerp(h3(i + float3(0, 0, 1)), h3(i + float3(1, 0, 1)), f.x), lerp(h3(i + float3(0, 1, 1)), h3(i + float3(1, 1, 1)), f.x), f.y);
        return lerp(a, b, f.z);
    }
    float fbm(float2 p)
    {
        float a = 0.5;
        float s = 0.0;
        for (int k = 0; k < 5; k++) { s += a * n(p); p = p * 2.03 + 17.0; a *= 0.5; }
        return s;
    }
    float fbm3(float3 p)
    {
        float a = 0.5;
        float s = 0.0;
        for (int k = 0; k < 5; k++) { s += a * n3(p); p = p * 2.03 + 17.0; a *= 0.5; }
        return s;
    }
    // one star to a cell of the direction: sharp, a real spread of magnitudes (most faint, a few bright), a colour
    float3 stars(float3 d, float scale, float keep, float seed)
    {
        float3 sp = d * scale;
        float3 cell = floor(sp);
        float3 f = frac(sp) - 0.5;
        float a = h3(cell + seed);
        float b = h3(cell + seed + 19.3);
        float c = h3(cell + seed + 41.7);
        float3 off = (float3(b, c, frac(a * 7.13)) - 0.5) * 0.5;
        float mag = 0.10 + 3.2 * pow(b, 9.0) + 0.5 * pow(c, 3.0);
        float s = step(1.0 - keep, a) * smoothstep(0.13, 0.0, length(f - off)) * mag;
        float3 tint = lerp(float3(1.0, 0.80, 0.62), float3(0.72, 0.84, 1.0), c);
        return s * lerp(float3(1.0, 1.0, 1.0), tint, 0.55);
    }
};
NZ nz;
'''

# M_MN_Ice. WP absolute world position (cm), N the surface normal (world), V toward the eye. Returns colour and
# roughness; Sub is the subsurface colour. The eye's ray is bent into the ice and the same crack and bubble fields
# are read at four depths along it, each fainter and bluer: parallax gives the cracks real depth without refraction.
ICE_CODE = NOISE + '''float3 n = normalize(N);
float3 v = normalize(V);
float nv = saturate(dot(n, v));
float3 into = normalize(-v - n * 0.45 * (1.0 - nv));            // bent toward the inward normal, as ice bends it
float3 p = WP / Scale;
float inner = 0.0;
float veil = 0.0;
for (int k = 1; k <= 4; k++)
{
    float dep = Depth * 0.25 * k;
    float3 q = (WP + into * dep) / Scale;
    float c1 = nz.n3(q * 0.9 + 11.0);
    float c2 = nz.n3(q * 2.7 + float3(5.0, 1.0, 9.0));
    float sheet = pow(saturate(1.0 - abs(c1 - 0.5) * 16.0), 2.0);                    // the great fracture planes
    float hair = pow(saturate(1.0 - abs(c2 - 0.5) * 22.0), 3.0) * step(0.45, c1);    // fine cracks, only in some of the ice
    float3 bq = q * BubbleScale;
    float3 bc = floor(bq);
    float3 bf = frac(bq) - 0.5;
    float bh = nz.h3(bc);
    float3 bo = (float3(nz.h3(bc + 3.1), nz.h3(bc + 7.7), nz.h3(bc + 12.9)) - 0.5) * 0.6;
    bf.z *= 0.45;                                                                    // bubbles are drawn out upward as the ice froze
    float bubble = step(0.80, bh) * smoothstep(0.16 + 0.10 * bh, 0.0, length(bf - bo));
    float fade = exp(-0.55 * k);
    inner += (sheet * Cracks + hair * Cracks * 0.6 + bubble * Bubbles) * fade;
    veil += nz.n3(q * 0.35 + 23.0) * fade;                                           // milky volumes
}
float cloud = smoothstep(0.55, 1.05, veil) * Milk;
float3 body = lerp(Deep.rgb, Shallow.rgb, saturate(0.35 + 0.65 * pow(1.0 - nv, 1.2)));
body = lerp(body, Shallow.rgb * 1.15, cloud);
float3 col = body + CrackColour.rgb * inner;
// frost: on faces that look up, in patches, and a rime everywhere at a glancing angle
float up = saturate((n.z - FrostFrom) / max(FrostTo - FrostFrom, 0.01));
float rime = smoothstep(0.22, 0.58, nz.fbm3(p * 0.55 + 3.1));
float fine = nz.n3(p * 9.0);
float fr = saturate(max(up * rime, Frost * (0.55 + 0.9 * rime)) + up * 0.25 * fine);
col = lerp(col, FrostColour.rgb * (0.90 + 0.10 * fine), fr);
float scratch = nz.n3(p * float3(14.0, 14.0, 3.0));
float rough = lerp(IceRough + 0.10 * scratch * scratch, FrostRough, fr);
Sub = lerp(Deep.rgb * 0.8 + Shallow.rgb * 0.15, FrostColour.rgb * 0.18, fr);
return float4(saturate(col), saturate(rough));'''

FROST_CODE = NOISE + '''float3 n = normalize(N);
float3 v = normalize(V);
float edge = pow(1.0 - abs(dot(n, v)), 2.0);
float spark = step(0.965, nz.h3(floor(WP / 1.6))) * pow(saturate(dot(reflect(-v, n), normalize(Sun.xyz))), 6.0);
Glow = Tint.rgb * (edge * Rim + spark * Sparkle);
return Colour.rgb * (0.85 + 0.15 * nz.n3(WP / 14.0));'''

SKY_COMMON = '''float3 d = normalize(-V);
float up = d.z;
float3 pole = normalize(Pole.xyz);
float3 core = normalize(CoreDir.xyz);
float3 e2 = cross(pole, core);
float3 g = float3(dot(d, core), dot(d, e2), dot(d, pole));   // the direction in the galaxy's own frame: no seam anywhere
float lat = g.z;                                            // sine of the galactic latitude
float cl = g.x / max(length(g.xy), 1e-4);                   // cosine of the longitude from the core
float lon = atan2(g.y, g.x);
float toward = saturate(cl * 0.5 + 0.5);
// the disc seen from inside its outer arm: a band, wider and far brighter toward the core, thin toward the anticentre;
// its mid-line wanders a little (the warp), so it is never a ruled stripe
float width = lerp(BandThin, BandWide, pow(toward, 1.5));
float warp = nz.fbm3(g * float3(2.2, 2.2, 6.0) + 3.0);
float latw = lat + (warp - 0.5) * width * 0.8;
float band = exp(-(latw * latw) / (width * width));
float halo = exp(-(lat * lat) / (width * width * 10.0));
float bulge = exp(-((lon * lon) / (CoreSize * CoreSize) + (lat * lat) / (CoreSize * CoreSize * 0.36)));
float along = 0.16 + 0.84 * pow(toward, 1.7);
// star clouds: smooth noise in the galaxy's frame, stretched along the band
float c1 = nz.fbm3(g * float3(5.0, 5.0, 20.0) + 4.0);
float c2 = nz.fbm3(g * float3(13.0, 13.0, 44.0) + 21.0);
float clouds = 0.35 + 1.5 * c1 * c1 + 0.5 * c2;
// dust: lanes along the mid-plane, branching, thicker toward the core; they redden what they do not hide
float l1 = nz.fbm3(g * float3(6.0, 6.0, 34.0) + 2.5 * warp + 9.0);
float l2 = nz.fbm3(g * float3(15.0, 15.0, 80.0) + 31.0);
float mid = exp(-(latw * latw) / (width * width * 0.14));
float dust = saturate(smoothstep(0.34, 0.68, l1) * mid * 1.1 + smoothstep(0.44, 0.76, l2) * mid * 0.6
                      + smoothstep(0.55, 0.75, l1 * 0.6 + l2 * 0.4) * exp(-(latw * latw) / (width * width * 0.6)) * 0.35);
float3 milky = lerp(BandColour.rgb, CoreColour.rgb, saturate(bulge * 1.3 + 0.18 * toward)) * (band * along * clouds + 0.05 * halo * along);
milky += CoreColour.rgb * bulge * CoreGain * (0.7 + 0.6 * c1);
milky = lerp(milky, milky * DustGlow.rgb * (1.0 - DustDark), dust);
// stars: three sizes of cell, crowded toward the plane, dimmed behind the dust
float crowd = 0.30 + 0.70 * band;
float3 st = nz.stars(d, StarScale, 0.10 * crowd + 0.03, 0.0) + nz.stars(d, StarScale * 2.3, 0.16 * crowd + 0.03, 31.0) * 0.55
          + nz.stars(d, StarScale * 4.6, 0.22 * crowd + 0.02, 53.0) * 0.30 + nz.stars(d, StarScale * 0.45, 0.05, 77.0) * 2.2;
st *= 1.0 - 0.8 * DustDark * dust;
'''

# M_MN_Sky: before. No air: the horizon is as black as the zenith and the sun is a small hard disc.
SKY_CODE = NOISE + SKY_COMMON + '''float3 col = milky * BandGain + st * StarGain;
float3 sun = normalize(SunDir.xyz);
float sa = acos(clamp(dot(d, sun), -1.0, 1.0));
col += SunColour.rgb * (smoothstep(SunSize, SunSize * 0.86, sa) * SunGain + exp(-sa / (SunSize * 2.5)) * SunGain * 0.02 + exp(-sa * 9.0) * 0.06);
// a little brighter everywhere once the Stay is undone (custom primitive data 0)
return col * (1.0 + 0.2 * S);'''

# M_MN_SkyAfter: years later the moon has air. A deep clear day sky, the same sun, the galaxy faint by day, high cirrus.
SKY_AFTER_CODE = NOISE + SKY_COMMON + '''float h = saturate(up);
float3 sun = normalize(SunDir.xyz);
float cs = dot(d, sun);
float sa = acos(clamp(cs, -1.0, 1.0));
float3 col = lerp(Horizon.rgb, Zenith.rgb, pow(h, 0.42));
col = lerp(col, HorizonSun.rgb, exp(-h * 7.0) * pow(saturate(cs * 0.5 + 0.5), 3.0) * 0.7);
col += SunColour.rgb * (pow(saturate(cs), 24.0) * 0.20 + pow(saturate(cs), 220.0) * 0.9);
col += SunColour.rgb * smoothstep(SunSize, SunSize * 0.86, sa) * SunGain;
// the galaxy and the brightest stars still show through thin air, high up and away from the sun
float thin = smoothstep(0.12, 0.75, h) * (1.0 - 0.8 * pow(saturate(cs * 0.5 + 0.5), 2.0));
col += (milky * BandGain + nz.stars(d, StarScale * 0.45, 0.05, 77.0) * StarGain) * DayStars * thin;
// thin high cloud: long streaks down the wind, coarse
float2 w = normalize(Wind.xy);
float2 pl = d.xy / max(up + 0.12, 0.05);
float2 cp = float2(dot(pl, w), dot(pl, float2(-w.y, w.x))) + T * float2(0.004, 0.0);
float cirrus = smoothstep(0.50, 0.85, nz.fbm(float2(cp.x * 0.55, cp.y * 2.4) + 2.0)) * smoothstep(0.02, 0.30, h) * Cirrus;
col = lerp(col, CloudColour.rgb * (0.75 + 0.5 * pow(saturate(cs * 0.5 + 0.5), 4.0)), cirrus);
return lerp(Horizon.rgb * 0.5, col, smoothstep(-0.20, 0.0, up));'''

# M_MN_SkyEdge: the edge of the universe. Behind her (south, -x) the last stars; they thin to nothing toward the north,
# where there is only black and, very far, the faint glows of other universes: where the Cosmoforms came from.
SKY_EDGE_CODE = NOISE + '''float3 d = normalize(-V);
float north = d.x;
float thin = smoothstep(0.15, -0.75, north);
float3 st = (nz.stars(d, StarScale, 0.09 * thin, 0.0) + nz.stars(d, StarScale * 2.3, 0.12 * thin, 31.0) * 0.5) * thin;
// the universe she is leaving: one soft glow low behind her
float3 home = normalize(float3(-1.0, 0.0, -0.10));
float ha = acos(clamp(dot(d, home), -1.0, 1.0));
float3 col = st * StarGain + HomeColour.rgb * exp(-ha * ha / 0.20) * HomeGain * (0.8 + 0.4 * nz.fbm(d.yz * 3.0));
// other universes: a handful of far lights in the north, each its own colour, breathing very slowly
for (int k = 0; k < 7; k++)
{
    float a = nz.h(float2(k, 1.7));
    float b = nz.h(float2(k, 5.3));
    float c = nz.h(float2(k, 9.1));
    float3 at = normalize(float3(0.55 + 0.45 * a, (b - 0.5) * 1.9, (c - 0.35) * 1.1));
    float ang = acos(clamp(dot(d, at), -1.0, 1.0));
    float size = 0.020 + 0.045 * c;
    float3 hue = lerp(lerp(OtherA.rgb, OtherB.rgb, a), OtherC.rgb, b * b);
    float breathe = 0.75 + 0.25 * sin(T * (0.05 + 0.07 * a) + b * 20.0);
    col += hue * (exp(-ang * ang / (size * size)) + 0.10 * exp(-ang / (size * 5.0))) * OtherGain * breathe;
}
return col * (1.0 + 0.5 * S);'''

# M_MN_Cosmos, on SM_XN_Cosmos (nested shells, about 1 m): a small spiral galaxy drawn in the sphere's own space on the
# plane through its middle, seen through every shell, with a core and dust; additive. Local position LP (cm), local
# view LV (toward the eye, object space). Seed (custom primitive data 3) makes each one its own: the disc's tilt, how
# tightly its arms wind, which way and how fast it turns. Grow is a plain parameter (the director scales the actor).
COSMOS_CODE = NOISE + '''float3 v = normalize(LV);
float3 p = LP / max(Radius, 1.0);
float sa = nz.h(float2(Seed, 1.3)), sb = nz.h(float2(Seed, 4.7)), sc = nz.h(float2(Seed, 8.9));
float3 ax = normalize(float3(0.15 + 0.45 * sa, (sb - 0.5) * 0.7, 1.0));   // tipped, each its own way, never edge on to the path
float t = -dot(p, ax) / (abs(dot(v, ax)) < 0.05 ? 0.05 : -dot(v, ax));
float3 hit = p - v * t;
float3 e1 = normalize(cross(ax, float3(1.0, 0.0, 0.0)));
float3 e2 = cross(ax, e1);
float2 q = float2(dot(hit, e1), dot(hit, e2));
float r = length(q);
float ang = atan2(q.y, q.x) + T * Spin * (sc > 0.5 ? 1.0 : -1.0) * (0.6 + 0.8 * sa);
float arm = 0.5 + 0.5 * cos((sb > 0.6 ? 3.0 : 2.0) * (ang - log(max(r, 0.02)) * Wind * (0.7 + 0.7 * sc)));
float disc = exp(-r * 2.6) * (0.22 + 0.78 * pow(arm, 2.0)) * smoothstep(0.96, 0.40, r);
float knots = 0.55 + 0.9 * nz.n(q * 14.0 + 3.0 + Seed * 5.0);
float coreg = exp(-r * r * 46.0);
float dust = smoothstep(0.42, 0.72, nz.fbm(q * 6.0 + ang * 0.2)) * (1.0 - coreg);
// its stars: sharp points along the arms, a few elsewhere
float2 sq = q * 46.0;
float2 sc2 = floor(sq);
float sh = nz.h(sc2 + Seed);
float star = step(0.90 - 0.25 * arm, sh) * smoothstep(0.22, 0.0, length(frac(sq) - 0.5 - (float2(nz.h(sc2 + 3.3), nz.h(sc2 + 8.1)) - 0.5) * 0.5)) * exp(-r * 2.0);
float g = saturate(Grow);
float open = smoothstep(0.0, 0.9, g);
// only the outermost shell draws it (each nested shell drew the same picture again inside its own outline: a hard oval,
// a core burnt white), and only its near face
float outer = step(0.93, length(LP) / max(Radius, 1.0)) * step(0.0, dot(normalize(LN), v));
float3 warm = lerp(Colour.rgb, float3(1.0, 0.93, 0.80), 0.65);
float3 col = Colour.rgb * disc * knots * (1.0 - 0.7 * dust) * open * smoothstep(1.0 - open, 1.0 - open + 0.4, 1.0 - r + 0.4);
col += warm * coreg * (0.25 + 0.75 * g);
col += lerp(Colour.rgb, float3(1.0, 1.0, 1.0), 0.6) * star * 1.6 * open;
col *= outer;
col += Colour.rgb * pow(1.0 - abs(dot(normalize(LN), v)), 5.0) * 0.006 * g * step(0.93, length(LP) / max(Radius, 1.0));
return col * Gain;'''

# M_MN_Cosmoform: a figure of light. Unlit, additive, two-sided: bright where the eye grazes it, slow bands of inner
# light rising through it and a coarse shimmer; colour from custom primitive data floats 0-2.
COSMOFORM_CODE = NOISE + '''float3 n = normalize(N);
float3 v = normalize(V);
float f = pow(1.0 - abs(dot(n, v)), Exp);
float h = WP.z / Height;
float bands = 0.5 + 0.5 * sin(h * 6.2831 * Bands - T * Speed + 3.0 * nz.n3(WP / 2600.0 + T * 0.02));
float inner = nz.fbm3(WP / 1900.0 + float3(0.0, 0.0, -T * 0.03));
float body = Base + f * Rim + pow(bands, 3.0) * Flow * (0.35 + 0.65 * inner);
return Colour.rgb * body * Gain;'''

EDGE_FLOOR_CODE = '''float r = length(LP.xy);
float ring = pow(saturate(1.0 - abs(frac(r / RingEvery) - 0.5) * 2.0 / RingWidth), 2.0);
float fade = smoothstep(Radius, Radius * 0.25, r);
Glow = RingColour.rgb * ring * (0.25 + 0.75 * fade) * RingGain;
return lerp(0.03, 0.10, ring * 0.5);'''


def _cpd(m, name, index, x, y, default=0.0):
    from physis_center_tools import node
    return node(m, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=default, use_custom_primitive_data=True,
                primitive_data_index=index)


def _cpd_rgb(m, x, y, default):
    """Colour from custom primitive data floats 0, 1, 2 (three scalar parameters appended: the scenario sets each float
    with set_default_custom_primitive_data_float)."""
    from physis_center_tools import node
    r = _cpd(m, 'ColourR', COSMOS_DATA[0], x, y, default[0])
    g = _cpd(m, 'ColourG', COSMOS_DATA[0] + 1, x, y + 70, default[1])
    b = _cpd(m, 'ColourB', COSMOS_DATA[0] + 2, x, y + 140, default[2])
    rg = node(m, unreal.MaterialExpressionAppendVector, x + 200, y)
    lib.connect_material_expressions(r, '', rg, 'A')
    lib.connect_material_expressions(g, '', rg, 'B')
    rgb = node(m, unreal.MaterialExpressionAppendVector, x + 400, y)
    lib.connect_material_expressions(rg, '', rgb, 'A')
    lib.connect_material_expressions(b, '', rgb, 'B')
    return rgb


def _tone(name, colour, **look):
    import physis_hesper_tools as H
    keep = H.MATS
    H.MATS = MATS
    try:
        return H.tone_master(name, colour, **look)
    finally:
        H.MATS = keep


def _params(m, start=-700):
    y = [start]

    def vec(name, value):
        y[0] += 70
        return (name, gt.vector(m, name, value, -1200, y[0]))

    def num(name, value):
        y[0] += 70
        return (name, gt.scalar(m, name, value, -1200, y[0]))
    return vec, num


def _sky_flag(m):
    for key in ('is_sky', 'b_is_sky'):
        try:
            m.set_editor_property(key, True)
            return
        except Exception:
            pass


def galaxy():
    """(pole, core): the galactic plane's normal and the core's direction in it, from the plan. The band is the great
    circle that stands highest at GALAXY_BEARING / GALAXY_ELEVATION and runs level there; the plan's core direction is
    brought onto that circle."""
    import physis_mneme_plan as plan
    top = plan.sky_dir(plan.GALAXY_ELEVATION, plan.GALAXY_BEARING)
    b = math.radians(plan.GALAXY_BEARING + 90.0)
    level = (math.cos(b), math.sin(b), 0.0)
    pole = (top[1] * level[2] - top[2] * level[1], top[2] * level[0] - top[0] * level[2], top[0] * level[1] - top[1] * level[0])
    core = plan.sky_dir(plan.CORE_ELEVATION, plan.CORE_BEARING)
    k = sum(c * p for c, p in zip(core, pole))
    core = tuple(c - k * p for c, p in zip(core, pole))
    length = math.sqrt(sum(c * c for c in core))
    return pole, tuple(c / length for c in core)


def charged_master(force=True):
    # M_MN_Charged: the Stay's light standing in the air (BP_Unison's shells wear it): Hesper's tone master in rose white.
    return _tone('M_MN_Charged', CHARGE, base=.20, rim=.7, bands=.35, speed=.35, glow=3.0, force=force)


def ice_master(force=True):
    from physis_center_tools import node
    path = MATS + '/M_MN_Ice'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_MN_Ice', MATS, shading_model=unreal.MaterialShadingModel.MSM_SUBSURFACE)
    vec, num = _params(m)
    inputs = [('WP', node(m, unreal.MaterialExpressionWorldPosition, -1200, -1000)), ('N', node(m, unreal.MaterialExpressionVertexNormalWS, -1200, -900)),
              ('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -800)),
              vec('Deep', (.030, .075, .125)), vec('Shallow', (.34, .44, .52)), vec('CrackColour', (.30, .37, .43)), vec('FrostColour', (.70, .73, .77)),
              num('Scale', 120.0), num('Depth', 60.0), num('Cracks', .55), num('Bubbles', .50), num('BubbleScale', 5.0), num('Milk', .5),
              num('Frost', .16), num('FrostFrom', .30), num('FrostTo', .85), num('IceRough', .14), num('FrostRough', .80)]
    ice = cg.custom_outputs(gt.custom(m, ICE_CODE, inputs, -600, 0, gt.FLOAT4), [('Sub', gt.FLOAT3)])
    lib.connect_material_property(cn.mask(m, ice, 'rgb', -300, -100), '', unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(cn.mask(m, ice, 'a', -300, 0), '', unreal.MaterialProperty.MP_ROUGHNESS)
    lib.connect_material_property(ice, 'Sub', unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    lib.connect_material_property(gt.scalar(m, 'Opacity', .80, -300, 120), '', unreal.MaterialProperty.MP_OPACITY)
    lib.connect_material_property(gt.scalar(m, 'Specular', .65, -300, 200), '', unreal.MaterialProperty.MP_SPECULAR)
    gt.finish(m)
    gt.instance('MI_MN_Ice', m, [], folder=MATS)
    gt.instance('MI_MN_DeepIce', m, [('Depth', 110.0), ('Milk', .25), ('Cracks', .40), ('Frost', .12), ('FrostFrom', .60), ('FrostTo', 1.1), ('Opacity', .55), ('IceRough', .08)],
                [('Deep', (.012, .045, .10)), ('Shallow', (.24, .40, .56)), ('CrackColour', (.30, .44, .58))], folder=MATS)
    gt.instance('MI_MN_Frost', m, [('Frost', 1.0), ('FrostRough', .85), ('Opacity', .85)], [('FrostColour', (.84, .88, .93))], folder=MATS)
    # the Mirror's sheet: flat, so no frost by its slope; a long way into it, few bubbles, the great cracks plain
    gt.instance('MI_MN_Sheet', m, [('Depth', 160.0), ('Milk', .2), ('Cracks', .8), ('Bubbles', .25), ('FrostFrom', 2.0), ('FrostTo', 3.0), ('Frost', .04),
                                    ('IceRough', .05), ('Scale', 220.0), ('Opacity', .5)],
                [('Deep', (.012, .045, .085)), ('Shallow', (.30, .44, .56))], folder=MATS)
    return 'built'


# M_MN_Hull (look pass 2026-11-26): the research ships' ceramic skin. T_MN_Hull laid by world position on three axes
# (its panel lines and chips, with most of its own soot taken out: that tiled), panel-to-panel tone from smooth noise,
# soot and burn from low-frequency world noise that never repeats (streaked down the hull), frost on what faces up and
# on the lee side. WP cm, N world normal. Returns colour and roughness; Normal is world space.
HULL_CODE = NOISE + '''float3 n = normalize(N);
float3 w = pow(abs(n), 4.0);
w /= (w.x + w.y + w.z);
float2 ux = WP.yz / Tile, uy = WP.xz / Tile, uz = WP.xy / Tile;
float4 c = Texture2DSample(TexD, TexDSampler, ux) * w.x + Texture2DSample(TexD, TexDSampler, uy) * w.y + Texture2DSample(TexD, TexDSampler, uz) * w.z;
float3 rel = lerp(float3(1.0, 1.0, 1.0), c.rgb / max(Mean.rgb, 0.05), Detail);
float tone = 0.86 + 0.24 * nz.n3(WP / (Tile * 0.33) + 5.0);
float3 col = Paint.rgb * rel * tone;
float s1 = nz.fbm3(WP / 900.0 + 7.0);
float s2 = nz.fbm3(WP * float3(1.0, 1.0, 0.22) / 240.0 + 3.0);
float soot = smoothstep(SootFrom, SootTo, s1) * (0.45 + 0.55 * s2);
float burn = smoothstep(0.60, 0.78, nz.fbm3(WP / 2300.0 + 31.0));
float dark = saturate(soot * SootAmount + burn * 0.9 * SootAmount);
col = lerp(col, Soot.rgb * (0.7 + 0.6 * s2), dark);
float rough = lerp(Rough + 0.15 * (1.0 - c.a), 0.92, dark);
float up = saturate((n.z - 0.20) / 0.6);
float lee = saturate(dot(n.xy, normalize(Lee.xy))) * 0.45;
float patch = smoothstep(0.30, 0.62, nz.fbm3(WP / 320.0 + 11.0));
float fr = saturate((up + lee) * patch * FrostAmount + up * up * 0.6 * FrostAmount);
col = lerp(col, FrostColour.rgb * (0.92 + 0.08 * nz.n3(WP / 9.0)), fr);
rough = lerp(rough, 0.82, fr);
float2 ax = (Texture2DSample(TexN, TexNSampler, ux).rg * 2.0 - 1.0) * K;
float2 ay = (Texture2DSample(TexN, TexNSampler, uy).rg * 2.0 - 1.0) * K;
float2 az = (Texture2DSample(TexN, TexNSampler, uz).rg * 2.0 - 1.0) * K;
Normal = normalize(n + (float3(0.0, ax.x, ax.y) * w.x + float3(ay.x, 0.0, ay.y) * w.y + float3(az.x, az.y, 0.0) * w.z) * (1.0 - fr));
return float4(saturate(col), saturate(rough));'''


def hull_master(force=True):
    from physis_center_tools import node
    import physis_mneme_plan as plan
    path = MATS + '/M_MN_Hull'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    colour, normal = own_texture(('Hull',), 'D'), own_texture(('Hull',), 'N')
    if colour is None or normal is None:
        return 'FAILED: T_MN_Hull_D/_N missing (run mneme:textures)'
    m = gt.master('M_MN_Hull', MATS, tangent_space_normal=False)
    vec, num = _params(m)
    b = math.radians(plan.SUN_BEARING + 180.0)       # the lee: the side turned from the sun keeps its frost
    inputs = [('WP', node(m, unreal.MaterialExpressionWorldPosition, -1200, -1000)), ('N', node(m, unreal.MaterialExpressionVertexNormalWS, -1200, -900)),
              ('TexD', gt.texture_object(m, 'HullColour', colour, 'D', -1600, -800)), ('TexN', gt.texture_object(m, 'HullNormal', normal, 'N', -1600, -650)),
              vec('Paint', HULL_REF), vec('Mean', (.60, .60, .59)), vec('Soot', (.035, .034, .036)), vec('FrostColour', (.78, .81, .85)),
              vec('Lee', (math.cos(b), math.sin(b), 0.0, 0.0)), num('Tile', 360.0), num('Detail', .6), num('SootFrom', .34), num('SootTo', .60),
              num('SootAmount', .92), num('FrostAmount', .42), num('Rough', .42), num('K', .8)]
    out = cg.custom_outputs(gt.custom(m, HULL_CODE, inputs, -600, 0, gt.FLOAT4), [('Normal', gt.FLOAT3)])
    lib.connect_material_property(cn.mask(m, out, 'rgb', -300, -100), '', unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(cn.mask(m, out, 'a', -300, 0), '', unreal.MaterialProperty.MP_ROUGHNESS)
    lib.connect_material_property(out, 'Normal', unreal.MaterialProperty.MP_NORMAL)
    lib.connect_material_property(gt.scalar(m, 'Specular', .5, -300, 200), '', unreal.MaterialProperty.MP_SPECULAR)
    gt.finish(m)
    gt.instance('MI_MN_Hull', m, [], folder=MATS)
    gt.instance('MI_MN_Orange', m, [('SootAmount', .7), ('Detail', .45)], [('Paint', ORANGE_REF)], folder=MATS)
    return 'built'


def frost_master(force=True):
    # M_MN_FrostFlower: the plain's ground cover (SM_XV_Frost*): ice feathers, two-sided, pale, a little of the sky's
    # light in their edges and a glint toward the sun. They take no part in the epilogue (their actors are hidden).
    from physis_center_tools import node
    import physis_mneme_plan as plan
    path = MATS + '/M_MN_FrostFlower'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_MN_FrostFlower', MATS, two_sided=True, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)   # light passes through the feathers
    vec, num = _params(m)
    inputs = [('WP', node(m, unreal.MaterialExpressionWorldPosition, -1200, -1000)), ('N', node(m, unreal.MaterialExpressionVertexNormalWS, -1200, -900)),
              ('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -800)),
              vec('Colour', (.74, .77, .82)), vec('Tint', (.55, .75, 1.0)), vec('Sun', plan.sky_dir(plan.SUN_ELEVATION, plan.SUN_BEARING) + (0.0,)),
              num('Rim', .05), num('Sparkle', 1.2)]
    frost = cg.custom_outputs(gt.custom(m, FROST_CODE, inputs, -600, 0, gt.FLOAT3), [('Glow', gt.FLOAT3)])
    lib.connect_material_property(frost, '', unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(frost, 'Glow', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.connect_material_property(gt.vector(m, 'Through', (.55, .60, .68), -300, 260), '', unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    lib.connect_material_property(gt.scalar(m, 'Roughness', .35, -300, 100), '', unreal.MaterialProperty.MP_ROUGHNESS)
    lib.connect_material_property(gt.scalar(m, 'Specular', .6, -300, 180), '', unreal.MaterialProperty.MP_SPECULAR)
    gt.finish(m)
    gt.instance('MI_MN_FrostFlower', m, [], folder=MATS)
    return 'built'


def _sky(name, code, extra, instance, flag=True):
    from physis_center_tools import node
    import physis_mneme_plan as plan
    m = gt.master(name, MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    if flag:      # the Edge's dome is not flagged: two sky-flagged domes are not sorted by depth, and the day sky showed through it
        _sky_flag(m)
    pole, core = galaxy()
    vec, num = _params(m)
    inputs = [('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -900)), ('T', node(m, unreal.MaterialExpressionTime, -1200, -800)),
              ('S', _cpd(m, 'Open', 0, -1200, -700))]
    for kind, key, value in extra:
        if key == 'Pole':
            value = pole + (0.0,)
        elif key == 'CoreDir':
            value = core + (0.0,)
        elif key == 'SunDir':
            value = plan.sky_dir(plan.SUN_ELEVATION, plan.SUN_BEARING) + (0.0,)
        elif key == 'Wind':
            b = math.radians(plan.WIND_BEARING)
            value = (math.cos(b), math.sin(b), 0.0, 0.0)
        inputs.append(vec(key, value) if kind == 'v' else num(key, value))
    sky = gt.custom(m, code, inputs, -600, 0, gt.FLOAT3)
    lib.connect_material_property(sky, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance(instance, m, [], folder=MATS)
    return 'built'


# The galaxy's parameters, shared by the before and after skies. Emissive values are for the level's held exposure
# (physis_mneme_level.EXPOSURE): the band reads plainly and the sunlit ice does not wash it out of the picture.
GALAXY = (('v', 'Pole', None), ('v', 'CoreDir', None), ('v', 'BandColour', (.62, .70, .90)), ('v', 'CoreColour', (1.0, .84, .62)),
          ('v', 'DustGlow', (1.0, .62, .40)), ('n', 'BandThin', .06), ('n', 'BandWide', .17), ('n', 'CoreSize', .22), ('n', 'CoreGain', .55),
          ('n', 'DustDark', .80), ('n', 'StarScale', 90.0))


def sky_master(force=True):
    # M_MN_Sky: before. Drawn from the view direction alone.
    if library.does_asset_exist(MATS + '/M_MN_Sky') and not force:
        return 'kept'
    return _sky('M_MN_Sky', SKY_CODE, GALAXY + (('v', 'SunDir', None), ('v', 'SunColour', (1.0, .97, .93)), ('n', 'BandGain', 1.0), ('n', 'StarGain', 3.6),
                                                 ('n', 'SunSize', .0085), ('n', 'SunGain', 900.0)), 'MI_MN_Sky')


def sky_after_master(force=True):
    if library.does_asset_exist(MATS + '/M_MN_SkyAfter') and not force:
        return 'kept'
    return _sky('M_MN_SkyAfter', SKY_AFTER_CODE, GALAXY + (
        ('v', 'SunDir', None), ('v', 'SunColour', (1.0, .95, .86)), ('v', 'Wind', None), ('v', 'Zenith', (.050, .135, .33)), ('v', 'Horizon', (.33, .43, .54)),
        ('v', 'HorizonSun', (.68, .58, .46)), ('v', 'CloudColour', (.66, .65, .63)), ('n', 'BandGain', .55), ('n', 'StarGain', 2.2),
        ('n', 'DayStars', .16), ('n', 'SunSize', .0085), ('n', 'SunGain', 900.0), ('n', 'Cirrus', .55)), 'MI_MN_SkyAfter')


def sky_edge_master(force=True):
    if library.does_asset_exist(MATS + '/M_MN_SkyEdge') and not force:
        return 'kept'
    return _sky('M_MN_SkyEdge', SKY_EDGE_CODE, (('v', 'HomeColour', (.45, .55, .85)), ('v', 'OtherA', (1.0, .72, .45)), ('v', 'OtherB', (.50, .85, 1.0)),
                                                ('v', 'OtherC', (.90, .55, 1.0)), ('n', 'StarScale', 90.0), ('n', 'StarGain', 1.8), ('n', 'HomeGain', .22),
                                                ('n', 'OtherGain', .35)), 'MI_MN_SkyEdge', flag=False)


def cosmos_master(force=True):
    from physis_center_tools import node
    path = MATS + '/M_MN_Cosmos'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_MN_Cosmos', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_ADDITIVE, two_sided=True)
    to_local = node(m, unreal.MaterialExpressionTransformPosition, -1500, -1000, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,
                    transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    lib.connect_material_expressions(node(m, unreal.MaterialExpressionWorldPosition, -1800, -1000), '', to_local, '')
    view_local = node(m, unreal.MaterialExpressionTransform, -1500, -900, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
                      transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    lib.connect_material_expressions(node(m, unreal.MaterialExpressionCameraVectorWS, -1800, -900), '', view_local, '')
    normal_local = node(m, unreal.MaterialExpressionTransform, -1500, -800, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
                        transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    lib.connect_material_expressions(node(m, unreal.MaterialExpressionVertexNormalWS, -1800, -800), '', normal_local, '')
    vec, num = _params(m)
    inputs = [('LP', to_local), ('LV', view_local), ('LN', normal_local), ('T', node(m, unreal.MaterialExpressionTime, -1200, -700)),
              ('Colour', _cpd_rgb(m, -1900, -600, (.55, .75, 1.0))), ('Seed', _cpd(m, 'Seed', COSMOS_DATA[1], -1200, -500, 0.0)),
              num('Grow', 1.0), num('Radius', 100.0), num('Spin', .12), num('Wind', 2.6), num('Gain', 5.0)]
    lib.connect_material_property(gt.custom(m, COSMOS_CODE, inputs, -600, 0, gt.FLOAT3), '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance('MI_MN_Cosmos', m, [], folder=MATS)
    return 'built'


def cosmoform_master(force=True):
    from physis_center_tools import node
    path = MATS + '/M_MN_Cosmoform'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_MN_Cosmoform', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_ADDITIVE, two_sided=True)
    vec, num = _params(m)
    inputs = [('WP', node(m, unreal.MaterialExpressionWorldPosition, -1200, -1000)), ('N', node(m, unreal.MaterialExpressionVertexNormalWS, -1200, -900)),
              ('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -800)), ('T', node(m, unreal.MaterialExpressionTime, -1200, -700)),
              ('Colour', _cpd_rgb(m, -1900, -600, (.70, .82, 1.0))),
              num('Exp', 2.2), num('Rim', .9), num('Base', .04), num('Flow', .55), num('Bands', 3.0), num('Speed', .35), num('Height', 9000.0), num('Gain', .75)]
    lib.connect_material_property(gt.custom(m, COSMOFORM_CODE, inputs, -600, 0, gt.FLOAT3), '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance('MI_MN_Cosmoform', m, [], folder=MATS)
    # Kairos as a Lightform: the same light at a person's size (warm; bands a hand apart, not storeys)
    gt.instance('MI_MN_Lightform', m, [('Height', 180.0), ('Bands', 1.0), ('Gain', 2.2), ('Base', .18), ('Speed', .6), ('ColourR', 1.0), ('ColourG', .86),
                                         ('ColourB', .62)], folder=MATS)
    return 'built'


def edge_floor_master(force=True):
    # M_MN_EdgeFloor: near-black glass, mirror smooth, faint rings of light round its middle that fade toward its rim.
    from physis_center_tools import node
    path = MATS + '/M_MN_EdgeFloor'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    import physis_mneme_plan as plan
    m = gt.master('M_MN_EdgeFloor', MATS)
    to_local = node(m, unreal.MaterialExpressionTransformPosition, -1500, -300, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,
                    transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    lib.connect_material_expressions(node(m, unreal.MaterialExpressionWorldPosition, -1800, -300), '', to_local, '')
    vec, num = _params(m, -200)
    inputs = [('LP', to_local), vec('RingColour', (.35, .50, .85)), num('RingEvery', 1100.0), num('RingWidth', .035), num('RingGain', .10),
              num('Radius', plan.EDGE_R * CM)]
    floor = cg.custom_outputs(gt.custom(m, EDGE_FLOOR_CODE, inputs, -600, 0, gt.FLOAT1), [('Glow', gt.FLOAT3)])
    lib.connect_material_property(floor, '', unreal.MaterialProperty.MP_ROUGHNESS)
    lib.connect_material_property(floor, 'Glow', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.connect_material_property(gt.vector(m, 'Colour', (.004, .005, .008), -300, -200), '', unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(gt.scalar(m, 'Metallic', 1.0, -300, -120), '', unreal.MaterialProperty.MP_METALLIC)
    lib.connect_material_property(gt.scalar(m, 'Specular', 1.0, -300, -40), '', unreal.MaterialProperty.MP_SPECULAR)
    gt.finish(m)
    gt.instance('MI_MN_EdgeFloor', m, [], folder=MATS)
    return 'built'


def void_master(force=True):
    # M_MN_Void: plain unlit black (the disc under the Edge's floor that hides the moon).
    path = MATS + '/M_MN_Void'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_MN_Void', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT)
    lib.connect_material_property(gt.vector(m, 'Colour', (0.0, 0.0, 0.0), -300, 0), '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    return 'built'


SHADE = (('M_MN_Void', void_master), ('M_MN_Charged', charged_master), ('M_MN_Ice', ice_master), ('M_MN_Hull', hull_master), ('M_MN_FrostFlower', frost_master), ('M_MN_Ground', ground_master),
         ('M_MN_Sky', sky_master), ('M_MN_SkyAfter', sky_after_master), ('M_MN_SkyEdge', sky_edge_master), ('M_MN_Cosmos', cosmos_master),
         ('M_MN_Cosmoform', cosmoform_master), ('M_MN_EdgeFloor', edge_floor_master))


def shade_materials(only=''):
    """Mneme's own masters and their instances. `only`: one master's name (shade_materials:M_MN_Sky)."""
    out = {}
    for name, build in SHADE:
        if only and name != only:
            continue
        try:
            out[name] = build()
        except Exception:
            import traceback
            out[name] = 'FAILED: ' + traceback.format_exc()[-900:]
    return out


def weave_materials():
    """Mneme has no woven mesh of its own: SM_AW_Bridge is Eschatia's and keeps Eschatia's weaving looks."""
    return {'made': [], 'failed': [], 'note': 'no woven twins at Mneme'}


# ---------------------------------------------------------------- import

NO_COLLISION = ('SM_XV_Frost', 'SM_XN_Plate', 'SM_XN_Roll', 'SM_XN_Bond', 'SM_XN_Cosmos', 'SM_XN_Tools', 'SM_XP_Cosmoform', 'SM_XP_KairosLight', 'SM_XE_')
BOX_MESHES = ('SM_XN_RollDoor', 'SM_XP_Roth')
NO_LODS = ('SM_XV_Frost', 'SM_XN_Cosmos', 'SM_XN_EdgeFloor')       # too few triangles to reduce, or a shape a reduction would spoil
HARD_LODS = ((1.0, 1.0), (.5, .3), (.25, .12), (.12, .04))
TERRAIN_LODS = ((1.0, 1.0), (.5, .45), (.25, .2))


def collision_kind(stem):
    if stem.startswith('SM_XN_Rollroom'):
        return 'complex'
    if stem.startswith(BOX_MESHES):
        return 'box'
    if stem.startswith(NO_COLLISION):
        return 'none'
    return 'complex'


def apply_slots(mesh, suffix=''):
    unknown = []
    stem = mesh.get_name()
    whole = own_look(stem)
    for index, slot in enumerate(mesh.get_editor_property('static_materials')):
        name = cn.slot_name(slot)
        want = whole or SLOT_MATERIAL.get(name)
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
    """Imports Art/Meshes/Mneme/<prefix>*.fbx. A mesh that arrives without triangles (the SM_ZN_Hanging fault: "Bad
    MeshDescription" only in the log) is listed under `empty`."""
    made, unknown, failed, notes, empty = [], {}, [], [], []
    for path in sorted(ART.glob(prefix + '*.fbx')):
        stem = path.stem
        if re.search(r'_LOD\d$', stem):
            continue
        game.import_file(str(path), MESHES, cn.import_options())
        mesh = unreal.load_asset(MESHES + '/' + stem)
        if mesh is None:
            failed.append(stem)
            continue
        if not mesh.get_num_lods() or not mesh.get_num_triangles(0):
            empty.append(stem)
        missing = apply_slots(mesh, '_W' if stem.startswith('SM_AW_') else '')
        if missing:
            unknown[stem] = missing
        cn.collision(mesh, collision_kind(stem))
        chain = TERRAIN_LODS if stem.startswith('SM_XT_Terrain') else None if stem.startswith(('SM_XT_', 'SM_AW_') + NO_LODS) else HARD_LODS
        if chain is not None:
            why = cn.apply_lods(mesh, chain)
            if why:
                notes.append('%s: %s' % (stem, why))
        game.save(mesh)
        made.append(stem)
    return {'meshes': len(made), 'failed': failed, 'empty': empty, 'unknown_slots': unknown, 'lods': notes}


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
    for path in sorted((ROOT / 'Art/Textures/Mneme').glob('*.png')):
        game.import_file(str(path), TEXTURES)
        texture = unreal.load_asset(TEXTURES + '/' + path.stem)
        if texture is None:
            continue
        gt.settle_texture(texture, 'N' if path.stem.endswith('_N') else 'DH')
        made.append(path.stem)
    return {'textures': made}


LOOPING = ('S_Music_', 'S_Amb_', 'S_Bed_', 'S_WeightHold')
AMBIENCE = ('S_Amb_', 'S_Bed_', 'S_WeightHold')


def import_audio():
    sounds, voices, loops = 0, 0, []
    music_class = unreal.load_asset(cn.MUSIC_CLASS)
    for path in sorted((ROOT / 'Art/Audio/Mneme').glob('*.wav')):
        if path.stem.endswith('_Excerpt'):
            continue
        game.import_file(str(path), AUDIO)
        wave = unreal.load_asset(AUDIO + '/' + path.stem)
        if wave is None:
            continue
        looping = path.stem.startswith(LOOPING)
        wave.set_editor_property('looping', looping)
        if path.stem.startswith(AMBIENCE) and music_class is not None:
            wave.set_editor_property('sound_class_object', music_class)
        game.save(wave)
        if looping:
            loops.append(path.stem)
        sounds += 1
    for path in sorted((ROOT / 'Art/Audio/Mneme/Voice').glob('*.wav')):
        game.import_file(str(path), AUDIO + '/Voice')
        voices += 1
    return {'sounds': sounds, 'voices': voices, 'looping': loops}


# ---------------------------------------------------------------- Blueprints

NEW_BLUEPRINTS = ('BP_MnemeDirector', 'BP_MnemeCurrent', 'BP_Weight')


def blueprints():
    """Mneme's own Blueprints (Tools/blueprint_logic/mneme_logic.py writes their graphs). BP_Weight has BP_Stilled's
    parts: a scene root, a StaticMeshComponent 'Shape' without collision or mesh (the scenario may give it one) and a
    PointLight 'Glow' (candelas, no shadows; its graph sets the intensity). Everything else is another level's."""
    made = []
    for name in NEW_BLUEPRINTS:
        if library.does_asset_exist(game.BLUEPRINTS + '/' + name):
            continue
        bp = cn.new_blueprint(name)
        if name == 'BP_MnemeCurrent':
            gt.shape(bp, unreal.load_asset(cn.MESHES + '/SM_CN_Current'))
        elif name == 'BP_Weight':
            gt.shape(bp, None, shadow=False)
            glow = gt.add_component(bp, unreal.PointLightComponent, 'Glow')
            glow.set_editor_property('relative_location', unreal.Vector(0, 0, 160))
            glow.set_mobility(unreal.ComponentMobility.MOVABLE)
            glow.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
            glow.set_editor_property('intensity', 0.0)
            glow.set_editor_property('attenuation_radius', 900.0)
            glow.set_editor_property('source_radius', 14.0)
            glow.set_light_color(gt.linear((.92, .94, 1.0)))       # no colour of anyone's: plain light
            glow.set_cast_shadows(False)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        game.save(bp)
        made.append(name)
    return {'made': made, 'shared': [name for name in ('BP_LinkNode', 'BP_SettleBarrier', 'BP_Trace', 'BP_Weave', 'BP_Unison', 'BP_AbilitySocket',
                                                       'BP_Stilled', 'BP_SitWith', 'BP_Requirement', 'BP_Switch', 'BP_Platform', 'BP_Hazard')
                                     if library.does_asset_exist(game.BLUEPRINTS + '/' + name)]}


def map_art():
    game.import_file(str(ROOT / 'Art/UI/T_UI_MapMneme.png'), '/Game/UI')
    texture = unreal.load_asset('/Game/UI/T_UI_MapMneme')
    if texture is None:
        raise RuntimeError('Art/UI/T_UI_MapMneme.png did not import')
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
    _module('physis_mneme_plan')        # the editor keeps modules loaded: every operation starts from the plan and text on disk
    try:
        _module('physis_mneme_lore')
    except ImportError:
        pass                            # the art operations do not need the text
    if operation.startswith('exec:'):
        scope = dict(globals())
        exec(open(operation.split(':', 1)[1]).read(), scope)
        return json.dumps(scope.get('RESULT'), default=str)
    if operation == 'textures':
        return json.dumps(import_textures(), default=str)
    if operation == 'leaves':
        return json.dumps({'removed': leaves()}, default=str)
    if operation == 'materials':
        return json.dumps(materials(), default=str)
    if operation == 'shade_materials' or operation.startswith('shade_materials:'):
        return json.dumps(shade_materials(operation.partition(':')[2]), default=str)
    if operation == 'weave_materials':
        return json.dumps(weave_materials(), default=str)
    if operation == 'import' or operation.startswith('import:'):
        return json.dumps(import_meshes(operation.partition(':')[2]), default=str)
    if operation == 'relink':
        return json.dumps({'relinked': relink()}, default=str)
    if operation == 'audio':
        return json.dumps(import_audio(), default=str)
    if operation == 'blueprints':
        return json.dumps(blueprints(), default=str)
    if operation == 'map_art':
        return json.dumps(map_art(), default=str)
    if operation == 'level':
        return json.dumps(_module('physis_mneme_level').build_level(), default=str)
    if operation.startswith('level:'):
        return json.dumps(_module('physis_mneme_level').execute(operation.split(':', 1)[1]), default=str)
    if operation == 'save':
        _module('physis_mneme_level').save_level()
        return json.dumps({'saved': LEVEL})
    if operation == 'scenario':
        return json.dumps(_module('physis_mneme_scenario').place(_module('physis_mneme_level').Ground()), default=str)
    if operation == 'portal':
        return json.dumps(_module('physis_mneme_scenario').portal(), default=str)
    raise ValueError('unknown mneme operation ' + operation)
