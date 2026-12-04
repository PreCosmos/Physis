"""Main-story Divinity Rays: a green ray, twice as wide as a puzzle's and taller, over the place the story sends Physis
next (author, 2026-12-03: "The Settle location is not made clear. Please make main story objectives have a bigger
light ray than the rest of the rays and with a distinct green color.").

A story ray is an ordinary BP_DivinityRay with Kind 3, the green look (MI_DivinityRay_Story in the Center,
MI_CNRay_Story elsewhere) and a NeedToken: it shows while every token in NeedToken is in her Flags and its DoneToken
is not (Tools/blueprint_logic/story_rays_logic.py, part ray), so each level lights its steps one after another as its
objectives change: the HUD's quest says what to do, the green ray where. Steps taken "in any order" light together.
DoneToken may name several tokens, ",a,|,b,": the ray goes out at the first of them. A crossing that no token records
(the Grove's Gully, Hesper's Choir Wall; author, 2026-12-04: "make sure that all the proper objectives to advance the
main story are lit up") goes out when she reaches the Still Point beyond it (its ,spw<world>_<x>_<y>,, whole metres)
or any goal beyond it, whichever comes first.

STEPS holds each level's steps: (title, anchor, need, done). The anchor is the label of a placed actor (the ray stands
over it: an NPC, a switch, an encounter, a relic) or (x, y, z) in cm. need is "" (from the level's start) or one or
more tokens written ",a,b,". The last step of each level but the last is the way home: its own current, lit once the
level is done and out once she has arrived in the next one (the next level's current in the Center's sanctum opens
earlier, with the level's last fight; the Center lights it from then on).

place(level) runs in the editor with that level open (each level's scenario calls it after its own rays, and
op story_rays:<Level> on Saved/StoryRays/apply.sh places them in a saved level without a scenario run). It removes
the level's earlier story rays and REPLACES (rays the green ones take over), then places one ray per step whose anchor
it finds, and reports any it cannot find.
"""
import importlib

import unreal

CYLINDER = '/Engine/BasicShapes/Cylinder'
LOOK = {'L_CenterOfTheUniverse': '/Game/Center/Materials/MI_DivinityRay_Story'}
LOOK_DEFAULT = '/Game/Conclave/Materials/MI_CNRay_Story'
# Width (cm): twice the level's puzzle ray (Center 1000, the rest 900). Height: the Center's rays are 3 km; the rest
# 600 m, and story rays half again as tall. The Conclave's stop 20 m short of the Spine (706 m up), as its own do.
WIDTH = {'L_CenterOfTheUniverse': 2000.0}
WIDTH_DEFAULT = 1800.0
HEIGHT = {'L_CenterOfTheUniverse': 300000.0}
HEIGHT_DEFAULT = 90000.0
CEILING = {'L_Conclave': 70600.0 - 2000.0}
SINK = 600.0           # the foot stands at most this far under the anchor's origin (an anchor under the terrain)
# Each level's terrain (height.bin): a ray stands 3 m into the ground or the water under its anchor, as the levels'
# own rays do, so a step on a tower or a stair is marked by light rising from the ground below it.
GROUND = {'L_CenterOfTheUniverse': ('physis_center_tools', 'Ground'), 'L_Conclave': ('physis_conclave_scenario', 'Ground')}
PREFIX = 'Scene Story Ray '

# Rays the green ones take over (the Center's main-path stones and temple had gold puzzle rays).
REPLACES = {'L_CenterOfTheUniverse': ('Scene Ray Stillstone Isle', 'Scene Ray Heart of Thornveil', 'Scene Ray Glass Highlands Spire',
                                      'Scene Ray Temple of the First Light')}

# The Center's sanctum: each later level's current opens with the last fight of the level before it (the current's
# own Need) and has done its work once she has arrived (the level's own first token).
CURRENTS = (('Conclave Current', ',mend,', ',conclave,'), ('Grove Current', ',shepherd,', ',grove,'),
            ('Arche Current', ',warden,', ',arche,'), ('Halcyon Current', ',sunderer,', ',halcyon,'),
            ('Hesper Current', ',keel,', ',hesper,'), ('Morrow Current', ',cantor,', ',morrow,'),
            ('Asteria Current', ',unrisen,', ',asteria,'), ('Threshold Current', ',averted,', ',threshold,'),
            ('Ardent Current', ',reckoning,', ',ardent,'), ('Aithra Current', ',kiln,', ',aithra,'),
            ('Fallow Current', ',mantle,', ',fallow,'), ('Eschatia Current', ',cipher,', ',eschatia,'),
            ('Mneme Current', ',pale,', ',mneme,'))

STEPS = {
    # The Center is open: everything but the shrine, the three Stillstones and the Heartbloom is optional. Thornveil's
    # Stillstone lies behind thorns only Settle opens; the third comes only to one holding the first two (,stones12,).
    'L_CenterOfTheUniverse': [
        ('Settle Shrine', 'Scene Settle Shrine', '', ',settle,'),
        ('Stillstone One', 'Scene Stillstone One', '', ',stone1,'),
        ('Stillstone Two', 'Scene Stillstone Two', ',settle,', ',stone2,'),
        ('Stillstone Three', 'Scene Stillstone Three', ',stones12,', ',stone3,'),
        ('Temple of the First Light', 'Scene Heartbloom Pedestal', ',stone1,stone2,stone3,', ',mend,'),
    ] + [(name, name, need, done) for name, need, done in CURRENTS],
    'L_Conclave': [
        ('Kairos', 'Scene Person Kairos', '', ',kairos,'),
        ('Terrace Pylon', 'Scene Terrace Pylon Board', ',kairos,', ',pylon1,'),
        ('Reservoir Pylon', 'Scene Reservoir Pylon Board', ',kairos,', ',pylon2,'),
        ('Foundry Pylon', 'Scene Foundry Pylon Board', ',kairos,', ',pylon3,'),
        ('Lightform Spire', 'Scene Person Iriel', ',pylon1,pylon2,pylon3,', ',lightstep,'),
        ('Spire Crown', 'Scene Crown Augmentation', ',lightstep,', ',crown,'),
        ('Spindle Docks', 'Scene Shepherd', ',crown,', ',shepherd,'),
        ('Kairos Again', 'Scene Person KairosDone', ',shepherd,', ',conclave_done,'),
        ('Way Home', 'Scene Current Home', ',conclave_done,', ',grove,'),
    ],
    'L_Grove': [
        ('Thessaly', 'Scene Person Thessaly', '', ',tess,'),
        ('The Graft', 'Scene The Graft', ',tess,', ',resonance,'),
        # "Cross the Gully, north of the Graft, with Resonance Link": over the gully between its two knots, out at the
        # Understory's Still Point beyond it or either lifeline.
        ('The Gully', 'Scene Gully Root Bridge', ',resonance,', ',spw4_-40_4,|,water,|,power,'),
        ('The Weir', 'Scene Weir Sluice', ',resonance,', ',water,'),
        ('The Relay', 'Scene Relay Coupling', ',resonance,', ',power,'),
        ('Array Gate', 'Scene Array Gate Lock', ',water,power,', ',arraygate,'),
        ('The Heartwood', 'Scene Heartwood Heart', ',arraygate,', ',stabilized,'),
        ('The Warden', 'Scene Warden', ',stabilized,', ',warden,'),
        ('Director Voss', 'Scene Person Voss', ',warden,', ',voss,'),
        ('Thessaly Again', 'Scene Person ThessalyDone', ',voss,', ',grove_done,'),
        ('Way Home', 'Scene Current Home', ',grove_done,', ',arche,'),
    ],
    'L_Arche': [
        ('Aeon', 'Scene Person Aeon', '', ',aeon,'),
        ('The First Arch', 'Scene The First Arch', ',aeon,', ',reweave,'),
        ('The Span', 'Scene The Span', ',reweave,', ',ar_span,'),
        ('Cistern Mirror', 'Scene Mirror west', ',ar_span,', ',ar_mirror_w,'),
        ('Garden Mirror', 'Scene Mirror east', ',ar_span,', ',ar_mirror_e,'),
        ('Gallery Mirror', 'Scene Mirror north', ',ar_span,', ',ar_mirror_n,'),
        ('The Veil', 'Scene Veil Lock', ',ar_mirror_w,ar_mirror_e,ar_mirror_n,', ',ar_veil,'),
        ('The Sunderer', 'Scene Sunderer', ',ar_veil,', ',sunderer,'),
        ('Maruth', 'Scene Person Maruth', ',sunderer,', ',maruth,'),
        ('Aeon Again', 'Scene Person AeonDone', ',maruth,', ',arche_done,'),
        ('Way Home', 'Scene Current Home', ',arche_done,', ',halcyon,'),
    ],
    'L_Halcyon': [
        ('Kairos', 'Scene Person KairosH', '', ',kairos_h,'),
        ('The Clocktower', 'Scene The Clocktower', ',kairos_h,', ',trace,'),
        ('Harbour Bridge', 'Scene Harbour Bridge', ',trace,', ',ha_bridge,'),
        ('The Harbourmaster', 'Scene Echo Harbourmaster', ',ha_bridge,', ',ha_line1,'),
        ('The Foreman', 'Scene Echo Foreman', ',ha_bridge,', ',ha_line2,'),
        ('The Keeper', 'Scene Echo Keeper', ',ha_bridge,', ',ha_line3,'),
        ('The Sea Gate', 'Scene Sea Gate Lock', ',ha_line1,ha_line2,ha_line3,', ',ha_gate,'),
        ('The Keel', 'Scene Keel', ',ha_gate,', ',keel,'),
        ('Commodore Marr', 'Scene Person Marr', ',keel,', ',marr,'),
        ('Kairos Again', 'Scene Person KairosDone', ',marr,', ',halcyon_done,'),
        ('Way Home', 'Scene Current Home', ',halcyon_done,', ',hesper,'),
    ],
    # The Choir Wall is crossed on a held note anywhere along it ("Hold your note and pass through the Choir Wall"): its
    # ray stands where the road from the Tuning Court to the Bell Market meets it, and goes out at the Bell Market's
    # Still Point or fight beyond it, or any bell. The bells beyond it light with Dissonance.
    'L_Hesper': [
        ('Aeon', 'Scene Person AeonH', '', ',aeon_h,'),
        ('The Tuning Court', 'Scene The Tuning Court', ',aeon_h,', ',dissonance,'),
        ('The Choir Wall', 'Scene Choir Wall 34', ',dissonance,', ',spw7_-70_10,|,hs_market,|,hs_bell1,|,hs_bell2,|,hs_bell3,'),
        ('The Low Bell', 'Scene Low Bell Shell', ',dissonance,', ',hs_bell1,'),
        ('The Middle Bell', 'Scene Middle Bell Shell', ',dissonance,', ',hs_bell2,'),
        ('The High Bell', 'Scene High Bell Shell', ',dissonance,', ',hs_bell3,'),
        # The gate's lock opens it with the third bell (,hs_gate,), but the quest stays "Follow the Nave north to the
        # Choir Gate" until she is at it (the director's ,hs_q_cantor,): its ray stays lit until then, and the
        # Cantor's (70 m on) lights from then.
        ('The Choir Gate', 'Scene Choir Gate Lock', ',hs_bell1,hs_bell2,hs_bell3,', ',hs_q_cantor,|,cantor,'),
        ('The Cantor', 'Scene Cantor', ',hs_q_cantor,', ',cantor,'),
        ('Vaelun', 'Scene Person Vaelun', ',cantor,', ',vaelun,'),
        ('Aeon Again', 'Scene Person AeonDone', ',vaelun,', ',hesper_done,'),
        ('Way Home', 'Scene Current Home', ',hesper_done,', ',morrow,'),
    ],
    # Maren's crest takes the three memories (the Memories requirement there gives ,mw_mems, only on arrival, so the
    # crest's ray needs the three tokens themselves). Inside the Morning one ray stands at its end, over the Unrisen.
    'L_Morrow': [
        ('Edda', 'Scene Person EddaH', '', ',edda,'),
        ("Edda's Bench", "Scene Edda's Bench", ',edda,', ',sitwith,'),
        ('The Miller', 'Scene Stilled Miller', ',sitwith,', ',mw_miller,'),
        ('The Bridge Keeper', 'Scene Stilled Keeper', ',mw_miller,', ',mw_bridge,'),
        ('The Schoolhouse', 'Scene Stilled Ada', ',mw_bridge,', ',mw_mem1,'),
        ('The Glider Field', 'Scene Stilled Jory', ',mw_bridge,', ',mw_mem2,'),
        ('The Telegraph House', 'Scene Stilled Ines', ',mw_bridge,', ',mw_mem3,'),
        ('The Crest', 'Scene Stilled MarenStilled', ',mw_mem1,mw_mem2,mw_mem3,', ',mw_inner,'),
        ('The Unrisen', 'Scene The Unrisen', ',mw_inner,', ',unrisen,'),
        ('Maren', 'Scene Person Maren', ',unrisen,', ',maren,'),
        ('Edda Again', 'Scene Person EddaDone', ',maren,', ',morrow_done,'),
        ('Way Home', 'Scene Current Home', ',morrow_done,', ',asteria,'),
    ],
    # As at Morrow: the Orrery's court needs the three memories; inside the Night Within one ray, over the Averted.
    'L_Asteria': [
        ('Aeon', 'Scene Person AeonA', '', ',aeon_a,'),
        ('The Moonbridge', 'Scene The Moonbridge', ',aeon_a,', ',as_bridge,'),
        ('The Moon Pools', 'Scene Veiled Ithe', ',as_bridge,', ',as_mem1,'),
        ('The Lantern Galleries', 'Scene Veiled Corrah', ',as_bridge,', ',as_mem2,'),
        ('The Watch Rock', 'Scene Veiled Hollin', ',as_bridge,', ',as_mem3,'),
        ('The Orrery', 'Scene Veiled CaedraVeiled', ',as_mem1,as_mem2,as_mem3,', ',as_inner,'),
        ('The Averted', 'Scene The Averted', ',as_inner,', ',averted,'),
        ('Caedra', 'Scene Person Caedra', ',averted,', ',caedra,'),
        ('Aeon Again', 'Scene Person AeonStars', ',caedra,', ',asteria_done,'),
        ('Way Home', 'Scene Current Home', ',asteria_done,', ',threshold,'),
    ],
    # The Long Gallery ends in the Observatory's court: the Two Commands, the table, Maren at the wall, the room's three
    # echoes and the answer are all there, within 60 m, so one ray stands over the court until the level is done.
    'L_Threshold': [
        ('Aeon', 'Scene Person AeonT', '', ',aeon_t,'),
        ("The Picket's Barricade", 'Scene Barricade Cable Power', ',aeon_t,', ',th_cut,'),
        ('The Earthward Dock', 'Scene Earthward Beacon', ',th_cut,', ',th_dock1,'),
        ('The Archeward Dock', 'Scene Archeward Beacon', ',th_cut,', ',th_dock2,'),
        ("The Mast's Lamp", 'Scene Mast Lamp', ',th_cut,', ',th_mast,'),
        ('The Observatory', 'Scene Sat With ReckoningOne', ',th_dock1,th_dock2,th_mast,', ',threshold_done,'),
        ('Way Home', 'Scene Current Home', ',threshold_done,', ',ardent,'),
    ],
    # The gate, the Forge, the tower's Crown and the Crucible stand over one spot (x 330 m): one ray, until the
    # Crucible stops. The Yard Draw's ray is over its source under the cell shed, where the quest sends her.
    'L_Ardent': [
        ('Commodore Marr', 'Scene Person MarrA', '', ',marr_a,'),
        ('The Rent', 'Scene Rent Road', ',marr_a,', ',ad_rent,'),
        ('The Pan Draw', 'Scene Pan Draw Valve', ',ad_rent,', ',ad_draw1,'),
        ('The Quarry Draw', 'Scene Quarry Draw Valve', ',ad_rent,', ',ad_draw2,'),
        ('The Yard Draw', 'Scene Yard Draw', ',ad_rent,', ',ad_draw3,'),
        ('The Kiln', 'Scene The Crucible', ',ad_draw1,ad_draw2,ad_draw3,', ',crucible,'),
        ('Calder', 'Scene Sat With Console', ',crucible,', ',kiln,'),
        ('Marr at the Gate', 'Scene Person MarrKiln', ',kiln,', ',ardent_done,'),
        ('Way Home', 'Scene Current Home', ',ardent_done,', ',aithra,'),
    ],
    # As at Ardent: the Eye's gate, the Spire's Crown and the Thunderhead share one ray; Sarel and the keystone, 5 m
    # apart in the Keeper's Room, another. The Chime Anchor's ray is over the anchor, where the quest sends her.
    'L_Aithra': [
        ('Vaelun', 'Scene Person VaelunAithra', '', ',vaelun_a,'),
        ('The Spate', 'Scene Old Bridge', ',vaelun_a,', ',ai_spate,'),
        ('The Cistern Anchor', 'Scene Cistern Tine', ',ai_spate,', ',ai_anchor1,'),
        ('The Theatre Anchor', 'Scene Theatre Tine', ',ai_spate,', ',ai_anchor2,'),
        ('The Chime Anchor', 'Scene Chime Anchor', ',ai_spate,', ',ai_anchor3,'),
        ('The Eye', 'Scene The Thunderhead', ',ai_anchor1,ai_anchor2,ai_anchor3,', ',thunderhead,'),
        ("The Keeper's Room", 'Scene Keystone', ',thunderhead,', ',mantle,'),
        ('Vaelun at the Gate', 'Scene Person VaelunOpen', ',mantle,', ',aithra_done,'),
        ('Way Home', 'Scene Current Home', ',aithra_done,', ',fallow,'),
    ],
    # The Cut is crossed on the tramway's knots (,fa_cut, once she is north of it): its ray is over the pier's knot.
    # The Bowl's Repeater is fed from the stage to the earthing post; its ray is over the stage, where the quest sends
    # her. The Adjutant's ray lights with the horns (QUEST_GATE): any Repeater still sounding keeps its own ray lit.
    # Roth's door and the Cipher Drum stand 4 m apart in the Assembly: one ray for both.
    'L_Fallow': [
        ('Cassian', 'Scene Person CassianFallow', '', ',cassian_f,'),
        ('The Cut', 'Scene Cut Knot Pier', ',cassian_f,', ',fa_cut,'),
        ('The Lido Repeater', 'Scene Lido Breaker', ',fa_cut,', ',fa_rep1,'),
        ('The Bowl Repeater', 'Scene Stage Feed', ',fa_cut,', ',fa_rep2,'),
        ('The Station Repeater', 'Scene Station Breaker', ',fa_cut,', ',fa_rep3,'),
        ('The Mast', 'Scene Crown', ',fa_cut,', ',fa_horns,'),
        ('The Adjutant', 'Scene The Adjutant', ',fa_horns,', ',adjutant,'),
        ('The Assembly', 'Scene Sat With Redoubt', ',adjutant,', ',cipher,'),
        ('Cassian at the Gate', 'Scene Person CassianQuiet', ',cipher,', ',fallow_done,'),
        ('Way Home', 'Scene Current Home', ',fallow_done,', ',eschatia,'),
    ],
    # The climb's ray is over Serith's seat on the Watch, its end (the rises are marked by the stair itself). The
    # Warder and the Keystone share one ray; the Stack's is over its hold, where the quest sends her.
    'L_Eschatia': [
        ('Aeon', 'Scene Person AeonEschatia', '', ',aeon_e,'),
        ('The Watch', 'Scene Sat With Watchseat', ',aeon_e,', ',es_asked,'),
        ('The Keystone Court', 'Scene Keystone Dial', ',es_asked,', ',es_key,'),
        ('The Stack', 'Scene Stack Hold', ',es_key,', ',es_bound3,'),
        ('The Tarn', 'Scene Tarn Dial', ',es_key,', ',es_bound2,'),
        ('The Hanging Bound', 'Scene Hanging Dial', ',es_key,', ',es_bound1,'),
        ('The Closing Stone', 'Scene Closing Stone', ',es_bound1,es_bound2,es_bound3,', ',pale,'),
        ('Aeon at the Landing', 'Scene Person AeonAfterE', ',pale,', ',eschatia_done,'),
        ('Way Home', 'Scene Current Home', ',eschatia_done,', ',mneme,'),
    ],
    # The last level has no way home. The Rift's ray is over the Vigil's span (,mn_over, once she is past it); the
    # Ward's over its hold, where the quest sends her; the Keel's climb ends on the Engine Deck at the Surety; the
    # Weight's three acts stand within 14 m of the Heart's seat. Years later the memorial and the Edge's current stand
    # 23 m apart. At the Edge (2 km up, so these rays rise from just under it) the stage, then "Go on": five places to
    # make a universe, each after the one before (the closing begins with the first).
    'L_Mneme': [
        ('Cassian', 'Scene Person CassianMneme', '', ',cassian_m,'),
        ('The Rift', 'Scene Rift Span', ',cassian_m,', ',mn_over,'),
        ('The Hold', 'Scene Hold Dial', ',mn_over,', ',mn_root1,'),
        ('The Ward', 'Scene Ward Hold', ',mn_over,', ',mn_root2,'),
        ('The Engine Deck', 'Scene The Surety', ',mn_root1,mn_root2,', ',surety,'),
        ('The Heart', 'Scene Sat With Heartseat', ',surety,', ',stay,'),
        ('Kairos', 'Scene Person KairosWitness', ',stay,', ',mneme_done,'),
        ('The Memorial', 'Scene Last Stone', ',after,', ',mn_stone,'),
        ('The Middle of the Ring', 'Scene Current Edge', ',mn_stone,', ',mn_edge,'),
        ('The Edge', 'Scene Sat With Edgeseat', ',mn_edge,', ',mn_shown,'),
    ] + [('Make %d' % k, 'Scene Make %d' % k, ',mn_made%d,' % (k - 1) if k > 1 else ',mn_shown,', ',mn_made%d,' % k) for k in range(1, 6)],
}


def _sub():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def ground(level):
    """The level's floor (cm) as a function of (x, y): its terrain, or the water where that is higher. None if the
    level's Ground cannot be read (then each ray stands SINK under its anchor)."""
    module, name = GROUND.get(level, ('physis_%s_level' % level[2:].lower(), 'Ground'))
    try:
        g = getattr(importlib.import_module(module), name)()
    except Exception as error:  # noqa: BLE001
        unreal.log_warning('Story rays: no ground for %s (%s)' % (level, error))
        return None
    water = getattr(g, 'water', None)
    if water is None:
        return g.at
    return lambda x, y: max(g.at(x, y), float(water) * 100.0)


def place(level):
    """Places LEVEL's story rays in the open level (see the module's docstring). Returns a report."""
    level = level.split('/')[-1].split('.')[0]   # '/Game/Levels/L_Grove' or 'L_Grove'
    steps = STEPS.get(level)
    if not steps:
        return {'level': level, 'placed': 0, 'note': 'no story steps for this level'}
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != '/Game/Levels/' + level:
        raise RuntimeError('story rays for %s refused: the open level is %s' % (level, world.get_path_name() if world else None))
    sub = _sub()
    actors = sub.get_all_level_actors()
    by_label, folder, removed = {}, None, []
    for actor in actors:
        label = actor.get_actor_label()
        if label.startswith(PREFIX) or label in REPLACES.get(level, ()):
            removed.append(label)
            sub.destroy_actor(actor)
            continue
        by_label.setdefault(label, actor)
        if folder is None and actor.get_class().get_name() == 'BP_DivinityRay_C':
            folder = str(actor.get_folder_path())
    folder = folder or level[2:] + '/Rays'
    ray_class = unreal.load_asset('/Game/Characters/Physis/Blueprints/BP_DivinityRay').generated_class()
    material = unreal.load_asset(LOOK.get(level, LOOK_DEFAULT))
    if material is None:
        raise RuntimeError('story ray look %s is missing' % LOOK.get(level, LOOK_DEFAULT))
    box = unreal.load_asset(CYLINDER).get_bounding_box()
    width = WIDTH.get(level, WIDTH_DEFAULT)
    floor = ground(level)
    placed, missing = [], []
    for title, anchor, need, done in steps:
        if isinstance(anchor, str):
            actor = by_label.get(anchor)
            if actor is None:
                missing.append(anchor)
                continue
            x, y, z = actor.get_actor_location().to_tuple()
        else:
            x, y, z = anchor
        foot = z - SINK if floor is None else min(floor(x, y) - 300.0, z - SINK)
        height = HEIGHT.get(level, HEIGHT_DEFAULT)
        if z - foot > .9 * height:
            # Out of reach of a ray from the ground (Mneme's Edge, 2 km up): it rises from just under its anchor.
            foot = z - SINK
        if level in CEILING:
            height = min(height, CEILING[level] - foot)
        sz, sxy = height / (box.max.z - box.min.z), width / (box.max.x - box.min.x)
        ray = sub.spawn_actor_from_class(ray_class, unreal.Vector(x, y, foot - box.min.z * sz))
        ray.set_actor_label(PREFIX + title)
        ray.set_folder_path(folder)
        ray.set_actor_scale3d(unreal.Vector(sxy, sxy, sz))
        for key, value in (('DoneToken', done), ('NeedToken', need), ('Kind', 3), ('Title', title)):
            ray.set_editor_property(key, value)
        part = ray.get_components_by_class(unreal.StaticMeshComponent)[0]
        for index in range(max(1, part.get_num_materials())):
            part.set_material(index, material)
        part.set_collision_profile_name('NoCollision')
        for key, value in (('cast_shadow', False), ('never_distance_cull', True), ('ld_max_draw_distance', 0.0),
                           ('allow_cull_distance_volume', False), ('translucency_sort_priority', 11), ('visible_in_ray_tracing', False),
                           ('hidden_in_scene_capture', True), ('receives_decals', False)):
            try:
                part.set_editor_property(key, value)
            except Exception as error:
                unreal.log_warning('Story ray %s: %s' % (key, error))
        placed.append((title, [round(x), round(y), round(foot)], need, done))
    return {'level': level, 'folder': folder, 'ground': floor is not None, 'placed': len(placed), 'rays': placed, 'missing': missing,
            'removed': removed}
