"""Music and ambience for the Threshold, the Reckoning (level 10).

Run with the Kokoro venv's packages from the project folder (numpy and soundfile: nothing here speaks):
  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_threshold_audio.py [music] [amb] [NAME ...]
--out DIR writes elsewhere; --excerpt SECONDS [--from-bar N] writes only that much (needs --out).

The music is a score for Tools/music/muse.py rendered by MuseScore 4 with Muse Sounds (Halcyon's Band, bed and line, and
its finishing: hall, loop fold, level ride, soft knee, the common loudness). Writes Art/Audio/Threshold/S_Music_Threshold.wav;
it loops without a seam. It is made of the two peoples' own music: Halcyon's Litany, the Just's oath (D Dorian), and
Hesper's chant, the Vigil's one voice, brought down a fifth to D (Aeolian). Apart, then in canon, then together at the
table, ending on an open D with no third: not major, not minor. Some of it.

The beds are synthesised with the Conclave's loop-safe helpers: S_Amb_Threshold the station under the stars, S_Amb_Lines
the two lines of machines holding the station (it stops with the Reckoning: tag ThresholdHush), S_Amb_Ear the Great
Ear's court, listening.
"""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / 'music')]
import build_physis_conclave_audio as conclave  # noqa: E402
import build_physis_halcyon_audio as ha  # noqa: E402
import build_physis_hesper_audio as he  # noqa: E402
import muse  # noqa: E402
from build_physis_center_audio import band, t_  # noqa: E402
from build_physis_conclave_audio import MUSIC_LUFS, blend, drift, fold, hall, noise_bed, put, ride, ring, whole, wobble, write  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / 'Art/Audio/Threshold'
WORK = ROOT / 'Saved/Music'
RATE = 44100
HALL = .55
KNEE = 2.0


def down(theme, steps):
    return tuple(tuple((beat, key - steps, beats) for beat, key, beats in bar) for bar in theme)


LITANY = ha.LITANY                     # the Just: D Dorian, three lines of four bars
CHANT = down(he.CHANT, 7)              # the Vigil: Hesper's chant in D Aeolian, eight bars
ANSWER = down(he.ANSWER, 7)            # the Serene's answer, turned up and left open, four bars
ha.CHORD.update({'Bb': (34, 46, (53, 58), (62, 65)), 'Gm': (43, 50, (58, 62), (67, 70)), 'Dsus2': (38, 50, (57, 64), (69, 74)),
                 'Bm': (35, 47, (54, 62), (66, 71)), 'D5': (38, 45, (57, 62), (69, 74)), 'Dsus': (38, 50, (57, 62), (67, 69))})
CHORD = ha.CHORD
CHANT_CHORDS = ('Dm', 'Am', 'Bb', 'Dm', 'Gm', 'Am', 'Bb', 'Dsus')
TABLE_CHORDS = ('Dm', 'Am', 'F', 'Dm', 'G', 'Dm', 'C', 'Dm', 'D', 'G', 'Bm', 'Dsus2')
TEMPO, BARS = 60, 48


def space(b, bar, bars, level):
    """No sky but the stars: the basses' low D and the cellos' open fifth, very soft."""
    at, beats = bar * 4, bars * 4
    b('Contrabasses', at, level).note(at, beats, 38)
    b('Violoncellos', at, level).note(at, beats, (38, 45))


def stars(b, bar, bars, level, seed, keys=(86, 88, 93, 98)):
    """The glockenspiel's stray high notes, out of time, on the open fifth and the ninth."""
    rng = np.random.default_rng(seed)
    for k in range(bars * 2):
        at = bar * 4 + k * 2 + float(rng.choice((0, .5, 1, 1.5)))
        b('Glockenspiel', at, level).note(at, .5, int(rng.choice(keys)))


def threshold_score():
    """The Threshold: the Table Between (48 bars at 60 bpm, 3 min 12 s, loops).
    1  bars 0-7    Space: the low D and its open fifth, the glockenspiel's stars, the cymbal breathing.
    2  bars 8-15   The two lines, apart: the Litany's first line on the horn, then the chant's first half on the English
                   horn, each over its own harmony, never together; the timpani tapping between them.
    3  bars 16-23  The way in: the trombones on the Litany and the women on the chant, a bar apart and a tone across,
                   the violas in tremolo; a timpani roll and a cymbal swell, and they stop.
    4  bars 24-31  The table: very quiet. The cellos on the Litany's second line, the flute answering with the chant's
                   end, the harp turning each chord over.
    5  bars 32-43  The Reckoning: the violins on the Litany and the women and horns on the chant at once, over a
                   progression that turns to D major at bar 40 for the Serene's answer; the one forte; it ends on an
                   open D with no third.
    6  bars 44-47  Space again: the open fifth, a few stars, the oboe remembering the answer's first bar; into bar 0."""
    score = muse.Score(tempo=TEMPO, title='Physis - The Threshold')
    b = ha.Band(score)
    # 1. Space (bars 0-7).
    space(b, 0, 8, 0)
    stars(b, 0, 8, 0, 101)
    b('Suspended Cymbal', 12, 0).note(12, 12, 60, tremolo=3)
    b.swell('Suspended Cymbal', 12, 24, 'crescendo')
    b('Harp', 28, 0).note(28, 4, (50, 57, 64))
    # 2. The two lines, apart (bars 8-15).
    for i, name in enumerate(ha.LITANY_CHORDS[:4]):
        ha.bed(b, 8 + i, 1, name, 0, basses=i % 2 == 0)
    ha.line(b, 'Horn in F', 8, LITANY[0:4], 1, shift=-12)
    for i, name in enumerate(CHANT_CHORDS[:4]):
        ha.bed(b, 12 + i, 1, name, 0, cellos=False, basses=i % 2 == 0)
    ha.line(b, 'English Horn', 12, CHANT[0:4], 1)
    for bar in range(8, 16):
        b('Timpani', bar * 4 + 3, 0).note(bar * 4 + 3, 1, 38 if bar % 2 else 45)
    # 3. The way in (bars 16-23).
    ha.line(b, 'Trombone', 16, LITANY[0:4], 2, shift=-12)
    ha.line(b, 'Women', 17, CHANT[0:4], 1, shift=2)
    for i in range(8):
        at = (16 + i) * 4
        b('Violas', at, 1).note(at, 4, (57, 62) if i % 2 == 0 else (56, 62), tremolo=3)
    b('Contrabasses', 64, 1).note(64, 32, 38)
    b('Violoncellos', 64, 1).note(64, 32, 50)
    b('Timpani', 80, 1).note(80, 12, 38, tremolo=3)
    b.swell('Timpani', 80, 92, 'crescendo')
    b('Suspended Cymbal', 84, 0).note(84, 8, 60, tremolo=3)
    b.swell('Suspended Cymbal', 84, 92, 'crescendo')
    # 4. The table (bars 24-31).
    ha.line(b, 'Violoncellos', 24, LITANY[4:8], 1, shift=-12)
    ha.line(b, 'Flute', 28, CHANT[4:8], 1, shift=12)
    for i, name in enumerate(('G', 'Dm', 'C', 'Dm', 'Gm', 'Am', 'Bb', 'Dsus')):
        cb, vc, vla, v2 = CHORD[name]
        at = (24 + i) * 4
        b('Violas', at, 0).note(at, 4, vla)
        b('Contrabasses', at, 0).note(at, 4, cb)
    ha.ripples(b, 24, ('G', 'Dm', 'C', 'Dm'), 0)
    ha.ripples(b, 28, ('Gm', 'Am', 'Bb', 'Dsus'), 0)
    # 5. The Reckoning (bars 32-43): both peoples' music at one table.
    for i, name in enumerate(TABLE_CHORDS):
        bar = 32 + i
        ha.bed(b, bar, 1, name, 3 if 36 <= bar < 42 else 2)
    ha.ripples(b, 32, TABLE_CHORDS[:4], 1)
    ha.ripples(b, 40, TABLE_CHORDS[8:12], 2, high=True)
    ha.line(b, 'Violins 1', 32, LITANY[0:8], 3, shift=12)
    ha.line(b, 'Women', 34, CHANT[0:6], 2)
    ha.line(b, 'Horn in F', 36, CHANT[2:6], 3, shift=-12)
    ha.line(b, 'Flute', 40, ANSWER, 3, shift=12)
    ha.line(b, 'Oboe', 40, ANSWER, 2)
    b('Tubular Bells', 160, 2).note(160, 6, (62, 74))
    b('Tubular Bells', 172, 1).note(172, 4, (57, 69))
    b('Timpani', 144, 2).note(144, 1, 38, artic='accent')
    b('Suspended Cymbal', 160, 1).note(160, 4, 60)
    b('Trumpet in B♭', 160, 2).note(160, 8, 74)
    # 6. Space again (bars 44-47).
    space(b, 44, 4, 0)
    ha.line(b, 'Oboe', 44, ANSWER[:1], 0)
    stars(b, 45, 3, 0, 102)
    return score


def threshold_music(excerpt=None, from_bar=0, profile='MuseSounds'):
    import soundfile
    WORK.mkdir(parents=True, exist_ok=True)
    score = threshold_score()
    assert score.bars() == BARS, score.bars()
    tag = 'Threshold' if profile == 'MuseSounds' else 'Threshold_basic'
    score.write(WORK / (tag + '.musicxml'))
    missing = muse.render(WORK / (tag + '.musicxml'), WORK / (tag + '_raw.wav'), profile=profile, keep_score=WORK / (tag + '.mscz'))
    print('Threshold: %d bars at %d bpm, profile %s; without a sound of the profile: %s' % (score.bars(), score.tempo, profile, missing), flush=True)
    audio, rate = soundfile.read(WORK / (tag + '_raw.wav'), dtype='float32')
    assert rate == RATE and audio.ndim == 2 and audio.shape[1] == 2, (rate, audio.shape)
    beat = 60 / TEMPO
    total = int((BARS * 4 * beat + 8.0) * RATE)
    mix = np.zeros((total, 2))
    mix[:min(total, len(audio))] = audio[:total]
    mix = hall(mix, 5.5, .6 * HALL, 101, 7000)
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
    write('S_Music_Threshold_Excerpt' if excerpt else 'S_Music_Threshold', mix, .9, MUSIC_LUFS)


# ---------------------------------------------------------------- ambience (loops)

rng = np.random.default_rng(101)


def ping(seconds, f):
    """A far radio tone: a soft sine with a slow attack and a long fall, a little detuned beat in it."""
    t = t_(seconds)
    env = np.clip(t / .03, 0, 1) * np.exp(-t / (seconds / 3))
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 1.003 * t)) * env


def amb_threshold(seconds=60):
    """The station under the stars: the Envelope's air too thin to move, a deep hum of old plant far underfoot, the
    antenna field ticking as it cools in a shadow, now and then a far radio tone nobody is listening to."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    hum = np.zeros((n, 2))
    for h, amp in ((1, 1.0), (2, .35), (3, .12)):
        for ch in range(2):
            f = whole(48.0 * h * (1 + (.001 if ch else -.001)), n)
            hum[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    air = noise_bed(n, 200, 1800, 1011) * (.4 + .6 * (.5 + .5 * drift(n, 6, 1012)))[:, None]
    ticks = np.zeros((n, 2))
    at = rng.uniform(0, 1)
    while at < seconds - 1:
        tick = band(np.random.default_rng(int(at * 1000)).normal(size=int(.02 * RATE)), 1800, 6000) * np.exp(-t_(.02) / .004)
        put(ticks, tick, at, rng.uniform(.05, .2), rng.uniform(-.9, .9))
        at += rng.uniform(.4, 4.0)
    pings = np.zeros((n, 2))
    at = rng.uniform(2, 6)
    while at < seconds - 4:
        put(pings, ping(rng.uniform(2.0, 3.5), float(rng.choice((587.3, 880.0, 1174.7, 1318.5)))), at, rng.uniform(.03, .08), rng.uniform(-.7, .7))
        at += rng.uniform(6.0, 14.0)
    mix = blend((hum, -40), (air, -38), (ring(ticks, 1.2, .3, 1013, 8000), -38), (ring(pings, 4.0, .5, 1014, 6000), -36))
    write('S_Amb_Threshold', mix, .7, -27)


def amb_lines(seconds=40):
    """The two lines, near: machines that have stood their ground for eleven years. Servos idling and settling, a
    slow amber alarm tone pulsing on one side and the AL's higher chirp answering it on the other, a low motor beat. It
    stops when the Reckoning ends (tag ThresholdHush)."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    motor = np.zeros((n, 2))
    for h, amp in ((1, 1.0), (2, .5), (3.5, .2)):
        for ch in range(2):
            f = whole(36.7 * h * (1 + (.002 if ch else -.002)), n)
            motor[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    motor *= (.7 + .3 * np.stack([wobble(n, .5, .5, 1021 + ch) for ch in range(2)], 1))
    alarm = np.zeros((n, 2))
    for k in range(int(seconds / 4)):
        put(alarm, ping(1.4, 440.0), k * 4.0, .12, -.6)
        put(alarm, ping(.5, 1760.0), k * 4.0 + 2.0, .06, .6)
        put(alarm, ping(.5, 1975.5), k * 4.0 + 2.25, .05, .6)
    servo = np.zeros((n, 2))
    at = rng.uniform(0, 2)
    while at < seconds - 2:
        d = rng.uniform(.3, .9)
        tt = t_(d)
        f = rng.uniform(300, 700) * (1 + .4 * tt / d)
        whine = np.sin(np.cumsum(2 * np.pi * f / RATE)) * np.sin(np.pi * tt / d) ** 2
        put(servo, whine, at, rng.uniform(.03, .08), rng.uniform(-.9, .9))
        at += rng.uniform(1.0, 5.0)
    mix = blend((motor, -30), (ring(alarm, 2.5, .4, 1024, 6000), -34), (servo, -36))
    write('S_Amb_Lines', ring(mix, 2.0, .3, 1029, 4000), .75, -23)


def amb_ear(seconds=60):
    """The Great Ear's court: what the dish hears, faintly, as the observers' speakers once played it: a wide soft hiss
    that is every direction at once, a slow swell of low and high tones in it that never quite make a chord."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    hiss = noise_bed(n, 400, 7000, 1031) * (.6 + .4 * (.5 + .5 * drift(n, 9, 1032)))[:, None]
    tones = np.zeros((n, 2))
    for k, (f, period) in enumerate(((146.8, 23.0), (220.0, 31.0), (329.6, 17.0), (440.0, 37.0), (659.3, 29.0))):
        swell = np.sin(np.pi * ((t / period + k * .37) % 1.0)) ** 4
        for ch in range(2):
            fw = whole(f * (1 + (.0015 if ch else -.0015)), n)
            tones[:, ch] += swell * np.sin(2 * np.pi * fw * t + rng.uniform(0, 6)) * (.9 - .12 * k)
    mix = blend((hiss, -40), (ring(tones, 4.5, .5, 1034, 5000), -33))
    write('S_Amb_Ear', mix, .7, -26)


SOUNDS = {'S_Amb_Threshold': amb_threshold, 'S_Amb_Lines': amb_lines, 'S_Amb_Ear': amb_ear}
PARTS = {'amb': ['S_Amb_Threshold', 'S_Amb_Lines', 'S_Amb_Ear']}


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
    names = [name for part in (args or ['music', 'amb']) for name in (['S_Music_Threshold'] if part == 'music' else PARTS.get(part, [part]))]
    for name in names:
        conclave.reseed(name)
        rng = np.random.default_rng(conclave.zlib.crc32(name.encode()) + 10)
        if name == 'S_Music_Threshold':
            threshold_music(float(options['--excerpt']) if '--excerpt' in options else None, int(options.get('--from-bar', 0)))
        elif name in SOUNDS:
            SOUNDS[name]()
        else:
            sys.exit('unknown part %s; parts: music, amb, %s' % (name, ', '.join(SOUNDS)))
