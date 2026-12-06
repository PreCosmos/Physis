"""Hints at the quests' obstacles (author, 2026-12-04: "Please check all levels that all hints for side quests and quests
are properly and completely given").

The audit (Saved/QuestHints: dump_all.sh reads every level, analyze.py writes a fact sheet per level, gates.py lists the
ability gates with no hint that explains them; GAME_ROADMAP.md "Quest hints (2026-12-04)") held every gate a main or side
quest leads through against the levels' own convention: a hint strip (BP_TutorialTrigger) where the level first asks
for an ability, in the form "<what it is>. <Ability>: <key> / |LB|     <what to do>", and scan tags on the obstacles.
Where a quest can bring her to a gate first with nothing at it, this module adds:

  strip  a hint strip; its box (600 x 600 x 400 cm at scale 1) stands on the floor under the given point
  tag    a copy of a scan the level already has (the same title and text, so it is the same Logbook entry and voice):
         the Conclave's AL Barricade, the Center's Thorn Barrier

Found and added (each a quest could reach first with no hint at it):
  Center     the Temple stair's two thorns: Thorn Barrier tags (as Thornveil's)
  Conclave   the AL barricades ringing the Reservoir Pylon (the pylons go in any order, and the only AL Barricade scan
             was on the Terraces): a strip and four tags; the ring round Ilex's workshop: four tags
  Threshold  the Mast (any order with the docks): its burned stair (Trace Reading) and the Cordon's lattice above;
             the First Night's log-plates (Settle, Dissonance, Trace Reading in one room)
  Asteria    Corrah and Hollin, Veiled (any order with the Moon Pools, where the only Sit With strip was)
  Ardent     the Pan Draw's barricade (its Settle strip stood at the Kiln tower, the end of the level)
  Fallow     the Mast (any order with the Repeaters, whose strips teach each ability)
  Mneme      no ability strips at all: the Rift (gantry, span), the Hold (gangway, lattice, barricade), the Ward (walk;
             the light and the hold), the Edge (Sit With: the quest still said "step into it"), the Fulmar (the
             side quest names it; the map does not)

place(level) runs in the editor with that level open. Every level's scenario calls it after its story rays, and
Saved/QuestHints/apply.sh puts the hints into the saved levels without a scenario run. It removes its own earlier
actors (labels starting 'Scene Tutorial Hint ' and 'Scene Story Hint ') first, so it can run again.
"""
import math

import unreal

STRIP = 'Scene Tutorial Hint '
TAG = 'Scene Story Hint '
STRIP_UP = 160.0     # a strip's centre over the floor, as the levels' own
TAG_UP = 250.0       # a tag's height over the floor, as Thornveil's

SETTLE = 'Settle: V / |LB|'
TRACE = 'Trace Reading: T / |LB|'
WEAVE = 'Reweave: B / |LB|'
STEP = 'Light Step: X / |LB|'
NOTE = 'Dissonance: C / |LB|'
LINK = 'Resonance Link: G / |LB|'
SIT = 'Sit With: H / |LB|'
GAP = '     '


def _around(key, centre, radius, title, z, bearings=(45, 135, 225, 315)):
    """Tags round a ring (cm): bearing 0 is north (+x), 90 east (+y)."""
    rows = []
    for k, bearing in enumerate(bearings):
        a = math.radians(bearing)
        rows.append(('tag', '%s %d' % (key, k), (centre[0] + math.cos(a) * radius, centre[1] + math.sin(a) * radius, z), title))
    return rows


# Rows: ('strip', key, (x, y, z near the floor) cm, (scale x, y, z), text[, 'deck']) or ('tag', key, (x, y, z near the floor), scan title).
# 'deck': z is the floor itself (a deck, a pier, the Edge: a mesh over the terrain).
# The floor: a trace straight down from 2.5 m over the given z, else the level's terrain within 4 m of it, else z itself.
HINTS = {
    'L_CenterOfTheUniverse': [
        ('tag', 'Temple Thorn 0', (70850.0, -450.0, 3360.0), 'Thorn Barrier'),
        ('tag', 'Temple Thorn 1', (70850.0, 450.0, 3360.0), 'Thorn Barrier'),
    ],
    'L_Conclave': [
        ('strip', 'Island Barricades', (6000.0, 4500.0, 260.0), (4.5, 4.5, 1.0),
         'The swarm\'s barricades wall the pylon in. ' + SETTLE + GAP + 'Stand close to one and Settle: it remembers it was only ever energy.'),
    ] + _around('Island Barricade', (6000.0, 4500.0), 1000.0, 'AL Barricade', 260.0)
      + _around('Ilex Barricade', (-2373.0, 18924.0), 1750.0, 'AL Barricade', 3049.0),
    'L_Threshold': [
        ('strip', 'Mast Stair', (23100.0, 26900.0, 4800.0), (1.5, 1.5, 1.0),
         'The Mast\'s stair burned in the first battle. ' + TRACE + GAP + 'What stood here bears your weight while you read. Higher up, '
         + STEP + GAP + 'takes you through the Cordon\'s lattice.'),
        ('strip', 'Log-plates', (-31650.0, 27200.0, 3380.0), (1.2, 3.6, 1.0),
         'The First Night\'s log-plates. ' + SETTLE + GAP + 'opens the Picket\'s barricade. ' + NOTE + GAP + 'thins the Cordon\'s ward. '
         + TRACE + GAP + 'finds the shelf that stands only in the past.'),
    ],
    'L_Asteria': [
        ('strip', 'Veiled Corrah', (6800.0, 28700.0, 5043.0), (1.0, 1.0, 1.0), 'The Veiled wake when you have sat with them long enough. ' + SIT),
        ('strip', 'Veiled Hollin', (26600.0, 32200.0, 6923.0), (1.0, 1.0, 1.0), 'The Veiled wake when you have sat with them long enough. ' + SIT),
    ],
    'L_Ardent': [
        ('strip', 'Pan Valve', (-1000.0, -18450.0, 3000.0), (1.0, 0.5, 1.0),
         'The Kiln Guard\'s barricade. ' + SETTLE + GAP + 'Settle dissolves it, for 10 Divinity.', 'deck'),
    ],
    'L_Fallow': [
        ('strip', 'Mast', (15200.0, -17600.0, 3100.0), (1.5, 1.5, 1.0),
         'The Mast\'s stair, gallery by gallery. ' + SETTLE + GAP + 'the Order\'s barricade. ' + TRACE + GAP
         + 'the flight that stands only in the past. ' + STEP + GAP + 'the lattice. ' + NOTE + GAP + 'the carrier. ' + LINK + GAP + 'the knot above.'),
    ],
    'L_Mneme': [
        ('strip', 'Rift Gantry', (-31750.0, 0.0, 2000.0), (0.6, 3.0, 1.0),
         'The survey\'s gantry stands only in the past. ' + TRACE + GAP + 'What stood here bears your weight while you read.'),
        ('strip', 'Rift Span', (-29900.0, 0.0, 2000.0), (0.5, 1.2, 1.0),
         'The Vigil\'s span lies unwoven. ' + WEAVE + GAP + 'Look at its turning pieces, and it remembers its shape.', 'deck'),
        ('strip', 'Hold Gangway', (-4000.0, 27000.0, 3400.0), (2.4, 0.6, 1.0),
         'The Petrel\'s gangway stands only in the past. ' + TRACE + GAP + 'What stood here bears your weight while you read.'),
        ('strip', 'Hold Lattice', (-4000.0, 29450.0, 3400.0), (2.4, 0.5, 1.0), 'The Watch\'s lattice. ' + STEP + GAP + 'Step through it as light.', 'deck'),
        ('strip', 'Hold Barricade', (-4000.0, 30850.0, 3400.0), (2.4, 0.5, 1.0),
         'The Order\'s barricade over the dial. ' + SETTLE + GAP + 'Settle dissolves it, for 10 Divinity.', 'deck'),
        ('strip', 'Mirror Walk', (-4000.0, -26500.0, 2600.0), (2.4, 0.6, 1.0),
         'The Vigil\'s walk to the islet lies unwoven. ' + WEAVE + GAP + 'Look at its turning pieces, and it remembers its shape.'),
        ('strip', 'Ward', (-4000.0, -28800.0, 2600.0), (1.2, 1.0, 1.0),
         'The Stay\'s light round the lens. ' + NOTE + GAP + 'Hold a note of your own: the light breaks under it. Then ' + LINK + GAP
         + 'Carry the Ward\'s hold by the hung stone into the Ringstone on the rim.', 'deck'),
        ('strip', 'Edge', (5300.0, 0.0, 200000.0), (0.5, 2.5, 1.0), 'They are waiting at the edge. ' + SIT + GAP + 'Sit in front of them, and stay.', 'deck'),
        ('strip', 'Fulmar', (-15000.0, 12400.0, 2149.0), (1.5, 1.5, 1.0),
         'The Fulmar. ' + TRACE + GAP + 'Her signals room remembers the last four minutes.'),
    ],
}


def _sub():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _floor(world, ground, x, y, z, tag=False):
    """The floor under (x, y) near z (cm): the first thing she could stand on straight down from 2.5 m over z, else
    the level's terrain (or water) when it lies within 4 m of z, else z itself. Returns (floor, how)."""
    try:
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z + 250.0), unreal.Vector(x, y, z - 2500.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if hit is not None:
            t = hit.to_tuple()        # HitResult: blocking_hit, initial_overlap, time, distance, location, ...
            if t[0]:
                return t[4].z, 'trace'
    except Exception as error:  # noqa: BLE001
        unreal.log_warning('Quest hints: trace failed (%s)' % error)
    if ground is not None:
        g = ground(x, y)
        if abs(g - z) <= 400.0 or (tag and g > z):
            return g, 'terrain %d' % round(g)        # a tag never stands under the ground of a slope
        return z, 'given (terrain %d is %d m off)' % (round(g), round((g - z) / 100.0))
    return z, 'given'


def place(level):
    """Places LEVEL's quest hints in the open level (see the module's docstring). Returns a report."""
    level = level.split('/')[-1].split('.')[0]
    rows = HINTS.get(level)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0] != '/Game/Levels/' + level:
        raise RuntimeError('quest hints for %s refused: the open level is %s' % (level, world.get_path_name() if world else None))
    sub = _sub()
    removed, strip_folder, scans = [], None, {}
    for actor in sub.get_all_level_actors():
        label = actor.get_actor_label()
        if label.startswith((STRIP, TAG)):
            removed.append(label)
            sub.destroy_actor(actor)
            continue
        name = actor.get_class().get_name()
        if name == 'BP_TutorialTrigger_C' and strip_folder is None:
            strip_folder = str(actor.get_folder_path())
        elif name == 'BP_ScanTarget_C':
            scans.setdefault(str(actor.get_editor_property('ScanTitle')), actor)
    if not rows:
        return {'level': level, 'placed': 0, 'removed': removed, 'note': 'no quest hints for this level'}
    import physis_aaa_tools
    strip_class = unreal.load_asset('/Game/Characters/Physis/Blueprints/BP_TutorialTrigger').generated_class()
    import physis_story_rays
    ground = physis_story_rays.ground(level)
    placed, problems = [], []
    for row in rows:
        kind, key, (x, y, z) = row[0], row[1], row[2]
        floor, how = (z, 'deck') if row[-1] == 'deck' else _floor(world, ground, x, y, z, kind == 'tag')
        if abs(floor - z) > 400.0 and kind != 'tag':
            problems.append('%s %s: the floor found (%d, %s) is far from z %d' % (kind, key, floor, how, z))
            floor = z
        if kind == 'strip':
            scale, text = row[3], row[4]
            actor = sub.spawn_actor_from_class(strip_class, unreal.Vector(x, y, floor + STRIP_UP))
            actor.set_actor_label(STRIP + key)
            actor.set_actor_scale3d(unreal.Vector(*scale))
            actor.set_editor_property('Message', physis_aaa_tools.wrap_text(text))
            actor.set_folder_path(strip_folder or level[2:] + 'Scene/Tutorial')
        else:
            source = scans.get(row[3])
            if source is None:
                problems.append('tag %s: the level has no scan titled %r' % (key, row[3]))
                continue
            # A new scan target with the source's scan (duplicate_actor crashes a headless editor), hidden in play
            # like every scan target (physis_gameplay_tools.hide_scan): Divinity Sense shows it.
            actor = sub.spawn_actor_from_class(source.get_class(), unreal.Vector(x, y, floor + TAG_UP))
            for name in ('ScanText', 'ScanCategory', 'ScanTitle', 'ScanImportant', 'ScanDone'):
                try:
                    actor.set_editor_property(name, source.get_editor_property(name))
                except Exception:  # noqa: BLE001 (not every scan target has every property)
                    pass
            actor.set_actor_scale3d(source.get_actor_scale3d())
            actor.set_actor_hidden_in_game(True)
            actor.set_actor_enable_collision(False)
            actor.set_actor_label(TAG + key)
            actor.set_folder_path(str(source.get_folder_path()))
        placed.append((kind, key, [round(x), round(y), round(floor)], how))
    return {'level': level, 'placed': len(placed), 'hints': placed, 'removed': removed, 'problems': problems}
