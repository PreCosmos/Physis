#!/usr/bin/env python3
"""figure_probe.py KIT MODULE BUILDER [ARG] : builds one sculpted figure and saves front and side silhouettes
(Saved/Smooth/fig/<name>.png) with a 10 cm grid, to place a skeleton by."""
import sys, importlib
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
kit, module, builder = sys.argv[1:4]
sys.path.insert(0, str(ROOT / 'Tools' / (kit + '_meshes')))
m = importlib.import_module(module)
f = getattr(m, builder)
part = f(int(sys.argv[4])) if len(sys.argv) > 4 else f()
v = np.asarray(part.v, np.float64)
print(part.name, len(v), 'verts', 'min', v.min(0).round(3), 'max', v.max(0).round(3), 'slots', part.slots if hasattr(part, 'slots') else '')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 9))
for a, (i, j, t) in zip(ax, ((1, 2, 'front: y across, z up'), (0, 2, 'side: x forward, z up'))):
    a.scatter(v[:, i], v[:, j], s=.15, c='k'); a.set_aspect('equal'); a.set_title(part.name + ' ' + t)
    a.set_xticks(np.arange(np.floor(v[:, i].min() * 10) / 10, v[:, i].max() + .1, .1)); a.set_yticks(np.arange(0, v[:, 2].max() + .1, .1))
    a.grid(True, lw=.3); a.tick_params(labelsize=6)
fig.tight_layout(); fig.savefig(str(ROOT / 'Saved/Smooth/fig' / (part.name + '.png')), dpi=90)
