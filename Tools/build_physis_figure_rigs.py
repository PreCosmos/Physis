"""The sculpted figures as skinned meshes with a walk and an idle (Tools/smooth/figure_rigs.py carries each rig).

  /usr/bin/blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_figure_rigs.py -- NAME
writes Art/Meshes/Figures/Rigged/SK_<Name>.fbx, A_<Name>_Walk.fbx, A_<Name>_Idle.fbx and <Name>.json (its speed).
One figure per process: the mesh kits share module names. Then `python3 Tools/smooth/figures.py import` in the editor.

The export is Tools/build_physis_arche_rigs.py's (centimetre scene, mirrored y, rotations about each bone's head in
mesh axes), with one addition: a pose's 'Pelvis.loc' moves that bone, in metres, mesh axes.
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Tools/smooth'))
import figure_rigs  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

spec = importlib.util.spec_from_file_location('arche_rigs', str(ROOT / 'Tools/build_physis_arche_rigs.py'))
base = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(ROOT / 'Tools/arche_meshes'))
spec.loader.exec_module(base)
sys.path.remove(str(ROOT / 'Tools/arche_meshes'))   # its kit was only needed for that import: each figure loads its own
for _name in [n for n, m in sys.modules.items() if getattr(m, '__file__', None) and '_meshes' in str(m.__file__)]:
    del sys.modules[_name]
OUT = ROOT / 'Art/Meshes/Figures/Rigged'
FPS, CM, FBX = base.FPS, base.CM, base.FBX


def export(part):
    rig = part.rig
    stem = part.name[3:]
    base.clear()
    for material in list(bpy.data.materials):
        bpy.data.materials.remove(material)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.0 / CM
    ob = part.build()
    ob.data.transform(Matrix.Scale(CM, 4))
    armature = bpy.data.armatures.new('Armature')
    arm = bpy.data.objects.new('Armature', armature)
    bpy.context.scene.collection.objects.link(arm)
    base.select(arm)
    bpy.ops.object.mode_set(mode='EDIT')
    made = {}
    for name, parent, head, tail in rig['bones']:
        bone = armature.edit_bones.new(name)
        bone.head, bone.tail = base.flip(head), base.flip(tail)
        if parent is not None:
            bone.parent = made[parent]
            bone.use_connect = False
        made[name] = bone
    bpy.ops.object.mode_set(mode='OBJECT')
    names = [b[0] for b in rig['bones']]
    groups = [ob.vertex_groups.new(name=name) for name in names]
    index, weight = rig['index'], rig['weight']
    for column in range(4):
        for bone_index in set(index[:, column].tolist()):
            rows = [int(i) for i in ((index[:, column] == bone_index) & (weight[:, column] > 1e-5)).nonzero()[0]]
            by = {}
            for i in rows:
                by.setdefault(round(float(weight[i, column]), 4), []).append(i)
            for w, ids in by.items():
                groups[bone_index].add(ids, w, 'ADD')
    modifier = ob.modifiers.new('Armature', 'ARMATURE')
    modifier.object = arm
    ob.parent = arm
    OUT.mkdir(parents=True, exist_ok=True)
    base.select(arm, ob)
    bpy.ops.export_scene.fbx(filepath=str(OUT / ('SK_%s.fbx' % stem)), object_types={'ARMATURE', 'MESH'}, bake_anim=False, **FBX)
    rest = {bone.name: bone.matrix_local.to_3x3() for bone in armature.bones}
    scene = bpy.context.scene
    scene.render.fps = FPS
    notes = []
    for anim_name, anim in rig['anims'].items():
        frames = int(round(anim['seconds'] * FPS))
        arm.animation_data_clear()
        arm.animation_data_create()
        arm.animation_data.action = bpy.data.actions.new(anim_name)
        for bone in arm.pose.bones:
            bone.rotation_mode = 'QUATERNION'
        feet = []
        for frame in range(frames + 1):
            pose = anim['pose'](frame / FPS)
            for bone in arm.pose.bones:
                if bone.name == 'Root':
                    continue
                b = rest[bone.name]
                turn = pose.get(bone.name)
                q = (Matrix.Identity(3) if turn is None else b.transposed() @ base.rotation(turn) @ b).to_quaternion()
                if frame and bone.rotation_quaternion.dot(q) < 0:
                    q.negate()
                bone.rotation_quaternion = q
                bone.keyframe_insert('rotation_quaternion', frame=frame)
                move = pose.get(bone.name + '.loc')
                if move is not None or bone.name == 'Pelvis':
                    bone.location = b.transposed() @ Vector((move[0] * CM, -move[1] * CM, move[2] * CM)) if move is not None else Vector((0, 0, 0))
                    bone.keyframe_insert('location', frame=frame)
            if 'FootL' in arm.pose.bones:
                bpy.context.view_layer.update()
                h = arm.pose.bones['FootL'].head
                feet.append((round(h.x, 1), round(h.z, 1)))
        if feet:
            xs, zs = [f[0] for f in feet], [f[1] for f in feet]
            notes.append('%s: left ankle x %.0f..%.0f cm, z %.1f..%.1f cm, first frame x %.0f' % (anim_name, min(xs), max(xs), min(zs), max(zs), xs[0]))
        scene.frame_start, scene.frame_end = 0, frames
        base.select(arm)
        bpy.ops.export_scene.fbx(filepath=str(OUT / ('A_%s_%s.fbx' % (stem, anim_name))), object_types={'ARMATURE'}, bake_anim=True,
                                 bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
                                 bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0, bake_anim_step=1.0, **FBX)
    (OUT / (stem + '.json')).write_text(json.dumps({'speed': part.speed, 'bones': names, 'slots': part.slots}))
    return notes


name = sys.argv[sys.argv.index('--') + 1]
part = figure_rigs.rig(name)
found = [f for f in base.check_rig(part) if "['Pelvis.loc']" not in f]
if found:
    print('refused', found)
    sys.exit(1)
print('rig', name, len(part.rig['bones']), 'bones', 'speed %.0f' % part.speed, export(part), flush=True)
