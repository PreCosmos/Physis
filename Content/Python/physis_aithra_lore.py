"""Text for level 12, Aithra, the City Under the Storm (the Dismantling goes on). Divinity's scans, the people's
conversations, Sarel the Sky-warden through the Mantle's voice-stones and in the Keeper's Room, the clear sky's three
echoes, enemies, tutorials and quest messages. Voices come from Tools/build_physis_voice.py --aithra. Places are plan
metres (physis_aithra_plan: x north, y east); a z of None puts a scan marker 1.5 m above the ground, a number is
centimetres.

Conversations (PEOPLE) work as in every level: a person appears while their Show token is held (or always, '') and
until their Hide token is held; a greeting, then topics, then Leave. A row's key must be unique across every level:
BP_NPC records ,met_<key>, and skips the greeting's gifts for a key already met. The mesh field is a static mesh (the
First Ones' figures; the voice-stones Sarel speaks through).

There is no spoken stage here: the Mantle ends with an act (Reweave on its keystone), not with sitting.

All of this is new writing for the author to review (GAME_ROADMAP.md "Level 12"): the name, the Mantle, Sarel, Neris,
Tirren, the keystone, every line. In-game text names actions, not keys; only the tutorial strips show inputs.
"""
import physis_aithra_plan as plan

# ---------------------------------------------------------------- Divinity's scans

# Category, title, text, (x, y, z or None), important.
AITHRA_SCANS = (
    # Places.
    ('Rooms', 'The Lee', 'Divinity speaks. Aithra: a First Ones\' city in Arche\'s high country. Its name is their word for a clear sky. This court lies in the crag\'s lee, the one dry place the storm leaves. The current that carried you here returns to the Center from this pool. This is a Still Point.', (-490, -14, None), True),
    ('Rooms', 'The Rain Road', 'Divinity speaks. The road down into the valley. It has rained on it for eleven years without a day\'s break, and the Storm Ward walks it.', (-430, 30, None), True),
    ('Rooms', 'Lower Aithra', 'Divinity speaks. The lower city. Nine thousand lived under this sky; the Serene who stayed keep their lamps lit at noon. Vaelun of the Vigil is waiting at the Hearth Hall.', (-306, -4, None), True),
    ('Rooms', 'The Spate', 'Divinity speaks. Eleven years of rain had to go somewhere. It cut this gorge across the valley, from crag to crag, and took the Rain Road\'s bridge with it. Nothing of the bridge is left here. But it stood for nine hundred years, and the place remembers it.', (-176, -40, None), True),
    ('Rooms', 'The Parting', 'Divinity speaks. Where the ways part: west to the Mirror Court, east to the Theatre of Winds, north-east to the Chime Court, north through the Field of Rods to the Eye. This is a Still Point.', (-86, 14, None), True),
    ('Rooms', 'The Mirror Court', 'Divinity speaks. Aithra\'s forum. It was named for its polished paving long before the rain stood on it. Now it is a mirror in earnest, a hand deep.', (-40, -110, None), True),
    ('Rooms', 'The Cistern', 'Divinity speaks. The city\'s great cistern, and on its island the first of the Mantle\'s three Anchors. The walk runs out to it, but the Storm Ward unwove its last span.', (plan.WALK_SHORE[0] + 6, plan.WALK_SHORE[1] - 10, None), True),
    ('Rooms', 'The Theatre of Winds', 'Divinity speaks. Four tiers down to a stage where the weather-singers sang each season in. The second Anchor stands on the stage, sealed in its own charge.', (8, 236, None), True),
    ('Rooms', 'The Chime Court', 'Divinity speaks. A thousand chimes hung here once, and the wind played them. The third Anchor is under the Chime Hall. Its ground line has been cut, so its charge has nowhere to go but up.', (118, 150, None), True),
    ('Rooms', 'The Field of Rods', 'Divinity speaks. Five hundred rods, each holding a spark of the storm at its point. Together they hold the cloud down over the valley like pegs round a tent.', (164, -40, None), True),
    ('Rooms', 'The Eye', 'Divinity speaks. The storm\'s still centre. Inside the ward ring no rain falls and no wind blows. The Mantle\'s mast stands here, and its keeper lives here.', (plan.GATE[0] - 14, 12, None), True),
    ('Rooms', 'The Spire', 'Divinity speaks. The Mantle\'s mast: seventy metres of alloy and a needle above that. Its stair climbs the west face gallery by gallery to the Crown. One flight fell, one stands only in the past, and the Storm Ward closed the rest.', (plan.SPIRE[0] + 2, -24, None), True),
    ('Rooms', 'The Storm Crown', 'Divinity speaks. The ring the storm is gathered in. Four vanes hold the storm in it.', (plan.SPIRE[0] - 6, -6, plan.EYE_Z * 100 + plan.CROWN * 100 + 160), True),
    ('Rooms', 'The Gnomon House', 'Divinity speaks. The sky-readers kept Aithra\'s sundial here. Its door answers to daylight, and has not opened in eleven years. Neris thinks it would open for whoever remembers the sky.', (plan.LOGGIA[0] + 16, plan.LOGGIA[1] + 10, None), True),
    # Story.
    ('Story', 'The Mantle', 'Divinity speaks. A storm made on purpose. Eleven years ago, when the first human ships came, the one who leads the Vigil had it raised over Aithra so that no ship could find the city from above. It was meant to stand for a season.', (-60, -40, None), True),
    ('Story', 'The Anchors', 'Divinity speaks. Three crystal pylons sunk into the city\'s oldest places. Each one holds a third of the storm to the ground. While any of them holds, the Eye\'s gate stays veiled.', (-446, 22, None), True),
    ('Story', 'The Storm Ward', 'Divinity speaks. The Vigil\'s AL: tools, without will. They were set to keep the Mantle standing, by an order from the one who leads the Vigil, who did not come to the table. Vaelun\'s word does not reach them.', (-200, -16, None), True),
    ('Story', 'The Standing Bolt', 'Divinity speaks. The storm, coming down the Spire from the Crown into the hearth, without end. Whatever of the Mantle\'s stands near it, it keeps whole.', (plan.SPIRE[0] - 18, -8, None), True),
    ('Story', 'Eleven Years', 'Divinity speaks. Children born in Aithra since the Mantle rose have never seen a star, or their own shadow at noon. The Serene teach them the constellations from charts, indoors.', (-380, 120, None), True),
    # Items.
    ('Items', 'Ward Cache', 'Divinity speaks. A store the Storm Ward sealed and never came back for. Walk into it to take what it holds. There are others in the valley.', (-472, 28, None), True),
    ('Items', 'Divinity Current', 'Divinity speaks. A current of Divinity between Aithra and the Center. Step into its light and it will carry you across.', (-506, -6, None), True),
    ('Items', 'The Thunderhead\'s Core', 'Divinity speaks. A Health Augmentation: a knot of crystal that eleven years of lightning grew inside the Thunderhead, still warm. Walk into it: one more Health Tank, and you are fully healed.', (plan.SPIRE[0] + 8, 10, None), False),
    ('Items', 'The Gnomon', 'Divinity speaks. A Health Augmentation: Aithra\'s sundial, which has not thrown a shadow since the Mantle rose. Walk into it: one more Health Tank, and you are fully healed.', (plan.LOGGIA[0], plan.LOGGIA[1] + 4, None), False),
    ('Items', 'The Fair-Weather Chime', 'Divinity speaks. The chime Aithra rang on the first clear morning of each year. Tirren, at the Hearth Hall, would like it. Walk into it to take it.', (plan.BELL_HOUSE[0] + 4, plan.BELL_HOUSE[1] - 4, None), False),
    ('Items', 'Anchor Tine', 'Divinity speaks. An Anchor\'s tine. Strike it and it rings once, and that Anchor lets go of the storm.', (plan.CISTERN[0] + 4, plan.CISTERN[1] + 4, None), True),
)

# What each kind of lock is (Logbook entries without a marker of their own).
AITHRA_GATES = (
    ('Items', 'Sealed Vault', 'Divinity speaks. A vault sealed with a lock you can open now. Use what opens it within reach.'),
    ('Items', 'Crown Vane', 'Divinity speaks. One of the four vanes that hold the storm on the Crown. Only the sidearm can stop it.'),
)

# Enemies by level: mesh, health, scale, hover height (cm), Logbook entry, EnemyKind (0 plain, 1 turns light blows,
# 3 fast, 4 its face turns every blow). 1-6 the Storm Ward (the Vigil's AL, the Conclave's frames), 7 the Thunderhead.
AITHRA_ENEMIES = {
    1: ('SM_CE_ALMite', 5, 1.0, 130, ('Enemies', 'Ward Mite', 'Level 1. The smallest AL of the Storm Ward, slick with rain. Quick, and never alone. Five health.'), 3),
    2: ('SM_CE_ALLancer', 9, 1.0, 160, ('Enemies', 'Ward Lancer', 'Level 2. An AL that holds its distance in the rain and fires long volleys. Parry just before a bolt lands, or dodge. Nine health.'), 0),
    3: ('SM_CE_ALBulwark', 16, 1.0, 180, ('Enemies', 'Ward Bulwark', 'Level 3. A heavy AL plated against the blade. Light blows glance off it: strike heavy, Settle it, or link it to something softer. Sixteen health.'), 1),
    4: ('SM_CE_EchoHunter', 20, 1.0, 200, ('Enemies', 'Ward Hunter', 'Level 4. Fast, and it never stays put. Light Step through its volleys and strike as it turns. Twenty health.'), 3),
    5: ('SM_CE_ALReaver', 26, 1.0, 210, ('Enemies', 'Ward Reaver', 'Level 4. The Storm Ward\'s guard, set over the Anchors, the gate and the Crown. Hold your note and its volleys go out before they reach you. Twenty-six health. It is guarded. The pale ring beneath it asks for Settle: Settle close to it, then strike before the ring returns.'), 0),
    6: ('SM_CE_ALSiegeframe', 60, 1.0, 360, ('Enemies', 'Ward Siegeframe', 'Level 5, end-game. It walks the old steps by the Gnomon House, where nobody has come for years. You do not have to fight it. Sixty health. It is guarded. The green ring beneath it asks for Resonance Link: link it, then strike before the ring returns.'), 0),
    7: ('SM_KE_Thunderhead', 140, 1.0, 380, ('Enemies', 'The Thunderhead', 'Boss. The Mantle\'s AL command frame, riding its own charge in the Eye. While the Standing Bolt comes down it is mended as fast as anything can strike it: stop the Crown\'s vanes first. Then strike heavy, because light blows glance off its plates, and Settle it when it gathers itself. A hundred and forty health. It is guarded, and no blade or shot will mark it. The blue ring beneath it asks for Dissonance: bring it inside your Dissonance, then strike before the ring returns.'), 1),
}

# ---------------------------------------------------------------- quests

QUEST_ARRIVE = 'Follow the Rain Road down to Lower Aithra'
QUEST_SPATE = 'Cross the Spate: the bridge is gone, but the place remembers it'
QUEST_ANCHORS = 'Loose the Mantle\'s three Anchors: in the Cistern of the Mirror Court, on the stage of the Theatre of Winds, and under the Chime Hall'
QUEST_GATE = 'The Anchors have let go, and the veil on the Eye\'s gate has failed. Go into the Eye'
QUEST_BOLT = 'The Standing Bolt mends the Thunderhead. Climb the Spire to the Crown and stop the four vanes that hold the storm on it'
QUEST_THUNDERHEAD = 'The Bolt is out. Go down to the Eye and stop the Thunderhead'
QUEST_SAREL = 'The Mantle still stands. Go to Sarel, in the Keeper\'s Room'
QUEST_KEYSTONE = 'Reweave the Mantle\'s keystone, in the Keeper\'s Room'
QUEST_VAELUN = 'Speak to Vaelun at the Eye\'s gate'
QUEST_DONE = 'Walk Aithra under its own sky'
# Set once by the Center's sanctum current to Aithra when it opens (the Kiln stopped, Aithra not yet visited).
QUEST_CURRENT = 'A new Divinity current has opened in the sanctum. Step into it to follow it to Aithra'

# ---------------------------------------------------------------- people

VAELUN_SPOT = (plan.HALL[0] - 14.0, plan.HALL[1] - 6.0)
TIRREN_SPOT = (plan.HALL[0] - 12.0, plan.HALL[1] + 6.0)
NERIS_SPOT = (plan.PORCH[0] + 7.0, plan.PORCH[1] + 4.0)
STONE_GATE = (plan.GATE[0] - 10.0, 9.0)
STONE_EYE = (plan.SPIRE[0] - 18.0, 20.0)
SAREL_SPOT = (plan.KEEP[0] - 1.6, 2.0)              # where Sarel stands in the Keeper's Room, facing the Spire (south)
KEYSTONE_SPOT = (plan.KEEP[0] + 1.8, -3.2)          # the keystone, in the room's east half
SAREL_DONE = (plan.SPIRE[0] + 20.0, -10.0)          # where she stands once it is over, on the Eye's floor
VAELUN_GATE = (plan.GATE[0] - 9.0, -10.0)
TIRREN_DONE = (plan.BELL_HOUSE[0] + 7.0, plan.BELL_HOUSE[1] - 5.0)


def _row(key, speaker, mesh, voice, kind, spot, show, hide, greeting, topics=(), give='', quest='', reward=None):
    (x, y), yaw = (spot if isinstance(spot[0], tuple) else (spot, 180.0))
    return (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, tuple(greeting), tuple(topics), give, quest, reward or {})


STONE = 'SM_AN_Obelisk'             # a voice-stone: Sarel speaks through it

# (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, greeting pages, topics, give, quest, reward)
PEOPLE = (
    # ---- the Hearth Hall
    _row('VaelunAithra', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', (VAELUN_SPOT, 200.0), '', ',vaelun_a,',
         ('Physis. You stopped the Kiln. The Just lost something that day, and gave it up themselves. I told the Vigil it was our turn.',
          'This is Aithra. The word means a clear sky. Eleven years ago we raised a storm over it, so that no ship could find it from above. We called it the Mantle. It was to stand for a season.',
          'After the table I came to take it down. The Cordon stood down for me because I stood in front of it. The Mantle has no front. Its Ward answers to the one who leads us, who did not come.',
          'Three Anchors hold it to the ground, north of the Spate. Loose them, and the veil on the Eye\'s gate fails. The bridge is gone. I cannot cross. You read what places remember. This one remembers a bridge.'),
         (('What is the Mantle?', ('A storm with a mast in it. The Spire gathers it, the Anchors hold it down, the rods peg its edges. Under it nobody sees Aithra. Under it Aithra sees nothing either. We did not think about the second part.',)),
          ('Why does it still stand?', ('Because the order to raise it was given, and the order to lower it never was. I have asked. I was told that the ships are still up there. They are. They are bringing grain.',)),
          ('Who keeps it?', ('Sarel. Sky-warden of the Vigil. We trained together. She will speak to you through the voice-stones and she will not come out. She was the best of us at holding a thing steady. I think that is the trouble.',))),
         ',vaelun_a,', QUEST_SPATE),
    _row('VaelunWait12', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', (VAELUN_SPOT, 200.0), ',vaelun_a,', ',mantle,',
         ('The three Anchors, then the gate. Sarel is listening to every step you take. The stones carry sound both ways.',),
         (('Were you friends?', ('We are. That is why I am standing out here in the rain and not sending someone else.',)),)),
    _row('TirrenA', 'Tirren', 'SM_AP_Serene2', 'af_sky', 'firstone', (TIRREN_SPOT, 160.0), '', ',ai_chime,',
         ('I am Tirren. I keep the bells. I am eleven. I was born the week the rain started, so everyone always knows how old the storm is.',
          'The storm bell rings by itself now, in the wind. Nobody likes it. There is another one, the fair-weather chime. You ring it on the first clear morning of the year. I have never heard it.',
          'It is in the bell house, south of the hall. The Ward put a lattice on the door. If you bring it to me I will learn how to ring it, for when it is needed.'),
         (('Why keep bells nobody rings?', ('Because somebody has to know how. Neris says that is most of what keeping is.',)),
          ('Are you afraid of the sky?', ('A little. Neris showed me a picture of it. It goes all the way up.',))),
         ',tirren_a,'),
    _row('TirrenThanks', 'Tirren', 'SM_AP_Serene2', 'af_sky', 'firstone', (TIRREN_SPOT, 160.0), ',ai_chime,', ',ai_rung,',
         ('The fair-weather chime. It is lighter than I thought. ... I will not ring it yet. It would be a lie.',
          'Here. The hall keeps a store for travellers. Nobody has travelled here since before me.'),
         (), '', '', {'divinity': 80.0, 'note': 'Tirren shares the Hearth Hall\'s store with you. Divinity +80.'}),
    _row('TirrenRung', 'Tirren', 'SM_AP_Serene2', 'af_sky', 'firstone', (TIRREN_DONE, 200.0), ',ai_rung,', '',
         ('I rang it. Did you hear? I rang it and everyone came out of their houses and then nobody knew what to do, so we all just stood there, looking up.',
          'It does go all the way up.'),
         (('What will you do now?', ('Learn the stars. The real ones. Neris says the charts are close, but the charts do not move.',)),)),
    # ---- the sky-readers' porch
    _row('NerisA', 'Neris', 'SM_AP_Serene1', 'bm_fable', 'firstone', (NERIS_SPOT, 250.0), '', ',ai_sky,',
         ('You are the one Aeon speaks of. I am Neris. I read the sky for Aithra, which for eleven years has been a short job.',
          'I teach the children the constellations from charts. They learn them well. Then they ask me which way is up, and I point at the cloud, and they do not believe me.',
          'There are three places on the old steps, west of here, where this city looked at its sky. The kite steps. The singer\'s stone. The terrace. Read them for me, so that I can tell the children it is true. The Gnomon House has been shut since the day went dark. I think it will open for whoever remembers the light.'),
         (('Why did you stay?', ('Someone has to keep the count. Four thousand and fifteen days. When the sky comes back I want to be able to say how long it was gone, exactly, so that nobody can make it shorter.',)),),
         ',neris_a,'),
    _row('NerisSky', 'Neris', 'SM_AP_Serene1', 'bm_fable', 'firstone', (NERIS_SPOT, 250.0), ',ai_sky,', '',
         ('All three. The kites, the singer, the night of first light. I had the middle one wrong. I had been telling them she sang at dusk.',
          'The sky-readers left a store on the porch for whoever came asking about the weather. Take it. You asked.'),
         (), '', '', {'divinity': 40.0, 'note': 'Neris shares the sky-readers\' store with you. Divinity +40.'}),
    # ---- Sarel through the Mantle's voice-stones
    _row('SarelTown', 'Sarel', STONE, 'af_kore', 'radio', (plan.STONE_TOWN, 0.0), '', ',ai_spate,',
         ('I am Sarel, Sky-warden of the Vigil, keeper of the Mantle. You are Physis. Vaelun will tell you I will not come out. That is true.',
          'She will tell you I will not lower it. Let her think so. Turn back. There is nothing for you in the Eye.'),
         (('Why keep it standing?', ('Because I was told to, by the one I answer to. And because every night for eleven years nobody in Aithra has died of what is above the cloud. I can count that. I cannot count what the rain has cost. So I count what I can.',)),)),
    _row('SarelParting', 'Sarel', STONE, 'af_kore', 'radio', (plan.STONE_PARTING, 0.0), ',ai_spate,', ',ai_gate,',
         ('You crossed on a bridge that fell nine years ago. I heard your feet on it through the stones. I did not know the valley still had that in it.',
          'The Anchors are older than I am, and they hold. I am not going to help you. I am not going to stop you either. I want you to notice that.'),
         (('What do you want?', ('To be relieved. That is a soldier\'s word. It means somebody comes and says: you can stop now, it is mine. Nobody has come.',)),)),
    _row('SarelGate', 'Sarel', STONE, 'af_kore', 'radio', (STONE_GATE, 0.0), ',ai_gate,', ',ai_crown,',
         ('The veil is down. Listen to me. The Thunderhead keeps the Eye, and the Bolt keeps the Thunderhead. It is not mine to call off. It never was. I would rather you turned back than died forty paces from my door.',),
         (('Come out, Sarel.', ('I cannot leave the lamp.',)),)),
    _row('SarelEye', 'Sarel', STONE, 'af_kore', 'radio', (STONE_EYE, 300.0), ',ai_crown,', ',thunderhead,',
         ('The Bolt is out. I have not heard the Eye this quiet since the night we lit it.',
          'When you have finished with the Thunderhead, come in. There is something in this room I have not told Vaelun. I would rather show you than say it over the stones.'),),
    # ---- in the Keeper's Room, and afterwards
    _row('SarelKeep', 'Sarel', 'SM_KP_Sarel', 'af_kore', 'firstone', (SAREL_SPOT, 180.0), ',thunderhead,', ',mantle,',
         ('So. Here is the keeper, and here is what she keeps.',
          'That is the Mantle\'s keystone, on the floor behind me, in pieces. Whole, it lets the storm down. It was unwoven the night the Mantle rose, on the order of the one who leads us, so that no keeper could ever be made to open the sky. Not by the humans. Not by her own heart.',
          'I have not refused to lower the Mantle. I cannot. For eleven years I have let Aithra believe I will not, because a keeper who will not is a wall, and a keeper who cannot is a gap in one.',
          'You mend what has been unwoven. I have read about the bridges. I am not ordering you, and I am not forbidding you. I am asking you to wait until I have said this: I am afraid of what is up there. And I am more afraid that nothing is. Now. Open it.'),
         (('Why tell no one?', ('Vaelun would have come with every weaver in the Vigil and tried, and failed, and then Aithra would have known that its storm had no door. I thought that was worse than a keeper they could hate.',)),
          ('And if the ships are there?', ('Then they will see a city. It is what we are. We hid it for eleven years and I no longer remember what from.',))),
         ',ai_sarel,', QUEST_KEYSTONE),
    _row('SarelDone', 'Sarel', 'SM_KP_Sarel', 'af_kore', 'firstone', (SAREL_DONE, 200.0), ',mantle,', '',
         ('I came out. I had forgotten the door opened outward.',
          'There is a ship up there. One. I can see its light from here. It has been there the whole time, Vaelun says, and it is carrying grain.',
          'I kept the lamp for eleven years so that there would be one light in Aithra that the storm had not chosen. I think I can put it out now. I think I would like to see if I cast a shadow.'),
         (('What will you do?', ('Go down to the lower city, and let them say what they need to say to me. Then learn the weather again. The real kind, that nobody is holding.',)),
          ('And the one who leads the Vigil?', ('Will know by morning that the sky is open, and that her keeper opened it. I would like to be there when she is told. I will not be.',)))),
    _row('VaelunOpen', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', (VAELUN_GATE, 160.0), ',mantle,', '',
         ('I felt it go. The whole valley went quiet, and then it went bright, and I thought for a moment that something had gone wrong.',
          'Sarel has told me about the keystone. Eleven years. I stood at her voice-stone and called her stubborn. I will be a long time forgiving myself for that, and she says I am not to start yet.',
          'Take this. It is from the Eye\'s own store. It is only Divinity and rest, but you have earned both.'),
         (('The one who leads you.', ('She unwove the door behind her own keeper. I did not know that about her. I know it now, and so will the rest of the Vigil. That will matter, at the end.',)),
          ('And Aithra?', ('Look at it. It is the first time I have seen its roofs.',))),
         ',aithra_done,', QUEST_DONE, {'divinity': 60.0, 'heal': True, 'note': 'Vaelun shares the Eye\'s store with you. 60 Divinity, and you are fully healed.'}),
)

# No spoken stage at Aithra (the scenario and the voice builder read these as empty).
SPEAKERS = {}
STAGE = ()

# The clear sky's three echoes (Trace Reading on the old steps, Neris's request): (key, mesh, (x, y), z offset cm or
# None, yaw, the line, token).
ECHOES = (
    ('Kites', 'SM_AP_Serene2', plan.ECHO_SPOTS[0][:2], None, plan.ECHO_SPOTS[0][2],
     'Children on the steps with kites of blue silk, running to get them up. The sky behind them is so wide that the kites look like part of it.~"Higher! Let it have the line! It knows where it wants to go."~The sky: the kite steps.',
     ',ai_echo1,'),
    ('Singer', 'SM_AP_Serene0', plan.ECHO_SPOTS[1][:2], None, plan.ECHO_SPOTS[1][2],
     'A weather-singer on her stone before dawn, lamp at her feet, facing east. The first light comes over the crags and she lets it reach her before she makes a sound.~"There you are," she says to it. Then she sings the day in.~The sky: the singer\'s stone.',
     ',ai_echo2,'),
    ('FirstLight', 'SM_AP_Serene1', plan.ECHO_SPOTS[2][:2], None, plan.ECHO_SPOTS[2][2],
     'The night of first light: every lamp in Aithra put out at once, and the whole city on its terraces in the dark, looking up.~Nobody speaks. A child counts stars aloud until she runs out of numbers, and starts again.~The sky: the terrace, and the stars.',
     ',ai_echo3,'),
)

AITHRA_TUTORIALS = (
    ('Divinity current: step into the light to travel between Aithra and the Center.', (plan.LEE[0] + 10.0, plan.LEE[1] + 8.0), (.35, 2.0, 1)),
    ('The bridge stands only in the past. Trace Reading: T / |LB|     What stood here bears your weight while you read.',
     (plan.spate_x(plan.BRIDGE_Y) - plan.SPATE_RIM - 10.0, plan.BRIDGE_Y + 4.0), (.6, 3.0, 1)),
    ('The walk\'s last span was unwoven. Reweave: B / |LB|     Look at its turning pieces, and it remembers its shape.',
     (plan.CISTERN[0] + 2.0, plan.CISTERN[1] + plan.CISTERN_R + 8.0), (.6, 3.0, 1)),
    ('The Storm Ward\'s lattice. Light Step: X / |LB|     Step through it as light.', (plan.CISTERN[0] + 1.0, plan.CISTERN[1] + plan.CISTERN_R + 1.0), (.6, 3.0, 1)),
    ('The Anchor is sealed in its own charge. Dissonance: C / |LB|     Hold a note of your own: the charge breaks under it.',
     (plan.THEATRE[0] - 14.0, plan.THEATRE[1] - 10.0), (.6, 3.0, 1)),
    ('The Storm Ward\'s ward-wall. Settle: V / |LB|     Settle dissolves it, for 10 Divinity.', (plan.THEATRE[0] - 9.0, plan.THEATRE[1] - 6.0), (.6, 3.0, 1)),
    ('The Anchor\'s ground line was cut. Trace Reading: T / |LB|     Read where it ran. Then Resonance Link: G / |LB|     Carry the charge along it to the Earthing Basin.',
     (plan.CHIME_LINE[0] - 6.0, plan.CHIME_LINE[1] - 8.0), (.6, 3.0, 1)),
    ('The Mantle\'s keystone lies unwoven. Reweave: B / |LB|     Look at its turning pieces.', (plan.KEEP[0] - 2.0, -1.0), (.5, 2.5, 1)),
)

ARRIVAL_LINE = ('Arrival at Aithra', 'Divinity speaks. Aithra: a First Ones\' city, under a storm that was made on purpose and has not been allowed to end. Vaelun of the Vigil is in the lower city. Go to her.')

MESSAGES = {
    'arrive': 'Aithra.~The current has set Physis down in the one dry court of a city where it has rained for eleven years.',
    'spate': 'The bridge stands as it stood, for as long as she reads it.',
    'span': 'The walk\'s last span remembers its shape.',
    'anchor1': 'The tine rings once. The Cistern Anchor lets go, and far overhead a third of the cloud slackens.',
    'anchor2': 'The tine rings once. On the stage of the Theatre of Winds the second Anchor goes dark.',
    'anchor3': 'The Anchor\'s charge goes to ground through the Earthing Basin, where it should have gone eleven years ago.',
    'line': 'The ground line ran from the hall to the Listening Column, and from the column down into the Earthing Basin. The charge can be carried that way again.',
    'gate': 'All three Anchors have let go.~At the Eye the veil on the gate fails, and the way stands open.',
    'eye': 'The Standing Bolt mends the Thunderhead as fast as anything can strike it.~Put the Bolt out: four vanes hold the storm on the Crown, at the top of the Spire.',
    'crown': 'The last vane stops. Over the Crown the storm slips its ring, and the Standing Bolt goes out.~The lift-stone will take you down.',
    'thunderhead': 'The Thunderhead falls.~The Mantle still stands. In the Keeper\'s Room, Sarel has a lamp lit.',
    'mantle': 'The keystone closes, and the Mantle opens.~The rain stops as if someone had lifted a hand. The cloud tears from the Spire outward, and a low sun comes in under it, the first in eleven years.~Every roof in Aithra is shining. On the Mirror Court the sky is lying on the ground.',
    'core': 'The Thunderhead\'s Core. Health Augmentation: one more Health Tank, and you are fully healed.',
    'gnomon': 'The Gnomon. Health Augmentation: one more Health Tank, and you are fully healed.',
    'echo': 'The sky is remembered here. Neris, at the porch, wants all three.',
    'sky': 'The sky\'s record is read. The Gnomon House\'s door stands open.',
    'chime': 'The fair-weather chime. Tirren, at the Hearth Hall, will want it.',
    'cache': 'A Ward cache. Divinity +40.',
    'tine_lattice': 'The tine is behind the Storm Ward\'s lattice.',
    'tine_wall': 'The tine will not ring while the ward-wall stands over it.',
    'field_first': 'The Anchor is sealed in its own charge.',
    'line_first': 'The charge has nowhere to go. Its ground line was cut: read where it ran.',
    'keystone_wait': 'Sarel has not finished speaking.',
    'lattice': 'The lattice opens as Physis steps through it as light.',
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
    """(title, text, voice, kind) of every line voiced in a person's own voice besides conversations: none at Aithra."""
    return []


def aithra_entries():
    """Logbook rows (category, title, text) for every scan, lock kind and enemy."""
    return [row[:3] for row in AITHRA_SCANS] + list(AITHRA_GATES) + [entry[4] for entry in AITHRA_ENEMIES.values()]
