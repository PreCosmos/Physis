"""Text for level 10, the Threshold, the Reckoning. Divinity's scans, the people's conversations, the delegates, the
table's spoken stages, Maren at the wall, the echoes of 2187, enemies, tutorials and quest messages. Voices come from
Tools/build_physis_voice.py --threshold. Places are plan metres (physis_threshold_plan: x north, y east); a z of None
puts a scan marker 1.5 m above the ground, a number is centimetres.

Conversations (PEOPLE) work as in every level: a person appears while their Show token is held (or always, '') and
until their Hide token is held; a greeting, then topics, then Leave. The mesh field is a MetaHuman key (Kairos, Petra,
Marr, Maren: /Game/Conclave/People/<Key>/BP_<Key>) or a static mesh.

The table plays in four movements (GAME_ROADMAP.md "Level 10", The table): two spoken stages (STAGE_ONE, STAGE_TWO)
played line by line while Physis sits at her place (BP_Stilled, Morrow's), Maren at the court's wall (WALL, sat with
like one of the Stilled), and the three echoes of 2187 (ECHOES, read with Trace Reading like Halcyon's). A stage line
with a speaker is voiced in that speaker's voice ("Talk Reckoning1 <k>"); narration is not.

All of this is new writing for the author to review (GAME_ROADMAP.md "Level 10"). The book names Aeon, Kairos and
Cassian and gives Cassian "Did it work?" in this chapter; the rest is Proposed. Cassian says little about himself.
In-game text names actions, not keys; only the tutorial strips show inputs.
"""
import physis_threshold_plan as plan

# ---------------------------------------------------------------- Divinity's scans

# Category, title, text, (x, y, z or None), important.
THRESHOLD_SCANS = (
    # Places.
    ('Rooms', 'The Observers\' Landing', 'Divinity speaks. The Threshold: a small moon with no air of its own, in the empty space between the two peoples. The observers\' landing pad. The current that carried you here returns to the Center from this pool. This is a Still Point.', (-494, 10, None), True),
    ('Rooms', 'The Antenna Field', 'Divinity speaks. Dishes and masts the observers set out to listen with, turned every way. Nobody has steered them for eleven years. Both lines patrol here, and neither has ever held it.', (-420, 30, None), True),
    ('Rooms', 'The Observers\' Lodge', 'Divinity speaks. The observers\' quarters, and the only rooms on the Threshold with their lights on. The Wise have opened them. Aeon and Kairos are here, and a Robot who came with Kairos.', (-284, 4, None), True),
    ('Rooms', 'The Cut', 'Divinity speaks. A trench burned across the crater by a single shot in the war\'s first year, from rim to rim. The cable car crossed it on two pylons. Their charge is still there, under a barricade the Picket built over the power box.', (-170, 30, None), True),
    ('Rooms', 'The Station Concourse', 'Divinity speaks. Where the station\'s ways part: west to the Earthward Dock, east to the Archeward Dock and the Mast, north up the Long Gallery to the Observatory.', (-70, 12, None), True),
    ('Rooms', 'The Earthward Dock', 'Divinity speaks. Where ships came in from Earth\'s side. The Picket took it in the war\'s first year and has held it since. The gantry\'s stair burned with the first battle. Its beacon would call a ship down.', (-10, -200, None), True),
    ('Rooms', 'The Archeward Dock', 'Divinity speaks. Where ships came in from Arche\'s side. The Cordon holds it. The Vigil wove their own stair up to its beacon, and unwove it when they left the dock to their AL.', (10, 200, None), True),
    ('Rooms', 'The Mast', 'Divinity speaks. The Threshold\'s signal mast, on its rock. By the observers\' old rule nobody comes to the table until its light calls them. The stair up the rock burned in the first battle, and the Cordon has latticed its lamp room shut.', (190, 250, None), True),
    ('Rooms', 'The Long Gallery', 'Divinity speaks. The covered way to the Observatory, where the two lines meet: the Picket\'s barricades facing north, the Cordon\'s ward-light facing south, one after the other, eleven years deep.', (250, -10, None), True),
    ('Rooms', 'The Observatory', 'Divinity speaks. The Great Ear, and the court at its foot. Two command frames stand in the court, one for each line, relaying orders nobody has sent in eleven years.', (390, 20, None), True),
    ('Rooms', 'The First Night Rooms', 'Divinity speaks. The observers\' first quarters, sealed. The log of the night the Great Ear first heard Divinity was kept here, on three plates. The Picket took one and the Cordon another. The third is only in the past now.', (-320, 256, None), True),
    # Story.
    ('Story', 'The Great Ear', 'Divinity speaks. A dish forty metres across. In 2187 it heard something in every direction at once, and its observers kept listening until they understood they were hearing what everything is made of. The name came from the public. They called it Divinity. You are made of what it heard.', (452, 30, None), True),
    ('Story', 'The Envelope', 'Divinity speaks. The observers\' field still holds a skin of air a few hundred metres deep over the crater: enough to breathe, too thin to hide a single star.', (-450, -30, None), True),
    ('Story', 'Two Stars', 'Divinity speaks. Two stars burn brighter than the rest, low in the north on either side of the Great Ear. On the left, toward the Earthward Dock, the Sun: Earth\'s star. On the right, Arche\'s. The Threshold lies between them, and belongs to neither.', (-60, 30, None), True),
    ('Story', 'The Picket', 'Divinity speaks. The Just\'s machines, without will. They took the Earthward half of the station in the war\'s first year on orders from the Just\'s high command. Nobody has relieved them.', (-110, -20, None), True),
    ('Story', 'The Cordon', 'Divinity speaks. The Vigil\'s AL, tools without will. They took the Archeward half on orders from the one who leads the Vigil, and stood their ward-light across every way the Picket might come. Nobody has relieved them either.', (30, 140, None), True),
    ('Story', 'The Reckoning', 'Divinity speaks. Not a trial, and not a treaty. An account: what each people did to the other, set down where both can read it, by both. Aeon and Kairos have asked them here to keep it.', (412, -16, None), True),
    ('Story', 'The Table', 'Divinity speaks. The observers\' own table, carried out under the Great Ear. Ten chairs. Two of them will stay empty.', (plan.TABLE[0] - 7.0, plan.TABLE[1] + 7.0, None), True),
    # Items.
    ('Items', 'Station Cache', 'Divinity speaks. An observers\' supply locker, sealed since they left. Walk into it to take what it holds. There are others on the station.', (-470, -8, None), True),
    ('Items', 'Divinity Current', 'Divinity speaks. A current of Divinity between the Threshold and the Center. Step into its light and it will carry you across.', (-504, -6, None), True),
    ('Items', 'The Ear\'s First Drum', 'Divinity speaks. A recording drum wound with the first night\'s signal. Ledger, at the Lodge, would like it back. Walk into it to take it.', (plan.STAIR_FOOT[0] - 4, plan.STAIR_FOOT[1] - 6, None), False),
    ('Items', 'The Commands\' Core', 'Divinity speaks. A Health Augmentation: the core the Two Commands shared, two crystals of order, one amber, one red. Walk into it: one more Health Tank, and you are fully healed.', (430, -30, None), False),
    ('Items', 'The Observers\' Cell', 'Divinity speaks. A Health Augmentation: the power cell that kept the first console running through the night of 2187, still warm. Walk into it: one more Health Tank, and you are fully healed.', (-320, 280, None), False),
    ('Items', 'Log-plate', 'Divinity speaks. One of the three log-plates of the night of 2187: lines of figures, and in the margin, in a hand that is shaking, the word listen. Bring the three home to the First Night Rooms.', (-300, 240, None), True),
)

# What each kind of lock is (Logbook entries without a marker of their own).
# Both of the Threshold's vaults open already (Light Step and Dissonance are learned before it), so Hesper's wording.
THRESHOLD_GATES = (
    ('Items', 'Sealed Vault', 'Divinity speaks. A vault sealed with a lock you can open now. Use what opens it within reach.'),
)

# Enemies by level: mesh, health, scale, hover height (cm), Logbook entry, EnemyKind (0 plain, 1 turns light blows,
# 3 fast, 4 its face turns every blow). 1-6 the Cordon (the Conclave's AL), 7 its Precept; 8-13 the Picket (the Hedge's
# machines), 14 its Marshal. All of them are machines: no animals live on the Threshold.
THRESHOLD_ENEMIES = {
    1: ('SM_CE_ALMite', 5, 1.0, 130, ('Enemies', 'Cordon Mite', 'Level 1. The smallest AL of the Vigil\'s Cordon. Quick, and never alone. Five health.'), 3),
    2: ('SM_CE_ALLancer', 9, 1.0, 160, ('Enemies', 'Cordon Lancer', 'Level 2. An AL that holds its distance and fires long volleys at anything that comes from the Earthward side. Nine health.'), 0),
    3: ('SM_CE_ALBulwark', 16, 1.0, 180, ('Enemies', 'Cordon Bulwark', 'Level 3. A heavy AL plated against the blade. Light blows glance off it: strike heavy, Settle it, or tether it to something softer. Sixteen health.'), 1),
    4: ('SM_CE_EchoHunter', 20, 1.0, 200, ('Enemies', 'Cordon Hunter', 'Level 4. Fast, and it never stays put. Light Step through its volleys and strike as it turns. Twenty health.'), 3),
    5: ('SM_CE_ALReaver', 26, 1.0, 210, ('Enemies', 'Cordon Reaver', 'Level 4. The Cordon\'s guard, set over the Archeward Dock, the Mast and its end of the Long Gallery. Hold your note and its volleys go out before they reach you. Twenty-six health. It is guarded. The silver ring beneath it asks for Trace Reading: read its trace, and strike while your reading lasts.'), 0),
    6: ('SM_CE_ALSiegeframe', 60, 1.0, 360, ('Enemies', 'Cordon Siegeframe', 'Level 5, end-game. It walks before the First Night Rooms. You do not have to fight it. Sixty health. It is guarded. The green ring beneath it asks for Resonance Link: link it, then strike before the ring returns.'), 0),
    7: ('SM_CE_ALShepherd', 90, 1.0, 420, ('Enemies', 'The Precept', 'Command. The Cordon\'s command unit, which relays the Vigil\'s last order to every AL on the station. Parry its volleys, Light Step through its sweeps, and Settle it when it gathers itself. Ninety health. It is guarded, and no blade or shot will mark it. The blue ring beneath it asks for Dissonance: bring it inside your Dissonance, then strike before the ring returns.'), 0),
    8: ('SM_GE_Wasp', 5, 1.0, 150, ('Enemies', 'Picket Wasp', 'Level 1. A small Just drone with a sting, out of the Hedge\'s works, painted for the station. Quick, and never alone. Five health.'), 3),
    9: ('SM_GE_Lancet', 9, 1.0, 170, ('Enemies', 'Picket Lancet', 'Level 2. It holds its distance and fires long volleys at anything that comes from the Archeward side. Nine health.'), 0),
    10: ('SM_GE_Burl', 16, 1.0, 190, ('Enemies', 'Picket Burl', 'Level 3. A shell of plates round a small engine. Light blows glance off it: strike heavy, Settle it, or tether it to something softer. Sixteen health.'), 1),
    11: ('SM_GE_Palisade', 20, 1.0, 200, ('Enemies', 'Picket Palisade', 'Level 4. A wall of staves that walks the Picket\'s line. Its face turns every blow: get behind it, or link it to its own Wasps. Twenty health.'), 4),
    12: ('SM_GE_Thresher', 26, 1.0, 220, ('Enemies', 'Picket Thresher', 'Level 4. The Picket\'s guard, set over the Earthward Dock, the Cut and its end of the Long Gallery. Twenty-six health. It is guarded. The pale ring beneath it asks for Settle: Settle close to it, then strike before the ring returns.'), 0),
    13: ('SM_GE_Harrow', 60, 1.0, 380, ('Enemies', 'Picket Harrow', 'Level 5, end-game. It was built to clear landing pads, and it has been clearing the same ground before the First Night Rooms for eleven years. You do not have to fight it. Sixty health. It is guarded. The silver ring beneath it asks for Trace Reading: read its trace, and strike while your reading lasts.'), 0),
    14: ('SM_HE_Keel', 90, .8, 520, ('Enemies', 'The Marshal', 'Command. The Picket\'s command frame, of the Keel\'s pattern, which relays the Just\'s last order to every machine on the station. Its face turns every blow: get behind it, or link it to its own Wasps. Ninety health. It is guarded, and no blade or shot will mark it. The green ring beneath it asks for Resonance Link: link it, then strike before the ring returns.'), 4),
}
PICKET = (8, 9, 10, 11, 12, 13)     # the Picket's levels by rank, for packs on the Earthward side

# ---------------------------------------------------------------- quests

QUEST_ARRIVE = 'Follow the road to the Observers\' Lodge'
QUEST_CUT = 'Settle the Picket\'s barricade over the cable car\'s power, then pull yourself across the Cut along its pylons'
QUEST_THREE = 'Open the way for both peoples: light the beacons of the Earthward Dock and the Archeward Dock, and the Mast\'s lamp'
QUEST_GALLERY = 'The call has gone out. Clear the Long Gallery, and stop the Two Commands in the Observatory\'s court'
QUEST_TABLE = 'The table is laid under the Great Ear. Take your place, and sit with them'
QUEST_MAREN = 'Maren Holt has left the table. Go to her at the court\'s wall, and sit with her'
QUEST_ROOM = 'Read the Threshold: what this place remembers'
QUEST_ANSWER = 'Take your place at the table again, and sit with them'
QUEST_AEON = 'Speak to Aeon and Kairos at the table'
QUEST_DONE = 'Walk the Threshold, or return to the Center from the Landing'
# Set once by the Center's sanctum current to the Threshold when it opens (the Averted sat with, the Threshold not yet visited).
QUEST_CURRENT = 'A new Divinity current has opened in the sanctum. Step into it to follow it to the Threshold'

# ---------------------------------------------------------------- people

L = (plan.LODGE[0] + 10.0, plan.LODGE[1] + 2.0)       # before the Lodge's door
KAIROS_SPOT = (plan.LODGE[0] + 8.0, plan.LODGE[1] - 6.0)
CASSIAN_SPOT = (plan.LODGE[0] + 13.0, plan.LODGE[1] - 11.0)
PETRA_SPOT = (plan.LODGE[0] + 3.0, plan.LODGE[1] + 15.0)
LEDGER_SPOT = (plan.LODGE[0] + 16.0, plan.LODGE[1] + 17.0)
MARR_DOCK = (plan.EARTH_PAD[0] - 8.0, plan.EARTH_PAD[1] + 22.0)
MAREN_DOCK = (plan.EARTH_PAD[0] - 12.0, plan.EARTH_PAD[1] + 19.0)
VAELUN_DOCK = (plan.ARCHE_PAD[0] - 8.0, plan.ARCHE_PAD[1] - 22.0)
CAEDRA_DOCK = (plan.ARCHE_PAD[0] - 12.0, plan.ARCHE_PAD[1] - 19.0)


def at_table(key):
    (x, y), yaw = plan.chair(key, plan.TABLE_STAND)
    return (x, y), yaw


def _row(key, speaker, mesh, voice, kind, spot, show, hide, greeting, topics=(), give='', quest='', reward=None):
    (x, y), yaw = (spot if isinstance(spot[0], tuple) else (spot, 180.0))
    return (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, tuple(greeting), tuple(topics), give, quest, reward or {})


T_AEON, T_KAIROS, T_CASSIAN = at_table('Aeon'), at_table('Kairos'), at_table('Cassian')
T_MARR, T_MAREN, T_VAELUN, T_CAEDRA = at_table('Marr'), at_table('Maren'), at_table('Vaelun'), at_table('Caedra')
WALL_SPOT = (plan.PARAPET, 225.0)

# (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, greeting pages, topics, give, quest, reward)
PEOPLE = (
    # ---- the Observers' Lodge
    _row('AeonT', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', (L, 200.0), '', ',aeon_t,',
         ('You came. Good. This is the Threshold. Nobody owns it, which is why it is the only place either of them would agree to come.',
          'For a century before the war, humans and the Serene listened here together, at one instrument. It is the only thing our two peoples ever built as one, and they built it by accident.',
          'Marr and Maren are waiting in a ship off the Earthward side, Vaelun and Caedra off the Archeward. Neither ship can come down. The machines still hold the docks, and they are still at war with each other.',
          'Cross the Cut. Open both docks, and light the Mast. Then come to the table under the Great Ear. Kairos and I will lay it.'),
         (('The machines?', ('Both sides left their machines here in the first year, and nobody ever told them to stop. Their orders came from the two who will not come today. I would like to tell you that matters less than it does.',)),
          ('Who will not come?', ('The one who leads the Vigil. The Just\'s high command. They were asked. They sent their silence. I have laid chairs for them anyway.',)),
          ('Are you afraid?', ('Of the table? Yes. I have lived nine thousand years, and this is the first time I have asked anyone to sit down who had every reason not to.',))),
         ',aeon_t,', QUEST_CUT),
    _row('AeonWait', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', (L, 200.0), ',aeon_t,', ',th_open,',
         ('Both docks, and the Mast. The ships will come down when their beacons are lit. The table will wait for you.',),
         (('What will happen at the table?', ('Kairos will read the record. Then everyone will find out what they can bear to hear. I do not know more than that. Nobody does.',)),)),
    _row('KairosT', 'Kairos', 'Kairos', 'bm_george', 'human', (KAIROS_SPOT, 160.0), '', ',th_open,',
         ('Physis. Good. The record is ready. I have read it so often I could say it with my eyes shut, and I still do not know how it will sound out loud, in front of them.',
          'The Ear over the Observatory heard Divinity in 2187. Nobody alive was there. But the Threshold remembers. You have read Halcyon; you can read this place too, when it is time.'),
         (('What is in the record?', ('Everything we could find. The eleven ships. The first strike on Earth. The shot at Asteria. Meridian. Both peoples\' dead, counted the same way, side by side. That last part took me nine years.',)),
          ('Is Petra here?', ('She is. She wants the log of the first night for the record; ask her. Ledger came too. He is looking for something of the Ear\'s.',)))),
    _row('Cassian', 'Cassian', 'SM_TP_Cassian', 'bm_daniel', 'robot', (CASSIAN_SPOT, 150.0), '', ',th_open,',
         ('Cassian. I came with Kairos. I carry things for him, and I ask him questions he does not like.',
          'You are the one they talk about. I thought you would be taller. That was a joke. I have been told jokes help.'),
         (('Why did you come?', ('Because someone should be here who speaks for neither side, and who is not you. You will be busy.',)),
          ('Do you have a side?', ('I have a question. I have been carrying it since the war began. I will ask it at the table.',)))),
    _row('PetraT', 'Petra Lune', 'Petra', 'bf_isabella', 'human', (PETRA_SPOT, 250.0), '', ',th_logs,',
         ('Physis! Kairos said you would come through. I am trying to finish the record, and there is a hole in its very first page.',
          'The log of the night the Ear first heard Divinity was kept on three plates, in the observers\' first rooms, south-east of here. The Picket took one and the Cordon another. The third I can only find in the past.',
          'Bring the plates home to their rooms, and the rooms will open. I would like the record to start where it started.'),
         (('Why does it matter?', ('Because both peoples will want the story to start at the moment the other one hurt them. I want it to start at the moment somebody heard something wonderful and said: come and listen.',)),),
         ',petra_t,'),
    _row('PetraThanks', 'Petra Lune', 'Petra', 'bf_isabella', 'human', (PETRA_SPOT, 250.0), ',th_logs,', '',
         ('All three plates. The first page of the record is the first night now. Thank you.',
          'The observers left their console\'s power cell in the rooms. It kept them warm the night they heard it. Take it; I think they would have liked that.'),
         (), '', '', {'divinity': 40.0, 'note': 'Petra shares the Wise\'s stores with you. Divinity +40.'}),
    _row('LedgerT', 'Ledger', 'SM_CP_Robot', 'am_onyx', 'robot', (LEDGER_SPOT, 230.0), '', ',th_drum,',
         ('I am Ledger. I keep the Wise\'s field logs. I was at Halcyon with Kairos. Since Lighthouse Point I count my logbooks every night.',
          'I came for the Ear\'s first recording drum. The observers\' inventory says it was carried up to the Mast when they left, to be signalled out to anyone who asked. It is still at the foot of the Mast\'s rock.'),
         (('What is on it?', ('The first night\'s signal, as the Ear heard it. Nobody has played it in a hundred and twenty-five years. I would like to be the one who does.',)),),
         ',ledger_t,'),
    _row('LedgerThanks', 'Ledger', 'SM_CP_Robot', 'am_onyx', 'robot', (LEDGER_SPOT, 230.0), ',th_drum,', '',
         ('The drum. Not a scratch. I will play it tonight, at the table, if they will let me.',
          'Here: Divinity, from the Wise\'s stores. And come and listen tonight. The observers wrote that it sounds like everything at once.'),
         (), '', '', {'divinity': 80.0, 'note': 'Ledger shares the Wise\'s stores with you. Divinity +80.'}),
    # ---- the delegates at their docks, once their beacons are lit
    _row('MarrDock', 'Commodore Marr', 'Marr', 'bf_alice', 'human', (MARR_DOCK, 60.0), ',th_dock1,', ',th_open,',
         ('Commodore Marr. You remember me. I have been sitting in that ship for three days, looking at a beacon that would not light.',
          'Maren Holt and I came on the same ship. We have not said much. I do not know what to say to someone who did what she did at Morrow, and I think she feels the same about Halcyon.',
          'Go on. We will come up when the table is laid. I am not walking up that gallery while the Picket holds it. I know what it was built to do.'),
         (('Why did you come?', ('Because I told you to tell them I was on the hill. And then I thought: I could tell them myself.',)),)),
    _row('MarenDock', 'Maren Holt', 'Maren', 'af_aoede', 'human', (MAREN_DOCK, 60.0), ',th_dock1,', ',th_open,',
         ('Physis. My mother sends her love. She told me I should come. She did not tell me it would be this cold.',
          'I do not know what I am going to say at that table. I keep thinking I will know when I sit down.'),
         (('Are you ready?', ('No. I came anyway. You taught me that, on the dam. I have not decided yet whether to thank you.',)),)),
    _row('VaelunDock', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', (VAELUN_DOCK, 300.0), ',th_dock2,', ',th_open,',
         ('Physis. The Precentor of the Vigil, come to a human observatory to sit at a human table. Half of Hesper thinks I have lost my mind. The other half came to the landing to see me off.',
          'Caedra is with me. She has not stopped looking up since we came down.'),
         (('Will the Vigil listen?', ('Some of us. The rest will hear about it. That is how it starts.',)),)),
    _row('CaedraDock', 'Caedra', 'SM_YP_Caedra', 'bf_emma', 'firstone', (CAEDRA_DOCK, 300.0), ',th_dock2,', ',th_open,',
         ('There is no air out there, past the Envelope. Did you know? Nothing between you and the stars at all. Ysel would have loved this place.',
          'I am going to sit at a table with the people whose ship fired on her. I keep saying it to myself, to see whether it gets easier.'),
         (('Does it?', ('No. But it gets shorter.',)),)),
    # ---- at the table, while the Reckoning lasts
    _row('AeonTable', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', T_AEON, ',th_open,', ',reckoning,',
         ('Take your place, Physis. At the south: you came the longest way.',)),
    _row('KairosTable', 'Kairos', 'Kairos', 'bm_george', 'human', T_KAIROS, ',th_open,', ',reckoning,',
         ('The record is on the table. When you sit, I will begin.',)),
    _row('CassianTable', 'Cassian', 'SM_TP_Cassian', 'bm_daniel', 'robot', T_CASSIAN, ',th_open,', ',reckoning,',
         ('They have given me a chair. I am better at standing. I will sit in it anyway.',)),
    _row('MarrTable', 'Commodore Marr', 'Marr', 'bf_alice', 'human', T_MARR, ',th_open,', ',reckoning,',
         ('Let us get on with it.',)),
    _row('MarenTable', 'Maren Holt', 'Maren', 'af_aoede', 'human', T_MAREN, ',th_open,', ',th_rk1,',
         ('I am here. I said I would be.',)),
    _row('MarenWall', 'Maren Holt', 'Maren', 'af_aoede', 'human', WALL_SPOT, ',th_rk1,', ',th_rk2,',
         ('Leave me be. Please.',)),
    _row('MarenBack', 'Maren Holt', 'Maren', 'af_aoede', 'human', T_MAREN, ',th_rk2,', ',reckoning,',
         ('Go on. I am listening.',)),
    _row('VaelunTable', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', T_VAELUN, ',th_open,', ',reckoning,',
         ('I am ready to disagree.',)),
    _row('CaedraTable', 'Caedra', 'SM_YP_Caedra', 'bf_emma', 'firstone', T_CAEDRA, ',th_open,', ',reckoning,',
         ('Under the Ear. Of course it would be under the Ear.',)),
    # ---- afterwards
    _row('AeonDone', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', T_AEON, ',reckoning,', '',
         ('Look at them. Not one of them has left. I keep counting.',
          'You did not make them agree. You did something harder. You stayed until they could bear to.',
          'Take this from Kairos and me. It is not much. It is only Divinity, and rest. You have earned rest.'),
         (('The empty chairs.', ('They will matter later. I am afraid of how much. Not today.',)),
          ('What now?', ('Now the Dismantling: everywhere the war left something running. With this table behind you it will go differently. Not easily. Differently.',))),
         ',threshold_done,', QUEST_DONE, {'divinity': 60.0, 'heal': True, 'note': 'Aeon and Kairos share their stores. 60 Divinity, and you are fully healed.'}),
    _row('KairosDone', 'Kairos', 'Kairos', 'bm_george', 'human', T_KAIROS, ',reckoning,', '',
         ('The record is closed for today. For the first time it has two peoples\' hands in it.',
          'I wrote down what you said to Cassian. I think it is the truest line in the whole account.'),
         (('Will it hold?', ('The record will. People are harder. But a record is where you start again when the people fail.',)),)),
    _row('CassianDone', 'Cassian', 'SM_TP_Cassian', 'bm_daniel', 'robot', T_CASSIAN, ',reckoning,', '',
         ('I asked you whether it worked. I should explain. I have asked that question after everything I ever helped with. Usually the answer is no.',
          'Some of it. That is the best answer I have had in a long time.'),
         (('Who are you, Cassian?', ('Later. Today is not about me. Ask me again when there is time. I would like there to be time.',)),)),
    _row('MarrDone', 'Commodore Marr', 'Marr', 'bf_alice', 'human', T_MARR, ',reckoning,', '',
         ('The Picket is quiet. Eleven years, and I stood in front of it and said stand down, and it did. I did not expect that to be the hardest part.',),
         (('What will you tell the Just?', ('The truth. That I sat down, and nobody was harmed, and we agreed to come back. Some of them will call it treason. Let them come and sit at the table and say so.',)),)),
    _row('MarenDone', 'Maren Holt', 'Maren', 'af_aoede', 'human', T_MAREN, ',reckoning,', '',
         ('I am going to call my mother from the ship. She will want to know I stayed.',
          'Thank you. There. I decided.')),
    _row('VaelunDone', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', T_VAELUN, ',reckoning,', '',
         ('I disagreed with nearly everything. It was wonderful.',),
         (('Will the Vigil come back?', ('I will. And I will bring someone who disagrees with me.',)),)),
    _row('CaedraDone', 'Caedra', 'SM_YP_Caedra', 'bf_emma', 'firstone', T_CAEDRA, ',reckoning,', '',
         ('When we came out into the Envelope this morning I looked up, and it was only beautiful. And I did not mind. That is new.',)),
)

# ---------------------------------------------------------------- the table

# Who speaks at the table: display name, Kokoro voice, kind (Tools/build_physis_voice.py KINDS).
SPEAKERS = {'Kairos': ('Kairos', 'bm_george', 'human'), 'Marr': ('Commodore Marr', 'bf_alice', 'human'), 'Maren': ('Maren', 'af_aoede', 'human'),
            'Vaelun': ('Vaelun', 'bf_lily', 'firstone'), 'Caedra': ('Caedra', 'bf_emma', 'firstone'), 'Aeon': ('Aeon', 'bm_george', 'firstone'),
            'Cassian': ('Cassian', 'bm_daniel', 'robot')}

# The record (played while she sits at her place, standing pauses it: each line as long as its recording or its
# reading, never less than STAGE_STEP s; physis_threshold_scenario.stage_times() sets BP_Stilled.Times from them).
STAGE_ONE = (
    ('', 'Physis comes to her place at the south of the table, kneels by her chair, and stays. Nobody sits down at first. Then Aeon does, and the rest follow.'),
    ('Kairos', 'This is the Threshold. In 2187 the instrument over our heads heard Divinity for the first time. Everything since began at this table, so it seemed the right one.'),
    ('Kairos', 'The Wise have kept a record. Not of who was right. Of what happened, as near as we could find it. I will read it. Anyone may stop me.'),
    ('', 'Kairos reads. The eleven ships. The morning the sea wall broke at Halcyon. The ship that fired once on the Orrery of Asteria. Eleven years. Meridian. Nobody stops him.'),
    ('Marr', 'The record says the wall broke at fourteen minutes past seven. I was on the hill above the town. That is correct.'),
    ('Vaelun', 'And it says a human ship fired on Asteria\'s observatory. It does not say why.'),
    ('Caedra', 'I know why. They were frightened, and they did not know what they were looking at. Neither did we. We were both looking at something we did not understand, and one of us was holding a gun.'),
    ('Vaelun', 'That is very generous of you, Caedra.'),
    ('Caedra', 'It is not generous. It is what Ysel would have said, and she is not here to say it.'),
    ('Maren', 'My son flew at Meridian. He was twenty-two. I would like someone at this table to tell me what for.'),
    ('', 'Nobody answers. Nobody has an answer. Maren Holt gets up from the table, walks away across the court to the wall, and stands there with her back to all of them.'),
)
# The answer (the same way, once the room has been read).
STAGE_TWO = (
    ('Aeon', 'I knew her: the listener in the gate. She came here because she heard humans listening, and she thought anyone who listened like that could be talked to. I had forgotten that this is how it began.'),
    ('Vaelun', 'I will disagree with most of what is said at this table. I would like that written down. I would also like it written down that I came.'),
    ('Kairos', 'Both are written down.'),
    ('Marr', 'The Just will sign nothing today. I am a commodore, not the high command. But the Picket on this station answers to any officer of the Just who stands in front of it, and I am standing in front of it. It stands down.'),
    ('Caedra', 'The Cordon was set here by the one who leads the Vigil, who did not come. But AL do not know who sent them. They know who is standing in front of them. Vaelun and I are standing in front of them. It stands down.'),
    ('Kairos', 'Two chairs are empty. I am writing that down too, so nobody can say afterwards that they were not asked.'),
    ('Maren', 'I am not going to forgive anyone today. I want that understood.'),
    ('Aeon', 'Nobody is asking you to. A Reckoning is not forgiving. It is setting down what happened, where both can read it, and keeping the account together from now on.'),
    ('Maren', 'Then I will come back. That is all I will promise. I will come back to this table.'),
    ('', 'One by one, round the table, they say the same thing in their own words. Vaelun says it twice, disagreeing with herself. It is not peace. It is not nothing.'),
    ('Cassian', 'Physis. Did it work?'),
    ('', 'Physis looks round the table: at the two empty chairs, and at the eight that are not. She does not know, and she says so. "Some of it," she says. Kairos writes that down as well.'),
)
STAGE_STEP = 6.5      # seconds of sitting for the shortest line (BP_Stilled.Step, used only while Times is empty)


def stage_pages(stage):
    """The pages BP_Stilled shows: a speaker's line under their name, narration as it is."""
    return [('%s: "%s"' % (SPEAKERS[who][0], line)) if who else line for who, line in stage]


# Maren at the court's wall: sat with like one of the Stilled (Morrow's BP_Stilled): (key, name, mesh, (x, y), yaw,
# voice, kind, narration, speech, after, token, need, denied).
WALL = ('MarenAtWall', 'Maren Holt', None, plan.PARAPET, 225, 'af_aoede', 'human',
        'Physis kneels beside Maren at the court\'s wall, and stays. Maren does not look at her. Out past the crater\'s rim the stars do not move at all.',
        'You did this on the dam. You just stayed. ... I did not come here because they are sorry. I came because he would have, and because I am so tired of being the only one who is angry. ... All right. I will go back.',
        'Maren goes back to the table and sits down. Across it Kairos looks at Physis: "The Threshold remembers more than my record does. Read it, and let them see."',
        ',th_rk2,', ',th_rk1,', '')

# The echoes of 2187 (Trace Reading at the table): (key, mesh, (x, y), z offset cm or None, yaw, the line, token).
ECHOES = (
    ('Observer', 'SM_HP_Echo0', plan.ECHO_SPOTS[0][:2], None, plan.ECHO_SPOTS[0][2],
     'A young observer at her console in the night of 2187, her headphones pushed back, laughing as if she is not sure she is allowed to.~"It is not noise," she says. "It is not noise. Somebody come and listen."~The first night: she heard it first.',
     ',th_echo1,'),
    ('Director', 'SM_HP_Echo1', plan.ECHO_SPOTS[1][:2], None, plan.ECHO_SPOTS[1][2],
     'An older man stands at this table with a cup gone cold in his hand, the night\'s readings spread out in front of him.~"Then we keep listening," he says. "Whatever it is. We keep the instrument on, and we keep listening, and we write down everything."~The first night: he said to keep listening.',
     ',th_echo2,'),
    ('Listener', 'SM_AP_Serene0', plan.ECHO_SPOTS[2][:2], None, plan.ECHO_SPOTS[2][2],
     'Years later, at the foot of the court: the first of the Serene to come, tall and very still, her hands open so the observers can see they are empty.~"We heard you hearing it," she says. "May we listen with you?"~The first time: both peoples, at one instrument.',
     ',th_echo3,'),
)

THRESHOLD_TUTORIALS = (
    ('Divinity current: step into the light to travel between the Threshold and the Center.', (plan.LANDING[0] + 8.0, plan.LANDING[1] + 6.0), (.35, 2.0, 1)),
    ('The Picket\'s barricade sits on the cable car\'s power. Settle: V / |LB|     Settle dissolves it, for 10 Divinity.', (plan.PYLON_SOUTH[0] - 12.0, plan.PYLON_SOUTH[1]),
     (.6, 3.0, 1)),
    ('The pylons\' knots hold their charge again. Resonance Link: G / |LB|     Look at the knot across the Cut and link: it draws you over.',
     (plan.PYLON_SOUTH[0] - 2.0, plan.PYLON_SOUTH[1] - 4.0), (.5, 2.5, 1)),
    ('The gantry\'s stair is gone. Trace Reading: T / |LB|     What stood here bears your weight while you read.', (plan.EARTH_GANTRY[0] - 22.0, plan.EARTH_GANTRY[1] + 12.0),
     (.6, 3.0, 1)),
    ('The Vigil unwove their stair. Reweave: B / |LB|     Look at its turning slivers, and it remembers its shape.', (plan.ARCHE_GANTRY[0] - 24.0, plan.ARCHE_GANTRY[1] - 10.0),
     (.6, 3.0, 1)),
    ('The Vigil\'s ward-light. Dissonance: C / |LB|     Hold a note of your own: the ward thins inside it.', (plan.ARCHE_STILL[0] + 6.0, plan.ARCHE_STILL[1]), (.6, 3.0, 1)),
    ('The Cordon\'s lattice. Light Step: X / |LB|     Step through it as light.', (plan.ROCK_STILL[0] + 6.0, plan.ROCK_STILL[1]), (.6, 3.0, 1)),
    ('At the table, sit with them. Sit With: H / |LB|     Stay while they speak. Standing pauses them.', (plan.TABLE[0] - 12.0, plan.TABLE[1]), (.6, 3.0, 1)),
)

ARRIVAL_LINE = ('Arrival at the Threshold', 'Divinity speaks. The Threshold: it belongs to no world and to both, a small moon between the two peoples. Look up. Hardly any air, no cloud, nothing between you and every star. A lodge by the road has its lights on. Go there.')

MESSAGES = {
    'arrive': 'The Threshold.~The current has carried Physis to the empty space between the two peoples.',
    'cut': 'The barricade dissolves. Under it the cable car\'s power box hums, and the knots on both pylons light.',
    'dock1': 'The Earthward beacon lights.~High over the crater a ship of the Just turns toward it and begins to come down.',
    'dock2': 'The Archeward beacon lights.~High over the crater a ship of the Vigil turns toward it and begins to come down.',
    'mast': 'The Mast\'s lamp lights, and its old call goes out across the empty space: the table is open.',
    'called': 'Both docks are open and the Mast has called.~By the Threshold\'s old rule both peoples may come to the table. The way to it is still held: the Long Gallery, and the Two Commands at its end.',
    'commands': 'The Two Commands fall silent. Their lines fight on, but nobody is giving them orders any more.',
    'open': 'The table is laid under the Great Ear, and they are coming up the gallery to it: Marr and Maren from the Earthward side, Vaelun and Caedra from the Archeward, Aeon and Kairos and Cassian from the Lodge.',
    'ward': 'The ward-light round the beacon breaks.',
    'stair2': 'The Vigil\'s stair remembers its shape and stands against the gantry.',
    'room': 'Everyone at the table saw them: the observer, the director, the first of the Serene. For a long moment nobody says anything at all.~Take your place again.',
    'reckoning': 'The Reckoning.~On the Threshold both lines stand down: the Picket\'s amber and the Cordon\'s red go out together, and every light on the station comes on. Over the court the Great Ear turns from the horizon to the zenith, to listen again.~Physis sees further than she ever has. Ultra can now be chosen in Settings, under Graphics.',
    'heart': 'The Commands\' Core. Health Augmentation: one more Health Tank, and you are fully healed.',
    'cell': 'The Observers\' Cell. Health Augmentation: one more Health Tank, and you are fully healed.',
    'log': 'A log-plate of the first night. Petra, at the Lodge, wants all three home.',
    'logs': 'All three log-plates are home. The First Night Rooms stand open.',
    'drum': 'The Ear\'s first recording drum. Ledger, at the Lodge, will want it.',
    'cache': 'A station cache. Divinity +40.',
    'beacon_dark': 'The beacon will not light from here. Its switch is on the gantry\'s deck.',
    'mast_shut': 'The Mast\'s switch is in the lamp room, behind the Cordon\'s lattice.',
    'ward_first': 'The beacon is sealed in the Vigil\'s ward-light.',
}


def person_key(key, page):
    return 'Talk %s %d' % (key, page)


def conversation_pages(person):
    greeting, topics = person[9], person[10]
    pages = list(greeting)
    for _, answer in topics:
        pages.extend(answer)
    return pages


def stilled_text(row):
    """What shows when Maren is sat with at the wall: narration, her words, what follows (pages joined by ~)."""
    key, name, mesh, spot, yaw, voice, kind, narration, speech, after = row[:10]
    pages = [narration]
    if speech:
        pages.append('%s: "%s"' % (name.split(' ')[0], speech))
    if after:
        pages.append(after)
    return '~'.join(pages)


def voiced_lines():
    """(title, text, voice, kind) of every line voiced in a person's own voice besides conversations: Maren's words at
    the wall and every speaker's lines in the table's two stages."""
    rows = [(person_key(WALL[0], 0), WALL[8].replace('...', ','), WALL[5], WALL[6])]
    for key, stage in (('Reckoning1', STAGE_ONE), ('Reckoning2', STAGE_TWO)):
        for k, (who, line) in enumerate(stage):
            if who:
                _name, voice, kind = SPEAKERS[who]
                rows.append((person_key(key, k), line, voice, kind))
    return rows


def threshold_entries():
    """Logbook rows (category, title, text) for every scan, lock kind and enemy."""
    return [row[:3] for row in THRESHOLD_SCANS] + list(THRESHOLD_GATES) + [entry[4] for entry in THRESHOLD_ENEMIES.values()]
