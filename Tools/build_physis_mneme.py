"""Generate Mneme, the Moon of the Eleven (level 15): every mesh of Tools/mneme_meshes as FBX, the basin's height grid and
the scatter layout (Tools/mneme/README.md is the contract).

The generators are pure numpy modules (land, structures, figures, flora) that Tools/mneme_meshes/check.py validates
offline; this script only turns their Parts into Blender meshes and exports them, so a mesh is changed in its module,
never here. Coordinates are Unreal metres (x north, y east, z up); toolkit.Part.build() flips y for Blender and the
FBX export scales metres to centimetres.

Run (one heavy job at a time on this machine; check.py must pass for every module first):
  /usr/bin/blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_mneme.py -- [names] [--terrain] [--scatter]
    --verify   read every written FBX back and count its triangles (none may be empty, none an n-gon)
    names      only build meshes whose name contains one of these words (any case); height and scatter stay as they are
    --terrain  build only the land (SM_XT_*), height.bin + height.json and scatter.json
    --scatter  rebuild only scatter.json
Offline dry check (no Blender), the same selection, nothing written:
  python3 Tools/build_physis_mneme.py --dry [names]

Writes Art/Meshes/Mneme/<mesh>.fbx, height.bin, height.json and scatter.json; then the map art
(Tools/build_physis_mneme_map.py) and `mneme:import` in the editor. Exit status 1 if anything failed.
"""
import importlib
import importlib.util
import sys
import time
import traceback
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MESH_DIR = ROOT / 'Tools/mneme_meshes'
OUT = ROOT / 'Art/Meshes/Mneme'
MODULES = ('land', 'structures', 'figures', 'flora')
OPTIONS = ('--dry', '--terrain', '--scatter', '--verify')

sys.path.insert(0, str(MESH_DIR))
import kit  # noqa: E402,F401  (puts the Conclave toolkit behind the Grove's own modules on the path)
import toolkit  # noqa: E402

try:
    import bpy
except ImportError:  # plain Python: only the dry check can run
    bpy = None


def mneme_check():
    """Tools/mneme_meshes/check.py by its path (the Conclave has a check.py too)."""
    spec = importlib.util.spec_from_file_location('mneme_check', MESH_DIR / 'check.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def arguments():
    if bpy is not None:
        argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    else:
        argv = [a for a in sys.argv[1:] if a != '--']
    options = {a for a in argv if a.startswith('--')}
    unknown = sorted(options - set(OPTIONS))
    if unknown:
        raise SystemExit('unknown option %s (known: %s)' % (', '.join(unknown), ' '.join(OPTIONS)))
    return [a.lower() for a in argv if not a.startswith('--')], options


def parts(module):
    variants = getattr(module, 'VARIANTS', {})
    for builder in module.MESHES:
        count = variants.get(builder, 0)
        for k in (range(count) if count else (None,)):
            start = time.time()
            try:
                part = builder(k) if count else builder()
            except Exception:
                yield builder.__name__, None, '%s raised:\n%s' % (builder.__name__, traceback.format_exc().rstrip()), time.time() - start
                continue
            yield builder.__name__, part, None, time.time() - start


def custom_normals(mesh, normals):
    """Per-vertex normals (Unreal axes, the Part's vertex order) as the mesh's custom normals: terrain tiles carry the
    whole grid's, plants with atlas cards their canopy's."""
    n = np.asarray(normals, np.float64).copy()
    n[:, 1] *= -1
    if hasattr(mesh, 'use_auto_smooth'):
        mesh.use_auto_smooth = True
    mesh.normals_split_custom_set_from_vertices(n.tolist())


def export(part, warnings):
    try:
        ob = part.build()
    except Exception:
        for collection in (bpy.data.objects, bpy.data.meshes):
            left = collection.get(part.name)
            if left is not None:
                collection.remove(left)
        raise
    name, mesh = ob.name, ob.data
    # Every face a triangle before it is written: an n-gon the importer cannot triangulate gives Unreal a "Bad
    # MeshDescription" and an empty asset without an error (Eschatia's SM_ZN_Hanging).
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    if len(mesh.polygons) == 0 or any(len(poly.vertices) != 3 for poly in mesh.polygons):
        raise RuntimeError('%s: not all triangles after triangulation (%d faces)' % (name, len(mesh.polygons)))
    normals = getattr(part, 'normals', None)
    if normals is not None:
        try:
            custom_normals(mesh, normals)
        except Exception as error:
            warnings.append('%s: custom normals not set (%s: %s)' % (name, type(error).__name__, error))
    try:
        toolkit.export(ob, OUT)
    finally:
        left = bpy.data.objects.get(name)
        if left is not None:
            bpy.data.objects.remove(left)
        bpy.data.meshes.remove(mesh)


def verify():
    """Reads every FBX in OUT back and counts its triangles: none may be empty."""
    bad, total, count = [], 0, 0
    for path in sorted(OUT.glob('*.fbx')):
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        try:
            bpy.ops.import_scene.fbx(filepath=str(path))
        except Exception as error:
            bad.append('%s: import failed (%s)' % (path.name, error))
            continue
        tris = sum(len(p.vertices) - 2 for ob in bpy.data.objects if ob.type == 'MESH' for p in ob.data.polygons)
        ngons = sum(1 for ob in bpy.data.objects if ob.type == 'MESH' for p in ob.data.polygons if len(p.vertices) != 3)
        slots = sum(len(ob.data.materials) for ob in bpy.data.objects if ob.type == 'MESH')
        count += 1
        total += tris
        print('fbx %-30s %8d tris %d slots%s' % (path.stem, tris, slots, '  NOT TRIANGLES: %d' % ngons if ngons else ''), flush=True)
        if tris == 0 or ngons:
            bad.append('%s: %d triangles, %d faces that are not triangles' % (path.name, tris, ngons))
    print('\nverified %d files, %d triangles' % (count, total))
    if bad:
        print('FAILED:\n  ' + '\n  '.join(bad))
        sys.exit(1)
    print('every file has triangles, and only triangles')


def main():
    words, options = arguments()
    if '--verify' in options:
        if bpy is None:
            raise SystemExit('--verify needs Blender')
        return verify()
    dry = '--dry' in options or bpy is None
    start = time.time()
    problems, warnings, stats, seen = [], [], {}, {}
    check = mneme_check()
    if not dry:
        OUT.mkdir(parents=True, exist_ok=True)
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
    names = ('land',) if options & {'--terrain', '--scatter'} else MODULES
    modules = {}
    for name in names:
        try:
            modules[name] = importlib.import_module(name)
        except Exception as error:
            problems.append('%s: import failed: %s' % (name, ''.join(traceback.format_exception_only(type(error), error)).strip()))
    if '--scatter' not in options:
        for name, module in modules.items():
            contract = getattr(module, 'CONTRACT', {})
            s = stats.setdefault(name, {'meshes': 0, 'tris': 0, 'refused': 0})
            for builder, part, error, seconds in parts(module):
                if part is None:
                    problems.append('%s.%s' % (name, error))
                    continue
                if words and not any(w in part.name.lower() for w in words):
                    continue
                if part.name in seen:
                    problems.append('%s: name used twice (%s and %s)' % (part.name, seen[part.name], name))
                    continue
                seen[part.name] = name
                found = []
                check.check_part(part, contract, found, True)
                normals = getattr(part, 'normals', None)
                if normals is not None and np.asarray(normals).shape != (len(part.v), 3):
                    found.append('%s: normals must be one per vertex' % part.name)
                if found:
                    problems.extend(found)
                    s['refused'] += 1
                    print('refused %-28s %s' % (part.name, '; '.join(found)), flush=True)
                    continue
                if not dry:
                    try:
                        export(part, warnings)
                    except Exception:
                        problems.append('%s: export failed:\n%s' % (part.name, traceback.format_exc().rstrip()))
                        s['refused'] += 1
                        continue
                s['meshes'] += 1
                s['tris'] += part.triangles()
                print('mesh %-28s %7d verts %7d tris  %s  %.1f s' % (part.name, len(part.v), part.triangles(), ','.join(part.slots), seconds), flush=True)
    land = modules.get('land')
    if land is not None and not words:
        if '--scatter' not in options and not dry:
            meta = land.write_height(OUT)
            print('height %d x %d, cell %.1f m' % (meta['nx'], meta['ny'], meta['cell']), flush=True)
        rows = land.layout() if dry else land.write_scatter(OUT)
        land.report(rows)
    print('\n%s summary' % ('dry' if dry else 'export'))
    for name, s in stats.items():
        print('  %-11s %4d meshes %9d tris  %d refused' % (name, s['meshes'], s['tris'], s['refused']))
    print('  %s in %.1f s' % ('checked, nothing written,' if dry else 'written to ' + str(OUT), time.time() - start))
    for w in warnings:
        print('  warning: ' + w)
    if problems:
        print('\nFAILED (%d):' % len(problems))
        for p in problems:
            print('  - ' + p.replace('\n', '\n    '))
        sys.exit(1)
    print('\nall built' if not dry else '\ndry check passed')


if __name__ == '__main__':
    main()
