"""Music and ambience for Mneme, the Moon of the Eleven (level 15, the last).

Run with the Kokoro venv's packages from the project folder (numpy and soundfile: nothing here speaks):
  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_mneme_audio.py [music] [after] [amb] [NAME ...]
--out DIR writes elsewhere; --excerpt SECONDS [--from-bar N] writes only that much (needs --out).

Two scores for Tools/music/muse.py rendered by MuseScore 4 with Muse Sounds (Halcyon's Band, bed and line, and its
finishing: hall, loop fold, level ride, soft knee, the common loudness). Both loop without a seam.

S_Music_Mneme (the level until the Heart; the director fades it out for good when she has sat with them): the game's
main theme in D minor at 50, spare and cold. One clarinet has the theme alone over a bare fifth. Then the two peoples'
own tunes are heard together for the first time, and they fit: Halcyon's litany (the Just's dead, counted) on a horn
and Hesper's chant (the Vigil's) on a cor anglais, both in D. The theme climbs the Keel in the strings, never above
mezzo-forte. Last, an oboe begins the theme and stops after two bars, a flute begins it again and stops: every phrase is left
open over a held D, so that wherever the director's fade falls it ends in the middle of nothing. No cadence anywhere.

S_Music_MnemeAfter (the epilogue, from the memorial on): the main theme come home, in its own D major at 66. A flute
has it over the harp; the strings take it, warm; the second strain on the oboe; the theme whole, with the litany and
the chant under it, turned to major, one people in each hand; and a close for Cassian on the cor anglais that stops on
the fifth, since he has not finished.

The beds and sounds are synthesised with the Conclave's loop-safe helpers:
S_Bed_MnemeIce    the moon before: no air, so no wind. What reaches her comes through the ice: ticks and long cracks
                  far off, a floor of almost nothing. Always, until the years pass.
S_Bed_MnemeStay   the Stay's hum: the Cipher's drum (a low mains note and its buzz) and the Pale's cold fifth in one
                  sound, swelling once a turn. Tag MnemeHush: it stops when the Stay is undone.
S_Bed_MnemeAfter  years later: wind in grass, birds, insects. Tag MnemeAfterSound.
S_Bed_MnemeEdge   the Edge: a wordless tone, like voices with no words and no breath. Tag MnemeEdgeSound.
S_WeightHold      The Weight, while she holds it (loops): two low notes a semitone apart, close enough to beat, and a
                  pressure above them. Not pleasant and not triumphant. Nothing plays when it completes.
"""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / 'music')]
import build_physis_conclave_audio as conclave  # noqa: E402
import build_physis_fallow_audio as fallow  # noqa: E402
import build_physis_halcyon_audio as ha  # noqa: E402
import build_physis_hesper_audio as hesper  # noqa: E402
import build_physis_eschatia_audio as eschatia  # noqa: E402
import muse  # noqa: E402
from build_physis_center_audio import band, t_  # noqa: E402
from build_physis_conclave_audio import MUSIC_LUFS, blend, drift, fold, hall, noise_bed, put, ride, ring, whole, wobble, write  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / 'Art/Audio/Mneme'
WORK = ROOT / 'Saved/Music'
RATE = 44100
HALL = .6
KNEE = 2.0

# The main theme (Tools/build_physis_score.py THEME_A, THEME_B), D major, eight bars each.
THEME_A = (((0, 69, 1.5), (1.5, 74, .5), (2, 76, 1), (3, 78, 1)), ((0, 79, 2), (2, 78, 1), (3, 76, 1)),
           ((0, 74, 1.5), (1.5, 76, .5), (2, 78, 1), (3, 81, 1)), ((0, 79, 3.5),),
           ((0, 83, 1.5), (1.5, 81, .5), (2, 79, 1), (3, 78, 1)), ((0, 76, 2), (2, 74, 1), (3, 76, 1)),
           ((0, 78, 1.5), (1.5, 79, .5), (2, 76, 1), (3, 73, 1)), ((0, 74, 4),))
_old = {'__file__': str(ROOT / 'Tools/build_physis_score.py'), '__name__': 'score'}
try:
    exec(compile((ROOT / 'Tools/build_physis_score.py').read_text().rsplit('\nmain()', 1)[0], 'build_physis_score.py', 'exec'), _old)
    THEME_A, THEME_B = _old['THEME_A'], _old['THEME_B']
except Exception:                      # the SoundFont player it imports may be missing: the theme above is the same
    THEME_B = THEME_A
MINOR = {78: 77, 66: 65, 73: 72, 61: 60, 83: 82, 71: 70}       # D major to D Aeolian: F, C and B flattened


def minor(theme):
    return tuple(tuple((beat, MINOR.get(key, key), beats) for beat, key, beats in row) for row in theme)


def major(theme):
    """D Aeolian to D major: F, C and B flat raised."""
    up = {65: 66, 77: 78, 53: 54, 60: 61, 72: 73, 84: 85, 58: 59, 70: 71, 82: 83}
    return tuple(tuple((beat, up.get(key, key), beats) for beat, key, beats in row) for row in theme)


THEME_MINOR = minor(THEME_A)
LITANY = ha.LITANY[:8]                              # the Just's, D minor already
CHANT = fallow.shift(hesper.CHANT, -7)              # the Vigil's, A Aeolian brought to D
ha.CHORD.update({'D5': (38, 45, (57, 62), (69, 74)), 'Bb': (34, 46, (53, 58), (62, 65)), 'Bm': (35, 47, (54, 59), (62, 66)),
                 'A7': (45, 52, (55, 61), (64, 69)), 'Dsus': (38, 45, (57, 62), (67, 69)), 'Gm': (43, 50, (58, 62), (67, 70))})
CHORD = ha.CHORD
COLD = ('Dm', 'Bbmaj7', 'C', 'Am', 'Dm', 'Bbmaj7', 'Gm', 'Am')
WARM = ('D', 'G', 'D', 'G', 'Em', 'A', 'A', 'D')
WARM_B = ('Bm', 'G', 'D', 'A', 'Bm', 'G', 'Em', 'A')
TEMPO, BARS = 50, 40
TEMPO_AFTER, BARS_AFTER = 66, 40
rng = np.random.default_rng(151)


def mneme_score():
    """Mneme (40 bars at 50 bpm, 3 min 12 s, loops).
    1  bars 0-7    The plain: a bare fifth, very quiet; the main theme in the minor on one clarinet; the glockenspiel
                   far up, three times.
    2  bars 8-15   The Compact: the litany on a horn and the chant on a cor anglais, together, over the harp.
    3  bars 16-27  The Keel: the minor theme in violins and violas over moving harmony, timpani under the last four
                   bars; four bars falling away with nothing on top.
    4  bars 28-39  The Heart: an oboe begins the theme and stops (bars 28-29), the held D alone, a flute begins it again
                   higher and stops (32-33), then only the fifth, and the glockenspiel once. Nothing closes."""
    score = muse.Score(tempo=TEMPO, title='Physis - Mneme')
    b = ha.Band(score)
    for i in range(8):
        ha.bed(b, i, 1, 'D5', 0, cellos=i % 2 == 0, basses=False)
    ha.line(b, 'Clarinet in B♭', 0, THEME_MINOR, 1)
    for bar, key in ((2, 93), (5, 89), (7, 86)):
        b('Glockenspiel', bar * 4 + 3, 0).note(bar * 4 + 3, 1, key)
    for i, name in enumerate(ha.LITANY_CHORDS[:8]):
        ha.bed(b, 8 + i, 1, name, 0, basses=i % 2 == 0)
    ha.line(b, 'Horn in F', 8, LITANY, 1, shift=-12)
    ha.line(b, 'English Horn', 8, CHANT, 1)
    ha.ripples(b, 12, ha.LITANY_CHORDS[4:8], 0)
    for i in range(12):
        bar = 16 + i
        ha.bed(b, bar, 1, COLD[i % 8], 2 if 20 <= bar < 24 else 1, tremolo=20 <= bar < 24)
    ha.line(b, 'Violins 1', 16, THEME_MINOR, 2)
    ha.line(b, 'Violas', 16, THEME_MINOR, 1, shift=-12)
    b('Timpani', 80, 1).note(80, 4, 38, tremolo=3)
    b('Timpani', 84, 1).note(84, 4, 38, tremolo=3)
    b('Timpani', 96, 0).note(96, 1, 38)
    for i in range(12):
        ha.bed(b, 28 + i, 1, 'D5', 0, cellos=i % 3 == 0, basses=i in (0, 6))
    ha.line(b, 'Oboe', 28, THEME_MINOR[:2], 1)
    ha.line(b, 'Flute', 32, fallow.shift(THEME_MINOR[:2], 5), 0)
    b('Glockenspiel', 37 * 4 + 2, 0).note(37 * 4 + 2, 2, 81)
    return score


def after_score():
    """Mneme, years later (40 bars at 66 bpm, 2 min 25 s, loops).
    1  bars 0-7    Grass: the harp spreads the theme's own chords; the flute has the theme.
    2  bars 8-15   The strings take it, warm: first violins, the violas an octave under, a horn holding the fifth.
    3  bars 16-23  The second strain on the oboe over the strings; the harp returns for its last four bars.
    4  bars 24-31  The theme whole in the violins; under it, in the major, the litany on the horn and the chant on the
                   cor anglais: one people in each hand. The one forte at bar 28.
    5  bars 32-39  The stones: the theme's first half on the cor anglais over a held chord, the glockenspiel answering;
                   it stops on the fifth (A) over D with no third. He has not finished."""
    score = muse.Score(tempo=TEMPO_AFTER, title='Physis - Mneme, years later')
    b = ha.Band(score)
    ha.ripples(b, 0, WARM, 1)
    for i, name in enumerate(WARM):
        ha.bed(b, i, 1, name, 0, basses=False, cellos=i % 2 == 0)
    ha.line(b, 'Flute', 0, THEME_A, 1)
    for i, name in enumerate(WARM):
        ha.bed(b, 8 + i, 1, name, 2)
    ha.line(b, 'Violins 1', 8, THEME_A, 2)
    ha.line(b, 'Violas', 8, THEME_A, 2, shift=-12)
    b('Horn in F', 32, 1).note(32, 16, 57)
    b('Horn in F', 48, 1).note(48, 16, 57)
    for i, name in enumerate(WARM_B):
        ha.bed(b, 16 + i, 1, name, 1)
    ha.line(b, 'Oboe', 16, THEME_B, 2)
    ha.ripples(b, 20, WARM_B[4:], 1, high=True)
    for i, name in enumerate(WARM):
        bar = 24 + i
        ha.bed(b, bar, 1, name, 3 if 28 <= bar < 30 else 2, tremolo=28 <= bar < 30)
    ha.line(b, 'Violins 1', 24, THEME_A, 3, shift=12)
    ha.line(b, 'Flute', 24, THEME_A, 2, shift=12)
    ha.line(b, 'Horn in F', 24, major(LITANY), 2, shift=-12)
    ha.line(b, 'English Horn', 24, major(CHANT), 2)
    b('Timpani', 108, 1).note(108, 4, 45, tremolo=3)
    b('Timpani', 112, 2).note(112, 1, 38, artic='accent')
    b('Suspended Cymbal', 108, 0).note(108, 4, 60, tremolo=3)
    b.swell('Suspended Cymbal', 108, 112, 'crescendo')
    for i, name in enumerate(('D', 'G', 'D', 'G', 'D5', 'D5', 'D5', 'D5')):
        ha.bed(b, 32 + i, 1, name, 0, basses=i % 4 == 0)
    ha.line(b, 'English Horn', 32, THEME_A[:3] + (((0, 81, 4),),), 1)
    ha.ripples(b, 36, ('D', 'G', 'D', 'D5'), 0, high=True)
    for k, key in enumerate((93, 90, 88, 86, 81)):
        b('Glockenspiel', 146 + k * 2.5, 0).note(146 + k * 2.5, 1, key)
    return score


MUSIC = {'S_Music_Mneme': (mneme_score, TEMPO, BARS, 'Mneme', 151), 'S_Music_MnemeAfter': (after_score, TEMPO_AFTER, BARS_AFTER, 'MnemeAfter', 152)}


def music(name, excerpt=None, from_bar=0, profile='MuseSounds'):
    import soundfile
    compose, tempo, bars, tag, seed = MUSIC[name]
    WORK.mkdir(parents=True, exist_ok=True)
    score = compose()
    assert score.bars() == bars, score.bars()
    if profile != 'MuseSounds':
        tag += '_basic'
    score.write(WORK / (tag + '.musicxml'))
    missing = muse.render(WORK / (tag + '.musicxml'), WORK / (tag + '_raw.wav'), profile=profile, keep_score=WORK / (tag + '.mscz'))
    print('%s: %d bars at %d bpm, profile %s; without a sound of the profile: %s' % (name, score.bars(), score.tempo, profile, missing), flush=True)
    audio, rate = soundfile.read(WORK / (tag + '_raw.wav'), dtype='float32')
    assert rate == RATE and audio.ndim == 2 and audio.shape[1] == 2, (rate, audio.shape)
    beat = 60 / tempo
    total = int((bars * 4 * beat + 8.0) * RATE)
    mix = np.zeros((total, 2))
    mix[:min(total, len(audio))] = audio[:total]
    mix = hall(mix, 4.5, .6 * HALL, seed, 8000)
    if excerpt:
        mix = mix[int(from_bar * 4 * beat * RATE):][:int(excerpt * RATE)]
        mix[-int(1.5 * RATE):] *= np.linspace(1, 0, int(1.5 * RATE))[:, None]
        mix = ride(mix / np.abs(mix).max())
    else:
        mix = fold(mix, bars * 4 * beat)
        pad = 12 * RATE
        mix = ride(np.concatenate((mix[-pad:], mix, mix[:pad])) / np.abs(mix).max())[pad:-pad]
    mix = mix / np.abs(mix).max()
    mix = np.tanh(mix * KNEE) / np.tanh(KNEE)
    write(name + ('_Excerpt' if excerpt else ''), mix, .9, MUSIC_LUFS)


# ---------------------------------------------------------------- beds (loops)

def crack(local):
    """A crack running through the ice far off: a low thump and a falling zip after it, heard through the ground."""
    seconds = local.uniform(1.2, 2.6)
    t = t_(seconds)
    thump = np.sin(2 * np.pi * local.uniform(38, 60) * t) * np.exp(-t / .18)
    f = local.uniform(900, 1600) * np.exp(-t / local.uniform(.25, .5)) + 90
    zip_ = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t / (seconds / 5)) * np.clip(t / .01, 0, 1)
    return thump + .35 * zip_


def bed_ice(seconds=64):
    """The moon before: no air. A floor of almost nothing (the ice's own low settling), single ticks as the frost
    takes the sun, and now and then a crack from far across the plain."""
    n = int(seconds * RATE)
    floor = noise_bed(n, 28, 90, 1511) * (.5 + .5 * (.5 + .5 * drift(n, 4, 1512)))[:, None]
    local = np.random.default_rng(1513)
    ticks = np.zeros((n, 2))
    at = .7
    while at < seconds:
        for k in range(int(local.integers(1, 3))):
            put(ticks, eschatia.tick(local), (at + k * local.uniform(.08, .3)) % seconds, float(local.uniform(.04, .22)), float(local.uniform(-.9, .9)))
        at += float(local.uniform(1.5, 5.5))
    cracks = np.zeros((n, 2))
    at = 6.0
    while at < seconds - 5:
        put(cracks, crack(local), at, float(local.uniform(.2, .6)), float(local.uniform(-.8, .8)))
        at += float(local.uniform(11.0, 19.0))
    mix = blend((floor, -40), (ring(ticks, .8, .25, 1514, 9000), -44), (ring(cracks, 3.5, .5, 1515, 2500), -38))
    write('S_Bed_MnemeIce', mix, .7, -30)


def bed_stay(seconds=48):
    """The Stay: the Cipher's drum (a 55 Hz note with the buzz of its odd harmonics) and the Pale's cold fifth (A and E
    two octaves up, a hair apart in the two ears), in one sound, swelling six times in the loop as it turns."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    turn = .7 + .3 * np.sin(2 * np.pi * whole(6 / seconds, n) * t)
    drum = np.zeros((n, 2))
    for k, amp in ((1, 1.0), (2, .3), (3, .45), (5, .22), (7, .12), (9, .06)):
        f = whole(55.0 * k, n)
        for ch in range(2):
            drum[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    drum *= (turn * (.9 + .1 * wobble(n, 20, 60, 1521)))[:, None]
    fifth = np.zeros((n, 2))
    for f0, amp in ((220.0, 1.0), (329.63, .8), (659.26, .15)):
        for ch in range(2):
            f = whole(f0, n) + (1 if ch else -1) * 2.0 / seconds
            fifth[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    fifth *= (1.3 - turn)[:, None]
    hiss = noise_bed(n, 4000, 10000, 1522) * (.4 + .6 * turn)[:, None]
    mix = blend((drum, -29), (fifth, -33), (hiss, -48))
    write('S_Bed_MnemeStay', ring(mix, 2.5, .35, 1523, 6000), .75, -24)


def bed_after(seconds=64):
    """Years later: air. A wind that comes and goes through long grass, birds near and far (Fallow's), insects in the
    warm of the day."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    g = np.clip(.3 + .7 * (.5 + .5 * drift(n, 6, 1531)) ** 2, 0, 1)
    grass = noise_bed(n, 1800, 9000, 1532) * (.25 + .75 * g ** 2)[:, None]
    air = noise_bed(n, 90, 500, 1533) * (.5 + .5 * g)[:, None]
    near = fallow.chorus(n, seconds, 3.2, 1534, (fallow.blackbird, fallow.warbler, fallow.tit), (.06, .2))
    far = fallow.chorus(n, seconds, 1.6, 1535, (fallow.blackbird, fallow.tit, fallow.warbler), (.02, .08))
    local = np.random.default_rng(1536)
    bugs = np.zeros((n, 2))
    at, k = 0.5, 0
    while at < seconds:
        put(bugs, eschatia.cricket(1536 * 7 + k), at, float(local.uniform(.03, .12)), float(local.uniform(-.9, .9)))
        at += float(local.exponential(1.4)) + .3
        k += 1
    trill = np.zeros((n, 2))
    for ch in range(2):
        f = whole(5400.0 * (1.004 if ch else 1.0), n)
        trill[:, ch] = np.sin(2 * np.pi * f * t) * (.5 + .5 * np.sin(2 * np.pi * whole(37.0 + ch, n) * t)) * (.4 + .6 * (.5 + .5 * drift(n, 9, 1537 + ch)))
    mix = blend((grass, -33), (air, -39), (ring(near, 1.2, .35, 1538, 9000), -31), (ring(far, 3.0, .65, 1539, 6500), -38),
                (ring(bugs, 1.0, .3, 1540, 9000), -40), (trill, -50))
    write('S_Bed_MnemeAfter', mix, .7, -25)


def bed_edge(seconds=60):
    """The Edge: voices with no words and no breath. Five tones (one a Cosmoform) on an open stack of fifths and a
    ninth, each a sum of partials shaped by a slow vowel that drifts, each swelling in its own time; nothing below
    them, and a thread of air above."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    mix = np.zeros((n, 2))
    for v, f0 in enumerate((73.42, 110.0, 164.81, 246.94, 369.99)):
        swell = (.5 + .5 * drift(n, 3 + v, 1551 + v)) ** 2
        vowel = 600.0 + 350.0 * drift(n, 2, 1561 + v)
        for ch in range(2):
            voice = np.zeros(n)
            for k in range(1, 13):
                f = whole(f0 * k * (1 + (.0015 if ch else -.0015)), n)
                shape = np.exp(-((f - vowel) / 420.0) ** 2) + .25 * np.exp(-((f - 2600.0) / 700.0) ** 2) + .12 / k
                voice += shape * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) / k ** .5
            pan = (v - 2) / 2.5
            mix[:, ch] += voice * swell * np.sqrt((1 + (pan if ch else -pan)) / 2)
    airs = noise_bed(n, 6000, 12000, 1571) * (.5 + .5 * drift(n, 5, 1572))[:, None] ** 2
    out = blend((mix, -28), (airs, -50))
    write('S_Bed_MnemeEdge', ring(out, 6.0, .75, 1573, 5000), .75, -25)


def weight_hold(seconds=24):
    """The Weight, held (loops): two low notes a semitone apart (D and E flat), beating; a third, the tritone above,
    that never settles in pitch; a narrow pressure of noise high up that tightens and eases. No release in it."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    low = np.zeros((n, 2))
    for f0, amp, side in ((73.42, 1.0, -1), (77.78, .85, 1), (146.83, .25, 1), (155.56, .2, -1)):
        f = whole(f0, n)
        for ch in range(2):
            gain = .75 if (ch * 2 - 1) == side else .45
            low[:, ch] += amp * gain * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    bend = 103.83 * (1 + .006 * drift(n, 5, 1581))
    third = np.sin(2 * np.pi * np.cumsum(bend) / RATE)
    third *= np.sin(np.pi * t / seconds) ** .25                # eased to nothing at the seam: its phase does not loop
    third = np.stack((third, third), 1) * (.5 + .5 * drift(n, 3, 1582))[:, None]
    press = noise_bed(n, 2600, 3400, 1583) * ((.5 + .5 * drift(n, 4, 1584)) ** 2)[:, None]
    mix = blend((low, -25), (third, -34), (press, -44))
    write('S_WeightHold', ring(mix, 2.0, .3, 1585, 4000), .75, -24)


SOUNDS = {'S_Bed_MnemeIce': bed_ice, 'S_Bed_MnemeStay': bed_stay, 'S_Bed_MnemeAfter': bed_after, 'S_Bed_MnemeEdge': bed_edge, 'S_WeightHold': weight_hold}
PARTS = {'amb': list(SOUNDS), 'music': ['S_Music_Mneme'], 'after': ['S_Music_MnemeAfter']}


if __name__ == '__main__':
    args, options = sys.argv[1:], {}
    for flag in ('--out', '--excerpt', '--from-bar'):
        if flag in args:
            at = args.index(flag)
            options[flag] = args[at + 1]
            del args[at:at + 2]
    if '--excerpt' in options and '--out' not in options:
        sys.exit('--excerpt writes a test file: give --out DIR (not the import folder)')
    OUT = pathlib.Path(options.get('--out', OUT))
    OUT.mkdir(parents=True, exist_ok=True)
    conclave.OUT = OUT
    names = [name for part in (args or ['music', 'after', 'amb']) for name in PARTS.get(part, [part])]
    for name in names:
        conclave.reseed(name)
        rng = np.random.default_rng(conclave.zlib.crc32(name.encode()) + 15)
        if name in MUSIC:
            music(name, float(options['--excerpt']) if '--excerpt' in options else None, int(options.get('--from-bar', 0)))
        elif name in SOUNDS:
            SOUNDS[name]()
        else:
            sys.exit('unknown part %s; parts: music, after, amb, %s' % (name, ', '.join(SOUNDS)))
