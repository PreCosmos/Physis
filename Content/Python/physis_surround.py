"""Surround sound (author, 2026-11-29: "Also make sure we have surround sound support").

The engine renders surround already. On Windows the WASAPI mixer (AudioMixerWasapi, 5.9's default) opens the output
device in its own layout, up to 7.1. On Linux the SDL3 mixer renders 5.1 and SDL folds it to the device's layout (a
stereo device gets a downmix). Under Proton the Windows build goes through Wine to the same PipeWire or PulseAudio sink.
Nothing in the project's ini changes that; it has no audio settings of its own.

What decides whether a sound moves between the speakers is the sound itself: only a sound with spatialized attenuation
is placed in the room. A 2D sound (PlaySound2D, SpawnSound2D: the HUD, her own blows, music, every voice) plays from the
front pair, as it should. The first map's world sounds have had SA_World (spatialized; full within 4 m, silent at 46 m)
since physis_aaa_tools.surround_assets(). The levels' sounds that came after had none, so those the logic plays at a
place (the Current, splashes, barriers dissolving, animal cries and blows, weaving, linking, thunder) played flat from
the front speakers wherever they happened.

direction() gives every effect sound without an attenuation SA_Direction: spatialized, with no fall-off over distance,
so each one comes from where it happens at the loudness it already had. Nothing else changes:
  - PlaySound2D and SpawnSound2D ignore attenuation;
  - an AmbientSound that overrides its attenuation uses its own (the levels' local ambience);
  - an AmbientSound with spatialization off stays a bed (rain, wind), and SA_Direction has no fall-off to fade it.
Within 3 m of the listener a sound blends back to unplaced (the non-spatialized radius), so what happens at her feet
stays centred instead of flicking between speakers.

Left alone: voices, music and dialogue (2D on purpose), /Game/Cinematics (the opening's own track), /Game/DemoTemplate,
and the sounds in KEEP (none so far: a placed sound that must stay unplaced would be listed there).

    Saved/Sweep/surround_apply.py runs direction() in the editor and writes Saved/Sweep/surround_apply.json.
"""
import unreal

PATH = '/Game/Audio/SA_Direction'
SKIP = ('/voice', '/vo/', 'music', '/s_vo_', '/dialogue', '/game/cinematics/', '/game/demotemplate/')
KEEP = ()


def attenuation():
    library = unreal.EditorAssetLibrary
    if library.does_asset_exist(PATH):
        fade = unreal.load_asset(PATH)
    else:
        fade = unreal.AssetToolsHelpers.get_asset_tools().create_asset('SA_Direction', '/Game/Audio', unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
    settings = fade.get_editor_property('attenuation')
    settings.set_editor_property('attenuate', False)
    settings.set_editor_property('spatialize', True)
    settings.set_editor_property('non_spatialized_radius_start', 300.0)
    settings.set_editor_property('non_spatialized_radius_end', 100.0)
    fade.set_editor_property('attenuation', settings)
    library.save_loaded_asset(fade, False)
    return fade


def direction():
    fade = attenuation()
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    given, kept = [], []
    for data in registry.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'SoundWave'), True):
        name = str(data.package_name)
        low = name.lower()
        if not low.startswith('/game/') or any(part in low for part in SKIP):
            continue
        if name in KEEP:
            kept.append(name)
            continue
        wave = unreal.load_asset(name)
        if wave.get_editor_property('attenuation_settings'):
            continue
        wave.set_editor_property('attenuation_settings', fade)
        unreal.EditorAssetLibrary.save_loaded_asset(wave, False)
        given.append(name)
    settings = fade.get_editor_property('attenuation')
    return {'attenuation': PATH, 'attenuate': settings.get_editor_property('attenuate'), 'spatialize': settings.get_editor_property('spatialize'),
            'given': given, 'kept': kept}
