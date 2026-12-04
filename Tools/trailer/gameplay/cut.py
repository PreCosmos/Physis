#!/usr/bin/env python3
"""cut.py [--draft] [--audio] [--sheet] : cuts the gameplay trailer from the recorded takes (edit.py says how).

Every picture is a frame of real play as rec.py took it (1920x1080, 60 a second, the HUD on), and under each clip
lies the sound the game made over those same frames; the score is the game's combat music. Nothing is drawn over the
play but the captions and the last card. Cuts fall on the music's beats (edit.py counts in beats).

  python3 Tools/trailer/gameplay/cut.py            Marketing/Trailer/Physis_Gameplay_Trailer_1080p60.mp4 and its sound
  --draft    960x540, fast, into Saved/Trailer/gameplay/     --audio   the sound only     --sheet   one picture a row
"""
import json
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
_argv, sys.argv = sys.argv, sys.argv[:1]          # cut_final reads its own flags when it is loaded
import cut_final as cf  # noqa: E402  (text, logo, sound helpers; RATE 48000)
sys.argv = _argv
import edit  # noqa: E402

DRAFT, AUDIO_ONLY, SHEET = '--draft' in sys.argv, '--audio' in sys.argv, '--sheet' in sys.argv
W, H, FPS, RATE = 1920, 1080, edit.FPS, cf.RATE
TAKES = ROOT / 'Saved/Trailer/gameplay/takes'
WORK = ROOT / 'Saved/Trailer/gameplay'
OUT_DIR = ROOT / 'Marketing/Trailer'
NAME = 'Physis_Gameplay_Trailer_1080p60'
BEAT = 60.0 / edit.BPM * FPS                      # frames


def at(beat):
    return int(round(beat * BEAT))


def timeline():
    rows, beat = [], 0.0
    for row in edit.ROWS:
        kind = row[0]
        opts = dict(row[-1]) if isinstance(row[-1], dict) else {}
        beats = row[3] if kind == 'clip' else row[1]
        start, end = at(beat), at(beat + beats)
        entry = {'kind': kind, 'start': start, 'count': end - start, 'beat': beat, 'beats': beats, 'opts': opts}
        if kind == 'clip':
            entry.update(take=row[1], first=row[2])
            folder = TAKES / entry['take']
            have = len(list(folder.glob('[0-9]*.png')))
            if entry['first'] + entry['count'] > have and not (SHEET or AUDIO_ONLY):
                raise SystemExit('%s has %d pictures; the edit wants %d to %d' % (entry['take'], have, entry['first'], entry['first'] + entry['count']))
        rows.append(entry)
        beat += beats
    return rows, at(beat)


def caption_layer(text, sub=None):
    """A caption over the play: lower left, where the HUD draws nothing."""
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    face = ImageFont.truetype(cf.FONT, 58)
    small = ImageFont.truetype(cf.ITALIC, 34)
    x, y = 96, H - 236
    mask = Image.new('L', (W, H), 0)
    draw = ImageDraw.Draw(mask)
    cx = x
    for ch in text.upper():
        draw.text((cx, y), ch, font=face, fill=255)
        cx += draw.textlength(ch, font=face) + 5
    width = cx - x
    draw.rectangle((x, y - 22, x + min(width, 220), y - 19), fill=255)
    if sub:
        draw.text((x + 2, y + 84), sub, font=small, fill=235)
    band = Image.new('L', (W, H), 0)                      # a soft dark band under the words, so they read on any ground
    ImageDraw.Draw(band).rectangle((0, y - 70, int(width + x + 260), y + (150 if sub else 100)), fill=150)
    band = band.filter(ImageFilter.GaussianBlur(60))
    layer.paste((0, 0, 0, 255), mask=band)
    halo = mask.filter(ImageFilter.GaussianBlur(7)).point(lambda v: min(255, int(v * 2.0)))
    layer.paste((0, 0, 0, 255), mask=halo)
    layer.paste(cf.GOLD + (255,), mask=mask)
    return layer


def frame_path(take, index):
    return TAKES / take / ('%05d.png' % index)


def picture(rows, total):
    black = Image.new('RGB', (W, H))
    logo = cf.logo_layer()
    tagline = cf.text_layer([edit.TAGLINE], 40, cf.PALE, y=H // 2 + 290, spacing=2, font=cf.ITALIC, shadow=0)
    layers = {}
    for row in rows:
        opts = row['opts']
        for i in range(row['count']):
            n = row['start'] + i
            if row['kind'] == 'clip':
                path = frame_path(row['take'], row['first'] + i)
                image = Image.open(path).convert('RGB') if path.exists() else Image.new('RGB', (W, H), (70, 20, 20))
                if image.size != (W, H):
                    image = image.resize((W, H), Image.LANCZOS)
            else:
                image = black.copy()
            if row['kind'] == 'title':
                image = cf.over(image, logo, min(1.0, (i + 1) / opts.get('in', 30)))
                tag_at = opts.get('tag_at', 70)
                if i >= tag_at:
                    image = cf.over(image, tagline, min(1.0, (i - tag_at + 1) / 36))
            level = 1.0
            if opts.get('fade_in'):
                level = min(level, (i + 1) / opts['fade_in'])
            if opts.get('fade_out'):
                level = min(level, (row['count'] - i) / opts['fade_out'])
            if level < 1:
                image = Image.blend(black, image, max(0.0, level))
            for first, last, text, sub in CAPTIONS:
                if first <= n < last:
                    if text not in layers:
                        layers[text] = caption_layer(text, sub)
                    image = cf.over(image, layers[text], min(1.0, (n - first + 1) / 10, (last - n) / 12))
            yield image


def captions(rows):
    out = []
    for row in rows:
        text = row['opts'].get('caption')
        if text:
            length = at(row['beat'] + row['opts'].get('caption_beats', min(row['beats'], 4))) - row['start']
            out.append((row['start'] + 6, row['start'] + length - 4, text, row['opts'].get('sub')))
    return out


def loop(sound, length):
    """A piece of music repeated to a length: the game's own loop, joined where the game joins it."""
    reps = int(np.ceil(length / len(sound)))
    return np.concatenate([sound] * reps)[:length]


def sound(rows, total_frames):
    total = int(total_frames / FPS * RATE)
    music, game, extra = (np.zeros((total, 2), np.float32) for _ in range(3))
    score = cf.read(ROOT / 'Art/Audio' / edit.MUSIC)
    music[:] = loop(score, total) * cf.db(edit.MUSIC_DB)
    cache = {}
    for row in rows:
        if row['kind'] != 'clip':
            continue
        if row['take'] not in cache:
            path = TAKES / row['take'] / 'audio.wav'
            cache[row['take']] = cf.read(path) if path.exists() else np.zeros((1, 2), np.float32)
        take = cache[row['take']]
        a = int(round(row['first'] / FPS * RATE))
        b = min(len(take), a + int(round(row['count'] / FPS * RATE)))
        if b <= a:
            continue
        clip = cf.fade(take[a:b], .008, .012) * cf.db(edit.GAME_DB + row['opts'].get('gain', 0.0))
        cf.place(game, clip, row['start'] / FPS)
        # a line the game speaks in this clip, laid from its own file: a conversation pauses the game, and the paused
        # game's sound was not in the recording. ('voice': (file, the take's frame on which it starts, seconds kept))
        if row['opts'].get('voice'):
            path, frame, keep = row['opts']['voice']
            line = cf.read(ROOT / 'Art/Audio' / path)
            end = cf.valley(line, keep, .5) if keep < len(line) / RATE else len(line) / RATE
            room = (row['first'] + row['count'] - frame) / FPS + row['opts'].get('voice_over', 0.0)
            line = cf.fade(line[:int(min(end, room) * RATE)], .01, .18)
            line *= cf.db(edit.VOICE_DB - cf.loudness(line))
            cf.place(extra, line, (row['start'] + frame - row['first']) / FPS)
        # the score steps back where a clip says so (a voice is heard there)
        if row['opts'].get('duck'):
            i0, i1 = int(row['start'] / FPS * RATE), int((row['start'] + row['count']) / FPS * RATE)
            ramp = int(.25 * RATE)
            env = np.ones(i1 - i0, np.float32) * cf.db(-row['opts']['duck'])
            env[:ramp] = np.linspace(1, env[-1], ramp)
            env[-ramp:] = np.linspace(env[-1], 1, ramp)
            music[i0:i1] *= env[:, None]
    for item in edit.EXTRA:
        clip = cf.boom() if item['file'] == 'boom' else cf.fade(cf.read(ROOT / 'Art/Audio' / item['file']), .005, item.get('tail', .3))
        peak = np.abs(clip).max() + 1e-9
        cf.place(extra, clip / peak, at(item['beat']) / FPS + item.get('shift', 0.0), cf.db(item.get('level', -10.0)))
    # the end: the score rings out under the last card
    end = np.ones(total, np.float32)
    tail = int(edit.FADE_OUT * RATE)
    end[-tail:] = np.linspace(1, 0, tail) ** 1.6
    head = int(.35 * RATE)
    end[:head] *= np.linspace(0, 1, head)
    stems = {'music': music * end[:, None], 'game': game * end[:, None], 'extra': extra * end[:, None]}
    mix = stems['music'] + stems['game'] + stems['extra']
    limited = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-',
                              '-af', 'alimiter=limit=0.84:attack=5:release=120:level=false', '-f', 'f32le', '-'],
                             input=mix.astype('<f4').tobytes(), capture_output=True).stdout
    mix = np.frombuffer(limited, dtype='<f4').reshape(-1, 2).copy()
    return mix.astype(np.float32), {k: np.clip(v, -1, 1) for k, v in stems.items()}


def measure(path):
    seen = subprocess.run(['ffmpeg', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return ' '.join(seen[seen.rfind('Summary:'):].split())[:230]


def main():
    global CAPTIONS
    rows, total = timeline()
    CAPTIONS = captions(rows)
    print('cut: %d frames, %.2f s, %d rows, %d captions' % (total, total / FPS, len(rows), len(CAPTIONS)))
    if total / FPS > 120.0:
        raise SystemExit('the cut runs %.2f s: the author asked for no more than two minutes' % (total / FPS))
    target = WORK if DRAFT or AUDIO_ONLY or SHEET else OUT_DIR
    base = 'gameplay_draft' if target == WORK else NAME
    if not SHEET:
        mix, stems = sound(rows, total)
        cf.write_wav(target / (base + '.wav'), mix)
        if target == OUT_DIR:
            cf.write_float(target / (base + '_24bit.wav'), mix)
            for key, data in stems.items():
                cf.write_wav(target / ('%s_%s.wav' % (base, key)), data)
        else:
            for key, data in stems.items():
                cf.write_wav(target / ('%s_%s.wav' % (base, key)), data)
                print('  %-6s %s' % (key, measure(target / ('%s_%s.wav' % (base, key)))))
        print('  sound:', measure(target / (base + '.wav')))
    if AUDIO_ONLY:
        return
    if SHEET:
        thumbs = []
        wanted = {}
        for row in rows:
            for k in (0.15, 0.5, 0.85) if row['count'] > 90 else (0.5,):
                wanted[row['start'] + int(row['count'] * k)] = row
        for n, image in enumerate(picture(rows, total)):
            if n in wanted:
                thumb = image.resize((480, 270), Image.BILINEAR)
                row = wanted[n]
                ImageDraw.Draw(thumb).text((6, 248), '%.1fs b%.0f %s' % (n / FPS, row['beat'], row.get('take', row['kind'])), fill=(255, 255, 0), font=ImageFont.truetype(cf.FONT, 18))
                thumbs.append(thumb)
        cols = 6
        sheet = Image.new('RGB', (480 * cols, 270 * ((len(thumbs) + cols - 1) // cols)))
        for k, thumb in enumerate(thumbs):
            sheet.paste(thumb, (480 * (k % cols), 270 * (k // cols)))
        sheet.save(WORK / 'gameplay_sheet.jpg', quality=86)
        print('sheet', WORK / 'gameplay_sheet.jpg', len(thumbs), 'pictures')
        return
    out = WORK / 'gameplay_draft.mp4' if DRAFT else OUT_DIR / (NAME + '.mp4')
    size = (960, 540) if DRAFT else (W, H)
    video = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23'] if DRAFT else \
            ['-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-crf', '16', '-maxrate', '30M', '-bufsize', '45M']
    command = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', str(FPS), '-i', '-',
               '-i', str(target / (base + '.wav')), '-map', '0:v', '-map', '1:a', '-t', '%.3f' % (total / FPS)] + video + \
              ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
               '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709',
               '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', str(out)]
    encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
    for n, image in enumerate(picture(rows, total)):
        if DRAFT:
            image = image.resize(size, Image.BILINEAR)
        encoder.stdin.write(image.tobytes())
        if n % 600 == 0:
            print('  frame', n, 'of', total, flush=True)
    encoder.stdin.close()
    if encoder.wait() != 0:
        raise SystemExit('the encoder failed')
    print('wrote', out)


CAPTIONS = []
if __name__ == '__main__':
    main()
