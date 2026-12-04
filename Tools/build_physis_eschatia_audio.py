"""Music and ambience for Eschatia, the Far Terraces (level 14, Arche).

Run with the Kokoro venv's packages from the project folder (numpy and soundfile: nothing here speaks):
  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_eschatia_audio.py [music] [amb] [NAME ...]
--out DIR writes elsewhere; --excerpt SECONDS [--from-bar N] writes only that much (needs --out).

The music is a score for Tools/music/muse.py rendered by MuseScore 4 with Muse Sounds (Halcyon's Band, bed and line, and
its finishing: hall, loop fold, level ride, soft knee, the common loudness). Writes Art/Audio/Eschatia/S_Music_Eschatia.wav;
it loops without a seam. A twilight piece in A Aeolian at 54, on the Vigil's own material: Hesper's chant (the Concord's,
there sung by a whole city in unison) is here one cor anglais, alone, over a held fifth; then low on a horn as she
climbs; then Serith's three questions on the oboe, each rising and left open, with a bar of nothing after it; the
chant harmonised in the strings as the Bounds are drawn in, with the Serene's answer (Hesper's theme B) over it; and
the terraces waking: the answer on the flute over a fifth that does not move, and the chant's last bar bent to stop on
B, the second degree, over a suspended E. Nothing closes, and the loop goes round.

The beds are synthesised with the Conclave's loop-safe helpers: S_Amb_Eschatia the mountain under the Pale (thin high
air, crystal ticking as it cools, a faint chime now and then; always), S_Amb_Pale the Pale's tone (a bare cold fifth
that beats very slowly, and a thread of glass above it; it stops when the Pale is drawn in, tag EschatiaHush),
S_Amb_Living the terraces afterwards (night insects, soft wind in leaves that can move again, a chime gone warm; tag
EschatiaClearSound: the director fades it in).
"""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / 'music')]
import build_physis_conclave_audio as conclave  # noqa: E402
import build_physis_halcyon_audio as ha  # noqa: E402
import build_physis_hesper_audio as hesper  # noqa: E402
import muse  # noqa: E402
from build_physis_center_audio import band, t_  # noqa: E402
from build_physis_conclave_audio import MUSIC_LUFS, blend, drift, fold, hall, noise_bed, put, ride, ring, whole, wobble, write  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / 'Art/Audio/Eschatia'
WORK = ROOT / 'Saved/Music'
RATE = 44100
HALL = .6
KNEE = 2.0

CHANT = hesper.CHANT                   # the Vigil's chant, A Aeolian, eight bars
ANSWER = hesper.ANSWER                 # the Serene's answer, four bars, left open
HARMONY = hesper.HARMONY
# The chant's close, bent: it stops on B, the second degree.
CLOSE = CHANT[4:7] + (((0, 71, 4),),)
# Serith's three questions (the oboe): each rises and is left open; a bar of nothing follows the first two.
QUESTIONS = (((0, 69, 1), (1, 72, 1), (2, 76, 2)), (), ((0, 71, 1), (1, 74, 1), (2, 77, 2)), (),
             ((0, 72, 1), (1, 76, 1), (2, 79, 1.5), (3.5, 77, .5)), ((0, 76, 2), (2, 81, 2)), ((0, 83, 4),), ())
QUESTION_CHORDS = ('Am', 'A5', 'Dm', 'A5', 'F', 'Em', 'Esus', 'Esus')
ha.CHORD.update({'A5': (33, 45, (57, 64), (69, 76)), 'Dm': (38, 50, (57, 62), (65, 69)), 'Em': (40, 52, (55, 59), (64, 67)),
                 'Esus': (40, 52, (57, 59), (64, 69)), 'Asus': ha.CHORD.get('Asus', (33, 45, (57, 62), (64, 69)))})
CHORD = ha.CHORD
TEMPO, BARS = 54, 48


def eschatia_score():
    """Eschatia: the Far Terraces (48 bars at 54 bpm, 3 min 33 s, loops).
    1  bars 0-7    Under the rings: a fifth held very quietly in the strings, the glockenspiel far up; the Vigil's chant
                   on one cor anglais, alone.
    2  bars 8-15   The Long Stair: the chant low on a horn, the chant's harmony under it for the first time, the harp.
    3  bars 16-23  The seat: Serith's three questions on the oboe, each left open; the vibraphone turns the chords over;
                   the last two bars are a suspended E and nobody plays a tune.
    4  bars 24-35  The Bounds drawn in: the chant in the first violins and violas, harmonised, the timpani under it; from
                   bar 28 the Serene's answer on the flute; the one mezzo-forte at bar 32; then four bars falling away.
    5  bars 36-47  The terraces wake: the answer on the flute and then the violins over a fifth that does not move, the
                   harp high; the chant's close on the cor anglais, stopping on B; a bell; the last bar a suspended E."""
    score = muse.Score(tempo=TEMPO, title='Physis - Eschatia')
    b = ha.Band(score)
    # 1. Under the rings (bars 0-7).
    for i in range(8):
        ha.bed(b, i, 1, 'A5', 0, cellos=i % 2 == 0, basses=False)
    ha.line(b, 'English Horn', 0, CHANT, 1)
    for k, key in enumerate((88, 93, 91, 88)):
        b('Glockenspiel', 3 + k * 8, 0).note(3 + k * 8, 1, key)
    # 2. The Long Stair (bars 8-15).
    for i, name in enumerate(HARMONY):
        ha.bed(b, 8 + i, 1, name, 1, basses=i % 2 == 0)
    ha.line(b, 'Horn in F', 8, CHANT, 1, shift=-12)
    ha.ripples(b, 12, HARMONY[4:], 0)
    # 3. The seat (bars 16-23).
    for i, name in enumerate(QUESTION_CHORDS):
        ha.bed(b, 16 + i, 1, name, 1 if i < 6 else 0, basses=i in (0, 4))
    ha.shimmer(b, 16, QUESTION_CHORDS[:6], 0)
    for i, row in enumerate(QUESTIONS):
        if row:
            ha.line(b, 'Oboe', 16 + i, (row,), 2, phrase=1)
    # 4. The Bounds drawn in (bars 24-35).
    chords = HARMONY + ('Am', 'F', 'Dm', 'Esus')
    for i, name in enumerate(chords):
        bar = 24 + i
        ha.bed(b, bar, 1, name, 3 if 32 <= bar < 34 else 2, tremolo=28 <= bar < 34)
    ha.line(b, 'Violins 1', 24, CHANT, 2)
    ha.line(b, 'Violas', 24, CHANT, 2, shift=-12)
    ha.line(b, 'Flute', 28, ANSWER, 2, shift=12)
    ha.line(b, 'Horn in F', 32, CHANT[:4], 2, shift=-12)
    b('Timpani', 96, 1).note(96, 4, 45, tremolo=3)
    b('Timpani', 128, 2).note(128, 1, 45, artic='accent')
    b('Suspended Cymbal', 124, 0).note(124, 4, 60, tremolo=3)
    b.swell('Suspended Cymbal', 124, 128, 'crescendo')
    # 5. The terraces wake (bars 36-47).
    for i in range(11):
        ha.bed(b, 36 + i, 1, 'A5' if i % 4 else 'Am', 0, cellos=True, basses=i % 4 == 0)
    ha.bed(b, 47, 1, 'Esus', 0)
    ha.ripples(b, 36, ('Am', 'F', 'C', 'G', 'Am', 'F', 'C', 'Em'), 0, high=True)
    ha.line(b, 'Flute', 36, ANSWER, 1)
    ha.line(b, 'Violins 1', 40, ANSWER, 0, shift=12)
    ha.line(b, 'English Horn', 44, CLOSE, 1)
    b('Tubular Bells', 176, 0).note(176, 8, (69, 76))
    for k, key in enumerate((93, 88, 91, 86, 88, 95)):
        b('Glockenspiel', 150 + k * 5.5, 0).note(150 + k * 5.5, 1, key)
    return score


def eschatia_music(excerpt=None, from_bar=0, profile='MuseSounds'):
    import soundfile
    WORK.mkdir(parents=True, exist_ok=True)
    score = eschatia_score()
    assert score.bars() == BARS, score.bars()
    tag = 'Eschatia' if profile == 'MuseSounds' else 'Eschatia_basic'
    score.write(WORK / (tag + '.musicxml'))
    missing = muse.render(WORK / (tag + '.musicxml'), WORK / (tag + '_raw.wav'), profile=profile, keep_score=WORK / (tag + '.mscz'))
    print('Eschatia: %d bars at %d bpm, profile %s; without a sound of the profile: %s' % (score.bars(), score.tempo, profile, missing), flush=True)
    audio, rate = soundfile.read(WORK / (tag + '_raw.wav'), dtype='float32')
    assert rate == RATE and audio.ndim == 2 and audio.shape[1] == 2, (rate, audio.shape)
    beat = 60 / TEMPO
    total = int((BARS * 4 * beat + 8.0) * RATE)
    mix = np.zeros((total, 2))
    mix[:min(total, len(audio))] = audio[:total]
    mix = hall(mix, 4.5, .6 * HALL, 141, 8000)
    if excerpt:
        mix = mix[int(from_bar * 4 * beat * RATE):][:int(excerpt * RATE)]
        mix[-int(1.5 * RATE):] *= np.linspace(1, 0, int(1.5 * RATE))[:, None]
        mix = ride(mix / np.abs(mix).max())
    else:
        mix = fold(mix, BARS * 4 * beat)
        pad = 12 * RATE
        mix = ride(np.concatenate((mix[-pad:], mix, mix[:pad])) / np.abs(mix).max())[pad:-pad]
    mix = mix / np.abs(mix).max()
    mix = np.tanh(mix * KNEE) / np.tanh(KNEE)
    write('S_Music_Eschatia_Excerpt' if excerpt else 'S_Music_Eschatia', mix, .9, MUSIC_LUFS)



# ---------------------------------------------------------------- ambience (loops)

rng = np.random.default_rng(141)


def chime(seconds, f, warm=False):
    """A crystal touched by the air: a soft high tone with an inharmonic partial, dying away (warm: the partial an
    octave and a fifth, so it rings like glass with something living behind it)."""
    t = t_(seconds)
    env = np.exp(-t / (seconds / 4)) * np.clip(t / .004, 0, 1)
    return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * (3.0 if warm else 2.76) * t) * np.exp(-t / (seconds / 9))) * env


def tick(local):
    """Crystal ticking as it cools: a very short high click with a pitch."""
    f = local.uniform(4500, 9500)
    tt = t_(.03)
    return np.sin(2 * np.pi * f * tt) * np.exp(-tt / local.uniform(.002, .006))


def amb_eschatia(seconds=60):
    """The mountain under the Pale: a thin air moving high over the terraces, nothing in it to rustle; crystal ticking,
    singly and in small runs; now and then one faint chime from far up the slope. Always playing."""
    n = int(seconds * RATE)
    air = (.5 + .5 * drift(n, 5, 1411)) ** 2
    wind = noise_bed(n, 150, 700, 1412) * (.35 + .65 * air)[:, None] + noise_bed(n, 2500, 8000, 1413) * (.05 + .95 * air ** 2)[:, None] * .3
    ticks = np.zeros((n, 2))
    local = np.random.default_rng(1414)
    at = .4
    while at < seconds:
        for k in range(int(local.integers(1, 5))):
            put(ticks, tick(local), (at + k * local.uniform(.05, .16)) % seconds, float(local.uniform(.05, .3)), float(local.uniform(-.9, .9)))
        at += float(local.uniform(.6, 3.2))
    chimes = np.zeros((n, 2))
    at = 4.0
    while at < seconds - 4:
        put(chimes, chime(float(local.uniform(3.0, 5.0)), float(local.choice((1318.5, 1760.0, 1975.5, 2637.0)))), at, float(local.uniform(.2, .5)),
            float(local.uniform(-.8, .8)))
        at += float(local.uniform(7.0, 13.0))
    mix = blend((wind, -37), (ring(ticks, 1.2, .35, 1415, 9000), -41), (ring(chimes, 4.0, .7, 1416, 7000), -42))
    write('S_Amb_Eschatia', mix, .7, -27)


def amb_pale(seconds=40):
    """The Pale, near its Edge, a Bound or the Keystone: a bare fifth (A and E), each note a hair apart in the two ears so
    that it beats about once in ten seconds, cold, with no warmth under it; a thread of glass two octaves up that comes
    and goes; a little hiss, like frost forming. It stops when the Pale is drawn in (EschatiaHush)."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    tone = np.zeros((n, 2))
    for f0, amp in ((220.0, 1.0), (329.63, .8), (440.0, .25), (659.26, .12)):
        for ch in range(2):
            f = whole(f0, n) + (1 if ch else -1) * 2.0 / seconds
            tone[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    tone *= (.85 + .15 * np.stack([wobble(n, .1, .3, 1422 + ch) for ch in range(2)], 1))
    glass = np.zeros((n, 2))
    for ch in range(2):
        f = whole(1318.5 * (1.001 if ch else .999), n)
        glass[:, ch] = np.sin(2 * np.pi * f * t) * (.5 + .5 * drift(n, 5, 1425 + ch)) ** 3
    frost = noise_bed(n, 5000, 11000, 1421) * (.5 + .5 * (.5 + .5 * drift(n, 7, 1423)))[:, None]
    mix = blend((tone, -31), (glass, -42), (frost, -47))
    write('S_Amb_Pale', ring(mix, 2.5, .35, 1429, 6000), .75, -25)


def cricket(seed):
    """A night insect: a run of short pulses at one pitch, each pulse a few quick strokes."""
    local = np.random.default_rng(seed)
    f = local.uniform(3800, 5200)
    rate = local.uniform(24, 34)
    parts = []
    for _ in range(int(local.integers(3, 9))):
        length = local.uniform(.09, .16)
        tt = t_(length)
        parts += [np.sin(2 * np.pi * f * tt) * (.5 + .5 * np.sin(2 * np.pi * rate * tt - 1.5)) ** 2 * np.sin(np.pi * tt / length) ** .5, np.zeros(int(local.uniform(.07, .14) * RATE))]
    return np.concatenate(parts)


def amb_living(seconds=60):
    """Afterwards: Divinity is back in the terraces. Night insects, near and far; a soft wind with leaves in it; a trill
    that never quite stops, very quiet; a chime now and then, rounder than before. (Tag EschatiaClearSound: the director
    fades it in.)"""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    g = np.clip(.35 + .65 * (.5 + .5 * drift(n, 7, 1432)) ** 2, 0, 1)
    leaves = noise_bed(n, 1500, 8500, 1431) * (.3 + .7 * g ** 2)[:, None]
    air = noise_bed(n, 100, 600, 1433) * (.6 + .4 * g)[:, None]
    local = np.random.default_rng(1434)
    near, far = np.zeros((n, 2)), np.zeros((n, 2))
    for track, every, gain in ((near, 1.3, (.08, .3)), (far, .6, (.02, .1))):
        at, k = float(local.uniform(0, every)), 0
        while at < seconds:
            put(track, cricket(1434 * 31 + k + (0 if track is near else 5000)), at, float(local.uniform(*gain)), float(local.uniform(-.9, .9)))
            at += float(local.exponential(every)) + .2
            k += 1
    trill = np.zeros((n, 2))
    for ch in range(2):
        f = whole(6100.0 * (1.004 if ch else 1.0), n)
        trill[:, ch] = np.sin(2 * np.pi * f * t) * (.5 + .5 * np.sin(2 * np.pi * whole(41.0 + ch, n) * t)) * (.4 + .6 * (.5 + .5 * drift(n, 9, 1436 + ch)))
    chimes = np.zeros((n, 2))
    at = 6.0
    while at < seconds - 5:
        put(chimes, chime(float(local.uniform(3.5, 5.5)), float(local.choice((880.0, 1108.7, 1318.5, 1760.0))), warm=True), at, float(local.uniform(.2, .45)),
            float(local.uniform(-.8, .8)))
        at += float(local.uniform(9.0, 15.0))
    mix = blend((leaves, -35), (air, -40), (ring(near, 1.0, .35, 1437, 9000), -31), (ring(far, 2.6, .6, 1438, 7000), -37), (trill, -48),
                (ring(chimes, 4.0, .7, 1439, 6000), -41))
    write('S_Amb_Living', mix, .7, -25)


SOUNDS = {'S_Amb_Eschatia': amb_eschatia, 'S_Amb_Pale': amb_pale, 'S_Amb_Living': amb_living}
PARTS = {'amb': ['S_Amb_Eschatia', 'S_Amb_Pale', 'S_Amb_Living']}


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
    names = [name for part in (args or ['music', 'amb']) for name in (['S_Music_Eschatia'] if part == 'music' else PARTS.get(part, [part]))]
    for name in names:
        conclave.reseed(name)
        rng = np.random.default_rng(conclave.zlib.crc32(name.encode()) + 14)
        if name == 'S_Music_Eschatia':
            eschatia_music(float(options['--excerpt']) if '--excerpt' in options else None, int(options.get('--from-bar', 0)))
        elif name in SOUNDS:
            SOUNDS[name]()
        else:
            sys.exit('unknown part %s; parts: music, amb, %s' % (name, ', '.join(SOUNDS)))
