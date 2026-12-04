"""Music and ambience for Aithra, the City Under the Storm (level 12).

Run with the Kokoro venv's packages from the project folder (numpy and soundfile: nothing here speaks):
  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_aithra_audio.py [music] [amb] [NAME ...]
--out DIR writes elsewhere; --excerpt SECONDS [--from-bar N] writes only that much (needs --out).

The music is a score for Tools/music/muse.py rendered by MuseScore 4 with Muse Sounds (Halcyon's Band, bed and line, and
its finishing: hall, loop fold, level ride, soft knee, the common loudness). Writes Art/Audio/Aithra/S_Music_Aithra.wav;
it loops without a seam. D minor under the rain: the harp's drops out of time over a low D; the Vigil's Watch on the
horn over a storm ostinato in the cellos (D, A, D, E flat); the cor anglais on the keeper's lament; a memory of the
clear sky in B flat on the flute and harp; and at the end the Watch against everything at once, a bell on D, and the
harmony opening to D major as the Mantle opens.

The beds are synthesised with the Conclave's loop-safe helpers: S_Amb_Aithra the rain and the wind (it stops with the
Mantle: tag AithraHush), S_Amb_Mantle the charge at the Anchors and the Spire (AithraHush too), S_Amb_Clear the valley
afterwards, dripping (tag AithraClearSound: the director fades it in), and S_Thunder, one clap and its long roll (the
director plays it after each flash).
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
OUT = ROOT / 'Art/Audio/Aithra'
WORK = ROOT / 'Saved/Music'
RATE = 44100
HALL = .5
KNEE = 2.0


def shift(theme, steps):
    return tuple(tuple((beat, key + steps, beats) for beat, key, beats in bar) for bar in theme)


# The Vigil's Watch: eight bars in D minor, a rising fourth held, then a slow step down (they look up, and wait).
WATCH = (((0, 62, 1), (1, 67, 3)), ((0, 65, 2), (2, 64, 1), (3, 62, 1)), ((0, 60, 1), (1, 62, 1), (2, 65, 2)), ((0, 64, 4),),
         ((0, 62, 1), (1, 69, 3)), ((0, 67, 2), (2, 65, 1), (3, 64, 1)), ((0, 62, 1.5), (1.5, 60, .5), (2, 61, 2)), ((0, 62, 4),))
LAMENT = (((0, 69, 2), (2, 70, 1), (3, 69, 1)), ((0, 67, 3), (3, 65, 1)), ((0, 64, 1), (1, 65, 1), (2, 67, 1.5), (3.5, 65, .5)), ((0, 62, 4),))
SKY = (((0, 70, 1), (1, 74, 1), (2, 77, 2)), ((0, 75, 1), (1, 74, 1), (2, 72, 2)), ((0, 70, 1), (1, 72, 1), (2, 74, 1), (3, 77, 1)), ((0, 82, 4),))
ha.CHORD.update({'Dm': (38, 50, (57, 62), (65, 69)), 'Gm': (43, 55, (58, 62), (67, 70)), 'Bb': (34, 46, (53, 58), (62, 65)),
                 'Eb': (39, 51, (55, 58), (63, 67)), 'A': (45, 52, (57, 61), (64, 69)), 'Asus': (45, 52, (57, 62), (64, 69)),
                 'F': (41, 53, (57, 60), (65, 69)), 'C': (36, 48, (55, 60), (64, 67)), 'D': (38, 50, (57, 62), (66, 69)),
                 'G': (43, 55, (59, 62), (67, 71))})
CHORD = ha.CHORD
ANCHOR_CHORDS = ('Dm', 'Eb', 'Dm', 'Asus', 'Dm', 'Bb', 'Gm', 'A')
SKY_CHORDS = ('Bb', 'F', 'Gm', 'Bb', 'Eb', 'Bb', 'Gm', 'F')
END_CHORDS = ('Dm', 'Bb', 'Gm', 'Dm', 'Eb', 'Dm', 'Gm', 'A', 'Dm', 'Bb', 'Asus', 'D')
TEMPO, BARS = 60, 48


def rain(b, bar, bars, level, seed):
    """The rain: the basses' low D, the first violins' high open fifth in tremolo like water on a roof, and the harp's
    drops, out of time."""
    at, beats = bar * 4, bars * 4
    b('Contrabasses', at, level).note(at, beats, 38)
    b('Violins 1', at, level).note(at, beats, (81, 86), tremolo=3)
    rng = np.random.default_rng(seed)
    for k in range(int(bars * 4 / 1.5)):
        t = bar * 4 + k * 1.5 + float(rng.choice((0, .25, .5, .75)))
        b('Harp', t, level).note(t, .5, int(rng.choice((86, 89, 93, 81, 98))))


def ostinato(b, bar, bars, level):
    """The Mantle: the cellos turning D, A, D, E flat in quarters, the timpani on every downbeat like thunder a long way
    off."""
    for k in range(bars):
        at = (bar + k) * 4
        for q, key in enumerate((38, 45, 50, 51)):
            b('Violoncellos', at + q, level).note(at + q, 1, key, artic='accent' if q == 0 else None)
        b('Timpani', at, level).note(at, 1, 38)


def aithra_score():
    """Aithra: the City Under the Storm (48 bars at 60 bpm, 3 min 12 s, loops).
    1  bars 0-7    The rain: the low D, the violins' shimmer, the harp's drops; a timpani roll far off.
    2  bars 8-15   The Mantle: the ostinato; the horn on the Watch's first half, the trombone on its second.
    3  bars 16-23  The Anchors: the violas' tremolo over the chords, the cor anglais on the keeper's lament twice; a
                   timpani roll and a cymbal swell, and they stop.
    4  bars 24-31  The sky, remembered: very quiet, B flat, the harp's ripples; the flute on the sky's tune, then the
                   clarinet.
    5  bars 32-43  The Dismantling: the Watch on the violins over everything, the women on the lament, the horns; the one
                   forte at bar 40; a bell on D at bar 42 and the harmony opens to D major.
    6  bars 44-47  The rain again, thinner: the oboe remembering the sky's first bar; into bar 0."""
    score = muse.Score(tempo=TEMPO, title='Physis - Aithra')
    b = ha.Band(score)
    # 1. The rain (bars 0-7).
    rain(b, 0, 8, 0, 121)
    b('Timpani', 20, 0).note(20, 8, 38, tremolo=3)
    b.swell('Timpani', 20, 28, 'crescendo')
    b('Suspended Cymbal', 24, 0).note(24, 8, 60, tremolo=3)
    b.swell('Suspended Cymbal', 24, 32, 'crescendo')
    # 2. The Mantle (bars 8-15).
    ostinato(b, 8, 8, 1)
    b('Contrabasses', 32, 0).note(32, 32, 38)
    ha.line(b, 'Horn in F', 8, WATCH[0:4], 1, shift=-12)
    ha.line(b, 'Trombone', 12, WATCH[4:8], 1, shift=-24)
    # 3. The Anchors (bars 16-23).
    ostinato(b, 16, 8, 1)
    for i, name in enumerate(ANCHOR_CHORDS):
        cb, vc, vla, v2 = CHORD[name]
        at = (16 + i) * 4
        b('Violas', at, 1).note(at, 4, vla, tremolo=3)
        b('Contrabasses', at, 1).note(at, 4, cb)
    ha.line(b, 'English Horn', 16, LAMENT, 2)
    ha.line(b, 'English Horn', 20, LAMENT, 2, shift=-2)
    b('Timpani', 88, 1).note(88, 4, 45, tremolo=3)
    b.swell('Timpani', 88, 92, 'crescendo')
    b('Suspended Cymbal', 86, 0).note(86, 6, 60, tremolo=3)
    b.swell('Suspended Cymbal', 86, 92, 'crescendo')
    # 4. The sky, remembered (bars 24-31).
    for i, name in enumerate(SKY_CHORDS):
        ha.bed(b, 24 + i, 1, name, 0, cellos=i % 2 == 0, basses=i % 4 == 0)
    ha.ripples(b, 24, SKY_CHORDS[:4], 0)
    ha.ripples(b, 28, SKY_CHORDS[4:], 0)
    ha.line(b, 'Flute', 24, SKY, 1)
    ha.line(b, 'Clarinet in B♭', 28, SKY, 0, shift=-12)
    # 5. The Dismantling (bars 32-43).
    for i, name in enumerate(END_CHORDS):
        bar = 32 + i
        ha.bed(b, bar, 1, name, 3 if 38 <= bar < 42 else 2, tremolo=36 <= bar < 42)
    ostinato(b, 32, 8, 2)
    ha.line(b, 'Violins 1', 32, WATCH[0:8], 3, shift=12)
    ha.line(b, 'Women', 34, LAMENT, 2, shift=0)
    ha.line(b, 'Horn in F', 36, LAMENT, 3, shift=-12)
    ha.line(b, 'Trumpet in B♭', 40, SKY[:2], 4, shift=-8)
    b('Timpani', 160, 4).note(160, 1, 38, artic='accent')
    b('Suspended Cymbal', 160, 2).note(160, 4, 60)
    b('Tubular Bells', 168, 2).note(168, 8, (62, 74))
    ha.ripples(b, 42, ('D', 'D'), 1, high=True)
    # 6. The rain again (bars 44-47).
    rain(b, 44, 4, 0, 122)
    ha.line(b, 'Oboe', 44, SKY[:1], 0)
    b('Tubular Bells', 180, 0).note(180, 4, 74)
    return score


def aithra_music(excerpt=None, from_bar=0, profile='MuseSounds'):
    import soundfile
    WORK.mkdir(parents=True, exist_ok=True)
    score = aithra_score()
    assert score.bars() == BARS, score.bars()
    tag = 'Aithra' if profile == 'MuseSounds' else 'Aithra_basic'
    score.write(WORK / (tag + '.musicxml'))
    missing = muse.render(WORK / (tag + '.musicxml'), WORK / (tag + '_raw.wav'), profile=profile, keep_score=WORK / (tag + '.mscz'))
    print('Aithra: %d bars at %d bpm, profile %s; without a sound of the profile: %s' % (score.bars(), score.tempo, profile, missing), flush=True)
    audio, rate = soundfile.read(WORK / (tag + '_raw.wav'), dtype='float32')
    assert rate == RATE and audio.ndim == 2 and audio.shape[1] == 2, (rate, audio.shape)
    beat = 60 / TEMPO
    total = int((BARS * 4 * beat + 8.0) * RATE)
    mix = np.zeros((total, 2))
    mix[:min(total, len(audio))] = audio[:total]
    mix = hall(mix, 4.5, .6 * HALL, 121, 7500)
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
    write('S_Music_Aithra_Excerpt' if excerpt else 'S_Music_Aithra', mix, .9, MUSIC_LUFS)


# ---------------------------------------------------------------- ambience (loops) and the thunder

rng = np.random.default_rng(121)


def gusts(n, seed):
    return np.clip(.35 + .65 * (.5 + .5 * drift(n, 7, seed)) ** 2, 0, 1)


def roll(seconds, seed, crack=True):
    """A thunderclap (stereo, not a loop): a crack of broadband noise, then a roll of low noise in overlapping surges
    that dies away."""
    n = int(seconds * RATE)
    r = np.random.default_rng(seed)
    out = np.zeros((n, 2))
    t = np.arange(n) / RATE
    for ch in range(2):
        low = band(r.normal(size=n), 25, 220)
        surge = np.zeros(n)
        for k in range(9):
            at, width = r.uniform(.0, seconds * .6), r.uniform(.25, .9)
            surge += r.uniform(.4, 1.0) * np.exp(-((t - at) / width) ** 2)
        out[:, ch] = low * surge * np.exp(-t / (seconds * .35))
        if crack:
            snap = band(r.normal(size=n), 300, 6000) * np.exp(-t / .07) * (t < .6)
            out[:, ch] += .8 * snap
    return out / np.abs(out).max()


def amb_aithra(seconds=60):
    """The rain and the wind: steady rain on stone and standing water, heavier in the gusts, a wind from the west in
    the crags, gutters running, and thunder a long way off now and then. It stops when the Mantle opens (AithraHush)."""
    n = int(seconds * RATE)
    g = gusts(n, 1212)
    rain_ = noise_bed(n, 900, 9500, 1211) * (.7 + .3 * g)[:, None]
    patter = noise_bed(n, 2500, 14000, 1213) * (.55 + .45 * g ** 2)[:, None]
    wind = noise_bed(n, 90, 900, 1214) * g[:, None]
    gutter = noise_bed(n, 250, 1800, 1215) * (.6 + .4 * (.5 + .5 * drift(n, 3, 1216)))[:, None]
    far = np.zeros((n, 2))
    for at in (9.0, 31.0, 47.0):
        clap = roll(7.0, int(at * 13), crack=False)
        put(far, clap[:, 0], at, .5, -.4)
        put(far, clap[:, 1], at, .5, .4)
    mix = blend((rain_, -30), (patter, -37), (wind, -34), (gutter, -40), (far, -34))
    write('S_Amb_Aithra', mix, .7, -24)


def amb_mantle(seconds=40):
    """The Mantle's charge, near an Anchor or the Spire: a deep hum with its harmonics a little apart in each ear, a
    hiss of corona, and the snap of small discharges. It stops when the Mantle opens (tag AithraHush)."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    hum = np.zeros((n, 2))
    for h, amp in ((1, 1.0), (2, .5), (3, .28), (5, .12), (7, .06)):
        for ch in range(2):
            f = whole(55.0 * h * (1 + (.002 if ch else -.002)), n)
            hum[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    hum *= (.8 + .2 * np.stack([wobble(n, .25, .5, 1222 + ch) for ch in range(2)], 1))
    corona = noise_bed(n, 3000, 12000, 1221) * (.5 + .5 * (.5 + .5 * drift(n, 9, 1223)))[:, None]
    snaps = np.zeros((n, 2))
    at = rng.uniform(0, 1)
    while at < seconds - 1:
        snap = band(np.random.default_rng(int(at * 1000) + 5).normal(size=int(.02 * RATE)), 1500, 9000) * np.exp(-t_(.02) / .003)
        put(snaps, snap, at, rng.uniform(.08, .25), rng.uniform(-.9, .9))
        at += rng.uniform(.2, 2.2)
    mix = blend((hum, -30), (corona, -40), (ring(snaps, 1.0, .35, 1224, 9000), -34))
    write('S_Amb_Mantle', ring(mix, 2.0, .3, 1229, 5000), .75, -23)


def amb_clear(seconds=40):
    """Afterwards: every roof and leaf dripping, runoff still going down to the Spate, a light wind, and a great deal of
    quiet (tag AithraClearSound: the director fades it in)."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    runoff = noise_bed(n, 300, 4000, 1231) * (.6 + .4 * (.5 + .5 * drift(n, 5, 1232)))[:, None]
    wind = noise_bed(n, 120, 700, 1235) * gusts(n, 1236)[:, None]
    drips = np.zeros((n, 2))
    at = rng.uniform(0, .5)
    while at < seconds - .5:
        f = rng.uniform(900, 2400)
        d = .09
        tt = t_(d)
        drip = np.sin(2 * np.pi * (f + 900 * tt / d) * tt) * np.exp(-tt / .02)
        put(drips, drip, at, rng.uniform(.03, .1), rng.uniform(-.9, .9))
        at += rng.uniform(.06, .5)
    mix = blend((runoff, -40), (ring(drips, 1.4, .45, 1234, 7000), -34), (wind, -42))
    write('S_Amb_Clear', mix, .7, -27)


def thunder():
    """S_Thunder: one clap and its roll, 8 s (not a loop; the director plays it a moment after each flash)."""
    clap = roll(8.0, 1241)
    clap[-RATE:] *= np.linspace(1, 0, RATE)[:, None]
    write('S_Thunder', ring(clap, 2.5, .35, 1242, 5000), .9, -16)


SOUNDS = {'S_Amb_Aithra': amb_aithra, 'S_Amb_Mantle': amb_mantle, 'S_Amb_Clear': amb_clear, 'S_Thunder': thunder}
PARTS = {'amb': ['S_Amb_Aithra', 'S_Amb_Mantle', 'S_Amb_Clear', 'S_Thunder']}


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
    names = [name for part in (args or ['music', 'amb']) for name in (['S_Music_Aithra'] if part == 'music' else PARTS.get(part, [part]))]
    for name in names:
        conclave.reseed(name)
        rng = np.random.default_rng(conclave.zlib.crc32(name.encode()) + 12)
        if name == 'S_Music_Aithra':
            aithra_music(float(options['--excerpt']) if '--excerpt' in options else None, int(options.get('--from-bar', 0)))
        elif name in SOUNDS:
            SOUNDS[name]()
        else:
            sys.exit('unknown part %s; parts: music, amb, %s' % (name, ', '.join(SOUNDS)))
