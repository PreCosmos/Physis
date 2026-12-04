#!/usr/bin/env python3
"""rec.py CLIP [take] [--frames=N] [--strip=N] [--draft[=N]] [--fresh] : records one clip of real play, with the HUD and the game's own sound.

  --fresh   stops Play and starts it again first (play.sh): the level as the game begins it
  --draft   a quick look: every 6th (Nth) picture only, at 960x540, into takes/<take>_draft; the game plays the same

  CLIP    a file in Tools/trailer/gameplay/clips (name or name.py): Python that runs inside the Play session and
          sets FRAMES (pictures to take), PRE (game frames to run before the first picture), and defines act(f),
          called once a game frame (f from -PRE), and optionally setup() (once, first) and after() (once, last).
          pie_lib.py is what it may use: cam, move, call, stand, enemy, key, ev, ...
  take    a name for this recording (default: the clip's name): Saved/Trailer/gameplay/takes/<take>/

Needs: the GUI editor started with -DeterministicAudio, the level open and playing (Saved/Grove/pie/start.sh).
Writes NNNNN.png (1920x1080, 60 a second of game time), audio.wav (the game's sound over the same frames),
done.json (a row a frame: game time, where she is, health; and the clip's events), strip.jpg (every Nth picture).
"""
import json
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TAKES = ROOT / 'Saved/Trailer/gameplay/takes'
PIE = ROOT / 'Saved/Grove/pie/pie.py'
FPS = 60


def strip(folder, every, name='strip.jpg', width=480, columns=6):
    files = sorted(folder.glob('[0-9]*.png'))
    picks = files[::every]
    if not picks:
        return None
    rows = (len(picks) + columns - 1) // columns
    listing = folder / '_strip.txt'
    listing.write_text(''.join("file '%s'\n" % p for p in picks))
    out = folder / name
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(listing), '-vf',
                    "scale=%d:-1,tile=%dx%d:padding=4" % (width, columns, rows), '-frames:v', '1', '-q:v', '3', str(out)], check=True)
    listing.unlink()
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = dict(a[2:].split('=') if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
    clip = HERE / 'clips' / (args[0] if args[0].endswith('.py') else args[0] + '.py')
    step = (6 if opts['draft'] == '1' else int(opts['draft'])) if 'draft' in opts else 1
    take = (args[1] if len(args) > 1 else clip.stem) + ('_draft' if step > 1 else '')
    out = TAKES / take
    if 'fresh' in opts:     # enemies a take killed stay dead, and what it sent away stays away: a new Play session
        subprocess.run(['sh', str(HERE / 'play.sh'), 'stop'], capture_output=True)
        subprocess.run(['sh', str(HERE / 'play.sh')], capture_output=True)
    if out.exists():
        old = out.with_name(take + '.old')
        if old.exists():
            subprocess.run(['rm', '-r', str(old)], check=True)
        out.rename(old)
    out.mkdir(parents=True)
    code = '\n'.join([(HERE / 'pie_lib.py').read_text(), 'OUT = %r\nBOUNCE = %r\nFPS = %d\nPRE = 0\n' % (str(out), 'gameplay/' + take, FPS), clip.read_text(),
                      'FRAMES = %s\n' % opts['frames'] if 'frames' in opts else '', "STEP = %d\nSIZE = '960x540'\n" % step if step > 1 else '',
                      (HERE / 'pie_core.py').read_text()])
    started = time.time()
    shown = subprocess.run(['python3', str(PIE)], input=code, capture_output=True, text=True).stdout.strip()
    print(shown)
    if 'recording' not in shown:
        sys.exit('not started')
    done = out / 'done.json'
    last = -1
    while not done.exists():
        time.sleep(5)
        n = len(list(out.glob('[0-9]*.png')))
        if n != last and n % 60 < 6:
            print('  %d pictures, %.0f s' % (n, time.time() - started), flush=True)
        last = n
        if time.time() - started > 7200:
            sys.exit('gave up after two hours')
    bounced = ROOT / 'Saved/BouncedWavFiles/gameplay' / take / 'audio.wav'
    for _ in range(30):     # the sound file is written after done.json, by the engine, in its own folder
        if bounced.exists() and time.time() - bounced.stat().st_mtime > 1.5:
            bounced.rename(out / 'audio.wav')
            break
        time.sleep(1.0)
    report = json.loads(done.read_text())
    for _ in range(120):    # pictures are written behind the game
        if len(list(out.glob('[0-9]*.png'))) >= report['frames']:
            break
        time.sleep(1.0)
    time.sleep(1.0)
    if report['error']:
        print('ERROR in the clip:\n' + report['error'])
    log = [row for row in report['log'] if row[0] >= 0]
    steps = [round(b[3] - a[3], 4) for a, b in zip(log, log[1:])]
    odd = [(a[0], s) for a, s in zip(log, steps) if abs(s - 1.0 / FPS) > 0.002]
    missing = [f for f in range(0, report['frames'] * step, step) if not (out / ('%05d.png' % f)).exists()]
    if missing:
        print('MISSING pictures: %d, first %s' % (len(missing), missing[:10]))
    print('%d pictures in %.0f s; frame steps of real game time other than 1/%d s: %s' % (report['frames'], time.time() - started, FPS, odd[:8] or 'none'))
    wav = out / 'audio.wav'
    if wav.exists():
        probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels,sample_rate,duration,sample_fmt', '-of', 'default=nw=1', str(wav)],
                               capture_output=True, text=True).stdout.replace('\n', ' ')
        print('sound: %s (pictures: %.3f s)' % (probe, report['frames'] / FPS))
    else:
        print('no audio.wav')
    for row in report['events'][:40]:
        print('  event', row)
    made = strip(out, int(opts.get('strip', 15 if step == 1 else max(1, 12 // step))))
    print('strip:', made)


if __name__ == '__main__':
    main()
