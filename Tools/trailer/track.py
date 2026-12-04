#!/usr/bin/env python3
"""track.py LEVEL SHOT [step]: scrubs the level's sequence through one shot in the GUI editor and prints where the staged
Physis's pelvis, right hand and head are every `step` frames, relative to her first frame's pelvis (cm, in her own
forward / right / up), so a strike's target and its frame can be placed."""
import sys, json, time, math, subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools/trailer'))
import shots
level, name = sys.argv[1], sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 5
start = 0
for shot in shots.LEVELS[level]['shots']:
    if shot['name'] == name:
        break
    start += shot['frames']
facing = [m for m in shot['cast'] if m.get('kind', 'physis') == 'physis'][0]
f = facing.get('facing', facing.get('path', [(0, 0, 0)])[0][2])
c, s = math.cos(math.radians(f)), math.sin(math.radians(f))
tt = lambda expr: subprocess.run(['python3', str(ROOT / 'Tools/trailer/tt.py'), expr], capture_output=True, text=True).stdout.strip()
tt("t.realtime(True)")
origin = None
for i in range(0, shot['frames'], step):
    tt("t.scrub(%r, %d)" % (level, start + i))
    time.sleep(.7)
    rows = json.loads(tt("t.bones()"))
    if not rows:
        print(i, 'no staged Physis'); continue
    b = rows[0]
    if origin is None:
        origin = b['pelvis']
    def local(p):
        dx, dy, dz = p[0] - origin[0], p[1] - origin[1], p[2] - origin[2]
        return (round(dx * c + dy * s), round(-dx * s + dy * c), round(dz))
    print('%3d pelvis %s hand %s head %s' % (i, local(b['pelvis']), local(b['hand_r']), local(b['head'])))
