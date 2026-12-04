"""Editor side of the trailer (run inside Unreal through Tools/trailer/tt.py).

build(level): makes /Game/Trailer/V2/SEQ_T2_<level> from Tools/trailer/shots.py: one spawnable cine camera and one
camera cut per shot, so Movie Render Queue renders each shot on its own with its own warm-up.
render(level, ...): renders that sequence in the map open in the editor to Saved/Trailer/v2/frames/<level>/<shot>.NNNN.jpeg
and writes Saved/Trailer/v2/frames/<level>/_done.json when it ends.
"""
import importlib
import json
import math
import os
import sys

import unreal

ROOT = '/mnt/Games/Unreal Projects/Physis'
sys.path.insert(0, ROOT + '/Tools/trailer')
FPS = 30
FOLDER = '/Game/Trailer/V2'
FRAMES = ROOT + '/Saved/Trailer/v2/frames'
RISE_LIGHT = .15  # SEQ_Awakening's light at full power bleaches her skin in close-ups
HANDLE = 0  # shots are rendered at their exact length; the cut does the trimming
PREFIX = 'SEQ_T2_'  # sequence names: PREFIX + level (Tools/finale/finale_ue.py sets its own, its FOLDER and FRAMES)



# ---------------------------------------------------------------- staged actors ("cast")
PHYSIS = '/Game/MetaHumans/MH_Physis/BP_MH_Physis'     # the stand-in: the player's own body, face, outfit and hair, no logic
ANIMS = '/Game/Characters/Physis/Animations/'
# BP_Physis's Katana and Gun components: mesh, and their place on the Body's hand_r (location; roll, pitch, yaw; scale).
WEAPONS = {
    'katana': {'mesh': '/Game/Stylized_Katana/Katana/Meshes/SM_Katana_1_A', 'loc': (-2.5, 2.1, -5.4), 'rot': (-96.96, -41.8, 163.32), 'scale': .4},
    'gun': {'mesh': '/Game/Gameplay/SM_Physis_Gun', 'loc': (-9.0, 3.5, 1.0), 'rot': (-16.7, -12.35, 169.6), 'scale': 1.25},
}
MESH_FACING = 90.0   # the MetaHuman's mesh faces +Y: actor yaw = the way she faces - 90


def shots_for(level):
    import shots
    importlib.reload(shots)
    return shots.LEVELS[level]


def rotation(eye, look, roll=0.0):
    dx, dy, dz = (look[i] - eye[i] for i in range(3))
    return roll, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


def smooth(u):
    return u * u * (3 - 2 * u)


def pose(shot, u):
    """Camera position, look-at point and roll at u (0..1) of a shot: straight between keys, eased if asked."""
    keys = shot['keys']
    if shot.get('ease'):
        u = smooth(u)
    for a, b in zip(keys, keys[1:]):
        if u <= b[0] or b is keys[-1]:
            k = min(1.0, max(0.0, (u - a[0]) / (b[0] - a[0])))
            mix = lambda p, q: tuple(p[i] + (q[i] - p[i]) * k for i in range(3))
            ra, rb = (a[3] if len(a) > 3 else 0.0), (b[3] if len(b) > 3 else 0.0)
            return mix(a[1], b[1]), mix(a[2], b[2]), ra + (rb - ra) * k


def dense(shot):
    """The keys to write: the shot's own, or one per frame for an eased move or one that turns about its target."""
    keys = shot['keys']
    if not shot.get('ease') and len(keys) == 2 and len(keys[0]) < 4:
        return keys
    n = shot['frames']
    return [(i / (n - 1),) + pose(shot, i / (n - 1)) for i in range(n)]


def awakening(seq, data, starts):
    """Binds the stand-in Physis: each shot plays the get-up clip and the eye clip from its own second."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    physis = [a for a in actors if a.get_actor_label() == 'Cine Physis'][0]
    parent = seq.add_possessable(physis)
    tick = seq.get_tick_resolution()
    per_second = tick.numerator / tick.denominator
    clips = {'Body': ('/Game/Characters/Physis/Animations/A_Physis_GetUp', 20.0), 'Face': ('/Game/Center/Cinema/A_Physis_EyesOpen', 14.0)}
    for part in physis.get_components_by_class(unreal.SkeletalMeshComponent):
        if part.get_name() not in clips:
            continue
        path, length = clips[part.get_name()]
        binding = seq.add_possessable(part)
        binding.set_parent(parent)
        track = binding.add_track(unreal.MovieSceneSkeletalAnimationTrack)
        for shot in data['shots']:
            at, n = shot['anim'], shot['frames']
            frames = min(n, int((length - at) * FPS))
            if frames <= 0:
                continue
            section = track.add_section()
            section.set_range(starts[shot['name']], starts[shot['name']] + frames)
            params = section.get_editor_property('params')
            params.set_editor_property('animation', unreal.load_asset(path))
            params.set_editor_property('force_custom_mode', True)
            params.set_editor_property('first_loop_start_frame_offset', unreal.FrameNumber(int(round(at * per_second))))
            section.set_editor_property('params', params)
    # The glow that lifts her as she rises (SEQ_Awakening's light track, by clip time).
    lights = [a for a in actors if a.get_actor_label() == 'Cine Rise Light']
    if lights:
        comp = lights[0].get_component_by_class(unreal.PointLightComponent)
        light = seq.add_possessable(comp)
        light.set_parent(seq.add_possessable(lights[0]))
        power = light.add_track(unreal.MovieSceneFloatTrack)
        power.set_property_name_and_path('Intensity', 'Intensity')
        section = power.add_section()
        section.set_range(0, sum(s['frames'] for s in data['shots']))
        channel = section.get_all_channels()[0]
        table = ((0, 0), (4.5, 0), (4.7, 2500), (6.5, 800), (10.0, 1200), (11.5, 3500), (14.5, 6000), (16.5, 1200), (19, 0), (40, 0))
        for shot in data['shots']:
            for i in range(0, shot['frames'], 3):
                t = shot['anim'] + i / FPS
                for (ta, va), (tb, vb) in zip(table, table[1:]):
                    if ta <= t <= tb:
                        channel.add_key(unreal.FrameNumber(starts[shot['name']] + i), float(va + (vb - va) * (t - ta) / (tb - ta)) * RISE_LIGHT, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.LINEAR)
                        break



def frame_number(f):
    return unreal.FrameNumber(int(round(f)))


def spawn_window(binding, seq_total, f0, f1):
    """Keys a spawnable's spawn track so it exists only from frame f0 to f1."""
    tracks = binding.find_tracks_by_type(unreal.MovieSceneSpawnTrack)
    track = tracks[0] if tracks else binding.add_track(unreal.MovieSceneSpawnTrack)
    sections = track.get_sections()
    section = sections[0] if sections else track.add_section()
    section.set_range(0, seq_total)
    channel = section.get_all_channels()[0]
    for key in list(channel.get_keys()):
        channel.remove_key(key)
    channel.set_default(False)
    if f0 > 0:
        channel.add_key(frame_number(0), False)
    channel.add_key(frame_number(f0), True)
    if f1 < seq_total:
        channel.add_key(frame_number(f1), False)


def key_transform(binding, f0, f1, keys, linear=True):
    """keys: [(frame, (x, y, z), (roll, pitch, yaw)[, scale])] on a new transform section over f0..f1."""
    section = binding.add_track(unreal.MovieScene3DTransformTrack).add_section()
    section.set_range(int(f0), int(f1))
    channels = section.get_all_channels()
    interp = unreal.MovieSceneKeyInterpolation.LINEAR if linear else unreal.MovieSceneKeyInterpolation.AUTO
    last = None
    for key in keys:
        frame, pos, rot = key[0], key[1], list(key[2])
        scale = key[3] if len(key) > 3 else None
        if last is not None:
            while rot[2] - last > 180:
                rot[2] -= 360
            while rot[2] - last < -180:
                rot[2] += 360
        last = rot[2]
        values = list(pos) + rot + ([] if scale is None else list(scale) if isinstance(scale, (tuple, list)) else [scale] * 3)
        for channel, value in zip(channels, values):
            channel.add_key(frame_number(frame), float(value), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, interp)
    return section


def add_clips(seq, binding, start, n, clips):
    """clips: [(asset path or name under ANIMS, first frame in the shot, last frame, rate, seconds into the clip)]."""
    tick = seq.get_tick_resolution()
    per_second = tick.numerator / tick.denominator
    track = binding.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    for clip in clips:
        name, f0, f1 = clip[0], clip[1], clip[2]
        rate = clip[3] if len(clip) > 3 else 1.0
        offset = clip[4] if len(clip) > 4 else 0.0
        asset = unreal.load_asset(name if name.startswith('/') else ANIMS + name)
        if asset is None:
            raise RuntimeError('no animation ' + name)
        section = track.add_section()
        section.set_range(start + int(f0), start + int(n if f1 is None else f1))
        params = section.get_editor_property('params')
        params.set_editor_property('animation', asset)
        params.set_editor_property('force_custom_mode', True)
        params.set_editor_property('first_loop_start_frame_offset', unreal.FrameNumber(int(round(offset * per_second))))
        if rate != 1.0:
            play = params.get_editor_property('play_rate')
            play.set_fixed_play_rate(float(rate))
            params.set_editor_property('play_rate', play)
        section.set_editor_property('params', params)
    return track


def path_keys(member, start, n):
    """A cast member's 'path' [(u, (x, y, z), facing)] as transform keys; 'at' and 'facing' stand for one place."""
    path = member.get('path') or [(0, member['at'], member.get('facing', 0.0)), (1, member['at'], member.get('facing', 0.0))]
    turn = MESH_FACING if member.get('kind', 'physis') in ('physis', 'person') else member.get('mesh_facing', 0.0)
    keys = []
    for u, pos, facing in path:
        keys.append((start + u * (n - 1), pos, (member.get('roll', 0.0), member.get('pitch', 0.0), facing - turn)) + ((member['scale'],) if member.get('scale') is not None else ()))
    return keys


def stage(seq, shot, start, n, total, temps):
    """Adds a shot's cast: Physis, meshes, skeletal meshes and effect actors, each spawned only for this shot."""
    made = []
    for member in shot.get('cast', ()):
        kind = member.get('kind', 'physis')
        f0 = start + int(member.get('from', 0))
        f1 = start + int(member.get('to', n))
        if kind in ('physis', 'person'):
            # 'person': another MetaHuman's actor Blueprint ('bp'), staged as Physis is: body clips, face clips.
            bp = PHYSIS if kind == 'physis' else member['bp']
            cls = unreal.load_asset(bp).generated_class()
            binding = seq.add_spawnable_from_class(cls)
            binding.set_display_name(shot['name'] + ' ' + (member.get('name') or ('Physis' if kind == 'physis' else bp.rsplit('/', 1)[-1])))
            spawn_window(binding, total, f0, f1)
            key_transform(binding, start, start + n, path_keys(member, start, n))
            if bp not in temps:
                temps[bp] = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(cls, unreal.Vector(0, 0, -200000))
            parts = {c.get_name(): c for c in temps[bp].get_components_by_class(unreal.SkeletalMeshComponent)}
            body = seq.add_possessable(parts['Body'])
            stray = body.get_parent()
            body.set_parent(binding)
            add_clips(seq, body, start, n, member.get('clips') or [(member.get('clip', 'Physis_MM_Idle'), 0, None, member.get('rate', 1.0), member.get('offset', 0.0))])
            if member.get('face'):
                face = seq.add_possessable(parts['Face'])
                face.set_parent(binding)
                add_clips(seq, face, start, n, member['face'])
            if stray.is_valid() and stray.get_id() != binding.get_id() and not stray.get_tracks():
                stray.remove()   # the hidden instance's own binding, made with its first component's
            weapon = WEAPONS.get(member.get('weapon'))
            if weapon:
                held = seq.add_spawnable_from_class(unreal.StaticMeshActor)
                held.set_display_name(shot['name'] + ' ' + member['weapon'])
                part = held.get_object_template().get_editor_property('static_mesh_component')
                part.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
                part.set_editor_property('static_mesh', unreal.load_asset(weapon['mesh']))
                part.set_collision_profile_name('NoCollision')
                spawn_window(held, total, f0, f1)
                attach = held.add_track(unreal.MovieScene3DAttachTrack).add_section()
                attach.set_range(start, start + n)
                attach.set_constraint_binding_id(seq.get_binding_id(binding))
                attach.set_editor_property('attach_socket_name', 'hand_r')
                attach.set_editor_property('attach_component_name', 'Body')
                key_transform(held, start, start + n, [(start, weapon['loc'], weapon['rot'], weapon['scale'])])
            made.append(binding)
        elif kind in ('mesh', 'skel'):
            actor_class = unreal.StaticMeshActor if kind == 'mesh' else unreal.SkeletalMeshActor
            binding = seq.add_spawnable_from_class(actor_class)
            binding.set_display_name(shot['name'] + ' ' + member.get('name', kind))
            template = binding.get_object_template()
            if kind == 'mesh':
                part = template.get_editor_property('static_mesh_component')
                part.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
                part.set_editor_property('static_mesh', unreal.load_asset(member['mesh']))
            else:
                part = template.get_editor_property('skeletal_mesh_component')
                part.set_editor_property('skeletal_mesh_asset', unreal.load_asset(member['mesh']))
            if member.get('materials'):
                part.set_editor_property('override_materials', [unreal.load_asset(m) for m in member['materials']])
            part.set_collision_profile_name('NoCollision')
            spawn_window(binding, total, f0, f1)
            key_transform(binding, start, start + n, path_keys(member, start, n))
            if kind == 'skel' and (member.get('clips') or member.get('clip')):
                add_clips(seq, binding, start, n, member.get('clips') or [(member['clip'], 0, None, member.get('rate', 1.0), member.get('offset', 0.0))])
            made.append(binding)
        elif kind == 'fx':
            binding = seq.add_spawnable_from_class(unreal.load_asset(member['class']).generated_class())
            binding.set_display_name(shot['name'] + ' ' + member['class'].rsplit('/', 1)[-1])
            for name, value in member.get('set', {}).items():      # an effect's own numbers (BP_ElementFX: Life, Element)
                binding.get_object_template().set_editor_property(name, unreal.Vector(*value) if isinstance(value, (tuple, list)) else value)
            spawn_window(binding, total, f0, f1)
            key_transform(binding, start, start + n, path_keys(member, start, n))
            made.append(binding)
        elif kind == 'light':
            # A small lamp for a close-up: no shadow, a metre or so from a face, as a reflector would be held.
            binding = seq.add_spawnable_from_class(unreal.PointLight)
            binding.set_display_name(shot['name'] + ' lamp')
            template = binding.get_object_template()
            lamp = None
            for prop in ('point_light_component', 'light_component'):
                try:
                    lamp = template.get_editor_property(prop)
                except Exception:
                    lamp = None
                if lamp is not None:
                    break
            lamp.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
            lamp.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
            lamp.set_editor_property('intensity', float(member.get('candelas', 2.0)))
            lamp.set_editor_property('attenuation_radius', float(member.get('radius', 400.0)))
            lamp.set_editor_property('source_radius', float(member.get('size', 22.0)))
            lamp.set_editor_property('cast_shadows', False)
            lamp.set_editor_property('light_color', unreal.Color(*[int(255 * c) for c in member.get('colour', (1.0, .96, .9))][::-1] + [255]))
            spawn_window(binding, total, f0, f1)
            key_transform(binding, start, start + n, path_keys(member, start, n))
            made.append(binding)
        else:
            raise RuntimeError('unknown cast kind ' + kind)
    return made



def find_actors(entry):
    """Level actors a bind entry names: by label (a glob), by tag or by class name."""
    import fnmatch
    found = []
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if 'label' in entry and not fnmatch.fnmatch(actor.get_actor_label(), entry['label']):
            continue
        if 'tag' in entry and entry['tag'] not in [str(t) for t in actor.tags]:
            continue
        if 'cls' in entry and actor.get_class().get_name() != entry['cls']:
            continue
        found.append(actor)
    return found


class Binder:
    """Possessable bindings to actors of the level itself, so a sequence can hold the level in the state a shot needs
    with no player there: a director's variables (which season it is), a weave's Woven, rain that follows the camera."""

    def __init__(self, seq, total):
        self.seq, self.total = seq, total
        self.bindings, self.channels, self.keys = {}, {}, {}

    def binding(self, actor):
        key = actor.get_path_name()
        if key not in self.bindings:
            self.bindings[key] = self.seq.add_possessable(actor)
        return self.bindings[key]

    def channel(self, actor, name, value, kind=None):
        key = (actor.get_path_name(), name)
        if key not in self.channels:
            if isinstance(value, bool):
                track_class = unreal.MovieSceneBoolTrack
            elif isinstance(value, str):
                track_class = unreal.MovieSceneStringTrack
            else:
                track_class = unreal.MovieSceneFloatTrack if kind == 'float' else unreal.MovieSceneDoubleTrack
            track = self.binding(actor).add_track(track_class)
            track.set_property_name_and_path(name, name)
            section = track.add_section()
            section.set_range(0, self.total)
            self.channels[key] = section.get_all_channels()[0]
        return self.channels[key]

    def key(self, actor, name, frame, value, kind=None):
        """One key; a second key on the same frame (a shot's own value over its level's) replaces the first."""
        channel = self.channel(actor, name, value, kind)
        slot = (actor.get_path_name(), name, int(round(frame)))
        if slot in self.keys:
            self.keys[slot].set_value(value if isinstance(value, (bool, str)) else float(value))
            return
        if isinstance(value, (bool, str)):
            self.keys[slot] = channel.add_key(frame_number(frame), value)
        else:
            self.keys[slot] = channel.add_key(frame_number(frame), float(value), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.CONSTANT)

    def apply(self, entry, start, n, shot=None):
        """One bind entry over the frames start..start+n (a shot's, or the whole sequence's)."""
        actors = find_actors(entry)
        if not actors:
            raise RuntimeError('bind: nothing in the level matches %r' % {k: entry[k] for k in ('label', 'tag', 'cls') if k in entry})
        for actor in actors:
            for name, value in entry.get('set', {}).items():
                self.key(actor, name, start, value, entry.get('kind'))
            for name, keys in entry.get('keys', {}).items():
                for frame, value in keys:
                    self.key(actor, name, start + frame, value, entry.get('kind'))
            for data in entry.get('cpd', ()):
                # Custom primitive data of one of the actor's components, keyed directly: what its Blueprint's Tick
                # would write if a player were there (a weave's Shape reads how far it is assembled from index 0).
                part = [c for c in actor.get_components_by_class(unreal.PrimitiveComponent) if c.get_name() == data['component']][0]
                key = (part.get_path_name(), '_cpd')
                if key not in self.channels:
                    child = self.seq.add_possessable(part)
                    stray = child.get_parent()
                    child.set_parent(self.binding(actor))
                    if stray.is_valid() and stray.get_id() != self.binding(actor).get_id() and not stray.get_tracks():
                        stray.remove()
                    section = child.add_track(unreal.MovieSceneCustomPrimitiveDataTrack).add_section()
                    section.set_range(0, self.total)
                    self.channels[key] = section
                tick = self.seq.get_tick_resolution()
                per_frame = tick.numerator / tick.denominator / FPS
                for frame, value in data['keys']:
                    self.channels[key].add_scalar_parameter_key(str(data.get('index', 0)), unreal.FrameNumber(int(round((start + frame) * per_frame))), float(value), unreal.MovieSceneKeyInterpolation.LINEAR)
            if 'show' in entry:
                # True or False for the whole range, or [(frame, bool)] keys within it (it is shown again after).
                key = (actor.get_path_name(), '_visible')
                if key not in self.channels:
                    section = self.binding(actor).add_track(unreal.MovieSceneVisibilityTrack).add_section()
                    section.set_range(0, self.total)
                    self.channels[key] = section.get_all_channels()[0]
                keys = entry['show'] if isinstance(entry['show'], (list, tuple)) else [(0, bool(entry['show']))]
                for frame, shown in keys:
                    slot = (actor.get_path_name(), '_visible', int(start + frame))
                    if slot in self.keys:
                        self.keys[slot].set_value(bool(shown))
                    else:
                        self.keys[slot] = self.channels[key].add_key(frame_number(start + frame), bool(shown))
                if isinstance(entry['show'], (list, tuple)) and start + n < self.total:
                    self.keys[(actor.get_path_name(), '_visible', int(start + n))] = self.channels[key].add_key(frame_number(start + n), True)
            if entry.get('place'):
                # Held where the level has it (or at a given (x, y, z)): for an enemy whose own logic would move it
                # once the game runs. Its rotation and scale are keyed too: a transform track owns all nine.
                key = (actor.get_path_name(), '_transform')
                if key not in self.channels:
                    section = self.binding(actor).add_track(unreal.MovieScene3DTransformTrack).add_section()
                    section.set_range(0, self.total)
                    self.channels[key] = section.get_all_channels()
                    where = actor.get_actor_location() if entry['place'] is True else unreal.Vector(*entry['place'])
                    turn, size = actor.get_actor_rotation(), actor.get_actor_scale3d()
                    values = (where.x, where.y, where.z, turn.roll, turn.pitch, entry.get('facing', turn.yaw), size.x, size.y, size.z)
                    for channel, value in zip(self.channels[key], values):
                        channel.add_key(frame_number(0), float(value), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.CONSTANT)
            if entry.get('clips'):
                # A clip on one of the actor's own skinned parts (a monster's Body): the sequence plays it over whatever the
                # actor's Blueprint had playing. clips: as add_clips takes them.
                part = [c for c in actor.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == entry.get('component', 'Body')][0]
                key = (part.get_path_name(), '_clips')
                if key not in self.channels:
                    child = self.seq.add_possessable(part)
                    stray = child.get_parent()
                    child.set_parent(self.binding(actor))
                    if stray.is_valid() and stray.get_id() != self.binding(actor).get_id() and not stray.get_tracks():
                        stray.remove()
                    self.channels[key] = child
                add_clips(self.seq, self.channels[key], start, n, entry['clips'])
            if entry.get('follow') and shot is not None:
                key = (actor.get_path_name(), '_transform')
                if key not in self.channels:
                    section = self.binding(actor).add_track(unreal.MovieScene3DTransformTrack).add_section()
                    section.set_range(0, self.total)
                    self.channels[key] = section.get_all_channels()
                offset = entry['follow'] if isinstance(entry['follow'], (tuple, list)) else (0.0, 0.0, 0.0)
                for i in range(0, n, 2):
                    eye, _, _ = pose(shot, i / max(1, n - 1))
                    for channel, value in zip(self.channels[key][:3], (eye[0] + offset[0], eye[1] + offset[1], eye[2] + offset[2])):
                        channel.add_key(frame_number(start + i), float(value), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.LINEAR)
        return len(actors)


def build(level):
    data = shots_for(level)
    name = PREFIX + level
    path = FOLDER + '/' + name
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    lib = unreal.EditorAssetLibrary
    if lib.does_asset_exist(FOLDER + '/SEQ_Probe'):
        lib.delete_asset(FOLDER + '/SEQ_Probe')
    if lib.does_asset_exist(path):
        lib.delete_asset(path)
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, FOLDER, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    total = sum(s['frames'] for s in data['shots'])
    seq.set_playback_start(0)
    seq.set_playback_end(total)
    cuts = seq.add_track(unreal.MovieSceneCameraCutTrack)
    start = 0
    starts = {}
    temps = {}   # one hidden instance per staged class: its components give the spawnables' component bindings their names
    binder, bound = Binder(seq, total), 0
    for shot in data['shots']:
        n = shot['frames']
        starts[shot['name']] = start
        cam = seq.add_spawnable_from_class(unreal.CineCameraActor)
        cam.set_display_name(shot['name'])
        template = cam.get_object_template()
        lens = template.get_editor_property('camera_component')
        lens.set_editor_property('constrain_aspect_ratio', False)
        lens.set_editor_property('current_focal_length', float(shot.get('focal', 24)))
        focus = lens.get_editor_property('focus_settings')
        if shot.get('focus'):
            focus.set_editor_property('focus_method', unreal.CameraFocusMethod.MANUAL)
            focus.set_editor_property('manual_focus_distance', float(shot['focus']))
            lens.set_editor_property('current_aperture', float(shot.get('aperture', 2.8)))
        else:
            focus.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE)
        lens.set_editor_property('focus_settings', focus)
        if shot.get('ev') is not None:
            pp = lens.get_editor_property('post_process_settings')
            pp.set_editor_property('override_auto_exposure_bias', True)
            pp.set_editor_property('auto_exposure_bias', float(shot['ev']))
            lens.set_editor_property('post_process_settings', pp)
        section = cam.add_track(unreal.MovieScene3DTransformTrack).add_section()
        section.set_range(start, start + n)
        channels = section.get_all_channels()
        keys = shot['keys']
        last_yaw = None
        interp = unreal.MovieSceneKeyInterpolation.LINEAR if len(keys) == 2 else unreal.MovieSceneKeyInterpolation.AUTO
        for key in dense(shot):
            t, eye, look = key[0], key[1], key[2]
            roll, pitch, yaw = rotation(eye, look, key[3] if len(key) > 3 and key[3] is not None else 0.0)
            if last_yaw is not None:
                while yaw - last_yaw > 180:
                    yaw -= 360
                while yaw - last_yaw < -180:
                    yaw += 360
            last_yaw = yaw
            f = unreal.FrameNumber(start + int(round(t * (n - 1))))
            for channel, value in zip(channels[:6], (eye[0], eye[1], eye[2], roll, pitch, yaw)):
                channel.add_key(f, float(value), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, interp)
        cut = cuts.add_section()
        cut.set_range(start, start + n)
        cut.set_camera_binding_id(seq.get_binding_id(cam))
        if shot.get('cast'):
            stage(seq, shot, start, n, total, temps)
        for entry in list(data.get('bind', ())) + list(shot.get('bind', ())):
            bound += binder.apply(entry, start, n, shot)
        start += n
    for temp in temps.values():
        temp.destroy_actor()
    if 'anim' in data['shots'][0]:
        awakening(seq, data, starts)
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
    return {'sequence': path, 'frames': total, 'starts': starts, 'bound': bound}


def render(level, width=1920, height=1080, temporal=8, warm=48, tag=None, cvars=None, sequence=None):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out = FRAMES + '/' + (tag or level)
    os.makedirs(out, exist_ok=True)
    done = out + '/_done.json'
    if os.path.exists(done):
        os.remove(done)
    sub = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    queue = sub.get_queue()
    queue.delete_all_jobs()
    job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
    job.job_name = level
    job.sequence = unreal.SoftObjectPath(sequence or (FOLDER + '/' + PREFIX + level))
    job.map = unreal.SoftObjectPath(world.get_path_name())
    cfg = job.get_configuration()
    o = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    o.output_directory = unreal.DirectoryPath(out)
    o.output_resolution = unreal.IntPoint(width, height)
    o.file_name_format = '{shot_name}.{frame_number_shot}'
    o.zero_pad_frame_numbers = 4
    o.override_existing_output = True
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_JPG)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 1
    aa.temporal_sample_count = temporal
    aa.override_anti_aliasing = False
    aa.use_camera_cut_for_warm_up = False
    aa.engine_warm_up_count = warm
    aa.render_warm_up_count = warm
    aa.render_warm_up_frames = True
    con = cfg.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
    for k, v in (cvars or {}).items():
        con.add_or_update_console_variable(k, float(v))
    holder = sys.modules['unreal']
    executor = sub.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    holder._trailer_executor = executor

    def finished(ex, ok):
        open(done, 'w').write(json.dumps({'ok': bool(ok)}))
    holder._trailer_finished = finished
    executor.on_executor_finished_delegate.add_callable_unique(finished)
    return {'out': out}


def scrub(level, frame):
    """Opens the level's sequence in Sequencer and shows one frame of it in the editor world (for scout captures)."""
    lib = unreal.LevelSequenceEditorBlueprintLibrary
    seq = unreal.load_asset(FOLDER + '/' + PREFIX + level)
    if lib.get_current_level_sequence() != seq:
        lib.open_level_sequence(seq)
    params = unreal.MovieSceneSequencePlaybackParams()
    params.set_editor_property('frame', unreal.FrameTime(unreal.FrameNumber(int(frame))))
    params.set_editor_property('position_type', unreal.MovieScenePositionType.FRAME)
    params.set_editor_property('update_method', unreal.UpdatePositionMethod.JUMP)
    lib.set_global_position(params)
    lib.force_update()
    body = [c for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == 'Cine Physis' for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body']
    if body:
        h = body[0].get_socket_location('head')
        return [frame, lib.get_global_position().frame.frame_number.value, round(h.x - -68400, 1), round(h.y, 1), round(h.z - 1183.6, 1)]
    return frame


def close():
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    return True


def head():
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == 'Cine Physis':
            for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
                if c.get_name() == 'Body':
                    h = c.get_socket_location('head')
                    return [round(h.x + 68400, 1), round(h.y, 1), round(h.z - 1183.6, 1), str(c.get_editor_property('animation_mode')), c.get_editor_property('update_animation_in_editor')]


def scrub2(level, frame):
    lib = unreal.LevelSequenceEditorBlueprintLibrary
    seq = unreal.load_asset(FOLDER + '/' + PREFIX + level)
    cur = lib.get_current_level_sequence()
    if cur != seq:
        lib.open_level_sequence(seq)
    lib.set_current_time(int(frame))
    lib.refresh_current_level_sequence()
    return [str(cur), lib.get_current_time(), [str(o) for o in lib.get_bound_objects(seq.get_binding_id(seq.get_bindings()[-3]))] if hasattr(lib, 'get_bound_objects') else None, [str(b.get_display_name()) for b in seq.get_bindings()]]


def realtime(on=True):
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_set_viewport_realtime(on)
    return on


def eye(names=('FACIAL_L_Eye', 'FACIAL_R_Eye', 'FACIAL_C_NoseTip', 'FACIAL_C_FacialRoot')):
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == 'Cine Physis':
            for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
                if c.get_name() == 'Face':
                    out = {}
                    for n in names:
                        h = c.get_socket_location(n)
                        out[n] = [round(h.x + 68400, 1), round(h.y, 1), round(h.z - 1183.6, 1)]
                    return out


def preset(width=1920, height=1080, temporal=1, warm=48, name='MRQ_Trailer', cvars=None):
    """The saved Movie Render Queue settings the command-line render uses (Tools/trailer/render.sh)."""
    path = FOLDER + '/' + name
    lib = unreal.EditorAssetLibrary
    if lib.does_asset_exist(path):
        lib.delete_asset(path)
    cfg = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, FOLDER, unreal.MoviePipelinePrimaryConfig, None)
    o = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    o.output_directory = unreal.DirectoryPath(FRAMES + '/{sequence_name}')
    o.output_resolution = unreal.IntPoint(width, height)
    o.file_name_format = '{camera_name}.{frame_number_shot}'
    o.zero_pad_frame_numbers = 4
    o.override_existing_output = True
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_JPG)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineGameOverrideSetting)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 1
    aa.temporal_sample_count = temporal
    aa.override_anti_aliasing = False
    aa.use_camera_cut_for_warm_up = False
    aa.engine_warm_up_count = warm
    aa.render_warm_up_count = warm
    aa.render_warm_up_frames = True
    con = cfg.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
    for k, v in (cvars or {}).items():
        con.add_or_update_console_variable(k, float(v))
    unreal.EditorAssetLibrary.save_loaded_asset(cfg)
    return path


def face_report():
    """What the stand-in's face is driven by, and what the eye clip holds (for checking the awakening's eyes)."""
    out = {}
    clip = unreal.load_asset('/Game/Center/Cinema/A_Physis_EyesOpen')
    out['clip_length'] = clip.get_play_length()
    out['curves'] = [str(n) for n in unreal.AnimationLibrary.get_animation_curve_names(clip, unreal.RawCurveTrackTypes.RCT_FLOAT)]
    out['skeleton'] = clip.get_editor_property('skeleton').get_path_name() if hasattr(clip, 'skeleton') else '?'
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == 'Cine Physis':
            for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
                mesh = c.get_skeletal_mesh_asset()
                out[c.get_name()] = {'mesh': mesh.get_path_name() if mesh else None, 'skeleton': mesh.get_editor_property('skeleton').get_path_name() if mesh else None,
                                     'mode': str(c.get_editor_property('animation_mode')), 'anim_class': str(c.get_editor_property('anim_class')),
                                     'post': str(mesh.get_editor_property('post_process_anim_blueprint')) if mesh else None, 'leader': str(c.get_editor_property('leader_pose_component')) if hasattr(c, 'leader_pose_component') else None}
    return out


def people(words=('Aeon', 'Kairos', 'Cassian', 'Marr', 'Edda', 'Corin', 'Maren', 'Calder', 'Petra', 'Tally', 'Pilgrim', 'Sunderer', 'Warden', 'Boss', 'Maruth', 'Voss', 'Patience')):
    """Where the named people and bosses stand in the open level: [label, class, x, y, z] in centimetres."""
    out = []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        label = a.get_actor_label()
        if any(w.lower() in label.lower() for w in words):
            p = a.get_actor_location()
            out.append([label, a.get_class().get_name(), round(p.x), round(p.y), round(p.z)])
    return out


def floor(points, top=200000.0, tries=14):
    """What lies under each (x, y) in centimetres, from the top down: [[z, mesh or actor name], ...] per point, stopping
    at the first thing that looks like ground (a terrain or road mesh, a landscape). Plants and roofs are passed through."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out = []
    for x, y in points:
        hits, z = [], top
        for _ in range(tries):
            hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z), unreal.Vector(x, y, -100000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
            if not hit:
                break
            t = hit.to_tuple()
            where, comp, actor = t[4], t[10], t[9]
            name = ''
            if comp is not None:
                mesh = comp.get_editor_property('static_mesh') if hasattr(comp, 'static_mesh') else None
                name = mesh.get_name() if mesh else comp.get_name()
            label = actor.get_actor_label() if actor is not None else ''
            hits.append([round(where.z, 1), name, label[:40]])
            low = name.lower() + ' ' + label.lower()
            if 'terrain' in low or 'landscape' in low or 'ground' in low or 'road' in low or 'floor' in low or 'deck' in low or (len(name) > 5 and name[:3] == 'SM_' and name[4:6] == 'T_'):
                break
            z = where.z - 8.0
        out.append(hits)
    return out


def reload(level):
    """Makes the GUI editor read a sequence that build.sh has just rewritten on disk."""
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    path = FOLDER + '/' + PREFIX + level
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    registry.scan_paths_synchronous([FOLDER], True)
    package = unreal.find_package(path)
    if package is not None:
        ok = unreal.EditorLoadingAndSavingUtils.reload_packages([package])
        return {'reloaded': str(ok)}
    return {'loaded': unreal.load_asset(path) is not None}


def inventory(out_path=None, near=None):
    """What a trailer can stage with in the open level: its directors and their variables, the tags its actors carry,
    its enemies (class, label, place, mesh), its weaves and its people. Written as JSON (too long for a result)."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    out = {'map': unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name(), 'directors': {}, 'tags': {}, 'enemies': [], 'weaves': [], 'people': [], 'classes': {}}
    for a in actors:
        cls = a.get_class().get_name()
        out['classes'][cls] = out['classes'].get(cls, 0) + 1
        label = a.get_actor_label()
        p = a.get_actor_location()
        where = [round(p.x), round(p.y), round(p.z)]
        for tag in a.tags:
            out['tags'].setdefault(str(tag), []).append(label)
        if 'Director' in cls:
            values = {}
            for name in ('OpenAt', 'OpenT', 'Motion', 'Live', 'Hushed', 'Heal', 'YearsAt', 'ClosingAt', 'AfterOn', 'Cleared', 'TestArrival'):
                try:
                    values[name] = a.get_editor_property(name)
                except Exception:
                    pass
            out['directors'][label] = {'class': cls, 'at': where, 'values': values}
        elif cls in ('BP_TrainingDrone_C', 'BP_Creature_C', 'BP_Watcher_C'):
            row = {'label': label, 'class': cls, 'at': where, 'yaw': round(a.get_actor_rotation().yaw), 'scale': round(a.get_actor_scale3d().x, 2)}
            for comp in a.get_components_by_class(unreal.MeshComponent):
                mesh = None
                if isinstance(comp, unreal.StaticMeshComponent):
                    mesh = comp.get_editor_property('static_mesh')
                elif isinstance(comp, unreal.SkeletalMeshComponent):
                    mesh = comp.get_skeletal_mesh_asset()
                if mesh is not None:
                    row.setdefault('meshes', []).append(mesh.get_path_name().split('.')[0])
            for name in ('Kind', 'Boss', 'Elite', 'Health', 'MaxHealth', 'Name', 'Title', 'Guard'):
                try:
                    row[name] = str(a.get_editor_property(name))
                except Exception:
                    pass
            out['enemies'].append(row)
        elif cls == 'BP_Weave_C':
            row = {'label': label, 'at': where}
            for name in ('Need', 'Give', 'Hide', 'Hold', 'Woven', 'Drift'):
                try:
                    row[name] = a.get_editor_property(name)
                except Exception:
                    pass
            out['weaves'].append(row)
        elif cls in ('BP_NPC_C', 'BP_Stilled_C'):
            row = {'label': label, 'class': cls, 'at': where, 'yaw': round(a.get_actor_rotation().yaw)}
            for name in ('Need', 'Hide', 'Look', 'Walks'):
                try:
                    row[name] = str(a.get_editor_property(name))
                except Exception:
                    pass
            out['people'].append(row)
    out['tags'] = {k: (v if len(v) <= 6 else v[:6] + ['... %d in all' % len(v)]) for k, v in out['tags'].items()}
    out['classes'] = {k: v for k, v in sorted(out['classes'].items(), key=lambda kv: -kv[1]) if k.startswith('BP_')}
    path = out_path or (ROOT + '/Saved/Trailer/v2/scout/inventory_%s.json' % out['map'].rsplit('.', 1)[-1])
    open(path, 'w').write(json.dumps(out, indent=1, default=str))
    return {'written': path, 'enemies': len(out['enemies']), 'weaves': len(out['weaves']), 'people': len(out['people']), 'directors': list(out['directors'])}


def peek(label, names):
    """Current values of some properties of the actor with this label in the open level (to check a sequence's binds)."""
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if actor.get_actor_label() == label:
            out = {}
            for name in names:
                try:
                    out[name] = actor.get_editor_property(name)
                except Exception as error:
                    out[name] = 'ERR ' + str(error)[:60]
            return out
    return None


def poke_weave(label, value):
    """Sets a weave's assembled amount (custom primitive data 0 of its Shape) in the editor view, to look at it."""
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if actor.get_actor_label() == label:
            out = []
            for comp in actor.get_components_by_class(unreal.StaticMeshComponent):
                mesh = comp.get_editor_property('static_mesh')
                out.append([comp.get_name(), mesh.get_name() if mesh else None, bool(mesh.get_editor_property('nanite_settings').get_editor_property('enabled')) if mesh else None,
                            [round(v, 2) for v in comp.get_editor_property('custom_primitive_data').get_editor_property('data')]])
                if comp.get_name() == 'Shape':
                    comp.set_custom_primitive_data_float(0, float(value))
            return {'parts': out, 'dirty': [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}


def bones(label_part='Physis', names=('pelvis', 'hand_r', 'head')):
    """World places of some bones of the staged Physis a scrubbed sequence has spawned in the editor (cm)."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out = []
    for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.load_asset(PHYSIS).generated_class()):
        if actor.get_actor_label() == 'Cine Physis':
            continue
        for comp in actor.get_components_by_class(unreal.SkeletalMeshComponent):
            if comp.get_name() == 'Body':
                row = {}
                for n in names:
                    p = comp.get_socket_location(n)
                    row[n] = [round(p.x), round(p.y), round(p.z)]
                out.append(row)
    return out


def parts(label):
    """An actor's components with their bounds (cm), to see what its overall bounds are made of."""
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if actor.get_actor_label() == label:
            origin, extent = actor.get_actor_bounds(False)
            out = {'at': [round(v) for v in (actor.get_actor_location().x, actor.get_actor_location().y, actor.get_actor_location().z)],
                   'bounds_low': round(origin.z - extent.z), 'bounds_high': round(origin.z + extent.z), 'extent': [round(extent.x), round(extent.y), round(extent.z)], 'parts': [],
                   'vars': {}}
            for name in ('ArenaOut', 'HomeSet', 'Home', 'Kind', 'Animal', 'Monster', 'Hover', 'Swims', 'Flies', 'Grounded', 'Level', 'Boss'):
                try:
                    out['vars'][name] = str(actor.get_editor_property(name))
                except Exception:
                    pass
            for comp in actor.get_components_by_class(unreal.SceneComponent):
                row = {'name': comp.get_name(), 'class': comp.get_class().get_name(), 'visible': comp.is_visible()}
                if isinstance(comp, unreal.PrimitiveComponent):
                    o, e, r = unreal.SystemLibrary.get_component_bounds(comp)
                    row['low'], row['high'], row['radius'] = round(o.z - e.z), round(o.z + e.z), round(r)
                    row['collision'] = str(comp.get_collision_enabled()).split('.')[-1][:18]
                if isinstance(comp, unreal.StaticMeshComponent) and comp.get_editor_property('static_mesh'):
                    row['mesh'] = comp.get_editor_property('static_mesh').get_name()
                if isinstance(comp, unreal.SkeletalMeshComponent) and comp.get_skeletal_mesh_asset():
                    row['mesh'] = comp.get_skeletal_mesh_asset().get_name()
                    row['anim'] = str(comp.get_editor_property('animation_mode')).split('.')[-1][:20]
                out['parts'].append(row)
            return out


def lights():
    """The open level's directional and sky lights and its exposure settings (to match a lamp for a close-up)."""
    out = {'directional': [], 'sky': [], 'post': []}
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(actor, unreal.DirectionalLight):
            c = actor.get_component_by_class(unreal.DirectionalLightComponent)
            r = actor.get_actor_rotation()
            out['directional'].append({'label': actor.get_actor_label(), 'lux': c.get_editor_property('intensity'), 'pitch': round(r.pitch, 1), 'yaw': round(r.yaw, 1),
                                       'colour': [round(v, 2) for v in (c.get_editor_property('light_color').r / 255, c.get_editor_property('light_color').g / 255, c.get_editor_property('light_color').b / 255)],
                                       'visible': c.is_visible(), 'tags': [str(t) for t in actor.tags]})
        elif isinstance(actor, unreal.SkyLight):
            c = actor.get_component_by_class(unreal.SkyLightComponent)
            out['sky'].append({'label': actor.get_actor_label(), 'intensity': c.get_editor_property('intensity')})
        elif isinstance(actor, unreal.PostProcessVolume):
            s = actor.get_editor_property('settings')
            row = {'label': actor.get_actor_label(), 'unbound': actor.get_editor_property('unbound')}
            for name in ('auto_exposure_method', 'auto_exposure_bias', 'auto_exposure_min_brightness', 'auto_exposure_max_brightness'):
                row[name] = str(s.get_editor_property(name))
                row['override_' + name] = bool(s.get_editor_property('override_' + name))
            out['post'].append(row)
    return out
