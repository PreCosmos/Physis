#!/usr/bin/env python3
"""The final trailer's score: the Physis main theme in a trailer form, played by the same orchestration
(Tools/music/build_main_theme.py, Muse Sounds through MuseScore 4).

Run from the project folder:
  PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/trailer/build_trailer_music.py

Form, at 80 beats a minute (a bar is 3 s, so picture cuts can sit on bar lines and beats):
  bars  1- 4   0:00  intro      flute over hummed chords and harp: the first half of theme A
  bars  5- 8   0:12  statement  violins answer with its second half
  bars  9-16   0:24  rising     theme B, horns and trumpet; a timpani roll in its last bar
  bars 17-20   0:48  bridge     oboe, quiet; the roll again, growing into
  bars 21-28   1:00  anthem     theme A, full orchestra and choir
  bars 29-36   1:24  ascent     theme B a tone higher; it ends on its dominant and rings out
  (three seconds with no music: the cut leaves them to a voice)
  coda         1:51  the last chord, held, under the title

Writes Saved/Trailer/v2/music/TrailerBody_raw.wav and TrailerCoda_raw.wav (MuseScore's float mix, untouched) and the
scores beside them; Tools/trailer/cut.py places and levels them.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools/music'))
import build_main_theme as theme   # noqa: E402
import muse                        # noqa: E402

old = theme.old
A, B = old['THEME_A'], old['THEME_B']
PA, PB, PBRIDGE = old['PROG_A'], old['PROG_B'], old['PROG_BRIDGE']
FLUTE, OBOE, VIOLIN, STRINGS, HORN, TRUMPET, CHOIR = theme.FLUTE, theme.OBOE, theme.VIOLIN, theme.STRINGS, theme.HORN, theme.TRUMPET, theme.CHOIR
CODA = [s for s in old['SECTIONS'] if s[0] == 'coda'][0]

BODY = (('intro', A[:4], PA[:4], 0, 0, (FLUTE,), {}),
        ('statement', A[4:8], PA[4:8], 1, 0, (VIOLIN, STRINGS), {}),
        ('rising', B, PB, 2, 0, (HORN, TRUMPET), {}),
        ('bridge', A[:4], PBRIDGE[:4], 0, 0, (OBOE,), {}),
        ('anthem', A, PA, 4, 0, (VIOLIN, STRINGS, TRUMPET, CHOIR), {}),
        ('ascent', B, PB, 4, 2, (VIOLIN, STRINGS, TRUMPET, HORN, CHOIR), {}))


def build(name, sections):
    work = ROOT / 'Saved/Trailer/v2/music'
    work.mkdir(parents=True, exist_ok=True)
    theme.SECTIONS = sections
    score = theme.compose()
    score.write(work / (name + '.musicxml'))
    missing = muse.render(work / (name + '.musicxml'), work / (name + '_raw.wav'), keep_score=work / (name + '.mscz'))
    print(name, score.bars(), 'bars; parts without a Muse sound:', missing)


if __name__ == '__main__':
    print('theme A', len(A), 'bars, theme B', len(B), 'bars; chords', len(PA), len(PB), len(PBRIDGE))
    build('TrailerBody', BODY)
    build('TrailerCoda', (CODA,))
