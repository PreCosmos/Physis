"""The sculpted figures' skinned meshes (2026-11-21): Art/Meshes/Figures/Rigged (Tools/build_physis_figure_rigs.py)
into /Game/Figures as SK_<Name>, its skeleton and A_<Name>_Walk and A_<Name>_Idle. Each skinned mesh takes the
materials of its static twin SM_<Name>, slot by slot. import_all() is rerunnable; it replaces what it made.
BP_NPC shows a roaming figure through its Body with these (Tools/blueprint_logic/smooth_logic.py figures)."""
import json
import pathlib

import unreal

import physis_gameplay_tools as game

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
SOURCE = ROOT / 'Art/Meshes/Figures/Rigged'
FOLDER = '/Game/Figures'
library = unreal.EditorAssetLibrary


def twin(name):
    """The static mesh SM_<name> (one asset in the project by that name)."""
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    found = [a for a in registry.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.asset_name) == 'SM_' + name]
    return found[0].get_asset() if len(found) == 1 else None


def import_all(only=None):
    report = {'meshes': {}, 'failed': []}
    for path in sorted(SOURCE.glob('SK_*.fbx')):
        name = path.stem[3:]
        if only and name not in only:
            continue
        for old in [str(a).split('.')[0] for a in library.list_assets(FOLDER, recursive=False)]:
            leaf = old.split('/')[-1]
            if leaf in (path.stem, path.stem + '_Skeleton', path.stem + '_PhysicsAsset') or leaf.startswith('A_%s_' % name):
                library.delete_asset(old)
        options = unreal.FbxImportUI()
        for key, value in (('import_mesh', True), ('import_as_skeletal', True), ('import_materials', False), ('import_textures', False),
                           ('import_animations', False), ('create_physics_asset', False), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)):
            options.set_editor_property(key, value)
        data = options.skeletal_mesh_import_data
        data.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)
        data.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        data.set_editor_property('import_morph_targets', False)
        game.import_file(str(path), FOLDER, options)
        mesh = unreal.load_asset(FOLDER + '/' + path.stem)
        static = twin(name)
        if not isinstance(mesh, unreal.SkeletalMesh) or static is None:
            report['failed'].append(path.stem)
            continue
        looks = {str(s.material_slot_name): s.material_interface for s in static.static_materials}
        slots, missing, usage = list(mesh.get_editor_property('materials')), [], []
        for slot in slots:
            look = looks.get(str(slot.get_editor_property('material_slot_name')))
            if look is None:
                missing.append(str(slot.get_editor_property('material_slot_name')))
                continue
            slot.set_editor_property('material_interface', look)
            base = look.get_base_material()
            if base and not base.get_editor_property('used_with_skeletal_mesh'):
                base.set_editor_property('used_with_skeletal_mesh', True)
                unreal.MaterialEditingLibrary.recompile_material(base)
                game.save(base)
                usage.append(base.get_name())
        mesh.set_editor_property('materials', slots)
        game.save(mesh)
        skeleton = mesh.get_editor_property('skeleton')
        clips = {}
        for clip in sorted(SOURCE.glob('A_%s_*.fbx' % name)):
            options = unreal.FbxImportUI()
            for key, value in (('import_mesh', False), ('import_as_skeletal', False), ('import_materials', False), ('import_textures', False),
                               ('import_animations', True), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION), ('skeleton', skeleton)):
                options.set_editor_property(key, value)
            anim = options.anim_sequence_import_data
            anim.set_editor_property('remove_redundant_keys', False)
            anim.set_editor_property('import_bone_tracks', True)
            game.import_file(str(clip), FOLDER, options)
            sequence = unreal.load_asset(FOLDER + '/' + clip.stem)
            if isinstance(sequence, unreal.AnimSequence):
                clips[clip.stem] = round(sequence.get_play_length(), 2)
            else:
                report['failed'].append(clip.stem)
        box, twin_box = mesh.get_bounds().box_extent, static.get_bounds().box_extent
        report['meshes'][name] = {'slots': [str(s.get_editor_property('material_slot_name')) for s in slots], 'twin_slots': list(looks), 'missing': missing,
                                  'usage': usage, 'clips': clips, 'half_size': [round(box.x), round(box.y), round(box.z)],
                                  'twin_half_size': [round(twin_box.x), round(twin_box.y), round(twin_box.z)],
                                  'speed': json.loads((SOURCE / (name + '.json')).read_text())['speed']}
    return report


def import_clips(name):
    """Only A_<name>_*.fbx again, onto the skeleton SK_<name> already has (a changed cycle; the bones must be the same)."""
    skeleton = unreal.load_asset(FOLDER + '/SK_' + name).get_editor_property('skeleton')
    clips = {}
    for clip in sorted(SOURCE.glob('A_%s_*.fbx' % name)):
        options = unreal.FbxImportUI()
        for key, value in (('import_mesh', False), ('import_as_skeletal', False), ('import_materials', False), ('import_textures', False),
                           ('import_animations', True), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION), ('skeleton', skeleton)):
            options.set_editor_property(key, value)
        anim = options.anim_sequence_import_data
        anim.set_editor_property('remove_redundant_keys', False)
        anim.set_editor_property('import_bone_tracks', True)
        game.import_file(str(clip), FOLDER, options)
        sequence = unreal.load_asset(FOLDER + '/' + clip.stem)
        clips[clip.stem] = round(sequence.get_play_length(), 3) if isinstance(sequence, unreal.AnimSequence) else None
    return clips
