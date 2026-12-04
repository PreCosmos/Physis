"""Music and ambience for Ardent, the Burning Plain (level 11).

Run with the Kokoro venv's packages from the project folder (numpy and soundfile: nothing here speaks):
  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_ardent_audio.py [music] [amb] [NAME ...]
--out DIR writes elsewhere; --excerpt SECONDS [--from-bar N] writes only that much (needs --out).

The music is a score for Tools/music/muse.py rendered by MuseScore 4 with Muse Sounds (Halcyon's Band, bed and line, and
its finishing: hall, loop fold, level ride, soft knee, the common loudness). Writes Art/Audio/Ardent/S_Music_Ardent.wav;
it loops without a seam. It is the Just's own music again: Halcyon's Litany, their oath, now in A, over a grinding
Phrygian ostinato for the Kiln (A, A, A, B flat); an English horn's lament for what the Kiln used up; a sudden memory
of the lake in F major on the flute and harp; and at the end the Litany against everything at once, a bell on A, and the
harmony opening to A major as the Kiln stops.

The beds are synthesised with the Conclave's loop-safe helpers: S_Amb_Ardent the basin at noon, S_Amb_Kiln the Kiln and its
Draws (it stops with the Kiln: tag ArdentHush), S_Amb_Water the water welling up through the salt afterwards (tag
ArdentWater: the director fades it in).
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
OUT = ROOT / 'Art/Audio/Ardent'
WORK = ROOT / 'Saved/Music'
RATE = 44100
HALL = .5
KNEE = 2.0


def shift(theme, steps):
    return tuple(tuple((beat, key + steps, beats) for beat, key, beats in bar) for bar in theme)


LITANY = shift(ha.LITANY, -5)          # the Just's oath, D Dorian brought to A Dorian
LAMENT = (((0, 69, 2), (2, 70, 1), (3, 72, 1)), ((0, 70, 3), (3, 69, 1)), ((0, 67, 1), (1, 69, 1), (2, 70, 1.5), (3.5, 69, .5)), ((0, 69, 4),))
LAKE = (((0, 72, 1), (1, 74, 1), (2, 77, 2)), ((0, 76, 1), (1, 74, 1), (2, 72, 2)), ((0, 69, 1), (1, 72, 1), (2, 74, 1), (3, 72, 1)), ((0, 77, 4),))
ha.CHORD.update({'A5': (45, 52, (57, 64), (69, 76)), 'Bb': (34, 46, (53, 58), (62, 65)), 'E': (40, 52, (56, 59), (64, 68)),
                 'Esus': (40, 52, (57, 59), (64, 69)), 'Fmaj7': (41, 53, (57, 64), (65, 69))})
CHORD = ha.CHORD
DRAW_CHORDS = ('Am', 'Bb', 'Am', 'Esus', 'Am', 'Bb', 'Dm', 'E')
LAKE_CHORDS = ('F', 'C', 'Dm', 'F', 'Bb', 'F', 'Dm', 'C')
END_CHORDS = ('Am', 'Bb', 'Am', 'F', 'G', 'Am', 'Bb', 'E', 'Am', 'F', 'Esus', 'A')
TEMPO, BARS = 66, 48


def noon(b, bar, bars, level, seed):
    """Noon: the basses' low A, the first violins' high open fifth in tremolo like heat over the salt, and the
    glockenspiel's glints off the mirrors, out of time."""
    at, beats = bar * 4, bars * 4
    b('Contrabasses', at, level).note(at, beats, 45)
    b('Violins 1', at, level).note(at, beats, (81, 88), tremolo=3)
    rng = np.random.default_rng(seed)
    for k in range(bars * 2):
        t = bar * 4 + k * 2 + float(rng.choice((0, .5, 1, 1.5)))
        b('Glockenspiel', t, level).note(t, .5, int(rng.choice((93, 100, 105, 88))))


def ostinato(b, bar, bars, level):
    """The Kiln: the cellos grinding A, A, A, B flat in quarters, the timpani on every downbeat."""
    for k in range(bars):
        at = (bar + k) * 4
        for q, key in enumerate((45, 45, 45, 46)):
            b('Violoncellos', at + q, level).note(at + q, 1, key, artic='accent' if q == 0 else None)
        b('Timpani', at, level).note(at, 1, 45)


def ardent_score():
    """Ardent: the Burning Plain (48 bars at 66 bpm, 2 min 55 s, loops).
    1  bars 0-7    Noon: the low A, the violins' heat, the glints; the cymbal breathing.
    2  bars 8-15   The Kiln: the ostinato; the horn on the Litany's first line, the trombone on its second.
    3  bars 16-23  The Draws: the violas' tremolo over the Phrygian chords, the English horn's lament twice; a timpani roll
                   and a cymbal swell, and they stop.
    4  bars 24-31  The lake: very quiet, F major, the harp's water; the flute on the lake's tune, then the clarinet.
    5  bars 32-43  The Dismantling: the Litany on the violins over everything, the women, the horns on the lament; the one
                   forte at bar 40; a bell on A at bar 42 and the harmony opens to A major.
    6  bars 44-47  Noon again: the heat, the low A, the oboe remembering the lake's first bar; into bar 0."""
    score = muse.Score(tempo=TEMPO, title='Physis - Ardent')
    b = ha.Band(score)
    # 1. Noon (bars 0-7).
    noon(b, 0, 8, 0, 111)
    b('Suspended Cymbal', 8, 0).note(8, 16, 60, tremolo=3)
    b.swell('Suspended Cymbal', 8, 24, 'crescendo')
    b('Harp', 28, 0).note(28, 4, (45, 52, 57))
    # 2. The Kiln (bars 8-15).
    ostinato(b, 8, 8, 1)
    b('Contrabasses', 32, 0).note(32, 32, 45)
    ha.line(b, 'Horn in F', 8, LITANY[0:4], 1, shift=-12)
    ha.line(b, 'Trombone', 12, LITANY[4:8], 1, shift=-24)
    # 3. The Draws (bars 16-23).
    ostinato(b, 16, 8, 1)
    for i, name in enumerate(DRAW_CHORDS):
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
    # 4. The lake (bars 24-31).
    for i, name in enumerate(LAKE_CHORDS):
        ha.bed(b, 24 + i, 1, name, 0, cellos=i % 2 == 0, basses=i % 4 == 0)
    ha.ripples(b, 24, LAKE_CHORDS[:4], 0)
    ha.ripples(b, 28, LAKE_CHORDS[4:], 0)
    ha.line(b, 'Flute', 24, LAKE, 1)
    ha.line(b, 'Clarinet in B♭', 28, LAKE, 0, shift=-12)
    # 5. The Dismantling (bars 32-43).
    for i, name in enumerate(END_CHORDS):
        bar = 32 + i
        ha.bed(b, bar, 1, name, 3 if 38 <= bar < 42 else 2, tremolo=36 <= bar < 42)
    ostinato(b, 32, 8, 2)
    ha.line(b, 'Violins 1', 32, LITANY[0:8], 3, shift=12)
    ha.line(b, 'Women', 34, LAMENT, 2, shift=0)
    ha.line(b, 'Horn in F', 36, LAMENT, 3, shift=-12)
    ha.line(b, 'Trumpet in B♭', 40, LAKE[:2], 4, shift=-3)
    b('Timpani', 160, 4).note(160, 1, 45, artic='accent')
    b('Suspended Cymbal', 160, 2).note(160, 4, 60)
    b('Tubular Bells', 168, 2).note(168, 8, (57, 69))
    ha.ripples(b, 42, ('A', 'A'), 1, high=True)
    # 6. Noon again (bars 44-47).
    noon(b, 44, 4, 0, 112)
    ha.line(b, 'Oboe', 44, LAKE[:1], 0)
    b('Tubular Bells', 180, 0).note(180, 4, 69)
    return score


def ardent_music(excerpt=None, from_bar=0, profile='MuseSounds'):
    import soundfile
    WORK.mkdir(parents=True, exist_ok=True)
    score = ardent_score()
    assert score.bars() == BARS, score.bars()
    tag = 'Ardent' if profile == 'MuseSounds' else 'Ardent_basic'
    score.write(WORK / (tag + '.musicxml'))
    missing = muse.render(WORK / (tag + '.musicxml'), WORK / (tag + '_raw.wav'), profile=profile, keep_score=WORK / (tag + '.mscz'))
    print('Ardent: %d bars at %d bpm, profile %s; without a sound of the profile: %s' % (score.bars(), score.tempo, profile, missing), flush=True)
    audio, rate = soundfile.read(WORK / (tag + '_raw.wav'), dtype='float32')
    assert rate == RATE and audio.ndim == 2 and audio.shape[1] == 2, (rate, audio.shape)
    beat = 60 / TEMPO
    total = int((BARS * 4 * beat + 8.0) * RATE)
    mix = np.zeros((total, 2))
    mix[:min(total, len(audio))] = audio[:total]
    mix = hall(mix, 4.5, .6 * HALL, 111, 7500)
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
    write('S_Music_Ardent_Excerpt' if excerpt else 'S_Music_Ardent', mix, .9, MUSIC_LUFS)


# ---------------------------------------------------------------- ambience (loops)

rng = np.random.default_rng(111)


def gusts(n, seed):
    return np.clip(.35 + .65 * (.5 + .5 * drift(n, 7, seed)) ** 2, 0, 1)


def cicadas(n, seed):
    """A desert cicada chorus: a band of buzz near 5 kHz, pulsed at 90 to 120 Hz, swelling and falling in long waves."""
    out = np.zeros((n, 2))
    t = np.arange(n) / RATE
    r = np.random.default_rng(seed)
    for k in range(4):
        rate_ = r.uniform(90, 120)
        pulse = (.5 + .5 * np.sin(2 * np.pi * rate_ * t)) ** 6
        carrier = band(r.normal(size=n), 4200 + 400 * k, 6400 + 300 * k)
        wave = np.sin(np.pi * ((t / r.uniform(9, 17) + r.uniform(0, 1)) % 1.0)) ** 3
        pan = r.uniform(-.8, .8)
        sig = carrier * pulse * wave
        out[:, 0] += sig * (1 - pan) * .5
        out[:, 1] += sig * (1 + pan) * .5
    return out


def amb_ardent(seconds=60):
    """The basin at noon: a hot dry wind in gusts through the scrub, the cicadas, the heliostats' drives ticking now and
    then as the field follows the sun, far off a loose sheet of corrugated iron knocking."""
    n = int(seconds * RATE)
    wind = noise_bed(n, 120, 2600, 1111) * gusts(n, 1112)[:, None]
    hiss = noise_bed(n, 2500, 9000, 1113) * (gusts(n, 1112) ** 2)[:, None]
    ticks = np.zeros((n, 2))
    at = rng.uniform(0, 1)
    while at < seconds - 1:
        tick = band(np.random.default_rng(int(at * 1000)).normal(size=int(.015 * RATE)), 2000, 7000) * np.exp(-t_(.015) / .003)
        put(ticks, tick, at, rng.uniform(.04, .12), rng.uniform(-.9, .9))
        at += rng.uniform(.8, 5.0)
    knock = np.zeros((n, 2))
    at = rng.uniform(3, 8)
    while at < seconds - 2:
        hit = band(np.random.default_rng(int(at * 77)).normal(size=int(.25 * RATE)), 90, 900) * np.exp(-t_(.25) / .05)
        put(knock, hit, at, rng.uniform(.1, .25), -.6)
        at += rng.uniform(5.0, 13.0)
    mix = blend((wind, -34), (hiss, -44), (cicadas(n, 1114), -40), (ring(ticks, 1.0, .3, 1115, 8000), -40), (ring(knock, 2.5, .4, 1116, 3000), -40))
    write('S_Amb_Ardent', mix, .7, -26)


def amb_kiln(seconds=40):
    """The Kiln, near: the Forge's roar under the beam, the plant's deep hum, the Draws pumping two seconds a stroke far
    underfoot, metal ticking in the heat. It stops when the Kiln stops (tag ArdentHush)."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    hum = np.zeros((n, 2))
    for h, amp in ((1, 1.0), (2, .45), (3, .2), (5, .08)):
        for ch in range(2):
            f = whole(50.0 * h * (1 + (.0015 if ch else -.0015)), n)
            hum[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    roar = noise_bed(n, 40, 700, 1121) * (.75 + .25 * np.stack([wobble(n, .3, .4, 1122 + ch) for ch in range(2)], 1))
    pump = np.zeros((n, 2))
    for k in range(int(seconds / 2.0)):
        stroke = band(np.random.default_rng(k).normal(size=int(.6 * RATE)), 30, 160) * np.sin(np.pi * t_(.6) / .6) ** 2
        put(pump, stroke, k * 2.0, .5, 0.0)
    ticks = np.zeros((n, 2))
    at = rng.uniform(0, 1)
    while at < seconds - 1:
        tick = band(np.random.default_rng(int(at * 1000) + 5).normal(size=int(.03 * RATE)), 900, 5000) * np.exp(-t_(.03) / .006)
        put(ticks, tick, at, rng.uniform(.05, .15), rng.uniform(-.9, .9))
        at += rng.uniform(.5, 3.0)
    mix = blend((hum, -32), (roar, -30), (pump, -30), (ring(ticks, 1.5, .4, 1123, 6000), -38))
    write('S_Amb_Kiln', ring(mix, 2.2, .3, 1129, 4000), .75, -22)


def amb_water(seconds=40):
    """The water coming back: a wide soft trickle welling up through the salt everywhere at once, small clear drips and
    the faint lap of a sheet of water a hand deep moving in the wind (tag ArdentWater: the director fades it in)."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    welling = noise_bed(n, 300, 5000, 1131) * (.6 + .4 * (.5 + .5 * drift(n, 5, 1132)))[:, None]
    drips = np.zeros((n, 2))
    at = rng.uniform(0, .5)
    while at < seconds - .5:
        f = rng.uniform(900, 2200)
        d = .09
        tt = t_(d)
        drip = np.sin(2 * np.pi * (f + 900 * tt / d) * tt) * np.exp(-tt / .02)
        put(drips, drip, at, rng.uniform(.03, .09), rng.uniform(-.9, .9))
        at += rng.uniform(.08, .6)
    lap = noise_bed(n, 80, 600, 1133) * (np.sin(np.pi * ((t / 3.1) % 1.0)) ** 2)[:, None]
    mix = blend((welling, -38), (ring(drips, 1.2, .4, 1134, 7000), -36), (lap, -36))
    write('S_Amb_Water', mix, .7, -27)


SOUNDS = {'S_Amb_Ardent': amb_ardent, 'S_Amb_Kiln': amb_kiln, 'S_Amb_Water': amb_water}
PARTS = {'amb': ['S_Amb_Ardent', 'S_Amb_Kiln', 'S_Amb_Water']}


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
    names = [name for part in (args or ['music', 'amb']) for name in (['S_Music_Ardent'] if part == 'music' else PARTS.get(part, [part]))]
    for name in names:
        conclave.reseed(name)
        rng = np.random.default_rng(conclave.zlib.crc32(name.encode()) + 11)
        if name == 'S_Music_Ardent':
            ardent_music(float(options['--excerpt']) if '--excerpt' in options else None, int(options.get('--from-bar', 0)))
        elif name in SOUNDS:
            SOUNDS[name]()
        else:
            sys.exit('unknown part %s; parts: music, amb, %s' % (name, ', '.join(SOUNDS)))
