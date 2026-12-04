"""Editor side of the finale (Tools/finale/README.md): run inside Unreal through Saved/AuditTools/ue.py py.

Makes, when missing: the media assets that play Content/Movies/Physis_Finale.webm (MP_Finale, FMS_Finale, MT_Finale in
/Game/Finale/Media), the Blueprints BP_FinaleHUD (HUD) and BP_FinaleMode (GameModeBase) in the Blueprint folder, and the
empty level /Game/Finale/L_Finale whose World Settings use BP_FinaleMode. Sets BP_FinaleMode's HUD (no pawn) and
BP_FinaleHUD's asset defaults (Player, Source, Video, Song) once the HUD's variables exist (Tools/finale/finale_logic.py).
Leaves the editor on /Engine/Maps/Entry. Result: Saved/Finale/assets.json.
"""
import json
import os

import unreal

ROOT = '/mnt/Games/Unreal Projects/Physis'
OUT = ROOT + '/Saved/Finale/assets.json'
MEDIA = '/Game/Finale/Media'
B = '/Game/Characters/Physis/Blueprints'
LEVEL = '/Game/Finale/L_Finale'
MOVIE = './Movies/Physis_Finale.webm'
SONG = '/Game/Finale/Audio/S_Song_CenterOfTheUniverse'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
R = {'made': []}


def make(folder, name, cls, factory):
    full = folder + '/' + name
    if lib.does_asset_exist(full):
        return unreal.load_asset(full)
    R['made'].append(full)
    return tools.create_asset(name, folder, cls, factory)


def blueprint(name, parent):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', parent)
    return make(B, name, unreal.Blueprint, factory)


try:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    player = make(MEDIA, 'MP_Finale', unreal.MediaPlayer, unreal.MediaPlayerFactoryNew())
    player.set_editor_property('play_on_open', True)
    player.set_editor_property('loop', False)
    source = make(MEDIA, 'FMS_Finale', unreal.FileMediaSource, unreal.FileMediaSourceFactoryNew())
    source.set_file_path(MOVIE)
    video = make(MEDIA, 'MT_Finale', unreal.MediaTexture, unreal.MediaTextureFactoryNew())
    video.set_editor_property('media_player', player)
    video.set_editor_property('clear_color', unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
    video.update_resource()
    for path in (MEDIA + '/MP_Finale', MEDIA + '/FMS_Finale', MEDIA + '/MT_Finale'):
        lib.save_asset(path, False)
    hud = blueprint('BP_FinaleHUD', unreal.HUD)
    mode = blueprint('BP_FinaleMode', unreal.GameModeBase)
    unreal.BlueprintEditorLibrary.compile_blueprint(hud)
    unreal.BlueprintEditorLibrary.compile_blueprint(mode)
    cdo = unreal.get_default_object(mode.generated_class())
    cdo.set_editor_property('hud_class', hud.generated_class())
    cdo.set_editor_property('default_pawn_class', None)
    hud_cdo = unreal.get_default_object(hud.generated_class())
    wanted = {'Player': player, 'Source': source, 'Video': video, 'Song': unreal.load_asset(SONG)}
    R['hud_defaults'] = {}
    for key, value in wanted.items():
        try:
            hud_cdo.set_editor_property(key, value)
            R['hud_defaults'][key] = 'set'
        except Exception as error:
            R['hud_defaults'][key] = 'not yet (%s)' % str(error)[:80]
    lib.save_asset(B + '/BP_FinaleHUD', False)
    lib.save_asset(B + '/BP_FinaleMode', False)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not lib.does_asset_exist(LEVEL):
        les.new_level(LEVEL)
        R['made'].append(LEVEL)
    else:
        les.load_level(LEVEL)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    settings = world.get_world_settings()
    settings.set_editor_property('default_game_mode', mode.generated_class())
    les.save_current_level()
    R['level_mode'] = str(world.get_world_settings().get_editor_property('default_game_mode'))
    R['actors'] = len(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())
    les.load_level('/Engine/Maps/Entry')
    R['dirty'] = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
except Exception as error:
    R['error'] = repr(error)
open(OUT, 'w').write(json.dumps(R, indent=1))
