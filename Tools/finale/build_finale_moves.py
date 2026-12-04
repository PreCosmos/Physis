"""The finale's happy moves for the MetaHuman bodies (Tools/finale/README.md): talking, laughing, waving, clapping,
pointing at the sky, looking up, a gentle dance, and sitting (on a bench, on the ground). Each is layered on Physis's
own idle (Saved/center/Physis_Idle.fbx, exported from Unreal with the body skeleton), so breathing, weight and small
head turns stay hers; the layer is solved on every frame with the posing tools of Tools/build_physis_getup.py (ball
and hinge joints, two-bone reach, palms, fingers) and blended over the idle where a move starts and ends.

Run: blender -b --python Tools/finale/build_finale_moves.py [-- NAME ...]
Writes Art/Characters/Finale/A_Finale_<Name>.fbx (30 fps, in place, no root travel), imported onto both MetaHuman body
skeletons by Content/Python/physis_finale.py (moves()).

Blender's frame here: she faces -Y, up is +Z, her left is +X. The idle stands turned about 22 degrees, so standing
moves take their directions from her chest (the shoulders' line), seated ones square the hips first.
"""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools'))
import build_physis_getup as G  # noqa: E402  (its main() runs only as a script)

SOURCE = ROOT / 'Saved/center/Physis_Idle.fbx'
OUT = ROOT / 'Art/Characters/Finale'
FPS = 30
BEAT = 60.0 / 138.0          # the song: 138 beats a minute
BAR = 4 * BEAT
ARM = G.ARM
LEG = G.LEG
UPPER, LOWER = .275, .258    # her arm (m), measured on the idle
THIGH, CALF = .434, .402
ANKLE_Z = .08                # the ankle's height over the ground when the foot is flat (the idle's)


# ---------------------------------------------------------------- small tools

def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def env(t, a, b, c, d):
    """0 before a, rising to 1 by b, 1 until c, falling to 0 by d."""
    if t <= a or t >= d:
        return 0.0
    if t < b:
        return smooth((t - a) / (b - a))
    if t > c:
        return 1.0 - smooth((t - c) / (d - c))
    return 1.0


def keys(points, t):
    """A smooth value through (time, value) keys (shape-preserving: holds where it turns)."""
    ts = [p[0] for p in points]
    vs = np.array([[p[1]] for p in points], float)
    return float(G.pchip(ts, vs, t)[0])


def body(arm, square=False):
    """Her left, front and up: from the shoulders' line (standing) or the hips' (square)."""
    a, b = ('thigh_l', 'thigh_r') if square else ('upperarm_l', 'upperarm_r')
    left = G.head_of(arm, a) - G.head_of(arm, b)
    left.z = 0.0
    left.normalize()
    up = Vector((0, 0, 1))
    return left, left.cross(up), up


def outward(s, left):
    return left if s == 'l' else -left


def pose_arm(arm, s, upper_dir, lower_dir, end_dir, palm=None, weight=1.0):
    names = ARM[s][1:]
    G.hinge_chain(arm, names, 'middle_metacarpal_' + s, upper_dir, lower_dir, end_dir, weight)
    if palm is not None:
        G.palm_facing(arm, s, G.PALM_SIGNS[s], palm)


def arm_dirs(arm, s):
    """The arm's directions as posed now: upper arm, forearm, hand; and the palm's facing."""
    up, low, hand = (G.head_of(arm, n) for n in ARM[s][1:])
    tip = G.head_of(arm, 'middle_metacarpal_' + s)
    _, normal = G.palm_normal(arm, s)
    return (low - up).normalized(), (hand - low).normalized(), (tip - hand).normalized(), normal * G.PALM_SIGNS[s]


def mix(a, b, w):
    v = Vector(a).normalized().lerp(Vector(b).normalized(), w)
    return v.normalized() if v.length > 1e-6 else Vector(b).normalized()


def roll_toward(have, want, axis, w):
    """The palm turned w of the way from `have` to `want` about the hand's own pointing axis (a lerp between two
    opposite facings would pass through nothing and flip the hand)."""
    a = Vector(axis).normalized()
    p, q = Vector(have) - a * Vector(have).dot(a), Vector(want) - a * Vector(want).dot(a)
    if p.length < 1e-4 or q.length < 1e-4:
        return Vector(want)
    p.normalize()
    q.normalize()
    return Quaternion(a, math.atan2(p.cross(q).dot(a), p.dot(q)) * w) @ p


def pose_arm_mix(arm, s, upper_dir, lower_dir, end_dir, palm, w):
    """pose_arm, w of the way from the idle's arm (so a gesture eases in and out with no jump)."""
    if w <= .001:
        return
    cu, cl, ce, cp = arm_dirs(arm, s)
    end = mix(ce, end_dir, w)
    pose_arm(arm, s, mix(cu, upper_dir, w), mix(cl, lower_dir, w), end, roll_toward(cp, palm, end, w))


def reach_arm(arm, s, target, pole, end_dir, palm=None):
    """The wrist to a place (the elbow toward pole), the hand pointing end_dir, the palm facing palm."""
    root = G.head_of(arm, ARM[s][1])
    u, l, _ = G.two_bone(root, Vector(target), UPPER, LOWER, Vector(pole), 'arm_' + s)
    pose_arm(arm, s, u, l, end_dir, palm)


def reach_leg(arm, s, ankle, pole, foot_dir):
    root = G.head_of(arm, LEG[s][0])
    u, l, _ = G.two_bone(root, Vector(ankle), THIGH, CALF, Vector(pole), 'leg_' + s)
    G.hinge_chain(arm, LEG[s][:3], LEG[s][3], u, l, foot_dir, 1.0, True)


def curl(arm, s, amounts):
    """Finger curls in degrees, per finger (index, middle, ring, pinky), toward the palm."""
    fingers, normal = G.palm_normal(arm, s)
    axis = fingers.cross(normal * G.PALM_SIGNS[s]).normalized()
    for finger, deg in amounts.items():
        for joint in ('01', '02', '03'):
            name = '%s_%s_%s' % (finger, joint, s)
            if name in arm.pose.bones:
                b = arm.pose.bones[name]
                G.rotate_about(arm, b, Quaternion(axis, math.radians(deg * (1.0 if joint == '01' else .85))), G.head_of(arm, name))


def turn_bones(arm, names, axis, degrees):
    """A rotation spread evenly over a chain (spine, neck), each about its own head."""
    for name in names:
        b = arm.pose.bones[name]
        G.rotate_about(arm, b, Quaternion(Vector(axis).normalized(), math.radians(degrees / len(names))), G.head_of(arm, name))


def nod(arm, left, degrees):
    """Head and neck pitch: positive looks down."""
    turn_bones(arm, ('neck_01', 'neck_02', 'head'), left, degrees)


def look(arm, degrees):
    """Head turn about the vertical: positive to her left."""
    turn_bones(arm, ('neck_02', 'head'), (0, 0, 1), degrees)


def lean(arm, left, degrees):
    """Upper body pitch from the lower spine: positive leans back."""
    turn_bones(arm, ('spine_02', 'spine_03', 'spine_04', 'spine_05'), left, -degrees)


def tilt(arm, front, degrees):
    """Upper body sideways: positive tips toward her right."""
    turn_bones(arm, ('spine_03', 'spine_04', 'spine_05'), front, degrees)


def move_pelvis(arm, to=None, by=None):
    pb = arm.pose.bones['pelvis']
    m = (arm.matrix_world @ pb.matrix).copy()
    m.translation = Vector(to) if to is not None else m.translation + Vector(by)
    G.set_world(arm, pb, m)


def turn_pelvis(arm, axis, degrees):
    pb = arm.pose.bones['pelvis']
    G.rotate_about(arm, pb, Quaternion(Vector(axis).normalized(), math.radians(degrees)), G.head_of(arm, 'pelvis'))


def square_hips(arm):
    """Turns her whole body so the hips face -Y (the idle stands turned)."""
    hips = G.head_of(arm, 'thigh_l') - G.head_of(arm, 'thigh_r')
    turn_pelvis(arm, (0, 0, 1), -math.degrees(math.atan2(hips.y, hips.x)))


def plant_feet(arm, ankles, left):
    """Keeps each ankle where `ankles` says (after the pelvis has moved), knees forward."""
    front = left.cross(Vector((0, 0, 1)))
    for s in 'lr':
        foot_dir = (G.head_of(arm, LEG[s][3]) - G.head_of(arm, LEG[s][2])).normalized()
        reach_leg(arm, s, ankles[s], front * .9 + outward(s, left) * .25, foot_dir)


# ---------------------------------------------------------------- the moves
# Each takes (arm, t, seconds, rng state) on top of the idle's frame and poses the layer; it returns the weight the
# layer is blended over the idle with (1: all of it).

class Talk:
    """Talking with the hands: phrases of one or both hands lifted and opened, palms up, with nods."""
    def __init__(self, seconds, seed):
        rng = random.Random(seed)
        self.phrases = []
        t = rng.uniform(.3, .9)
        while t < seconds - 1.5:
            hand = rng.choice(('r', 'r', 'l', 'both', 'both'))
            length = rng.uniform(.9, 2.0)
            self.phrases.append((t, t + length, hand, rng.uniform(.15, 1.0), rng.uniform(-.1, .25)))
            t += length + rng.uniform(.25, 1.1)
        self.lift = {}
        for s in 'lr':
            pts = [(0.0, 0.0)]
            for a, b, hand, spread, high in self.phrases:
                if hand in (s, 'both'):
                    pts += [(a, 0.0 if pts[-1][1] < .5 else pts[-1][1]), (a + .35, 1.0), (b - .3, .85), (b, .25)]
            pts.append((seconds, 0.0))
            pts.sort()
            clean = [pts[0]]
            for p in pts[1:]:
                if p[0] - clean[-1][0] > .05:
                    clean.append(p)
            self.lift[s] = clean

    def phrase(self, t):
        for a, b, hand, spread, high in self.phrases:
            if a - .4 <= t <= b + .4:
                return spread, high, a
        return .5, 0.0, None

    def __call__(self, arm, t, seconds):
        left, front, up = body(arm)
        spread, high, start = self.phrase(t)
        for s in 'lr':
            w = min(max(keys(self.lift[s], t), 0.0), 1.0)
            if w < .01:
                continue
            out = outward(s, left)
            beat = math.sin(2 * math.pi * 1.6 * t + (0 if s == 'r' else 1.3)) * .12
            u = -up + front * .35 + out * .22
            l = front * .8 + up * (.25 + high + beat) + out * (spread * .55 - .18)
            e = front * .75 + out * (.25 * spread) + up * (.05 + beat)
            pose_arm_mix(arm, s, u, l, e, up * .8 - out * .25 + front * .1, w)
            curl(arm, s, {'index': 8 * w, 'middle': 14 * w, 'ring': 20 * w, 'pinky': 26 * w})
        if start is not None:
            nod(arm, left, 5.0 * math.exp(-((t - start - .25) / .35) ** 2))
        look(arm, 6.0 * math.sin(2 * math.pi * t / 7.3))
        return 1.0


class Laugh:
    """Two laughs: shoulders shaking, the head tipped back, a hand to the belly; a smile between."""
    BURSTS = ((.3, .7, 3.0, 3.6, 1.0), (7.0, 7.3, 8.6, 9.2, .65))

    def __call__(self, arm, t, seconds):
        left, front, up = body(arm)
        w = max(env(t, a, b, c, d) * k for a, b, c, d, k in self.BURSTS)
        if w <= 0:
            return 0.0
        shake = math.sin(2 * math.pi * 4.6 * t) * (.5 + .5 * math.sin(2 * math.pi * .9 * t))
        lean(arm, left, 7.0 * w + 1.6 * shake * w)
        nod(arm, left, -12.0 * w + 2.5 * shake * w)
        for s in 'lr':
            c = arm.pose.bones['clavicle_' + s]
            G.rotate_about(arm, c, Quaternion(front if s == 'l' else -front, math.radians(-3.0 * w * (1 + .5 * shake))), G.head_of(arm, 'clavicle_' + s))
        right = -left
        belly = G.head_of(arm, 'pelvis') + front * .2 + up * .22 + right * .03
        reach_arm(arm, 'r', belly, right * .7 - up * .35 - front * .2, front * -.2 + left * .9 - up * .2, palm=-front)
        curl(arm, 'r', {'index': 15, 'middle': 18, 'ring': 22, 'pinky': 25})
        return w


class Wave:
    """A wave of the right hand, raised beside the head, then lowered."""
    def __call__(self, arm, t, seconds):
        left, front, up = body(arm)
        w = env(t, .4, 1.0, 3.9, 4.7)
        if w <= 0:
            return 0.0
        right = -left
        swing = math.radians(20.0 * math.sin(2 * math.pi * 2.1 * (t - 1.0)) * env(t, .8, 1.1, 3.7, 4.0))
        u = right * .85 + up * .38 + front * .3
        l = Quaternion(front, -swing) @ (up * .95 + right * .12 + front * .12)
        pose_arm(arm, 'r', u, l, l, palm=front * .9 + left * .15, weight=1.0)
        curl(arm, 'r', {'index': -4, 'middle': -2, 'ring': 0, 'pinky': 2})
        tilt(arm, front, -2.5 * w)
        nod(arm, left, -3.0 * w)
        return w


class Clap:
    """Clapping in front of the chest on the song's beat, then the hands lowered."""
    def __call__(self, arm, t, seconds):
        left, front, up = body(arm)
        w = env(t, .2, .7, 6.4, 7.2)
        if w <= 0:
            return 0.0
        chest = G.head_of(arm, 'spine_05')
        middle = chest + front * .34 - up * .06
        gap = .17 * math.sin(math.pi * (t - .7) / BEAT) ** 2 if t > .7 else .17
        point = (front * .7 + up * .6).normalized()
        for s in 'lr':
            out = outward(s, left)
            wrist = middle + out * (.035 + gap / 2) - point * .075
            reach_arm(arm, s, wrist, out * .8 - up * .55, point - out * .12, palm=-out)
            curl(arm, s, {'index': 4, 'middle': 5, 'ring': 7, 'pinky': 9})
        nod(arm, left, -2.0 * w)
        return w


class Point:
    """Points up and ahead at the sky with the right hand, then lowers it and keeps looking."""
    def __call__(self, arm, t, seconds):
        left, front, up = body(arm)
        right = -left
        w_arm = env(t, .6, 1.4, 5.0, 6.0)
        w_head = env(t, .3, 1.5, seconds - 2.0, seconds)
        nod(arm, left, -20.0 * w_head)
        look(arm, -6.0 * w_head)
        if w_arm > 0:
            d = front * .6 + up * .78 + right * .2
            pose_arm_mix(arm, 'r', d, d, d, -right * .4 - front * .3, w_arm)
            curl(arm, 'r', {'index': 0, 'middle': 75 * w_arm, 'ring': 85 * w_arm, 'pinky': 90 * w_arm})
        return 1.0


class LookUp:
    """Looking up at the sky, a slow turn now and then."""
    def __call__(self, arm, t, seconds):
        left, front, up = body(arm)
        w = env(t, .2, 2.0, seconds - 1.0, seconds + 1)
        nod(arm, left, -18.0 * w)
        look(arm, w * (9.0 * math.sin(2 * math.pi * t / 9.0) + 4.0 * math.sin(2 * math.pi * t / 4.3)))
        lean(arm, left, 3.0 * w)
        return 1.0


class Sway:
    """A gentle dance to the song: the weight from foot to foot once a bar, a dip on each beat, loose arms."""
    def __call__(self, arm, t, seconds):
        left, front, up = body(arm)
        w = env(t, 0.0, 1.2, seconds - 1.0, seconds + 1)
        ankles = {s: G.head_of(arm, LEG[s][2]).copy() for s in 'lr'}
        side = .045 * math.sin(2 * math.pi * t / BAR) * w
        dip = -.022 * (.5 - .5 * math.cos(2 * math.pi * t / BEAT)) * w
        move_pelvis(arm, by=left * side + up * dip)
        turn_pelvis(arm, (0, 0, 1), 6.0 * math.sin(2 * math.pi * t / BAR + .6) * w)
        plant_feet(arm, ankles, left)
        tilt(arm, front, -5.0 * math.sin(2 * math.pi * t / BAR) * w)
        for s in 'lr':
            out = outward(s, left)
            phase = 2 * math.pi * t / BAR + (0 if s == 'l' else math.pi)
            u = -up + front * .3 + out * .3
            l = front * .7 + up * (.45 + .2 * math.sin(phase)) + out * .1
            pose_arm_mix(arm, s, u, l, l + up * .2, -out * .5 + up * .5, w)
            curl(arm, s, {'index': 10 * w, 'middle': 15 * w, 'ring': 20 * w, 'pinky': 25 * w})
        nod(arm, left, 3.0 * math.sin(2 * math.pi * t / BEAT) * w)
        return 1.0


class Sit:
    """Seated: on a bench (seat height h) with the hands on the thighs, or on the ground with the forearms on the
    knees. `talk` adds the right hand's talking (a Talk with its own seed)."""
    def __init__(self, seat, talk=None, up=False):
        self.seat, self.talk, self.up = seat, talk, up

    def __call__(self, arm, t, seconds):
        square_hips(arm)
        left, front, up = body(arm, square=True)
        ground = self.seat < .2
        pelvis = G.head_of(arm, 'pelvis')
        back = 18.0 if ground else 9.0
        move_pelvis(arm, to=(pelvis.x, pelvis.y, self.seat + .095))
        turn_pelvis(arm, left, -back)
        lean(arm, left, -(back * .75))
        for s in 'lr':
            hip = G.head_of(arm, LEG[s][0])
            out = outward(s, left)
            ahead = .58 if ground else .44
            ankle = hip + front * ahead + out * (.11 if ground else .07)
            ankle.z = ANKLE_Z
            reach_leg(arm, s, ankle, front * .7 + up * .7 + out * .15, (front - up * .5).normalized())
        breathe = .01 * math.sin(2 * math.pi * t / 4.1)
        for s in 'lr':
            out = outward(s, left)
            knee = G.head_of(arm, LEG[s][1])
            hip = G.head_of(arm, LEG[s][0])
            if ground:
                wrist = knee + up * (.05 + breathe) + out * .02 - front * .06
                reach_arm(arm, s, wrist, out * .8 - front * .3, front * .7 - out * .6 - up * .3, palm=-up * .6 - out * .4)
            else:
                wrist = hip.lerp(knee, .62) + up * (.075 + breathe) + out * .045
                reach_arm(arm, s, wrist, out * .7 - front * .5, front * .8 - up * .5 - out * .2, palm=-up)
            curl(arm, s, {'index': 18, 'middle': 24, 'ring': 30, 'pinky': 36})
        if self.talk is not None:
            # The right hand lifts from the thigh into the talking gestures.
            w = min(max(keys(self.talk.lift['r'], t), 0.0), 1.0)
            if w > .01:
                spread, high, start = self.talk.phrase(t)
                right = -left
                u = -up * .9 + front * .45 + right * .2
                l = front * .85 + up * (.3 + high) + right * (spread * .5 - .15)
                pose_arm_mix(arm, 'r', u, l, front * .75 + right * .2 * spread, up * .8 - right * .25, w)
                if start is not None:
                    nod(arm, left, 4.0 * math.exp(-((t - start - .25) / .35) ** 2))
            look(arm, 7.0 * math.sin(2 * math.pi * t / 6.7))
        if self.up:
            # Looking up at the sky, leaning back a little more, a slow turn now and then.
            w = env(t, .2, 2.2, seconds - 1.0, seconds + 1)
            lean(arm, left, 6.0 * w)
            nod(arm, left, -24.0 * w)
            look(arm, w * (10.0 * math.sin(2 * math.pi * t / 11.0) + 3.0 * math.sin(2 * math.pi * t / 4.7)))
        return 1.0


MOVES = {
    # name: (seconds, the layer, where in the idle it starts, frames)
    'Idle': (20.0, None, 0),
    'TalkA': (20.0, Talk(20.0, 7), 0),
    'TalkB': (20.0, Talk(20.0, 31), 90),
    'Laugh': (12.0, Laugh(), 40),
    'Wave': (8.0, Wave(), 120),
    'Clap': (9.0, Clap(), 60),
    'Point': (12.0, Point(), 20),
    'LookUp': (16.0, LookUp(), 150),
    'Sway': (28.0, Sway(), 0),
    'SitBench': (20.0, Sit(.46), 0),
    'SitBenchTalk': (20.0, Sit(.46, Talk(20.0, 53)), 80),
    'SitGround': (20.0, Sit(.0), 30),
    'SitGroundUp': (20.0, Sit(.0, up=True), 110),
}


def blend(a, b, w):
    return {n: Matrix.LocRotScale(a[n].to_translation().lerp(b[n].to_translation(), w), a[n].to_quaternion().slerp(b[n].to_quaternion(), w),
                                  Vector((1, 1, 1))) for n in a}


def build(name):
    seconds, layer, start = MOVES[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(SOURCE))
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    idle = arm.animation_data.action
    scene = bpy.context.scene
    scene.render.fps = FPS
    names = [b.name for b in arm.pose.bones]
    for b in arm.pose.bones:
        b.rotation_mode = 'QUATERNION'
    idle_len = int(idle.frame_range[1])
    last = 1 + int(round(seconds * FPS))
    bases = {}
    for frame in range(1, last + 1):
        scene.frame_set(1 + (start + frame - 1) % (idle_len - 1))
        bases[frame] = {n: arm.pose.bones[n].matrix_basis.copy() for n in names}
    arm.animation_data.action = None
    G.set_base(arm, bases[1])
    G.PALM_SIGNS = G.palm_signs(arm)
    G.MISSES.clear()
    poses = {}
    for frame in range(1, last + 1):
        G.set_base(arm, bases[frame])
        if layer is None:
            poses[frame] = bases[frame]
            continue
        t = (frame - 1) / FPS
        w = layer(arm, t, seconds)
        posed = {n: arm.pose.bones[n].matrix_basis.copy() for n in names}
        poses[frame] = posed if w >= .999 else (bases[frame] if w <= .001 else blend(bases[frame], posed, w))
    if G.MISSES:
        print('REACH', name, len(G.MISSES), 'misses, worst', max(G.MISSES, key=lambda m: m[1]), flush=True)
    action = bpy.data.actions.new('A_Finale_' + name)
    arm.animation_data.action = action
    previous = {}
    for frame in range(1, last + 1):
        for n, basis in poses[frame].items():
            arm.pose.bones[n].matrix_basis = basis
        for b in arm.pose.bones:
            q = b.rotation_quaternion.copy()
            was = previous.get(b.name)
            if was is not None and q.dot(was) < 0:
                q.negate()
                b.rotation_quaternion = q
            previous[b.name] = q.copy()
            b.keyframe_insert('location', frame=frame)
            b.keyframe_insert('rotation_quaternion', frame=frame)
    # The fastest turns frame to frame (a flip shows as a spike).
    worst, was = [], {}
    tracked = [b for b in arm.pose.bones if b.name.startswith(('pelvis', 'spine', 'neck', 'head', 'thigh', 'calf', 'foot', 'clavicle', 'upperarm', 'lowerarm', 'hand_'))]
    for frame in range(1, last + 1):
        scene.frame_set(frame)
        for b in tracked:
            m = (arm.matrix_world @ b.matrix).to_quaternion()
            if b.name in was:
                a = math.degrees(m.rotation_difference(was[b.name]).angle) % 360
                worst.append((round(min(a, 360 - a), 1), b.name, round((frame - 1) / FPS, 2)))
            was[b.name] = m
    worst.sort(reverse=True)
    print('SPIN', name, worst[:4], flush=True)
    scene.frame_start, scene.frame_end = 1, last
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / ('A_Finale_%s.fbx' % name)
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=str(out), use_selection=True, object_types={'ARMATURE'}, add_leaf_bones=False, bake_anim=True,
                             bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_step=1, bake_anim_simplify_factor=0.0,
                             apply_unit_scale=True, primary_bone_axis='Y', secondary_bone_axis='X')
    print('MOVE', name, out, last, 'frames', flush=True)


def main():
    wanted = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MOVES)
    for name in wanted:
        build(name)


if __name__ == '__main__':
    main()
