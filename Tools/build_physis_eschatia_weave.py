"""Eschatia's Reweave target cut into blocks (SM_AW_Bridge and SM_AW_Closestone), with Arche's cutter (Tools/build_physis_arche_weave.py),
so the Tarn walk and the Closing Stone can hang sundered and fly back together.

The cutter is Arche's, loaded by its path and fed Eschatia's mesh: SM_ZN_Bridge -> SM_AW_Bridge, SM_ZN_Closestone -> SM_AW_Closestone (UV1-3 carry each
block's pivot, seed and order; the shape, colours and shading are the uncut mesh's). In the editor
`eschatia:import:SM_AW_` gives it Eschatia's looks on Arche's weave masters (MI_ES_*_W, made by `eschatia:weave_materials`).

Run:
  /usr/bin/blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_eschatia_weave.py
  python3 Tools/build_physis_eschatia_weave.py --dry      (numpy only: counts, nothing written)
Writes Art/Meshes/Eschatia/SM_AW_Bridge and SM_AW_Closestone.fbx.
"""
import importlib.util
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MESH_DIR = ROOT / 'Tools/eschatia_meshes'
OUT = ROOT / 'Art/Meshes/Eschatia'
sys.path.insert(0, str(MESH_DIR))
import kit  # noqa: E402,F401  (Eschatia's kit: `import kit` inside Arche's cutter finds this one)
import toolkit  # noqa: E402

_spec = importlib.util.spec_from_file_location('physis_arche_weave', ROOT / 'Tools/build_physis_arche_weave.py')
weave = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(weave)
# Arche's cutter put Arche's mesh folder first on the path: Eschatia's goes back in front.
while str(MESH_DIR) in sys.path:
    sys.path.remove(str(MESH_DIR))
sys.path.insert(0, str(MESH_DIR))
import structures  # noqa: E402

WOVEN = (structures.bridge, structures.closestone)


def main():
    dry = '--dry' in sys.argv or weave.bpy is None
    OUT.mkdir(parents=True, exist_ok=True)
    for builder in WOVEN:
        part = builder()
        start = time.time()
        if dry:
            p, c, n, slots, owner, pivots, seeds, order = weave.shatter(part)
            blocks, tris = len(pivots), len(p)
        else:
            bpy = weave.bpy
            for collection in (bpy.data.objects, bpy.data.meshes):
                for item in list(collection):
                    collection.remove(item)
            ob, blocks, tris = weave.build(part)
            toolkit.export(ob, OUT)
        print('weave %-18s %4d blocks %7d tris (uncut %d)  %.1f s' % ('SM_AW_' + part.name[6:], blocks, tris, part.triangles(), time.time() - start), flush=True)
    print('dry check passed' if dry else 'written to %s' % OUT)


if __name__ == '__main__':
    main()
