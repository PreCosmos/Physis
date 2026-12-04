"""Text for level 14, Eschatia, the Far Terraces (Act 5, the Offer: the second holdout). Divinity's scans, the people's
conversations, Serith in person on every terrace and at her seat on the Watch, the mountain's three echoes, enemies,
tutorials and quest messages. Voices come from Tools/build_physis_voice.py --eschatia. Places are plan metres
(physis_eschatia_plan: x north, y east); a z of None puts a scan marker 1.5 m above the ground, a number is centimetres.

Conversations (PEOPLE) work as in every level: a person appears while their Show token is held (or always, '') and
until their Hide token is held; a greeting, then topics, then Leave. A row's key must be unique across every level:
BP_NPC records ,met_<key>, and skips the greeting's gifts for a key already met. The mesh field is a static mesh.

The spoken stage (STAGE) is played while Physis sits at Serith's seat on the Watch (BP_Stilled, key STAGE_KEY). It is
the first sitting in the game that is turned round: Serith says at once what is under her refusal, then asks three
questions, and Physis has no answer to them. Its last line gives ,es_asked,. Nothing is resolved.

Two tokens are the director's to give: ,es_sung, (the Pale drawn in and IoneThanks met) and ,es_vaelun_after, (the
Pale drawn in and VaelunRecord met), so that Ione's and Vaelun's last rows never stand beside their earlier ones.

All of this is new writing for the author to review (GAME_ROADMAP.md "Level 14"): the name Eschatia, the Pale and its
Bounds, Serith's part in 2301 and her two reasons, Ione and Thale, Othen, Mirel and Kessun, every line. The author gave
Serith's name, and that the First Ones struck first in 2301 without warning: eleven human research vessels in the
outer spiral arm (book ch. III-IV). The book (ch. XII-XIII) gives the Offer and the second small group that said no.
Serith knows the number eleven and nothing else about the ships: she never asked. In-game text names actions, not
keys; only the tutorial strips show inputs.
"""
import physis_eschatia_plan as plan

_R = plan.RISE_X
_Y = plan.RAMP_Y

# ---------------------------------------------------------------- Divinity's scans

# Category, title, text, (x, y, z or None), important.
ESCHATIA_SCANS = (
    # Places.
    ('Rooms', 'Eschatia Landing', 'Divinity speaks. Arche: Eschatia, the far edge, at the hour after its sun has gone. The rings are still lit. The current that carried you here returns to the Center from this pool. This is a Still Point.', (plan.LANDING[0] + 12, plan.LANDING[1] - 12, None), True),
    ('Rooms', 'The Sill', 'Divinity speaks. The lowest terrace, and the only one outside the Pale. The Serene have gardened it since before the Vigil had a name. Aeon is here, and Vaelun, who went up the mountain before you and was walked back down. This is a Still Point.', (plan.SILL_STILL[0] + 6, plan.SILL_STILL[1] + 8, None), True),
    ('Rooms', 'The Long Stair', 'Divinity speaks. The one way up Eschatia: four Rises, each a ramp through a cutting in the cliff. The Vigil unmade parts of it so that no stranger could walk it. Nobody has mended them and nobody has made them worse.', (_R[0] - 46, _Y[0] + 8, None), True),
    ('Rooms', 'The Pale\'s Edge', 'Divinity speaks. Here I stop. The Pale stands across the First Rise, and past it my current goes round the mountain and not through it. You carry your own. Hold a note of your own against it and it will part for you.', (_R[0] - 20, _Y[0] - 9, None), True),
    ('Rooms', 'The Orchard Terrace', 'Divinity speaks. The first terrace inside the Pale. It was orchard: pear, and a fruit Arche has no human word for. Every tree is still standing. None of them is alive in any way I can reach. This is a Still Point.', (plan.T1_STILL[0] + 8, plan.T1_STILL[1] - 8, None), True),
    ('Rooms', 'The Second Rise', 'Divinity speaks. The Shelf is broken here: a Cleft, where a footbridge stood. The Vigil took the bridge away. They could not take away that it had been there.', (_R[1] - 44, _Y[1] + 9, None), True),
    ('Rooms', 'The Tarn Terrace', 'Divinity speaks. The second terrace. The Tarn lies in its west side, in a sink, with an islet in the middle. People swam here. This is a Still Point.', (plan.T2_STILL[0] + 8, plan.T2_STILL[1] + 8, None), True),
    ('Rooms', 'The Third Rise', 'Divinity speaks. Another Cleft, and no bridge in its past: this one was always crossed another way. The Vigil left a knot of the mountain\'s own current over the cutting\'s mouth.', (_R[2] - 44, _Y[2] - 9, None), True),
    ('Rooms', 'The High Terrace', 'Divinity speaks. The third terrace. The watchers kept their glass here, trained on the outer arm. East along the cliff the Stack stands off the Watch\'s rim. This is a Still Point.', (plan.T3_STILL[0] + 8, plan.T3_STILL[1] - 8, None), True),
    ('Rooms', 'The Watch\'s Gate', 'Divinity speaks. The last Rise. The Watch has set a ward-wall across the cutting, and a lattice behind it. Neither has opened for anyone who was not of the Vigil.', (_R[3] - 44, _Y[3] + 9, None), True),
    ('Rooms', 'The Watch', 'Divinity speaks. The summit. Nineteen people live here, in the houses the first Vigil built, and they have kept every one of them swept. Serith\'s seat is at the court\'s south edge, where it looks down the whole mountain. This is a Still Point.', (plan.WATCH_STILL[0] + 6, plan.WATCH_STILL[1] + 8, None), True),
    ('Rooms', 'The Keystone Court', 'Divinity speaks. A walled court north of the Watch. The Keystone is in it: the stone the Pale\'s three Bounds answer to. The Warder is in it too.', (plan.GATE[0] - 12, 12, None), True),
    ('Rooms', 'The Hanging Bound', 'Divinity speaks. A stone the Vigil hung in the air over the orchard, twelve metres up, with a smaller one below it for a step. One of the Pale\'s three Bounds stands on it. Nothing leads up to it but the knots.', (plan.HANG_STAND[0] - 4, plan.HANG_STAND[1] - 10, None), True),
    ('Rooms', 'The Tarn', 'Divinity speaks. The Tarn\'s islet holds the second Bound. A walk ran out to it from the east rim. It lies unwoven now, every piece of it still here, turning slowly in the air where it was let go.', (plan.TARN[0] + 6, plan.TARN[1] + plan.TARN_R + 12, None), True),
    ('Rooms', 'The Stack', 'Divinity speaks. A column of rock standing off the Watch\'s cliff, its top level with the summit. The third Bound is on it. The bridge from the rim is gone. It can only be reached from above.', (plan.STACK_HEAD[0] + 5, plan.STACK_HEAD[1] - 8, None), True),
    ('Rooms', 'The Ringstone', 'Divinity speaks. An old ring of stone on the Watch\'s rim, and no part of the Pale. It will take a Bound\'s hold if one is carried to it: from the Stack, by the stone that hangs out over the high terrace.', (plan.RINGSTONE[0] + 6, plan.RINGSTONE[1] - 8, None), True),
    ('Rooms', 'The Song Bower', 'Divinity speaks. Where the Serene sang the orchards awake each spring. The Watch latticed its door when the Pale was raised. Something of Ione\'s was left inside.', (plan.BOWER[0] + 10, plan.BOWER[1] + 14, None), True),
    ('Rooms', 'The Tally House', 'Divinity speaks. A stone house with no window. The Vigil kept its counts here: years watched, ships seen, votes taken. It was shut after one count and has not been opened. Vaelun thinks it would open for whoever reads that night whole.', (plan.TALLY[0] + 12, plan.TALLY[1] - 14, None), True),
    ('Rooms', 'The Old Steps', 'Divinity speaks. A stair nobody uses, on the high terrace\'s west side. A Siegeframe of the Watch walks it, as it was told to. You do not have to go this way.', (plan.OLD_STEPS[0] + 6, plan.OLD_STEPS[1] + 40, None), True),
    ('Rooms', 'The Closing Stone', 'Divinity speaks. A ring of stone in a yoke, beside the head of the stair, standing unwoven since the day the Pale was raised. Its maker left it so on purpose. It is where the Pale could be drawn small.', (plan.CLOSESTONE[0] + 6, plan.CLOSESTONE[1] + 8, None), True),
    # Story.
    ('Story', 'The Second No', 'Divinity speaks. Two small groups refused your Offer. One is under a city on Earth. The other is here: nineteen of the Vigil, on this mountain, under the one who led them all.', (plan.LANDING[0] + 26, plan.LANDING[1] + 16, None), True),
    ('Story', 'Serith', 'Divinity speaks. Hers was the empty chair at the Threshold. In 2301 the Vigil\'s vote was even, and she gave the word. She has not hidden since. She will meet you on the stair. She meets everyone.', (-436, 8, None), True),
    ('Story', 'The Pale', 'Divinity speaks. An engine that holds my current out of this mountain, so that nobody inside it can be carried: not by you and not by me. Three Bounds hold it out and a Keystone holds the Bounds. I cannot tell you what it is like inside. That is what it is for.', (_R[0] - 30, _Y[0] + 14, None), True),
    ('Story', 'Crystal', 'Divinity speaks. This is what a living thing on Arche becomes when I am withheld from it. It is not dead. It is stopped. I think it would start again.', (-300, 60, None), True),
    ('Story', 'The Watchers', 'Divinity speaks. The Vigil\'s AL on this mountain: tools, with no will. They hold a line Serith drew. She has told them nothing about you, and she will not.', (-250, 6, None), True),
    ('Story', 'The Gardens', 'Divinity speaks. The Pale\'s hem crosses the Sill\'s upper rows. Four of them are crystal already. The Serene here said yes to you. They are losing their garden to people who said no, and they have not asked you for anything.', (plan.GARDEN[0] + 14, plan.GARDEN[1] - 16, None), True),
    ('Story', 'Fifty-Two Years', 'Divinity speaks. Humanity called to the First Ones for fifty-two years. The First Ones heard, and were afraid of what they would be asked, and did not answer. Then eleven research ships came into the outer arm. The Vigil watched them from this terrace.', (84, 6, None), True),
    ('Story', 'Nineteen', 'Divinity speaks. They are not besieged and they are not hiding. Any of them could walk down the stair tomorrow. I have counted them twice from outside the Pale. I cannot count them from inside it.', (plan.WATCH[0] - 14, plan.WATCH[1] + 22, None), True),
    # Items.
    ('Items', 'Watch Cache', 'Divinity speaks. A store the Watch sealed and never came back for. Walk into it to take what it holds. There are others on the mountain.', (plan.LANDING[0] + 30, plan.LANDING[1] - 20, None), True),
    ('Items', 'Divinity Current', 'Divinity speaks. A current of Divinity between Eschatia and the Center. Step into its light and it will carry you across.', (plan.LANDING[0] - 6, plan.LANDING[1] - 6, None), True),
    ('Items', 'The Warder\'s Sigil', 'Divinity speaks. A Health Augmentation: the mark the Warder carried, so that the Bounds would know it. Walk into it: one more Health Tank, and you are fully healed.', (plan.COURT[0] + 8, 10, None), False),
    ('Items', 'The Count of Eleven', 'Divinity speaks. A Health Augmentation: a rod of eleven dark beads, the Vigil\'s tally of one night in 2301. Nobody has moved a bead on it since. Walk into it: one more Health Tank, and you are fully healed.', (plan.TALLY[0], plan.TALLY[1] + 4, None), False),
    ('Items', 'The Song Bowl', 'Divinity speaks. A bowl of grown crystal, as wide as two hands. It sings when a wet finger goes round its rim. Ione, on the Sill, would like it back. Walk into it to take it.', (plan.BOWER[0] + 4, plan.BOWER[1] - 4, None), False),
    ('Items', 'A Bound\'s Dial', 'Divinity speaks. The dial at a Bound\'s foot. It answers to the Keystone and to nothing else. Once the Keystone is turned, turn the dial and that Bound lets go of the Pale.', (plan.TARN[0] - 8, plan.TARN[1] + plan.TARN_R + 9, None), True),
    ('Items', 'The Keystone', 'Divinity speaks. The stone the three Bounds answer to. Turn it and they will answer you instead. It will not put the Pale out. Each Bound must still be drawn in by hand.', (plan.KEYSTONE[0] - 5, 5, None), True),
    ('Items', 'Lift', 'Divinity speaks. A lifting stone beside the Rise, in a bay cut into the cliff. The Vigil used them and stopped them. With the Keystone turned they run again, up and down, for anyone.', (plan.lift_spot(3)[0] + 8, plan.lift_spot(3)[1] + 6, None), True),
)

# What each kind of lock is (Logbook entries without a marker of their own).
ESCHATIA_GATES = (
    ('Items', 'Sealed Vault', 'Divinity speaks. A vault sealed with a lock you can open now. Use what opens it within reach.'),
)

# Enemies by level: mesh, health, scale, hover height (cm), Logbook entry, EnemyKind (0 plain, 1 turns light blows,
# 3 fast). 1-6 the Watch (the Vigil's AL, the Conclave's frames in bone white), 7 the Warder.
ESCHATIA_ENEMIES = {
    1: ('SM_CE_ALMite', 5, 1.0, 130, ('Enemies', 'Watch Mite', 'Level 1. The smallest AL of the Watch, bone white, with crystal grown into its joints. Quick, and never alone. Five health.'), 3),
    2: ('SM_CE_ALLancer', 9, 1.0, 160, ('Enemies', 'Watch Lancer', 'Level 2. An AL that holds its distance along a terrace and fires long volleys. Parry just before a bolt lands, or dodge. Nine health.'), 0),
    3: ('SM_CE_ALBulwark', 16, 1.0, 180, ('Enemies', 'Watch Bulwark', 'Level 3. A heavy AL plated against the blade. Light blows glance off it: strike heavy, Settle it, or link it to something softer. Sixteen health.'), 1),
    4: ('SM_CE_EchoHunter', 20, 1.0, 200, ('Enemies', 'Watch Hunter', 'Level 4. Fast, and it never stays put. Light Step through its volleys and strike as it turns. Twenty health.'), 3),
    5: ('SM_CE_ALReaver', 26, 1.0, 210, ('Enemies', 'Watch Reaver', 'Level 4. The Watch\'s guard, set over the Rises, the gate and the Bounds. Parry its volleys and strike while it recovers. Twenty-six health. It is guarded. The green ring beneath it asks for Resonance Link: link it, then strike before the ring returns.'), 0),
    6: ('SM_CE_ALSiegeframe', 60, 1.0, 360, ('Enemies', 'Watch Siegeframe', 'Level 5, end-game. It walks the Old Steps on the high terrace, where nobody has come for years. You do not have to fight it. Sixty health. It is guarded. The blue ring beneath it asks for Dissonance: bring it inside your Dissonance, then strike before the ring returns.'), 0),
    7: ('SM_ZE_Warder', 140, 1.0, 380, ('Enemies', 'The Warder', 'Boss. The Pale\'s own AL: a ring of bone-white plates turning about a dark lens. It was made so that not even Serith could call it off. Strike heavy, because light blows glance off its plates, and watch them: they turn the same way before every sweep. A hundred and forty health. It is guarded, and no blade or shot will mark it. The silver ring beneath it asks for Trace Reading: read its trace, and strike while your reading lasts.'), 1),
}

# ---------------------------------------------------------------- quests

QUEST_ARRIVE = 'Find Aeon on the Sill, west of the Landing'
QUEST_CLIMB = 'Climb the Long Stair to the Watch: four Rises, and the Pale stands across the first'
QUEST_SIT = 'Serith is at her seat on the Watch. Sit with her'
QUEST_WARDER = 'The veil on the Keystone Court has lifted. Stop the Warder'
QUEST_KEY = 'Turn the Keystone, in the Keystone Court'
QUEST_BOUNDS = 'The Bounds answer you, and the lifts run. Draw in the Pale\'s three Bounds, in any order: the Stack (from the Watch\'s east rim), the Tarn (second terrace, west), the Hanging Bound (first terrace, east)'
QUEST_CLOSE = 'All three Bounds are drawn in. Weave the Closing Stone, on the Watch beside the head of the stair'
QUEST_AEON = 'Speak to Aeon at the Landing'
QUEST_DONE = 'Walk Eschatia\'s terraces as they wake'
# Set once by the Center's sanctum current to Eschatia when it opens (the Cipher settled, Eschatia not yet visited).
QUEST_CURRENT = 'A new Divinity current has opened in the sanctum. Step into it to follow it to Eschatia'

# ---------------------------------------------------------------- people

AEON_SPOT = (plan.SILL[0] + 8.0, plan.SILL[1] + 10.0)
VAELUN_SPOT = (plan.SILL[0] - 10.0, plan.SILL[1] - 8.0)
IONE_SPOT = (plan.GARDEN[0] + 6.0, plan.GARDEN[1] + 8.0)
IONE_DONE = (plan.GARDEN[0] - 6.0, plan.GARDEN[1] + 6.0)        # among the rows that answered
AEON_LANDING = (plan.LANDING[0] + 22.0, plan.LANDING[1] - 10.0)  # by the current, when it is over
# Serith on each terrace. On the first she stands 8 m north of plan.SERITH_1, which lies on the Hanging Walk's line.
SERITH_EDGE = (plan.SERITH_1[0] + 8.0, plan.SERITH_1[1])
SERITH_TARN = plan.SERITH_2
SERITH_HIGH = plan.SERITH_3
SERITH_SEAT = plan.SERITH_SEAT                                   # the stage's place, and hers afterwards
OTHEN_SPOT = (plan.WATCH[0] + 12.0, plan.WATCH[1] - 16.0)
MIREL_SPOT = (plan.WATCH[0] - 12.0, plan.WATCH[1] + 20.0)
KESSUN_SPOT = (plan.WATCH[0] - 10.0, plan.WATCH[1] - 18.0)


def _row(key, speaker, mesh, voice, kind, spot, show, hide, greeting, topics=(), give='', quest='', reward=None):
    (x, y), yaw = (spot if isinstance(spot[0], tuple) else (spot, 180.0))
    return (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, tuple(greeting), tuple(topics), give, quest, reward or {})


SERITH = 'SM_ZP_Serith'
SERITH_VOICE = 'af_bella'

# (key, speaker, mesh, voice, kind, (x, y), yaw, show, hide, greeting pages, topics, give, quest, reward)
PEOPLE = (
    # ---- the Sill
    _row('AeonEschatia', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', (AEON_SPOT, 160.0), '', ',aeon_e,',
         ('Physis. This is Eschatia. The oldest ground the Vigil has. I was born two terraces up, before it was theirs, or anyone\'s.',
          'Nineteen of the Vigil said no to you and came here. Serith leads them. She led all of the Vigil, before. Hers was the empty chair at your table.',
          'They have raised a thing they call the Pale, so that Divinity goes round this mountain and nothing in it can be carried. Look up the slope. That was orchard. It is coming down into these gardens a row at a time.',
          'Vaelun went up to her, and was walked down again, kindly. I have not gone. Serith and I have disagreed for longer than humanity has had writing. I would only be an old argument arriving.'),
         (('What is she like?', ('Exact. She has never told me a thing that turned out not to be so. It is a tiring quality in an opponent.',)),
          ('What should I do?', ('I do not know. I am not saying that to be gentle. The Long Stair begins north-east of here. The Pale stands across its first Rise.',)),
          ('Why did they refuse?', ('She will tell you herself. She does not send her reasons by other people. I will say only that they are reasons.',))),
         ',aeon_e,', QUEST_CLIMB),
    _row('AeonWaitE', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', (AEON_SPOT, 160.0), ',aeon_e,', ',pale,',
         ('Up the Long Stair. She will meet you. She always meets people. Do not mistake the courtesy for doubt.',),
         (('And the gardens?', ('Ione counts the rows each morning. Four gone, since they raised it. She does not complain. The Serene are bad at it.',)),)),
    _row('VaelunEschatia', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', (VAELUN_SPOT, 120.0), '', ',es_record,',
         ('Physis. I went up before you. I got as far as her seat. I want that said before I ask you for anything.',
          'I voted for the strike in 2301. I said so at your table and I say so here. The count was even, and Serith gave the word, and so it is called hers. Half of it was mine.',
          'The Vigil keeps no account of that night. I think it should. The mountain remembers it: the council on the first terrace, the word on the second, the watchers at their glass on the third. Read them for me. The Tally House has been shut since. I think it opens for a full count.'),
         (('Why did you say yes?', ('To your Offer? Because I would rather carry that night for ever than set it down. She would rather it ended with her. We looked at the same night, and that is where we parted.',)),
          ('What did she say to you?', ('That she was glad for me. She meant it. Then she took my arm, because the stair is bad. I have been refused before. Never so carefully.',))),
         ',vaelun_e,'),
    _row('VaelunRecord', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', (VAELUN_SPOT, 120.0), ',es_record,', ',es_vaelun_after,',
         ('All three. ... I had not remembered that I looked away from the glass. I remember it now.',
          'The Sill gave me a share of its store when I came down. Take it. I did nothing to earn it.'),
         (), '', '', {'divinity': 40.0, 'note': 'Vaelun gives you her share of the Sill\'s store. Divinity +40.'}),
    _row('VaelunAfter', 'Vaelun', 'SM_AP_Vigil', 'bf_lily', 'firstone', (VAELUN_SPOT, 120.0), ',es_vaelun_after,', '',
         ('The Pale is drawn in. I felt the current come back through this terrace like a held breath let go.',
          'She is still up there, and it is still no. I find I am not sorry she has somewhere to say it.'),
         (('Will you go up again?', ('Yes. Not to ask. To sit at the other end of the seat. Someone who voted should.',)),)),
    _row('IoneA', 'Ione', 'SM_AP_Serene1', 'af_nova', 'firstone', (IONE_SPOT, 220.0), '', ',es_bowl,',
         ('You are the one Aeon is waiting for. I am Ione. I keep these rows. I kept more of them once.',
          'When the Pale came, my bond Thale was in the song bower, on the first terrace, west along the walk. We sing the orchards awake there in spring. It is an old foolishness, and it works. Thale came down. The bowl did not, and the Watch put a lattice on the bower\'s door.',
          'I said yes to you at the Threshold. So did Thale. I do not need the bowl to live for ever. I need it to sing with. If you pass that way.'),
         (('Are you angry with them?', ('With the nineteen? I have tried. They ask nothing of us and they take four rows. It is hard to be angry at something so polite.',)),
          ('What does it sound like?', ('Like a wet finger on glass, if the glass were the size of a house and fond of you.',))),
         ',ione_e,'),
    _row('IoneThanks', 'Ione', 'SM_AP_Serene1', 'af_nova', 'firstone', (IONE_SPOT, 220.0), ',es_bowl,', ',es_sung,',
         ('The bowl. ... It is cold. It has never been cold before.',
          'Here. The garden\'s store. Thale says you are to have it, and that I am not to argue.'),
         (), '', '', {'divinity': 80.0, 'note': 'Ione shares the garden\'s store with you. Divinity +80.'}),
    _row('IoneSung', 'Ione', 'SM_AP_Serene1', 'af_nova', 'firstone', (IONE_DONE, 200.0), ',es_sung,', '',
         ('We sang at dusk. The first row answered. Thale wept, and said it was the pollen. There is no pollen yet.',
          'Go up to the orchard when you can, and stand in it. It is loud. I had forgotten that trees could be loud.'),
         (('And the nineteen?', ('I left a basket at the foot of the fourth Rise. In the morning it was empty, and there was a stone in it, dressed square. I think that is thanks. I am going to take it as thanks.',)),)),
    # ---- Serith, in person, on every terrace
    _row('SerithEdge', 'Serith', SERITH, SERITH_VOICE, 'firstone', (SERITH_EDGE, 200.0), ',es_edge,', ',es_t2,',
         ('You are Physis. I am Serith. I lead what is left of the Vigil, which is nineteen people and this mountain. You parted the Pale to come in. I would have done the same. Be welcome.',
          'I will tell you how things stand, so that you need not guess. The answer to your Offer is no. It was no when Vaelun brought it. I walked her down again myself.',
          'The ways up are unmade. We unmade them. I will not open them for you, and I will not close them further. The Watch stands where it stood, and I will not stand it down. If I cleared your road I would be saying yes in small pieces.',
          'Come up, if you can. There is a seat at the top. I would like to talk with you. I mean that.'),
         (('Why no?', ('Two reasons. I would rather give them to you sitting down. They are not short, and this is a cold place to stand.',)),
          ('What is the Pale?', ('A boundary. Divinity goes round this mountain and not through it. Nothing inside can be carried, by you or by anyone. The orchard paid for that. Look at it. I do not pretend it cost nothing.',)),
          ('And the Serene below?', ('Their upper rows are going to crystal at the hem. I know. I have been down to look. I did not turn the Pale back for them. You may judge that. I do.',)))),
    _row('SerithTarn', 'Serith', SERITH, SERITH_VOICE, 'firstone', (SERITH_TARN, 20.0), ',es_t2,', ',es_t3,',
         ('That bridge has been gone eleven years, and you walked on it. I watched from the head of the Rise. I had forgotten how low its parapet was.',
          'Ione\'s people planted this terrace before there was a Vigil. The Tarn had fish in it. I am telling you what was here so that you can see what we chose over it, and not think we chose blind.'),
         (('Why walk with me?', ('You are a guest. And I want to see what you do when nobody helps you. You look at a thing a long while before you touch it. I had not expected that.',)),
          ('The Watch fired on me.', ('Yes. They are tools. They hold a line I drew. I could lift it for you. I have told you why I will not.',)))),
    _row('SerithHigh', 'Serith', SERITH, SERITH_VOICE, 'firstone', (SERITH_HIGH, 220.0), ',es_t3,', ',es_t4,',
         ('One more Rise. The gate at its head is the Watch\'s own: a wall, and a lattice. They have never opened for anyone who was not of the Vigil. I expect they will open for you. Most things do.',
          'That is what I want to ask you about. Not here.'),
         (('Vaelun came this far?', ('Further. To the seat. She told me she voted as I did, and that she had found a way to go on. I said I was glad for her, and I was. Then I walked her down.',)),
          ('Are you afraid of me?', ('No. I am afraid of there being only you. It is not the same thing.',)))),
    _row('SerithLeave', 'Serith', SERITH, SERITH_VOICE, 'firstone', (SERITH_SEAT, 180.0), ',es_asked,', ',pale,',
         ('I have said it. I will not give you leave, and I will not raise the Watch against you. The Warder is beyond the gate. It is the Pale\'s own. It takes no word from me. I made sure of that when we raised it.',
          'If you turn the Keystone the Bounds will answer you: the Stack, the Tarn, the Hanging Bound. I am telling you where they are because you would find them, and I will not have it said that I made you search.'),
         (('Will you stop me?', ('No. I will sit here and know that you are doing it. That is what I have instead.',)),
          ('I could leave it be.', ('You could. Ione\'s garden would be crystal in a few seasons. You will not leave it. I would think less of you.',)))),
    _row('SerithAfter', 'Serith', SERITH, SERITH_VOICE, 'firstone', (SERITH_SEAT, 180.0), ',pale,', '',
         ('It is small now. I walked its edge while you were on the stair. A hundred and twenty paces from this seat, every way. The orchard is outside it. I can hear leaves from here. I had forgotten that sound.',
          'You did not ask us. You did not break us either. You have left us room to say no in. Remember that it was you who measured it.',
          'The answer is still no. Nineteen of us, on a summit. When you come back, and you will, bring the third question with you.'),
         (('Was it wrong?', ('I do not know. Nor do you. I would trust you less if you did.',)),
          ('Is it room enough?', ('For nineteen people to sit in, and to end in, yes. Do not make it smaller.',)))),
    # ---- three of the nineteen, on the Watch
    _row('OthenE', 'Othen', 'SM_YP_Veiled1', 'bm_lewis', 'firstone', (OTHEN_SPOT, 200.0), '', '',
         ('Guest. Sit, if you like. Serith says you are to be treated as one, and I have been civil to worse.',
          'I kept the watch on the outer arm for four hundred years. I saw the eleven come. I was one of those who said: wait.'),
         (('Then why are you here?', ('Because I lost the vote and stayed. That is what a vote is. If I go into your for-ever I go as the one who was right. I would rather end beside the people I was wrong with.',)),)),
    _row('MirelE', 'Mirel', 'SM_YP_Veiled2', 'af_sky', 'firstone', (MIREL_SPOT, 140.0), '', '',
         ('You are her. You are smaller than they said.',
          'I was born the year of the strike. Nobody has ever asked me a thing I could say no to. So I said it. Serith told me that is a poor reason. She let me come anyway.'),
         (('Would you change your mind?', ('Perhaps. That is why I want there to be somewhere to change it from.',)),)),
    _row('KessunE', 'Kessun', 'SM_AP_Vigil', 'am_michael', 'firstone', (KESSUN_SPOT, 100.0), '', '',
         ('I set the Bounds. The Stack, the Tarn, the hanging stone. The Closing Stone by the stair is mine as well. I left it unwoven. A boundary that can be drawn small can be drawn to nothing, and we did not want to be tempted.',
          'I saw what it did to the orchard on the first morning. I did not unmake it. I want you to know that the one who built it looked.'),
         (('Could it be drawn smaller?', ('By someone who can weave. That is why I left it as it is. None of us will.',)),)),
    # ---- at the Landing, afterwards
    _row('AeonAfterE', 'Aeon', 'SM_AP_Aeon', 'bm_george', 'firstone', (AEON_LANDING, 20.0), ',pale,', '',
         ('The crystal let go of Ione\'s lowest row while I was standing in it. I am too old to be startled, and I was.',
          'You drew it in, and they did not give you leave. I know both of those things. I am not going to tell you what they add up to.',
          'Take this. The Sill keeps a store for travellers. There have not been many.'),
         (('Was I right?', ('I have been asked that for a very long time, by a great many people. I have stopped answering. It was never my answer they needed.',)),
          ('And Serith?', ('Is on her summit with eighteen others, saying no. Which is what she wanted. Smaller than she wanted.',)),
          ('What now?', ('There are two of them now. One under a city, one on a mountain. You will have to decide what a no is worth. Not today.',))),
         ',eschatia_done,', QUEST_DONE, {'divinity': 60.0, 'heal': True, 'note': 'Aeon shares the Sill\'s store with you. 60 Divinity, and you are fully healed.'}),
)

# ---------------------------------------------------------------- Serith at her seat

# Who speaks in the stage: display name, Kokoro voice, kind (Tools/build_physis_voice.py KINDS). Serith is beside her,
# in person: the First Ones' own kind.
SPEAKERS = {'Serith': ('Serith', SERITH_VOICE, 'firstone')}
STAGE_KEY = 'Watchseat'             # BP_Stilled's key: the stage's pages are voiced as person_key(STAGE_KEY, k)

# Played while she sits at Serith's seat (standing pauses it). The last line gives ,es_asked,. Nothing is answered.
STAGE = (
    ('', 'A long stone seat at the south edge of the Watch, facing down three terraces of crystal to the Sill, with the rings standing over all of it. Serith is sitting at one end. Physis sits down at the other, and stays.'),
    ('Serith', 'You sat with Caedra, and with a marshal of the Just, through her door. I have heard how it goes. You stay, and what is under the grief comes up. I will spare you the waiting. I will tell you what is under mine, and then I will ask you three things.'),
    ('Serith', 'In 2301, eleven of their ships came into the outer arm. They had called to us for fifty-two years. We had not answered, because we were afraid of what they would say when they learned what we had done to them. The Vigil voted. The count was even. I gave the word.'),
    ('Serith', 'I never learned whether they were armed. I did not ask then. Afterward I did not think I had earned the answer. Eleven. That is all I have let myself keep.'),
    ('', 'Physis knows a name that Serith does not: a hydrographer, twenty-six years old, on a ship called the Tern. She does not say it. It is not hers to give, and Serith has not asked.'),
    ('Serith', 'So. First. You would carry me for ever: the one who gave that word. Tell me what I would have to do, in all that time, for it to be finished. ... You do not know. Nor do I. I would rather it ended with me than learn that it does not end.'),
    ('Serith', 'Second. Everyone who said yes is in your keeping now. I do not say you keep them badly. I say there is no one left outside it. If you were wrong one day, who would be standing where they could see?'),
    ('Serith', 'Third, and then I am done. Who watches you? We watched them for ten thousand years. We watched badly, and it was still better than nobody. Who is it, for you?'),
    ('', 'Physis looks for the answer. She has crossed between stars and stopped a war, and she looks through all of it, and it is not there. Not hidden. Not there. The rings go on turning over the terraces.'),
    ('Serith', 'No. I did not think so. That is not an accusation. It is what the nineteen of us are for. A small no, kept where you can find it.'),
    ('Serith', 'Now hear the rest. The Pale is taking the Serene\'s gardens, and you will not leave that so. I know. I do not give you leave to touch it. I will not raise the Watch against you either, beyond what already stands. Whatever you do next, you will have done without us.'),
    ('', 'Physis gets up. Serith stays where she is, looking south. Behind them, across the court, the veil on the Keystone\'s gate has thinned to nothing.'),
)
STAGE_STEP = 6.5      # seconds of sitting per line


def stage_pages(stage=STAGE):
    """The pages BP_Stilled shows: a speaker's line under their name, narration as it is."""
    return [('%s: "%s"' % (SPEAKERS[who][0], line)) if who else line for who, line in stage]


# The mountain's three echoes (Trace Reading, Vaelun's request): (key, mesh, (x, y), z offset cm or None, yaw, the
# line, token).
ECHOES = (
    ('Council', 'SM_AP_Vigil', plan.ECHO_1[:2], None, plan.ECHO_1[2],
     'The Vigil in council on the orchard terrace, 2301: forty of them standing in a ring, nobody sitting. A chart of the outer arm lies on the grass with eleven marks on it.~"They have found the current. Soon they will find us, and ask what we did to them, and we will have to say." "Then say it." "To a people that young, holding that?"~Eschatia: the council.',
     ',es_echo1,'),
    ('Word', SERITH, plan.ECHO_2[:2], None, plan.ECHO_2[2],
     'The count has been taken, and it is even. Everyone is looking at one person. She is looking at the chart.~"If I am wrong, it is mine. If I am right, it is still mine." A long while. "Go."~Nobody moves at first, as if the word had to cross the terrace on foot.~Eschatia: the word.',
     ',es_echo2,'),
    ('Eleven', 'SM_YP_Veiled0', plan.ECHO_3[:2], None, plan.ECHO_3[2],
     'A glass on the high terrace, trained on the outer arm, and the watchers round it. Eleven small lights. Then ten. It takes four minutes. One of the watchers is counting aloud. She stops at six, and someone else finishes for her.~Serith stands at the back. She does not come to the glass.~Eschatia: the eleven.',
     ',es_echo3,'),
)

ESCHATIA_TUTORIALS = (
    ('Divinity current: step into the light to travel between Eschatia and the Center.', (plan.LANDING[0] + 10.0, plan.LANDING[1] + 8.0), (.35, 2.0, 1)),
    ('The Pale stands across the Rise. Dissonance: C / |LB|     Hold a note of your own: the Pale parts under it.', (_R[0] - 6.0, _Y[0]), (.6, 3.0, 1)),
    ('The bridge stands only in the past. Trace Reading: T / |LB|     What stood here bears your weight while you read.', (_R[1] - 19.0, _Y[1]), (.6, 3.0, 1)),
    ('There was never a bridge here. Resonance Link: G / |LB|     Look at the knot over the cutting, and it pulls you across.', (_R[2] - 19.0, _Y[2]), (.6, 3.0, 1)),
    ('The Watch\'s ward-wall. Settle: V / |LB|     Settle dissolves it, for 10 Divinity.', (_R[3] + 1.0, _Y[3]), (.6, 3.0, 1)),
    ('The Watch\'s lattice. Light Step: X / |LB|     Step through it as light.', (_R[3] + 11.0, _Y[3]), (.6, 3.0, 1)),
    ('Serith\'s seat. Sit With: H / |LB|     Stay while she speaks. Standing pauses her.', (SERITH_SEAT[0] - 3.0, SERITH_SEAT[1]), (.5, 2.5, 1)),
    ('The Keystone. Turn its dial, and the Pale\'s three Bounds will answer you.', (plan.KEYSTONE[0] - 6.0, 0.0), (.5, 2.5, 1)),
    ('The lifts run now. Step on, and ride between terraces.', (plan.bay_back(3) + 4.0, plan.LIFT_Y[3]), (.5, 2.5, 1)),
    ('The Stack\'s bridge stands only in the past. Trace Reading: T / |LB|     Then Light Step through the lattice, and carry the Bound\'s hold by Resonance Link out to the stone hung over the high terrace and back into the Ringstone on the rim.',
     (plan.STACK_HEAD[0] + 2.0, plan.STACK_HEAD[1]), (.6, 3.0, 1)),
    ('The Tarn\'s walk lies unwoven. Reweave: B / |LB|     Look at its turning pieces, and it remembers its shape.', (plan.TARN[0], plan.TARN[1] + plan.TARN_R + 6.0), (.6, 3.0, 1)),
    ('Knots lead up to the Hanging Bound. Resonance Link: G / |LB|     The stepping stone first, then the stone above it. A knot on the ground brings you down.',
     (plan.HANG_STAND[0], plan.HANG_STAND[1]), (.6, 3.0, 1)),
    ('The Closing Stone. Reweave: B / |LB|     Weave it, and the Pale is drawn small.', (plan.CLOSESTONE[0] + 4.0, plan.CLOSESTONE[1]), (.5, 2.5, 1)),
)

ARRIVAL_LINE = ('Arrival at Eschatia', 'Divinity speaks. Arche again: Eschatia, the Vigil\'s oldest ground, under the rings. I can carry you to the foot of this mountain and no further. Something on it is holding me out. Aeon is on the Sill, to the west. Go there first.')

MESSAGES = {
    'arrive': 'Eschatia.~The current has set Physis down on the lowest terrace of a mountain. Above her, four more, pale as frost, and over them Arche\'s rings.',
    'edge': 'The Pale parts under her note, wide enough for one.~Beyond it Divinity is silent. She has never been anywhere it was not.',
    'walk': 'The bridge stands as it stood, for as long as she reads it.',
    'span': 'The knot sets her down on the cutting\'s lip.',
    'gbar': 'The Watch\'s ward-wall settles into the stair.',
    'glat': 'The lattice opens as Physis steps through it as light. The Watch is above her.',
    'asked': 'Three questions, and she has answered none of them.~Serith has given no leave and promised no hindrance. Across the court the Keystone\'s gate stands open.',
    'warder': 'The Warder falls.~The Keystone stands in the court behind it, still holding its three Bounds.',
    'key': 'The Keystone turns.~Down the mountain the three Bounds answer: on the Stack, in the Tarn, on the hanging stone. Beside every Rise a lift begins to move.',
    'bound1': 'The dial turns. Over the orchard the Hanging Bound lets go of the Pale.',
    'bound2': 'The dial turns. On the Tarn\'s islet the Bound lets go of the Pale.',
    'bound3': 'The Stack Bound\'s hold goes into the Ringstone. On the Stack its light goes out.',
    'b1field': 'The Pale round the Bound breaks.',
    'b2wall': 'The Watch\'s ward-wall settles into the islet.',
    'b3lat': 'The lattice opens as Physis steps through it as light.',
    'b3walk': 'The Stack\'s bridge stands as it stood, for as long as she reads it.',
    'cause': 'The Tarn\'s walk remembers its shape.',
    'drawn': 'All three Bounds are drawn in.~The Pale still stands, with nothing holding it out but the Keystone. On the Watch, beside the head of the stair, the Closing Stone is waiting.',
    'pale': 'The Closing Stone closes, and the Pale draws back to the summit like a tide going out.~Behind it Divinity returns to the mountain a terrace at a time. Crystal takes colour. A leaf moves.~On the Watch nineteen people are inside a boundary two hundred and forty paces across. Nobody asked them.',
    'sigil': 'The Warder\'s Sigil. Health Augmentation: one more Health Tank, and you are fully healed.',
    'count': 'The Count of Eleven. Health Augmentation: one more Health Tank, and you are fully healed.',
    'echo': 'The mountain remembers that night here. Vaelun, on the Sill, wants all three.',
    'record': 'The night of 2301 is read whole. The Tally House\'s door stands open.',
    'bowl': 'The song bowl. Ione, on the Sill, will want it.',
    'cache': 'A Watch cache. Divinity +40.',
    'dial_wait': 'The Keystone\'s dial does not move while the Warder stands over it.',
    'dial_field': 'The dial is inside the Pale\'s own light.',
    'dial_wall': 'The dial will not move while the ward-wall stands over it.',
    'bound_wait': 'The Bound does not answer her. It answers to the Keystone, on the Watch.',
    'feed_first': 'The Bound\'s hold is behind the Watch\'s lattice.',
    'lattice': 'The lattice opens as Physis steps through it as light.',
    'close_wait': 'The Closing Stone does not stir. The Pale is still held out by its Bounds.',
    'sung': 'On the Sill, at dusk, somebody is singing to a row of trees.',
    'stage_wait': 'The seat is empty. Serith is not here yet.',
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


def voiced_lines():
    """(title, text, voice, kind) of every line voiced in a person's own voice besides conversations: Serith's lines in
    the stage at her seat."""
    rows = []
    for k, (who, line) in enumerate(STAGE):
        if who:
            _name, voice, kind = SPEAKERS[who]
            rows.append((person_key(STAGE_KEY, k), line.replace('...', ','), voice, kind))
    return rows


def eschatia_entries():
    """Logbook rows (category, title, text) for every scan, lock kind and enemy."""
    return [row[:3] for row in ESCHATIA_SCANS] + list(ESCHATIA_GATES) + [entry[4] for entry in ESCHATIA_ENEMIES.values()]
