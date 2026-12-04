"""The final trailer's edit: which shots, in what order, for how many frames; the voices, sounds and cards over them.
Read by Tools/trailer/cut_final.py. Thirty frames a second; the score's bar is 90 frames (3 s), its beat 22.5.

The words on screen are the store page's own (Marketing/Steam/Store/about_this_game_final.md). The voices are lines
the game already speaks, cut from its voice files: nothing was recorded or written for the trailer.

  bars  1- 4   0:00  two lines on black; the awakening        (score: flute, hummed chords)
  bars  5- 8   0:12  the Center; the war                       (violins)
  bars  9-16   0:24  the worlds and their people, who do not thank her   (horns; a roll at the end)
  bars 17-20   0:48  the table                                 (oboe; the roll grows)
  bars 21-28   1:00  the anthem: what she fights, and the worlds in the middle of the game
  bars 29-36   1:24  a tone higher: the last three worlds, and what mending looks like
  bar  37      1:48  no music: one line
  bars 38-39   1:51  the title on the last chord
"""

S, B = 'shot', 'black'
EDIT = [
    # ---- bars 1-4: two lines, then the awakening
    (B, 135),
    (S, 'Awakening', 'a1_eye', 66, 30, {'fade_in': 14}),
    (S, 'Awakening', 'a1_gasp', 54),
    (S, 'Awakening', 'a3_above', 45, 20),
    (S, 'Awakening', 'a5_rise', 60, 16),
    ('mark', 'statement', 5),
    # ---- bars 5-8: the Center; the war
    (S, 'Awakening', 'a6_reveal', 120),
    (S, 'Center', 'c2_ring', 60, 10),
    (S, 'Station', 's2_battle', 90),
    (S, 'Station', 's3_approach', 90),
    ('mark', 'rising', 9),
    # ---- bars 9-16: the worlds
    (S, 'Station', 'hs_walk', 45, 12),
    (S, 'Station', 'hs_boss', 45, 14),
    (S, 'Conclave', 'hc_well', 90),
    (S, 'Conclave', 'n3_patience', 90),
    (S, 'Conclave', 'n2_overhead', 90, 10),
    (S, 'Grove', 'g1_valley', 45, 30),
    (S, 'Grove', 'hg_heart', 45, 20),
    (S, 'Arche', 'w_span', 90, 4),
    (S, 'Arche', 'r6_lens', 45, 30),
    (S, 'Halcyon', 'h1_harbour', 45, 30),
    (S, 'Hesper', 'e1_market', 45, 20),
    (S, 'Hesper', 'e2_concord', 45, 20),
    ('mark', 'bridge', 17),
    # ---- bars 17-20: the table
    (S, 'Threshold', 'tt_wide', 90, 10),
    (S, 'Threshold', 'tt_listen', 135, 0, {'fade_out': 22}),
    (B, 135),
    ('mark', 'anthem', 21),
    # ---- bars 21-28: the anthem
    (S, 'Arche', 'f_sunderer', 69, 8),
    (S, 'Arche', 'k_meteor', 66, 0),      # the whole of it: the strike lands on its frame 22
    # the two monsters, staged again for their new clips on 2026-11-28 (shots.py 'Creatures'): the lion breathes fire, the fiend opens its rift
    (S, 'Creatures', 'mn_lion', 45, 8),
    (S, 'Creatures', 'mn_fiend', 45, 8),
    (S, 'Ardent', 'd1_field', 45, 30),
    (S, 'Ardent', 'd2_town', 45, 20),
    (S, 'Morrow', 'm1_valley', 45, 20),
    (S, 'Morrow', 'm2_school', 45, 20),
    (S, 'Morrow', 'm3_edda', 45, 15),
    (S, 'Asteria', 't2_orrery', 45, 20),
    (S, 'Asteria', 't1_galleries', 45, 20),
    (S, 'Aithra', 'i1_town', 45, 20),
    (S, 'Aithra', 'hi_rain', 45, 20),
    (S, 'Aithra', 'i2_colonnade', 90),
    ('mark', 'ascent', 29),
    # ---- bars 29-36: a tone higher
    (S, 'Fallow', 'f1_air', 45, 30),
    (S, 'Fallow', 'f5_close', 45, 20),
    (S, 'Fallow', 'hf_avenue', 90),
    (S, 'Eschatia', 'z1_rings', 90),
    (S, 'Eschatia', 'hz_walk', 45, 30),
    (S, 'Eschatia', 'hz_rings', 45, 30),
    (S, 'Eschatia', 'z3_terraces', 90, 5, {'to': ('Eschatia', 'z3_after', 5), 'to_span': (.2, .8)}),
    (S, 'Mneme', 'q3_ring', 45, 40),
    (S, 'Mneme', 'q2_keel', 45, 20),
    (S, 'Mneme', 'hq_keel', 90),
    (S, 'Mneme', 'hq_heart', 90),
    ('mark', 'silence', 37),
    # ---- bar 37: one line; then the title
    (B, 90),
    ('mark', 'coda', 38),
    ('logo', 255, {'in': 22, 'tag_at': 58, 'fade_out': 34}),
]

# Words on screen: (first frame, last frame), from the store page.
CARDS = [
    {'text': 'Eleven years into the war,', 'from': 12, 'to': 66, 'size': 56},
    {'text': 'the universe gives itself a body.', 'from': 72, 'to': 132, 'size': 56},
    {'text': 'Her power is absolute.', 'from': 1672, 'to': 1734, 'size': 62},
    {'text': 'Her understanding is not.', 'from': 1740, 'to': 1797, 'size': 62},
]
TAGLINE = 'Ending a war takes more than winning it.'

# Voices: file under Art/Audio, the seconds of it used (cut at the nearest pause), where it starts (bar, beat), and
# the caption shown in the lower bar while it plays.
VOICES = [
    {'who': 'Divinity', 'file': 'Voice/Center/S_VO_Awakening.wav', 'from': 1.45, 'to': 3.9, 'reach': .08, 'at': (5, .3),
     'text': 'You are home, Physis.'},
    {'who': 'Divinity', 'file': 'Voice/S_VO_BetweenTheFleets.wav', 'from': 1.36, 'to': 5.62, 'at': (7, .3),
     'text': 'Two fleets, eleven years, and between them the same living substance.'},
    {'who': 'Patience', 'file': 'Conclave/Voice/S_VO_TalkPatiencedone0.wav', 'to': 6.3, 'at': (11, .3),
     'text': 'I have waited eleven years for one of you to stop. Thank you.'},
    {'who': 'Maruth', 'file': 'Arche/Voice/S_VO_TalkMaruthstone4.wav', 'from': 2.66, 'to': 6.95, 'reach': .1, 'at': (14, .2),
     'text': ['A silence is not a peace.', 'I have outlived more silences than your species has had wars.']},
    {'who': 'Marr', 'file': 'Halcyon/Voice/S_VO_TalkMarr2.wav', 'to': 1.75, 'reach': .35, 'at': (15, 2.1),
     'text': 'I am not going to thank you.'},
    {'who': 'Vaelun', 'file': 'Hesper/Voice/S_VO_TalkVaelun2.wav', 'to': 3.77, 'reach': .06, 'at': (16, .3),
     'text': 'I will not thank you. I do not know yet what you have done.'},
    {'who': 'Maren', 'file': 'Threshold/Voice/S_VO_TalkReckoning19.wav', 'at': (17, 1.0),
     'text': ['My son flew at Meridian. He was twenty-two.', 'I would like someone at this table to tell me what for.']},
    {'who': 'Aeon', 'file': 'Threshold/Voice/S_VO_TalkAeondone1.wav', 'to': 7.3, 'at': (33, 1.0),
     'text': ['You did not make them agree. You did something harder.', 'You stayed until they could bear to.']},
    {'who': 'Cassian', 'file': 'Threshold/Voice/S_VO_TalkReckoning210.wav', 'at': (37, .5), 'gain': 1.5,
     'text': 'Physis. Did it work?'},
]

# Sounds: the game's own, and three made here ('boom', 'swell', 'flame': see cut_final.py). Levels are peak dB; 'pitch' plays a
# sound lower and longer (under 1) as the game does.
EFFECTS = [
    # The heart file holds two beats 1.4 s apart; only its first is used, every half bar, so it keeps the score's time.
    {'file': 'Center/S_Awaken_Heart.wav', 'at': (1, 0), 'shift': 0.0, 'level': -9, 'length': 1.2, 'tail': .3},
    {'file': 'Center/S_Awaken_Heart.wav', 'at': (1, 2), 'shift': -.1, 'level': -8, 'length': 1.2, 'tail': .3},
    {'file': 'Center/S_Awaken_Heart.wav', 'at': (2, 0), 'shift': -.1, 'level': -7, 'length': 1.2, 'tail': .3},
    {'file': 'Center/S_Awaken_Heart.wav', 'at': (2, 2), 'shift': -.1, 'level': -6, 'length': 1.2, 'tail': .3},
    {'file': 'Center/S_Awaken_Gasp.wav', 'at': (1, 0), 'shift': 6.6, 'level': -8, 'tail': 1.2, 'length': 5.0},
    {'file': 'S_Opening.wav', 'from': 14.0, 'length': 6.4, 'at': (7, 0), 'level': -15, 'head': .5, 'tail': 1.6},
    {'file': 'Arche/S_Weave.wav', 'at': (14, 0), 'shift': 1.85, 'level': -12, 'tail': .8},
    {'file': 'swell', 'at': (21, 0), 'length': 2.6, 'level': -11},
    {'file': 'boom', 'at': (21, 0), 'level': -7},
    {'file': 'Center/S_Settle.wav', 'at': (21, 0), 'shift': .05, 'level': -11, 'tail': .8},
    {'file': 'Game/S_SwordSwing2.wav', 'at': (21, 3), 'shift': .52, 'level': -11},
    {'file': 'Game/S_SwordHeavy.wav', 'at': (21, 3), 'shift': .79, 'level': -8},
    {'file': 'Game/S_DroneExplosion.wav', 'at': (21, 3), 'shift': .93, 'level': -10, 'tail': .8},
    {'file': 'Center/S_Sentinel_Roar.wav', 'at': (22, 2), 'shift': .1, 'level': -14, 'tail': .8, 'length': 2.2},
    {'file': 'Arche/S_AnimalCry.wav', 'at': (23, 0), 'shift': .15, 'level': -17, 'tail': .3},
    # The two monsters' own moves (added 2026-11-28 at the author's word): the lion's fire from the frame its head comes down (17 frames
    # into its shot) to the cut; the fiend's wings thrown wide 18 frames into its shot, the rush peaking on that frame and the burst after.
    {'file': 'Game/S_PlasmaBurn.wav', 'at': (22, 2), 'shift': .55, 'level': -9, 'pitch': .8, 'tail': .4, 'length': 1.0},
    {'file': 'flame', 'at': (22, 2), 'shift': .55, 'length': .98, 'level': -6},
    {'file': 'Game/S_SwordSwing3.wav', 'at': (23, 0), 'shift': .30, 'level': -9, 'pitch': .5, 'tail': .1},
    {'file': 'Game/S_Explosion3.wav', 'at': (23, 0), 'shift': .60, 'level': -7, 'pitch': .7, 'head': .01, 'tail': .45, 'length': .68},
    {'file': 'Aithra/S_Thunder.wav', 'at': (27, 0), 'shift': .05, 'level': -9, 'tail': 2.0, 'length': 5.6},
    {'file': 'boom', 'at': (29, 0), 'level': -11},
    {'file': 'boom', 'at': (38, 0), 'level': -6},
]
