"""Music, ambience and effects for Asteria, the City of Hidden Stars (level 9, Arche).

Run with the Kokoro venv's packages from the project folder (numpy and soundfile: nothing here speaks):
  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_asteria_audio.py [music] [amb] [sfx] [NAME ...]
--out DIR writes elsewhere; --excerpt SECONDS [--from-bar N] writes only that much (needs --out).

The music is a score for Tools/music/muse.py rendered by MuseScore 4 with Muse Sounds (Halcyon's Band, bed and line, and
its finishing: hall, loop fold, level ride, soft knee, the common loudness). Writes Art/Audio/Asteria/S_Music_Asteria.wav;
it loops without a seam.

The beds and effects are synthesised with the Conclave's loop-safe helpers: S_Amb_Asteria the crater at night,
S_Amb_Shroud the Vigil's engine on the Orrery (it stops with the Averted: tag AsteriaHush), S_Amb_Pools still water,
S_Amb_Within the inside of Caedra's mind; S_Inner (the way into the Night Within).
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
OUT = ROOT / 'Art/Audio/Asteria'
WORK = ROOT / 'Saved/Music'
RATE = 44100
HALL = .6
KNEE = 2.0

# E minor, the counting (Ysel counting the stars aloud to Ithe: each bar climbs, a star at a time, and settles), eight
# bars of (beat, key, beats).
COUNT = (((0, 64, 1), (1, 67, 1), (2, 71, 1), (3, 74, 1)), ((0, 76, 2), (2, 74, 1), (3, 71, 1)),
         ((0, 72, 1), (1, 71, 1), (2, 67, 2)), ((0, 69, 3), (3, 67, 1)),
         ((0, 64, 1), (1, 67, 1), (2, 71, 1), (3, 72, 1)), ((0, 74, 2), (2, 72, 1), (3, 71, 1)),
         ((0, 69, 1), (1, 67, 1), (2, 66, 1), (3, 67, 1)), ((0, 64, 4),))
# The same tune under the stars: E major (G to G sharp, C to C sharp, D to D sharp), its last bar lifted to the fifth.
STARS = tuple(tuple((beat, {67: 68, 72: 73, 74: 75}.get(key, key), beats) for beat, key, beats in bar) for bar in COUNT[:7]) + (((0, 68, 2), (2, 71, 2)),)
MINOR = ('Em', 'C', 'G', 'D', 'Am', 'C', 'B', 'Em')
MAJOR = ('E', 'A', 'E', 'B', 'C#m', 'A', 'B', 'E')
ha.CHORD.update({'B': (35, 47, (54, 59), (63, 66)), 'E': (40, 52, (56, 59), (64, 68)), 'C#m': (37, 49, (56, 61), (64, 68)),
                 'E5': (40, 47, (59, 64), (71, 76))})
CHORD = ha.CHORD
TEMPO, BARS = 60, 56


def shroud(b, bar, bars, level):
    """The Shroud: the basses' low E and the cellos' open fifth, very soft, and the men humming under them."""
    at, beats = bar * 4, bars * 4
    b('Contrabasses', at, level).note(at, beats, 40)
    b('Violoncellos', at, level).note(at, beats, (40, 47))


def twinkle(b, bar, bars, level, seed, keys=(88, 91, 95, 100)):
    """Stars: the glockenspiel's stray high notes, out of time, from the key's tones."""
    rng = np.random.default_rng(seed)
    for k in range(bars * 2):
        at = bar * 4 + k * 2 + float(rng.choice((0, .5, 1, 1.5)))
        b('Glockenspiel', at, level).note(at, .5, int(rng.choice(keys)))


def asteria_score():
    """Asteria: the City of Hidden Stars (56 bars at 60 bpm, 3 min 44 s, loops).
    1  bars 0-7    The Shroud: the basses' low E, the cellos' open fifth, the tam-tam breathing; no stars.
    2  bars 8-19   The counting: the glockenspiel climbs the tune a star at a time over the slow minor progression, the
                   harp turning each chord over; then the flute and the clarinet take it up.
    3  bars 20-27  Umbra: each note of the tune held in the women's voices and the violas' low tremolo; a timpani roll
                   and a cymbal swell, and they stop.
    4  bars 28-35  Sitting with: very quiet. The solo cello plays the counting an octave down.
    5  bars 36-47  The stars: the progression turns major and the tune goes up in the horns and the violins, the harp
                   high, the bells and the glockenspiel everywhere; the one forte in the piece.
    6  bars 48-55  Night again: the open fifth, the oboe remembering the first bar of the major tune, a few stars;
                   into bar 0."""
    score = muse.Score(tempo=TEMPO, title='Physis - Asteria')
    b = ha.Band(score)
    # 1. The Shroud (bars 0-7).
    shroud(b, 0, 8, 0)
    b('Suspended Cymbal', 8, 0).note(8, 8, 60, tremolo=3)
    b.swell('Suspended Cymbal', 8, 16, 'crescendo')
    b('Harp', 24, 0).note(24, 4, (52, 59, 64))
    # 2. The counting (bars 8-19).
    for rep in range(2):
        for i, name in enumerate(MINOR[:4] if rep else MINOR):
            bar = 8 + rep * 8 + i
            if bar < 20:
                ha.bed(b, bar, 1, name, 1, cellos=True, basses=i % 2 == 0)
        ha.ripples(b, 8 + rep * 8, MINOR[:4], 0)
    ha.line(b, 'Glockenspiel', 8, COUNT, 1, slur=False)
    ha.line(b, 'Flute', 16, COUNT[:4], 1, shift=12)
    ha.line(b, 'Clarinet in B♭', 16, COUNT[:4], 1)
    # 3. Umbra (bars 20-27): each note of the tune held where it was.
    for i, row in enumerate(COUNT):
        at = (20 + i) * 4
        b('Women', at, 1).note(at, 4, row[0][1])
        b('Violas', at, 0).note(at, 4, row[0][1] - 12, tremolo=3)
    b('Violoncellos', 80, 0).note(80, 32, 52)
    b('Contrabasses', 80, 0).note(80, 32, 40)
    b('Timpani', 96, 0).note(96, 12, 40, tremolo=3)
    b.swell('Timpani', 96, 108, 'crescendo')
    b('Suspended Cymbal', 100, 0).note(100, 8, 60, tremolo=3)
    b.swell('Suspended Cymbal', 100, 108, 'crescendo')
    # 4. Sitting with (bars 28-35).
    ha.line(b, 'Violoncellos', 28, COUNT, 1, shift=-12)
    for i, name in enumerate(MINOR):
        cb, vc, vla, v2 = CHORD[name]
        at = (28 + i) * 4
        b('Violas', at, 0).note(at, 4, vla)
        b('Contrabasses', at, 0).note(at, 4, cb)
    b('Harp', 140, 0).note(140, 4, (64, 71, 76))
    # 5. The stars (bars 36-47).
    for i in range(12):
        name = MAJOR[i % 8]
        bar = 36 + i
        ha.bed(b, bar, 1, name, 3 if 38 <= bar < 46 else 2)
    ha.ripples(b, 36, MAJOR, 1, high=True)
    ha.ripples(b, 44, MAJOR[:4], 2, high=True)
    ha.line(b, 'Horn in F', 36, STARS, 2, shift=-12)
    ha.line(b, 'Violins 1', 40, STARS, 3, shift=12)
    ha.line(b, 'Women', 40, STARS[:4], 2)
    twinkle(b, 40, 8, 2, 92, (88, 92, 95, 100))
    b('Tubular Bells', 160, 2).note(160, 6, (64, 76))
    b('Tubular Bells', 176, 1).note(176, 6, (59, 71))
    b('Timpani', 160, 2).note(160, 1, 40, artic='accent')
    b('Suspended Cymbal', 160, 1).note(160, 4, 60)
    # 6. Night again (bars 48-55).
    for k, name in enumerate(('E', 'E5', 'E5', 'E5')):
        ha.bed(b, 48 + k * 2, 2, name, 0, basses=k < 2)
    shroud(b, 52, 4, 0)
    ha.line(b, 'Oboe', 50, STARS[:2], 1)
    twinkle(b, 52, 4, 0, 93)
    return score


def asteria_music(excerpt=None, from_bar=0, profile='MuseSounds'):
    import soundfile
    WORK.mkdir(parents=True, exist_ok=True)
    score = asteria_score()
    assert score.bars() == BARS, score.bars()
    tag = 'Asteria' if profile == 'MuseSounds' else 'Asteria_basic'
    score.write(WORK / (tag + '.musicxml'))
    missing = muse.render(WORK / (tag + '.musicxml'), WORK / (tag + '_raw.wav'), profile=profile, keep_score=WORK / (tag + '.mscz'))
    print('Asteria: %d bars at %d bpm, profile %s; without a sound of the profile: %s' % (score.bars(), score.tempo, profile, missing), flush=True)
    audio, rate = soundfile.read(WORK / (tag + '_raw.wav'), dtype='float32')
    assert rate == RATE and audio.ndim == 2 and audio.shape[1] == 2, (rate, audio.shape)
    beat = 60 / TEMPO
    total = int((BARS * 4 * beat + 8.0) * RATE)
    mix = np.zeros((total, 2))
    mix[:min(total, len(audio))] = audio[:total]
    mix = hall(mix, 5.5, .6 * HALL, 91, 7000)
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
    write('S_Music_Asteria_Excerpt' if excerpt else 'S_Music_Asteria', mix, .9, MUSIC_LUFS)


# ---------------------------------------------------------------- ambience (loops) and effects

rng = np.random.default_rng(91)


def chime(seconds, f):
    """A crystal touched by the air: a soft high tone with an inharmonic partial, dying away."""
    t = t_(seconds)
    env = np.exp(-t / (seconds / 4)) * np.clip(t / .004, 0, 1)
    return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / (seconds / 9))) * env


def amb_asteria(seconds=60):
    """The crater at night: a thin cold air moving high over the rim, the crystals on the open ground touched by it now
    and then into a single soft tone, and under everything a deep still hush."""
    n = int(seconds * RATE)
    air = (.5 + .5 * drift(n, 4, 911)) ** 2
    wind = noise_bed(n, 120, 600, 912) * (.3 + .7 * air)[:, None] + noise_bed(n, 1200, 4000, 913) * (.05 + .95 * air ** 2)[:, None] * .25
    tones = np.zeros((n, 2))
    at = rng.uniform(0, 3)
    while at < seconds - 3:
        put(tones, chime(rng.uniform(1.5, 3.0), float(rng.choice((1318.5, 1567.98, 1975.5, 2637.0, 3135.9)))), at, rng.uniform(.04, .16), rng.uniform(-.9, .9))
        at += rng.uniform(2.0, 9.0)
    room = noise_bed(n, 20, 120, 915)
    mix = blend((wind, -32), (ring(tones, 4.0, .5, 916, 9000), -36), (room, -44))
    write('S_Amb_Asteria', ring(mix, 3.0, .25, 919, 5000), .7, -26)


def amb_shroud(seconds=40):
    """The Shroud, near: the Vigil's engine on the Orrery. A very low drone that seems to press down, a slow beat in it,
    and a whisper of rushing air drawn upward, as if the dark were being pulled over the sky. It stops when the Averted
    is sat with (tag AsteriaHush)."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    drone = np.zeros((n, 2))
    for h, amp in ((1, 1.0), (1.5, .45), (2, .4), (3, .15), (4.5, .06)):
        for ch in range(2):
            f = whole(41.2 * h * (1 + (.0014 if ch else -.0014)), n)
            drone[:, ch] += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
    drone *= (.75 + .25 * np.stack([wobble(n, .15, .6, 921 + ch) for ch in range(2)], 1))
    rush = noise_bed(n, 300, 2400, 923) * (.5 + .5 * np.stack([wobble(n, .08, .4, 924 + ch) for ch in range(2)], 1))
    mix = blend((drone, -22), (rush, -34))
    write('S_Amb_Shroud', ring(mix, 3.0, .35, 929, 3000), .75, -21)


def amb_pools(seconds=40):
    """The Moon Pools: still water, a slow lap at the stones, now and then a drop falling into it far off."""
    n = int(seconds * RATE)
    lap = noise_bed(n, 150, 900, 931) * (.3 + .7 * (.5 + .5 * drift(n, 6, 932)) ** 3)[:, None]
    drops = np.zeros((n, 2))
    at = rng.uniform(0, 2)
    while at < seconds - 1:
        t = t_(.25)
        f = rng.uniform(900, 1700) * (1 + 1.5 * t)
        drop = np.sin(np.cumsum(2 * np.pi * f / RATE)) * np.exp(-t / .05)
        put(drops, drop, at, rng.uniform(.05, .2), rng.uniform(-.8, .8))
        at += rng.uniform(1.0, 5.0)
    mix = blend((lap, -34), (ring(drops, 2.0, .45, 934, 7000), -36))
    write('S_Amb_Pools', mix, .7, -27)


def amb_within(seconds=40):
    """Inside Caedra's mind: a reading room at night with the sound turned almost all the way down. A slow count of
    single soft high tones, one every two seconds, a voice too far off to hear counting the stars; the room's hush."""
    n = int(seconds * RATE)
    count = np.zeros((n, 2))
    keys = (1318.5, 1567.98, 1975.5, 2349.3, 2637.0, 2349.3, 1975.5, 1567.98)
    at, k = 0.0, 0
    while at < seconds - 2:
        put(count, chime(1.8, keys[k % len(keys)]), at, .25, .3 * np.sin(k))
        at += 2.0
        k += 1
    hush = noise_bed(n, 80, 500, 941) * .5
    mix = blend((ring(count, 3.0, .45, 944, 6000), -38), (hush, -40))
    write('S_Amb_Within', mix, .7, -27)


def sfx_inner():
    """The way into the Night Within: everything drops away under a long low swell, and at its top a single star."""
    t = t_(6.0)
    swell = np.sin(np.pi * np.clip(t / 5.0, 0, 1)) ** 2
    low = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((82.4, 1.0), (123.5, .5), (164.8, .3))) * swell
    note = chime(2.5, 2637.0)
    star = np.zeros(len(t))
    star[int(3.5 * RATE):int(3.5 * RATE) + len(note)] = note[:len(t) - int(3.5 * RATE)] * .3
    air = band(np.random.default_rng(945).normal(size=len(t)), 100, 1200) * swell * .2
    write('S_Inner', hall(low + star + air, 4.5, .55, 946, 5000), .7)


SOUNDS = {'S_Amb_Asteria': amb_asteria, 'S_Amb_Shroud': amb_shroud, 'S_Amb_Pools': amb_pools, 'S_Amb_Within': amb_within, 'S_Inner': sfx_inner}
PARTS = {'amb': ['S_Amb_Asteria', 'S_Amb_Shroud', 'S_Amb_Pools', 'S_Amb_Within'], 'sfx': ['S_Inner']}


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
    names = [name for part in (args or ['music', 'amb', 'sfx']) for name in (['S_Music_Asteria'] if part == 'music' else PARTS.get(part, [part]))]
    for name in names:
        conclave.reseed(name)
        rng = np.random.default_rng(conclave.zlib.crc32(name.encode()) + 9)
        if name == 'S_Music_Asteria':
            asteria_music(float(options['--excerpt']) if '--excerpt' in options else None, int(options.get('--from-bar', 0)))
        elif name in SOUNDS:
            SOUNDS[name]()
        else:
            sys.exit('unknown part %s; parts: music, amb, sfx, %s' % (name, ', '.join(SOUNDS)))
