"""Text for level 13, Fallow, the City Given Back (Act 5, the Offer: the first holdout). Divinity's scans, the people's
conversations, Marshal Roth on the Assembly's public-address horns and at the Redoubt's door, the city's three echoes,
enemies, tutorials and quest messages. Voices come from Tools/build_physis_voice.py --fallow. Places are plan metres
(physis_fallow_plan: x north, y east); a z of None puts a scan marker 1.5 m above the ground, a number is centimetres.

Conversations (PEOPLE) work as in every level: a person appears while their Show token is held (or always, '') and
until their Hide token is held; a greeting, then topics, then Leave. A row's key must be unique across every level:
BP_NPC records ,met_<key>, and skips the greeting's gifts for a key already met. The mesh field is a static mesh
(Cassian, Tiller; the horns and the intercom Roth speaks through) or a MetaHuman's name (Maren: the scenario's LOOKS).

The spoken stage (STAGE) is played while Physis sits at the Redoubt's door (BP_Stilled, key STAGE_KEY). It is the first
sitting in the game that does not change the answer: its last line gives ,fa_roth, and the door stays shut.

Two tokens are the director's to give: ,fa_planted, (the Cipher settled and TillerThanks met) and ,fa_maren_after,
(the Cipher settled and MarenRecord met), so that Tiller's and Maren's last rows never stand beside their earlier ones.

All of this is new writing for the author to review (GAME_ROADMAP.md "Level 13"): the name, the Clearance, the
Cipher, Marshal Roth and her daughter, Tiller, every line. The book (ch. XII-XIII) gives the Offer, the faction among
the Just that Cassian failed to bring across, and that Physis sat with each of them and it did not change the
problem. In-game text names actions, not keys; only the tutorial strips show inputs.
"""
import physis_fallow_plan as plan

_CUT = plan.cut_x(plan.TRAM_Y)

# ---------------------------------------------------------------- Divinity's scans

# Category, title, text, (x, y, z or None), important.
FALLOW_SCANS = (
    # Places.
    ('Rooms', 'The Verge', 'Divinity speaks. Fallow: the Just\'s capital on Earth, in spring. This was a slip road off the ring motorway. Nobody has driven it in eleven years, and the hedges have met over it. The current that carried you here returns to the Center from this pool. This is a Still Point.', (-490, 26, None), True),
    ('Rooms', 'The Parkway', 'Divinity speaks. Six lanes into the city, under cherry trees that were planted to be looked at from a car. The cars are still here. The Order walks between them.', (-430, 66, None), True),
    ('Rooms', 'Orchard Square', 'Divinity speaks. The square at the foot of the Parkway, and the one orchard in Fallow that somebody kept. The people who came back are camped here, in the tram depot. Cassian is with them, and Maren Holt.', (-306, 40, None), True),
    ('Rooms', 'The Fallow Cut', 'Divinity speaks. Fallow\'s canal. On the night of the Clearance the Just blew its nine bridges themselves, so that nobody could walk back in. The tramway\'s middle pier is still standing, and so are the masts that carried its wire.', (_CUT - plan.CUT_RIM - 16, plan.TRAM_Y - 12, None), True),
    ('Rooms', 'The Crossing', 'Divinity speaks. Where the ways part: west through Founders\' Park to the Lido, east to the Bowl, north-east to Central Station, north-west to the Mast on Exchange Square, and north up Capitol Avenue to the Close. This is a Still Point.', (-86, 28, None), True),
    ('Rooms', 'Founders\' Park', 'Divinity speaks. The city\'s park. Nobody has mown it in eleven springs, and it has gone back to meadow: poppy, cornflower, buttercup, to the knee.', (-48, -140, None), True),
    ('Rooms', 'The Lido', 'Divinity speaks. Fallow\'s open-air pool, drained the week the city was cleared. The first Repeater stands on the Rock in its middle, where the diving boards were. The footbridge out to it is gone.', (plan.LIDO[0] + 4, plan.LIDO[1] + plan.LIDO_R + 12, None), True),
    ('Rooms', 'The Bowl', 'Divinity speaks. The concert bowl, cut into the eastern hills: four tiers down to a stage. Forty thousand people could sit here. The second Repeater stands on the stage, under the band shell.', (6, 232, None), True),
    ('Rooms', 'Central Station', 'Divinity speaks. Six platforms in a cutting under the street, and a shed of iron arches over them with the glass gone. The third Repeater is on the signal cabin. The signal bridge runs out to it, but its last span fell.', (150, 96, None), True),
    ('Rooms', 'Exchange Square', 'Divinity speaks. The telephone exchange stood here. The Just pulled it down and kept the tower. This is a Still Point.', (118, -100, None), True),
    ('Rooms', 'The Cipher Mast', 'Divinity speaks. The Cipher\'s aerial: sixty metres of riveted steel to the Crown, and a needle above that. Its stair climbs the west face gallery by gallery. The Order closed some of it, and some of it fell.', (plan.MAST[0] + 2, plan.MAST[1] - 26, None), True),
    ('Rooms', 'The Mast\'s Crown', 'Divinity speaks. The Mast\'s top gallery. Four horns send the Cipher out over the city, and hold the Close\'s shutter down.', (plan.MAST[0] - 6, plan.MAST[1] - 6, plan.MAST_Z * 100 + plan.CROWN * 100 + 160), True),
    ('Rooms', 'Capitol Avenue', 'Divinity speaks. The avenue up to the Assembly. Parades came down it. The cherries along it were a gift from every district of the city, one tree each. This is a Still Point.', (226, -4, None), True),
    ('Rooms', 'The Close', 'Divinity speaks. The Assembly\'s walled precinct. The city\'s council met here for two hundred years before the Just made it a headquarters. The command frame that keeps it has not left the court since.', (plan.GATE[0] - 14, 14, None), True),
    ('Rooms', 'The Assembly', 'Divinity speaks. The council hall. Its dome came down in the fourth winter and nobody was here to hear it. Under its floor is the Redoubt.', (plan.ASSEMBLY[0] - 9, -6, None), True),
    ('Rooms', 'Fallow\'s Old Quarter', 'Divinity speaks. The oldest streets in Fallow, west of the square. The market was here, and the tram to the school, and the Clockhouse the founders built. Maren wants what these streets remember.', (-266, -136, None), True),
    ('Rooms', 'The Clockhouse', 'Divinity speaks. The founders\' clock was kept here and wound by hand every morning. Its door has a keeper\'s lock, and it has not opened since the keeper was put on a lorry. Maren thinks it would open for whoever remembers the city.', (plan.CLOCKHOUSE[0] + 16, plan.CLOCKHOUSE[1] + 10, None), True),
    # Story.
    ('Story', 'The Offer', 'Divinity speaks. At the Threshold you offered them what I am: a life that does not end, for anyone willing to be carried by it. Most of them said yes. Two small groups said no. One of them is under this city.', (-470, 70, None), True),
    ('Story', 'The Clearance', 'Divinity speaks. In the war\'s first spring the Just\'s high command went down under the Assembly, and had the city emptied in one night so that it could never be a target. Two million people, by lorry and by tram. They were told it was for a season.', (-340, 6, None), True),
    ('Story', 'The Cipher', 'Divinity speaks. The standing order. The Redoubt sends it, the Mast and three Repeaters carry it, and every machine of the Just that never stood down is listening for it: the Picket was, and the Kiln Guard. It says one thing. Hold.', (-60, -20, None), True),
    ('Story', 'The Order', 'Divinity speaks. The machines the Cipher holds here: the Hedge\'s frames in the high command\'s grey-green. They have no will. They have had the same order for eleven years and nothing in them can question it.', (-200, 36, None), True),
    ('Story', 'The Redoubt', 'Divinity speaks. The Just\'s deep command, under the Assembly: forty-one people, who have not come up since the Clearance. Cassian went down to its door before you came. It did not open.', (plan.GATE[0] - 30, -14, None), True),
    ('Story', 'Eleven Springs', 'Divinity speaks. Nothing here was planted. The roots came up through the asphalt by themselves, and the birds brought the rest. A city takes about eleven years to stop being one.', (40, 30, None), True),
    # Items.
    ('Items', 'Order Cache', 'Divinity speaks. A store the Order sealed and never came back for. Walk into it to take what it holds. There are others in the city.', (-472, 68, None), True),
    ('Items', 'Divinity Current', 'Divinity speaks. A current of Divinity between Fallow and the Center. Step into its light and it will carry you across.', (-506, 34, None), True),
    ('Items', 'The Adjutant\'s Seal', 'Divinity speaks. A Health Augmentation: the high command\'s seal, which the Adjutant carried in its frame so that every order it passed on was signed. Walk into it: one more Health Tank, and you are fully healed.', (plan.CLOSE[0] + 8, 10, None), False),
    ('Items', 'The Founders\' Clock', 'Divinity speaks. A Health Augmentation: the clock Fallow was founded by, stopped at the hour of the Clearance. Walk into it: one more Health Tank, and you are fully healed.', (plan.CLOCKHOUSE[0], plan.CLOCKHOUSE[1] + 4, None), False),
    ('Items', 'The Seed Tin', 'Divinity speaks. A biscuit tin of seed packets from the kiosk on the square: beans, marigold, a pear grafted in the city\'s first year. Tiller, in the orchard, would like it. Walk into it to take it.', (plan.KIOSK[0] + 4, plan.KIOSK[1] - 4, None), False),
    ('Items', 'Repeater Breaker', 'Divinity speaks. A Repeater\'s breaker. Throw it and that Repeater stops carrying the Cipher.', (plan.LIDO[0] + 4, plan.LIDO[1] + 4, None), True),
    ('Items', 'The Cipher Drum', 'Divinity speaks. The machine that says Hold. It is not hard to stop. It was never guarded against being asked.', (plan.ASSEMBLY[0] - 3, 4, None), True),
)

# What each kind of lock is (Logbook entries without a marker of their own).
FALLOW_GATES = (
    ('Items', 'Sealed Vault', 'Divinity speaks. A vault sealed with a lock you can open now. Use what opens it within reach.'),
    ('Items', 'Mast Horn', 'Divinity speaks. One of the four horns on the Mast\'s Crown. Only the sidearm can stop it.'),
)

# Enemies by level: mesh, health, scale, hover height (cm), Logbook entry, EnemyKind (0 plain, 1 turns light blows,
# 3 fast, 4 its face turns every blow). 1-6 the Order (the Hedge's machines under the Cipher), 7 the Adjutant.
FALLOW_ENEMIES = {
    1: ('SM_GE_Wasp', 5, 1.0, 150, ('Enemies', 'Order Wasp', 'Level 1. A small Just drone with a sting, grey-green, with moss in its seams. Quick, and never alone. Five health.'), 3),
    2: ('SM_GE_Lancet', 9, 1.0, 170, ('Enemies', 'Order Lancet', 'Level 2. It holds its distance down the long streets and fires long volleys. Parry just before a bolt lands, or dodge. Nine health.'), 0),
    3: ('SM_GE_Burl', 16, 1.0, 190, ('Enemies', 'Order Burl', 'Level 3. A shell of plates round a small engine. Light blows glance off it. Strike heavy, Settle it, or link it to something softer. Sixteen health.'), 1),
    4: ('SM_GE_Palisade', 20, 1.0, 200, ('Enemies', 'Order Palisade', 'Level 4. A wall of staves that walks the avenues. Its face turns every blow: strike its back, or link it to another machine. Twenty health.'), 4),
    5: ('SM_GE_Thresher', 26, 1.0, 220, ('Enemies', 'Order Thresher', 'Level 4. The Order\'s guard, set over the Repeaters, the gate and the Crown. Parry its volleys and strike while it recovers. Twenty-six health. It is guarded. The green ring beneath it asks for Resonance Link: link it, then strike before the ring returns.'), 0),
    6: ('SM_GE_Harrow', 60, 1.0, 380, ('Enemies', 'Order Harrow', 'Level 5, end-game. It was set to keep the Old Quarter empty, and it still does. You do not have to fight it. Sixty health. It is guarded. The blue ring beneath it asks for Dissonance: bring it inside your Dissonance, then strike before the ring returns.'), 0),
    7: ('SM_FE_Adjutant', 140, 1.0, 380, ('Enemies', 'The Adjutant', 'Boss. The high command\'s frame, which has passed the Redoubt\'s orders up to the Mast for eleven years. While any Repeater carries the Cipher it is mended as fast as anything can strike it: silence all three first. Then strike heavy, because light blows glance off its plates. A hundred and forty health. It is guarded, and no blade or shot will mark it. The pale ring beneath it asks for Settle: Settle close to it, then strike before the ring returns.'), 1),
}

# ---------------------------------------------------------------- quests

QUEST_ARRIVE = 'Follow the Parkway down to Orchard Square'
QUEST_CUT = 'Cross the Cut: the bridges are gone, but the tramway\'s pier and its masts still stand'
QUEST_FOUR = 'Silence the Cipher\'s three Repeaters (on the Rock in the Lido, on the stage of the Bowl, on the signal cabin at Central Station) and stop the four horns on the Mast, in any order'
QUEST_GATE = 'The Mast\'s horns have stopped, and the Close\'s shutter has lifted. Go up Capitol Avenue into the Close'
QUEST_FEED = 'The Cipher mends the Adjutant. Silence the three Repeaters: in the Lido, at the Bowl, and at Central Station'
QUEST_ADJUTANT = 'The Repeaters are silent. Stop the Adjutant in the Close'
QUEST_ROTH = 'Go into the Assembly, to the Redoubt\'s door, and sit with Marshal Roth'
QUEST_CIPHER = 'The door stays shut. Settle the Cipher Drum, in the Assembly'
QUEST_CASSIAN = 'Speak to Cassian at the Close\'s gate'
QUEST_DONE = 'Walk Fallow in the quiet'
# Set once by the Center's sanctum current to Fallow when it opens (the Mantle open, Fallow not yet visited).
QUEST_CURRENT = 'A new Divinity current has opened in the sanctum. Step into it to follow it to Fallow'

# ---------------------------------------------------------------- people

CASSIAN_SPOT = (plan.DEPOT[0] - 14.0, plan.DEPOT[1] + 8.0)
MAREN_SPOT = (plan.DEPOT[0] - 10.0, plan.DEPOT[1] + 18.0)
TILLER_SPOT = (plan.ORCHARD[0] + 6.0, plan.ORCHARD[1] - 5.0)
TILLER_DONE = (plan.ORCHARD[0] - 4.0, plan.ORCHARD[1] + 4.0)      # by the row it has planted
CASSIAN_GATE = (plan.GATE[0] - 9.0, -10.0)
MAREN_GATE = (plan.GATE[0] - 11.0, 8.0)
ROTH_SEAT = (plan.ASSEMBLY[0] + 2.8, 1.0)             # the Redoubt door's intercom, in the hall's north wall: the stage's place
CIPHER_SPOT = (plan.ASSEMBLY[0] + 0.2, 4.8)           # the Cipher Drum, in the hall's east half (4.6 m from the door's grille)


def _row(key, speaker, mesh, voice, kind, spot, show, hide, greeting, topics=(), give='', quest='', reward=None):
    (x, y), yaw = (spot if isinstance(spot[0], tuple) else (spot, 180.0))
    return (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, tuple(greeting), tuple(topics), give, quest, reward or {})


HORN = 'SM_FN_Horn'                 # a public-address horn: Roth speaks through it
INTERCOM = 'SM_GP_Intercom'         # the Redoubt door's intercom, once it is over (the Grove's post)
ROTH_VOICE = 'af_heart'

# (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, greeting pages, topics, give, quest, reward)
PEOPLE = (
    # ---- the tram depot
    _row('CassianFallow', 'Cassian', 'SM_TP_Cassian', 'bm_daniel', 'robot', (CASSIAN_SPOT, 120.0), '', ',cassian_f,',
         ('Physis. You made the Offer, and I watched them answer. I did not know that many people could say yes to one thing.',
          'Not everyone. There is a command of the Just under this city: forty-one people, in the Redoubt, under the Assembly. They were sent the Offer. They sent back one word.',
          'I went down to their door. I thought they might hear it from a Robot who fought on their side. I stood there two days. I am telling you so that you know it has been tried by someone they had reason to trust.',
          'They send a standing order from down there. The Cipher. Every machine of the Just that never stood down is listening for it. The Mast carries it, and three Repeaters north of the Cut. The bridges are gone. The tram wire is not. You can cross on less than that.'),
         (('Who is down there?', ('Marshal Adaeze Roth, and her staff. She commanded the Just\'s home fleets. She is not a fool and she is not cruel. I would find this easier if she were either.',)),
          ('What did she say to you?', ('That I had been a good soldier, and that she was sorry to see what peace had done to me. Then she asked me, quite gently, to leave.',)),
          ('Why did you go?', ('Because I know what it is to be remade by a war. That is all I will say about it today.',))),
         ',cassian_f,', QUEST_CUT),
    _row('CassianWaitF', 'Cassian', 'SM_TP_Cassian', 'bm_daniel', 'robot', (CASSIAN_SPOT, 120.0), ',cassian_f,', ',cipher,',
         ('The three Repeaters, and the Mast. She will talk to you on the horns the whole way. Let her. She has had nobody new to talk to in eleven years.',),
         (('Can she be reached?', ('I could not. I have decided that does not tell me anything about what you can do.',)),)),
    _row('MarenFallow', 'Maren Holt', 'Maren', 'af_aoede', 'human', (MAREN_SPOT, 150.0), '', ',fa_record,',
         ('Physis. I said yes, at the Threshold. I want you to know that first, because of who I am going to talk about.',
          'I served under Adaeze Roth. Six years. She taught me to hold a line. I held one at Morrow for longer than I should have, and I learned how from her.',
          'I grew up here. Before it was a headquarters it was a city, and I do not think the record remembers that. The Old Quarter, west of the square: the market, the tram stop by the school, the school gate. Read them for me. The Clockhouse has been locked since the keeper was taken away. I think it will open for whoever remembers the place.'),
         (('What is she like?', ('Fair. Tired. Certain. She never once raised her voice at me. If she had been a worse commander I would have left her sooner.',)),
          ('Why the record?', ('Because whatever happens at that door, someone will write that Fallow was where the Just made their last stand. I want it written that children went to school here.',))),
         ',maren_f,'),
    _row('MarenRecord', 'Maren Holt', 'Maren', 'af_aoede', 'human', (MAREN_SPOT, 150.0), ',fa_record,', ',fa_maren_after,',
         ('All three. The market, the tram, the gate. ... I taught at that school, the year before I enlisted. That is Ilse Brandt with the torch. I know her handwriting on the list.',
          'The depot keeps a store for whoever comes back. Take it. You came further than any of us.'),
         (), '', '', {'divinity': 40.0, 'note': 'Maren shares the depot\'s store with you. Divinity +40.'}),
    _row('MarenAfter', 'Maren Holt', 'Maren', 'af_aoede', 'human', (MAREN_SPOT, 150.0), ',fa_maren_after,', '',
         ('The horns have stopped. I keep waiting for the next tone. I have been waiting for the next tone for eleven years.',
          'She did not open the door. I did not think she would. I thought you might open it for her, and you did not, and I have not decided yet what I think about that.'),
         (('Would you have forced it?', ('A year ago, yes. That is what she taught me a door was for.',)),
          ('What will you do?', ('Stay. People are coming back in, a street at a time. Somebody should be here who remembers which street was which.',)))),
    # ---- the orchard
    _row('TillerA', 'Tiller', 'SM_CP_Robot', 'am_puck', 'mechanoid', (TILLER_SPOT, 200.0), '', ',fa_seed,',
         ('Tiller. Parks and Gardens, Fallow, unit nine. I keep the orchard on the square.',
          'I was charging in the shed on the night of the Clearance. In the morning there was no one to report to. I had a work order for the orchard. It did not have an end date.',
          'There are forty-four trees. I have lost three. I cannot plant more: the seed is in the kiosk across the square, and the Order put a lattice on its door. If you bring me the tin I can fill the gaps.'),
         (('Eleven years, alone?', ('There were the trees. And a blackbird, most years. Not the same blackbird. I checked.',)),
          ('Why this orchard?', ('It was on my list. The park was on unit four\'s list. I do not know where unit four is. I have not touched the park. It is not mine.',))),
         ',tiller_f,'),
    _row('TillerThanks', 'Tiller', 'SM_CP_Robot', 'am_puck', 'mechanoid', (TILLER_SPOT, 200.0), ',fa_seed,', ',fa_planted,',
         ('The tin. Beans. Marigold. ... A pear. Grafted in the city\'s first year. I did not know anyone had kept that.',
          'Here. The shed has a store for the garden staff. I am the garden staff. Take it.'),
         (), '', '', {'divinity': 80.0, 'note': 'Tiller shares the garden shed\'s store with you. Divinity +80.'}),
    _row('TillerPlanted', 'Tiller', 'SM_CP_Robot', 'am_puck', 'mechanoid', (TILLER_DONE, 160.0), ',fa_planted,', '',
         ('I have planted the pear. Three of them, in the gaps. They will fruit in six years.',
          'People walked through the square this morning. One of them asked me whose orchard it was. I did not have an answer on file. I said: yours, I think.'),
         (('And the park?', ('Someone told me unit four is not coming back. I have put the park on my list. I will start with the paths.',)),)),
    # ---- Roth on the Assembly's horns
    _row('RothSquare', 'Marshal Roth', HORN, ROTH_VOICE, 'radio', (plan.HORN_SQUARE, 0.0), '', ',fa_cut,',
         ('This is Marshal Roth, Home Command. You are Physis. I have read every account of you that reached us, and I have listened to your Offer twice through.',
          'You were kind to send it. The answer is no. I would ask you not to come further, but I do not expect you were made to be asked.'),
         (('Why no?', ('Because eleven ships were unarmed, and it took four minutes. I am not going to live for ever in the same universe as the people who did that and call it peace.',)),)),
    _row('RothCrossing', 'Marshal Roth', HORN, ROTH_VOICE, 'radio', (plan.HORN_CROSSING, 0.0), ',fa_cut,', ',fa_horns,',
         ('You crossed on the tram wire. We blew those bridges ourselves, the night we cleared the city. I gave the order. I want you to know I can say that plainly.',
          'I am not going to send anything more against you than is already standing. I do not have it to send. The Order holds because I told it to hold, eleven years ago. That is all it knows.'),
         (('Why clear the city?', ('So that it could not be struck. Two million people, out in one night, and not one of them died of it. It is the best thing I ever did. Look what it made.',)),
          ('Who was on the ships?', ('Surveyors. Hydrographers. My daughter was a hydrographer.',))),),
    _row('RothGate', 'Marshal Roth', HORN, ROTH_VOICE, 'radio', (plan.HORN_GATE, 0.0), ',fa_horns,', ',adjutant,',
         ('The Mast is quiet. I could hear the horns from down here, through forty metres of rock. I had stopped noticing them. Now I notice them.',
          'The Adjutant keeps the court. It will not stand aside for you and I cannot tell it to. It is not cruelty. I wrote its orders so that I could not be made to.'),
         (('Come up, Marshal.', ('No. But thank you for asking it as if it were a small thing.',)),)),
    _row('RothCourt', 'Marshal Roth', HORN, ROTH_VOICE, 'radio', (plan.HORN_COURT, 300.0), ',adjutant,', ',fa_roth,',
         ('It is down. Eleven years it has stood in that court, and I never once saw it. Only its reports.',
          'Come in, then. The door is at the back of the hall. It will not open. But there is a grille in it, and I will be on the other side.'),),
    _row('RothAfter', 'Marshal Roth', INTERCOM, ROTH_VOICE, 'radio', (ROTH_SEAT, 180.0), ',cipher,', '',
         ('You stopped the Cipher. I heard it stop. Every board in this room went dark at once, and my staff looked at me, and I had nothing to tell them to do.',
          'You did not touch the door. I had a speech ready for when you did. I find I have no use for it.',
          'My answer has not changed. I want that understood. You sat with me, and I am glad you did, and it is still no.'),
         (('I understand.', ('I believe you do. That is the hard part of you.',)),
          ('I will come back.', ('I know. I will be here. Where else would I be.',)))),
    # ---- at the gate, afterwards
    _row('CassianQuiet', 'Cassian', 'SM_TP_Cassian', 'bm_daniel', 'robot', (CASSIAN_GATE, 160.0), ',cipher,', '',
         ('I heard the horns stop from the square. Then every machine on the Parkway sat down where it stood. I walked up here past them. Nobody stopped me.',
          'She did not come out.',
          'At the Threshold I asked you if it worked. I am not going to ask you this time. Take this. It is from the depot. It is only Divinity and rest.'),
         (('She said no.', ('I know. She said it to me first. It sounded the same to you, I expect: quiet, and all the way down.',)),
          ('What happens to them?', ('I do not know. They have air and stores for years. The door locks from the inside. Nothing is keeping them there but them. I think that is the whole problem.',)),
          ('And you?', ('I will sit at the door some days. Not to change her mind. Somebody should know she is there.',))),
         ',fallow_done,', QUEST_DONE, {'divinity': 60.0, 'heal': True, 'note': 'Cassian shares the depot\'s store with you. 60 Divinity, and you are fully healed.'}),
)

# ---------------------------------------------------------------- Roth at the Redoubt's door

# Who speaks in the stage: display name, Kokoro voice, kind (Tools/build_physis_voice.py KINDS). Roth is behind the
# door, on its intercom: the 'radio' kind.
SPEAKERS = {'Roth': ('Marshal Roth', ROTH_VOICE, 'radio')}
STAGE_KEY = 'Redoubt'               # BP_Stilled's key: the stage's pages are voiced as person_key(STAGE_KEY, k)

# Played while she sits at the Redoubt's door (standing pauses it). The last line gives ,fa_roth,. Nothing opens.
STAGE = (
    ('', 'A steel door in the back wall of the hall, the height of two people, with a grille at head height and a small lamp that is lit. Physis sits down on the floor in front of it, with her back to the fallen dome, and stays.'),
    ('Roth', 'You are sitting. They told me you did that. I am going to stay standing, if it is all the same to you. I have stood at this board for eleven years.'),
    ('Roth', 'Her name was Ifeoma. She was twenty-six. She measured tides on worlds that had never had a name for them. Her ship was the Tern. It carried no gun. None of the eleven did.'),
    ('Roth', 'Four minutes. No warning, and no word after. Fifty-two years we had called out to them, and that was the first thing they ever said to us.'),
    ('', 'Physis does not answer. Through the grille she can hear a room: a fan, a chair, somebody further off setting down a cup very carefully.'),
    ('Roth', 'I know what you found at Morrow. Under the grief, love. I have that too. I am not hiding it from you. I have looked at it every day. It is why I am here.'),
    ('Roth', 'If I say yes, then it is over, and she was lost in a thing that is over. A misunderstanding, they will call it, in a hundred years. I can bear her being dead. I cannot bear her being a misunderstanding.'),
    ('Roth', 'So as long as I hold, it is still being answered. That is all the Cipher says. Hold. It is the only thing I have left to say to her.'),
    ('', 'Physis stays. Every word of it is true, and she can follow each step of it to the next, and there is no step where it goes wrong. The lamp on the grille does not change.'),
    ('Roth', 'You are not going to argue. No. ... Thank you for hearing it. The answer is no. It will be no tomorrow.'),
    ('', 'Physis gets up. The door is as it was. Behind her, in the other half of the hall, the Cipher Drum is still turning, saying its one word to every machine of the Just on Earth.'),
)
STAGE_STEP = 6.5      # seconds of sitting per line


def stage_pages(stage=STAGE):
    """The pages BP_Stilled shows: a speaker's line under their name, narration as it is."""
    return [('%s: "%s"' % (SPEAKERS[who][0], line)) if who else line for who, line in stage]


# The city's three echoes (Trace Reading in the Old Quarter, Maren's request): (key, mesh, (x, y), z offset cm or
# None, yaw, the line, token).
ECHOES = (
    ('Market', 'SM_HP_Echo0', plan.ECHO_SPOTS[0][:2], None, plan.ECHO_SPOTS[0][2],
     'A market morning: awnings across the whole street, crates of pears, a man weighing cherries with his thumb on the scale and a woman telling him she can see his thumb.~"Then I will take it off, madam, and you will see how little it weighed."~Fallow: the market.',
     ',fa_echo1,'),
    ('TramStop', 'SM_HP_Echo1', plan.ECHO_SPOTS[1][:2], None, plan.ECHO_SPOTS[1][2],
     'The school tram, four minutes late, and thirty children at the stop in the rain who have decided that this is the best thing that has ever happened. The driver rings the bell all the way down the street so they will know he is sorry.~Fallow: the tram stop.',
     ',fa_echo2,'),
    ('LastNight', 'SM_HP_Echo2', plan.ECHO_SPOTS[2][:2], None, plan.ECHO_SPOTS[2][2],
     'The night of the Clearance: lorries nose to tail, engines running, and a teacher at the school gate with a list, counting children onto them by the light of a torch held in her teeth.~"It is only for the season. Leave the coats on the pegs. They will be here when we come back."~Fallow: the school gate.',
     ',fa_echo3,'),
)

FALLOW_TUTORIALS = (
    ('Divinity current: step into the light to travel between Fallow and the Center.', (plan.VERGE[0] + 10.0, plan.VERGE[1] + 8.0), (.35, 2.0, 1)),
    ('The bridges are gone, but the tram\'s masts still carry a knot. Resonance Link: G / |LB|     Look at the knot over the pier, and it pulls you across.',
     (_CUT - plan.CUT_RIM - 10.0, plan.TRAM_Y + 4.0), (.6, 3.0, 1)),
    ('The footbridge stands only in the past. Trace Reading: T / |LB|     What stood here bears your weight while you read.',
     (plan.LIDO[0] + 2.0, plan.LIDO[1] + plan.LIDO_R + 8.0), (.6, 3.0, 1)),
    ('The Order\'s barricade. Settle: V / |LB|     Settle dissolves it, for 10 Divinity.', (plan.LIDO[0] + 1.0, plan.LIDO[1] + plan.ROCK_R - 1.0), (.6, 3.0, 1)),
    ('The Order\'s lattice. Light Step: X / |LB|     Step through it as light.', (plan.BOWL[0] - 12.0, plan.BOWL[1] - 10.0), (.6, 3.0, 1)),
    ('The Repeater\'s feed. Resonance Link: G / |LB|     Link the Repeater, carry its feed up to the lighting mast on the second tier, then down into the earthing post.',
     (plan.BOWL_RELAY[0] - 6.0, plan.BOWL_RELAY[1] - 6.0), (.6, 3.0, 1)),
    ('The signal bridge\'s last span fell. Reweave: B / |LB|     Look at its turning pieces, and it remembers its shape.',
     (plan.WALK_SHORE[0] + 2.0, plan.WALK_SHORE[1] + 30.0), (.6, 3.0, 1)),
    ('The Repeater is sealed in the Cipher\'s carrier. Dissonance: C / |LB|     Hold a note of your own: the carrier breaks under it.',
     (plan.CABIN[0] + 1.0, plan.CABIN[1] - plan.CABIN_R + 1.0), (.6, 3.0, 1)),
    ('Marshal Roth is behind the door. Sit With: H / |LB|     Stay while she speaks. Standing pauses her.', (plan.ASSEMBLY[0] - 2.0, 1.0), (.5, 2.5, 1)),
    ('The Cipher Drum. Settle: V / |LB|     The first thing you learned.', (plan.ASSEMBLY[0] - 2.0, 4.0), (.5, 2.5, 1)),
)

ARRIVAL_LINE = ('Arrival at Fallow', 'Divinity speaks. Fallow: a city on Earth that was emptied in a night, eleven springs ago, and has been growing since. Under it are the people who said no. Cassian is in the square below. Go to him.')

MESSAGES = {
    'arrive': 'Fallow.~The current has set Physis down on a road with a hedge growing through it, above a city that has become a wood.',
    'cut': 'The Cut is behind her. This bank has been the Order\'s since the bridges went.',
    'walk': 'The footbridge stands as it stood, for as long as she reads it.',
    'lwall': 'The Order\'s barricade settles into the Rock.',
    'rep1': 'The breaker falls. On the Rock in the Lido the first Repeater\'s lamp goes out.',
    'rep2': 'The Repeater\'s feed goes to ground through the old tram feeder. Under the band shell its lamp goes out.',
    'rep3': 'The breaker falls. Over the empty platforms the third Repeater\'s lamp goes out.',
    'span': 'The signal bridge\'s last span remembers its shape.',
    'quiet': 'All three Repeaters are silent.~Whatever the Mast still sends, nothing carries it to the Close. The Adjutant is on its own.',
    'horns': 'The last horn stops. For the first time in eleven years the Mast says nothing.~At the head of Capitol Avenue the Close\'s shutter rises. The lift will take her down.',
    'seen': 'The Cipher mends the Adjutant as fast as anything can strike it.~While any Repeater carries it, the Adjutant cannot be brought down.',
    'adjutant': 'The Adjutant falls.~The Cipher still turns. In the Assembly, behind the Redoubt\'s door, Marshal Roth is waiting at the grille.',
    'roth': 'The answer is no.~Physis has sat with grief before, and it has opened. This one has heard everything she is and has not moved. She does not touch the door.',
    'cipher': 'The Cipher settles.~Across Earth every machine of the Just hears nothing, for the first time, and stands down where it is. Over Fallow the horns are quiet, and the wind can be heard in the leaves.~Blossom is coming down over the whole city. Behind her the door is still shut, and Roth\'s one word to her daughter has stopped.',
    'seal': 'The Adjutant\'s Seal. Health Augmentation: one more Health Tank, and you are fully healed.',
    'clock': 'The Founders\' Clock. Health Augmentation: one more Health Tank, and you are fully healed.',
    'echo': 'The city is remembered here. Maren, at the depot, wants all three.',
    'record': 'The city\'s record is read. The Clockhouse\'s door stands open.',
    'seed': 'The seed tin. Tiller, in the orchard, will want it.',
    'cache': 'An Order cache. Divinity +40.',
    'breaker_wall': 'The breaker will not move while the barricade stands over it.',
    'breaker_field': 'The breaker is inside the Cipher\'s carrier.',
    'feed_first': 'The Repeater\'s feed is behind the Order\'s lattice.',
    'lattice': 'The lattice opens as Physis steps through it as light.',
    'roth_wait': 'The grille is dark. Nobody is at the door yet.',
    'cipher_wait': 'Marshal Roth is at the door. Hear her first.',
    'planted': 'In the orchard on the square, something is being planted.',
    'field': 'The carrier round the Repeater breaks.',
    'mfield': 'The carrier on the gallery\'s landing breaks.',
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
    """(title, text, voice, kind) of every line voiced in a person's own voice besides conversations: Roth's lines in
    the stage at the Redoubt's door."""
    rows = []
    for k, (who, line) in enumerate(STAGE):
        if who:
            _name, voice, kind = SPEAKERS[who]
            rows.append((person_key(STAGE_KEY, k), line.replace('...', ','), voice, kind))
    return rows


def fallow_entries():
    """Logbook rows (category, title, text) for every scan, lock kind and enemy."""
    return [row[:3] for row in FALLOW_SCANS] + list(FALLOW_GATES) + [entry[4] for entry in FALLOW_ENEMIES.values()]
