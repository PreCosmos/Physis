"""Text for level 11, Ardent, the Burning Plain (the Dismantling begins). Divinity's scans, the people's conversations,
Superintendent Calder on the Works' loudspeakers and at his console, the lake's three echoes, enemies, tutorials and
quest messages. Voices come from Tools/build_physis_voice.py --ardent. Places are plan metres (physis_ardent_plan: x
north, y east); a z of None puts a scan marker 1.5 m above the ground, a number is centimetres.

Conversations (PEOPLE) work as in every level: a person appears while their Show token is held (or always, '') and
until their Hide token is held; a greeting, then topics, then Leave. A row's key must be unique across every level:
BP_NPC records ,met_<key>, and skips the greeting's gifts for a key already met (Ardent's last Marr and Petra rows
were MarrDone and PetraThanks, the Threshold's and the Conclave's keys, until 2026-11-21). The mesh field is a MetaHuman key (Marr, Petra,
Calder: /Game/Conclave/People/<Key>/BP_<Key>) or a static mesh (Tally; the loudspeakers Calder talks through).

Calder lets go of the Kiln's lever in a spoken stage (STAGE), played line by line while Physis sits with him at the
console (BP_Stilled, Morrow's), as at the Threshold's table. A stage line with a speaker is voiced in that speaker's
voice ("Talk Console <k>"); narration is not.

All of this is new writing for the author to review (GAME_ROADMAP.md "Level 11"): the name, the Kiln, Calder, Tally,
the lake, every line. In-game text names actions, not keys; only the tutorial strips show inputs.
"""
import physis_ardent_plan as plan

# ---------------------------------------------------------------- Divinity's scans

# Category, title, text, (x, y, z or None), important.
ARDENT_SCANS = (
    # Places.
    ('Rooms', 'The Pump House', 'Divinity speaks. Ardent: a basin in Earth\'s south, and a town of the Just. This was the lake\'s pumping station; it has pumped nothing for forty years. The current that carried you here returns to the Center from this pool. This is a Still Point.', (-490, -14, None), True),
    ('Rooms', 'The Salt Road', 'Divinity speaks. The road down into the basin. The Kiln\'s lorries stopped where they stood when the war fell silent, still loaded with its cells. The Kiln Guard walks it.', (-430, 30, None), True),
    ('Rooms', 'Ardent', 'Divinity speaks. The company town. Four thousand people lived here while the Kiln paid; a few dozen stayed. Commodore Marr is waiting at the station.', (-306, -4, None), True),
    ('Rooms', 'The Rent', 'Divinity speaks. A fissure the Kiln\'s draw tore across the basin as the ground sank under it, from cliff to cliff. The Salt Road broke into it. Its pieces still lie on the bed, and they remember being a road.', (-176, -40, None), True),
    ('Rooms', 'The Junction', 'Divinity speaks. Where the ways part: west to the White Pan, east to the quarry, north-east to the rail yard, north through the Mirror Field to the Kiln. This is a Still Point.', (-86, 14, None), True),
    ('Rooms', 'The White Pan', 'Divinity speaks. Lake Ardent, fifty years ago. The Kiln drew the Divinity out of it, and the water went with it. The salt is what the lake left behind.', (-40, -110, None), True),
    ('Rooms', 'The Pan Draw', 'Divinity speaks. The first of the Kiln\'s three Draws, in the sinkhole it opened under the deepest part of the lake. The old pier still runs out to it, but its last span is gone.', (plan.PIER_SHORE[0] + 6, plan.PIER_SHORE[1] - 10, None), True),
    ('Rooms', 'The Quarry', 'Divinity speaks. The company cut its sandstone here, then sank its second Draw at the bottom of the pit. The conveyor\'s stair has been pulled apart and a rockfall chokes the haul road.', (8, 236, None), True),
    ('Rooms', 'The Rail Yard', 'Divinity speaks. The cell trains loaded here for every depot of the Just on Earth. The third Draw runs under the cell shed, and its flow climbs the yard\'s pipes to the Kiln. There is an older way down: the town\'s first well.', (118, 150, None), True),
    ('Rooms', 'The Mirror Field', 'Divinity speaks. Thirteen hundred mirrors, every one turned to the tower\'s Crown. At noon they put the whole sky\'s sun into a single point.', (164, -40, None), True),
    ('Rooms', 'The Kiln', 'Divinity speaks. The Just\'s furnace. The field\'s light comes down the tower into the Forge, and the Forge presses the ground\'s Divinity into cells. Every machine the Just have on Earth runs on what is made here.', (plan.GATE[0] - 14, 12, None), True),
    ('Rooms', 'The Forge', 'Divinity speaks. The casting floor under the tower, where the beam comes down. Whatever of the Kiln\'s stands in the beam, the beam keeps whole.', (plan.KILN[0] - 22, 14, None), True),
    ('Rooms', 'The Tower', 'Divinity speaks. Seventy metres of lattice over the Forge. Its stair climbs the west face deck by deck to the Crown. One flight burned long ago, one fell, and the Kiln Guard closed the rest.', (plan.KILN[0] + 2, -24, None), True),
    ('Rooms', 'The Crown', 'Divinity speaks. The mirror that turns the field\'s light down into the Forge. Four drives hold it on the beam.', (plan.KILN[0] - 6, -6, plan.FORGE_Z * 100 + plan.CROWN * 100 + 160), True),
    ('Rooms', 'The Boathouse', 'Divinity speaks. The lake\'s boathouse, on the old shore. Its doors have not opened since the water left. Petra Lune of the Wise thinks the lake still remembers enough to open them.', (plan.BOATHOUSE[0] + 16, plan.BOATHOUSE[1] + 10, None), True),
    # Story.
    ('Story', 'The Draws', 'Divinity speaks. Three bores sunk deep under the basin, drawing Divinity up to feed the Forge. Where they pull hardest it shows in the ground: magenta, in every crack of the salt.', (-60, -40, None), True),
    ('Story', 'The Cells', 'Divinity speaks. Forced Divinity pressed into crystal and cased in glass. When a machine of the Just breaks, its cell breaks with it, and the Divinity comes free: the crystals you have been gathering since the Grove came from here.', (-446, 22, None), True),
    ('Story', 'The Kiln Guard', 'Divinity speaks. The Kiln\'s machines, without will. They answer to one cipher, that of the Just\'s high command, which did not come to the table. Commodore Marr\'s word does not reach them.', (-200, -16, None), True),
    ('Story', 'The Beam', 'Divinity speaks. The field\'s sunlight, gathered in the Crown and sent straight down the tower. It is very bright and very hot, and it mends whatever of the Kiln\'s stands in it.', (plan.KILN[0] - 18, -8, None), True),
    ('Story', 'Fifty Years', 'Divinity speaks. Fifty years ago this basin held a lake, orchards round its south shore and a town that rowed. The Kiln was built to win a war that had not started yet. The lake went in the first ten years.', (-380, 120, None), True),
    # Items.
    ('Items', 'Works Cache', 'Divinity speaks. A company supply locker, sealed since the war fell silent. Walk into it to take what it holds. There are others in the basin.', (-472, 28, None), True),
    ('Items', 'Divinity Current', 'Divinity speaks. A current of Divinity between Ardent and the Center. Step into its light and it will carry you across.', (-506, -6, None), True),
    ('Items', 'The Crucible\'s Heart', 'Divinity speaks. A Health Augmentation: a cell that grew in the Forge\'s heat for fifty years until it was white-gold all through. Walk into it: one more Health Tank, and you are fully healed.', (plan.KILN[0] + 8, 10, None), False),
    ('Items', 'The Regatta Bell', 'Divinity speaks. A Health Augmentation: the bell that stood at the end of the lake\'s pier, rung by the first boat home. Walk into it: one more Health Tank, and you are fully healed.', (plan.BOATHOUSE[0], plan.BOATHOUSE[1] + 4, None), False),
    ('Items', 'Tally\'s Waybill', 'Divinity speaks. The last waybill of the last cell train, in its tin case. Tally, at the station, would like it. Walk into it to take it.', (plan.YARD[0] - 14, plan.YARD[1] - 20, None), False),
    # on the caisson's deck beside the valve (a z of None put it inside the caisson's drum, out of sight: review, 2026-11-22)
    ('Items', 'Draw Valve', 'Divinity speaks. A Draw\'s main valve. Strike it and it closes, and that Draw stops pulling.', (plan.SINK[0] + 3, plan.SINK[1] + 3, plan.SINK_PLATFORM_Z * 100 + 150), True),
)

# What each kind of lock is (Logbook entries without a marker of their own).
ARDENT_GATES = (
    ('Items', 'Sealed Vault', 'Divinity speaks. A vault sealed with a lock you can open now. Use what opens it within reach.'),
    ('Items', 'Crown Drive', 'Divinity speaks. One of the four drives that hold the Crown\'s mirror on the Forge. Only the sidearm can stop it.'),
)

# Enemies by level: mesh, health, scale, hover height (cm), Logbook entry, EnemyKind (0 plain, 1 turns light blows,
# 3 fast, 4 its face turns every blow). 1-6 the Kiln Guard (the Hedge's machines in the Kiln's service), 7 the Crucible.
ARDENT_ENEMIES = {
    1: ('SM_GE_Wasp', 5, 1.0, 150, ('Enemies', 'Kiln Wasp', 'Level 1. A small Just drone with a sting, out of the Hedge\'s works, its plates bleached by the sun. Quick, and never alone. Five health.'), 3),
    2: ('SM_GE_Lancet', 9, 1.0, 170, ('Enemies', 'Kiln Lancet', 'Level 2. It holds its distance over the salt and fires long volleys. Parry just before a bolt lands, or dodge. Nine health.'), 0),
    3: ('SM_GE_Burl', 16, 1.0, 190, ('Enemies', 'Kiln Burl', 'Level 3. A shell of plates round a small engine. Light blows glance off it. Strike heavy, Settle it, or link it to something softer. Sixteen health.'), 1),
    4: ('SM_GE_Palisade', 20, 1.0, 200, ('Enemies', 'Kiln Palisade', 'Level 4. A wall of staves that walks the Kiln Road. Its face turns every blow: strike its back, or link it to another machine. Twenty health.'), 4),
    5: ('SM_GE_Thresher', 26, 1.0, 220, ('Enemies', 'Kiln Thresher', 'Level 4. The Kiln Guard\'s sentry, set over the Draws, the gate and the Crown. Parry its volleys and strike while it recovers. Twenty-six health. It is guarded. The blue ring beneath it asks for Dissonance: bring it inside your Dissonance, then strike before the ring returns.'), 0),
    6: ('SM_GE_Harrow', 60, 1.0, 380, ('Enemies', 'Kiln Harrow', 'Level 5, end-game. It was built to scrape the salt off the mirrors, and it has decided the old shore is a mirror. You do not have to fight it. Sixty health. It is guarded. The pale ring beneath it asks for Settle: Settle close to it, then strike before the ring returns.'), 0),
    7: ('SM_DE_Crucible', 140, 1.0, 380, ('Enemies', 'The Crucible', 'Boss. The Kiln\'s keeper: a machine without will, borne on forced Divinity over the Forge. While the beam comes down it mends as fast as anything can strike it: put the beam out first. Then strike heavy, because light blows glance off its cradle, and Settle it when it gathers itself. A hundred and forty health. It is guarded, and no blade or shot will mark it. The silver ring beneath it asks for Trace Reading: read its trace, and strike while your reading lasts.'), 1),
}

# ---------------------------------------------------------------- quests

QUEST_ARRIVE = 'Follow the Salt Road down to Ardent'
QUEST_RENT = 'Cross the Rent: the Salt Road broke into it, and remembers being whole'
QUEST_DRAWS = 'Shut the Kiln\'s three Draws: the Pan Draw on the White Pan, the Quarry Draw, and the Yard Draw under the cell shed'
QUEST_GATE = 'The Draws are shut, and the Works\' gate has failed. Go into the Kiln'
QUEST_BEAM = 'The beam mends the Crucible. Climb the tower to the Crown and stop the four drives that hold its mirror on the Forge'
QUEST_CRUCIBLE = 'The beam is out. Take the lift down to the Forge and stop the Crucible'
QUEST_CALDER = 'The Kiln is still drawing: Calder holds its lever. Go to him in the control room, and sit with him'
QUEST_MARR = 'Speak to Commodore Marr at the Works\' gate'
QUEST_DONE = 'Walk Ardent, or travel to any Still Point you have reached: open the map'
# Set once by the Center's sanctum current to Ardent when it opens (the Reckoning done, Ardent not yet visited).
QUEST_CURRENT = 'A new Divinity current has opened in the sanctum. Step into it to follow it to Ardent'

# ---------------------------------------------------------------- people

MARR_SPOT = (plan.STATION[0] + 4.0, plan.STATION[1] - 6.0)
TALLY_SPOT = (plan.STATION[0] - 10.0, plan.STATION[1] - 5.0)
PETRA_SPOT = (plan.CAMP[0] + 7.0, plan.CAMP[1] + 4.0)
TANNOY_GATE = (plan.GATE[0] - 10.0, 9.0)
TANNOY_FORGE = (plan.KILN[0] - 18.0, 20.0)
CALDER_SEAT = (plan.CONTROL[0] - 2.9, 1.0)          # Calder at the console, beside his chair by the lever, facing the Forge (south)
CALDER_DONE = (plan.GATE[0] - 9.0, -4.0)            # where he stands once it is over: beside Marr at the gate, watching the Pan
MARR_GATE = (plan.GATE[0] - 9.0, -10.0)


def _row(key, speaker, mesh, voice, kind, spot, show, hide, greeting, topics=(), give='', quest='', reward=None):
    (x, y), yaw = (spot if isinstance(spot[0], tuple) else (spot, 180.0))
    return (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, tuple(greeting), tuple(topics), give, quest, reward or {})


# (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, greeting pages, topics, give, quest, reward)
PEOPLE = (
    # ---- the station
    _row('MarrA', 'Commodore Marr', 'Marr', 'bf_alice', 'human', (MARR_SPOT, 200.0), '', ',marr_a,',
         ('Physis. I hoped it would be you who came. Nobody sends you, I know. I hoped anyway.',
          'This is Ardent. The Kiln up there makes the cells every machine of ours runs on. After the table I came to stand it down, the way I stood down the Picket. It would not hear me.',
          'Its guard answers to the high command\'s cipher and nothing else. The high command\'s chair was empty at the table. This is what that empty chair is doing.',
          'Superintendent Calder runs it. He talks to me through the loudspeakers and will not come out. The Kiln draws its Divinity up through three bores north of the Rent. Shut them, and the Works\' gate fails. I cannot cross the Rent. You can.'),
         (('What is the Kiln?', ('A furnace for the sun. A field of mirrors puts the noon sun on the top of a tower, the tower sends it down into the Forge, and the Forge presses the ground\'s Divinity into cells. Fifty years of it. The lake was the first thing it used up.',)),
          ('Why will it not stop?', ('Because the last order it had was to keep making cells, and the only people who could countermand it would not sit down with you. I keep thinking about that table. Two empty chairs. I did not think they would cost anything this soon.',)),
          ('And Calder?', ('He is not a bad man. He is afraid. If the Kiln stops, every machine of ours on Earth runs down within a year, and he thinks that is when the ones who did not come to the table will come for us. He may be right.',))),
         ',marr_a,', QUEST_RENT),
    _row('MarrWait', 'Commodore Marr', 'Marr', 'bf_alice', 'human', (MARR_SPOT, 200.0), ',marr_a,', ',kiln,',
         ('The three Draws, then the gate. Calder is watching you on his screens. I can hear it in his voice.',),
         (('Do you trust him?', ('I trust that he will not lie to me. That is not the same thing. But it is something.',)),)),
    _row('TallyA', 'Tally', 'SM_DP_Tally', 'am_puck', 'mechanoid', (TALLY_SPOT, 160.0), '', ',ad_waybill,',
         ('Tally. Loader, cell yard, Kiln Works. I load the noon train.',
          'There has been no noon train since the fleets went quiet. I load it anyway. The wagons in the yard are full. I have started loading them twice.',
          'The yard master kept the waybills in the signal box by the cell shed. The last one is still there, I think: the one that says where the train was going. If I knew where, I could stop loading it.'),
         (('Where is the signal box?', ('By the cell shed, in the yard, north of the Rent. The Kiln Guard latticed it shut, like the shed. I am not built to step through lattices. I am built to lift.',)),
          ('Why does it matter?', ('Because a load is not a load until it has somewhere to go. I would like to know where.',))),
         ',tally_a,'),
    _row('TallyThanks', 'Tally', 'SM_DP_Tally', 'am_puck', 'mechanoid', (TALLY_SPOT, 160.0), ',ad_waybill,', '',
         ('The waybill. ... Depot Nine. The Meridian Front. A place that is not there any more.',
          'Then I can stop. Thank you. Here: Divinity, from the yard\'s stores. And I am going to sit down. I have never sat down.'),
         (), '', '', {'divinity': 80.0, 'note': 'Tally shares the yard\'s stores with you. Divinity +80.'}),
    # ---- the Wise's camp
    _row('PetraA', 'Petra Lune', 'Petra', 'bf_isabella', 'human', (PETRA_SPOT, 250.0), '', ',ad_lake,',
         ('Physis! The Wise sent me to record the first Dismantling. Kairos says that for once it should be written down while it happens, and not afterwards.',
          'There is something I want for the record first. The lake. Nobody here under fifty remembers it, and the old ones have stopped talking about it.',
          'You can read what a place remembers. The old shore, west of the town past the camp, by the boathouse: the beach, the slipway, the regatta pier. Read them for me. The boathouse has been shut since the water went. I think it will open for whoever remembers the lake.'),
         (('Why the lake?', ('Because the Kiln will be written down as what the Just built. I want it written down that there was a lake, and what it cost.',)),),
         ',petra_a,'),
    _row('PetraLake', 'Petra Lune', 'Petra', 'bf_isabella', 'human', (PETRA_SPOT, 250.0), ',ad_lake,', '',
         ('All three. The swimmers, the boat-builder, the race. I have written them on the first page. The Kiln can go on the second.',
          'The Wise left a store at the camp for whoever came through. Take it. Kairos would want you to.'),
         (), '', '', {'divinity': 40.0, 'note': 'Petra shares the Wise\'s stores with you. Divinity +40.'}),
    # ---- Calder on the Works' loudspeakers
    _row('CalderTown', 'Superintendent Calder', 'SM_DN_Tannoy', 'bm_lewis', 'radio', (plan.TANNOY_TOWN, 0.0), '', ',ad_rent,',
         ('This is Superintendent Calder of the Kiln Works. You are the one they call Physis. I have read the Wise\'s account of Halcyon, and of Morrow. I want to say that I understand what you are trying to do.',
          'I also want to say that the Kiln does not stop. Not for the commodore, and not for you. Please turn round.'),
         (('Why not?', ('Because every machine of the Just on Earth runs on what we make here. Stop the Kiln, and in a year we have nothing. And the ones who did not come to your table are still out there.',)),)),
    _row('CalderJunction', 'Superintendent Calder', 'SM_DN_Tannoy', 'bm_lewis', 'radio', (plan.TANNOY_JUNCTION, 0.0), ',ad_rent,', ',ad_gate,',
         ('You crossed the Rent. I watched the road knit itself together under you on the screens. I had forgotten it was ever a road.',
          'The Draws are deep, and old. You will not find them easy. I am not going to help you.'),
         (('What did the Kiln cost?', ('The lake. The orchards. The wells. My father built it, and he said it was cheap at the price. He was talking about the war.',)),)),
    _row('CalderGate', 'Superintendent Calder', 'SM_DN_Tannoy', 'bm_lewis', 'radio', (TANNOY_GATE, 0.0), ',ad_gate,', ',ad_crown,',
         ('The gate has failed. So. The Crucible keeps the Forge, and the beam keeps the Crucible. I am telling you that because I would rather you turned back than died in there.',),
         (('Come out, Calder.', ('No.',)),)),
    _row('CalderForge', 'Superintendent Calder', 'SM_DN_Tannoy', 'bm_lewis', 'radio', (TANNOY_FORGE, 300.0), ',ad_crown,', ',crucible,',
         ('You put the beam out. Fifty years it has come down. My father would have... It does not matter what he would have done.',
          'Do what you came to do. I am in the control room. I will be here when it is over.'),),
    # ---- at the console, and afterwards
    _row('CalderConsole', 'Superintendent Calder', 'Calder', 'bm_lewis', 'human', (CALDER_SEAT, 180.0), ',crucible,', ',kiln,',
         ('Leave me be. I am holding the Kiln. Someone has to.',)),
    _row('CalderDone', 'Superintendent Calder', 'Calder', 'bm_lewis', 'human', (CALDER_DONE, 210.0), ',kiln,', '',
         ('I let go of the lever. I did not know I could.',
          'When I was a boy I swam out along the pier to the bell and back, every summer. I had forgotten the bell. I had forgotten that the lake was cold.',
          'I do not know if I have just left us with nothing. I know I could not hold it any longer.'),
         (('What will you do?', ('Watch the water. Then go to the council with the commodore and tell them the Kiln is stopped, and why, and take what they say.',)),
          ('And the machines?', ('A year. Less, for the old ones. We had better use the year.',)))),
    _row('MarrKiln', 'Commodore Marr', 'Marr', 'bf_alice', 'human', (MARR_GATE, 160.0), ',kiln,', '',
         ('The Kiln is quiet. Calder came down to the gate and stood next to me, and neither of us said anything for a long time. Then he said: look at the Pan.',
          'There is water on it. A hand deep, from the old shore to the cliffs. I watched the sky come out on it.',
          'Take this. It is from the Kiln\'s own stores. It is only Divinity and rest, but you have earned both.'),
         (('What happens to the machines?', ('They will run down. A year, Calder says. I will tell the Just that, and some of them will be very frightened, and then I will tell them about the table, and some of them will listen.',)),
          ('The empty chairs.', ('I keep counting them too.',))),
         ',ardent_done,', QUEST_DONE, {'divinity': 60.0, 'heal': True, 'note': 'Commodore Marr shares the Kiln\'s stores with you. 60 Divinity, and you are fully healed.'}),
)

# ---------------------------------------------------------------- Calder at the console

# Who speaks in the stage: display name, Kokoro voice, kind (Tools/build_physis_voice.py KINDS).
SPEAKERS = {'Calder': ('Calder', 'bm_lewis', 'human')}

# Played while she sits beside Calder at the console (a line every STAGE_STEP s; standing pauses it). The last line
# gives ,kiln,.
STAGE = (
    ('', 'Calder stands at the console beside his worn chair, his hand on the master lever. Below the window the Forge is dark. He does not turn round. Physis kneels beside him, and stays.'),
    ('Calder', 'It is a dead man\'s lever. You shut the Draws\' valves; this holds the bores open under them. If I let go, the bores close and the Kiln stops. That is all it does.'),
    ('Calder', 'My father built this. He used to bring me up here at noon to watch the beam come down. He said: that is the sun, doing what we tell it.'),
    ('Calder', 'I have held this lever since the fleets went silent at Meridian. I have not let go of it once. I sleep in this chair.'),
    ('Calder', 'They told us the cells were all that stood between Earth and the First Ones. I believed it. I still believe it, a little. Do you know what it is like, to believe something a little, for eleven years?'),
    ('', 'Physis does not answer. She stays. Far off, the station clock strikes noon for a train that is not coming.'),
    ('Calder', 'There was a lake. I swam in it. There was a bell at the end of the pier, and the first boat home rang it, and the whole town cheered as if we had won something.'),
    ('Calder', '... I am so tired.'),
    ('', 'His hand opens. The lever goes back on its spring, slowly, and somewhere deep under the basin three bores close one after another, like doors.'),
)
STAGE_STEP = 6.5      # seconds of sitting per line


def stage_pages(stage=STAGE):
    """The pages BP_Stilled shows: a speaker's line under their name, narration as it is."""
    return [('%s: "%s"' % (SPEAKERS[who][0], line)) if who else line for who, line in stage]


# The lake's three echoes (Trace Reading on the old shore, Petra's request): (key, mesh, (x, y), z offset cm or None,
# yaw, the line, token).
ECHOES = (
    ('Swimmers', 'SM_HP_Echo0', plan.ECHO_SPOTS[0][:2], None, plan.ECHO_SPOTS[0][2],
     'Children running into the water off the old beach, shrieking at the cold. One boy swims out further than the others and floats on his back, looking at the sky.~"Ezra! Come in! Your father is calling!"~The lake: the summer beach.',
     ',ad_echo1,'),
    ('Builder', 'SM_HP_Echo1', plan.ECHO_SPOTS[1][:2], None, plan.ECHO_SPOTS[1][2],
     'A woman planing a hull on the slipway, shavings curling round her boots, the water lapping at the foot of the slip.~"She will float," she tells nobody. "They all float, if you are patient."~The lake: the boat-builder.',
     ',ad_echo2,'),
    ('Regatta', 'SM_HP_Echo2', plan.ECHO_SPOTS[2][:2], None, plan.ECHO_SPOTS[2][2],
     'The regatta: the whole town out along the pier, flags on every boat, and a bell on a post at the end of it.~The first boat home rings the bell, and the town cheers as if it had won a war.~The lake: the race, and the bell.',
     ',ad_echo3,'),
)

ARDENT_TUTORIALS = (
    ('Divinity current: step into the light to travel between Ardent and the Center.', (plan.PUMP_HOUSE[0] + 10.0, plan.PUMP_HOUSE[1] + 8.0), (.35, 2.0, 1)),
    ('The road broke into the Rent. Reweave: B / |LB|     Look at its turning pieces, and it remembers being a road for a while.',
     (plan.rent_x(plan.ROAD_CROSS_Y) - plan.RENT_RIM - 10.0, plan.ROAD_CROSS_Y + 4.0), (.6, 3.0, 1)),
    ('The pier\'s last span stands only in the past. Trace Reading: T / |LB|     What stood here bears your weight while you read.',
     (plan.SINK[0] + 2.0, plan.SINK[1] + plan.SINK_R + 8.0), (.6, 3.0, 1)),
    ('The Kiln Guard\'s barricade. Settle: V / |LB|     Settle dissolves it, for 10 Divinity.', (plan.KILN[0] - 4.0, plan.LANE_A - 6.0), (.6, 3.0, 1)),
    ('The forced field round the Draw. Dissonance: C / |LB|     Hold a note of your own: the field breaks under it.', (plan.QUARRY[0] - 14.0, plan.QUARRY[1] - 10.0),
     (.6, 3.0, 1)),
    ('The Kiln Guard\'s lattice. Light Step: X / |LB|     Step through it as light.', (plan.SHED[0] - 26.0, plan.SHED[1] - 14.0), (.6, 3.0, 1)),
    ('The Draw\'s flow. Resonance Link: G / |LB|     Link the bore, carry its flow to the yard\'s water tower, then down the old well.', (plan.WELL[0] + 8.0, plan.WELL[1] + 8.0),
     (.6, 3.0, 1)),
    ('Calder holds the lever. Sit With: H / |LB|     Stay while he speaks. Standing pauses him.', (plan.CONTROL[0] - 8.0, -4.0), (.5, 2.5, 1)),
)

# Still Point travel (the level's gain): what the pause menu's map says.
TRAVEL_TUTORIAL = ('Still Point travel: open the map (M / |View|), choose a Still Point with up and down, and confirm (E / |A|) twice.',
                   (plan.CONTROL[0] - 14.0, -8.0), (.6, 3.0, 1))
TRAVEL_TITLE = 'STILL POINTS'
TRAVEL_HELP = 'Up and down choose. Confirm twice to travel.'
TRAVEL_ASK = 'Confirm again to travel to %s.'
TRAVEL_HERE = 'You are here.'
TRAVEL_REFUSE = 'Not from here. Divinity cannot reach you in this place.'
TRAVEL_LOCKED = 'Still Points are not joined yet.'

ARRIVAL_LINE = ('Arrival at Ardent', 'Divinity speaks. Ardent: a basin in Earth\'s south, at noon. Something here has been drawing Divinity up out of the ground for fifty years, and the ground has let it. Commodore Marr is in the town below. Go to her.')

MESSAGES = {
    'arrive': 'Ardent.~The current has set Physis down at noon, on the rim of a basin of salt and red rock.',
    'rent': 'The road remembers being whole, and holds, for a while.',
    'draw1': 'The Pan Draw\'s valve closes. Under the sinkhole something lets go of the lake bed.',
    'draw2': 'The Quarry Draw\'s valve closes. The pit goes quiet.',
    'draw3': 'The Yard Draw\'s flow goes back down the old well, where it came from.',
    'gate': 'All three Draws are shut.~At the Kiln the forced seal on the Works\' gate fails, and the doors stand open.',
    'forge': 'The beam mends the Crucible as fast as anything can strike it.~Put the beam out: the Crown\'s mirror is held on the Forge by four drives, at the top of the tower.',
    'crown': 'The last drive stops. Over the Crown the mirror swings off true, and the beam goes out.~The lift will take you down.',
    'crucible': 'The Crucible falls.~The Draws\' valves are shut, but the bores under them still draw. In the control room, Superintendent Calder has his hand on the master lever.',
    'kiln': 'The Kiln stops.~Across the basin the mirrors turn their faces up to the sky, and the magenta drains out of the salt. Water comes up through the White Pan, a hand deep, from the old shore to the cliffs.~Divinity runs freely through Earth again. Every Still Point you have stood in, on any world, is one step from every other: open the map, and choose one.',
    'heart': 'The Crucible\'s Heart. Health Augmentation: one more Health Tank, and you are fully healed.',
    'bell': 'The Regatta Bell. Health Augmentation: one more Health Tank, and you are fully healed.',
    'echo': 'The lake remembers. Petra, at the camp, wants all three.',
    'lake': 'The lake\'s record is read. The boathouse\'s doors stand open.',
    'waybill': 'Tally\'s waybill. Tally, at the station, will want it.',
    'cache': 'A Works cache. Divinity +40.',
    'valve_shut': 'The valve will not turn while the barricade sits on it.',
    'field_first': 'The Draw is sealed in a forced field.',
    'stair': 'The conveyor\'s stair remembers its shape.',
    'lattice': 'The lattice opens as Physis steps through it as light.',
    'travel': 'Still Point travel. Every Still Point you have reached, on any world, is on the map now.',
}


def person_key(key, page):
    return 'Talk %s %d' % (key, page)


def conversation_pages(person):
    greeting, topics = person[9], person[10]
    pages = list(greeting)
    for _, answer in topics:
        pages.extend(answer)
    return pages


def voiced_lines():
    """(title, text, voice, kind) of every line voiced in a person's own voice besides conversations: every speaker's
    line in Calder's stage at the console."""
    rows = []
    for k, (who, line) in enumerate(STAGE):
        if who:
            _name, voice, kind = SPEAKERS[who]
            rows.append((person_key('Console', k), line.replace('...', ','), voice, kind))
    return rows


def ardent_entries():
    """Logbook rows (category, title, text) for every scan, lock kind and enemy."""
    return [row[:3] for row in ARDENT_SCANS] + list(ARDENT_GATES) + [entry[4] for entry in ARDENT_ENEMIES.values()]
