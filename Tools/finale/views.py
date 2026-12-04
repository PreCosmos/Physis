#!/usr/bin/env python3
"""views.py SHEET "x y z pitch yaw [fov]" ... : captures each view of the editor's open level (twice, so the exposure
settles; the second is kept) and tiles them, labelled, into Saved/Finale/scout/SHEET.jpg."""
import base64
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools'))
from unreal_mcp import UnrealMCP  # noqa: E402

OUT = ROOT / 'Saved/Finale/scout'
T = 'SceneCaptureToolset.SceneCaptureToolset'
c = UnrealMCP(180)
c.initialize()
text = lambda r: ''.join(p.get('text', '') for p in r.get('content', []))
worlds = json.loads(text(c.call('call_tool', {'toolset_name': T, 'tool_name': 'ListWorlds', 'arguments': {}})))['returnValue']
world = [x for x in worlds if x['worldType'] == 'Editor'][0]['world']
sheet, views = sys.argv[1], sys.argv[2:]
tiles = []
for i, view in enumerate(views):
    v = [float(x) for x in view.split()]
    cam = {'location': {'x': v[0], 'y': v[1], 'z': v[2]}, 'rotation': {'pitch': v[3], 'yaw': v[4], 'roll': 0}, 'projectionMode': 'Perspective', 'fOV': v[5] if len(v) > 5 else 60}
    for attempt in range(2):
        r = c.call('call_tool', {'toolset_name': T, 'tool_name': 'Capture', 'arguments': {'world': world, 'camera': cam, 'mode': 'Lit', 'options': {'width': 1280, 'height': 720, 'screenPercentage': 1, 'visualizationSubMode': ''}}})
        if attempt == 0:
            time.sleep(2.5)
    img = [p for p in r.get('content', []) if p.get('type') == 'image']
    if not img:
        print('NO IMAGE', view, text(r)[:200])
        continue
    raw = OUT / ('_v%d.png' % i)
    raw.write_bytes(base64.b64decode(img[0]['data']))
    tile = OUT / ('_v%d.jpg' % i)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-vf', "scale=640:360,drawtext=text='%d %s':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6" % (i, view.replace(':', ' ')), str(tile)])
    raw.unlink()
    tiles.append(tile)
cols = 2 if len(tiles) > 1 else 1
rows = (len(tiles) + cols - 1) // cols
cmd = ['ffmpeg', '-y', '-loglevel', 'error']
for t in tiles:
    cmd += ['-i', str(t)]
cmd += ['-filter_complex', 'concat=n=%d:v=1:a=0,tile=%dx%d' % (len(tiles), cols, rows), '-frames:v', '1', str(OUT / (sheet + '.jpg'))]
subprocess.run(cmd)
for t in tiles:
    t.unlink()
print('sheet', OUT / (sheet + '.jpg'))
