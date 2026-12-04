#!/usr/bin/env python3
"""Checks a finished trailer file against the edit: its length and streams, where its cuts fall, its sound, and
contact sheets decoded from the file itself (not from the rendered frames).

  python3 Tools/trailer/check_final.py [file.mp4]     default: Marketing/Trailer/Physis_Final_Trailer_1080p.mp4
  python3 Tools/trailer/check_final.py --sheets       only the contact sheets

Writes Saved/Trailer/v2/check/<file>_<n>.jpg: one frame from the middle of every row of the edit, then the words on
screen (cards, one frame of every caption, the title). Prints what it measured; "MISSING" and "EXTRA" cuts are the ones
to look at (a cut between two alike pictures can go unseen; a flash inside a shot can read as a cut).
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools/trailer'))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
SHEETS_ONLY = '--sheets' in sys.argv
sys.argv = sys.argv[:1]          # cut_final reads its own flags from argv
import cut_final as cut  # noqa: E402

FILE = pathlib.Path(args[0]) if args else cut.OUT_DIR / (cut.NAME + '.mp4')
OUT = ROOT / 'Saved/Trailer/v2/check'
FPS = cut.FPS


def run(command, **more):
    return subprocess.run(command, capture_output=True, text=True, **more)


def probe():
    seen = json.loads(run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries',
                           'format=duration,size,bit_rate:stream=codec_type,codec_name,profile,width,height,r_frame_rate,nb_read_frames,'
                           'pix_fmt,color_range,color_space,channels,sample_rate,bit_rate,duration', '-of', 'json', str(FILE)]).stdout)
    form = seen['format']
    print('file   %s' % FILE.name)
    print('       %.3f s, %.1f MB, %.1f Mbit/s' % (float(form['duration']), int(form['size']) / 1e6, int(form['bit_rate']) / 1e6))
    for stream in seen['streams']:
        if stream['codec_type'] == 'video':
            print('       video %s %s %dx%d %s fps, %s frames, %s %s %s' % (stream['codec_name'], stream.get('profile'), stream['width'], stream['height'],
                  stream['r_frame_rate'], stream.get('nb_read_frames'), stream['pix_fmt'], stream.get('color_range'), stream.get('color_space')))
        else:
            print('       audio %s %s Hz %s ch %.0f kbit/s %.3f s' % (stream['codec_name'], stream['sample_rate'], stream['channels'],
                  int(stream.get('bit_rate', 0)) / 1000, float(stream.get('duration', 0))))
    return float(form['duration'])


def cuts(rows, total):
    """Scene changes in the file against the edit's hard cuts."""
    found = run(['ffmpeg', '-hide_banner', '-i', str(FILE), '-vf', "select='gt(scene,0.12)',showinfo", '-an', '-f', 'null', '-']).stderr
    seen = sorted({int(round(float(t) * FPS)) for t in re.findall(r'pts_time:([0-9.]+)', found)})
    want = {}
    for a, b in zip(rows, rows[1:]):
        soft = a['opts'].get('fade_out') or b['opts'].get('fade_in') or b['opts'].get('dissolve')
        if a['kind'] == 'shot' and b['kind'] == 'shot' and not soft:
            want[b['start']] = '%s > %s' % (a['name'], b['name'])
        elif a['kind'] == 'shot' and b['kind'] != 'shot' and not a['opts'].get('fade_out'):
            want[b['start']] = '%s > %s' % (a['name'], b['kind'])
    hit = [n for n in want if n in seen]
    missing = [n for n in want if n not in seen]
    extra = [n for n in seen if n not in want]
    print('cuts   %d in the edit, %d of them seen on their frame' % (len(want), len(hit)))
    for n in missing:
        near = [s for s in seen if abs(s - n) <= 3]
        print('       MISSING %5d (%6.2f s, bar %.2f) %s%s' % (n, n / FPS, n / 90 + 1, want[n], '  seen at %s' % near if near else ''))
    for n in extra:
        row = next(r for r in rows if r['start'] <= n < r['start'] + r['count'])
        print('       EXTRA   %5d (%6.2f s) inside %s, %d frames in' % (n, n / FPS, row.get('name', row['kind']), n - row['start']))
    black = run(['ffmpeg', '-hide_banner', '-i', str(FILE), '-vf', 'blackdetect=d=0.2:pic_th=0.995:pix_th=0.06', '-an', '-f', 'null', '-']).stderr
    for a, b in re.findall(r'black_start:([0-9.]+) black_end:([0-9.]+)', black):
        print('       black %6.2f - %6.2f s' % (float(a), float(b)))


def sound():
    path = FILE.with_name(cut.NAME + '.wav')
    with wave.open(str(path)) as w:
        channels, width, rate, count = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        data = np.frombuffer(w.readframes(count), dtype='<i2').reshape(-1, channels).astype(np.float32) / 32768
    tag = int.from_bytes(path.read_bytes()[20:22], 'little')
    left, right = data[:, 0], data[:, 1]
    side = np.sqrt(((left - right) ** 2).mean()) / (np.sqrt(((left + right) ** 2).mean()) + 1e-9)
    print('wav    %s: format tag %d, %d channels, %d-bit, %d Hz, %.3f s' % (path.name, tag, channels, width * 8, rate, count / rate))
    print('       left/right correlation %.3f, side/mid %.2f, peak %.2f dBFS' % (np.corrcoef(left, right)[0, 1], side, 20 * np.log10(np.abs(data).max())))
    for label, source in (('wav', path), ('mp4', FILE)):
        seen = run(['ffmpeg', '-hide_banner', '-i', str(source), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
        tail = ' '.join(seen[seen.rfind('Summary:'):].split())
        got = re.search(r'I: ([-0-9.]+) LUFS.*LRA: ([0-9.]+) LU.*Peak: ([-0-9.]+) dBFS', tail)
        print('       %s: %s LUFS, range %s LU, true peak %s dBFS' % ((label,) + got.groups()))
    # the level second by second, to see the shape of it
    step = rate
    levels = [20 * np.log10(np.sqrt((data[a:a + step] ** 2).mean()) + 1e-6) for a in range(0, len(data) - step + 1, step)]
    print('       level each 3 s (dB): ' + ' '.join('%.0f' % max(levels[a:a + 3]) for a in range(0, len(levels), 3)))


def sheets(rows, total, captions):
    wanted = []       # (frame, label)
    for row in rows:
        wanted.append((row['start'] + row['count'] // 2, '%.1fs %s' % (row['start'] / FPS, row.get('name', row['kind']))))
    words = []
    for card in cut.CARDS:
        words.append(((card['from'] + card['to']) // 2, 'card'))
    for first, last, text in captions:
        words.append(((first + last) // 2, 'caption'))
    logo = next(r for r in rows if r['kind'] == 'logo')
    for part in (.12, .5, .8, .97):
        words.append((logo['start'] + int(logo['count'] * part), 'title %.0f%%' % (part * 100)))
    for row in rows:
        if 'to' in row['opts']:
            for part in (.1, .5, .9):
                words.append((row['start'] + int(row['count'] * part), 'dissolve %.0f%%' % (part * 100)))
        if row['opts'].get('fade_out') and row['kind'] == 'shot':
            words.append((row['start'] + row['count'] - row['opts']['fade_out'] // 2, 'fade out'))
    OUT.mkdir(parents=True, exist_ok=True)
    face = ImageFont.truetype(cut.FONT, 26)
    for kind, picks, cols in (('shots', wanted, 4), ('words', sorted(set(words)), 3)):
        frames = sorted({n for n, _ in picks})
        with tempfile.TemporaryDirectory() as temp:
            chosen = '+'.join('eq(n\\,%d)' % n for n in frames)
            run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(FILE), '-vf', "select='%s'" % chosen, '-fps_mode', 'passthrough', '-q:v', '2',
                 temp + '/%04d.jpg'], check=True)
            files = sorted(pathlib.Path(temp).glob('*.jpg'))
            if len(files) != len(frames):
                raise SystemExit('decoded %d frames, wanted %d' % (len(files), len(frames)))
            images = {n: Image.open(f).convert('RGB') for n, f in zip(frames, files)}
            size = (640, 360) if cols == 4 else (960, 540)
            per = 20 if cols == 4 else 9
            for page in range(0, len(picks), per):
                part = picks[page:page + per]
                sheet = Image.new('RGB', (size[0] * cols, size[1] * ((len(part) + cols - 1) // cols)))
                for k, (n, label) in enumerate(part):
                    tile = images[n].resize(size, Image.LANCZOS)
                    ImageDraw.Draw(tile).text((8, 6), '%d %s' % (n, label), fill=(255, 255, 0), font=face)
                    sheet.paste(tile, (size[0] * (k % cols), size[1] * (k // cols)))
                name = OUT / ('%s_%s_%d.jpg' % (FILE.stem, kind, page // per + 1))
                sheet.save(name, quality=90)
                print('sheet  %s (%d frames)' % (name.relative_to(ROOT), len(part)))


def main():
    rows, total = cut.timeline()
    length = probe()
    print('edit   %d frames = %.3f s; the file is %+.3f s against it; %s two minutes' % (total, total / FPS, length - total / FPS,
                                                                                    'within' if length <= 120.0 else 'OVER'))
    if not SHEETS_ONLY:
        cuts(rows, total)
        sound()
    _, _, captions, _ = cut.sound(total)
    sheets(rows, total, captions)


if __name__ == '__main__':
    main()
