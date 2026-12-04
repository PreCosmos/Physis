"""Music and ambience for Fallow, the City Given Back (level 13).

Run with the Kokoro venv's packages from the project folder (numpy and soundfile: nothing here speaks):
  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_fallow_audio.py [music] [amb] [NAME ...]
--out DIR writes elsewhere; --excerpt SECONDS [--from-bar N] writes only that much (needs --out).

The music is a score for Tools/music/muse.py rendered by MuseScore 4 with Muse Sounds (Halcyon's Band, bed and line, and
its finishing: hall, loop fold, level ride, soft knee, the common loudness). Writes Art/Audio/Fallow/S_Music_Fallow.wav;
it loops without a seam. A spring pastoral in G with the seventh flat (G Mixolydian: the same notes as the Just's D
Dorian), so that Halcyon's Litany, the Just's oath, can lie under it untouched: the flute and harp on the spring's tune;
the Litany's first two lines low on a horn while the clarinet goes on with the spring; the oboe on the city remembered;
the door, where the whole Litany is sung by the men under the cor anglais's lament, which ends on the second degree; and
the blossom, the spring's tune again over the Litany's last line, which was written to hang on B over G. The last bar is
a suspended D: nothing closes, and the loop goes round.

The beds are synthesised with the Conclave's loop-safe helpers: S_Amb_Fallow the spring air (wind in new leaves, a few
birds, a wood pigeon; always), S_Amb_Cipher the horns (the carrier's hum and, every few seconds, the tannoy's two-tone
call from far off: it stops when the Cipher is settled, tag FallowHush), S_Amb_Clear the city afterwards (the full
chorus, wind, bees; tag FallowClearSound: the director fades it in).
"""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / 'music')]
import build_physis_conclave_audio as conclave  # noqa: E402
import build_physis_halcyon_audio as ha  # noqa: E402
import muse  # noqa: E402
from build_physis_center_audio import band, t_  # noqa: E402
from build_physis_conclave_audio import MUSIC_LUFS, blend, drift, fold, hall, noise_bed, put, ride, ring, whole, wobble, write  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / 'Art/Audio/Fallow'
WORK = ROOT / 'Saved/Music'
RATE = 44100
HALL = .45
KNEE = 2.0


def shift(theme, steps):
    return tuple(tuple((beat, key + steps, beats) for beat, key, beats in bar) for bar in theme)


LITANY = ha.LITANY                     # the Just's oath, D Dorian, three lines of four bars; the third hangs on B over G
LITANY_CHORDS = ha.LITANY_CHORDS
# The spring: eight bars in G with F natural, a call and its answer.
SPRING = (((0, 74, 1), (1, 79, 1), (2, 83, 1.5), (3.5, 81, .5)), ((0, 79, 2), (2, 76, 1), (3, 79, 1)), ((0, 81, 1), (1, 83, 1), (2, 86, 1), (3, 84, 1)), ((0, 83, 4),),
          ((0, 84, 1), (1, 83, 1), (2, 81, 2)), ((0, 79, 1.5), (1.5, 77, .5), (2, 76, 2)), ((0, 74, 1), (1, 76, 1), (2, 79, 1), (3, 81, 1)), ((0, 79, 4),))
SPRING_CHORDS = ('G', 'C', 'G', 'G', 'C', 'F', 'C', 'G')
# The city, remembered (the oboe): the market, the tram, the gate.
CITY = (((0, 76, 1), (1, 79, 1), (2, 84, 2)), ((0, 83, 1), (1, 81, 1), (2, 79, 2)), ((0, 76, 1), (1, 77, 1), (2, 79, 1), (3, 81, 1)), ((0, 79, 3), (3, 77, 1)),
        ((0, 76, 1), (1, 79, 1), (2, 84, 2)), ((0, 86, 1), (1, 84, 1), (2, 83, 2)), ((0, 81, 1), (1, 77, 1), (2, 76, 1), (3, 74, 1)), ((0, 74, 4),))
CITY_CHORDS = ('C', 'G', 'Am', 'F', 'C', 'G', 'Dm7', 'G')
# Roth (the cor anglais): it falls, turns, and stops on E, the second degree. It is not answered.
ROTH = (((0, 69, 2), (2, 72, 1), (3, 71, 1)), ((0, 69, 3), (3, 67, 1)), ((0, 65, 1), (1, 67, 1), (2, 69, 1.5), (3.5, 67, .5)), ((0, 64, 4),))
ha.CHORD.update({'G': (43, 50, (59, 62), (67, 71)), 'C': (36, 48, (55, 64), (67, 72)), 'F': (41, 53, (57, 60), (65, 69)),
                 'Am': (45, 52, (57, 64), (69, 72)), 'Dm': (38, 50, (57, 62), (65, 69)), 'Dm7': (38, 50, (57, 60), (65, 69)),
                 'Dsus': (38, 50, (57, 62), (67, 69)), 'G5': (43, 50, (55, 62), (67, 74))})
CHORD = ha.CHORD
ha.ORCHESTRA = ha.ORCHESTRA + ('Men',)
TEMPO, BARS = 60, 48


def fallow_score():
    """Fallow: the City Given Back (48 bars at 60 bpm, 3 min 12 s, loops).
    1  bars 0-7    The spring: the harp's ripples over the strings, very quiet; the flute on the spring's tune.
    2  bars 8-15   The Order: the Litany's first two lines low on a horn, nothing else changed; the clarinet goes on with
                   the spring's answer as if it had not heard.
    3  bars 16-23  The city, remembered: the oboe, warm strings, the vibraphone turning the chords over.
    4  bars 24-35  The door: the whole Litany on the men and a trombone, the violas in tremolo; over it the cor anglais on
                   Roth's line, three times, a step lower the second time; the one mezzo-forte at bar 32. Nothing answers.
    5  bars 36-47  The blossom: the spring's tune on the flute and the first violins over a G that does not move, the
                   harp high; the Litany's last line on one horn, hanging on B; a bell; the last bar a suspended D."""
    score = muse.Score(tempo=TEMPO, title='Physis - Fallow')
    b = ha.Band(score)
    # 1. The spring (bars 0-7).
    for i, name in enumerate(SPRING_CHORDS):
        ha.bed(b, i, 1, name, 0, cellos=i % 2 == 0, basses=False)
    ha.ripples(b, 0, SPRING_CHORDS[:4], 0, high=True)
    ha.ripples(b, 4, SPRING_CHORDS[4:], 0, high=True)
    ha.line(b, 'Flute', 0, SPRING, 1)
    # 2. The Order (bars 8-15).
    for i, name in enumerate(LITANY_CHORDS[:8]):
        ha.bed(b, 8 + i, 1, name, 1, basses=i % 2 == 0)
    ha.line(b, 'Horn in F', 8, LITANY[:8], 1, shift=-12)
    ha.line(b, 'Clarinet in B♭', 8, SPRING[4:8], 1, shift=-12)
    ha.line(b, 'Clarinet in B♭', 12, SPRING[0:4], 1, shift=-12)
    b('Timpani', 60, 0).note(60, 4, 38, tremolo=3)
    b.swell('Timpani', 60, 64, 'diminuendo')
    # 3. The city, remembered (bars 16-23).
    for i, name in enumerate(CITY_CHORDS):
        ha.bed(b, 16 + i, 1, name, 1)
    ha.shimmer(b, 16, CITY_CHORDS[:4], 0)
    ha.ripples(b, 20, CITY_CHORDS[4:], 1)
    ha.line(b, 'Oboe', 16, CITY, 2)
    ha.line(b, 'Violins 1', 20, CITY[4:8], 1, shift=0)
    # 4. The door (bars 24-35).
    for i, name in enumerate(LITANY_CHORDS):
        bar = 24 + i
        ha.bed(b, bar, 1, name, 3 if 32 <= bar < 34 else 2, tremolo=28 <= bar < 34)
    ha.line(b, 'Men', 24, LITANY, 2, shift=-12)
    ha.line(b, 'Trombone', 24, LITANY, 1, shift=-24)
    ha.line(b, 'English Horn', 24, ROTH, 2)
    ha.line(b, 'English Horn', 28, ROTH, 2, shift=-2)
    ha.line(b, 'English Horn', 32, ROTH, 3)
    b('Timpani', 128, 2).note(128, 1, 38, artic='accent')
    b('Suspended Cymbal', 124, 0).note(124, 4, 60, tremolo=3)
    b.swell('Suspended Cymbal', 124, 128, 'crescendo')
    # 5. The blossom (bars 36-47).
    for i in range(11):
        ha.bed(b, 36 + i, 1, 'G5' if i % 4 else 'G', 0, cellos=True, basses=i % 4 == 0)
    ha.bed(b, 47, 1, 'Dsus', 0)
    ha.ripples(b, 36, ('G', 'C', 'G', 'G', 'C', 'F', 'C', 'G'), 0, high=True)
    ha.line(b, 'Flute', 36, SPRING, 1)
    ha.line(b, 'Violins 1', 40, SPRING[4:8], 0, shift=12)
    ha.line(b, 'Horn in F', 44, LITANY[8:12], 0, shift=-12)
    b('Tubular Bells', 176, 0).note(176, 8, (67, 79))
    b('Glockenspiel', 144, 0)
    for k, key in enumerate((91, 86, 88, 83, 86, 91)):
        b('Glockenspiel', 150 + k * 5.5, 0).note(150 + k * 5.5, 1, key)
    return score

def fallow_music(excerpt=None, from_bar=0, profile='MuseSounds'):
    import soundfile
    WORK.mkdir(parents=True, exist_ok=True)
    score = fallow_score()
    assert score.bars() == BARS, score.bars()
    tag = 'Fallow' if profile == 'MuseSounds' else 'Fallow_basic'
    score.write(WORK / (tag + '.musicxml'))
    missing = muse.render(WORK / (tag + '.musicxml'), WORK / (tag + '_raw.wav'), profile=profile, keep_score=WORK / (tag + '.mscz'))
    print('Fallow: %d bars at %d bpm, profile %s; without a sound of the profile: %s' % (score.bars(), score.tempo, profile, missing), flush=True)
    audio, rate = soundfile.read(WORK / (tag + '_raw.wav'), dtype='float32')
    assert rate == RATE and audio.ndim == 2 and audio.shape[1] == 2, (rate, audio.shape)
    beat = 60 / TEMPO
    total = int((BARS * 4 * beat + 8.0) * RATE)
    mix = np.zeros((total, 2))
    mix[:min(total, len(audio))] = audio[:total]
    mix = hall(mix, 4.0, .6 * HALL, 131, 8000)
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
    write('S_Music_Fallow_Excerpt' if excerpt else 'S_Music_Fallow', mix, .9, MUSIC_LUFS)



# ---------------------------------------------------------------- ambience (loops)

rng = np.random.default_rng(131)


def gusts(n, seed):
    return np.clip(.35 + .65 * (.5 + .5 * drift(n, 7, seed)) ** 2, 0, 1)


def whistle(local, notes, gap=.02):
    """A songbird's phrase: `notes` of (start Hz, end Hz, seconds), each a pure gliding tone with a little second
    harmonic and a soft edge."""
    parts = []
    for f0, f1, length in notes:
        tt = t_(length)
        x = tt / length
        f = f0 + (f1 - f0) * x
        f = f * (1 + .006 * np.sin(2 * np.pi * local.uniform(18, 30) * tt))
        phase = np.cumsum(f) / RATE * 2 * np.pi
        tone = (np.sin(phase) + .18 * np.sin(2 * phase)) * np.clip(x / .12, 0, 1) * np.clip((1 - x) / .25, 0, 1)
        parts += [tone, np.zeros(int(gap * RATE))]
    return np.concatenate(parts)


def blackbird(seed):
    """A blackbird: four to six slow fluted notes, then a thin high twist at the end."""
    local = np.random.default_rng(seed)
    notes = []
    for _ in range(local.integers(4, 7)):
        f = local.uniform(1700, 2900)
        notes.append((f, f * local.uniform(.86, 1.16), local.uniform(.14, .3)))
    notes += [(local.uniform(4200, 5200), local.uniform(5200, 6400), .06), (local.uniform(5000, 6000), local.uniform(4000, 4800), .08)]
    return whistle(local, notes, .045)


def tit(seed):
    """A great tit: the same two notes, high then low, four to seven times."""
    local = np.random.default_rng(seed)
    hi, lo = local.uniform(4300, 5000), local.uniform(3300, 3900)
    return whistle(local, [(hi, hi, .09), (lo, lo, .11)] * int(local.integers(4, 8)), .05)


def warbler(seed):
    """A chiffchaff or a wren: a run of quick notes that fall and rise."""
    local = np.random.default_rng(seed)
    notes = []
    for _ in range(local.integers(9, 18)):
        f = local.uniform(3600, 6800)
        notes.append((f, f * local.uniform(.75, 1.2), local.uniform(.035, .07)))
    return whistle(local, notes, .03)


def pigeon(seed):
    """A wood pigeon: five soft low coos, long short short long long."""
    local = np.random.default_rng(seed)
    f = local.uniform(430, 500)
    parts = []
    for length in (.42, .2, .22, .45, .4):
        tt = t_(length)
        x = tt / length
        tone = np.sin(2 * np.pi * f * (1 + .05 * np.sin(np.pi * x)) * tt) * np.sin(np.pi * x) ** .7
        parts += [tone, np.zeros(int(.11 * RATE))]
    return band(np.concatenate(parts), 250, 1200)


def chorus(n, seconds, every, seed, kinds, gain=(.05, .22), far=1.4):
    """Birds over a loop: one call every `every` s on average, each from its own place, some of them far off."""
    local = np.random.default_rng(seed)
    out = np.zeros((n, 2))
    at = float(local.uniform(0, every))
    k = 0
    while at < seconds:
        kind = kinds[int(local.integers(0, len(kinds)))]
        call = kind(seed * 97 + k)
        put(out, call, at, float(local.uniform(*gain)), float(local.uniform(-.9, .9)))
        at += float(local.exponential(every)) + .15
        k += 1
    return ring(out, far, .4, seed + 3, 9000)


def amb_fallow(seconds=60):
    """The spring air: wind in new leaves, rising and falling; the open air's low breath; a blackbird, tits and a
    warbler now and then; a wood pigeon twice; drips still falling from last night's rain. Always playing."""
    n = int(seconds * RATE)
    g = gusts(n, 1312)
    leaves = noise_bed(n, 1800, 9000, 1311) * (.35 + .65 * g ** 2)[:, None]
    air = noise_bed(n, 90, 700, 1313) * (.6 + .4 * g)[:, None]
    birds = chorus(n, seconds, 3.2, 1314, (blackbird, tit, warbler, tit, blackbird))
    doves = np.zeros((n, 2))
    for at, pan in ((13.0, -.6), (41.0, .5)):
        put(doves, pigeon(int(at)), at, .3, pan)
    doves = ring(doves, 1.8, .5, 1316, 3000)
    drips = np.zeros((n, 2))
    local = np.random.default_rng(1317)
    at = 0.3
    while at < seconds:
        f = local.uniform(1100, 2600)
        tt = t_(.07)
        put(drips, np.sin(2 * np.pi * (f + 800 * tt / .07) * tt) * np.exp(-tt / .015), at, float(local.uniform(.03, .1)), float(local.uniform(-.9, .9)))
        at += float(local.uniform(.5, 2.6))
    mix = blend((leaves, -36), (air, -40), (birds, -31), (doves, -40), (ring(drips, 1.0, .4, 1318, 7000), -44))
    write('S_Amb_Fallow', mix, .7, -26)


def amb_cipher(seconds=40):
    """The Cipher, near a Repeater, the Mast or the Close: the carrier's hum in the horns (a low tone and its harmonics, a
    little apart in each ear, beating slowly), the hiss of old amplifiers, and every eight seconds the tannoy's call from
    far off: two tones, the second lower, the same two for eleven years. It stops when the Cipher is settled (FallowHush)."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    hum = np.zeros((n, 2))
    for h, amp in ((1, 1.0), (2, .45), (3, .3), (4, .1), (6, .06)):
        for ch in range(2):
            f = whole(73.4 * h * (1 + (.0015 if ch else -.0015)), n)
            hum[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    hum *= (.8 + .2 * np.stack([wobble(n, .2, .45, 1322 + ch) for ch in range(2)], 1))
    hiss = noise_bed(n, 2500, 9000, 1321) * (.6 + .4 * (.5 + .5 * drift(n, 6, 1323)))[:, None]
    call = np.zeros((n, 2))
    for k in range(int(seconds // 8)):
        parts = []
        for f, length in ((587.3, .9), (440.0, 1.3)):
            tt = t_(length)
            x = tt / length
            tone = sum(a * np.sin(2 * np.pi * f * h * tt) for h, a in ((1, 1), (2, .5), (3, .4), (5, .15)))
            parts += [tone * np.clip(x / .03, 0, 1) * np.clip((1 - x) / .1, 0, 1), np.zeros(int(.12 * RATE))]
        put(call, band(np.concatenate(parts), 500, 2800), 2.0 + k * 8.0, .5, (-.5, .4, -.2, .6, 0.0)[k % 5])
    call = ring(call, 3.5, .7, 1325, 2600)
    mix = blend((hum, -31), (hiss, -43), (call, -33))
    write('S_Amb_Cipher', ring(mix, 1.6, .25, 1329, 5000), .75, -24)


def amb_clear(seconds=60):
    """Afterwards: the horns are quiet and the whole city can be heard. Every bird at once, near and far; the wind in the
    trees, fuller; bees in the blossom. (Tag FallowClearSound: the director fades it in.)"""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    g = gusts(n, 1332)
    leaves = noise_bed(n, 1500, 9500, 1331) * (.4 + .6 * g ** 2)[:, None]
    air = noise_bed(n, 90, 600, 1333) * (.6 + .4 * g)[:, None]
    near = chorus(n, seconds, 1.1, 1334, (blackbird, tit, warbler, blackbird, warbler), far=1.0)
    far = chorus(n, seconds, .7, 1335, (blackbird, tit, warbler), gain=(.02, .08), far=2.8)
    doves = np.zeros((n, 2))
    for at, pan in ((7.0, .5), (26.0, -.6), (44.0, .2)):
        put(doves, pigeon(int(at) + 3), at, .3, pan)
    doves = ring(doves, 1.8, .5, 1336, 3000)
    bees = np.zeros((n, 2))
    for ch in range(2):
        f = whole(196.0, n) * (1 + .03 * wobble(n, .3, 2.0, 1337 + ch))
        phase = np.cumsum(f) / RATE * 2 * np.pi
        phase *= round(phase[-1] / (2 * np.pi)) * 2 * np.pi / phase[-1]
        bees[:, ch] = sum(a * np.sin(h * phase) for h, a in ((1, 1), (2, .7), (3, .5), (4, .3))) * (.5 + .5 * drift(n, 8, 1339 + ch)) ** 2
    mix = blend((leaves, -34), (air, -40), (near, -29), (far, -35), (doves, -40), (bees, -47))
    write('S_Amb_Clear', mix, .7, -25)


SOUNDS = {'S_Amb_Fallow': amb_fallow, 'S_Amb_Cipher': amb_cipher, 'S_Amb_Clear': amb_clear}
PARTS = {'amb': ['S_Amb_Fallow', 'S_Amb_Cipher', 'S_Amb_Clear']}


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
    names = [name for part in (args or ['music', 'amb']) for name in (['S_Music_Fallow'] if part == 'music' else PARTS.get(part, [part]))]
    for name in names:
        conclave.reseed(name)
        rng = np.random.default_rng(conclave.zlib.crc32(name.encode()) + 13)
        if name == 'S_Music_Fallow':
            fallow_music(float(options['--excerpt']) if '--excerpt' in options else None, int(options.get('--from-bar', 0)))
        elif name in SOUNDS:
            SOUNDS[name]()
        else:
            sys.exit('unknown part %s; parts: music, amb, %s' % (name, ', '.join(SOUNDS)))
