"""The trailer's shots, level by level (read by trailer_ue.py in Unreal and by cut.py outside it). Pure Python.

Positions are Unreal centimetres. A shot: name, frames (30 fps), keys of (time 0..1, camera position, look-at point
[, roll]), focal length in mm (the cine camera's sensor is 24.89 mm wide), optional focus distance (cm) and aperture
for depth of field, 'ev' exposure compensation in stops, 'ease' for a move that starts and ends at rest. Two keys make a straight move at constant speed.
In the Awakening, 'anim' is the second of the get-up clip (and of the eye clip) at which the shot starts.
"""
import math


def aim(pos, pitch, yaw, reach=10000.0):
    """A look-at point `reach` cm ahead of pos along a pitch and yaw in degrees."""
    p, y = math.radians(pitch), math.radians(yaw)
    return (pos[0] + math.cos(p) * math.cos(y) * reach, pos[1] + math.cos(p) * math.sin(y) * reach, pos[2] + math.sin(p) * reach)


def move(a, pa, ya, b, pb, yb):
    return [(0, a, aim(a, pa, ya)), (1, b, aim(b, pb, yb))]


# The wake point in the Center and its floor: the stand-in Physis lies with her head at W(3, 36, 22), feet toward -x,
# and stands up facing +x about 40 cm behind W(0, 0, 0).
WAKE = (-68400.0, 0.0, 1183.6)


def W(x, y, z):
    return (WAKE[0] + x, WAKE[1] + y, WAKE[2] + z)


LEFT_EYE = W(8.45, 36.6, 38.3)   # while she lies still, before the first breath lifts her head 13 cm

def rel(origin, facing, fwd=0.0, right=0.0, up=0.0):
    """A point `fwd` cm ahead of origin along a facing (degrees), `right` cm to that facing's right, `up` cm higher."""
    c, s = math.cos(math.radians(facing)), math.sin(math.radians(facing))
    return (origin[0] + c * fwd - s * right, origin[1] + s * fwd + c * right, origin[2] + up)


WALK, JOG = 285.0, 570.0          # cm/s that the walk and jog clips' root motion carries her
CLIP_AT = (-68820.0, -420.0, 1183.6)   # the clear floor by the wake point in the Center, for looking at clips
CLIP_CAM = rel(CLIP_AT, 54, fwd=220, right=900, up=120)
CLIP_LOOK = rel(CLIP_AT, 54, fwd=220, up=105)

K = 'Katana/'
EYES = '/Game/Center/Cinema/A_Physis_EyesOpen'    # the face clip: a blink 9.0 s in
PISTOL_WALK = 307.6                               # cm/s of the pistol walk clip


def two(name, frames, a, b, look, focal=24, look2=None, **more):
    """A straight move from a to b, looking at one point (or from `look` to `look2`)."""
    shot = {'name': name, 'frames': frames, 'focal': focal, 'keys': [(0, a, look), (1, b, look2 or look)]}
    shot.update(more)
    return shot


def behind(name, frames, at, facing, back=700.0, side=-120.0, height=100.0, pitch=5.0, push=0.0, lift=0.0, turn=0.0, focal=24, **more):
    """A view from behind someone standing at `at` and facing `facing`: the camera `back` cm behind her, `side` cm to her
    right and `height` over her feet, looking along her facing (turned by `turn`) `pitch` degrees up. It moves `push` cm
    forward and `lift` cm up over the shot. The picture is 2.39:1: at 24 mm that is 12 degrees above and below the aim,
    so from 7 m at 1 m high and 5 degrees up her whole figure stands in the lower half."""
    a = rel(at, facing, -back, side, height)
    b = rel(at, facing, -back + push, side, height + lift)
    shot = {'name': name, 'frames': frames, 'focal': focal, 'keys': [(0, a, aim(a, pitch, facing + turn)), (1, b, aim(b, pitch, facing + turn))]}
    shot.update(more)
    return shot


def physis(at, facing, clip='Physis_MM_Idle', **more):
    member = {'kind': 'physis', 'at': at, 'facing': facing, 'clip': clip}
    member.update(more)
    return member


def walk(start, facing, frames, speed=WALK, rate=1.0, clip='Physis_MF_Unarmed_Walk_Fwd', rise=0.0, **more):
    """Physis walking a straight line. A clip plays on the spot in a sequence (the game moves her itself), so her
    travel is keyed here to match the clip's own stride: `speed` cm/s at rate 1; `rise` cm climbed over the shot."""
    end = rel(start, facing, fwd=speed * rate * frames / 30.0, up=rise)
    member = {'kind': 'physis', 'clip': clip, 'rate': rate, 'path': [(0, start, facing), (1, end, facing)]}
    member.update(more)
    return member


def fx(name, at, frame, length=40, facing=0.0, **more):
    member = {'kind': 'fx', 'class': '/Game/Characters/Physis/Blueprints/' + name, 'at': at, 'facing': facing, 'from': frame, 'to': frame + length}
    member.update(more)
    return member


def puff(at, frame, size, life, element, facing=0.0):
    """One burst of an element (BP_ElementFX: the cloud a creature's elemental move leaves), `life` seconds from `frame`."""
    return fx('BP_ElementFX', at, frame, int(round(life * 30)) + 1, facing=facing, set={'Life': life, 'Element': element, 'Born': size})


CAST_CLIP = '/Game/Arche/Rigged/A_MN_%s_Cast'
LION_AT, LION_TURN = (-2201.0, -12818.0, 865.0), 14.0       # the Pyre Lion where Arche stands it (its middle; its feet are 128 lower), turned a little past her
FIEND_AT, FIEND_TURN, RIFT_TURN = (20720.0, 15227.0, 2176.0), 40.0, 20.0     # the Night Fiend (feet 150 lower), turned to the camera; its rift runs 20 degrees aside of it

# ---- places the staged shots stand on (centimetres; ground heights probed in each level)
HALL_CAM = (4250.0, -380.0, 0.0)         # Meridian Station's hall: under the camera's first place
HALL = rel(HALL_CAM, 9, 650, 60)         # where she starts down it
BOSS_AT = (14150.0, -330.0, 0.0)         # its last room, 8 m before the Mecha Breacher (14900, 0, 230)
ARCH_WALK = (-74000.0, 0.0, 668.0)       # the Conclave's main road, just north of the Wellspring's arch (-74220)
GATE_AT = (23300.0, -2000.0, 4002.0)     # the Grove: the foot of the rise to the Array's gate (25800), where the Heartwood shows over the wall
SPAN = (-15950.0, 3000.0, 800.0)         # Kathodos: the south lip of the Great Chasm, at the Sundered Span
COURT = (39350.0, -260.0, 3200.0)        # the Lens Court, before the Sunderer (which stands at 40600, 0, 3720)
MITE = (38900.0, 0.0, 3330.0)            # the Sunderer's foremost ward
LION_P = (-1650.0, -12818.0, 744.0)      # 5.5 m before the Pyre Lion's lair (-2201, -12818), by the Cisterns
SEAT = (42640.0, 0.0, 5153.0)            # the Threshold: her place at the table (the table's middle is 43250, 0)
SQUARE = (-32300.0, -2500.0, 3200.0)     # Lower Aithra's square
AVENUE = (20200.0, -520.0, 3423.0)       # Fallow: Capitol Avenue (it climbs 7.7 cm a metre northward; a car stands at 21300, -900)
WATCH = (25000.0, 0.0, 8600.0)           # Eschatia: the Watch's court
RIM = (20300.0, 0.0, 8600.0)             # its south rim, under the rings
KEEL = (24420.0, 0.0, 4000.0)            # Mneme: the Tern's keel, level from 244 m to the Watch's lattice at 252 m
DECK = (45200.0, 0.0, 5215.0)            # the Engine Deck, before the Heart's veil (45600)

STORM = [{'cls': 'BP_AithraDirector_C', 'set': {'OpenAt': 1000000000.0}}, {'tag': 'AithraRain', 'follow': True, 'show': True}]
PALE = [{'cls': 'BP_EschatiaDirector_C', 'set': {'OpenAt': 1000000000.0}}]
LEAF = [{'cls': 'BP_EschatiaDirector_C', 'set': {'OpenAt': -1000.0}}, {'tag': 'EschatiaMotes', 'follow': True, 'show': True}]
ICE = [{'cls': 'BP_MnemeDirector_C', 'set': {'OpenAt': 1000000000.0}}]
# When the final trailer was rendered the rigged monsters floated a metre and a half once the game ran (the hover
# measured a rig's doubled culling box). For their shots the Pyre Lion and the Night Fiend are marked Static (no hover)
# and held where the level stands them. The game was fixed the day after (Tools/blueprint_logic/standing.py): they
# stand without this now, and the bind only keeps them from walking out of their shots.
GROUNDED = [{'label': 'Scene Monster Lair 1 0', 'set': {'Static': True}, 'place': True},
            {'label': 'Scene Monster Lair 7 0', 'set': {'Static': True}, 'place': True}]

LEVELS = {
    'Awakening': {'map': '/Game/Levels/L_CenterOfTheUniverse', 'shots': [
        {'name': 'a1_eye', 'ev': -0.8, 'frames': 96, 'anim': 1.2, 'focal': 85,
         'keys': [(0, W(3.2, 36.6, 57.5), LEFT_EYE), (1, W(3.6, 36.6, 55.5), LEFT_EYE)]},
        {'name': 'a1_gasp', 'ev': -1.3, 'frames': 60, 'anim': 4.4, 'focal': 35, 'focus': 125, 'aperture': 2.0,
         'keys': [(0, W(-62, 150, 44), W(-14, 36, 40)), (1, W(-54, 150, 50), W(-14, 36, 42))]},
        {'name': 'a3_above', 'ev': -1.0, 'frames': 96, 'anim': 6.4, 'focal': 21, 'ease': True,
         'keys': [(0, W(-92, 36, 400), W(-82, 36, 10), 0), (1, W(-92, 36, 900), W(-82, 36, 10), 30)]},
        {'name': 'a5_rise', 'frames': 84, 'anim': 13.7, 'focal': 28, 'focus': 480, 'aperture': 2.8,
         'keys': [(0, W(-430, 230, 35), W(-20, 0, 100)), (1, W(-400, 250, 50), W(-20, 0, 125))]},
        {'name': 'a6_reveal', 'frames': 120, 'anim': 16.0, 'focal': 21, 'ease': True,
         'keys': [(0, W(-200, -60, 165), W(1400, 100, 200)), (1, W(-2600, 1900, 2800), W(9000, -1500, 600))]},
    ]},
    'Center': {'map': '/Game/Levels/L_CenterOfTheUniverse', 'shots': [
        {'name': 'c1_rays', 'frames': 105, 'focal': 21, 'keys': move((-27000, -9500, 5710), -7, 16, (-23200, -8050, 5820), -6, 19)},
        {'name': 'c2_ring', 'frames': 90, 'focal': 21, 'keys': move((-4600, -6100, 1017), 5, 53, (-3500, -4650, 992), 6, 53)},
        {'name': 'c5_temple', 'frames': 90, 'focal': 21, 'keys': move((58000, 0, 4465), 1, 0, (61900, 0, 4365), 4, 0)},
    ]},
    'Station': {'map': '/Game/Levels/L_BattleStation', 'shots': [
        {'name': 's2_battle', 'frames': 120, 'focal': 12, 'keys': move((8500, -224000, 29000), -5, 88, (7800, -212000, 27300), -6, 89)},
        {'name': 's3_approach', 'frames': 90, 'focal': 12, 'keys': move((7000, -100000, 13500), -5, 87, (5000, -70000, 9000), -4, 87)},
        behind('hs_walk', 66, HALL, 9, back=650, side=-60, height=105, pitch=2, push=400,
               cast=[walk(HALL, 9, 66, speed=PISTOL_WALK, clip='Physis_MF_Pistol_Walk_Fwd', weapon='gun')]),
        two('hs_boss', 75, rel(BOSS_AT, 24.6, -340, 105, 128), rel(BOSS_AT, 24.6, -290, 95, 133), (14900, 0, 250), 24,
            cast=[physis(BOSS_AT, 24.6, K + 'Physis_AS_HK_Idle', weapon='katana')]),
    ]},
    'Conclave': {'map': '/Game/Levels/L_Conclave', 'shots': [
        behind('hc_well', 90, ARCH_WALK, 0, back=650, side=-30, height=100, pitch=6, push=480, focal=21,
               cast=[walk(ARCH_WALK, 0, 90)]),
        two('n2_overhead', 105, (-30000, 0, 3000), (-29000, 0, 3200), (20000, 0, 9000), 18, look2=(20000, 0, 70000), ease=True),
        two('n3_patience', 90, (-45200, 3400, 930), (-44700, 3800, 960), (-43000, 5200, 1250), 35),
    ]},
    'Grove': {'map': '/Game/Levels/L_Grove', 'shots': [
        two('g1_valley', 105, (-64000, -4000, 26000), (-56000, 0, 24000), (20000, 0, 3600), 21),
        two('g3_thorn', 75, (-43400, 9000, 4100), (-43000, 9250, 4090), (-40500, 10800, 4100), 35),
        two('hg_heart', 80, rel(GATE_AT, 0, -270, 85, 45), rel(GATE_AT, 0, -235, 80, 55), (33000, -2000, 7360), 18,
            cast=[physis(GATE_AT, 0)]),
    ]},
    'Arche': {'map': '/Game/Levels/L_Arche', 'bind': GROUNDED, 'shots': [
        two('r1_basin', 105, (-28000, -16000, 7000), (-24000, -14500, 6600), (40000, 0, 4500), 24),
        two('w_span', 100, rel(SPAN, 0, -700, -300, 300), rel(SPAN, 0, -610, -270, 292), (-14300, 3260, 740), 24,
            cast=[physis(SPAN, 0)],
            bind=[{'label': 'Scene The Span', 'cpd': [{'component': 'Shape', 'index': 0, 'keys': [(0, 0.0), (10, 0.0), (28, .12), (56, .55), (78, .93), (88, 1.0)]}]}]),
        two('f_sunderer', 80, rel(COURT, 11.7, -700, -120, 60), rel(COURT, 11.7, -600, -110, 66), (40600, 0, 3610), 18,
            cast=[physis(COURT, 11.7, K + 'Physis_AS_HK_Idle', weapon='katana'),
                  fx('BP_SettleWave', (COURT[0], COURT[1], COURT[2] + 100.0), 10, 60)]),
        # A strike: the clip turns on the spot, so she stands a blade's length from the Sunderer's foremost ward.
        two('k_meteor', 66, (38450, -110, 3262), (38500, -110, 3266), (39800, -80, 3520), 24,
            cast=[physis((MITE[0], MITE[1] - 165, 3200.0), 90, K + 'Physis_AS_F_Meteor', weapon='katana'),
                  fx('BP_SlashFX', (MITE[0], MITE[1] - 70, 3330.0), 22, 6, facing=90, roll=-55.0),
                  fx('BP_Spark', MITE, 24, 12), fx('BP_DroneBurst', MITE, 26, 60)],
            bind=[{'label': 'Scene Enemy L1 Sunderer Ward 4', 'show': [(0, True), (27, False)]}]),
        two('mn_lion', 60, rel(LION_P, 180, -340, 95, 130), rel(LION_P, 180, -290, 90, 133), (-2150, -12818, 935), 24,
            cast=[physis(LION_P, 180, K + 'Physis_AS_HK_Idle', weapon='katana')]),
        two('mn_fiend', 60, (21400, 15800, 2130), (21290, 15710, 2135), (20720, 15227, 2185), 24),
        two('r6_lens', 96, (37000, -2400, 3450), (39000, -1600, 3550), (45200, 0, 5000), 24),
    ]},
    # The two shots of the monsters, staged again on 2026-11-28 (author: "change JUST the scenes with the creatures in the trailer with the new
    # animations of the creatures"). Each does the move of its element on its new Cast clip. The level's own monster is held (Static, where the
    # level stands it, turned to face) and the sequence plays the clip on its Body; the element's effect is the game's own BP_ElementFX, born on
    # the frames the game would spawn it. Cameras and Physis are as they were in 'Arche'. Rendered apart, so no other shot of Arche changes.
    'Creatures': {'map': '/Game/Levels/L_Arche', 'bind': [
        {'label': 'Scene Monster Lair 1 0', 'set': {'Static': True}, 'place': True, 'facing': LION_TURN},
        {'label': 'Scene Monster Lair 7 0', 'set': {'Static': True}, 'place': True, 'facing': FIEND_TURN}], 'shots': [
        # Fire breath: its head is back as the shot opens, it thrusts at frame 25 and the flame goes by on her left.
        two('mn_lion', 60, rel(LION_P, 180, -340, 95, 130), rel(LION_P, 180, -290, 90, 133), (-2150, -12818, 935), 24,
            cast=[physis(LION_P, 180, K + 'Physis_AS_HK_Idle', weapon='katana')] + [
                puff(rel((LION_AT[0], LION_AT[1], LION_AT[2] - 128 + 115), LION_TURN, 150 + 290), f, (2.9, 1.1, 1.0), 0.4, 1, LION_TURN) for f in range(25, 52, 3)],
            bind=[{'label': 'Scene Monster Lair 1 0', 'clips': [(CAST_CLIP % 'PyreLion', 0, None, 1.0, 0.183)]}]),
        # Rift: it is folded in its wings as the shot opens, throws them wide at frame 26, and the bursts run toward the camera's side.
        two('mn_fiend', 60, (21400, 15800, 2130), (21290, 15710, 2135), (20720, 15227, 2185), 24,
            cast=[puff(rel((FIEND_AT[0], FIEND_AT[1], FIEND_AT[2] - 150 + 240), RIFT_TURN, 263 + 190 * i), 26 + 4 * i, (1.5, 1.5, 2.4), 0.7, 5) for i in range(4)],
            bind=[{'label': 'Scene Monster Lair 7 0', 'clips': [(CAST_CLIP % 'NightFiend', 0, None, 1.0, 0.133)]}]),
    ]},
    'Halcyon': {'map': '/Game/Levels/L_Halcyon', 'shots': [
        two('h1_harbour', 100, (-64000, 0, 20000), (-56000, 0, 18500), (20000, 0, 2000), 21),
        two('h2_light', 80, (21200, 26800, 1203), (21500, 27100, 1260), (26200, 32000, 3600)),
    ]},
    'Hesper': {'map': '/Game/Levels/L_Hesper', 'shots': [
        two('e1_market', 85, (-10600, -1700, 3450), (-10300, -1500, 3440), (-7000, 1000, 3535)),
        two('e2_concord', 85, (39800, -2600, 4679), (40600, -2200, 4700), (45200, 0, 5372)),
    ]},
    'Morrow': {'map': '/Game/Levels/L_Morrow', 'shots': [
        two('m1_valley', 85, (15000, -6000, 3615), (15400, -5700, 3640), (30000, 6000, 4200)),
        two('m2_school', 80, (-400, -19000, 4058), (-100, -19400, 4000), (4000, -25000, 3715)),
        two('m3_edda', 75, (-28000, -1200, 2290), (-28020, -1300, 2285), (-28000, -1800, 2265), 50, focus=560, aperture=2.8),
    ]},
    'Asteria': {'map': '/Game/Levels/L_Asteria', 'shots': [
        two('t1_galleries', 85, (15000, -6000, 6119), (15500, -5600, 6140), (30000, 6000, 6754), ev=1.0),
        two('t2_orrery', 85, (39800, -2600, 6475), (40500, -2250, 6500), (45200, 0, 7173), ev=1.0),
    ]},
    'Threshold': {'map': '/Game/Levels/L_Threshold', 'shots': [
        two('x1_ear', 90, (39800, -2600, 5514), (40400, -2300, 5540), (45200, 0, 6182)),
        two('x3_aeon', 75, (-29300, -700, 3590), (-28950, -760, 3600), (-28000, -800, 3570), 50, focus=1100, aperture=2.8),
        two('tt_wide', 120, (41300, -140, 5283), (41480, -120, 5280), (48800, 0, 6050), 18, ev=.5,
            cast=[physis(SEAT, 0)]),
        # Her face is turned from the level's sun (18 lux, from behind her right shoulder): a key lamp from her left
        # front gives it about 11 lux, a fill from the right 3.
        two('tt_listen', 150, (42960, 70, SEAT[2] + 151), (42940, 60, SEAT[2] + 152), (SEAT[0], SEAT[1], SEAT[2] + 151), 85, focus=322, aperture=4.0, ev=.3,
            cast=[physis(SEAT, 0, face=[(EYES, 0, None, 1.0, 8.2)]),
                  {'kind': 'light', 'at': (SEAT[0] + 120, SEAT[1] - 75, SEAT[2] + 178), 'candelas': 22.0, 'radius': 420.0, 'size': 30.0, 'colour': (1.0, .95, .88)},
                  {'kind': 'light', 'at': (SEAT[0] + 130, SEAT[1] + 60, SEAT[2] + 150), 'candelas': 5.0, 'radius': 420.0, 'size': 30.0}]),
    ]},
    'Ardent': {'map': '/Game/Levels/L_Ardent', 'shots': [
        two('d1_field', 90, (15000, -6000, 3978), (15600, -5500, 4000), (30000, 6000, 4933)),
        two('d2_town', 80, (-33500, -3200, 3991), (-33000, -2850, 3960), (-29000, 0, 3700)),
    ]},
    'Aithra': {'map': '/Game/Levels/L_Aithra', 'bind': STORM, 'shots': [
        two('i1_town', 85, (-33500, -3200, 3602), (-33000, -2850, 3600), (-29000, 0, 3700)),
        two('i2_colonnade', 90, (15000, -6000, 4201), (15600, -5500, 4220), (30000, 6000, 5841)),
        behind('hi_rain', 80, SQUARE, 37, back=700, side=-120, height=100, pitch=5, push=420,
               cast=[walk(SQUARE, 37, 80)]),
    ]},
    'Fallow': {'map': '/Game/Levels/L_Fallow', 'shots': [
        two('f1_air', 90, (-68000, 0, 22000), (-61000, 0, 20200), (20000, 0, 2000), 21),
        behind('hf_avenue', 90, AVENUE, 3, back=700, side=-130, height=95, pitch=6, push=450, lift=35,
               cast=[walk(AVENUE, 3, 90, rise=66.0)]),
        two('f3_station', 80, (11000, 10000, 4711), (11500, 10400, 4650), (19000, 16200, 2850)),
        two('f4_lido', 75, (-8000, -18000, 3579), (-7600, -18300, 3500), (-3000, -22000, 3035)),
        two('f5_close', 80, (31000, -2000, 4600), (31600, -1800, 4560), (38000, 0, 5987)),
    ]},
    'Eschatia': {'map': '/Game/Levels/L_Eschatia', 'bind': PALE, 'shots': [
        two('z1_rings', 90, (25000, 6000, 10000), (24600, 6000, 10000), (-30000, 0, 42000), 18),
        two('z3_terraces', 100, (-70000, 0, 24000), (-62000, 0, 22000), (20000, 0, 6000), 21),
        two('z3_after', 100, (-70000, 0, 24000), (-62000, 0, 22000), (20000, 0, 6000), 21, bind=LEAF),
        behind('hz_walk', 90, WATCH, 0, back=650, side=-150, height=110, pitch=3, push=450, focal=28,
               cast=[walk(WATCH, 0, 90)]),
        behind('hz_rings', 90, RIM, 180, back=900, side=120, height=115, pitch=11.0, push=120, focal=18,
               cast=[physis(RIM, 180)]),
    ]},
    'Mneme': {'map': '/Game/Levels/L_Mneme', 'bind': ICE, 'shots': [
        two('q2_keel', 80, (30000, -4000, 4443), (30500, -3600, 4480), (38800, 1400, 7203)),
        two('q3_ring', 100, (62000, 26000, 20000), (57000, 24000, 18500), (10000, 0, 2000), 21, ev=.8),
        two('q4_spires', 75, (-8000, -20000, 3232), (-7700, -20500, 3200), (-4000, -26200, 2800)),
        behind('hq_keel', 90, KEEL, 0, back=620, side=-90, height=90, pitch=5, push=300,
               cast=[walk(KEEL, 0, 90, rate=.8)]),
        two('hq_heart', 90, (44620, -160, 5290), (44760, -140, 5302), (47400, 0, 5560), 24,
            cast=[physis(DECK, 0)]),
    ]},
}
