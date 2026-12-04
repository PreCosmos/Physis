#!/usr/bin/env python3
"""Cuts the final trailer: picture from Movie Render Queue's frames, the trailer score, voices from the game, captions.

  python3 Tools/trailer/cut_final.py            the full cut at 1080p
  python3 Tools/trailer/cut_final.py --draft    960x540, fast encode, to Saved/Trailer/v2/final_draft.mp4
  python3 Tools/trailer/cut_final.py --audio    only the sound (mix and stems)
  python3 Tools/trailer/cut_final.py --sheet    a contact sheet of the cut (one frame per shot), no video
  python3 Tools/trailer/cut_final.py --no-captions   the same picture without the spoken lines' captions (_clean.mp4)

Needs Pillow, numpy and ffmpeg. Reads:
  Saved/Trailer/v2/frames/SEQ_T2_<Level>/<shot>.NNNN.jpeg   (Tools/trailer/render.sh)
  Saved/Trailer/v2/music/TrailerBody_raw.wav, TrailerCoda_raw.wav   (Tools/trailer/build_trailer_music.py)
  Art/Audio/...                                              (the game's own voices and sounds)
Writes Marketing/Trailer/Physis_Final_Trailer_1080p.mp4, the mix as .wav (16-bit stereo: a 24-bit WAV's extended header
showed as mono in a tool the author used) and _24bit.wav, the stems (_music, _voice, _effects) and the captions as .srt.

The score runs at 80 beats a minute: a bar is 90 frames, a beat 22.5. EDIT below is written in bars so cuts fall on
the music; MARKS are checked against it. The picture is 2.39:1 inside 16:9; spoken lines are captioned in the lower bar.
"""
import pathlib
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools/trailer'))
import shots  # noqa: E402

DRAFT, AUDIO_ONLY, SHEET = '--draft' in sys.argv, '--audio' in sys.argv, '--sheet' in sys.argv
NAME = 'Physis_Final_Trailer_1080p'
OUT_DIR = ROOT / 'Marketing/Trailer'
CAPTIONS = '--no-captions' not in sys.argv
OUT = ROOT / 'Saved/Trailer/v2/final_draft.mp4' if DRAFT else OUT_DIR / (NAME + ('' if CAPTIONS else '_clean') + '.mp4')
FRAMES = ROOT / 'Saved/Trailer/v2/frames'
MUSIC = ROOT / 'Saved/Trailer/v2/music'
AUDIO = ROOT / 'Art/Audio'
FONT = str(ROOT / 'Art/Fonts/P052-Roman.otf')
ITALIC = '/usr/share/fonts/gsfonts/P052-Italic.otf'
if not pathlib.Path(ITALIC).exists():
    ITALIC = FONT
W, H, FPS = 1920, 1080, 30
BAR = round((H - W / 2.39) / 2)          # letterbox bars: 138 px
RATE = 48000
MUSIC_DB, VOICE_DB, EFFECT_DB = -5.5, -16.5, 1.5   # the score against its raw render; a voice's level; a trim on every effect
GOLD = (236, 205, 140)
PALE = (238, 232, 218)


def at(bar, beat=0.0):
    """The frame a bar (from 1) and a beat in it (0..4) start at."""
    return int(round((bar - 1) * 90 + beat * 22.5))


def seconds(frame):
    return frame / FPS


# ---------------------------------------------------------------- the edit
# Rows, in order: ('shot', level, name, frames[, first frame, options]) / ('black', frames[, options]) /
# ('logo', frames) / ('mark', name, bar, beat): a check that the cut has reached that place in the score.
# Options: text (a card over the picture), fade_in, fade_out (frames), dissolve (frames, from the row before),
# to (level, name[, first]): the same move rendered in another state, dissolved to across the row.
from edit_final import EDIT, VOICES, EFFECTS, CARDS, TAGLINE   # noqa: E402


def timeline():
    rows, frame = [], 0
    for row in EDIT:
        if row[0] == 'mark':
            want = at(row[2], row[3] if len(row) > 3 else 0.0)
            if frame != want:
                raise SystemExit('edit: %s is at frame %d, the score has it at %d (%+d)' % (row[1], frame, want, frame - want))
            continue
        kind = row[0]
        if kind == 'shot':
            level, name, count = row[1], row[2], row[3]
            first = row[4] if len(row) > 4 else 0
            opts = row[5] if len(row) > 5 else {}
            rows.append(dict(kind='shot', level=level, name=name, start=frame, count=count, first=first, opts=opts))
        elif kind == 'black':
            rows.append(dict(kind='black', start=frame, count=row[1], opts=row[2] if len(row) > 2 else {}))
            count = row[1]
        elif kind == 'logo':
            rows.append(dict(kind='logo', start=frame, count=row[1], opts=row[2] if len(row) > 2 else {}))
            count = row[1]
        else:
            raise SystemExit('edit: unknown row ' + repr(row))
        frame += count
    return rows, frame


# ---------------------------------------------------------------- picture
def frame_files(level, name):
    files = sorted((FRAMES / ('SEQ_T2_' + level)).glob(name + '.*.jpeg'))
    if not files:
        raise SystemExit('no frames for %s / %s: render %s first' % (level, name, level))
    return files


def text_layer(lines, size, colour, y=None, spacing=0, font=FONT, glow=10, shadow=1.0):
    """Centred lines of text with a soft dark halo, as an RGBA layer the size of the frame."""
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    face = ImageFont.truetype(font, size)
    probe = ImageDraw.Draw(layer)
    heights = [probe.textbbox((0, 0), line, font=face) for line in lines]
    gap = int(size * .55)
    total = sum(b[3] - b[1] for b in heights) + gap * (len(lines) - 1)
    top = (H - total) // 2 - int(size * .1) if y is None else y
    mask = Image.new('L', (W, H), 0)
    places = []
    for line, box in zip(lines, heights):
        width = probe.textlength(line, font=face) + spacing * (len(line) - 1)
        x = (W - width) / 2
        places.append((x, top, line))
        top += box[3] - box[1] + gap
    for x, yy, line in places:
        draw = ImageDraw.Draw(mask)
        if spacing:
            cx = x
            for ch in line:
                draw.text((cx, yy), ch, font=face, fill=255)
                cx += draw.textlength(ch, font=face) + spacing
        else:
            draw.text((x, yy), line, font=face, fill=255)
    if shadow:
        halo = mask.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: min(255, int(v * 2.2 * shadow)))
        layer.paste((0, 0, 0, 255), mask=halo)
    layer.paste(colour + (255,), mask=mask)
    return layer


def logo_layer():
    mark = Image.open(ROOT / 'Art/UI/T_UI_Title.png').convert('RGBA')
    mark = mark.crop(mark.getchannel('A').point(lambda a: 255 if a > 12 else 0).getbbox())
    tall = 560
    mark = mark.resize((round(mark.width * tall / mark.height), tall), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.alpha_composite(mark, ((W - mark.width) // 2, (H - mark.height) // 2 - 50))
    return layer


def over(image, layer, alpha):
    if alpha <= 0:
        return image
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel('A').point(lambda v: int(v * alpha)))
    image.paste(layer, (0, 0), layer)
    return image


class Finish:
    """The picture's finish inside the letterbox: a soft vignette and a little grain, the same for every shot."""

    def __init__(self):
        rows = H - 2 * BAR
        y, x = np.mgrid[0:rows, 0:W].astype(np.float32)
        r = np.hypot((x - W / 2) / (W / 2), (y - rows / 2) / (rows / 2) * .62)
        self.vignette = (1.0 - .2 * np.clip(r - .45, 0, 1) ** 2 * 3.2)[..., None].astype(np.float32)
        rng = np.random.default_rng(7)
        self.grain = [(rng.normal(0, 2.2, (rows, W, 1))).astype(np.float32) for _ in range(6)]
        self.n = 0

    def __call__(self, image):
        box = (0, BAR, W, H - BAR)
        a = np.asarray(image.crop(box), dtype=np.float32)
        a = a * self.vignette + self.grain[self.n % len(self.grain)]
        self.n += 1
        image.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), box)
        return image


def picture(rows, total, captions):
    black = Image.new('RGB', (W, H))
    finish = Finish()
    cards = {}
    caption_layers = {}
    logo = logo_layer()
    tagline = text_layer([TAGLINE], 40, PALE, y=H // 2 + 290, spacing=2, font=ITALIC, shadow=0) if TAGLINE else None
    cache = {}

    def load(level, name, index):
        key = (level, name)
        if key not in cache:
            found = sorted((FRAMES / ('SEQ_T2_' + level)).glob(name + '.*.jpeg'))
            cache[key] = found if (found or SHEET) else frame_files(level, name)
        files = cache[key]
        if not files:      # only in a contact sheet: a shot not rendered yet
            blank = Image.new('RGB', (W, H), (70, 20, 20))
            ImageDraw.Draw(blank).text((60, H // 2), 'NOT RENDERED: ' + name, fill=(255, 255, 255), font=ImageFont.truetype(FONT, 80))
            return blank
        if index >= len(files):
            if not SHEET:
                raise SystemExit('%s / %s has %d frames; the edit wants frame %d' % (level, name, len(files), index))
            index = len(files) - 1
        image = Image.open(files[index]).convert('RGB')
        if image.size != (W, H):
            image = image.resize((W, H), Image.LANCZOS)
        return image

    previous = None
    for r, row in enumerate(rows):
        opts = row['opts']
        for i in range(row['count']):
            n = row['start'] + i
            if row['kind'] == 'shot':
                image = load(row['level'], row['name'], row['first'] + i)
                if 'to' in opts:      # the same move in another state: dissolve across the middle of the row
                    other = load(opts['to'][0], opts['to'][1], (opts['to'][2] if len(opts['to']) > 2 else row['first']) + i)
                    a, b = opts.get('to_span', (.25, .8))
                    k = min(1.0, max(0.0, (i / max(1, row['count'] - 1) - a) / (b - a)))
                    image = Image.blend(image, other, k * k * (3 - 2 * k))
                if opts.get('dissolve') and i < opts['dissolve'] and previous is not None:
                    prow = previous
                    if prow['kind'] == 'shot':
                        tail = load(prow['level'], prow['name'], prow['first'] + prow['count'] + i)
                        image = Image.blend(tail, image, (i + 1) / (opts['dissolve'] + 1))
                image = finish(image)
            else:
                image = black.copy()
            if row['kind'] == 'logo':
                k = min(1.0, (i + 1) / opts.get('in', 24))
                image = over(image, logo, k)
                if tagline is not None and i >= opts.get('tag_at', 60):
                    image = over(image, tagline, min(1.0, (i - opts.get('tag_at', 60) + 1) / 30))
            # cards
            for card in CARDS:
                first, last = card['from'], card['to']
                if first <= n < last:
                    key = card['text']
                    if key not in cards:
                        cards[key] = text_layer(card['text'].split('\n'), card.get('size', 62), card.get('colour', PALE), spacing=card.get('spacing', 3),
                                                y=card.get('y'), shadow=card.get('shadow', 1.0))
                    fade = card.get('fade', 14)
                    image = over(image, cards[key], min(1.0, (n - first + 1) / fade, (last - n) / fade))
            # fades
            level = 1.0
            if opts.get('fade_in'):
                level = min(level, (i + 1) / opts['fade_in'])
            if opts.get('fade_out'):
                level = min(level, (row['count'] - i) / opts['fade_out'])
            if level < 1:
                image = Image.blend(black, image, max(0.0, level))
            if row['kind'] == 'shot':
                draw = ImageDraw.Draw(image)
                draw.rectangle((0, 0, W, BAR - 1), fill=(0, 0, 0))
                draw.rectangle((0, H - BAR, W, H), fill=(0, 0, 0))
            if CAPTIONS:
                for first, last, text in captions:
                    if first <= n < last:
                        if text not in caption_layers:
                            caption_layers[text] = text_layer([text], 40, (214, 208, 196), y=H - BAR + 42, font=ITALIC, shadow=0)
                        image = over(image, caption_layers[text], min(1.0, (n - first + 1) / 6, (last - n) / 8))
            yield image
        previous = row


# ---------------------------------------------------------------- sound
def read(path, start=0.0, length=None):
    """A sound file as float32 stereo at RATE."""
    command = ['ffmpeg', '-loglevel', 'error', '-ss', '%.4f' % start]
    if length is not None:
        command += ['-t', '%.4f' % length]
    command += ['-i', str(path), '-ac', '2', '-ar', str(RATE), '-f', 'f32le', '-']
    raw = subprocess.run(command, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def envelope(mono, window=.02):
    step = int(RATE * window)
    count = len(mono) // step
    return np.sqrt((mono[:count * step].reshape(count, step) ** 2).mean(1) + 1e-12), step


def valley(sound, t, reach=.3):
    """The quietest moment within `reach` seconds of t: where to cut between two sentences."""
    env, step = envelope(sound.mean(1), .01)
    a, b = max(0, int((t - reach) * RATE / step)), min(len(env), int((t + reach) * RATE / step) + 1)
    if b <= a:
        return t
    smooth = np.convolve(env, np.ones(5) / 5, 'same')
    return (a + int(np.argmin(smooth[a:b]))) * step / RATE


def fade(sound, head=.012, tail=.06):
    out = sound.copy()
    a, b = int(head * RATE), int(tail * RATE)
    if a:
        out[:a] *= np.linspace(0, 1, a)[:, None]
    if b:
        out[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5
    return out


def loudness(sound):
    """RMS of the louder half of 50 ms windows, in dB: speech level without its pauses."""
    env, _ = envelope(sound.mean(1), .05)
    loud = np.sort(env)[len(env) // 2:]
    return 20 * np.log10(np.sqrt((loud ** 2).mean()) + 1e-9)


def place(track, sound, start, gain=1.0):
    a = int(round(start * RATE))
    if a < 0:
        sound, a = sound[-a:], 0
    b = min(len(track), a + len(sound))
    if b > a:
        track[a:b] += sound[:b - a] * gain


def db(value):
    return 10 ** (value / 20)


def boom(length=2.6, low=38.0, high=74.0):
    """A soft low impact: a falling sine under a breath of filtered noise."""
    t = np.arange(int(length * RATE)) / RATE
    pitch = low + (high - low) * np.exp(-t * 9)
    body = np.sin(2 * np.pi * np.cumsum(pitch) / RATE) * np.exp(-t * 2.2)
    rng = np.random.default_rng(3)
    noise = rng.normal(0, 1, len(t))
    spectrum = np.fft.rfft(noise)
    freq = np.fft.rfftfreq(len(t), 1 / RATE)
    spectrum *= np.exp(-freq / 160.0)
    air = np.fft.irfft(spectrum, len(t))
    air = air / np.abs(air).max() * np.exp(-t * 5) * .5
    out = (body + air) * (1 - np.exp(-t * 400))
    out = out / np.abs(out).max()
    return np.stack((out, out), 1).astype(np.float32)


def swell(length=2.4, seed=5):
    """A rising breath of air into a cut: noise opened up by a moving low-pass, louder to the end, then stopped."""
    n = int(length * RATE)
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 2), np.float32)
    block = 2048
    for channel in range(2):
        noise = rng.normal(0, 1, n + block)
        acc = np.zeros(n + block)
        window = np.hanning(block)
        for a in range(0, n, block // 2):
            u = a / n
            piece = noise[a:a + block] * window
            spectrum = np.fft.rfft(piece)
            freq = np.fft.rfftfreq(block, 1 / RATE)
            cut = 180 + 5200 * u ** 2.2
            spectrum *= np.exp(-(freq / cut) ** 2) * (freq > 90)
            acc[a:a + block] += np.fft.irfft(spectrum, block)
        t = np.arange(n) / n
        out[:, channel] = acc[:n] * t ** 2.4
    out[-int(.012 * RATE):] *= np.linspace(1, 0, int(.012 * RATE))[:, None]
    return (out / np.abs(out).max()).astype(np.float32)


def flame(length=1.1, seed=11):
    """A breath of fire: a roar of noise, low and wide, that flutters as flame does, struck up fast and let go. The two
    sides are made apart, so it lies across the whole width."""
    n = int(length * RATE)
    rng = np.random.default_rng(seed)
    t = np.arange(n) / RATE
    freq = np.fft.rfftfreq(n, 1 / RATE)
    # most of it between 90 and 900 Hz, falling away above, with a little hiss left
    shape = (freq / 140.0) / (1 + (freq / 140.0) ** 2) * 2 / (1 + (freq / 1400.0) ** 1.5) + 0.04 / (1 + (freq / 6000.0) ** 2)
    shape[freq < 45] = 0
    out = np.zeros((n, 2), np.float32)
    for channel in range(2):
        body = np.fft.irfft(np.fft.rfft(rng.normal(0, 1, n)) * shape, n)
        swell_ = np.convolve(rng.normal(0, 1, n // 480 + 2), np.hanning(9) / np.hanning(9).sum(), 'same')     # its loudness wavers ten times a second or so
        out[:, channel] = body * (1.0 + 0.35 * np.interp(t, np.arange(len(swell_)) / 100.0, swell_ / (np.abs(swell_).max() + 1e-9)))
    out *= (np.minimum(1.0, t / 0.07) * np.minimum(1.0, (length - t) / 0.22) ** 1.2)[:, None]
    return (out / np.abs(out).max()).astype(np.float32)


def repitch(sound_data, pitch):
    """A sound played slower (pitch under 1) or faster, as the game plays one with a pitch: lower and longer, or higher and shorter."""
    if pitch == 1.0:
        return sound_data
    x = np.arange(int(len(sound_data) / pitch)) * pitch
    return np.stack([np.interp(x, np.arange(len(sound_data)), sound_data[:, c]) for c in range(2)], 1).astype(np.float32)


def music_gain(total):
    """The score's level through the trailer, in dB against the raw render: the quiet sections lifted toward the voices
    they sit under, the anthem left alone. Points are (bar, beat, dB); straight lines between them."""
    points = [(1, 0, 11.0), (4, 3, 11.0), (5, 0, 12.0), (8, 3, 11.0), (9, 0, 5.5), (16, 2, 5.5), (17, 0, 9.0), (20, 0, 9.0), (20, 3.5, 6.0),
              (21, 0, 4.5), (28, 3.5, 4.5), (29, 0, 4.0), (37, 0, 4.0)]
    times = [at(b, k) / FPS for b, k, _ in points]
    values = [v for _, _, v in points]
    t = np.arange(total) / RATE
    return db(np.interp(t, times, values)).astype(np.float32)


def sound(total_frames):
    total = int(total_frames / FPS * RATE)
    music, voice, effects = (np.zeros((total, 2), np.float32) for _ in range(3))
    # The score: the body from the first frame; three seconds of nothing after bar 36; the coda.
    body = read(MUSIC / 'TrailerBody_raw.wav')
    body = body[:min(len(body), total)]
    body *= music_gain(len(body))[:, None]
    place(music, body, 0.0, db(MUSIC_DB))
    coda = read(MUSIC / 'TrailerCoda_raw.wav')
    place(music, fade(coda, .0, 2.5), at(38) / FPS, db(MUSIC_DB + 3.0))
    captions, srt = [], []
    for line in VOICES:
        clip = read(AUDIO / line['file'])
        a = valley(clip, line['from'], line.get('reach', .25)) if line.get('from') else 0.0
        b = valley(clip, line['to'], line.get('reach', .25)) if line.get('to') else len(clip) / RATE
        clip = fade(clip[int(a * RATE):int(b * RATE)], .012, line.get('tail', .12))
        clip *= db(VOICE_DB - loudness(clip) + line.get('gain', 0.0))
        start = at(*line['at']) / FPS + line.get('shift', 0.0)
        place(voice, clip, start)
        first, last = int(round(start * FPS)), int(round((start + len(clip) / RATE) * FPS)) + 6
        parts = line['text'] if isinstance(line['text'], (list, tuple)) else [line['text']]
        weights = [len(p) for p in parts]
        cursor = first
        for part, weight in zip(parts, weights):
            span = int(round((last - first) * weight / sum(weights)))
            captions.append((cursor, cursor + span, part))
            srt.append((cursor / FPS, (cursor + span) / FPS, part))
            cursor += span
        print('  voice %-9s %.2f-%.2f s of its file, at %.2f s for %.2f s' % (line['who'], a, b, start, len(clip) / RATE))
    for item in EFFECTS:
        if item['file'] == 'boom':
            clip = boom()
        elif item['file'] == 'swell':
            clip = swell(item.get('length', 2.4))
        elif item['file'] == 'flame':
            clip = flame(item.get('length', 1.1))
        else:
            clip = repitch(read(AUDIO / item['file'], item.get('from', 0.0), item.get('length')), item.get('pitch', 1.0))
            clip = fade(clip, item.get('head', .01), item.get('tail', .3))
        peak = np.abs(clip).max() + 1e-9
        start = at(*item['at']) / FPS + item.get('shift', 0.0)
        if item['file'] == 'swell':
            start -= len(clip) / RATE      # a swell ends on its mark
        place(effects, clip / peak, start, db(item.get('level', -12.0) + EFFECT_DB))
    # The score steps back under a voice.
    env, step = envelope(voice.mean(1), .02)
    active = (env > db(-42)).astype(np.float32)
    held = np.convolve(active, np.ones(14) / 14, 'same')                     # 0.28 s: bridges the gaps between words
    held = np.clip(np.convolve(held, np.ones(22) / 22, 'same') * 1.6, 0, 1)   # and eases in and out over 0.4 s
    duck = np.interp(np.arange(total), np.arange(len(held)) * step + step / 2, held).astype(np.float32)
    # ... by 4 dB while it is quiet, 7 dB once the anthem has begun.
    depth = np.where(np.arange(total) / RATE < at(21) / FPS, 4.0, 7.0).astype(np.float32)
    music *= db(-depth * duck)[:, None]
    end = np.ones(total, np.float32)
    tail = int(1.2 * RATE)
    end[-tail:] = np.linspace(1, 0, tail) ** 1.5
    stems = {'music': music * end[:, None], 'voice': voice * end[:, None], 'effects': effects * end[:, None]}
    mix = stems['music'] + stems['voice'] + stems['effects']
    # One fixed gain for the whole, then a look-ahead limiter for the few peaks over the ceiling (ffmpeg's, as the
    # game's own music is finished): no loudness-chasing, so the quiet opening stays quiet.
    limited = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-',
                              '-af', 'alimiter=limit=0.89:attack=5:release=120:level=false', '-f', 'f32le', '-'],
                             input=mix.astype('<f4').tobytes(), capture_output=True).stdout
    mix = np.frombuffer(limited, dtype='<f4').reshape(-1, 2).copy()
    for key in stems:
        stems[key] = np.clip(stems[key], -1, 1)
    return mix.astype(np.float32), stems, captions, srt


def write_wav(path, sound_data):
    data = (np.clip(sound_data, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(data.tobytes())


def write_float(path, sound_data):
    """24-bit, through ffmpeg (the extended WAV header some tools read as mono is avoided for the 16-bit file)."""
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', str(path)],
                   input=np.clip(sound_data, -1, 1).astype('<f4').tobytes(), check=True)


def stamp(t):
    ms = int(round(t * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def main():
    rows, total = timeline()
    print('cut: %d frames, %.2f s, %d rows' % (total, total / FPS, len(rows)))
    if total / FPS > 120.0:
        raise SystemExit('the cut runs %.2f s: over two minutes' % (total / FPS))
    mix, stems, captions, srt = sound(total)
    work = ROOT / 'Saved/Trailer/v2'
    target = work if DRAFT or AUDIO_ONLY or SHEET else OUT_DIR
    base = 'final_draft' if target == work else NAME
    write_wav(target / (base + '.wav'), mix)
    if target == OUT_DIR:
        write_float(target / (base + '_24bit.wav'), mix)
        for key, data in stems.items():
            write_wav(target / ('%s_%s.wav' % (base, key)), data)
    (target / (base + '.srt')).write_text(''.join('%d\n%s --> %s\n%s\n\n' % (k + 1, stamp(a), stamp(b), text) for k, (a, b, text) in enumerate(srt)))
    seen = subprocess.run(['ffmpeg', '-i', str(target / (base + '.wav')), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = seen[seen.rfind('Summary:'):]
    print('  sound:', ' '.join(tail.split())[:260])
    if AUDIO_ONLY:
        return
    if SHEET:
        frames = picture(rows, total, captions)
        wanted = {row['start'] + row['count'] // 2: row for row in rows}
        thumbs = []
        for n, image in enumerate(frames):
            if n in wanted:
                thumb = image.resize((480, 270), Image.BILINEAR)
                ImageDraw.Draw(thumb).text((6, 4), '%.1fs %s' % (wanted[n]['start'] / FPS, wanted[n].get('name', wanted[n]['kind'])), fill=(255, 255, 0), font=ImageFont.truetype(FONT, 20))
                thumbs.append(thumb)
        cols = 6
        sheet = Image.new('RGB', (480 * cols, 270 * ((len(thumbs) + cols - 1) // cols)))
        for k, thumb in enumerate(thumbs):
            sheet.paste(thumb, (480 * (k % cols), 270 * (k // cols)))
        sheet.save(work / 'final_sheet.jpg', quality=88)
        print('sheet', work / 'final_sheet.jpg', len(thumbs), 'shots')
        return
    size = (960, 540) if DRAFT else (W, H)
    video = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23'] if DRAFT else \
            ['-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-tune', 'film', '-crf', '16', '-maxrate', '20M', '-bufsize', '30M']
    command = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', str(FPS), '-i', '-',
               '-i', str(target / (base + '.wav')), '-map', '0:v', '-map', '1:a', '-t', '%.3f' % (total / FPS)] + video + \
              ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
               '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709',
               '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', str(OUT)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
    for n, image in enumerate(picture(rows, total, captions)):
        if DRAFT:
            image = image.resize(size, Image.BILINEAR)
        encoder.stdin.write(image.tobytes())
        if n % 450 == 0:
            print('  frame', n, 'of', total, flush=True)
    encoder.stdin.close()
    if encoder.wait() != 0:
        raise SystemExit('the encoder failed')
    print('wrote', OUT)


if __name__ == '__main__':
    main()
