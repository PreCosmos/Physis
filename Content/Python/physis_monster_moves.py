"""The elemental monsters' rebuilt rigs and move clips in the editor.

  import physis_monster_moves
  physis_monster_moves.import_all()          # every monster; or import_all(['PyreLion'])

Tools/build_physis_monster_moves.py makes, in Art/Meshes/Monsters/Rigged, for each monster:
  SK_MN_<Name>.fbx                 the skinned mesh on its skeleton, rebuilt 2026-11-28: the first rigs had every joint a
                                   hundredth of its place (a unit setting in the build), so no limb could bend
  A_MN_<Name>_<Clip>.fbx           Idle, Walk, Stun, Lunge, Sweep, Bolt, Volley, Pounce, Cast, and again Swim and Strike
                                   (the two names the placed actors hold), all on that skeleton

import_all() brings them in OVER the assets that are there (/Game/Arche/Rigged): the skinned mesh and its skeleton keep
their names, so every monster placed in a level keeps its mesh and its two clips; the skeleton takes the new reference
pose; the mesh gets its material and its full-precision texture coordinates again (physis_monster_models.import_all
does the same after a first import). Nothing is deleted and no level is opened. Then
`python3 Tools/blueprint_logic/creatures.py clips` gives the clips to BP_TrainingDrone. Safe to run again.
"""
import json
import pathlib

import unreal

import physis_gameplay_tools as game

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
ART = ROOT / 'Art/Meshes/Monsters/Rigged'
RIGGED = '/Game/Arche/Rigged'
LOOKS = '/Game/Monsters'
MONSTERS = ('PyreLion', 'StormDrake', 'GaleMantis', 'RimeMammoth', 'GloomToad', 'Seraph', 'NightFiend')
CLIPS = ('Idle', 'Walk', 'Stun', 'Lunge', 'Sweep', 'Bolt', 'Volley', 'Pounce', 'Cast', 'Swim', 'Strike')


def import_rig(name, row):
    """The rebuilt skinned mesh over the old one, on the same skeleton asset."""
    source = ART / ('SK_MN_%s.fbx' % name)
    skeleton = unreal.load_asset('%s/SK_MN_%s_Skeleton' % (RIGGED, name))
    if skeleton is None or not source.exists():
        row['failed'].append('no skeleton' if skeleton is None else 'no SK file')
        return None
    options = unreal.FbxImportUI()
    for key, value in (('import_mesh', True), ('import_as_skeletal', True), ('import_materials', False), ('import_textures', False),
                       ('import_animations', False), ('create_physics_asset', False), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH),
                       ('skeleton', skeleton)):
        options.set_editor_property(key, value)
    data = options.skeletal_mesh_import_data
    data.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)
    data.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    data.set_editor_property('import_morph_targets', False)
    data.set_editor_property('update_skeleton_reference_pose', True)
    game.import_file(str(source), RIGGED, options)
    mesh = unreal.load_asset('%s/SK_MN_%s' % (RIGGED, name))
    if not isinstance(mesh, unreal.SkeletalMesh):
        row['failed'].append('mesh')
        return None
    material = unreal.load_asset('%s/MI_MN_%s' % (LOOKS, name))
    slots = list(mesh.get_editor_property('materials'))
    for slot in slots:
        if material:
            slot.set_editor_property('material_interface', material)
    mesh.set_editor_property('materials', slots)
    sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    settings = sub.get_lod_build_settings(mesh, 0)
    settings.set_editor_property('use_full_precision_u_vs', True)
    settings.set_editor_property('recompute_normals', False)
    sub.set_lod_build_settings(mesh, 0, settings)
    game.save(mesh)
    kept = mesh.get_editor_property('skeleton')
    game.save(kept)
    box = mesh.get_bounds().box_extent
    row['mesh'] = {'half_size': [round(box.x), round(box.y), round(box.z)], 'skeleton': kept.get_name(), 'same_skeleton': kept == skeleton,
                   'slots': [str(s.get_editor_property('material_interface').get_name()) if s.get_editor_property('material_interface') else None for s in slots]}
    return kept


def import_all(names=None, rigs=True):
    made = json.loads((ART / 'moves.json').read_text()) if (ART / 'moves.json').exists() else {}
    report = {}
    for name in names or MONSTERS:
        row = report.setdefault(name, {'clips': {}, 'missing': [], 'failed': []})
        skeleton = import_rig(name, row) if rigs else unreal.load_asset('%s/SK_MN_%s_Skeleton' % (RIGGED, name))
        if skeleton is None:
            continue
        for clip in CLIPS:
            source = ART / ('A_MN_%s_%s.fbx' % (name, clip))
            if not source.exists():
                row['missing'].append(clip)
                continue
            options = unreal.FbxImportUI()
            for key, value in (('import_mesh', False), ('import_as_skeletal', False), ('import_materials', False), ('import_textures', False),
                               ('import_animations', True), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION), ('skeleton', skeleton)):
                options.set_editor_property(key, value)
            data = options.anim_sequence_import_data
            data.set_editor_property('remove_redundant_keys', False)
            data.set_editor_property('import_bone_tracks', True)
            game.import_file(str(source), RIGGED, options)
            sequence = unreal.load_asset('%s/%s' % (RIGGED, source.stem))
            if not isinstance(sequence, unreal.AnimSequence):
                row['failed'].append(clip)
                continue
            row['clips'][clip] = round(sequence.get_play_length(), 3)
    (ROOT / 'Saved/Creatures').mkdir(parents=True, exist_ok=True)
    (ROOT / 'Saved/Creatures/import.json').write_text(json.dumps(report, indent=1))
    return report
