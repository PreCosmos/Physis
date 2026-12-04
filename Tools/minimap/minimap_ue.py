"""Editor Python: imports the minimap's art (Tools/minimap/README.md) into /Game/UI/Minimap.

    python3 Saved/AuditTools/ue.py py Tools/minimap/minimap_ue.py      (the editor open; result in Saved/Minimap/import.json)

Each level's map (Art/UI/Minimap/T_UI_MiniMap<Level>.png, 4096 pixels) becomes a BC7 UI texture with no mipmaps that
never streams, so the part around her is always sharp; her arrow (T_UI_MiniArrow.png) an uncompressed UI icon. The HUD
loads only the open level's map, by path (BP_PhysisHUD DrawMinimap), and /Game/UI is always cooked, so nothing else
has to refer to them.
"""
import json
import pathlib
import unreal

ROOT = pathlib.Path(unreal.Paths.project_dir()).resolve()
SOURCE = ROOT / 'Art/UI/Minimap'
DEST = '/Game/UI/Minimap'
OUT = ROOT / 'Saved/Minimap/import.json'
LEVELS = ('Center', 'Conclave', 'Grove', 'Arche', 'Halcyon', 'Hesper', 'Morrow', 'Asteria', 'Threshold', 'Ardent', 'Aithra',
          'Fallow', 'Eschatia', 'Mneme')

report = {'textures': {}, 'errors': []}
names = ['T_UI_MiniMap' + level for level in LEVELS] + ['T_UI_MiniArrow']
tasks = []
for name in names:
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', str(SOURCE / (name + '.png')))
    task.set_editor_property('destination_path', DEST)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', True)
    task.set_editor_property('save', False)
    tasks.append(task)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

for name in names:
    path = DEST + '/' + name
    texture = unreal.load_asset(path)
    if texture is None:
        report['errors'].append('not imported: ' + name)
        continue
    if name == 'T_UI_MiniArrow':
        texture.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    else:
        texture.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_BC7)
    texture.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property('never_stream', True)
    texture.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    texture.set_editor_property('srgb', True)
    for axis in ('address_x', 'address_y'):
        texture.set_editor_property(axis, unreal.TextureAddress.TA_CLAMP)
    saved = unreal.EditorAssetLibrary.save_loaded_asset(texture, False)
    report['textures'][name] = {'size': [texture.blueprint_get_size_x(), texture.blueprint_get_size_y()], 'saved': bool(saved),
                                'compression': str(texture.get_editor_property('compression_settings'))}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(report, indent=1))
