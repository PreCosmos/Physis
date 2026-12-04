"""Nanite for the game's own static meshes (2026-11-22, author: "Yes, convert", on the 16 GB card).

The level builders import meshes with Nanite off (import_options() in physis_conclave_tools sets build_nanite False,
because materials are not known at import). After any re-import run, in the editor:

    import physis_nanite; physis_nanite.apply('/Game/Conclave')     # or apply() for every folder in OWN

Rule: a mesh becomes Nanite unless one of its material slots is see-through (translucent, additive) or cut-out
(masked: leaf and grass cards), since Nanite draws a mesh with such a slot through its ordinary path anyway and cut-out
cards cost more as Nanite. The fallback mesh keeps 100 % of the triangles, so ray tracing, collision and components
whose level material override is see-through look as they did. revert(folder) turns it off again.
"""
import unreal

OWN = ('Aithra', 'AncientTreasures', 'Arche', 'Ardent', 'Art', 'Asteria', 'Center', 'Cinematics', 'Conclave', 'Eschatia', 'Fallow', 'Gameplay', 'Grove',
       'Halcyon', 'Hesper', 'Mneme', 'Morrow', 'OldWest', 'Threshold')
BAD = ('TRANSLUCENT', 'ADDITIVE', 'MODULATE', 'ALPHA', 'MASKED')


def suitable(mesh):
    for slot in mesh.static_materials:
        material = slot.material_interface
        if material and any(word in str(material.get_blend_mode()) for word in BAD):
            return False
    return mesh.get_num_triangles(0) > 0


def _meshes(folder):
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    folders = [folder] if folder else ['/Game/' + name for name in OWN]
    for data in registry.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh'), True):
        if any(str(data.package_name).startswith(f + '/') for f in folders):
            yield data


def apply(folder=None, enable=True):
    """Turns Nanite on (or off) for the suitable meshes under folder and saves them. Returns the changed names."""
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    changed = []
    for data in _meshes(folder):
        is_on = str(data.get_tag_value('NaniteEnabled')).lower() in ('true', '1')
        if is_on == enable:
            continue
        mesh = data.get_asset()
        if enable and not suitable(mesh):
            continue
        settings = mesh.get_editor_property('nanite_settings')
        settings.set_editor_property('enabled', enable)
        settings.set_editor_property('fallback_target', unreal.NaniteFallbackTarget.PERCENT_TRIANGLES)
        settings.set_editor_property('fallback_percent_triangles', 1.0)
        editor.set_nanite_settings(mesh, settings, True)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh, False)
        changed.append(mesh.get_name())
    return changed


def revert(folder=None):
    return apply(folder, False)
