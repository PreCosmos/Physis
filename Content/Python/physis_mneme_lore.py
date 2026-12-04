"""Text for level 15, Mneme, the Moon of the Eleven (Act 5's end, the finale and the epilogue: book ch. XIII-XVI).
Divinity's scans, the people's conversations, Roth and Serith together in the Heart, The Weight's three acts, the
passage of years, the Edge, creation and the credits, the moon's three echoes, enemies, tutorials and quest messages.
Voices come from Tools/build_physis_voice.py --mneme. Places are plan metres (physis_mneme_plan: x north, y east); a z
of None puts a scan marker 1.5 m above the ground, a number is centimetres.

Conversations (PEOPLE) work as in every level: a person appears while their Show token is held (or always, '') and
until their Hide token is held; a greeting, then topics, then Leave. A row's key must be unique across every level:
BP_NPC records ,met_<key>, and skips the greeting's gifts for a key already met. The mesh field is a static mesh, or a
MetaHuman's name (Kairos, Maren, Roth: the scenario's LOOKS; Roth falls back to SM_XP_Roth).

Spoken stages: STAGE (key STAGE_KEY, 'Heartseat') is played while Physis sits with Roth and Serith in the Heart
(BP_Stilled); its last line gives ,mn_sat,. EDGE_STAGE (EDGE_KEY, 'Edgeseat') is played while she sits before the
Cosmoforms; it gives ,mn_shown,. WEIGHT holds the three acts of The Weight (BP_Weight: keys WeightRoth, WeightSerith,
WeightOthers), said while she holds it and unsaid when she lets go. YEARS (key 'Years') is the director's narration as
the years pass; CLOSING (key 'Closing') its narration from the first small universe to the credits. Unlike the earlier
levels' stages, narration rows ('' as the speaker) are voiced here too, in Divinity's own voice: voiced_lines() gives
them a kind of None.

The director gives ,mn_over, ,mn_deck, ,mn_ask_plate, ,theweight, ,stay, ,after, ,mn_edge, ,mn_warmth, and
,physis_done,; no row here gives them.

All of this is new writing for the author to review (GAME_ROADMAP.md "Level 15"): the name Mneme, the Stay, the
Compact, the eleven ships' names, the Roll's two hundred and twelve, that Roth gave Serith her daughter's name, every
line. The book gives the two refusals, that Physis sat with each and found every loss genuine and every reason
comprehensible, that it did not change the problem, the adjustment (nothing true removed, nothing that happened, only
the weight of the fear), that it was the most intimate violation of her existence, that she did not feel good about it
and is not certain she was right; then the integration, Kairos a Lightform writing the history, Cassian's memorial at
the site of the first engagement built the hard way, Aeon a warmth, the Cosmoforms, and creation. Narration in YEARS,
EDGE_STAGE and CLOSING keeps the book's own sentences where it can. Kairos is "he" in the game (Halcyon's lore), "she"
in the book: no line here uses a pronoun for Kairos. Nothing here congratulates her, and Serith's third question (who
watches you?) is left standing. In-game text names actions, not keys; only the tutorial strips and 'weight_learn' show
inputs.
"""
import physis_mneme_plan as plan

# ---------------------------------------------------------------- Divinity's scans

# Category, title, text, (x, y, z or None), important.
MNEME_SCANS = (
    # Places.
    ('Rooms', 'The Fall', 'Divinity speaks. Mneme: a small moon of ice in the outer arm, with no air and no name until the people who died over it gave it one. The current that carried you here returns to the Center from this pool. This is a Still Point.', (plan.LANDING[0] + 12, plan.LANDING[1] - 12, None), True),
    ('Rooms', 'The Witnesses\' Lee', 'Divinity speaks. Shelters in the lee of the Plover\'s hull. Cassian is here, and Aeon, and Kairos, who has come to write down whatever happens. Maren Holt and Vaelun came with them. Nothing of the Compact crosses the Rift to this side. This is a Still Point.', (plan.LEE_STILL[0] + 6, plan.LEE_STILL[1] + 8, None), True),
    ('Rooms', 'Mneme Rift', 'Divinity speaks. A crevasse across the whole plain, fourteen metres deep. A pier of ice stands in its middle. The survey\'s gantry reached the pier from this side and stands only in the past. A span of the Vigil\'s reached it from the other and lies unwoven. Two halves of one bridge. This is a Still Point.', (plan.RIFT_STILL[0] + 6, plan.RIFT_STILL[1] + 8, None), True),
    ('Rooms', 'The Rift\'s Floor', 'Divinity speaks. Whoever falls into the Rift walks out by a ramp along its south wall, to the west. It leads south, and nowhere else.', (plan.RIFT_S - 10, plan.RIFT_OUT[2] + 6, None), True),
    ('Rooms', 'The Wreck Field', 'Divinity speaks. Where the ways part. East, the Petrel, and the Hold in her. West, the Mirror, and the Ward on it. North, the Tern. The Stay is in the Tern, and her side is veiled. This is a Still Point.', (plan.CROSSING_STILL[0] + 6, plan.CROSSING_STILL[1] + 8, None), True),
    ('Rooms', 'The Field', 'Divinity speaks. The middle of the plain, beside the road. Bare ice in a ring of small wreckage. Nothing fell here. I do not know why I notice it.', (plan.MEMORIAL[0] - 8, plan.MEMORIAL[1] - plan.MEMORIAL_R - 6, None), True),
    ('Rooms', 'The Hold', 'Divinity speaks. The wreck of the Petrel. The Just brought the Cipher\'s drum here from under Fallow and set it on her deck: one of the Stay\'s two Roots. The gangway from the ice bank is gone. The Order has walled the breaker. The Watch has latticed the deck and guards it: the Vigil\'s machines, over the Just\'s work. This is a Still Point.', (plan.HOLD_STILL[0] + 8, plan.HOLD_STILL[1] + 6, None), True),
    ('Rooms', 'The Mirror', 'Divinity speaks. A sink in the ice with a frozen floor, and an islet in its middle. The Vigil set a lens from the Pale on it: the Stay\'s other Root. The walk from the east rim lies unwoven. The lens is sealed in the Stay\'s own light. This is a Still Point.', (plan.MIRROR_STILL[0] + 8, plan.MIRROR_STILL[1] - 6, None), True),
    ('Rooms', 'The Mirror\'s Ringstone', 'Divinity speaks. A ring of stone the Vigil carried here and stood on the Mirror\'s rim. It will take the Ward\'s hold, if the hold is carried to it by the stone that hangs over the rim.', (plan.MIRROR_SOCKET[0] + 6, plan.MIRROR_SOCKET[1] + 8, None), True),
    ('Rooms', 'The Tern\'s Breach', 'Divinity speaks. The Tern\'s stern, standing across the plain, opened along one side by the first shot of the war. Her keel runs north from here, up to the headland. This is a Still Point.', (plan.BREACH_STILL[0] + 6, plan.BREACH_STILL[1] + 8, None), True),
    ('Rooms', 'The Tern\'s Keel', 'Divinity speaks. The Tern\'s spine. The Compact has set six locks on it, and I know every one of them: one for each of the six things you learned to open. I do not think that was meant. It is only how long you have been coming here.', (plan.KEEL[0][0] + 8, plan.KEEL_Y + 9, None), True),
    ('Rooms', 'The Engine Deck', 'Divinity speaks. The headland the Tern broke her back on. The Surety stands here. Beyond it is the Heart, and the Stay. This is a Still Point.', (plan.DECK_STILL[0] + 6, plan.DECK_STILL[1] + 8, None), True),
    ('Rooms', 'The Heart', 'Divinity speaks. The Tern\'s survey deck. She measured tides from it. The Stay is at its far end. Adaeze Roth and Serith are standing at its foot. They have been waiting for you. Neither of them is armed.', (plan.HEART_GATE[0] - 8, plan.HEART_GATE[1] + 8, None), True),
    ('Rooms', 'The Curlew\'s Locker', 'Divinity speaks. A deckhouse off the Curlew, where the fleet\'s flags and plates were kept. The Watch latticed its door. Cassian asked after something in it.', (plan.LOCKER[0] + 10, plan.LOCKER[1] - 12, None), True),
    ('Rooms', 'The Strongroom', 'Divinity speaks. The Albatross\'s vault module, thrown clear and whole. The fleet\'s roll was kept in it. Its door answers to the fleet\'s own last minutes, read whole. Kairos wants them.', (plan.ROLLROOM[0] + 12, plan.ROLLROOM[1] - 14, None), True),
    ('Rooms', 'East Ice', 'Divinity speaks. Open ice north of the Hold. A Siegeframe of the Vigil\'s walks it, guarding the Just\'s drum. You do not have to go this way.', (plan.SIEGE[0] - 30, plan.SIEGE[1] - 20, None), True),
    ('Rooms', 'West Ice', 'Divinity speaks. Open ice north of the Mirror. A Harrow of the Just\'s walks it, guarding the Vigil\'s lens. You do not have to go this way.', (plan.HARROW[0] - 30, plan.HARROW[1] + 20, None), True),
    # Story.
    ('Story', 'The Eleven', 'Divinity speaks. In 2301 eleven research ships came into this arm. They carried no gun. Humanity had called out for fifty-two years and had not been answered. Then it was answered. It took four minutes. They are all still here.', (plan.LANDING[0] + 26, plan.LANDING[1] + 16, None), True),
    ('Story', 'Two Refusals', 'Divinity speaks. Forty-one of the Just, who would not come out of a door. Nineteen of the Vigil, on a summit. You left each of them a place to say no in. They have left those places. They are here, together.', (-470, 20, None), True),
    ('Story', 'The Stay', 'Divinity speaks. The Cipher\'s drum, clasped in a lens of the Pale. The Pale held me out of one mountain. This would hold me still: everywhere, for everyone. Nobody carried. Nothing kept. Everyone who said yes to you, stopped where they stand. Not dead. Stopped. I do not think they would start again.', (-380, -10, None), True),
    ('Story', 'The Compact', 'Divinity speaks. The Just\'s Order and the Vigil\'s Watch, on one moon, facing the same way. Machines with no will, and AL with none: tools. Each has been set to guard what the other people built. It is the first thing the two peoples have ever made together without you.', (plan.RIFT_N + 30, 14, None), True),
    ('Story', 'Why Here', 'Divinity speaks. Roth\'s daughter died on this moon. Serith gave the word that killed her. It is the one place in the universe that belongs to both of them. I think that is all the reason there is.', (-200, 10, None), True),
    ('Story', 'The Tern', 'Divinity speaks. A hydrographic survey vessel, forty crew. She measured tides on worlds that had no name for them. She was ninth in the line. The first shot of the war opened her from stern to keel.', (150, 10, None), True),
    ('Story', 'The Two Camps', 'Divinity speaks. Tents and crates east of the road. Hung stones and lanterns west of it. A path has been trodden between them. It is recent, and it has been used a great deal.', (-110, 14, None), True),
    ('Story', 'No Air', 'Divinity speaks. Nothing has ever lived on Mneme. Frost grows here the way flowers do elsewhere, and nobody has seen it but the people who came to die and the people who came to refuse.', (-420, 60, None), True),
    # Items.
    ('Items', 'Compact Cache', 'Divinity speaks. A store the Compact sealed. Walk into it to take what it holds. There are others on the plain.', (plan.LANDING[0] + 30, plan.LANDING[1] - 20, None), True),
    ('Items', 'Mneme Current', 'Divinity speaks. A current of Divinity between Mneme and the Center. Step into its light and it will carry you across.', (plan.LANDING[0] - 6, plan.LANDING[1] - 6, None), True),
    ('Items', 'The Surety\'s Bond', 'Divinity speaks. A Health Augmentation: the pledge the Surety carried, in two halves that do not match. Walk into it: one more Health Tank, and you are fully healed.', (plan.COURT[0] + 8, 10, None), False),
    ('Items', 'The Roll', 'Divinity speaks. A Health Augmentation: a spool of stamped steel tape, the survey fleet\'s roll. Two hundred and twelve names. Walk into it: one more Health Tank, and you are fully healed.', (plan.ROLLROOM[0], plan.ROLLROOM[1] + 4, None), False),
    ('Items', 'The Tern\'s Nameplate', 'Divinity speaks. A bronze plate, as long as a forearm, with four letters on it. Cassian, at the Lee, asked for it. He did not say why. Walk into it to take it.', (plan.LOCKER[0] + 4, plan.LOCKER[1] - 4, None), False),
    ('Items', 'A Root\'s Dial', 'Divinity speaks. The dial at a Root of the Stay. Turn it, and that Root lets go. The Stay will still stand. It will stand on less.', (plan.HOLD_BREAKER[0] + 5, plan.HOLD_BREAKER[1] - 5, None), True),
    # Years later, and after.
    ('Rooms', 'The Memorial', 'Divinity speaks. The site of the war\'s first engagement, years on. There is air now, and grass. Cassian has cut a stone for each of the eleven ships and drawn it here by hand. Ten are standing. This is a Still Point.', (plan.MEMORIAL_ARRIVE[0] - 8, plan.MEMORIAL_ARRIVE[1] - 8, None), True),
    ('Story', 'A Stone', 'Divinity speaks. One ship, and the names of everyone aboard her, cut with a chisel. The memorial is for the people who did not live to be offered anything. It needed to be built the hard way.', (plan.MEMORIAL[0] + plan.MEMORIAL_R - 4, plan.MEMORIAL[1] + 8, None), True),
    ('Story', 'Waking', 'Divinity speaks. ... I. I have begun saying that. Billions of you came into me, and I am not what I was when I made you. I am slow. I am learning what you were for. I think it was this.', (plan.MEMORIAL[0] - 6, plan.MEMORIAL[1] + 6, None), True),
    ('Rooms', 'The Edge', 'Divinity speaks. Here I end. I have never said that before, because I had never found the place. They are waiting past it. They are what I will be, if I go on long enough. Go and sit in front of them. I will be here.', (plan.EDGE_ARRIVE[0] + 10, plan.EDGE_ARRIVE[1] + 8, int(plan.EDGE_Z * 100) + 150), True),
)

# What each kind of lock is (Logbook entries without a marker of their own).
MNEME_GATES = (
    ('Items', 'Sealed Vault', 'Divinity speaks. A vault sealed with a lock you can open now. Use what opens it within reach.'),
)

# Enemies by level: mesh, health, scale, hover height (cm), Logbook entry, EnemyKind (0 plain, 1 turns light blows,
# 3 fast, 4 turns blows to its face). 1-6 the Just's (the Order's frames), 7-12 the Vigil's (the Watch's), 13 the Surety.
MNEME_ENEMIES = {
    1: ('SM_GE_Wasp', 5, 1.0, 150, ('Enemies', 'Compact Wasp', 'Level 1. A small Just drone with a sting, grey-green, rimed with frost. Quick, and never alone. Five health.'), 3),
    2: ('SM_GE_Lancet', 9, 1.0, 170, ('Enemies', 'Compact Lancet', 'Level 2. It holds its distance across the open ice and fires long volleys. Parry just before a bolt lands, or dodge. Nine health.'), 0),
    3: ('SM_GE_Burl', 16, 1.0, 190, ('Enemies', 'Compact Burl', 'Level 3. A shell of plates round a small engine. Light blows glance off it. Strike heavy, Settle it, or link it to something softer. Sixteen health.'), 1),
    4: ('SM_GE_Palisade', 20, 1.0, 200, ('Enemies', 'Compact Palisade', 'Level 4. A wall of staves that walks. Its face turns every blow: strike its back, or link it to another machine. Twenty health.'), 4),
    5: ('SM_GE_Thresher', 26, 1.0, 220, ('Enemies', 'Compact Thresher', 'Level 4. The Just\'s guard, set over the Vigil\'s works: the Ward, the span, the lens. Parry its volleys and strike while it recovers. Twenty-six health. It is guarded. The silver ring beneath it asks for Trace Reading: read its trace, and strike while your reading lasts.'), 0),
    6: ('SM_GE_Harrow', 60, 1.0, 380, ('Enemies', 'Compact Harrow', 'Level 5, end-game. The Just set it to walk the ice north of the Mirror and keep the Vigil\'s lens. You do not have to fight it. Sixty health. It is guarded. The green ring beneath it asks for Resonance Link: link it, then strike before the ring returns.'), 0),
    7: ('SM_CE_ALMite', 5, 1.0, 130, ('Enemies', 'Compact Mite', 'Level 1. The smallest AL of the Vigil\'s, bone white. Quick, and never alone. Five health.'), 3),
    8: ('SM_CE_ALLancer', 9, 1.0, 160, ('Enemies', 'Compact Lancer', 'Level 2. An AL that holds its distance and fires long volleys. Parry just before a bolt lands, or dodge. Nine health.'), 0),
    9: ('SM_CE_ALBulwark', 16, 1.0, 180, ('Enemies', 'Compact Bulwark', 'Level 3. A heavy AL plated against the blade. Light blows glance off it: strike heavy, Settle it, or link it to something softer. Sixteen health.'), 1),
    10: ('SM_CE_EchoHunter', 20, 1.0, 200, ('Enemies', 'Compact Hunter', 'Level 4. Fast, and it never stays put. Light Step through its volleys and strike as it turns. Twenty health.'), 3),
    11: ('SM_CE_ALReaver', 26, 1.0, 210, ('Enemies', 'Compact Reaver', 'Level 4. The Vigil\'s guard, set over the Just\'s works: the Hold, the gangway, the drum. Parry its volleys and strike while it recovers. Twenty-six health. It is guarded. The blue ring beneath it asks for Dissonance: bring it inside your Dissonance, then strike before the ring returns.'), 0),
    12: ('SM_CE_ALSiegeframe', 60, 1.0, 360, ('Enemies', 'Compact Siegeframe', 'Level 5, end-game. The Vigil set it to walk the ice north of the Hold and keep the Just\'s drum. You do not have to fight it. Sixty health. It is guarded. The pale ring beneath it asks for Settle: Settle close to it, then strike before the ring returns.'), 0),
    13: ('SM_XE_Surety', 180, 1.0, 380, ('Enemies', 'The Surety', 'Boss. The Adjutant\'s frame carrying the Warder\'s ring: half grey-green steel, half bone white. The two peoples built it together and pledged it to each other, so that neither could call it off alone. It is a machine. Nobody is inside it. Strike heavy, because light blows glance off its plates. A hundred and eighty health. It is guarded, and no blade or shot will mark it. The rose ring beneath it asks for Sit With: sit close to it for a moment, then strike before the ring returns.'), 1),
}

# ---------------------------------------------------------------- quests

QUEST_ARRIVE = 'Find Cassian at the Lee, north-west of the Fall'
QUEST_RIFT = 'Cross the Rift: the survey\'s gantry to the pier, the Vigil\'s span beyond it'
QUEST_ROOTS = 'Still the Stay\'s two Roots, in either order: the Hold (the Petrel, east), the Ward (the Mirror, west)'
QUEST_KEEL = 'The Breach\'s veil has lifted. Climb the Tern\'s Keel to the Engine Deck'
QUEST_SURETY = 'Stop the Surety on the Engine Deck'
QUEST_SIT = 'Roth and Serith are in the Heart. Sit with them'
QUEST_WEIGHT = 'Roth. Serith. Then the others, at the Stay.'
QUEST_AFTER = 'Speak to Kairos on the Engine Deck'
QUEST_MEMORIAL = 'Years later. Find Cassian at the memorial'
QUEST_STONE = 'The last stone is the Tern\'s. Help Cassian set it, by hand'
QUEST_EDGE = 'Something is waiting in the middle of the ring. Step into it'
QUEST_MAKE = 'Go on'
# Set once by the Center's sanctum current to Mneme when it opens (the Pale drawn in, Mneme not yet visited).
QUEST_CURRENT = 'A new Divinity current has opened in the sanctum. Step into it to follow it to the outer arm'

# ---------------------------------------------------------------- people

CASSIAN_SPOT = (plan.LEE[0] + 8.0, plan.LEE[1] + 10.0)
AEON_SPOT = (plan.LEE[0] - 6.0, plan.LEE[1] + 14.0)
KAIROS_SPOT = (plan.LEE[0] + 14.0, plan.LEE[1] - 6.0)
MAREN_SPOT = (plan.LEE[0] - 12.0, plan.LEE[1] - 10.0)
VAELUN_SPOT = (plan.LEE[0] - 16.0, plan.LEE[1] + 2.0)
SEAT = plan.SEAT
# On the Engine Deck, once it is done: they have come up the Keel.
CASSIAN_DECK = (plan.COURT[0] - 10.0, plan.COURT[1] - 10.0)
AEON_DECK = (plan.COURT[0] - 12.0, plan.COURT[1] + 9.0)
KAIROS_DECK = (plan.COURT[0] + 6.0, plan.COURT[1] + 2.0)
# Round the memorial, years later.
CASSIAN_RING = (plan.MEMORIAL[0] + 6.0, plan.MEMORIAL[1] + plan.MEMORIAL_R - 7.0)     # by the place left for the Tern's stone
KAIROS_RING = (plan.MEMORIAL[0] - 10.0, plan.MEMORIAL[1] - 8.0)
ROTH_RING = (plan.MEMORIAL[0] + 14.0, plan.MEMORIAL[1] + 4.0)
SERITH_RING = (plan.MEMORIAL[0] + 2.0, plan.MEMORIAL[1] - 16.0)
MAREN_RING = (plan.MEMORIAL[0] - 16.0, plan.MEMORIAL[1] + 12.0)
VAELUN_RING = (plan.MEMORIAL[0] - 4.0, plan.MEMORIAL[1] + 14.0)


def _row(key, speaker, mesh, voice, kind, spot, show, hide, greeting, topics=(), give='', quest='', reward=None):
    (x, y), yaw = (spot if isinstance(spot[0], tuple) else (spot, 180.0))
    return (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, tuple(greeting), tuple(topics), give, quest, reward or {})


SERITH = 'SM_ZP_Serith'
SERITH_VOICE = 'af_bella'
ROTH = 'Roth'                      # a MetaHuman's name; the scenario falls back to SM_XP_Roth
ROTH_VOICE = 'af_heart'
CASSIAN = ('Cassian', 'SM_TP_Cassian', 'bm_daniel', 'robot')
AEON = ('Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone')
KAIROS = ('Kairos', 'Kairos', 'bm_george', 'human')
KAIROS_LIGHT = ('Kairos', 'SM_XP_KairosLight', 'bm_george', 'light')
MAREN = ('Maren Holt', 'Maren', 'af_aoede', 'human')
VAELUN = ('Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone')

# (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, greeting pages, topics, give, quest, reward)
PEOPLE = (
    # ---- the Lee
    _row('CassianMneme', *CASSIAN, (CASSIAN_SPOT, 140.0), '', ',cassian_m,',
         ('Physis. You know where this is. I will say it anyway, because someone should say it out loud on the ground itself. This is where it started. Eleven ships. Two hundred and twelve people. Four minutes.',
          'Roth\'s forty-one are across the Rift, and Serith\'s nineteen with them. I stood two days at Roth\'s door, and she would not open it to me. She opened it to Serith. I have thought about that a good deal.',
          'They have built a thing in the Tern. Kairos has read enough of it to be frightened, and Kairos is not easily frightened. It would not shut Divinity out. It would hold it still. Everyone who said yes would stop.',
          'I am not going to tell you what to do. The one who made me died here. I am the last one who should say how it ends.'),
         (('Why did she open to Serith?', ('Because Serith said: I gave the word. Nobody had ever said that to Adaeze Roth. For eleven years she had been speaking to people who were sorry. That is not the same as someone who did it.',)),
          ('What do you want here?', ('There is a locker off the Curlew, east of the road, this side of the Rift. The Tern\'s nameplate is in it. Fleets kept a spare of every plate. The Watch has latticed the door. If you pass that way, I would like it.',
                                      'I am not ready to say what for. I want to begin something. That is all.')),
          ('Are you afraid?', ('Of the Stay, no. If I stop, I stop. I am afraid of what stopping it will need. I failed at the door with words. I do not think you have many words left either.',))),
         ',cassian_m,', QUEST_RIFT),
    _row('CassianWaitM', *CASSIAN, (CASSIAN_SPOT, 140.0), ',cassian_m,', ',mn_plate,',
         ('The Rift is north. Their two half bridges meet on a pier in the middle. One of each people\'s. I do not think either side noticed what that looks like.',),
         (('And the nameplate?', ('The Curlew\'s locker. East of the road, on this side. Only if you pass.',)),)),
    _row('CassianThanksM', *CASSIAN, (CASSIAN_SPOT, 140.0), ',mn_plate,', ',stay,',
         ('That is it. ... Four letters. It is heavier than it looks. Things from ships always are.',
          'Take this. The shelters keep a store. I will keep the plate. I will tell you what for when I know I can finish it.'),
         (), '', '', {'divinity': 80.0, 'note': 'Cassian shares the shelters\' store with you. Divinity +80.'}),
    _row('AeonMneme', *AEON, (AEON_SPOT, 200.0), '', ',stay,',
         ('Physis. I have not been here before. None of the Serene has. We knew where it was. We found, each year, a reason not to come.',
          'Serith is across the Rift with a human marshal, building something. In ten thousand years I never once saw her build with anyone. I would be glad of it, if it were any other thing.'),
         (('What will I have to do?', ('I think you know, and I think you have known since her summit. I am not going to name it for you. If I named it, you could tell yourself afterward that it was my thought.',)),
          ('Would you do it?', ('I do not have it in me to do. That is not the same as being better than it. Remember that, when you are deciding what I would have thought of you.',)),
          ('Will you say if I am right?', ('No. Not before, and not after. I am sorry. It is the only honest thing I have to give you here.',)))),
    _row('KairosMneme', *KAIROS, (KAIROS_SPOT, 220.0), '', ',mn_record,',
         ('Physis. I have written this place nine times, from nine sets of other people\'s words. It is smaller than I wrote it. The ice is bluer.',
          'The record of the first four minutes is one sentence long. "Eleven vessels lost with all hands." I have always hated that sentence. The moon remembers more. Three of the wrecks hold it: the Curlew, this side of the Rift; the Fulmar and the Godwit, beyond it.',
          'Read them for me. The Albatross\'s strongroom is out on the field, whole, and it has never opened. The fleet\'s roll is in it. I think it opens for anyone who has heard the fleet out.'),
         (('Why now?', ('Because of what you may be about to do. Whatever it is, I will write it. I want the page before it to be complete. People should be able to see what the sixty were standing on.',)),
          ('Will you write this down?', ('All of it. As it was. I decided on the way here that I will not write whether it was right. A history that tells you that has stopped being one.',))),
         ',kairos_m,'),
    _row('KairosRecordM', *KAIROS, (KAIROS_SPOT, 220.0), ',mn_record,', ',stay,',
         ('All three. ... They hailed. On every band, for the whole four minutes. "This is a survey fleet. We are unarmed. Is anyone there?" Fifty-two years of asking, and they were still asking at the end.',
          'Nobody fired back, because there was nothing to fire. I am going to write that in the plainest words I have. Here. The Wise brought a store. It is yours.'),
         (), '', '', {'divinity': 40.0, 'note': 'Kairos shares the Wise\'s store with you. Divinity +40.'}),
    _row('MarenMneme', *MAREN, (MAREN_SPOT, 60.0), '', ',stay,',
         ('I served under her six years. I asked to come. If the Marshal is going to be stopped, someone who saluted her should be standing on the same moon.',
          'She cleared two million people out of Fallow in one night and lost nobody. Whatever she has built over there, she built it carefully, and she checked it twice. Do not expect it to fail by itself.'),
         (('Is she wrong?', ('About the war being answered? I felt that too, for years. I stopped. I do not know why I could stop and she cannot. I did not lose a daughter. That might be all it is.',)),
          ('Would she hurt you?', ('No. She would have me walked back to the shelter, and she would see I had a hot drink. That is what makes it so hard to stand against her.',)))),
    _row('VaelunMneme', *VAELUN, (VAELUN_SPOT, 100.0), '', ',stay,',
         ('I voted as she did. I have said so on a mountain and at a table, and now I say it here, where it landed.',
          'I have never known whether they called out to us. We were watching through a glass, from very far away. A glass does not carry voices.'),
         (('Why is Serith here?', ('You measured her a summit. She told me once that a boundary someone else draws is a kindness, and that she could not live inside a kindness. I thought she was speaking generally.',)),
          ('Will you go across?', ('She would only walk me back. She has done it once. I will not make her do it twice.',)))),
    # ---- in the Heart, before
    _row('RothHeart', 'Marshal Roth', ROTH, ROTH_VOICE, 'human', (plan.ROTH_SPOT, 180.0), ',surety,', ',stay,',
         ('You have come all the way up her keel. Sit, if that is what you do. I will stand.',)),
    _row('SerithHeart', 'Serith', SERITH, SERITH_VOICE, 'firstone', (plan.SERITH_SPOT, 180.0), ',surety,', ',stay,',
         ('Physis. Be welcome. I said you would come back, and that you should bring the third question with you. I see that you have brought it. I see that it is still a question.',)),
    # ---- in the Heart, after
    _row('RothYes', 'Marshal Roth', ROTH, ROTH_VOICE, 'human', (plan.ROTH_SPOT, 180.0), ',stay,', ',after,',
         ('I said yes. I heard myself say it, and it was my own voice.',
          'I keep reaching for the thing I was holding. It is like a stair with one step fewer than you thought. Your foot comes down, and nothing is wrong.'),
         (('And Ifeoma?', ('She was twenty-six. She measured tides. The Tern carried no gun. ... I can say all of it. I could not say all of it before without the room going white. I do not know which of those two women was me.',)),
          ('Do you forgive me?', ('I am not angry. I have looked for it. ... You would know better than I would why I cannot find it.',)))),
    _row('SerithYes', 'Serith', SERITH, SERITH_VOICE, 'firstone', (plan.SERITH_SPOT, 180.0), ',stay,', ',after,',
         ('Yes. I said it, and I meant it as I said it. I have been examining the meaning since. It holds. That is what troubles me. Or it would have.',
          'You did it to my face. I asked for that. Thank you.'),
         (('Who watches me?', ('I asked you that. I remember asking it. I remember that it mattered more than anything on the mountain. Ask it of yourself, Physis, and often. I find I can no longer ask it properly.',)),
          ('Was it wrong?', ('The person who could have told you is the person you changed. I am not saying that to hurt you. I am being exact. It is what I have left that I am sure is mine.',)))),
    # ---- on the Engine Deck, after
    _row('CassianQuietM', *CASSIAN, (CASSIAN_DECK, 40.0), ',stay,', ',after,',
         ('It has stopped turning. I felt it from the foot of the Keel.',
          'I saw their faces as I came up. I am not going to ask you anything, Physis. Not this time.'),
         (('Ask me.', ('No. At the Threshold I asked you whether it worked, and you said: some of it. If I asked now, you would not have even that, and you would have to say so to me. I can spare you that. It is very little.',)),)),
    _row('AeonQuietM', *AEON, (AEON_DECK, 320.0), ',stay,', ',after,',
         ('Serith greeted me by name just now. She has not done that in four thousand years. She was glad to see me.',
          'I told you I would not say. I am not saying. I am standing here, and I will go on standing here as long as you want someone to.'),
         (('Was it mine to do?', ('It was nobody else\'s. That is not an answer to what you asked. I know it is not.',)),)),
    _row('KairosWitness', *KAIROS, (KAIROS_DECK, 180.0), ',stay,', ',after,',
         ('I saw it. From the gate. I was not asked to leave, and so I stayed, and I watched all of it.',
          'I will write it as it was. She reached into what they were made of. She took nothing that was true and nothing that had happened. She lowered the weight of one fear in each of sixty people, and each of them said yes. I will not write whether it was right. I do not know. I notice that you do not either.',
          'Take this, and rest. Then walk out with me. There is a great deal still to happen, and almost none of it is yours to do.'),
         (('Write that I doubted.', ('I have. It is the next line after the yes. I wrote it before you asked.',)),
          ('What happens now?', ('Years. It will not happen all at once. People will go into Divinity at the pace their nature allows, and it will change, and so will they. I intend to write as much of it as I can keep up with.',))),
         ',mneme_done,', QUEST_MEMORIAL, {'divinity': 60.0, 'heal': True, 'note': 'Kairos shares the Wise\'s store with you. 60 Divinity, and you are fully healed.'}),
    # ---- the memorial, years later
    _row('CassianMemorial', *CASSIAN, (CASSIAN_RING, 250.0), ',after,', ',mn_stone,',
         ('Physis. ... You have not changed. I have a new left hand. The old one wore out on the sixth stone.',
          'Eleven ships, eleven stones. Ten are up. I cut them from the north ridge and drew them here on that sledge, one at a time. I was not hurrying.',
          'They are for the two hundred and twelve, and for everyone on both sides who did not live to be offered anything. Everybody else has for ever. These have a stone. I wanted it to cost something.',
          'The last is the Tern\'s. It is on the sledge. I could set it alone. I have set ten alone. I find I would rather not set this one alone.'),
         (('Why by hand?', ('I could weave them up in an afternoon. Half the universe can, now. A thing made that easily says: this was easy. It was not easy. So the stones are not.',)),
          ('Will you accept the offer?', ('Not yet. I do not have a reason I can give you. When the last stone is up, I will see what is left of me to ask.',)),
          ('Did it work?', ('That was my question, once. ... Look round you. There is grass on Mneme. Roth comes on the day, every year, and Serith comes with her. That is what I can see. What you did in the Tern, I decided long ago not to weigh. Somebody near you should not be weighing it.',))),
         ',mn_cassian_m,', QUEST_STONE),
    _row('CassianStone', *CASSIAN, (CASSIAN_RING, 250.0), ',mn_stone,', '',
         ('It is up. ... The Tern\'s own name is on it, in her own bronze. Thank you for your hands. You did not have to use them.',
          'Go on, Physis. There is something in the middle of the ring that is not mine. It came when the ring closed. I think it has come for you.'),
         (('And you?', ('I will stay a while. There is lettering to finish. Then one quiet morning, I think. I will not explain it to anyone. You of all people will not need it explained.',)),)),
    _row('KairosLight', *KAIROS_LIGHT, (KAIROS_RING, 40.0), ',after,', '',
         ('Physis. Yes, it is Kairos. I went into the light eleven years ago. It is the most useful thing I ever did. I write at its speed now.',
          'The history is long, and it is not finished, and you are in more of it than you would like. Ask me after any place you know. I have them all.'),
         (('The Grove?', ('Grown past its old fence. The research site is a school. The machines that guarded it tend the seedlings. Nobody told them to.',)),
          ('Halcyon?', ('The sea came back to the harbour and was let stay. They fish from the Bastion now. The town kept its clock stopped at the strike for one more year, and then wound it.',)),
          ('Hesper?', ('Still sings. Not in one voice any more. It took them a generation to bear the sound of a second part, and now they will not give it up.',)),
          ('Morrow?', ('Has had some nine thousand mornings since the one that would not end. Maren Holt was in the valley for the first of them. The dam is a footpath.',)),
          ('Asteria?', ('They took the roof off the sky. Children there know the constellations by the names both peoples gave them, and they argue about which name is better.',)),
          ('Ardent?', ('The Kiln is cold. Calder walked the plain every evening until he went into the light. Things grow on it now that do not mind the heat.',)),
          ('Aithra?', ('The storm blew itself out in the third year. Sarel planted the Eye with trees. It still rains there. People say it is ordinary rain, and say it gratefully.',)),
          ('Fallow?', ('Two million people were told it was for a season. A little under half of them came back, in the end. The cherries on the Parkway are older than most of the people walking under them.',)),
          ('Eschatia?', ('The orchards fruit. Ione sings the first row awake each spring. The summit is empty and swept. Serith goes up once a year and sits at the seat. She has not told me what she thinks about there, and I have not written a guess.',)),
          ('May I see them?', ('The Still Points will carry you. They always would. Go and look, if you want to. None of it needs you now. I mean that as the best news I have.',)))),
    _row('RothAfterM', 'Adaeze Roth', ROTH, ROTH_VOICE, 'human', (ROTH_RING, 230.0), ',after,', '',
         ('You. ... I come on the day, every year. I cut the ninth name on the Tern\'s stone myself. Cassian let me hold the chisel. He does not let most people.',
          'I have not gone into the light yet. There is no hurry, I am told. I have never before been told that and believed it.'),
         (('Are you at peace?', ('Yes. ... You are the only one who ever asks me that as though the answer might be no. I notice it every time. I have never known what to do with noticing it.',)),
          ('Tell me about her.', ('She filled the bath to the brim once, to see where the water went. It went through the ceiling of the flat below. She was seven. I was furious. I would give a great deal to be that furious again.',)))),
    _row('SerithAfterM', 'Serith', SERITH, SERITH_VOICE, 'firstone', (SERITH_RING, 100.0), ',after,', '',
         ('There is grass on it. I watched this moon for ten thousand years, and it never once occurred to me to wonder whether it wanted grass.',
          'I come with her. We do not say a great deal. I gave the word and she lost the child, and we have found that those two people can stand in one place. I would not have believed it.'),
         (('Do you still ask it?', ('The third question. Kairos asked whether I wanted my three in the history. I said yes, all three, and the third in my own hand. Somebody will read it who can still ask it properly. That was the best I could do for it.',)),
          ('Are you the same?', ('I have every memory I had. I have checked them against the Tally. What I cannot check is the one who is checking. Nobody can. You have only made it plain in my case.',)))),
    _row('MarenAfterM', *MAREN, (MAREN_RING, 300.0), ',after,', '',
         ('I bring her up from the landing each year. She does not need the arm. She takes it anyway.',
          'She laughs now. I served under her six years and never heard it. I do not know whether to thank you for it. I have decided I do not have to know.'),
         (('And you?', ('I teach in Fallow. History, to children who think eleven years is a long time. I tell them it was.',)),)),
    _row('VaelunAfterM', *VAELUN, (VAELUN_RING, 200.0), ',after,', '',
         ('I asked Cassian whether a First One might cut a letter. He looked at me a long while. Then he gave me the chisel, and showed me how to hold it.',
          'It is on the Fulmar\'s stone. One letter. It is not very straight. It is the only thing I have ever made that I could not have made faster.'),
         (('Which letter?', ('I will not say. Find the worst one. It is mine.',)),)),
)

# ---------------------------------------------------------------- Roth and Serith in the Heart

# Who speaks in the stages and in The Weight: display name, Kokoro voice, kind (Tools/build_physis_voice.py KINDS).
# Roth is in front of her at last, in person: a human voice in a room, not the intercom's.
SPEAKERS = {'Roth': ('Marshal Roth', ROTH_VOICE, 'human'), 'Serith': ('Serith', SERITH_VOICE, 'firstone')}
STAGE_KEY = 'Heartseat'             # BP_Stilled's key: the stage's pages are voiced as person_key(STAGE_KEY, k)

# Played while she sits in the Heart (standing pauses it). The last line gives ,mn_sat,. It does not change the problem.
STAGE = (
    ('', 'The Tern\'s survey deck, open to the sky, with the galaxy standing over it. The Stay turns slowly at the far end. Roth stands on one side of its foot and Serith on the other. There is nowhere to sit but the deck. Physis sits down on it, between them, and stays.'),
    ('Roth', 'So you are what was outside my door. I am Adaeze Roth. You sat on my floor for an hour, and then you took my machines from me. I have not forgotten either thing.'),
    ('Serith', 'And you left me a summit. I walked its edge. A hundred and twenty paces. Then I walked out of it. A no that stands where you allow it is not a no. It is a room in your house.'),
    ('Roth', 'She came to my door herself. No guard. She said: I am Serith. I gave the word in 2301, and I do not know one name of the people on those ships. So I told her one.'),
    ('Serith', 'Ifeoma Roth. Twenty-six. She measured tides. I asked for the rest. Two hundred and twelve. I have them by heart. It took me four nights. ... It should have taken me eleven years.'),
    ('', 'Physis carried that name up a mountain and did not give it. It was never hers to give. Now it has been given, by the one person who could. It has changed nothing that either of them means to do.'),
    ('Roth', 'This is her ship. That is why it is here. The drum says hold, and the lens keeps your current still, and together they do it everywhere. Nobody carried. Nobody kept. Whatever was said yes to, stopped where it stands.'),
    ('Roth', 'Because if they all go on for ever, at peace, then the war is a short thing that happened once, a long way back. And she is in it. I told you at my door. I can bear her dead. I will not have her made small. While this holds, it is still being answered.'),
    ('Serith', 'And I asked who watches you, and you had nothing. You have nothing still. I do not think you are cruel. I think you are alone, with everyone in your hand, and that nobody is left who could tell you if you closed it. Nobody watches the one who keeps everyone. So there must be no keeping.'),
    ('', 'Physis stays. She goes through it as she went through it at the door, and on the summit: each loss, and each step from it to the next. Every loss is real. Every step follows from the one before. She can find no place where either of them is lying, or mad, or small.'),
    ('', 'It does not change the problem. Behind them the Stay is turning, and everyone who said yes is on the other side of it.'),
    ('Roth', 'You are going to do something. I have commanded people. I know the look. Say what it is.'),
    ('Serith', 'She does not have to say. I have known what it would be since the Watch. It is the thing I was afraid of. ... I would rather it were done to my face. Stand up, Physis.'),
    ('', 'Physis stands. There is a thing she has never done, and has always known how to do. Nobody taught it to her. Nobody will ask it of her twice.'),
)
STAGE_STEP = 6.5      # seconds of sitting per line


def stage_pages(stage=STAGE):
    """The pages BP_Stilled shows: a speaker's line under their name, narration as it is."""
    return [('%s: "%s"' % (SPEAKERS[who][0], line)) if who else line for who, line in stage]


# ---------------------------------------------------------------- The Weight

# The three acts (BP_Weight): name -> (key, lines). Said while she holds The Weight; letting go unsays them. Their
# memories pass in their own voices, unchanged. Each of the first two ends on the person: "Yes."
WEIGHT = {
    'Roth': ('WeightRoth', (
        ('', 'Physis reaches into the Divinity, into what Adaeze Roth is made of. Roth does not step back.'),
        ('Roth', 'She is seven. She has filled the bath to the brim, to see where the water goes. It goes through the ceiling of the flat below.'),
        ('Roth', 'She is nineteen, and she says: tides, Mother. Somebody has to know when the sea comes in.'),
        ('', 'Physis leaves it. All of it. She takes nothing that is true.'),
        ('Roth', 'The Tern. A berth list, with her name ninth on it. I signed the clearance for that survey myself.'),
        ('Roth', 'Four minutes. I was told at a desk. I asked them to say it again, and they said it again.'),
        ('', 'Nothing that happened is removed. Under it is the fear: that if the holding ever stops, her daughter is lost a second time. Physis puts her hand to its weight, and only its weight, and lowers it.'),
        ('Roth', '... I can still see her. I thought I would not be able to. She is exactly as she was.'),
        ('', 'It is the most intimate violation Physis commits in all her long existence. Roth\'s face is open in front of her the whole time.'),
        ('Roth', 'Yes.'),
    )),
    'Serith': ('WeightSerith', (
        ('', 'Physis turns to Serith. Serith has already put her hands down at her sides.'),
        ('Serith', 'The orchard terrace. Forty of us, standing. A chart on the grass, with eleven marks on it.'),
        ('Serith', 'The count is even. They are all looking at me. I say: go. One word. It crosses the terrace very slowly.'),
        ('', 'Physis leaves the word where it is. She does not make it lighter, or later, or anyone else\'s.'),
        ('Serith', 'Two hundred and twelve names. I learned them in four nights, from the mother of the ninth.'),
        ('', 'Nothing true is taken. Under it is the fear: that there is only Physis, and nobody outside her to see. It is not a foolish fear. She lowers it all the same. Only its weight.'),
        ('Serith', 'You are doing it now. ... I can tell, because I have stopped minding. That is how I can tell.'),
        ('', 'Her question is still there. Who watches you? It has no answer. It only weighs less, in the one person who was asking.'),
        ('Serith', 'Yes.'),
    )),
    'Others': ('WeightOthers', (
        ('', 'Then the others, through the Stay. Fifty-eight of them: forty of the Just, eighteen of the Vigil.'),
        ('', 'A brother. A station that did not answer. A vote that was lost. Each one is real, and she leaves each one where it is.'),
        ('', 'She lowers the weight of the fear in each of them. Not much. Less than any of them would have guessed.'),
        ('', 'Fifty-eight people say yes. The Stay stops turning.'),
    )),
}


def weight_pages(name):
    """The pages BP_Weight shows for one act: a speaker's line under their name, narration as it is."""
    return stage_pages(WEIGHT[name][1])


# ---------------------------------------------------------------- the years, the Edge, creation

YEARS_KEY = 'Years'
# The director's narration while the screen is white and after it clears (book ch. XIV).
YEARS = (
    ('', 'It did not happen all at once. The integration of consciousness with Divinity was a process, not an event, and it unfolded across decades, as each being approached it at the pace their nature allowed.'),
    ('', 'The universe, as it received them, changed. Having taken in billions of minds across two civilisations, it was becoming something else: slowly, as geological things are slow, but unmistakably. The universe was waking up.'),
    ('', 'The regions of space that the war had distorted were healed. Slowly, and not entirely. Some of the distortions would outlast every being who had made them.'),
    ('', 'Kairos became a Lightform, and wrote the history of what had happened. Aeon integrated first among the First Ones, and became a warmth in the fabric of the universe, which people reported feeling in moments of great difficulty.'),
    ('', 'Cassian declined, for several decades. He remained in his original form, at the site of the war\'s first engagement, building a memorial.'),
)

EDGE_KEY = 'Edgeseat'               # BP_Stilled's key at the Edge; the last line gives ,mn_shown,
# Played while she sits before the Cosmoforms (book ch. XV). Narration only: they do not use words.
EDGE_STAGE = (
    ('', 'The edge of the universe. Behind her, everything. In front of her, five figures of light, each taller than a mountain, none of them like another. Physis sits down in front of them, as she has sat in front of everyone.'),
    ('', 'They arrived when the universe was ready to receive them, which was not a coincidence. She had felt them coming: a resonance from outside, the way weather can be felt in the pressure of the air before the first rain falls.'),
    ('', 'They came from beyond the boundaries of space. Not from another region of the same universe. From other universes entirely, each one the Divinity of a different reality.'),
    ('', 'They were what she would become, if she continued to exist long enough: Divinity that had achieved full self-awareness. A universe that knew itself, entirely, the way a person knows themselves.'),
    ('', 'They came with no agenda and no demands. They came the way things come when they have been waiting for something that has finally happened.'),
    ('', 'She understood, meeting them, that the universe was not unique. Each universe was a version. Each Divinity was the same substance, learning itself differently, arriving at consciousness at its own pace.'),
    ('', 'She had one thing to ask them, and she asked it. Who watches you? The one nearest her grew a little brighter. It was not an answer. She thought it might be recognition.'),
    ('', 'They welcomed her not as a newcomer but as a colleague.'),
    ('', 'And they showed her, which was the thing that unmade and remade her in a single moment of understanding, the shape of what came next. Behind the five of them, a way led on, into the dark where nothing yet was.'),
)


def edge_pages():
    return stage_pages(EDGE_STAGE)


CLOSING_KEY = 'Closing'
# The director's narration from the first small universe to the credits (book ch. XVI).
CLOSING = (
    ('', 'She had been made by the universe to resolve a crisis within it. The crisis was resolved. The universe was healing. The universe was going to be all right. Which meant she was no longer needed in the way she had been needed.'),
    ('', 'She thought about Kairos, writing history at the speed of light. She thought about Cassian, building his memorial with hands that could have woven it and chose not to. She thought about Aeon, warm in the fabric of space.'),
    ('', 'She thought about sixty people who had said yes. She had intended to think about them for a very long time. She found that she still intended it.'),
    ('', 'Here she made her hardest decision. It was to leave the universe she was made of.'),
    ('', 'She reached past it, into the space between spaces, where the raw potential of existence waits before it becomes anything. She found that she could hold it. She found that she could make it something.'),
    ('', 'The first new universe she created was small. Tentative. More feeling than calculation. She did not know what would grow inside it. She intended to find out.'),
    ('', 'She made others. Each one different. Each one a question, asked in the medium of existence itself. Each one, she hoped, capable of eventually producing the thing that her own universe had produced: consciousness, and the capacity to love, and the long complicated process of learning to be responsible with both.'),
    ('', 'Not alone. Never alone. The universe she had left was inside her, as it was inside everything, and she could feel it at the edges of the new work: warm, and growing, and increasingly, unmistakably, awake.'),
    ('', 'The universe does not remember being born. It simply is, and has been, and continues. But somewhere in its fabric there is the memory of a girl who opened her eyes at the centre of everything, saw that it was in pain, and decided that this was not acceptable. The universe carries this the way all living things carry their origins: not as a fact, but as a warmth.'),
    ('', 'She moved into the space between universes, and began.'),
)

# (heading, names)
CREDITS = (
    ('PHYSIS', ()),
    ('From the story', ('"Physis", in Fantasia',)),
    ('Story, design and direction', ('The author',)),
    ('Built with', ('Claude',)),
    ('Voices', ('Kokoro',)),
    ('Music', ('Scored for MuseScore Studio and Muse Sounds',)),
    ('Characters', ('MetaHuman',)),
    ('Made with', ('Unreal Engine',)),
    ('With thanks', ('To everyone who sat with it',)),
    ('', ('The universe does not remember being born.',)),
)

# The moon's three echoes (Trace Reading, Kairos's request): (key, mesh, (x, y), z offset cm or None, yaw, the line,
# token). No ship fires: none carried a gun.
ECHOES = (
    ('Before', 'SM_HP_Echo0', plan.ECHO_1[:2], None, plan.ECHO_1[2],
     'The Curlew\'s wardroom, four minutes before. A table with eleven ships\' charts pinned across it, and a pot of something hot going round. Someone is arguing that the moon should have a name, since they are going to be here a month.~"Mneme. Memory. So we remember to write it up." Laughter. Nobody at the table is afraid of anything.~Mneme: before.',
     ',mn_echo1,'),
    ('Hail', 'SM_HP_Echo1', plan.ECHO_2[:2], None, plan.ECHO_2[2],
     'The Fulmar\'s signals room. The Curlew is already gone, and the Plover. An officer has every band open at once, and she is speaking very clearly, as people do to someone who may not know the language.~"This is a survey fleet. We are unarmed. We have no weapons. Is anyone there? Is anyone there?" Fifty-two years of asking, and she is still asking.~Nobody answers. Nothing on the Fulmar could have fired if it had wished to.~Mneme: the hail.',
     ',mn_echo2,'),
    ('Boats', 'SM_HP_Echo2', plan.ECHO_3[:2], None, plan.ECHO_3[2],
     'The Godwit\'s boat deck, in the last minute. Six boats in their cradles. Two have people in them. A boy of nineteen is holding the release, counting heads, waiting for a seventh who is running the length of the deck.~He waits. It is the right thing to do. The boats are still in their cradles now, under the frost.~Mneme: the boats.',
     ',mn_echo3,'),
)

MNEME_TUTORIALS = (
    ('The Weight: J / |LB|     Hold. Nothing is gained.', (plan.SEAT[0] - 3.0, plan.SEAT[1]), (.5, 2.5, 1)),
)

ARRIVAL_LINE = ('Arrival at Mneme', 'Divinity speaks. The outer arm. Mneme, a moon of ice. This is where the war began: eleven ships, and four minutes. Both refusals are here now, across the Rift, and they have made something together that I can feel from the Center. Cassian is at the Lee, to the north-west. Go there first.')

MESSAGES = {
    'arrive': 'Mneme.~The current has set Physis down on a plain of ice under the whole galaxy. There is no air and no sound. Across the plain lie the hulls of eleven ships.',
    'rift1': 'The survey\'s gantry stands as it stood, for as long as she reads it.',
    'rift2': 'The Vigil\'s span remembers its shape.',
    'over': 'The Rift is behind her.~One half of the bridge was human, and one the Vigil\'s. They met on the pier exactly.',
    'h_walk': 'The Petrel\'s gangway stands as it stood, for as long as she reads it.',
    'h_lat': 'The lattice opens as Physis steps through it as light.',
    'h_wall': 'The Order\'s barricade settles into the deck.',
    'root1': 'The dial turns. On the Petrel\'s deck the drum runs down and is quiet.~The Hold has let go.',
    'w_walk': 'The Mirror\'s walk remembers its shape.',
    'w_field': 'The Stay\'s light round the lens breaks.',
    'root2': 'The Ward\'s hold goes into the Ringstone. On the islet the lens goes dark.~The Ward has let go.',
    'roots': 'Both Roots are still.~The Stay stands on nothing now but itself. To the north, the veil across the Tern\'s opened side thins and is gone.',
    'k1': 'The first thing she ever learned. The barricade settles into the Keel.',
    'k2': 'The second. The lattice opens as she steps through it as light.',
    'k4': 'The fourth. The gantry stands as it stood, for as long as she reads it.',
    'k5': 'The fifth. The Stay\'s light parts under her note.',
    'k6': 'The sixth. The span remembers its shape.~There is nothing left on the Keel that she has not already learned to open.',
    'deck': 'The Engine Deck.~Something stands in the middle of it that is half one people\'s work and half the other\'s.',
    'surety': 'The Surety falls, in two halves that do not match.~It was a machine. Nobody was inside it. Beyond it the veil on the Heart is gone, and two people are standing there.',
    'bond': 'The Surety\'s Bond. Health Augmentation: one more Health Tank, and you are fully healed.',
    'sat': 'Every loss was real. Every reason could be followed.~It did not change the problem.',
    'weight_learn': 'The Weight. Nobody taught her this.~J / |LB|: hold.',
    'weight_roth': 'Roth has said yes.',
    'weight_serith': 'Serith has said yes.',
    'weight_all': 'Fifty-eight people have said yes.',
    'weight_wait': 'Not yet. She has not sat with them.',
    'weight_others_wait': 'Roth and Serith first. To their faces.',
    'weight_rise': 'She lets go, and the fear rises back to where it was.',
    'stay': 'Both groups, after the adjustment, said yes.~She did not feel good about it. She felt that it was necessary, which is a different thing, and a colder thing, and she held the difference clearly in her mind, so that she would not mistake one for the other.~She noted, carefully, that she was not certain she had been right. She intended to think about it for a very long time.',
    'roll': 'The Roll. Health Augmentation: one more Health Tank, and you are fully healed.',
    'echo': 'The moon remembers the fleet here. Kairos, at the Lee, wants all three.',
    'record': 'The fleet\'s last four minutes are read whole. The Albatross\'s strongroom stands open.',
    'plate': 'The Tern\'s nameplate. Cassian, at the Lee, asked for it.',
    'locker': 'The lattice opens as Physis steps through it as light.',
    'cache': 'A Compact cache. Divinity +40.',
    'dial_wait': 'The dial does not answer her yet.',
    'dial_wall': 'The dial will not move while the Order\'s barricade stands over it.',
    'dial_field': 'The lens is inside the Stay\'s own light.',
    'feed_first': 'The Ward\'s hold is inside the Stay\'s own light.',
    'lattice': 'The lattice opens as Physis steps through it as light.',
    'stage_wait': 'The Heart is veiled. The Surety stands between.',
    'after': 'Years later.~Mneme has air. There is grass on the plain, and wind in it. The eleven hulls are where they fell, with moss on their lee sides. Beside the road, someone has been standing stones.',
    'warmth': 'A warmth, standing nowhere in particular.~Aeon went into the Divinity first among the First Ones, years ago. He is not gone. He is not in one place.~He does not tell her she was right. He is warm toward her all the same.',
    'stone': 'The stone goes up the hard way: rope, and a lever, and two pairs of hands.~It stands. The ring is closed.',
    'stone_wait': 'The last stone is on its sledge. It is Cassian\'s to say when.',
    'edge': 'The edge of the universe.~She has never been anywhere that it was not.',
    'shown': 'The way on stands open. Nobody is asking her to take it.',
    'make_wait': 'Not yet. The way on leads further first.',
    'made1': 'The first one is small. Tentative.~She does not know what will grow inside it.',
    'made2': 'Another. Different.',
    'made3': 'Another. A question, asked in the only medium there is.',
    'made4': 'Another.',
    'made5': 'She goes on.',
    'done': 'Physis.',
    'seal': 'The vault\'s seal opens.',
}


def person_key(key, page):
    return 'Talk %s %d' % (key, page)


def conversation_pages(person):
    greeting, topics = person[9], person[10]
    pages = list(greeting)
    for _, answer in topics:
        pages.extend(answer)
    return pages


def spoken_sets():
    """(key, lines) of everything spoken outside conversations: the Heart's stage, the three acts of The Weight, the
    years, the Edge, the closing."""
    return [(STAGE_KEY, STAGE)] + [WEIGHT[name] for name in ('Roth', 'Serith', 'Others')] + [(YEARS_KEY, YEARS), (EDGE_KEY, EDGE_STAGE), (CLOSING_KEY, CLOSING)]


def voiced_lines():
    """(title, text, voice, kind) of every line voiced besides conversations (spoken_sets()). A speaker's line is in
    their own voice and kind; narration has a voice and a kind of None: Divinity's own voice and space."""
    rows = []
    for key, lines in spoken_sets():
        for k, (who, line) in enumerate(lines):
            if who:
                _name, voice, kind = SPEAKERS[who]
                rows.append((person_key(key, k), line.replace('...', ','), voice, kind))
            else:
                rows.append((person_key(key, k), line, None, None))
    return rows


def mneme_entries():
    """Logbook rows (category, title, text) for every scan, lock kind and enemy."""
    return [row[:3] for row in MNEME_SCANS] + list(MNEME_GATES) + [entry[4] for entry in MNEME_ENEMIES.values()]
