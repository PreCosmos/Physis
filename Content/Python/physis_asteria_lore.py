"""Text for level 9, Asteria, the City of Hidden Stars, on Arche. Divinity's scans, the people's conversations, the Veiled,
the Night Within's memories, the spoken final stage, enemies, tutorials and quest messages. Voices come from
Tools/build_physis_voice.py --asteria. Places are plan metres (physis_asteria_plan: x north, y east); a z of None puts a
scan marker 1.5 m above the ground, a number is centimetres.

Conversations (PEOPLE) work as in every level: a person appears while their Show token is held (or always, '') and until
their Hide token is held; a greeting, then topics, then Leave.

The Veiled (VEILED) are First Ones the Shroud caught where they stood, looking up. Sitting with one for its Hold wakes
them (BP_Stilled, Morrow's): what Physis sees (narration) and what they say (speech, voiced as "Talk <key> 0") show
together, and they give their token. The Night Within's memories (MEMORIES) are sat with in the same way. The spoken
final stage (STAGE) plays line by line while she sits with the kneeling Averted; Caedra's lines are voiced
("Talk CaedraStage <k>"), the narration is not.

All of this is new writing for the author to review (GAME_ROADMAP.md "Level 9").
In-game text names actions, not keys; only the tutorial strips show inputs.
"""
import physis_asteria_plan as plan

# ---------------------------------------------------------------- Divinity's scans

# Category, title, text, (x, y, z or None), important.
ASTERIA_SCANS = (
    # Places.
    ('Rooms', 'The Moon Gate', 'Divinity speaks. Asteria, on Arche: the night side, where the sun has never risen. The gate where pilgrims came in to see the sky. The current that carried you here returns to the Center from this pool. This is a Still Point.', (-494, 10, None), True),
    ('Rooms', 'The Lamplit Way', 'Divinity speaks. Lamps all along the way, and not one of them lit. The First Ones of Asteria kept their lights low so the sky would stay dark enough to read, and counted their nights by the moon\'s crossings. Now there is no sky.', (-420, 30, None), True),
    ('Rooms', 'The House of Lamps', 'Divinity speaks. The lamp-makers\' hall, and the one place in the city where lamps still burn: small, hooded, ice blue. Aeon is here, and two of the Serene who stayed.', (-296, 4, None), True),
    ('Rooms', 'The Moon Rift', 'Divinity speaks. A crack in the crater\'s floor, from wall to wall, older than the city. The Moonbridge crossed it here. The Vigil unwove it themselves the night the ships came, without the Lens, and the Shroud\'s dark stands at its far end.', (-166, 30, None), True),
    ('Rooms', 'The Star Market', 'Divinity speaks. The market where Asteria\'s ways part: west to the Moon Pools, east to the Lantern Galleries and the Watch Rock, north up the Night Road to the Orrery.', (-70, 12, None), True),
    ('Rooms', 'The Moon Pools', 'Divinity speaks. Still water stepping down to the crater\'s wall, kept still so it would hold the stars. The far pool is deep. Someone stands on its island, wrapped in the dark.', (-10, -190, None), True),
    ('Rooms', 'The Lantern Galleries', 'Divinity speaks. Colonnades round a court where the lamp-makers worked. The Shroud has closed every way in with its dark. In the court a lamp-maker stands at her bench, her lantern held up, unlit.', (0, 190, None), True),
    ('Rooms', 'The Watch Rock', 'Divinity speaks. A rock in the north-east where the oldest star-readers kept their watch. Its stair was unwoven with the bridge. An old one stands at the top, facing the Orrery, his head raised.', (190, 260, None), True),
    ('Rooms', 'The Night Road', 'Divinity speaks. The way pilgrims climbed to the Orrery with their lamps hooded, under its arches. The Shroud lies across it four times. The Night Ward keep it.', (250, -10, None), True),
    ('Rooms', 'The Orrery of Asteria', 'Divinity speaks. The First Ones\' great observatory, ten thousand years old, and the Vigil\'s Shroud folded over its dome like black wings. One of the Vigil stands before its door with her staff, wrapped in the dark, her head raised. The dark over the city begins where she stands.', (420, 20, None), True),
    ('Rooms', 'The Hall of Charts', 'Divinity speaks. Where Asteria kept its maps of the sky: three star-stones before the door, each sealed in the Shroud\'s dark. A Siegeframe walks before it.', (-330, 256, None), True),
    # Story.
    ('Story', 'The Shroud', 'Divinity speaks. The Vigil\'s engine on the Orrery, as old as its dome, made to hide the city\'s sky if the city ever had to hide. It draws the dark down over Asteria so that nothing beyond Arche can find it: no ship, no star. Only the moon, which is Arche\'s own, still comes through. Caedra, Star-warden of the Vigil, woke it eleven years ago, the night the first human warships crossed Arche\'s sky, before that night was out.', (306, 3, None), True),
    ('Story', 'Umbra', 'Divinity speaks. Where the Shroud is strongest its dark stands up out of the air: walls and veils of it, with the Vigil\'s violet deep inside like sparks. Nothing passes it. A note of your own, held inside it, thins it for as long as you hold it.', (-135, 18, 4390), True),
    ('Story', 'The Veiled', 'Divinity speaks. First Ones of Asteria who were looking up when the stars went out, wrapped in the dark where they stood. They are alive. They are still looking up. That is the trouble.', (64, -282, None), True),
    ('Story', 'Ysel', 'Divinity speaks. A star-reader of the Serene, and Caedra\'s bond. The First Ones had struck first, far from here, and the human ships that came in answer were the first this sky had seen. She was on the Orrery\'s roof that night, reading their lights. A ship took the Orrery for a weapon, and fired once. Everything here was done for her.', (432, -20, None), True),
    ('Story', 'A Hardened Door', 'Divinity speaks. The Orrery is shut from inside, and what shuts it is a person. Your note cannot thin that. You cannot weave it back or read it into the past. You learned at Morrow what this kind of door wants.', (410, 30, None), True),
    ('Story', 'The Night Ward', 'Divinity speaks. AL, tools without will, set by the Vigil to keep the Shroud and the Orrery. They were told to keep the dark, and they have kept it for eleven years without once asking why.', (-40, 20, None), True),
    # Items.
    ('Items', 'Night Cache', 'Divinity speaks. A stone split and filled for pilgrims, against a long night. Walk into it to take what it holds. There are others in the city.', (-470, -8, None), True),
    ('Items', 'Divinity Current', 'Divinity speaks. A current of Divinity between Arche and the Center. Step into its light and it will carry you across.', (-504, -6, None), True),
    ('Items', 'Wend\'s Lens', 'Divinity speaks. A ground crystal lens in a silver ring. Wend, at the House of Lamps, left it on the Watch Rock. Walk into it to take it.', (270, 318, None), False),
    ('Items', 'The Shroud\'s Heart', 'Divinity speaks. A Health Augmentation, left at the Orrery\'s foot when the Shroud let go: the core that held the dark, holding nothing now. Walk into it: one more Health Tank, and you are fully healed.', (430, -30, None), False),
    ('Items', 'The First Chart', 'Divinity speaks. The oldest map of Asteria\'s sky, cut in stone before the Orrery had its dome, kept in the Hall of Charts. Walk into it to take what it holds.', (-330, 290, None), False),
    # The Night Within.
    ('Rooms', 'The Night Within', 'Divinity speaks. The reading room at the Orrery\'s foot, as Caedra keeps it. The table is laid for two readers. Only one reading was ever finished.', (plan.STUDY[0] - 4.0, plan.STUDY[1] + 2.0, None), True),
)

# What each kind of lock is (Logbook entries without a marker of their own).
ASTERIA_GATES = (
    ('Items', 'Sealed Vault', 'Divinity speaks. A vault sealed with a lock you can open now. Use what opens it within reach.'),
)

# Enemies by level: mesh, health, scale, hover height (cm), Logbook entry, EnemyKind (0 plain, 1 turns light blows,
# 3 fast, 4 its face turns every blow). 1-6 the Night Ward (the Conclave's AL); 8-13 Arche's own animals (the Arche
# scenario's pack() puts them in the loose packs); 7, 14, 15 Caedra's grief in the Night Within: living, in the game's
# sense (they scatter and gather again), with the animals' way of fighting (physis_asteria_scenario.ANIMALS).
ASTERIA_ENEMIES = {
    1: ('SM_CE_ALMite', 5, 1.0, 130, ('Enemies', 'Night Mite', 'Level 1. The smallest AL of the Night Ward. Quick, and never alone. Five health.'), 3),
    2: ('SM_CE_ALLancer', 9, 1.0, 160, ('Enemies', 'Night Lancer', 'Level 2. An AL that holds its distance in the dark and fires long volleys. Its red lights give it away. Nine health.'), 0),
    3: ('SM_CE_ALBulwark', 16, 1.0, 180, ('Enemies', 'Night Bulwark', 'Level 3. A heavy AL plated against the blade. Light blows glance off it: strike heavy, Settle it, or tether it to something softer. Sixteen health.'), 1),
    4: ('SM_CE_EchoHunter', 20, 1.0, 200, ('Enemies', 'Night Hunter', 'Level 4. Fast, and it never stays put. Light Step through its volleys and strike as it turns. Twenty health.'), 3),
    5: ('SM_CE_ALReaver', 26, 1.0, 210, ('Enemies', 'Night Reaver', 'Level 4. The Night Ward\'s guard, set over the Veiled so that nobody wakes them. Hold your note and its volleys go out before they reach you. Twenty-six health. It is guarded. The blue ring beneath it asks for Dissonance: bring it inside your Dissonance, then strike before the ring returns.'), 0),
    6: ('SM_CE_ALSiegeframe', 60, 1.0, 360, ('Enemies', 'Night Siegeframe', 'Level 5, end-game. It walks before the Hall of Charts. Nobody has told it the sky stopped being written down. You do not have to fight it. Sixty health. It is guarded. The green ring beneath it asks for Resonance Link: link it, then strike before the ring returns.'), 0),
    7: ('SM_YE_Averted', 160, 1.0, 560, ('Enemies', 'The Averted', 'Boss. Caedra\'s grief, its hands over its face so it will never have to look up. It will not be argued with: fight it until it stops, then sit with it. One hundred and sixty health. It is guarded, and no blade or shot will mark it. The rose ring beneath it asks for Sit With: sit close to it for a moment, then strike before the ring returns.'), 0),
    8: ('SM_AE_Mote', 4, 1.0, 140, ('Enemies', 'Night Mote', 'Level 1. A small air-swimmer of Arche, nearly invisible in the dark. The Shroud has made it frantic. Strike it and it scatters like sparks off a flint. Four health.'), 3),
    9: ('SM_AE_Medusa', 9, 1.0, 190, ('Enemies', 'Night Medusa', 'Level 2. A drifting bell with long tendrils, pale in the moonlight. When it tips back and calls, it is about to lash: step out of its reach, or parry. Nine health.'), 0),
    10: ('SM_AE_Shellback', 18, 1.0, 170, ('Enemies', 'Night Shellback', 'Level 3. A grazer in a grown shell, cropping the night grass by feel. Its shell turns light blows: strike heavy, Settle it, or tether it to something softer. Eighteen health.'), 1),
    11: ('SM_AE_Ray', 20, 1.0, 230, ('Enemies', 'Night Ray', 'Level 4. A wing with a whip of a tail, hunting the Motes above the dark roads. When it banks and calls, step aside from the whip, then strike as it turns. Twenty health.'), 3),
    12: ('SM_AE_Stalker', 28, 1.0, 220, ('Enemies', 'Night Stalker', 'Level 4. A hunter that keeps a territory, east of the Night Road. Parry it, and strike while it recovers. Twenty-eight health. It is guarded. The pale ring beneath it asks for Settle: Settle close to it, then strike before the ring returns.'), 0),
    13: ('SM_AE_Leviathan', 70, 1.0, 620, ('Enemies', 'Night Leviathan', 'Level 5, end-game. One of Arche\'s oldest animals, circling the Hall of Charts in the dark. You do not have to fight it. Seventy health. It is guarded. The silver ring beneath it asks for Trace Reading: read its trace, and strike while your reading lasts.'), 0),
    14: ('SM_YE_Unseeing', 6, 1.0, 150, ('Enemies', 'Unseeing', 'Level 2. Grief, given the Shroud\'s dark. Its hands are over its face. It comes in close and lashes, then draws back. Strike it and it comes apart into the dark. Six health.'), 3),
    15: ('SM_YE_Mourner', 18, 1.0, 260, ('Enemies', 'Veiled Mourner', 'Level 3. A tall shape of the dark under a crown of slivers. When it rears back it is about to strike: step out of its reach. Eighteen health.'), 0),
}

# ---------------------------------------------------------------- quests

QUEST_ARRIVE = 'Follow the Lamplit Way to the House of Lamps'
QUEST_BRIDGE = 'Reweave the Moonbridge over the Rift, and hold a note to pass the dark at its far end'
QUEST_THREE = 'Find the three who loved Ysel best, Veiled in the city: at the Moon Pools, in the Lantern Galleries and on the Watch Rock'
QUEST_ORRERY = 'You carry all three memories. Climb the Night Road to the Orrery, and sit with Caedra'
QUEST_COURT = 'The Orrery\'s court. Caedra stands before the door: sit with her, carrying all three memories'
QUEST_WITHIN = 'Go up through the Night Within to the roof as she remembers it'
QUEST_AVERTED = 'The Averted waits where the night fell. Fight it until it stops'
QUEST_SIT = 'Sit with the Averted'
QUEST_CAEDRA = 'Speak to Caedra before the Orrery'
QUEST_AEON = 'Return to Aeon at the House of Lamps'
QUEST_DONE = 'Walk the city under the stars, or return to the Center from the Moon Gate'
# Set once by the Center's sanctum current to Asteria when it opens (the Unrisen sat with, Asteria not yet visited).
QUEST_CURRENT = 'A new Divinity current has opened in the sanctum. Step into it to follow it to Arche'

# ---------------------------------------------------------------- people

H = (plan.HOUSE[0] + 10.0, plan.HOUSE[1] + 2.0)      # before the House of Lamps' door
CAEDRA_SPOT = (plan.CAEDRA[0] - 2.0, plan.CAEDRA[1] + 6.0)
ITHRIL_SPOT = (plan.HOUSE[0] + 14.0, plan.HOUSE[1] + 14.0)
WEND_SPOT = (plan.HOUSE[0] + 8.0, plan.HOUSE[1] - 14.0)

# Keys must be unique across every level: BP_NPC's ,met_<Key>, token is global, and a later person with the same key
# skips their greeting and reward (Arche's and Hesper's AeonDone took Asteria's ending, 2026-11-21).
CAEDRA_VOICE = 'bf_emma'      # her own (bf_alice is Commodore Marr's, and both sit at the Threshold's table)

PEOPLE = (
    # Aeon, eldest of the Serene.
    ('AeonA', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', H, 200, '', ',as_aeonwait,',
     ('You came. Good. I did not want to have to ask the current twice. This is Asteria. The sky was its whole work.',
      'Eleven years ago, in the war\'s first season, human ships crossed our sky for the first time. We had struck their ships first. That same night Caedra of the Vigil woke the Shroud over the city. No ship has found Asteria since. No one in Asteria has seen a star.',
      'I have asked the Shroud to lift. I have sung against it. It does not hear me. It is bound to her, and she has not heard anything since Ysel.',
      'They tell me that on Earth you knelt by a mother who could not move, and stayed. I think this is the same door. But first you must reach her. The Moonbridge was unwoven, and the dark stands across its far end. You know how to weave the one back and thin the other.'),
     (('Who is Caedra?', ('The Vigil\'s Star-warden. She kept the Orrery\'s instruments, and she did not believe in anything she could not measure. Except Ysel.',)),
      ('Who was Ysel?', ('A star-reader of the Serene. Caedra\'s bond: the one she had chosen, and who had chosen her. She was on the Orrery\'s roof that night, reading the ships\' lights. One of them fired at the Orrery. Once.',)),
      ('The Reckoning?', ('Vaelun has promised to come and disagree. The table needs one more of the Vigil: one who lost someone to the ships and can still look up. Caedra was the best of them. Let us see if she still can.',))),
     ',aeon_a,', '', {}),
    ('AeonThree', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', H, 200, ',as_aeonwait,', ',averted,',
     ('Three of the Veiled loved Ysel best. Ithe, her student, at the Moon Pools. Corrah, who made her lamps, in the Galleries. Hollin, who taught her to read the sky, on the Watch Rock.',
      'Caedra will not let anyone near who does not carry Ysel with them. Sit with the three. Take what they give you up to the Orrery.'),
     (('Will it be enough?', ('It never is. Not enough is not the same as nothing.',)),),
     '', '', {}),
    ('AeonStars', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', H, 200, ',caedra,', '',
     ('I was standing in the doorway when it lifted. I have lived nine thousand years, and I had forgotten there were so many.',
      'The lamp-makers are lighting every lamp in the city. They are not even trying to be careful.',
      'Caedra will come down to the House. I have put out a chair for her.',
      'Take this. It was Ysel\'s: the ring from her first glass. She would have wanted it to see something.'),
     (('What now?', ('Now there is one more chair at the table. Not a willing one. A present one. Vaelun will argue. Caedra will look. It is a start.',)),
      ('Ysel.', ('She would have laughed at us, all standing in the street with our heads back. She would have been standing with us.',))),
     ',as_ring,', QUEST_DONE, {'divinity': 60, 'heal': True, 'note': 'Ysel\'s ring. 60 Divinity, and you are fully healed.'}),
    # Ithril, Ysel's sister, keeper of the Hall of Charts.
    ('IthrilA', 'Ithril', 'SM_AP_Serene0', 'af_kore', 'firstone', ITHRIL_SPOT, 250, '', ',as_stones,',
     ('I am Ithril. Ysel was my sister. I kept the Hall of Charts, where we wrote down everything the sky ever did.',
      'When the Shroud fell its dark sealed the Hall\'s three star-stones, and the Hall will not open without them. Eleven years of sky, unwritten. I would like the maps to be there when the sky comes back.',
      'It is east of here. Go back down the Lamplit Way to the old houses, and take the lane that turns east between them. Hold your note on each stone.'),
     (('Do you blame Caedra?', ('Every night. And every night I remember she was the one on the stair, running up, when it happened. I was asleep.',)),),
     ',ithril,', '', {}),
    ('IthrilThanks', 'Ithril', 'SM_AP_Serene0', 'af_kore', 'firstone', ITHRIL_SPOT, 250, ',as_stones,', '',
     ('The Hall is open. I went in and stood among the charts and did not read a single one. I just stood.',
      'Here: a sight off Ysel\'s best instrument. She split double stars with it. Somebody should be looking through it.'),
     (), ',as_sight,', '', {'divinity': 40, 'note': 'Ysel\'s sight. 40 Divinity.'}),
    # Wend, the lens-grinder.
    ('WendA', 'Wend', 'SM_AP_Serene1', 'am_michael', 'firstone', WEND_SPOT, 120, '', ',as_wendgone,',
     ('Wend. I grind lenses. Ground them. Nobody wants a lens in a city with nothing to look at.',
      'I took my best one up the Watch Rock the night it happened, to look at the ships. Then the stair came apart under me and I ran. The lens is still up there. So is old Hollin.',
      'If you go up, bring it down? I would like to have it ready.'),
     (('Ready for what?', ('For when there is something to look at. I have been ready for eleven years. It is a very tiring thing to be.',)),),
     ',wend,', '', {}),
    ('WendThanks', 'Wend', 'SM_AP_Serene1', 'am_michael', 'firstone', WEND_SPOT, 120, ',lens,', '',
     ('Not a scratch. I knew it would not have a scratch. Nothing up there moves.',
      'Take this: the first lens I ever ground true. It is no use to anyone but me. I would like you to have it anyway.'),
     (), ',as_firstlens,', '', {'divinity': 40, 'note': 'Wend\'s first lens. 40 Divinity.'}),
    # Wend once the stars are out, if she never brought the lens down (WendA hides at ,as_wendgone,: the lens found, or the stars out).
    ('WendStars', 'Wend', 'SM_AP_Serene1', 'am_michael', 'firstone', WEND_SPOT, 120, ',averted,', ',lens,',
     ('Look at it. Eleven years ready, and my best lens is still up on the Watch Rock. Bring it down? I would like to look tonight.',),
     (), ',wend,', '', {}),
    # Caedra, Star-warden of the Vigil, in person, once the Averted has been sat with.
    ('Caedra', 'Caedra', 'SM_YP_Caedra', CAEDRA_VOICE, 'firstone', CAEDRA_SPOT, 160, ',averted,', '',
     ('There are so many. I had them all in the instruments, every one, catalogued. I had never looked at them.',
      'I was on the stair when the ship fired. I woke the Shroud so that nobody else would see what she saw, and love it, and die of it.',
      'The Orrery is open. The Shroud left its heart at the foot of the tower. Take it. Then tell Aeon I am coming down. I would like to sit in a lit room for a while.'),
     (('What will you do?', ('Go up to the roof first, and look, with my own eyes this time. Then down.',)),
      ('The Reckoning.', ('Aeon has asked. I have not said no. That is new.',))),
     ',caedra,', QUEST_AEON, {'note': 'Caedra opens the Orrery to you.'}),
)

# ---------------------------------------------------------------- the Veiled

# (key, name, mesh, (x, y), yaw, voice, kind, narration, speech, after, token, need, denied)
#   narration: what Physis sees as they wake; speech: what they say (voiced); after: a line of what it means (or '')
#   need: a token they wait for before they can be reached (or ''), and what sitting with them says until then
VEILED = (
    ('Ithe', 'Ithe, the student', 'SM_YP_Veiled0', plan.ISLAND, 38, 'af_sky', 'firstone',
     'Physis kneels on the island beside Ithe and stays. After a long while the dark slides off her like water.',
     'She used to count them out loud for me, every one she could name, until I fell asleep. I never once heard the end of the count. ... I think I would like to hear the end of it.',
     'A memory of Ysel: counting the stars aloud to her student until she fell asleep.', ',as_mem1,', '', ''),
    ('Corrah', 'Corrah, the lamp-maker', 'SM_YP_Veiled1', (plan.COURT[0] + 2.0, plan.COURT[1] + 1.0), -36, 'bf_isabella', 'firstone',
     'Physis kneels by the bench in the court beside Corrah, and stays. The lantern in her hand has not been lit in eleven years.',
     'She asked me for a lamp so small it would light only the page, and leave her the sky. I made it for her the week before. It was the best thing I ever made. It was on the roof with her.',
     'A memory of Ysel: the small lamp Corrah made her, that lit only the page.', ',as_mem2,', '', ''),
    ('Hollin', 'Hollin, the old star-reader', 'SM_YP_Veiled2', plan.HOLLIN, -58, 'bm_fable', 'firstone',
     'Physis kneels beside Hollin at the top of the Watch Rock, and stays. He is still facing the Orrery.',
     'The speaking stone on the roof answered to this rock. I heard her that night. She said: Caedra, come up. Come and look. They are beautiful. She was talking about the ships. ... She would have said that about anything that shone.',
     'A memory of Ysel: what she said from the roof.', ',as_mem3,', '', ''),
    ('CaedraVeiled', 'Caedra, Star-warden of the Vigil', 'SM_YP_Veiled3', plan.CAEDRA, 180, CAEDRA_VOICE, 'firstone',
     'Physis kneels beside Caedra and stays. She has brought the three of them: the counting, the small lamp, the voice from the roof. Caedra\'s head does not move. The dark around her opens, and takes Physis in.',
     '',
     '', ',as_inner,', ',as_mems,',
     'Caedra stands before the Orrery with her staff, her head raised to nothing, wrapped in the dark. Physis kneels beside her and stays, and the dark does not answer. Caedra has shut out everything above her. Even Ysel. Find the three who loved Ysel best, and bring her with you.'),
)

# The Night Within's memories: (key, mesh, (x, y, z cm above the room's floor), yaw, scale, narration, token).
MEMORIES = (
    ('Chart', 'SM_YN_Chart', (plan.STUDY[0] + .2, plan.STUDY[1] + .1, 87.0), 0, 1.0,
     'Ysel\'s chart, on the reading table: the ships\' lights, plotted hour by hour, and her last line of notes breaking off in the middle of a word, where she left it to run up and see them. Physis sits with it, and the dark in the door to the stair loosens.',
     ',as_room1,'),
    ('Lamp', None, (plan.STAIR_IN[0] + 2.0, plan.STAIR_IN[1] + 1.5, 0.0), 0, 1.0,
     'The small lamp Corrah made, in a niche on the Stair of Lamps. Ysel kept it on the roof; Caedra has carried it down to the stair, where she still is, and kept it burning without once looking at it. Physis sits with it, and the top of the stair opens.',
     ',as_room2,'),
    ('Scope', 'SM_YN_Scope', (plan.ROOF_IN[0] + 6.0, plan.ROOF_IN[1] - 8.0, 0.0), 40, 1.0,
     'Ysel\'s telescope on the roof, still pointed where the ships came in. Its eyepiece is warm. Physis sits with it, and out over the dark a way opens to where the night fell.',
     ',as_room3,'),
)

# The spoken final stage: (speaker, line). 'Caedra' lines are voiced ("Talk CaedraStage <k>"); '' lines are narration.
STAGE = (
    ('', 'The Averted kneels with its hands over its face. Physis sits down beside it, where a second reader would sit.'),
    ('Caedra', 'Eleven years, four months, nine nights. I have kept the count. It is the only reading I still take.'),
    ('Caedra', 'I know what is above me without looking. I catalogued it. Four thousand and ninety-one stars from this roof, on a clear night.'),
    ('', 'Physis looks at the hands, and not at the sky.'),
    ('Caedra', 'She never used the catalogue. She said a number was a way of not looking at a thing.'),
    ('Caedra', 'The lamp is still lit. I carried it down myself. I have never once turned to see it.'),
    ('Caedra', 'She counted them aloud for Ithe, and always lost her place, and laughed, and began again. I heard it through the floor. I hear it now.'),
    ('Caedra', 'Come up, she said. Come and look. They are beautiful. And I wrote down the time.'),
    ('', 'The dark over them is thinner than it was. Neither of them has said so.'),
    ('Caedra', 'If I look, it will be a sky with no one reading it. I have measured everything else. I cannot measure that.'),
    ('', 'Physis does not tell her what it will be. She does not know. She stays where the second reader sits.'),
    ('Caedra', 'I have not finished climbing that stair. I have been on it for eleven years.'),
    ('Caedra', 'Stay where you are. I am going up. Do not tell me what you see until I have seen it.'),
    ('', 'The Averted takes its hands from its face, and lifts its head. The dark goes off Asteria like mist off still water, and behind it is every star.'),
)
STAGE_STEP = 6.5      # seconds of sitting per line


def stage_pages(stage=STAGE):
    """The pages BP_Stilled shows: a speaker's line under their name, narration as it is."""
    return [('%s: "%s"' % (who, line)) if who else line for who, line in stage]

# (text, (x, y) or (x, y, z cm) for a strip over something built, scale). The Dissonance strip stands on the woven bridge
# just short of the dark: on the rim it took the single tutorial slot from the Reweave strip.
ASTERIA_TUTORIALS = (
    ('Divinity current: step into the light to travel between Arche and the Center.', (plan.GATE[0] + 8.0, plan.GATE[1] + 6.0), (.35, 2.0, 1)),
    ('The Moonbridge was unwoven. Reweave: B / |LB|     Look at what was unwoven, and it remembers its shape.', (plan.BRIDGE_SOUTH[0] - 14.0, plan.BRIDGE_SOUTH[1]),
     (.6, 3.0, 1)),
    ('The Shroud\'s dark: hold a note of your own inside it. Dissonance: C / |LB|', (plan.BRIDGE_NORTH[0] - 7.0, plan.BRIDGE_NORTH[1], 4385.0), (.6, 3.0, 1)),
    ('The Veiled wake when you have sat with them long enough. Sit With: H / |LB|', (plan.POOLS_STILL[0] + 4.0, plan.POOLS_STILL[1]), (.6, 3.0, 1)),
    ('What blocks the way in the Night Within is a memory: sit with it.', (plan.STUDY[0] - 3.0, plan.STUDY[1]), (.5, 2.5, 1)),
)

ARRIVAL_LINE = ('Arrival at Asteria', 'Divinity speaks. Arche again: Asteria, on the night side, where the sun never rises. Look up. There is nothing there: no stars, nothing but the moon. Lamps are burning in one house by the road. Go there.')
WITHIN_LINE = ('Arrival in the Night Within', 'Divinity speaks. Inside. The Orrery as Caedra holds it: the reading room at its foot, Ysel\'s chart on the table, the dark over everything. None of this is stone. All of it is hers.')

MESSAGES = {
    'arrive': 'Asteria.~The current has carried Physis to Arche\'s night side.',
    'bridge': 'The Moonbridge remembers its shape and stands across the Rift. The dark still stands at its far end.',
    'memories': 'The three memories: the stars counted aloud, the small lamp, the voice from the roof.~Caedra is before the Orrery.',
    'still': 'The Averted stops. It sinks to its knees, its hands still over its face. Nothing in it has changed its mind.~Sit with it.',
    'stars': 'The Shroud lifts.~Over Asteria the stars come out, and all down the city the Veiled wake where they stand, still looking up.',
    'heart': 'The Shroud\'s Heart. Health Augmentation: one more Health Tank, and you are fully healed.',
    'blade': 'The First Chart. Divinity +60.',
    'stone': 'The star-stone\'s seal of dark breaks.',
    'stones': 'All three star-stones are clear. The Hall of Charts stands open.',
    'lens': 'Wend\'s lens. Wend, at the House of Lamps, will want it.',
    'cache': 'A night cache. Divinity +40.',
    'orrery_shut': 'The Orrery\'s door, shut from inside. It does not give: no engine keeps it shut. Caedra does.',
    'fell': 'Physis comes back to the reading room.',
    'door': 'The Orrery\'s door stands open. The Shroud is folded away, and the dome is open to the sky.',
    'waiting': 'One of the Veiled, looking up. Physis kneels beside them and stays, and the dark does not loosen. They are waiting for the sky.',
}


def person_key(key, page):
    return 'Talk %s %d' % (key, page)


def conversation_pages(person):
    greeting, topics = person[9], person[10]
    pages = list(greeting)
    for _, answer in topics:
        pages.extend(answer)
    return pages


def veiled_text(row):
    """What shows when one of the Veiled wakes: narration, their words, what it means (pages joined by ~)."""
    key, name, mesh, spot, yaw, voice, kind, narration, speech, after = row[:10]
    pages = [narration]
    if speech:
        pages.append('%s: "%s"' % (name.split(',')[0], speech))
    if after:
        pages.append(after)
    return '~'.join(pages)


def voiced_lines():
    """(title, text, voice, kind) of every line voiced in a person's own voice besides conversations: the Veiled's
    words as they wake, and Caedra's lines in the final stage."""
    rows = [(person_key(row[0], 0), row[8], row[5], row[6]) for row in VEILED if row[8]]
    rows += [(person_key('CaedraStage', k), line, CAEDRA_VOICE, 'firstone') for k, (who, line) in enumerate(STAGE) if who == 'Caedra']
    return rows


def asteria_entries():
    """Logbook rows (category, title, text) for every scan, lock kind and enemy."""
    return [row[:3] for row in ASTERIA_SCANS] + list(ASTERIA_GATES) + [entry[4] for entry in ASTERIA_ENEMIES.values()]
