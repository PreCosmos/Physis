# The recorder. This text follows a clip's own (FRAMES, PRE, setup(), act(f)) inside the editor's Python.
#
# One picture a game frame: the game is stepped at a fixed 1/FPS (t.OverrideFPS) and on every engine frame a
# high-resolution shot is asked for (it is drawn with the HUD, which Movie Render Queue leaves out). The shot is taken
# inside the next frame, after the game has moved once, so the pictures are FPS a second of play however slow the
# machine is. The editor runs with -DeterministicAudio: the game's sound is rendered frame by frame with the engine,
# not by the clock, and the recording of its master mix (audio.wav) is the clip's own sound. How much it renders a
# frame is fixed when Play starts, so the fixed step must be set before that: start Play with play.sh.
#
# Two editor habits are switched off for the whole Play session (play.sh; play.sh stop puts them back):
#   Slate.bAllowThrottling     every saved shot raises a notice, and a notice that fades in while frames are slow
#                              throttles the editor: the game then stood still for about sixty engine frames after each
#                              picture while the sound went on (measured: 448 s of sound for 5 s of pictures)
#   Slate.bAllowNotifications  the notices themselves (thousands of them)
_S = {'f': -int(PRE), 'fc': -1, 'wait': None, 'log': [], 'rec': False, 'real0': GS.get_real_time_seconds(W), 'made': 0}
SIZE = globals().get('SIZE', '1920x1080')
STEP = int(globals().get('STEP', 1))      # a draft takes every STEPth picture only (rec.py --draft): the game runs the same


def _finish(error=None):
    GS.set_global_time_dilation(W, 1.0)
    try:
        unreal.unregister_slate_post_tick_callback(unreal._rec_handle)
    except Exception:
        pass
    if _S['rec']:
        unreal.AudioMixerLibrary.stop_recording_output(W, unreal.AudioRecordingExportType.WAV_FILE, 'audio', BOUNCE)   # under Saved/BouncedWavFiles: the engine refuses any other place
    try:
        if 'after' in globals():
            after()
    except Exception:
        error = (error or '') + traceback.format_exc()
    open(OUT + '/done.json', 'w').write(json.dumps({'error': error, 'frames': _S['made'], 'fps': FPS, 'step': STEP, 'log': _S['log'], 'events': EVENTS,
                                                    'columns': ['frame', 'engine_frame', 'game_time', 'real_time', 'x', 'y', 'z', 'health', 'divinity']}))


def _tick(dt):
    try:
        fc = SL.get_frame_count()
        if fc == _S['fc']:
            return                      # Slate ticks several times inside one engine frame while a picture is saved
        _S['fc'] = fc
        f = _S['f']
        NOW['f'] = f
        l = P.get_actor_location()
        _S['log'].append([f, fc, round(GS.get_time_seconds(W), 4), round(GS.get_real_time_seconds(W), 4), round(l.x), round(l.y), round(l.z),
                          round(P.get_editor_property('PhysisHealth'), 2), round(P.get_editor_property('Divinity'), 1)])
        if f >= FRAMES:
            _finish()
            return
        if f == -int(PRE) + 2 and LAG0:
            lag(True)
        if f == 0 and globals().get('AUDIO', True):
            unreal.AudioMixerLibrary.start_recording_output(W, 0.0)
            _S['rec'] = True
        if f >= 0 and f % STEP == 0:
            _S['wait'] = '%s/%05d.png' % (OUT, f)
            SL.execute_console_command(W, 'HighResShot %s filename="%s"' % (SIZE, _S['wait']))
            _S['made'] += 1
        act(f)
        _S['f'] = f + 1
    except Exception:
        _finish(traceback.format_exc())


SL.execute_console_command(W, 't.OverrideFPS %d' % FPS)     # play.sh set all three before Play began; said again in case
SL.execute_console_command(W, 'Slate.bAllowThrottling 0')
SL.execute_console_command(W, 'Slate.bAllowNotifications 0')
SL.execute_console_command(W, 'r.HighResScreenshotDelay 4')
LAG0 = any(arm.get_editor_property('enable_camera_lag') for arm in P.get_components_by_class(unreal.SpringArmComponent))
if 'setup' in globals():
    setup()
unreal._rec_handle = unreal.register_slate_post_tick_callback(_tick)
R['recording'] = '%s: %d frames at %d a second, %d before the first picture' % (OUT, FRAMES, FPS, PRE)
