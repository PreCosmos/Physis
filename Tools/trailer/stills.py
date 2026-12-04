#!/usr/bin/env python3
"""stills.py FRAME [FRAME ...]: writes those frames of the final cut, exactly as cut_final.py would encode them, to
Saved/Trailer/v2/stills/NNNN.jpg (to check a card, a caption or the finish without encoding)."""
import pathlib
import sys

sys.argv.append('--sheet')            # tolerate shots that are not rendered yet
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools/trailer'))
import cut_final as c

want = sorted(int(a) for a in sys.argv[1:] if a.lstrip('-').isdigit())
rows, total = c.timeline()
captions = []
for line in c.VOICES:      # captions without building the sound: the same windows, from the listed seconds
    clip_len = (line.get('to') or 0) - (line.get('from') or 0)
    if clip_len <= 0:
        import subprocess
        full = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(c.AUDIO / line['file'])], capture_output=True, text=True).stdout)
        clip_len = (line.get('to') or full) - (line.get('from') or 0)
    start = c.at(*line['at']) / c.FPS + line.get('shift', 0.0)
    first, last = int(round(start * c.FPS)), int(round((start + clip_len) * c.FPS)) + 6
    parts = line['text'] if isinstance(line['text'], (list, tuple)) else [line['text']]
    cursor = first
    for part in parts:
        span = int(round((last - first) * len(part) / sum(len(p) for p in parts)))
        captions.append((cursor, cursor + span, part))
        cursor += span
out = ROOT / 'Saved/Trailer/v2/stills'
out.mkdir(parents=True, exist_ok=True)
for n, image in enumerate(c.picture(rows, total, captions)):
    if n in want:
        image.save(out / ('%04d.jpg' % n), quality=92)
        print('wrote', out / ('%04d.jpg' % n))
    if n > want[-1]:
        break
