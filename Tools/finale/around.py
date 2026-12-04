#!/usr/bin/env python3
"""around.py SHEET X Y [DIST] [HEIGHT]: the ground under (X, Y) in the open level, then four views of that spot from
DIST cm away (default 900) at HEIGHT over the ground (default 170), from the east, north, west and south, tiled into
Saved/Finale/scout/SHEET.jpg (views.py). Prints the ground height."""
import json
import math
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sheet, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
dist = float(sys.argv[4]) if len(sys.argv) > 4 else 900.0
high = float(sys.argv[5]) if len(sys.argv) > 5 else 170.0
out = subprocess.run([sys.executable, str(ROOT / 'Tools/finale/ft.py'), 't.floor([(%f, %f)])' % (x, y)], capture_output=True, text=True).stdout.strip()
hits = json.loads(out)[0]
z = hits[-1][0] if hits else 0.0
print('ground', z, hits[-1][1] if hits else None)
views = []
for yaw in (180, 270, 0, 90):           # camera east of the spot looks west, and so on
    a = math.radians(yaw + 180)
    cx, cy = x + math.cos(a) * dist, y + math.sin(a) * dist
    pitch = math.degrees(math.atan2(-(high - 120.0), dist))
    views.append('%.0f %.0f %.0f %.1f %d 65' % (cx, cy, z + high, pitch, yaw))
subprocess.run([sys.executable, str(ROOT / 'Tools/finale/views.py'), sheet] + views)
