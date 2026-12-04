"""The finale's scenes, level by level (read by finale_ue.py in Unreal and by cut.py outside it). Pure Python; the
same shot format as Tools/trailer/shots.py (its helpers are used here), plus `person()` for any of the game's people.

Positions are Unreal centimetres; a shot is 30 fps frames."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'trailer'))
from shots import aim, rel, two, behind, WALK  # noqa: E402,F401

GROVE = {'Calder', 'Corin', 'Edda', 'Maren', 'Marr', 'Voss'}   # their MetaHumans use the CommonGrove skeletons
ANIM = '/Game/Finale/Anims/%s/A_Finale_%s'
FIGURES = '/Game/Figures/'


def family(who):
    return 'Grove' if who in GROVE else 'Common'


def person(who, at, facing, move='Idle', face='Smile', offset=0.0, rate=1.0, face_offset=None, path=None, **more):
    """One of the game's MetaHuman people (or Physis) at `at` facing `facing` (degrees), playing a finale move
    (Idle, TalkA, TalkB, Laugh, Wave, Clap, Point, LookUp, Sway, SitBench, SitBenchTalk, SitGround, Walk) from
    `offset` seconds into it, and a face clip (Smile, Beam, Laugh, Talk; None for none)."""
    fam = family(who)
    if move == 'Walk' and fam == 'Common':
        body = '/Game/Characters/Physis/Animations/Physis_MF_Unarmed_Walk_Fwd'
    else:
        body = ANIM % (fam, move)
    member = {'kind': 'physis'} if who == 'Physis' else {'kind': 'person', 'bp': '/Game/Conclave/People/%s/BP_%s' % (who, who), 'name': who}
    if path:
        member['path'] = path
    else:
        member['at'], member['facing'] = at, facing
    member['clips'] = [(body, 0, None, rate, offset)]
    if face:
        member['face'] = [(ANIM % (fam, 'Face' + face), 0, None, 1.0, offset if face_offset is None else face_offset)]
    member.update(more)
    return member


def flat(origin, facing, fwd=0.0, right=0.0):
    """rel() on the ground plan: the height is left None (set on the ground when the scene is built)."""
    p = rel((origin[0], origin[1], 0.0), facing, fwd, right)
    return (p[0], p[1], None)


def walking(who, start, facing, frames, speed=WALK, rate=1.0, face='Smile', offset=0.0):
    """Walking a straight line: the clip plays on the spot, so the travel is keyed at its own stride."""
    end = flat(start, facing, fwd=speed * rate * frames / 30.0)
    return person(who, None, None, 'Walk', face, offset, rate, path=[(0, start, facing), (1, end, facing)])


def figure(name, at, facing, move='Idle', offset=0.0, rate=1.0, **more):
    """One of the rigged First Ones or robots (/Game/Figures: Aeon, Serene0-2, Vigil, Mechanoid, Robot, Tally,
    Thessaly, Cassian, Caedra) with its own Idle or Walk."""
    prefix = {'Aeon': 'AP', 'Serene0': 'AP', 'Serene1': 'AP', 'Serene2': 'AP', 'Vigil': 'AP', 'Mechanoid': 'CP', 'Robot': 'CP',
              'Tally': 'DP', 'Thessaly': 'GP', 'Cassian': 'TP', 'Caedra': 'YP'}[name]
    member = {'kind': 'skel', 'name': name, 'mesh': FIGURES + 'SK_%s_%s' % (prefix, name), 'at': at, 'facing': facing,
              'clip': FIGURES + 'A_%s_%s_%s' % (prefix, name, move), 'rate': rate, 'offset': offset}
    member.update(more)
    return member


def ring(centre, facing, members, radius=0.0, spread=0.0):
    """Places members [(who-or-figure maker, offset_right_cm, offset_back_cm, turn_deg, kwargs)] around a centre: each
    stands `right` cm to the group's right and `back` cm behind its front, facing the group's facing plus `turn`."""
    out = []
    for make, right, back, turn, more in members:
        at = rel(centre, facing, fwd=-back, right=right)
        out.append(make(at[:2] + (None,), facing + turn, **more))
    return out


def P(who):
    """A person maker for ring()."""
    return lambda at, facing, **more: person(who, at, facing, **more)


def F(name):
    """A figure maker for ring()."""
    return lambda at, facing, **more: figure(name, at, facing, **more)


def bars(n):
    """Frames for n bars of the song (138 beats a minute, 4 a bar, 30 fps), with 12 to spare for the cut."""
    return int(math.ceil(n * 4 * 60.0 / 138.0 * 30.0)) + 12


# ---------------------------------------------------------------- the scenes
# The Still Glade in the Center, where she woke alone: everyone is there now (the last scene).
GLADE = (-68700.0, -250.0, 1181.0)
GLADE_CAST = ring(GLADE, 0.0, [
    (P('Physis'), 0, 0, 0, {'move': 'Wave', 'face': 'Beam', 'offset': 0.6}),
    (P('Kairos'), -125, 55, 18, {'move': 'Wave', 'face': 'Smile', 'offset': 3.0}),
    (P('Marr'), 130, 45, -12, {'move': 'Clap', 'face': 'Beam', 'offset': 0.2}),
    (P('Edda'), -265, 150, 22, {'move': 'Laugh', 'face': 'Laugh', 'offset': 0.0}),
    (P('Corin'), -170, 215, 8, {'move': 'TalkA', 'face': 'Talk', 'offset': 2.0}),
    (P('Maren'), 225, 165, -20, {'move': 'Clap', 'face': 'Beam', 'offset': 1.1}),
    (P('Calder'), 335, 120, -32, {'move': 'TalkB', 'face': 'Talk', 'offset': 0.0}),
    (P('Rhea'), -385, 95, 30, {'move': 'Sway', 'face': 'Smile', 'offset': 0.0}),
    (P('Wen'), 60, 225, 0, {'move': 'Clap', 'face': 'Smile', 'offset': 2.3}),
    (P('Voss'), -45, 285, 6, {'move': 'Laugh', 'face': 'Laugh', 'offset': 6.4}),
    (P('Petra'), 430, 235, -26, {'move': 'Wave', 'face': 'Beam', 'offset': 4.1}),
    (F('Aeon'), -540, 265, 35, {}),
    (F('Serene1'), 545, 300, -40, {'offset': 1.3}),
    (F('Vigil'), -170, 390, 10, {'offset': .7}),
    (F('Cassian'), 255, 375, -12, {'offset': 2.2}),
    (F('Caedra'), -430, 390, 25, {'offset': 3.1}),
    (F('Tally'), 640, 120, -50, {}),
])
# Hesper at dusk, the market's field among the columns: a festival (the first scene, on the first chorus). The sun is
# low toward -Y, so they face -Y and the camera stands on the sun's side.
FEAST = (-8600.0, -200.0, 3088.0)
FEAST_CAST = ring(FEAST, -90.0, [
    (P('Physis'), 0, 0, 0, {'move': 'Sway', 'face': 'Beam', 'offset': 0.0}),
    (P('Sefa'), -150, 70, 25, {'move': 'Clap', 'face': 'Beam', 'offset': .4}),
    (P('Teodor'), 165, 60, -30, {'move': 'Sway', 'face': 'Laugh', 'offset': 3.1}),
    (P('Tamsin'), -300, 210, 40, {'move': 'Laugh', 'face': 'Laugh', 'offset': .2}),
    (P('Petra'), 310, 200, -45, {'move': 'Clap', 'face': 'Smile', 'offset': 1.6}),
    (P('Dov'), -90, 300, 15, {'move': 'Sway', 'face': 'Smile', 'offset': 6.0}),
    (P('Orsolya'), 120, 330, -20, {'move': 'Clap', 'face': 'Beam', 'offset': 2.9}),
    (F('Serene0'), -470, 330, 55, {'offset': .3}),
    (F('Serene2'), 480, 360, -60, {'offset': 1.9}),
    (F('Aeon'), 30, 470, 0, {'offset': 2.4}),
])
# Morrow's street at dawn, by Edda's: Edda, Corin and Maren laughing with Physis. The level's own Edda, Corin and
# Maren are hidden for the shot (the cast plays them).
STREET = (-28000.0, -1450.0, 2181.0)
STREET_CAST = ring(STREET, -90.0, [
    (P('Physis'), -60, 0, 25, {'move': 'Laugh', 'face': 'Laugh', 'offset': 0.0}),
    (P('Edda'), 80, 40, -35, {'move': 'Laugh', 'face': 'Laugh', 'offset': .25}),
    (P('Corin'), -150, 150, 55, {'move': 'TalkA', 'face': 'Talk', 'offset': 4.0}),
    (P('Maren'), 120, 180, -65, {'move': 'Clap', 'face': 'Beam', 'offset': 1.4}),
])
HIDE_MORROW = [{'label': 'Scene Person Edda*', 'show': False}, {'label': 'Scene Person Corin*', 'show': False},
               {'label': 'Scene Person Maren*', 'show': False}]
# Halcyon's town in the morning, on the road among the meadows: a welcome, everyone waving at whoever comes (the sun is
# toward +X, so they face +X).
ROAD_H = (-28600.0, 500.0, 2145.0)
ROAD_H_CAST = ring(ROAD_H, 0.0, [
    (P('Marr'), 0, 0, 0, {'move': 'Wave', 'face': 'Beam', 'offset': 0.1}),
    (P('Physis'), -140, 40, 8, {'move': 'Wave', 'face': 'Beam', 'offset': 1.3}),
    (P('Kairos'), 150, 70, -10, {'move': 'Wave', 'face': 'Smile', 'offset': 2.2}),
    (P('Petra'), -290, 140, 18, {'move': 'Clap', 'face': 'Laugh', 'offset': .5}),
    (P('Wen'), 300, 150, -16, {'move': 'Wave', 'face': 'Smile', 'offset': 3.0}),
    (F('Cassian'), 30, 260, 0, {'offset': .8}),
    (F('Robot'), -430, 250, 25, {'offset': 1.5}),
])
HIDE_HALCYON = [{'label': 'Scene Person Kairos*', 'show': False}, {'label': 'Scene Person Petra*', 'show': False}]
# The Conclave's main road, from the Wellspring's arch toward the town: walking home together, seen from ahead.
STROLL, STROLL_RATE, STROLL_N = (-73550.0, 0.0, None), .85, bars(8)
STROLL_GO = WALK * STROLL_RATE * STROLL_N / 30.0          # cm the group covers in the shot
STROLL_CAST = [walking(who, flat(STROLL, 0.0, fwd=fwd, right=right), 0.0, STROLL_N, rate=STROLL_RATE, face=face, offset=off)
               for who, fwd, right, face, off in (('Physis', 0, 0, 'Talk', 0.0), ('Rhea', -20, -110, 'Laugh', .5), ('Wen', 10, 115, 'Smile', .2),
                                                 ('Marek', -170, -60, 'Smile', .8), ('Ama', -160, 70, 'Talk', .35))]
STROLL_CAST.append(dict(figure('Thessaly', flat(STROLL, 0.0, fwd=-150, right=190), 0.0, 'Walk'),
                        path=[(0, flat(STROLL, 0.0, fwd=-150, right=190), 0.0), (1, flat(STROLL, 0.0, fwd=STROLL_GO - 150, right=190), 0.0)]))
# Threshold's quiet table, no longer quiet: everyone seated round it, talking and laughing. The ten chairs are part of
# the table's mesh, every 36 degrees from +X, their seats about 490 cm from its middle; the First Ones stand behind
# the far chairs. The level's own people at the table (and its Stilled sitters and court guards) are hidden.
TABLE = (43200.0, 0.0, 5156.0)
def chair(k, r=492.0):
    a = math.radians(36.0 * k)
    x, y = TABLE[0] + r * math.cos(a), TABLE[1] + r * math.sin(a)
    return (x, y, None), math.degrees(math.atan2(TABLE[1] - y, TABLE[0] - x))
def seated(who, k, move='SitBench', face='Smile', offset=0.0):
    at, facing = chair(k)
    return person(who, at, facing, move, face, offset)
def standing(name, k, offset=0.0):
    at, facing = chair(k, 640.0)
    return figure(name, at, facing, offset=offset)
TABLE_CAST = [
    seated('Physis', 5, 'SitBenchTalk', 'Talk', 2.0),
    seated('Marr', 6, 'SitBench', 'Laugh', .3),
    seated('Maren', 4, 'SitBenchTalk', 'Smile', 6.0),
    seated('Kairos', 0, 'SitBenchTalk', 'Laugh', 9.0),
    seated('Edda', 3, 'SitBench', 'Beam', 1.0),
    seated('Calder', 8, 'SitBenchTalk', 'Talk', 12.0),
    seated('Corin', 7, 'SitBench', 'Smile', 4.0),
    seated('Voss', 2, 'SitBench', 'Laugh', 5.5),
    seated('Rhea', 9, 'SitBenchTalk', 'Beam', 15.0),
    standing('Aeon', 1, .4), standing('Cassian', 0, 1.1), standing('Caedra', 9.5, 2.0),
]
HIDE_TABLE = [{'label': 'Scene Person *Table', 'show': False}, {'label': 'Scene Person *Done', 'show': False},
              {'label': 'Scene Person *Back', 'show': False}, {'label': 'BP_Maren*', 'show': False}, {'label': 'BP_Marr*', 'show': False},
              {'label': 'BP_Kairos*', 'show': False}, {'label': 'Scene Sat With *', 'show': False}, {'label': 'Scene Enemy *', 'show': False}]
# Ardent's town street at noon: Calder and the town celebrating (the houses and the water tower behind, to +Y).
TOWN_A = (-31000.0, -1450.0, 3200.0)
TOWN_A_CAST = ring(TOWN_A, -90.0, [
    (P('Calder'), 0, 0, 0, {'move': 'Clap', 'face': 'Beam', 'offset': .2}),
    (P('Physis'), -150, 30, 20, {'move': 'Laugh', 'face': 'Laugh', 'offset': 0.0}),
    (P('Marr'), 150, 50, -25, {'move': 'Clap', 'face': 'Laugh', 'offset': 1.1}),
    (P('Petra'), -300, 150, 30, {'move': 'Wave', 'face': 'Beam', 'offset': .8}),
    (P('Teodor'), 290, 170, -35, {'move': 'TalkA', 'face': 'Talk', 'offset': 3.0}),
    (P('Listener'), 40, 230, 5, {'move': 'Sway', 'face': 'Smile', 'offset': 2.0}),
    (F('Tally'), -470, 300, 45, {}),
])
HIDE_ARDENT = [{'label': 'Scene Person Calder*', 'show': False}, {'label': 'Scene Person Marr*', 'show': False},
               {'label': 'Scene Person Petra*', 'show': False}, {'label': 'Scene Person Tally*', 'show': False}]
# Fallow's lido in spring, under the blossoming trees: sitting together on the warm stones (the camera on +Y, the
# hill and the blossom behind them).
LIDO = (-5200.0, -19900.0, 3000.0)
def facing_centre(x, y, c=LIDO):
    return math.degrees(math.atan2(c[1] - y, c[0] - x))
LIDO_CAST = [person(who, (LIDO[0] + dx, LIDO[1] + dy, None), facing_centre(LIDO[0] + dx, LIDO[1] + dy) + turn, move, face, off)
             for who, dx, dy, turn, move, face, off in (
                 ('Physis', 0, -135, 0, 'SitGround', 'Laugh', 0.0), ('Maren', -150, -85, 10, 'SitGround', 'Beam', 3.0),
                 ('Corin', 150, -75, -10, 'SitGround', 'Talk', 6.0), ('Edda', -165, 70, 5, 'SitGround', 'Laugh', 1.5),
                 ('Kairos', 90, -265, 0, 'TalkB', 'Talk', 4.0))]
LIDO_CAST.append(figure('Serene1', (LIDO[0] - 270, LIDO[1] - 230, None), facing_centre(LIDO[0] - 270, LIDO[1] - 230), offset=1.0))
# Asteria at night, on the open rock before the galleries: looking at the stars together (the song's quiet bridge).
# A warm lantern on the ground gives their faces light; the sky and the light beams are behind them.
STARS = (17140.0, -4520.0, 5366.0)
STARS_CAST = ring(STARS, -90.0, [
    (P('Physis'), 0, 40, 0, {'move': 'Point', 'face': 'Beam', 'offset': 0.0}),
    (P('Kairos'), -140, 90, 10, {'move': 'LookUp', 'face': 'Smile', 'offset': 1.0}),
    (P('Marr'), 150, -90, -15, {'move': 'SitGroundUp', 'face': 'Smile', 'offset': 2.0}),
    (P('Edda'), -230, -60, 20, {'move': 'SitGroundUp', 'face': 'Beam', 'offset': 5.0}),
    (P('Wen'), 30, -150, 0, {'move': 'SitGroundUp', 'face': 'Smile', 'offset': 8.0}),
    (P('Sefa'), 280, 40, -20, {'move': 'LookUp', 'face': 'Beam', 'offset': 4.0}),
    (F('Vigil'), 330, 190, -25, {'offset': .6}),
]) + [{'kind': 'light', 'at': (STARS[0], STARS[1] - 120, STARS[2] + 45), 'candelas': 45.0, 'radius': 900.0, 'size': 25.0, 'colour': (1.0, .72, .45)}]
# Eschatia's rim under the rings, mended (its director's OpenAt -1000, the motes about the camera): looking at the
# rings together; Physis turns back to laugh with Ama.
RIM_E = (20500.0, 0.0, 8599.0)
RIM_E_CAST = ring(RIM_E, 180.0, [
    (P('Kairos'), 0, 0, 0, {'move': 'Point', 'face': 'Beam', 'offset': 0.4}),
    (P('Physis'), -170, 90, -45, {'move': 'TalkA', 'face': 'Laugh', 'offset': 3.0}),
    (P('Ama'), -250, 210, -120, {'move': 'Laugh', 'face': 'Laugh', 'offset': 1.0}),
    (P('Rhea'), 160, 60, 5, {'move': 'LookUp', 'face': 'Smile', 'offset': 2.0}),
    (P('Teodor'), 320, 150, -8, {'move': 'LookUp', 'face': 'Beam', 'offset': 6.0}),
    (F('Vigil'), 80, -110, 0, {'offset': .5}),
    (F('Serene2'), -420, 20, 10, {'offset': 1.4}),
])
LEAF_E = [{'cls': 'BP_EschatiaDirector_C', 'set': {'OpenAt': -1000.0}}, {'tag': 'EschatiaMotes', 'follow': True, 'show': True}]
# Lower Aithra's square after the storm (its director's OpenAt -1000: mended; the rain hidden): out in the open
# again, looking up at the sky, laughing.
SQUARE_A = (-32300.0, -2350.0, 3200.0)
SQUARE_A_CAST = ring(SQUARE_A, -90.0, [
    (P('Physis'), 0, 0, 0, {'move': 'LookUp', 'face': 'Beam', 'offset': 0.0}),
    (P('Sefa'), -160, 60, 30, {'move': 'Laugh', 'face': 'Laugh', 'offset': .5}),
    (P('Dov'), 170, 40, -25, {'move': 'Clap', 'face': 'Beam', 'offset': 1.0}),
    (P('Petra'), -310, 170, 20, {'move': 'LookUp', 'face': 'Smile', 'offset': 4.0}),
    (P('Orsolya'), 300, 180, -40, {'move': 'TalkB', 'face': 'Talk', 'offset': 2.5}),
    (F('Serene1'), 60, 280, 0, {'offset': .9}),
])
CLEAR_A = [{'cls': 'BP_AithraDirector_C', 'set': {'OpenAt': -1000.0}}, {'tag': 'AithraRain', 'show': False}]
SIDE_N = bars(7)
SIDE_GO = WALK * STROLL_RATE * SIDE_N / 30.0
SIDE_CAST = [walking(who, flat(STROLL, 0.0, fwd=fwd, right=right), 0.0, SIDE_N, rate=STROLL_RATE, face=face, offset=off)
             for who, fwd, right, face, off in (('Physis', 0, 0, 'Laugh', 0.0), ('Rhea', -20, -110, 'Talk', .5), ('Wen', 10, 115, 'Beam', .2),
                                               ('Marek', -170, -60, 'Laugh', .8), ('Ama', -160, 70, 'Smile', .35))]
HIDE_CENTER = [{'label': 'Cine Physis', 'show': False}, {'label': 'Lamp 0', 'show': False}]   # the lamp post stood in the crane's way

LEVELS = {
    'Hesper': {'map': '/Game/Levels/L_Hesper', 'shots': [
        two('feast', bars(8), (FEAST[0] - 420, FEAST[1] - 600, FEAST[2] + 185), (FEAST[0] + 360, FEAST[1] - 630, FEAST[2] + 190), (FEAST[0], FEAST[1] + 150, FEAST[2] + 115), 28,
            cast=FEAST_CAST),
        two('feast_close', bars(4), (FEAST[0] - 130, FEAST[1] - 340, FEAST[2] + 158), (FEAST[0] + 70, FEAST[1] - 330, FEAST[2] + 160), (FEAST[0], FEAST[1] + 40, FEAST[2] + 140), 45,
            focus=340, aperture=2.8, cast=FEAST_CAST),
    ]},
    'Morrow': {'map': '/Game/Levels/L_Morrow', 'bind': HIDE_MORROW, 'shots': [
        two('street', bars(4), (STREET[0] + 40, STREET[1] - 640, STREET[2] + 160), (STREET[0] + 220, STREET[1] - 615, STREET[2] + 164), (STREET[0] - 20, STREET[1] + 40, STREET[2] + 140), 40,
            focus=650, aperture=4.0, cast=STREET_CAST),
    ]},
    'Halcyon': {'map': '/Game/Levels/L_Halcyon', 'bind': HIDE_HALCYON, 'shots': [
        two('welcome', bars(6), (ROAD_H[0] + 760, ROAD_H[1] - 60, ROAD_H[2] + 170), (ROAD_H[0] + 600, ROAD_H[1] - 20, ROAD_H[2] + 165), (ROAD_H[0], ROAD_H[1], ROAD_H[2] + 135), 32,
            cast=ROAD_H_CAST),
        two('welcome_close', bars(4), (ROAD_H[0] + 330, ROAD_H[1] - 120, ROAD_H[2] + 160), (ROAD_H[0] + 300, ROAD_H[1] - 60, ROAD_H[2] + 160), (ROAD_H[0], ROAD_H[1] - 70, ROAD_H[2] + 150), 45,
            focus=330, aperture=2.8, cast=ROAD_H_CAST),
    ]},
    'Conclave': {'map': '/Game/Levels/L_Conclave', 'shots': [
        two('stroll', STROLL_N, (STROLL[0] + 720, STROLL[1] + 230, 668.0 + 160), (STROLL[0] + STROLL_GO + 650, STROLL[1] + 260, 648.0 + 160),
            (STROLL[0] + 40, STROLL[1], 668.0 + 130), 30, look2=(STROLL[0] + STROLL_GO + 40, STROLL[1], 648.0 + 130), cast=STROLL_CAST),
        two('stroll_side', SIDE_N, (STROLL[0] + 60, STROLL[1] + 520, 668.0 + 150), (STROLL[0] + SIDE_GO + 60, STROLL[1] + 520, 650.0 + 150),
            (STROLL[0] - 20, STROLL[1], 668.0 + 125), 35, look2=(STROLL[0] + SIDE_GO - 20, STROLL[1], 650.0 + 125), cast=SIDE_CAST),
    ]},
    'Threshold': {'map': '/Game/Levels/L_Threshold', 'bind': HIDE_TABLE, 'shots': [
        # Wide, from behind her chair (180 degrees) across the table; then close on the far side, Kairos's chair.
        two('table_wide', bars(4), (TABLE[0] - 930, TABLE[1] - 330, TABLE[2] + 240), (TABLE[0] - 900, TABLE[1] - 200, TABLE[2] + 235), (TABLE[0] + 200, TABLE[1] + 20, TABLE[2] + 90), 24,
            cast=TABLE_CAST),
        two('table_close', bars(4), (TABLE[0] - 200, TABLE[1] + 90, TABLE[2] + 158), (TABLE[0] - 180, TABLE[1] + 40, TABLE[2] + 158), (TABLE[0] + 480, TABLE[1] - 60, TABLE[2] + 128), 50,
            focus=690, aperture=2.8, cast=TABLE_CAST),
    ]},
    'Ardent': {'map': '/Game/Levels/L_Ardent', 'bind': HIDE_ARDENT, 'shots': [
        two('town', bars(5), (TOWN_A[0] + 90, TOWN_A[1] - 880, TOWN_A[2] + 168), (TOWN_A[0] + 40, TOWN_A[1] - 700, TOWN_A[2] + 165), (TOWN_A[0], TOWN_A[1] + 60, TOWN_A[2] + 130), 32,
            cast=TOWN_A_CAST),
    ]},
    'Fallow': {'map': '/Game/Levels/L_Fallow', 'shots': [
        two('lido', bars(8), (LIDO[0] + 260, LIDO[1] + 610, LIDO[2] + 118), (LIDO[0] - 160, LIDO[1] + 590, LIDO[2] + 122), (LIDO[0], LIDO[1] - 70, LIDO[2] + 80), 30,
            cast=LIDO_CAST),
        two('lido_close', bars(6), (LIDO[0] + 150, LIDO[1] + 180, LIDO[2] + 100), (LIDO[0] + 110, LIDO[1] + 190, LIDO[2] + 102), (LIDO[0] - 70, LIDO[1] - 110, LIDO[2] + 78), 40,
            focus=330, aperture=2.8, cast=LIDO_CAST),
    ]},
    'Asteria': {'map': '/Game/Levels/L_Asteria', 'shots': [
        two('stars', bars(8), (STARS[0] + 60, STARS[1] - 760, STARS[2] + 135), (STARS[0] + 30, STARS[1] - 600, STARS[2] + 140), (STARS[0], STARS[1] - 40, STARS[2] + 190), 24,
            ev=1.0, cast=STARS_CAST),
    ]},
    'Eschatia': {'map': '/Game/Levels/L_Eschatia', 'bind': LEAF_E, 'shots': [
        two('rings', bars(7), (RIM_E[0] + 650, RIM_E[1] - 380, RIM_E[2] + 160), (RIM_E[0] + 500, RIM_E[1] - 330, RIM_E[2] + 182), (RIM_E[0] - 2350, RIM_E[1] - 270, RIM_E[2] + 640), 20,
            ease=True, cast=RIM_E_CAST),
    ]},
    'Aithra': {'map': '/Game/Levels/L_Aithra', 'bind': CLEAR_A, 'shots': [
        two('square', bars(5), (SQUARE_A[0] - 120, SQUARE_A[1] - 780, SQUARE_A[2] + 150), (SQUARE_A[0] + 120, SQUARE_A[1] - 760, SQUARE_A[2] + 150), (SQUARE_A[0], SQUARE_A[1] + 60, SQUARE_A[2] + 150), 30,
            cast=SQUARE_A_CAST),
    ]},
    'Center': {'map': '/Game/Levels/L_CenterOfTheUniverse', 'bind': HIDE_CENTER, 'shots': [
        # The last scene: close in front of them, then up and back over the glade as the song ends.
        two('fin_all', int(math.ceil((249.36 - 230.457) * 30)) + 12, (GLADE[0] + 650, GLADE[1], 1335.0), (GLADE[0] + 2150, GLADE[1] - 150, 2450.0), (GLADE[0], GLADE[1], 1300.0), 24,
            look2=(GLADE[0] - 200, GLADE[1], 1250.0), ease=True, cast=GLADE_CAST),
        # Closer, among them: Physis and the people round her (the final chorus).
        two('fin_close', bars(8), (GLADE[0] + 330, GLADE[1] + 120, 1340.0), (GLADE[0] + 300, GLADE[1] + 40, 1338.0), (GLADE[0], GLADE[1] - 20, 1325.0), 40,
            focus=320, aperture=2.8, cast=GLADE_CAST),
        # Round them from their right to their front, slowly.
        {'name': 'fin_side', 'frames': bars(8), 'focal': 30, 'ease': True,
         'keys': [(0, (GLADE[0] + 80, GLADE[1] - 820, 1345.0), (GLADE[0] - 120, GLADE[1], 1290.0)),
                  (.5, (GLADE[0] + 560, GLADE[1] - 640, 1360.0), (GLADE[0] - 120, GLADE[1], 1290.0)),
                  (1, (GLADE[0] + 820, GLADE[1] - 240, 1375.0), (GLADE[0] - 120, GLADE[1], 1290.0))],
         'cast': GLADE_CAST},
    ]},

    # A short render of the close shot, to check hair and faces in a real render (not in the film).
    'CenterProbe': {'map': '/Game/Levels/L_CenterOfTheUniverse', 'bind': HIDE_CENTER, 'shots': [
        two('probe_close', 12, (GLADE[0] + 330, GLADE[1] + 120, 1340.0), (GLADE[0] + 328, GLADE[1] + 114, 1340.0), (GLADE[0], GLADE[1] - 20, 1325.0), 40,
            focus=320, aperture=2.8, cast=GLADE_CAST),
    ]},
    # A look at the moves (template map, not in the film).
    'Test': {'map': '/Engine/Maps/Templates/Template_Default', 'shots': [
        two('t_moves', 150, (520.0, -60.0, 150.0), (520.0, 60.0, 150.0), (0.0, 0.0, 110.0), 35,
            cast=[person('Physis', (0.0, -150.0, 0.0), 0.0, 'Wave'),
                  person('Marr', (0.0, 0.0, 0.0), 0.0, 'Clap', 'Laugh'),
                  person('Kairos', (0.0, 150.0, 0.0), 0.0, 'SitBench', 'Beam')]),
    ]},
}
