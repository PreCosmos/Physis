"""The finale's animation assets, made in the editor (Tools/finale/README.md). Run through Saved/AuditTools/ue.py py
with a script that imports this module and calls one of:

moves(names=None)   Art/Characters/Finale/A_Finale_<Name>.fbx (Tools/finale/build_finale_moves.py) imported onto both
                    MetaHuman body skeletons: /Game/Finale/Anims/Common/ (Physis, Kairos, Ama, Dov, Listener, Marek,
                    Orsolya, Petra, Rhea, Sefa, Tamsin, Teodor, Wen) and /Game/Finale/Anims/Grove/ (Calder, Corin,
                    Edda, Maren, Marr, Voss: the CommonGrove copy of the skeleton).
walk()              Physis's walk exported from Unreal and imported onto the Grove skeleton (A_Finale_Walk), held in
                    place as hers is.
faces()             Face clips (curves only) for both face skeletons: A_Finale_FaceSmile, A_Finale_FaceBeam (a broad
                    smile for close-ups), A_Finale_FaceLaugh (timed with the body's A_Finale_Laugh), A_Finale_FaceTalk.
                    MetaHuman faces are driven by CTRL_expressions curves (RigLogic), so a curve clip is enough.
Each returns a report (asset: seconds).
"""
import math
import pathlib
import random

import unreal

import physis_gameplay_tools as game

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
ANIMS = '/Game/Finale/Anims'
BODY = {'Common': '/Game/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel',
        'Grove': '/Game/MetaHumans/CommonGrove/Female/Medium/NormalWeight/Body/metahuman_base_skel'}
FACE = {'Common': '/Game/MetaHumans/Common/Face/Face_Archetype_Skeleton',
        'Grove': '/Game/MetaHumans/CommonGrove/Face/Face_Archetype_Skeleton'}
WALK = '/Game/Characters/Physis/Animations/Physis_MF_Unarmed_Walk_Fwd'
FPS = 30


def options(skeleton):
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', False)
    ui.set_editor_property('import_animations', True)
    ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION)
    ui.set_editor_property('skeleton', unreal.load_asset(skeleton))
    data = ui.anim_sequence_import_data
    data.set_editor_property('animation_length', unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    data.set_editor_property('import_bone_tracks', True)
    data.set_editor_property('remove_redundant_keys', False)
    return ui


def moves(names=None):
    report = {}
    for fbx in sorted((ROOT / 'Art/Characters/Finale').glob('A_Finale_*.fbx')):
        name = fbx.stem
        if name == 'A_Finale_Walk' or (names and name[len('A_Finale_'):] not in names):
            continue
        for family, skeleton in BODY.items():
            folder = ANIMS + '/' + family
            game.import_file(str(fbx), folder, options(skeleton))
            clip = unreal.load_asset(folder + '/' + name)
            report[family + '/' + name] = round(clip.get_play_length(), 2) if clip else None
    return report


def walk():
    """Her walk for the Grove skeleton. The walk carries its stride on the root, which her clip's settings hold in
    place (a sequence keys the travel); the copy takes the same settings."""
    source = unreal.load_asset(WALK)
    out = ROOT / 'Art/Characters/Finale/A_Finale_Walk.fbx'
    task = unreal.AssetExportTask()
    task.set_editor_property('object', source)
    task.set_editor_property('filename', str(out))
    task.set_editor_property('automated', True)
    task.set_editor_property('prompt', False)
    task.set_editor_property('replace_identical', True)
    task.set_editor_property('exporter', unreal.AnimSequenceExporterFBX())
    exported = unreal.Exporter.run_asset_export_task(task)
    folder = ANIMS + '/Grove'
    game.import_file(str(out), folder, options(BODY['Grove']))
    clip = unreal.load_asset(folder + '/A_Finale_Walk')
    for prop in ('enable_root_motion', 'force_root_lock', 'root_motion_root_lock', 'use_normalized_root_motion_scale'):
        try:
            clip.set_editor_property(prop, source.get_editor_property(prop))
        except Exception:
            pass
    game.save(clip)
    return {'exported': exported, 'Grove/A_Finale_Walk': round(clip.get_play_length(), 2) if clip else None}


# ---------------------------------------------------------------- faces

def _blinks(seconds, seed, every=(2.4, 5.0)):
    rng = random.Random(seed)
    pts, t = [(0.0, 0.0)], rng.uniform(.6, 2.0)
    while t < seconds - .4:
        pts += [(t, 0.0), (t + .07, 1.0), (t + .19, 0.0)]
        t += rng.uniform(*every)
    pts.append((seconds, 0.0))
    return pts


def _wave(seconds, base, swing, period, phase=0.0, step=.2):
    return [(round(i * step, 3), base + swing * math.sin(2 * math.pi * i * step / period + phase)) for i in range(int(seconds / step) + 1)]


def _burst(t, bursts):
    """1 inside a laugh (eased in and out), 0 between: the body clip's own bursts."""
    best = 0.0
    for a, b, c, d, k in bursts:
        if a < t < d:
            x = (t - a) / (b - a) if t < b else ((d - t) / (d - c) if t > c else 1.0)
            x = max(0.0, min(1.0, x))
            best = max(best, k * x * x * (3 - 2 * x))
    return best


LAUGH_BURSTS = ((.3, .7, 3.0, 3.6, 1.0), (7.0, 7.3, 8.6, 9.2, .65))   # as A_Finale_Laugh's body


def _smile(seconds, seed, pull, cheek):
    rng = random.Random(seed)
    lean = rng.uniform(-.04, .04)
    curves = {
        'CTRL_expressions_mouthCornerPullL': _wave(seconds, pull + lean, .06, 7.7, rng.uniform(0, 6)),
        'CTRL_expressions_mouthCornerPullR': _wave(seconds, pull - lean, .06, 7.7, rng.uniform(0, 6)),
        'CTRL_expressions_eyeCheekRaiseL': _wave(seconds, cheek, .04, 9.1, rng.uniform(0, 6)),
        'CTRL_expressions_eyeCheekRaiseR': _wave(seconds, cheek, .04, 9.1, rng.uniform(0, 6)),
        'CTRL_expressions_eyeSquintInnerL': [(0.0, cheek * .45), (seconds, cheek * .45)],
        'CTRL_expressions_eyeSquintInnerR': [(0.0, cheek * .45), (seconds, cheek * .45)],
        'CTRL_expressions_mouthDimpleL': [(0.0, pull * .3), (seconds, pull * .3)],
        'CTRL_expressions_mouthDimpleR': [(0.0, pull * .3), (seconds, pull * .3)],
        'CTRL_expressions_browRaiseOuterL': _wave(seconds, .08, .05, 6.3, rng.uniform(0, 6)),
        'CTRL_expressions_browRaiseOuterR': _wave(seconds, .08, .05, 6.3, rng.uniform(0, 6)),
    }
    blinks = _blinks(seconds, seed)
    curves['CTRL_expressions_eyeBlinkL'] = blinks
    curves['CTRL_expressions_eyeBlinkR'] = blinks
    return curves


def _laugh(seconds):
    step = 1.0 / FPS * 2
    times = [round(i * step, 4) for i in range(int(seconds / step) + 1)]
    smile = _smile(seconds, 17, .5, .3)
    curves = {}
    def mix(name, base_pts, peak, pulse=0.0, rate=4.6):
        out = []
        for t in times:
            b = _value(base_pts, t) if base_pts else 0.0
            k = _burst(t, LAUGH_BURSTS)
            p = pulse * abs(math.sin(2 * math.pi * rate * t)) * (.5 + .5 * math.sin(2 * math.pi * .9 * t))
            out.append((t, b * (1 - k) + (peak + p) * k))
        curves[name] = out
    for side in 'LR':
        mix('CTRL_expressions_mouthCornerPull' + side, smile['CTRL_expressions_mouthCornerPull' + side], .92)
        mix('CTRL_expressions_eyeCheekRaise' + side, smile['CTRL_expressions_eyeCheekRaise' + side], .78)
        mix('CTRL_expressions_eyeSquintInner' + side, smile['CTRL_expressions_eyeSquintInner' + side], .5)
        mix('CTRL_expressions_mouthUpperLipRaise' + side, None, .3, .08)
        mix('CTRL_expressions_mouthStretch' + side, None, .18)
        mix('CTRL_expressions_mouthDimple' + side, smile['CTRL_expressions_mouthDimple' + side], .35)
        mix('CTRL_expressions_browRaiseOuter' + side, smile['CTRL_expressions_browRaiseOuter' + side], .25)
        # Eyes narrowed while laughing (half shut), blinks between.
        blink = smile['CTRL_expressions_eyeBlink' + side]
        curves['CTRL_expressions_eyeBlink' + side] = [(t, max(_value(blink, t) * (1 - _burst(t, LAUGH_BURSTS)), .32 * _burst(t, LAUGH_BURSTS))) for t in times]
    mix('CTRL_expressions_jawOpen', None, .2, .22)
    return curves


def _talk(seconds, seed):
    rng = random.Random(seed)
    curves = _smile(seconds, seed + 1, .38, .22)
    pts, t = [(0.0, 0.0)], rng.uniform(.3, 1.0)
    while t < seconds - 1.0:
        end = t + rng.uniform(1.2, 3.2)
        while t < end:
            pts += [(round(t, 3), rng.uniform(.12, .3)), (round(t + rng.uniform(.08, .14), 3), rng.uniform(.0, .06))]
            t += rng.uniform(.17, .28)
        pts.append((round(t + .1, 3), 0.0))
        t += rng.uniform(.5, 1.6)
    pts.append((seconds, 0.0))
    curves['CTRL_expressions_jawOpen'] = pts
    parts = [(tt, min(.5, v * 1.4)) for tt, v in pts]
    curves['CTRL_expressions_mouthLipsPartUL'] = parts
    curves['CTRL_expressions_mouthLipsPartDL'] = parts
    return curves


def _value(points, t):
    if t <= points[0][0]:
        return points[0][1]
    for (ta, va), (tb, vb) in zip(points, points[1:]):
        if ta <= t <= tb:
            return va + (vb - va) * ((t - ta) / (tb - ta) if tb > ta else 0.0)
    return points[-1][1]


FACES = {
    'A_Finale_FaceSmile': (20.0, lambda s: _smile(s, 3, .5, .3)),
    'A_Finale_FaceBeam': (20.0, lambda s: _smile(s, 9, .78, .5)),
    'A_Finale_FaceLaugh': (12.0, _laugh),
    'A_Finale_FaceTalk': (20.0, lambda s: _talk(s, 23)),
}


def _face_clip(family, name, seconds, curves):
    folder = ANIMS + '/' + family
    path = folder + '/' + name
    library = unreal.EditorAssetLibrary
    if library.does_asset_exist(path):
        library.delete_asset(path)
    skeleton = unreal.load_asset(FACE[family])
    factory = unreal.AnimSequenceFactory()
    factory.set_editor_property('target_skeleton', skeleton)
    clip = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.AnimSequence, factory)
    frames = int(round(seconds * FPS))
    controller = clip.controller
    controller.open_bracket('Finale face', True)
    controller.set_frame_rate(unreal.FrameRate(FPS, 1), True)
    controller.set_number_of_frames(unreal.FrameNumber(frames), True)
    # A curve-only clip is rejected by the single-node player, so it carries a still root track.
    root = 'root'
    controller.add_bone_curve(root, True) if hasattr(controller, 'add_bone_curve') else controller.add_bone_track(root, True)
    count = frames + 1
    controller.set_bone_track_keys(root, [unreal.Vector(0, 0, 0)] * count, [unreal.Quat(0, 0, 0, 1)] * count, [unreal.Vector(1, 1, 1)] * count, True)
    controller.close_bracket(True)
    lib = unreal.AnimationLibrary
    for curve, points in curves.items():
        points = [(min(max(t, 0.0), seconds), min(max(v, 0.0), 1.0)) for t, v in points]
        lib.add_curve(clip, curve, unreal.RawCurveTrackTypes.RCT_FLOAT, False)
        lib.add_float_curve_keys(clip, curve, [float(t) for t, _ in points], [float(v) for _, v in points])
    game.save(clip)
    return round(clip.get_play_length(), 2)


def faces():
    report = {}
    for name, (seconds, make) in FACES.items():
        curves = make(seconds)
        for family in FACE:
            report[family + '/' + name] = _face_clip(family, name, seconds, curves)
    return report
