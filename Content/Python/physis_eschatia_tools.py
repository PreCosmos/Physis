"""Builds level 14, Eschatia, the Far Terraces (`eschatia:` operations). Tools/eschatia/README.md is the contract.

Run order: textures, materials, import, weave_materials, import:SM_AW_, audio, map_art, blueprints, level
(physis_eschatia_level.py); then the Blueprint logic (Tools/blueprint_logic/eschatia_logic.py); then scenario and portal
(physis_eschatia_scenario.py). In the open editor the operations run through Saved/Eschatia/run/live.sh.

Eschatia stands under Arche's rings at twilight. Its own meshes (SM_ZT_, SM_ZN_, SM_ZP_, SM_ZE_, SM_ZV_) wear MI_ES_*,
instances of the Grove's masters on the Grove's scans (pale dressed stone, the mountain's dark rock, silver alloy, the
Vigil's enamel) and of the Conclave's glass (crystal). Arche's, Hesper's, Asteria's and Aithra's meshes keep their own
looks. The ground is the Grove's layered ground shader with Eschatia's layers; where the Pale is held its seams glow
bone white (drained by MPC_Grove Heal at the end).
New masters: M_ES_Sky (the sky on a dome, drawn from the view direction: the after-glow, stars, Arche's rings with the
planet's shadow across them, a moon), M_ES_Charged (the Pale standing in the air: Hesper's tone master in bone white),
M_ES_Dome (the Pale's dome over the mountain: the same, far thinner), M_ES_Shard (the ground crystal: it draws down
into the ground as MPC_Grove Heal rises) and M_ES_Motes (seed-lights rising round Physis once the Pale is small).
Plants are the Grove's in two looks made from each plant's own leaf material: _Live (twilight leaf) and _Pale (gone to
crystal: the leaf master's Sick look, which MPC_Grove Heal takes away).

  slot            look
  CN_Lacquer      the Vigil's enamel      CN_Metal  silver alloy   CN_Gold  electrum
  CN_White        pale dressed stone      CN_Black  dark rock      CN_Blue  deep crystal (violet)
  CN_Cloth        leaf and woven cloth    CN_Bark   timber         CN_Plaster  lime render
  CN_Red          verdigris bronze        CN_Glow   light          CN_Glass  crystal    CN_Water  standing water
  CN_Ground       the layered ground

Operations: textures, materials, leaves, shade_materials, weave_materials, import, import:PREFIX, audio, blueprints,
map_art, level, level:PART, save, scenario, portal, exec:PATH.
"""
import json
import pathlib
import re

import unreal

import physis_conclave_tools as cn
import physis_gameplay_tools as game
import physis_grove_tools as gt

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
ART = ROOT / 'Art/Meshes/Eschatia'
ESCHATIA = '/Game/Eschatia'
MESHES = ESCHATIA + '/Meshes'
MATS = ESCHATIA + '/Materials'
AUDIO = ESCHATIA + '/Audio'
TEXTURES = ESCHATIA + '/Textures'
LEVEL = '/Game/Levels/L_Eschatia'
FOLDER = 'Eschatia'
CM = 100.0
library = unreal.EditorAssetLibrary
lib = unreal.MaterialEditingLibrary

STONE_REF = (.62, .62, .66)
ROCK_REF = (.10, .10, .13)
ALLOY_REF = (.56, .57, .60)
ENAMEL_REF = (.50, .46, .62)
RENDER_REF = (.55, .54, .56)
TIMBER_REF = (.22, .18, .16)
GLOW_STRENGTH = 30.0
BREAKUP = (('MacroScale', 3000.0), ('MacroVariation', .30))
WET = 1.0
SCAN_TINT = (.50, .50, .62)       # the Grove's brown rocks, cooled toward the mountain's violet-grey
BORROWED = ('SM_GS_Boulder', 'SM_GS_Stone')
CHARGE = (.86, .92, 1.0)          # the Pale: bone white
VIGIL = (.55, .35, 1.0)           # the Vigil's violet
# The twilight leaf: what the Grove's leaf atlases are multiplied by (their own green toward teal and indigo), and the
# crystal the Pale turns them to (the leaf master's Sick look).
LIVE_TINT = (.45, 1.2, 2.2)
LIVE_GAIN = 1.15
LIVE_SUB = (.45, 1.0, .9)
PALE_COLOUR = (3.0, 3.6, 4.6)        # times the leaf's own grey (a dark value): frost white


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


SLOT_MATERIAL = {'CN_Lacquer': 'MI_ES_Enamel', 'CN_Metal': 'MI_ES_Alloy', 'CN_Gold': 'MI_ES_Electrum', 'CN_White': 'MI_ES_Stone', 'CN_Black': 'MI_ES_Rock',
                 'CN_Blue': 'MI_ES_Deep', 'CN_Cloth': 'MI_ES_Leaf', 'CN_Bark': 'MI_ES_Timber', 'CN_Plaster': 'MI_ES_Render', 'CN_Red': 'MI_ES_Bronze',
                 'CN_Glow': 'MI_ES_Glow', 'CN_Glass': 'MI_ES_Crystal', 'CN_Water': 'MI_ES_Water', 'CN_Ground': 'MI_ES_Ground'}
# Whole meshes in one look: the ground crystal draws down at the end; the floating stones and spires keep the slots above.
OWN_LOOK = {'SM_ZV_Shard0': 'MI_ES_Shard', 'SM_ZV_Shard1': 'MI_ES_Shard', 'SM_ZV_Shard2': 'MI_ES_Shard'}
# No twins at Eschatia: the borrowed meshes are Earth's and keep their own looks.
TWINS = {}
_twins = {}

# The ground's nine layers (the Grove's M_GRGround's parameter names): (layer, texture set or Eschatia's own, tile m,
# look (tint RGB, saturation)). At Eschatia Forest is dark leaf-mould under the growth, Litter fallen leaf in patches,
# Grass the terraces' turf in the dusk (teal), Asphalt (uv u) the Long Stair's flags, Moss (uv v) the courts' paving.
GROUND = (('Forest', 'GForest', 3.2, (.55, .62, .78, .7)), ('Litter', 'GLitter', 3.0, (.55, .6, .72, .6)),
          ('Grass', 'GGrass', 2.6, (.36, .72, .78, .9)), ('Gravel', 'GGravel', 2.2, (.72, .72, .84, .4)),
          ('Dirt', 'GDirt', 3.0, (.5, .5, .58, .6)), ('Asphalt', 'T_ES_Flag', 5.0, (.74, .74, .82, .5)),
          ('Moss', 'T_ES_Flag', 6.0, (.84, .84, .90, .5)), ('Blight', 'GBlight', 3.0, (.75, .8, .9, .2)), ('Rock', 'GRock', 7.0, (.40, .40, .52, .5)))


def ground_material():
    """MI_ES_Ground: the Grove's M_GRGround with Eschatia's layers (GROUND) and its charged seams glowing violet."""
    textures, scalars, vectors = [], [], []
    rows = gt.sets()
    for key, set_name, tile, look in GROUND:
        if set_name.startswith('T_ES_') and not library.does_asset_exist('%s/%s_D' % (TEXTURES, set_name)):
            set_name = 'GAsphalt'          # no texture of Eschatia's own: the Grove's asphalt, paler
        if set_name.startswith('T_ES_'):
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
    scalars += [('RockMoss', .35), ('Water', -100000.0), ('BlightGlowStrength', 1.6), ('RockSlopeFrom', .75), ('RockSlopeTo', 1.1), ('Breakup', .9),
                ('MacroVariation', .26)]
    vectors += [('BlightGlow', CHARGE), ('RockMossColour', (.04, .09, .10))]
    return gt.instance('MI_ES_Ground', unreal.load_asset(gt.MATS + '/M_GRGround'), scalars, vectors, textures, folder=MATS)


def materials():
    made = [surface('MI_ES_Enamel', 'SPaint', ENAMEL_REF, paint=True, balance=.3).get_name(),
            surface('MI_ES_Alloy', 'SSteelPlates', ALLOY_REF, balance=.9, metal=True, rough_scale=.8).get_name(),
            surface('MI_ES_Stone', 'SConcreteOld', STONE_REF, balance=.9, tint=(.98, .98, 1.04), extra=BREAKUP).get_name(),
            surface('MI_ES_Rock', 'SRock', ROCK_REF, balance=.95, tint=(.92, .92, 1.08), extra=BREAKUP).get_name(),
            surface('MI_ES_Leaf', 'SCanvas', (.10, .22, .26), paint=True, balance=.3, rough_scale=1.3).get_name(),
            surface('MI_ES_Cloth', 'SCanvas', (.34, .33, .40), paint=True, balance=.3, rough_scale=1.6).get_name(),
            surface('MI_ES_Timber', 'SWood', TIMBER_REF, paint=True, balance=.45).get_name(),
            surface('MI_ES_Render', 'SConcreteCracked', RENDER_REF, paint=True, balance=.4, tile=2.5).get_name(),
            plain('MI_ES_Electrum', .22, 1.0, (1.0, .86, .58)).get_name(), plain('MI_ES_Bronze', .35, 1.0, (.55, .8, .7)).get_name()]
    leaf = unreal.load_asset(MATS + '/MI_ES_Leaf')
    try:
        overrides = leaf.get_editor_property('base_property_overrides')
        overrides.set_editor_property('override_two_sided', True)
        overrides.set_editor_property('two_sided', True)
        leaf.set_editor_property('base_property_overrides', overrides)
        lib.update_material_instance(leaf)
        game.save(leaf)
    except Exception as error:
        unreal.log_warning('MI_ES_Leaf not two-sided: %s' % error)
    gt.instance('MI_ES_Glow', unreal.load_asset(gt.MATS + '/M_GRGlow'), [('Strength', GLOW_STRENGTH)], folder=MATS)
    glass = unreal.load_asset(cn.MATS + '/M_CNGlass')
    gt.instance('MI_ES_Crystal', glass, [('Opacity', .46), ('FresnelOpacity', .96), ('Roughness', .04)], [('Tint', (.70, .82, 1.0))], folder=MATS)
    gt.instance('MI_ES_Deep', glass, [('Opacity', .62), ('FresnelOpacity', .97), ('Roughness', .05)], [('Tint', (.42, .30, .92))], folder=MATS)
    water = unreal.load_asset(cn.MATS + '/M_CNWater')
    gt.instance('MI_ES_Water', water, [('Ripple', .10), ('RippleSpeed', .4), ('Clarity', 320.0), ('MaxOpacity', .82), ('TintDepth', 220.0),
                                       ('FoamStrength', 0.0), ('FoamWidth', 1.0), ('Roughness', .015)],
                [('WaterColour', (.03, .045, .07)), ('BodyColour', (.012, .016, .03)), ('FoamColour', (.7, .72, .75))], folder=MATS)
    ground_material()
    borrowed = {}
    for stem in BORROWED:
        mesh = unreal.load_asset(gt.SCANS + '/' + stem)
        if mesh is None:
            continue
        mi = gt.instance('MI_ES_Scan_' + stem[6:], mesh.get_material(0), [('Moss', .3), ('DetailAmount', .45)], [('Tint', SCAN_TINT), ('DetailMean', (.2, .14, .1))],
                         folder=MATS)
        borrowed[stem] = mi.get_name()
    shade = shade_materials()
    return {'instances': made + ['MI_ES_Glow', 'MI_ES_Crystal', 'MI_ES_Deep', 'MI_ES_Water', 'MI_ES_Ground'], 'borrowed': borrowed,
            'shade': shade, 'relinked': relink()}


TINTED = {'M_GRScanPlant': (.62, 1.0, 1.45), 'M_CNFoliage': (.62, 1.0, 1.5)}


def leaf_looks(material):
    """(live, pale): the twilight and the crystal copy of one of the Grove's leaf materials (an M_GRLeaf instance), made
    on first asking as MI_ES_<its name>_Live and _Pale. The scanned plants and the Conclave's foliage have no crystal
    look: both are one twilight copy (their Tint cooled). None for anything else (bark, stone)."""
    if not isinstance(material, unreal.MaterialInstanceConstant):
        return None
    master = material.get_base_material().get_name()
    stem = material.get_name().replace('MI_GR_', '').replace('MI_GS_', 'S').replace('MI_CN_', 'C').replace('MI_ES_', '')
    if master in TINTED:
        path = '%s/MI_ES_%s_Live' % (MATS, stem)
        if not library.does_asset_exist(path):
            copy = library.duplicate_asset(material.get_path_name().split('.')[0], path)
            old = lib.get_material_instance_vector_parameter_value(material, 'Tint')
            k = TINTED[master]
            lib.set_material_instance_vector_parameter_value(copy, 'Tint', unreal.LinearColor(old.r * k[0], old.g * k[1], old.b * k[2], 1.0))
            lib.update_material_instance(copy)
            game.save(copy)
        both = unreal.load_asset(path)
        return (both, both)
    if master != 'M_GRLeaf':
        return None
    out = []
    for kind in ('Live', 'Pale'):
        path = '%s/MI_ES_%s_%s' % (MATS, stem, kind)
        if not library.does_asset_exist(path):
            copy = library.duplicate_asset(material.get_path_name().split('.')[0], path)
            gain = lib.get_material_instance_scalar_parameter_value(material, 'Gain') or 1.25
            lib.set_material_instance_scalar_parameter_value(copy, 'Gain', gain * LIVE_GAIN)
            lib.set_material_instance_vector_parameter_value(copy, 'WarmTint', unreal.LinearColor(LIVE_TINT[0], LIVE_TINT[1], LIVE_TINT[2], 1.0))
            lib.set_material_instance_vector_parameter_value(copy, 'SubsurfaceTint', unreal.LinearColor(LIVE_SUB[0], LIVE_SUB[1], LIVE_SUB[2], 1.0))
            if kind == 'Pale':
                lib.set_material_instance_scalar_parameter_value(copy, 'Sick', 1.0)
                lib.set_material_instance_vector_parameter_value(copy, 'SickColour', unreal.LinearColor(PALE_COLOUR[0], PALE_COLOUR[1], PALE_COLOUR[2], 1.0))
            lib.update_material_instance(copy)
            game.save(copy)
        out.append(unreal.load_asset(path))
    return tuple(out)


def leaves():
    """Removes every MI_ES_*_Live and _Pale so the next level:scatter makes them again from LIVE_TINT and PALE_COLOUR."""
    gone = []
    for path in library.list_assets(MATS, False):
        name = path.split('/')[-1].split('.')[0]
        if name.endswith(('_Live', '_Pale')):
            library.delete_asset(path.split('.')[0])
            gone.append(name)
    return gone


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

MOTE_CODE = NOISE + '''float2 uv = UV;
float column = floor(uv.x);
float r = nz.h(float2(column, 3.0));
// one seed-light to a column: it rises slowly, drifts across its column and breathes
float rise = uv.y * Rows * (0.7 + 0.6 * r) - T * Speed * (0.6 + 0.8 * r) + r * 7.0;
float y = frac(rise);
float sway = 0.30 * sin(rise * 3.0 + r * 40.0 + T * (0.4 + r));
float fx = (frac(uv.x) - 0.5 - sway) / Width;
float fy = (y - 0.5) / Length;
float d = fx * fx + fy * fy;
float mote = exp(-d * 3.0) * (0.55 + 0.45 * sin(T * (1.0 + 2.0 * r) + r * 20.0));
float fade = smoothstep(0.0, 0.15, UV.y) * smoothstep(1.0, 0.75, UV.y);
return mote * fade * step(1.0 - Density, nz.h(float2(column, 9.0)));'''

SKY_CODE = NOISE + '''float3 d = normalize(-V);
float up = d.z;
float h = saturate(up);
float3 sun = normalize(SunDir.xyz);                      // toward the sun, a little under the horizon
float2 dh = normalize(d.xy + float2(1e-5, 0.0));
float az = saturate(dot(dh, normalize(sun.xy)) * 0.5 + 0.5);   // 1 toward where it set
// the twilight: a deep violet zenith, a band of rose and amber low toward the dusk, a cold blue-grey opposite
float3 low = lerp(HorizonFar.rgb, HorizonDusk.rgb, pow(az, 2.2));
float3 col = lerp(low, Mid.rgb, smoothstep(0.0, 0.20 + 0.16 * (1.0 - az), h));
col = lerp(col, Zenith.rgb, smoothstep(0.16, 0.80, h));
col += GlowColour.rgb * pow(az, 7.0) * exp(-h * 10.0);
col += GlowColour.rgb * 0.35 * pow(saturate(dot(d, normalize(float3(sun.xy, 0.02)))), 40.0);
// stars: one to a cell of the direction, sharp, a few bright
float3 sp = d * StarScale;
float3 cell = floor(sp);
float3 f = frac(sp) - 0.5;
float sr = frac(sin(dot(cell, float3(127.1, 311.7, 74.7))) * 43758.5453);
float sb = frac(sin(dot(cell, float3(269.5, 183.3, 246.1))) * 43758.5453);
float star = step(0.90, sr) * smoothstep(0.16, 0.0, length(f)) * (0.25 + 2.2 * pow(sb, 6.0));
star *= 0.8 + 0.2 * sin(T * (2.0 + 5.0 * sb) + sb * 40.0);
star *= smoothstep(0.02, 0.45, h) * (1.0 - 0.85 * pow(az, 3.0) * exp(-h * 3.0));
// Arche's rings: the plane through the planet's middle whose normal is its axis; she stands on the surface (radius 1)
float3 ax = normalize(Axis.xyz);
float da = dot(d, ax);
float t = -ax.z / (abs(da) < 1e-4 ? -1e-4 : da);
float3 hit = float3(0.0, 0.0, 1.0) + d * t;
float rr = length(hit);
float band = smoothstep(RingIn, RingIn + 0.06, rr) * (1.0 - smoothstep(RingOut - 0.05, RingOut, rr));
float fine = 0.6 + 0.4 * nz.n(float2(rr * 34.0, 3.0));
float broad = 0.35 + 0.65 * nz.n(float2(rr * 9.0, 7.0));
float gap = 1.0 - 0.92 * (smoothstep(GapAt - 0.05, GapAt - 0.025, rr) - smoothstep(GapAt + 0.025, GapAt + 0.05, rr));
float dens = band * fine * broad * gap * step(0.0, t);
// the planet's shadow lies across them, opposite the sun: a soft-edged cylinder
float along = dot(hit, sun);
float off = length(hit - along * sun);
float lit = lerp(1.0, smoothstep(0.985, 1.06, off), step(along, 0.0));
float3 edge = lerp(ShadowEdge.rgb, float3(1.0, 1.0, 1.0), smoothstep(1.0, 1.25, off + step(0.0, along)));
float3 ring = RingColour.rgb * edge * dens * lit * RingGain * smoothstep(-0.01, 0.06, up);
col = col * (1.0 - 0.35 * dens) + star * StarGain * (1.0 - 0.9 * dens) + ring + RingColour.rgb * dens * 0.012 * smoothstep(-0.01, 0.06, up);
// one moon: a lit sphere, its phase from the sun
float3 mo = normalize(MoonDir.xyz);
float md = dot(d, mo);
float3 across = d - mo * md;
float ms = length(across) / MoonSize;
if (ms < 1.0)
{
    float3 n = normalize(across / MoonSize - mo * sqrt(1.0 - ms * ms));
    float ml = saturate(dot(n, sun) * 1.4 + 0.08);
    float mare = 0.75 + 0.25 * nz.fbm(n.xy * 4.0 + n.z * 2.0);
    float3 moon = MoonColour.rgb * mare * (0.035 + ml) * MoonGain;
    col = lerp(col, moon, smoothstep(1.0, 0.94, ms));
}
col += MoonColour.rgb * 0.05 * exp(-max(ms - 1.0, 0.0) * 2.5);
// a little brighter everywhere once the Pale is drawn in (custom primitive data 0)
return col * (1.0 + 0.25 * S);'''

SHARD_CODE = '''float heal = saturate(Heal);
// the crystal draws down into the ground where it stands as the current comes back
return (Pivot - WP) * smoothstep(0.0, 0.85, heal) * 1.02 - float3(0.0, 0.0, 30.0) * smoothstep(0.7, 1.0, heal);'''


def _cpd(m, name, index, x, y):
    from physis_center_tools import node
    return node(m, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=0.0, use_custom_primitive_data=True,
                primitive_data_index=index)


def _tone(name, colour, **look):
    import physis_hesper_tools as H
    keep = H.MATS
    H.MATS = MATS
    try:
        return H.tone_master(name, colour, **look)
    finally:
        H.MATS = keep


def charged_master(force=True):
    # M_ES_Charged: the Pale standing in the air (BP_Unison's shells wear it, and the Edge): Hesper's tone master in bone
    # white, thin in the middle, bright at its rims, slow bands rising through it (custom primitive data 0: strength).
    return _tone('M_ES_Charged', CHARGE, base=.20, rim=.7, bands=.35, speed=.35, glow=3.0, force=force)


def dome_master(force=True):
    # M_ES_Dome: the Pale's dome over the whole mountain, seen from inside and out (unlit, translucent, two-sided):
    # almost nothing face on, a pale veil where the eye meets it at a grazing angle. No bands: at this size they alias.
    from physis_center_tools import node
    path = MATS + '/M_ES_Dome'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_ES_Dome', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True)
    veil = gt.custom(m, 'float f = pow(1.0 - abs(dot(normalize(N), normalize(V))), Exp);\nreturn saturate(f * Rim + Base);',
                     [('N', node(m, unreal.MaterialExpressionVertexNormalWS, -1200, -100)), ('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, 0)),
                      ('Exp', gt.scalar(m, 'Exp', 3.0, -1200, 100)), ('Rim', gt.scalar(m, 'Rim', .32, -1200, 180)), ('Base', gt.scalar(m, 'Base', .012, -1200, 260))],
                     -600, 100, gt.FLOAT1)
    lib.connect_material_property(veil, '', unreal.MaterialProperty.MP_OPACITY)
    lib.connect_material_property(gt.vector(m, 'Colour', tuple(c * 1.1 for c in CHARGE), -600, -200), '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    return 'built'


def sky_master(force=True):
    # M_ES_Sky: the sky on the dome (unlit, a sky material), drawn from the view direction alone.
    from physis_center_tools import node
    import physis_eschatia_plan as plan
    path = MATS + '/M_ES_Sky'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_ES_Sky', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    for key in ('is_sky', 'b_is_sky'):
        try:
            m.set_editor_property(key, True)
            break
        except Exception:
            pass
    import math
    tilt = math.radians(90.0 - plan.RING_ELEVATION + 12.0)      # the axis leans north by her latitude; the rings stand a little under 90 - latitude
    axis = (math.cos(tilt) * math.cos(math.radians(plan.RING_BEARING + 180.0)), math.cos(tilt) * math.sin(math.radians(plan.RING_BEARING + 180.0)), math.sin(tilt))
    sun = plan.sky_dir(-7.0, plan.DUSK_BEARING)
    moon = plan.sky_dir(plan.MOON_ELEVATION, plan.MOON_BEARING)
    y = [-700]

    def vec(name, value):
        y[0] += 70
        return (name, gt.vector(m, name, value, -1200, y[0]))

    def num(name, value):
        y[0] += 70
        return (name, gt.scalar(m, name, value, -1200, y[0]))
    sky = gt.custom(m, SKY_CODE, [('V', node(m, unreal.MaterialExpressionCameraVectorWS, -1200, -900)), ('T', node(m, unreal.MaterialExpressionTime, -1200, -800)),
                                  ('S', _cpd(m, 'Open', 0, -1200, -700)),
                                  vec('SunDir', sun + (0.0,)), vec('Axis', axis + (0.0,)), vec('MoonDir', moon + (0.0,)),
                                  vec('Zenith', (.018, .014, .060)), vec('Mid', (.085, .050, .16)), vec('HorizonDusk', (.95, .36, .22)),
                                  vec('HorizonFar', (.060, .070, .16)), vec('GlowColour', (1.6, .62, .30)), vec('RingColour', (1.0, .90, .78)),
                                  vec('ShadowEdge', (1.0, .45, .28)), vec('MoonColour', (.80, .86, 1.0)),
                                  num('StarScale', 95.0), num('StarGain', 1.6), num('RingIn', 2.05), num('RingOut', 2.95), num('GapAt', 2.62),
                                  num('RingGain', .55), num('MoonSize', .030), num('MoonGain', 2.4)], -600, 0, gt.FLOAT3)
    lib.connect_material_property(sky, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance('MI_ES_Sky', m, [], folder=MATS)
    return 'built'


def shard_master(force=True):
    # M_ES_Shard: the ground crystal (SM_ZV_Shard*): pale, glossy, a little of the Pale's light in it; as MPC_Grove
    # Heal rises each clump draws down into the ground at its own pivot (world position offset) and its light goes.
    from physis_center_tools import node
    path = MATS + '/M_ES_Shard'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_ES_Shard', MATS)
    heal = gt.mpc_value(m, 'Heal', -1200, 300)
    lib.connect_material_property(gt.vector(m, 'Colour', (.34, .42, .62), -600, -300), '', unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(gt.scalar(m, 'Roughness', .12, -600, -200), '', unreal.MaterialProperty.MP_ROUGHNESS)
    lib.connect_material_property(gt.scalar(m, 'Specular', .8, -600, -120), '', unreal.MaterialProperty.MP_SPECULAR)
    glow = gt.custom(m, 'return Glow.rgb * Strength * (1.0 - saturate(Heal));',
                     [('Glow', gt.vector(m, 'Glow', CHARGE, -1200, -100)), ('Strength', gt.scalar(m, 'Strength', .10, -1200, 0)), ('Heal', heal)], -600, 0, gt.FLOAT3)
    lib.connect_material_property(glow, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    sink = gt.custom(m, SHARD_CODE, [('WP', node(m, unreal.MaterialExpressionWorldPosition, -1200, 400)),
                                     ('Pivot', node(m, unreal.MaterialExpressionObjectPositionWS, -1200, 500)), ('Heal', heal)], -600, 400, gt.FLOAT3)
    lib.connect_material_property(sink, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    gt.finish(m)
    gt.instance('MI_ES_Shard', m, [], folder=MATS)
    return 'built'


def mote_master(force=True):
    # M_ES_Motes: seed-lights on SM_FT_Petals' shells (unlit, additive, two-sided): one to a column of the shell's uv,
    # rising slowly and breathing.
    from physis_center_tools import node
    path = MATS + '/M_ES_Motes'
    if library.does_asset_exist(path) and not force:
        return 'kept'
    m = gt.master('M_ES_Motes', MATS, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_ADDITIVE, two_sided=True)
    mote = gt.custom(m, MOTE_CODE, [('UV', node(m, unreal.MaterialExpressionTextureCoordinate, -1200, -300)), ('T', node(m, unreal.MaterialExpressionTime, -1200, -200)),
                                    ('Rows', gt.scalar(m, 'Rows', 1.4, -1200, -20)), ('Speed', gt.scalar(m, 'Speed', .07, -1200, 60)),
                                    ('Width', gt.scalar(m, 'Width', .07, -1200, 140)), ('Length', gt.scalar(m, 'Length', .011, -1200, 220)),
                                    ('Density', gt.scalar(m, 'Density', .34, -1200, 300))], -600, 0, gt.FLOAT1)
    mult = node(m, unreal.MaterialExpressionMultiply, -300, 100)
    lib.connect_material_expressions(mote, '', mult, 'A')
    lib.connect_material_expressions(gt.vector(m, 'MoteColour', (1.6, 3.0, 2.2), -600, -200), '', mult, 'B')
    lib.connect_material_property(mult, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    gt.finish(m)
    gt.instance('MI_ES_Motes', m, [], folder=MATS)
    return 'built'


def shade_materials():
    out = {}
    for name, build in (('M_ES_Charged', charged_master), ('M_ES_Dome', dome_master), ('M_ES_Sky', sky_master), ('M_ES_Shard', shard_master),
                        ('M_ES_Motes', mote_master)):
        try:
            out[name] = build()
        except Exception as error:
            import traceback
            out[name] = 'FAILED: ' + traceback.format_exc()[-600:]
    return out


def weave_materials():
    """A _W copy of each look the woven meshes wear (SM_AW_WalkSpan, SM_AW_Keystone), on Arche's weave masters (the
    block motion as world position offset, two-sided)."""
    masters = {'M_GRSurface': '/Game/Arche/Materials/M_AR_SurfaceWeave', 'M_GRPlain': '/Game/Arche/Materials/M_AR_PlainWeave'}
    made, failed = [], []
    for look in ('MI_ES_Stone', 'MI_ES_Rock', 'MI_ES_Alloy', 'MI_ES_Enamel', 'MI_ES_Electrum', 'MI_ES_Bronze', 'MI_ES_Crystal', 'MI_ES_Deep', 'MI_ES_Glow'):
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

NO_COLLISION = ('SM_ZV_', 'SM_ZN_Count', 'SM_ZN_Sigil', 'SM_ZN_Bowl', 'SM_ZN_Veil', 'SM_ZE_')
BOX_MESHES = ('SM_ZN_Dial', 'SM_ZN_TallyDoor', 'SM_ZP_')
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
        cn.collision(mesh, 'box' if stem.startswith(BOX_MESHES) else 'complex' if stem.startswith('SM_ZV_Spire') else 'none' if stem.startswith(NO_COLLISION) else 'complex')
        # SM_AW_: a thing in blocks (Reweave): no reduced levels, a reduction would join one block's faces to another's.
        chain = TERRAIN_LODS if stem.startswith('SM_ZT_Terrain') else None if stem.startswith(('SM_ZT_', 'SM_AW_')) else HARD_LODS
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
    for path in sorted((ROOT / 'Art/Textures/Eschatia').glob('*.png')):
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
    for path in sorted((ROOT / 'Art/Audio/Eschatia').glob('*.wav')):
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
    for path in sorted((ROOT / 'Art/Audio/Eschatia/Voice').glob('*.wav')):
        game.import_file(str(path), AUDIO + '/Voice')
        voices += 1
    return {'sounds': sounds, 'voices': voices, 'looping': loops}


# ---------------------------------------------------------------- Blueprints

NEW_BLUEPRINTS = ('BP_EschatiaDirector', 'BP_EschatiaCurrent')


def blueprints():
    """Eschatia's own Blueprints (Tools/blueprint_logic/eschatia_logic.py writes their graphs). Everything else it plays with
    is another level's and shared."""
    made = []
    for name in NEW_BLUEPRINTS:
        if library.does_asset_exist(game.BLUEPRINTS + '/' + name):
            continue
        bp = cn.new_blueprint(name)
        if name == 'BP_EschatiaCurrent':
            gt.shape(bp, unreal.load_asset(cn.MESHES + '/SM_CN_Current'))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        game.save(bp)
        made.append(name)
    return {'made': made, 'shared': [name for name in ('BP_LinkNode', 'BP_SettleBarrier', 'BP_Trace', 'BP_Weave', 'BP_Unison', 'BP_AbilitySocket',
                                                       'BP_Stilled', 'BP_SitWith', 'BP_Requirement', 'BP_Switch', 'BP_Platform', 'BP_Hazard')
                                     if library.does_asset_exist(game.BLUEPRINTS + '/' + name)]}


def map_art():
    game.import_file(str(ROOT / 'Art/UI/T_UI_MapEschatia.png'), '/Game/UI')
    texture = unreal.load_asset('/Game/UI/T_UI_MapEschatia')
    if texture is None:
        raise RuntimeError('Art/UI/T_UI_MapEschatia.png did not import')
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
    _module('physis_eschatia_plan')        # the editor keeps modules loaded: every operation starts from the plan and text on disk
    _module('physis_eschatia_lore')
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
        return json.dumps(_module('physis_eschatia_level').build_level(), default=str)
    if operation.startswith('level:'):
        return json.dumps(_module('physis_eschatia_level').execute(operation.split(':', 1)[1]), default=str)
    if operation == 'save':
        _module('physis_eschatia_level').save_level()
        return json.dumps({'saved': LEVEL})
    if operation == 'scenario':
        return json.dumps(_module('physis_eschatia_scenario').place(_module('physis_eschatia_level').Ground()), default=str)
    if operation == 'portal':
        return json.dumps(_module('physis_eschatia_scenario').portal(), default=str)
    raise ValueError('unknown eschatia operation ' + operation)
