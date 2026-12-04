"""The elemental monsters' moves: every clip the game plays on a monster, with its feet on the ground.

  Art/Meshes/Monsters/Rigged/A_MN_<Name>_<Clip>.fbx    Idle, Walk, Stun, Lunge, Sweep, Bolt, Volley, Pounce, Cast,
                                                       and Swim (the Walk again) and Strike (the Lunge again), the
                                                       two names the placed monsters still ask for
  Art/Meshes/Monsters/Rigged/moves.json                lengths, walking speed, planted feet and the checks' results
  Art/Meshes/Monsters/Rigged/SK_MN_<Name>.fbx          the mesh on its skeleton: with --skeleton, and by itself
                                                       whenever the one there is not from the rig the clips are from
  Saved/Creatures/strips/<Name>.png                    only with --preview: eight moments of every clip, from the side

Run:
  blender -b --python-exit-code 1 --python Tools/build_physis_monster_moves.py -- [Name ...] [--preview] [--skeleton] [--fresh] [--out DIR]
then import the clips in the editor. --fresh builds the rigs again (Saved/Creatures/rigs/<Name>.blend, the monster on
its skeleton as Tools/build_physis_monsters.py builds it; they are also built again by themselves when a model, a
skeleton or that script has changed). --out DIR writes everything, the strip too, into DIR and nothing into Art: for
trying poses. The clips and SK_MN_<Name>.fbx must come from the same rig: moves.json keeps the mark of the rig its
folder's files were written from (`rig`), and the skeleton is written again when the mark has changed.

Why: the author, 2026-11-28: "We need to make the creatures have proper attack animations that stay on the ground
at ALL times unless they jump." Until then a monster had a walk and one strike made of turned bones only, so its
feet went wherever its legs' turns took them, and the game moved the body about by itself. Here a foot is put where
it has to be and the leg is worked out from that.

A pose is what build_physis_monsters.py calls a pose, {bone: rotation vector} in the game's axes (x forward, y left,
z up; about +y a positive turn pitches the nose down), with three things more:

  'Body': (x, y, z)        the body shifted, in model units (the bones that hang from Root are moved)
  '<Leg>.step': (x, y, z)  a foot on the ground moved from where it stands (the stepping foot of the walk)
  '<Leg>.free': 0 to 1     at 1 the foot leaves the ground and goes with the bone its leg hangs from, as at rest
  '<Leg>.reach': (x, y, z) a free foot moved from there, in that bone's axes
  '<Leg>.turn': (x, y, z)  the foot turned: about its toe on the ground, about its ankle in the air

A leg is every <Leg>_Upper, <Leg>_Lower (and <Leg>_Foot) named in RIGS. Whatever a pose says of the body, a leg that
is not free is then solved so that its toe stays on its place: the ankle is found from the toe, the knee from hip and
ankle (it bends in the plane it bends in at rest, carried by the body, and is turned aside before it would go into
the ground), and the foot is turned back to lie as it lay at rest. A leg too short for its place lifts its heel; if
that is not enough the body sinks until the leg reaches, so a foot never leaves its place because a pose asked too
much. The toe and the sole of each foot are measured on the skin (measure_soles), not taken from the joints, and no
part of a sole is let under the ground, in the air either. The Seraph has no legs: its robe's hem is its one foot,
and its body rides at the height that leaves the hem on the ground.

A clip is a function of time that gives what is added to the stance. The stance is the first moment of the walk:
every clip starts and ends in it, because the game changes clips without blending. Times are the game's (the table
in CLIPS); it fires its blows by them, so they are not to be moved. No clip travels: the game moves the actor.
A clip is written a whole number of frames long (Lunge, 1.35 s, is 41 frames), and stands in the stance at the end.

Checks, per clip and frame, in centimetres (CHECK lines, and moves.json): `drift` is how far a foot that the table
says is planted is from its place (its toe over the ground, and its sole off the ground); `under` is how far any
bone end is under the ground (the mesh's lowest point at rest); `mesh_under` is the same for the skinned mesh
itself, every vertex; `blender` is the difference between the positions worked out here and the ones Blender gives
the keyed bones; `ends` is how far the first frame is from the stance or the last frame from the first. More than
2 cm of drift or under fails the run.
"""
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_physis_monsters as monsters   # noqa: E402
from build_physis_monsters import FBX, FPS, MONSTERS, TAU, smooth   # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Art/Meshes/Monsters/Rigged'
RIG_FILES = ROOT / 'Saved/Creatures/rigs'
STRIPS = ROOT / 'Saved/Creatures/strips'
STRAIGHT = 0.985   # a leg is stretched no further than this part of its length: nearer to straight the knee snaps
ALLOWED = 2.0      # cm a planted foot may be from its place, or anything under the ground
TILE = (320, 288)  # a preview picture

# The game's timeline of each clip: its length in seconds, whether it loops, and when which feet must be on the
# ground ('all', or 'hind': the feet it stands on when it rears). Walk's planted times are its own steps.
CLIPS = {
    'Idle': (3.0, True, [(0.0, 3.0, 'all')]),
    'Walk': (None, True, []),
    'Stun': (2.0, True, [(0.0, 2.0, 'all')]),
    'Lunge': (1.35, False, [(0.0, 0.60, 'all'), (1.05, 1.35, 'all')]),
    'Sweep': (1.5, False, [(0.0, 1.5, 'hind'), (0.90, 1.5, 'all')]),
    'Bolt': (1.1, False, [(0.0, 1.1, 'all')]),
    'Volley': (1.9, False, [(0.0, 1.9, 'all')]),
    'Pounce': (2.2, False, [(0.0, 1.0, 'all'), (1.57, 2.2, 'fore'), (1.70, 2.2, 'all')]),
    'Cast': (2.5, False, [(0.0, 2.5, 'hind')]),
}
# The moments shown on a preview strip: the end of the wind-up, the blow and the recovery among them.
MOMENTS = {
    'Idle': (0.0, 0.4, 0.8, 1.2, 1.5, 1.9, 2.3, 2.7),
    'Stun': (0.0, 0.25, 0.5, 0.8, 1.1, 1.4, 1.7, 1.9),
    'Lunge': (0.0, 0.30, 0.57, 0.67, 0.73, 0.80, 0.93, 1.15),
    'Sweep': (0.0, 0.35, 0.63, 0.80, 0.87, 1.00, 1.20, 1.40),
    'Bolt': (0.0, 0.25, 0.53, 0.60, 0.63, 0.73, 0.90, 1.03),
    'Volley': (0.0, 0.45, 0.83, 0.90, 1.13, 1.33, 1.57, 1.80),
    'Pounce': (0.0, 0.50, 0.93, 1.03, 1.27, 1.50, 1.60, 1.90),
    'Cast': (0.0, 0.45, 0.90, 1.03, 1.30, 1.70, 2.07, 2.33),
}
ALIASES = {'Swim': 'Walk', 'Strike': 'Lunge'}   # the old names, which the placed monsters ask for


# ---------------------------------------------------------------- turns

def turned(vector):
    """The rotation matrix of a rotation vector (axis times angle)."""
    v = np.asarray(vector, float)
    angle = float(np.linalg.norm(v))
    if angle < 1e-12:
        return np.eye(3)
    x, y, z = v / angle
    c, s = math.cos(angle), math.sin(angle)
    k = 1.0 - c
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])


def turn_of(matrix):
    """The rotation vector of a rotation matrix (turns of less than half a circle)."""
    axis = np.array([matrix[2, 1] - matrix[1, 2], matrix[0, 2] - matrix[2, 0], matrix[1, 0] - matrix[0, 1]])
    s = float(np.linalg.norm(axis))
    if s < 1e-12:
        return np.zeros(3)
    return axis / s * math.atan2(s, float(np.trace(matrix)) - 1.0)


def between(a, b, k):
    """The turn that is the part k of the way from turn a to turn b."""
    return a @ turned(turn_of(a.T @ b) * k)


def frame(along, normal):
    """Axes with x along a bone and y as near `normal` as a right angle to the bone allows."""
    x = along / np.linalg.norm(along)
    y = normal - x * float(normal @ x)
    y = y / np.linalg.norm(y)
    return np.column_stack([x, y, np.cross(x, y)])


# ---------------------------------------------------------------- poses in time

EASE = {'smooth': smooth, 'in': lambda k: k ** 2.2, 'out': lambda k: 1.0 - (1.0 - k) ** 2.2, 'even': lambda k: k}


def plus(pose, more):
    """A pose with another added to it."""
    out = dict(pose)
    for name, value in more.items():
        out[name] = np.asarray(out.get(name, 0.0), float) + np.asarray(value, float)
    return out


def keyed(t, keys):
    """keys: [(time, pose)] or [(time, pose, ease)], in order. The pose at t between the two keys round it; `ease`
    says how the later key is come to: 'smooth' (the usual), 'in' (it gathers speed: a blow), 'out' (it slows)."""
    if t <= keys[0][0]:
        return dict(keys[0][1])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = EASE[b[2] if len(b) > 2 else 'smooth']((t - a[0]) / (b[0] - a[0]))
            return {name: np.asarray(a[1].get(name, 0.0), float) * (1 - k) + np.asarray(b[1].get(name, 0.0), float) * k for name in set(a[1]) | set(b[1])}
    return dict(keys[-1][1])


def played(keys, late=None, seconds=None):
    """A clip from its keys. late: {bone: seconds} lets tails and wings follow that much behind the body; the delay
    fades in over the clip's first 0.4 s and out over its last 0.5 s, so that the clip still ends in the stance."""
    end = seconds or keys[-1][0]

    def clip(t):
        pose = keyed(t, keys)
        for name, delay in (late or {}).items():
            behind = t - delay * smooth(t / 0.4) * smooth((end - t) / 0.5)
            if name in pose or any(name in key[1] for key in keys):
                pose[name] = keyed(behind, keys).get(name, np.zeros(3))
        return pose
    return clip


def wave(t, seconds, phase=0.0, times=1):
    """A sine that is nought at the start of a loop and comes round with it."""
    return math.sin(TAU * times * t / seconds + phase) - math.sin(phase)


# ---------------------------------------------------------------- the skeleton, forwards and back

class Leg:
    pass


class Skeleton:
    """One monster's bones as arrays in model units, with its legs and the places its feet stand on."""

    def __init__(self, name):
        spec, rig = MONSTERS[name], RIGS[name]
        self.name, self.rig = name, rig
        self.names = [row[0] for row in spec['bones']]
        self.index = {bone: k for k, bone in enumerate(self.names)}
        self.parent = [self.index.get(row[1], -1) for row in spec['bones']]
        self.head = np.array([row[2] for row in spec['bones']], float)
        self.tail = np.array([row[3] for row in spec['bones']], float)
        self.body = [k for k, parent in enumerate(self.parent) if parent == 0]   # what hangs from Root carries the body
        gait = rig['gait']
        soles = RIG_FILES / (name + '.json')   # where the skin of each foot meets the ground (measure_soles)
        soles = json.loads(soles.read_text()) if soles.exists() else {}
        self.legs = []
        for leg_name, bend in rig['legs'].items():
            leg = Leg()
            leg.name = leg_name
            leg.upper, leg.lower = self.index[leg_name + '_Upper'], self.index[leg_name + '_Lower']
            leg.foot = self.index.get(leg_name + '_Foot')
            leg.last = leg.lower if leg.foot is None else leg.foot   # the bone the toe is part of
            leg.parent = self.parent[leg.upper]
            hip, knee = self.head[leg.upper], self.head[leg.lower]
            # the toe is the foremost point of the sole; a leg with no foot bone ends in its toe. `sole` is the skin
            # of the foot that could touch the ground, as points that go with the bone
            leg.toe = np.array(soles[leg_name]['toe']) if leg_name in soles else self.tail[leg.last]
            leg.sole = np.array(soles[leg_name]['sole']) if leg_name in soles else leg.toe[None]
            leg.ankle = leg.toe if leg.foot is None else self.head[leg.foot]
            leg.upper_length, leg.lower_length = float(np.linalg.norm(knee - hip)), float(np.linalg.norm(leg.ankle - knee))
            leg.length = leg.upper_length + leg.lower_length
            along = (leg.ankle - hip) / np.linalg.norm(leg.ankle - hip)
            # the axis its knee turns about: from the way the knee stands off the line from hip to ankle at rest, or,
            # where a leg is modelled straight, from RIGS ('back': the joint goes backwards as the leg folds)
            off = (knee - hip) - along * float((knee - hip) @ along)
            if bend is None:
                assert np.linalg.norm(off) > 0.03 * leg.length, '%s %s is straight at rest: say in RIGS which way it bends' % (name, leg_name)
                leg.hinge = np.cross(along, off / np.linalg.norm(off))
            else:
                leg.hinge = np.array({'back': (0.0, 1.0, 0.0), 'fore': (0.0, -1.0, 0.0)}[bend])
            side = np.cross(leg.hinge, along)
            normal = np.cross(along, side / np.linalg.norm(side))
            leg.upper_frame, leg.lower_frame = frame(knee - hip, normal), frame(leg.ankle - knee, normal)
            leg.fore = leg_name in rig.get('fore', ())
            # how near the ground its knee may come: a tenth of the leg's length, or what RIGS says for a thick thigh
            leg.knee_low = next((low for start, low in rig.get('knees', {}).items() if leg_name.startswith(start)), 0.1 * leg.length)
            # where it stands in the stance: where the walk has it at its first moment
            leg.spot = leg.toe + np.array([stand(gait, leg_name), 0.0, 0.0])
            self.legs.append(leg)
        self.hem = self.index.get(rig.get('hem'))
        self.feet = [self.names[leg.last] for leg in self.legs] + ([rig['hem']] if self.hem is not None else [])

    def toe(self, leg, heads, whole):
        """Where a leg's toe is, the bones standing as `forward` gives them, and the height of its sole's lowest point."""
        low = (heads[leg.last] + (leg.sole - self.head[leg.last]) @ whole[leg.last].T)[:, 2].min()
        return heads[leg.last] + whole[leg.last] @ (leg.toe - self.head[leg.last]), float(low)

    def forward(self, turns, shift):
        """Where every bone is: heads, tails, and the turn each bone has had in all (3x3, model axes)."""
        heads, tails, whole = np.zeros_like(self.head), np.zeros_like(self.tail), np.zeros((len(self.names), 3, 3))
        for k, parent in enumerate(self.parent):
            if parent < 0:
                whole[k], heads[k] = turns[k], self.head[k]
            else:
                whole[k] = whole[parent] @ turns[k]
                heads[k] = heads[parent] + whole[parent] @ (self.head[k] - self.head[parent]) + (shift if parent == 0 else 0.0)
            tails[k] = heads[k] + whole[k] @ (self.tail[k] - self.head[k])
        return heads, tails, whole

    def solve(self, pose):
        """A pose worked out: each bone's turn (3x3, in the frame its posed parent carries) and the body's shift."""
        turns = np.array([turned(pose[bone]) if bone in pose else np.eye(3) for bone in self.names])
        shift = np.zeros(3) + np.asarray(pose.get('Body', 0.0), float)
        if self.hem is not None:
            shift = self.hemmed(pose, turns, shift)
        heads, _, whole = self.forward(turns, shift)
        # The body gives way before a foot leaves its place: it sinks as far as the leg that is most too short needs.
        on_ground = []
        for leg in self.legs:
            free = min(max(float(np.asarray(pose.get(leg.name + '.free', 0.0)).ravel()[0]), 0.0), 1.0)
            place = leg.spot + np.asarray(pose.get(leg.name + '.step', 0.0), float)
            on_ground.append((leg, free, place, turned(pose.get(leg.name + '.turn', 0.0))))
        sink = max([self.standing(leg, whole[leg.parent], heads[leg.upper], place, turn)[0] * (1 - free) for leg, free, place, turn in on_ground] or [0.0])
        if sink > 0.0:
            shift = shift - np.array([0.0, 0.0, sink])
            heads, _, whole = self.forward(turns, shift)
        for leg, free, place, turn in on_ground:
            carried, hip = whole[leg.parent], heads[leg.upper]
            _, ankle, foot = self.standing(leg, carried, hip, place, turn)
            if free > 0.0:   # in the air: with the bone the leg hangs from, as far as it is free
                loose = heads[leg.parent] + carried @ (leg.ankle - self.head[leg.parent] + np.asarray(pose.get(leg.name + '.reach', 0.0), float))
                ankle, foot = ankle * (1 - free) + loose * free, between(foot, carried @ turn, free)
                if leg.foot is not None:   # and no part of its sole under the ground it left
                    ankle = ankle + (0.0, 0.0, max(0.0, leg.spot[2] - float((ankle + (leg.sole - leg.ankle) @ foot.T)[:, 2].min())))
            upper, lower, ankle = self.bent(leg, carried, hip, ankle)
            turns[leg.upper], turns[leg.lower] = carried.T @ upper, upper.T @ lower
            if leg.foot is not None:
                turns[leg.foot] = lower.T @ foot
        return turns, shift

    def bent(self, leg, carried, hip, ankle):
        """A leg's two bones, the ankle given: their whole turns, and the ankle. A leg with no foot bone stands on
        the tip of its lower bone, which its own bending turns: it is bent again with the ankle lifted until none of
        the tip's skin is under the ground."""
        for attempt in range(4):
            reach = ankle - hip
            far = float(np.linalg.norm(reach))
            along = reach / far
            far = min(max(far, abs(leg.upper_length - leg.lower_length) + 0.02 * leg.length), leg.length * STRAIGHT)
            side = np.cross(carried @ leg.hinge, along)
            side = side / np.linalg.norm(side)
            c = (leg.upper_length ** 2 + far ** 2 - leg.lower_length ** 2) / (2 * leg.upper_length * far)
            out = leg.upper_length * math.sqrt(max(0.0, 1 - c * c))
            knee = hip + leg.upper_length * c * along + out * side
            if knee[2] < leg.spot[2] + leg.knee_low:   # a knee is not bent into the ground: it is turned up about the leg
                up = np.array([0.0, 0.0, 1.0]) - along * along[2]
                if np.linalg.norm(up) > 1e-6 and out > 1e-9:
                    up = up / np.linalg.norm(up)
                    wanted = (leg.spot[2] + leg.knee_low - knee[2] + out * side[2]) / out   # the height its side of the leg must have
                    if wanted < up[2]:
                        low, high = 0.0, 1.0
                        for _ in range(20):
                            mix = (low + high) / 2
                            trial = side * (1 - mix) + up * mix
                            low, high = (mix, high) if (trial / np.linalg.norm(trial))[2] < wanted else (low, mix)
                        side = side * (1 - high) + up * high
                    else:
                        side = up
                    side = side / np.linalg.norm(side)
                    knee = hip + leg.upper_length * c * along + out * side
            normal = np.cross(along, side)
            upper, lower = frame(knee - hip, normal) @ leg.upper_frame.T, frame(hip + far * along - knee, normal) @ leg.lower_frame.T
            if leg.foot is not None:
                break
            under = leg.spot[2] - float((knee + (leg.sole - self.head[leg.lower]) @ lower.T)[:, 2].min())
            if under < 1e-6:
                break
            ankle = ankle + (0.0, 0.0, under)
        return upper, lower, ankle

    def standing(self, leg, carried, hip, place, turn):
        """A leg that stands with its toe on `place`: (how far the body must sink for the leg to reach, the ankle's
        place, the foot's turn). The pose may have turned the foot about its toe; beyond that the heel is lifted,
        straight up over the toe and never down or to a side, as little as lets the leg reach its ankle, and the
        foot is raised by whatever part of its sole the turning would put under the ground. The body has to sink
        only when the leg is too short however the heel is lifted."""
        length = leg.length * STRAIGHT

        def need(ankle):   # the sinking that brings the hip within the leg's length of this ankle
            over = hip - ankle
            across = over[0] ** 2 + over[1] ** 2
            return max(0.0, over[2] - math.sqrt(length ** 2 - across)) if across < length ** 2 else math.inf
        if leg.foot is None:
            ankle = self.bent(leg, carried, hip, place)[2]
            return (need(ankle) if need(ankle) < math.inf else 0.0), ankle, turn
        spoke = turn @ (leg.ankle - leg.toe)
        axis = np.cross(spoke, (0.0, 0.0, 1.0))
        upright = math.acos(min(1.0, max(-1.0, spoke[2] / float(np.linalg.norm(spoke))))) if np.linalg.norm(axis) > 1e-9 else 0.0
        axis = axis / np.linalg.norm(axis) if upright > 0.0 else np.array([0.0, 1.0, 0.0])

        def lifted(angle):   # the heel lifted by this angle: the ankle and the foot's turn
            foot = turned(axis * angle) @ turn
            under = leg.spot[2] - (place[2] + float(((leg.sole - leg.toe) @ foot.T)[:, 2].min()))
            return place + foot @ (leg.ankle - leg.toe) + (0.0, 0.0, max(0.0, under)), foot
        angles = [upright * k / 12 for k in range(13)]
        needs = [need(lifted(angle)[0]) for angle in angles]
        k = next(k for k, value in enumerate(needs) if value <= min(needs) + 1e-5)   # the least lifting among the best
        angle = angles[k]
        if k > 0 and needs[k] <= 1e-5:   # between the last that does not reach and the first that does
            low, high = angles[k - 1], angles[k]
            for _ in range(20):
                angle = (low + high) / 2
                low, high = (angle, high) if need(lifted(angle)[0]) > 0.0 else (low, angle)
            angle = high
        return (needs[k] if needs[k] < math.inf else 0.0,) + lifted(angle)

    def hemmed(self, pose, turns, shift):
        """The Seraph: its robe is turned to keep the hem on its place, and the body rides at the height that the
        robe's length then gives. A free hem ('<Robe>.free') goes with the hips as the pose turns it."""
        robe, hips = self.hem, self.parent[self.hem]
        free = min(max(float(np.asarray(pose.get(self.names[robe] + '.free', 0.0)).ravel()[0]), 0.0), 1.0)
        hang = self.tail[robe] - self.head[robe]
        length = float(np.linalg.norm(hang))
        place = self.tail[robe] + np.asarray(pose.get(self.names[robe] + '.step', 0.0), float)
        head = self.head[robe] + shift
        across = float(np.linalg.norm((head - place)[:2]))
        shift = shift.copy()
        shift[2] = shift[2] * free + (place[2] + math.sqrt(max(length ** 2 - across ** 2, 0.0)) - self.head[robe][2]) * (1 - free)
        to = place - (self.head[robe] + shift)
        axis = np.cross(hang / length, to / np.linalg.norm(to))
        s = float(np.linalg.norm(axis))
        aimed = turned(axis / s * math.asin(min(s, 1.0))) if s > 1e-9 else np.eye(3)
        carried = turns[hips]   # the hips hang from Root, which never turns
        turns[robe] = carried.T @ between(aimed, carried @ turns[robe], free)
        return shift


# ---------------------------------------------------------------- walking

def stand(gait, leg):
    """Where a foot stands in the stance, along x from its place at rest: where its step has it when the walk begins."""
    return gait.get('centre', {}).get(leg, 0.0) + gait['stride'] * (0.5 - gait['beat'][leg] / gait['duty'])


def step(gait, leg, t):
    """A walking foot at t, from where it stands in the stance: (forward, up, how far through its swing or None).
    On the ground it goes back under the body at the body's speed; in the air it is carried forward and set down
    with no speed over the ground, so nothing slides at gait['stride'] / gait['duty'] a cycle."""
    stride, duty = gait['stride'], gait['duty']
    s = (t / gait['seconds'] + gait['beat'][leg]) % 1.0
    if s < duty:
        x, up, swing = stride * (0.5 - s / duty), 0.0, None
    else:
        swing = (s - duty) / (1 - duty)
        x = stride * (-0.5 + (smooth(swing) - (s - duty)) / duty)
        up = next(lift for kind, lift in gait['lift'].items() if leg.startswith(kind)) * 0.5 * (1 - math.cos(TAU * swing))
    return x - stride * (0.5 - gait['beat'][leg] / duty), up, swing


def walk(name, t):
    """The walk: the old walk's body (build_physis_monsters.py), its legs replaced by steps."""
    gait = RIGS[name]['gait']
    seconds, old = gait['seconds'], MONSTERS[name]['anims']['Swim'][1]
    pose = {bone: np.asarray(turn, float) * gait.get('body', 1.0) for bone, turn in old(t, seconds).items()}
    p = TAU * t / seconds
    pose['Body'] = np.array([0.0, gait.get('sway', 0.0) * math.sin(p), -gait['low'] + gait.get('bob', 0.0) * math.cos(2 * p)])
    if 'carry' in gait:   # how the body is carried all through the walk, and so in the stance
        pose = plus(pose, gait['carry'])
    for leg in gait['beat']:
        x, up, swing = step(gait, leg, t)
        pose[leg + '.step'] = np.array([x, 0.0, up])
        if swing is not None:   # the foot hangs toes down as it is carried forward
            pose[leg + '.turn'] = np.array([0.0, gait.get('droop', 0.0) * math.sin(math.pi * swing) ** 2, 0.0])
    return pose


# ---------------------------------------------------------------- Pyre Lion

# Its forelegs are modelled straight, so the chest can only sink where the forefeet are ahead of it or the elbows
# fold; and its skin tears where a thigh turns far. So it crouches chest first, the haunches a little, and draws back.
LION_TAIL = {'Tail1': 0.05, 'Tail2': 0.10, 'Tail3': 0.16}


def lion_idle(t):
    """It breathes, looks slowly round and its tail swings."""
    breath = 0.5 * (1 - math.cos(TAU * t / 3.0))
    return {'Body': (0, 0.006 * wave(t, 3.0), -0.007 * breath), 'Spine': (0, -0.012 * breath, 0), 'Chest': (0, -0.02 * breath, 0),
            'Neck': (0, 0.03 * breath, 0.10 * wave(t, 3.0)), 'Head': (0, -0.02 * breath, 0.14 * wave(t, 3.0, -0.5)),
            'Tail1': (0, 0.05 * wave(t, 3.0, 0, 2), 0.20 * wave(t, 3.0)), 'Tail2': (0, 0.06 * wave(t, 3.0, -0.7, 2), 0.28 * wave(t, 3.0, -0.7)),
            'Tail3': (0, 0, 0.34 * wave(t, 3.0, -1.4))}


def lion_stun():
    """Its head sinks to its knees and swings from side to side, the body rocking after it."""
    low = {'Body': (0.0, 0, -0.025), 'Pelvis': (0, 0.03, 0), 'Chest': (0, 0.10, 0), 'Neck': (0, 0.42, 0.15), 'Head': (0, 0.34, 0.2),
           'Tail1': (0, -0.10, 0), 'Tail2': (0, -0.1, 0)}
    left = plus(low, {'Body': (0, 0.028, -0.008), 'Pelvis': (0.06, 0, 0.03), 'Chest': (0.05, 0, 0.05), 'Neck': (0.1, 0.04, 0.22), 'Head': (0.15, 0, 0.25), 'Tail1': (0, 0, -0.2)})
    right = plus(low, {'Body': (0, -0.028, -0.008), 'Pelvis': (-0.06, 0, -0.03), 'Chest': (-0.05, 0, -0.05), 'Neck': (-0.1, 0.04, -0.22), 'Head': (-0.15, 0, -0.25), 'Tail1': (0, 0, 0.2)})
    return played([(0.0, {}), (0.35, low, 'out'), (0.75, left), (1.25, right), (1.65, low), (2.0, {})], LION_TAIL)


def lion_lunge():
    """It draws back, chest to the ground and forelegs stretched before it; springs, forelegs thrown out, the jaws
    coming down at 0.72; lands on its forefeet and brings the hind feet up under it."""
    crouch = {'Body': (-0.11, 0, -0.045), 'Pelvis': (0, 0.085, 0), 'Spine': (0, -0.06, 0), 'Chest': (0, -0.02, 0), 'Neck': (0, 0.20, 0.2), 'Head': (0, -0.22, 0.4),
              'Tail1': (0, 0.5, 0), 'Tail2': (0, 0.4, 0.2), 'Tail3': (0, -0.3, 0.3)}
    coil = plus(crouch, {'Body': (-0.015, 0, -0.008), 'Head': (0, 0.04, 0), 'Tail2': (0, 0.1, -0.4), 'Tail3': (0, 0, -0.5)})
    spring = {'Body': (0.02, 0, -0.01), 'Pelvis': (0, -0.10, 0), 'Spine': (0, -0.04, 0), 'Neck': (0, -0.05, 0.3), 'Head': (0, -0.15, 0.5),
              'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.08, 0, 0.07), 'FrontR.reach': (0.10, 0, 0.09), 'FrontL.turn': (0, -0.3, 0), 'FrontR.turn': (0, -0.3, 0),
              'Tail1': (0, 0.9, 0), 'Tail2': (0, 0.2, 0)}
    hit = {'Body': (0.15, 0, 0.0), 'Pelvis': (0, 0.05, 0), 'Spine': (0, 0.05, 0), 'Chest': (0, 0.08, 0), 'Neck': (0, 0.28, 0.3), 'Head': (0, 0.12, 0.5),
           'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.17, 0, 0.12), 'FrontR.reach': (0.21, 0, 0.15), 'FrontL.turn': (0, -0.6, 0), 'FrontR.turn': (0, -0.7, 0),
           'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.16, 0, 0.03), 'HindR.reach': (-0.08, 0, 0.03), 'HindL.turn': (0, 0.7, 0), 'HindR.turn': (0, 0.7, 0),
           'Tail1': (0, 1.2, 0), 'Tail2': (0, 0.3, 0), 'Tail3': (0, 0.2, 0)}
    bite = plus(hit, {'Body': (0.02, 0, -0.01), 'Neck': (0, 0.10, 0), 'Head': (0, 0.22, 0), 'FrontL.turn': (0, 0.5, 0), 'FrontR.turn': (0, 0.6, 0),
                      'FrontL.reach': (0.0, 0, -0.06), 'FrontR.reach': (0.0, 0, -0.08)})
    land = {'Body': (0.10, 0, -0.03), 'Pelvis': (0, 0.05, 0), 'Chest': (0, 0.05, 0), 'Neck': (0, 0.16, 0.2), 'Head': (0, 0.10, 0.3),
            'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (0.05, 0, 0.07), 'HindR.reach': (0.10, 0, 0.07), 'Tail1': (0, 0.7, 0), 'Tail2': (0, -0.3, 0)}
    gather = {'Body': (0.03, 0, -0.03), 'Pelvis': (0, 0.03, 0), 'Neck': (0, 0.06, 0.05), 'Tail1': (0, 0.2, 0)}
    return played([(0.0, {}), (0.40, crouch, 'out'), (0.56, coil), (0.60, plus(coil, {'Body': (0.004, 0, 0)})), (0.66, spring, 'in'), (0.71, hit, 'even'), (0.76, bite, 'even'),
                   (0.86, land), (0.99, gather), (1.30, {})], LION_TAIL, 1.35)


def lion_sweep():
    """It dips, rears on its hind legs with the right paw high, and comes down with both forefeet at 0.85."""
    dip = {'Body': (-0.03, 0, -0.03), 'Pelvis': (0, 0.04, 0), 'Neck': (0, 0.15, 0.1), 'Head': (0, 0.05, 0.2), 'Tail1': (0, 0.3, 0)}
    rear = {'Body': (-0.09, 0, -0.03), 'Pelvis': (0, -0.62, 0), 'Spine': (0, -0.12, -0.08), 'Chest': (0, -0.10, -0.10), 'Neck': (0, 0.20, 0.25), 'Head': (0, 0.30, 0.45),
            'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.0, 0.02, 0.03), 'FrontR.reach': (0.05, -0.03, 0.12), 'FrontL.turn': (0, 0.7, 0), 'FrontR.turn': (0, -0.2, 0),
            'Tail1': (0, 1.0, 0), 'Tail2': (0, 0.3, 0.2), 'Tail3': (0, 0.2, 0.3)}
    top = plus(rear, {'Pelvis': (0, -0.07, 0), 'Chest': (0, -0.04, -0.06), 'FrontR.reach': (0.03, -0.02, 0.05), 'FrontR.turn': (0, -0.3, 0), 'Tail2': (0, 0, -0.4)})
    slam = {'Body': (0.05, 0, -0.04), 'Pelvis': (0, 0.07, 0), 'Spine': (0, 0.05, 0.05), 'Chest': (0, 0.08, 0.08), 'Neck': (0, 0.25, 0.3), 'Head': (0, 0.15, 0.5),
            'Tail1': (0, 1.3, 0), 'Tail2': (0, 0.4, 0)}
    held = plus(slam, {'Body': (-0.01, 0, 0.012), 'Head': (0, -0.08, 0), 'Tail1': (0, -0.5, 0)})
    return played([(0.0, {}), (0.26, dip, 'out'), (0.62, rear), (0.73, top), (0.85, slam, 'in'), (1.05, held), (1.5, {})], LION_TAIL, 1.5)


def lion_bolt():
    """It braces, the head drawn back and up; at 0.60 the head is thrown forward."""
    brace = {'Body': (-0.05, 0, -0.012), 'Pelvis': (0, -0.02, 0), 'Chest': (0, -0.08, 0), 'Neck': (0, -0.34, 0.3), 'Head': (0, -0.26, 0.5), 'Tail1': (0, 0.4, 0), 'Tail2': (0, 0.2, 0.3)}
    spit = {'Body': (0.06, 0, -0.02), 'Pelvis': (0, 0.04, 0), 'Chest': (0, 0.08, 0), 'Neck': (0, 0.30, 0.3), 'Head': (0, 0.10, 0.5), 'Tail1': (0, 0.9, 0), 'Tail2': (0, 0.3, -0.2)}
    after = plus(spit, {'Body': (-0.02, 0, 0.005), 'Neck': (0, -0.08, 0), 'Head': (0, -0.06, 0)})
    return played([(0.0, {}), (0.42, brace, 'out'), (0.55, plus(brace, {'Neck': (0, -0.05, 0)})), (0.63, spit, 'in'), (0.75, after), (1.1, {})], LION_TAIL, 1.1)


def lion_volley():
    """It rears its head far back, then spits three times: to its left at 0.90, ahead at 1.12, to its right at 1.34."""
    back = {'Body': (-0.06, 0, -0.012), 'Pelvis': (0, -0.03, 0), 'Chest': (0, -0.10, 0), 'Neck': (0, -0.38, 0.3), 'Head': (0, -0.30, 0.5), 'Tail1': (0, 0.5, 0), 'Tail2': (0, 0.3, 0.3)}

    def spit(yaw):   # the head thrown out, turned yaw to the left in all
        return {'Body': (0.05, 0, -0.02), 'Pelvis': (0, 0.03, 0), 'Chest': (0, 0.06, yaw * 0.3), 'Neck': (0, 0.28, 0.3 + yaw * 0.35), 'Head': (0, 0.08, 0.5 + yaw * 0.35), 'Tail1': (0, 0.8, 0)}

    def cock(yaw):   # half drawn back between two spits, already turning to the next
        return {'Body': (0.0, 0, -0.015), 'Chest': (0, -0.03, yaw * 0.3), 'Neck': (0, -0.10, 0.3 + yaw * 0.35), 'Head': (0, -0.12, 0.5 + yaw * 0.35), 'Tail1': (0, 0.5, 0)}
    side = math.radians(14)
    return played([(0.0, {}), (0.60, back, 'out'), (0.82, plus(back, {'Chest': (0, 0, side * 0.3), 'Neck': (0, -0.04, side * 0.35), 'Head': (0, 0, side * 0.35)})),
                   (0.91, spit(side), 'in'), (1.03, cock(0.0)), (1.13, spit(0.0), 'in'), (1.25, cock(-side)), (1.35, spit(-side), 'in'), (1.50, plus(spit(-side), {'Body': (-0.02, 0, 0.005)})), (1.9, {})],
                  LION_TAIL, 1.9)


def lion_pounce():
    """It crouches, chest to the ground, its haunches shifting; leaves the ground at 1.00 stretched out, gathers in
    the air and lands forefeet first at 1.55, sinking on them."""
    crouch = {'Body': (-0.10, 0, -0.05), 'Pelvis': (0, 0.075, 0), 'Spine': (0, -0.08, 0), 'Chest': (0, -0.02, 0), 'Neck': (0, 0.20, 0.2), 'Head': (0, -0.24, 0.4),
              'Tail1': (0, 0.6, 0), 'Tail2': (0, 0.5, 0.3), 'Tail3': (0, -0.3, 0.3)}
    wiggle = plus(crouch, {'Body': (-0.015, 0.012, -0.008), 'Pelvis': (0.05, 0, 0.04), 'Tail2': (0, 0, -0.6), 'Tail3': (0, 0, -0.6)})
    wiggle2 = plus(crouch, {'Body': (-0.02, -0.012, -0.01), 'Pelvis': (-0.05, 0, -0.04), 'Tail2': (0, 0, 0.5), 'Tail3': (0, 0, 0.5)})
    thrust = {'Body': (0.06, 0, 0.0), 'Pelvis': (0, -0.03, 0), 'Spine': (0, -0.05, 0), 'Neck': (0, 0.0, 0.3), 'Head': (0, -0.10, 0.5), 'Tail1': (0, 1.0, 0)}
    flight = {'Body': (0.06, 0, 0.02), 'Pelvis': (0, -0.16, 0), 'Spine': (0, 0.04, 0), 'Chest': (0, 0.06, 0), 'Neck': (0, 0.12, 0.3), 'Head': (0, 0.0, 0.5),
              'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.18, 0, 0.12), 'FrontR.reach': (0.22, 0, 0.14), 'FrontL.turn': (0, -0.7, 0), 'FrontR.turn': (0, -0.7, 0),
              'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.20, 0, 0.06), 'HindR.reach': (-0.12, 0, 0.06), 'HindL.turn': (0, 0.9, 0), 'HindR.turn': (0, 0.9, 0),
              'Tail1': (0, 1.3, 0), 'Tail2': (0, 0.3, 0), 'Tail3': (0, 0.2, 0)}
    gathered = {'Body': (0.03, 0, 0.03), 'Pelvis': (0, 0.10, 0), 'Spine': (0, 0.10, 0), 'Chest': (0, 0.05, 0), 'Neck': (0, 0.0, 0.3), 'Head': (0, -0.10, 0.5),
                'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.12, 0, 0.05), 'FrontR.reach': (0.15, 0, 0.06), 'FrontL.turn': (0, -0.4, 0), 'FrontR.turn': (0, -0.4, 0),
                'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (0.08, 0, 0.10), 'HindR.reach': (0.14, 0, 0.10), 'HindL.turn': (0, -0.2, 0), 'HindR.turn': (0, -0.2, 0),
                'Tail1': (0, 0.9, 0), 'Tail2': (0, -0.2, 0)}
    touch = {'Body': (0.05, 0, -0.01), 'Pelvis': (0, 0.10, 0), 'Spine': (0, 0.06, 0), 'Neck': (0, -0.05, 0.25), 'Head': (0, -0.10, 0.4),
             'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (0.06, 0, 0.08), 'HindR.reach': (0.12, 0, 0.08), 'Tail1': (0, 1.1, 0)}
    sunk = {'Body': (0.03, 0, -0.045), 'Pelvis': (0, 0.07, 0), 'Spine': (0, -0.05, 0), 'Neck': (0, 0.22, 0.2), 'Head': (0, 0.05, 0.4), 'Tail1': (0, 0.2, 0), 'Tail2': (0, 0.5, 0)}
    return played([(0.0, {}), (0.45, crouch, 'out'), (0.62, wiggle), (0.78, wiggle2), (0.92, crouch), (1.0, thrust, 'in'), (1.10, flight, 'out'), (1.38, gathered),
                   (1.55, touch, 'even'), (1.66, plus(sunk, {'Body': (0.01, 0, 0.02)}), 'even'), (1.76, sunk, 'out'), (2.2, {})], LION_TAIL, 2.2)


def lion_cast():
    """Fire breath: the head back and up, chest lifted, forefeet braced; at 1.00 the head goes forward and low, and
    sweeps slowly from side to side while the breath lasts."""
    fill = {'Body': (-0.06, 0, -0.012), 'Pelvis': (0, -0.02, 0), 'Spine': (0, -0.05, 0), 'Chest': (0, -0.14, 0), 'Neck': (0, -0.42, 0.3), 'Head': (0, -0.30, 0.5),
            'Tail1': (0, 0.5, 0), 'Tail2': (0, 0.3, 0.2)}
    breathe = {'Body': (0.06, 0, -0.03), 'Pelvis': (0, 0.07, 0), 'Spine': (0, 0.04, 0), 'Chest': (0, 0.08, 0), 'Neck': (0, 0.36, 0.3), 'Head': (0, 0.05, 0.5),
               'Tail1': (0, 1.0, 0), 'Tail2': (0, 0.3, 0)}
    side = math.radians(15)

    def swept(yaw, shake):
        return plus(breathe, {'Body': (0.0, 0, shake), 'Chest': (0, 0, yaw * 0.25), 'Neck': (0, 0, yaw * 0.4), 'Head': (0, 0.02, yaw * 0.35), 'Tail1': (0, 0, -yaw)})
    return played([(0.0, {}), (0.60, fill, 'out'), (0.88, plus(fill, {'Neck': (0, -0.06, 0), 'Body': (-0.01, 0, 0.0)})), (1.0, breathe, 'in'), (1.25, swept(side, -0.005)),
                   (1.5, swept(0.0, 0.003)), (1.75, swept(-side, -0.005)), (2.0, swept(0.0, 0.0)), (2.5, {})], LION_TAIL, 2.5)


# ---------------------------------------------------------------- Storm Drake

# It stands on two legs, as modelled (its forelimbs do not reach the ground), one foot before the other: the stance
# is its pose at rest. One wing; a tail that all but touches the ground, so the tail curls up when the body leans back.
DRAKE_LATE = {'Tail1': 0.04, 'Tail2': 0.08, 'Tail3': 0.13, 'Tail4': 0.18, 'Wing2': 0.05, 'WingWeb': 0.09}
WING_OPEN = {'Wing1': (0, 0.60, -0.25), 'Wing2': (0, 0.25, -0.1), 'WingWeb': (0.35, 0, 0)}   # spread up and out


def drake_idle(t):
    """It breathes, its neck and tail weave and the wing shifts."""
    breath = 0.5 * (1 - math.cos(TAU * t / 3.0))
    pose = {'Body': (0, 0, -0.004 * breath), 'Spine': (0, -0.01 * breath, 0), 'Chest': (0, -0.025 * breath, 0),
            'Neck1': (0, 0.03 * breath, 0.06 * wave(t, 3.0)), 'Neck2': (0, -0.03 * breath, 0.05 * wave(t, 3.0, -0.6)), 'Head': (0, 0.02 * breath, 0.08 * wave(t, 3.0, -1.2)),
            'Wing1': (0, 0.05 * breath, -0.04 * breath), 'WingWeb': (0.06 * wave(t, 3.0, -0.8), 0, 0),
            'ArmL_Lower': (0, 0.08 * wave(t, 3.0, 0, 2), 0), 'ArmR_Lower': (0, 0, 0.06 * wave(t, 3.0, 1.0, 2))}
    for k, bone in enumerate(('Tail1', 'Tail2', 'Tail3', 'Tail4')):
        pose[bone] = (0, 0.02 * wave(t, 3.0, -0.5 * k, 2), 0.09 * wave(t, 3.0, -0.7 * k))
    return pose


def drake_stun():
    """Its neck sags until the head hangs before its chest, and swings; the wing droops."""
    low = {'Body': (0, 0, -0.01), 'Pelvis': (0, 0.10, 0), 'Neck1': (0, 0.45, 0), 'Neck2': (0, 0.35, 0), 'Head': (0, 0.30, 0), 'Wing1': (0, -0.25, 0.15), 'WingWeb': (-0.2, 0, 0),
           'ArmL_Upper': (0, 0.2, 0), 'Tail1': (0, 0.05, 0)}
    left = plus(low, {'Body': (0, 0.02, -0.005), 'Pelvis': (0.06, 0, 0.05), 'Neck1': (0.1, 0, 0.25), 'Neck2': (0, 0, 0.2), 'Head': (0.15, 0, 0.2), 'Tail1': (0, 0, -0.15), 'Tail2': (0, 0, -0.2)})
    right = plus(low, {'Body': (0, -0.02, -0.005), 'Pelvis': (-0.06, 0, -0.05), 'Neck1': (-0.1, 0, -0.25), 'Neck2': (0, 0, -0.2), 'Head': (-0.15, 0, -0.2), 'Tail1': (0, 0, 0.15), 'Tail2': (0, 0, 0.2)})
    return played([(0.0, {}), (0.35, low, 'out'), (0.75, left), (1.25, right), (1.65, low), (2.0, {})], DRAKE_LATE)


def drake_lunge():
    """It leans back, neck coiled and wing up; throws itself flat and forward, the jaws closing at 0.72, the fore
    foot reaching and the hind one driving; then gathers its feet."""
    draw = plus(WING_OPEN, {'Body': (-0.07, 0, -0.03), 'Pelvis': (0, -0.16, 0), 'Spine': (0, -0.06, 0), 'Neck1': (0, -0.30, 0), 'Neck2': (0, -0.15, 0), 'Head': (0, 0.28, 0),
                            'ArmL_Upper': (0, -0.4, 0), 'ArmR_Upper': (0, 0, 0.3), 'Tail1': (0, 0.28, 0), 'Tail2': (0, 0.22, 0), 'Tail3': (0, 0.1, 0)})
    coil = plus(draw, {'Body': (-0.012, 0, -0.008), 'Neck1': (0, -0.05, 0), 'Head': (0, 0.04, 0), 'Tail3': (0, 0, 0.3), 'Tail4': (0, 0, 0.4)})
    spring = {'Body': (0.02, 0, -0.02), 'Pelvis': (0, 0.10, 0), 'Neck1': (0, 0.10, 0), 'Head': (0, -0.05, 0), 'Wing1': (0, 0.2, -0.2), 'LegR.free': 1, 'LegR.reach': (0.05, 0, 0.05)}
    hit = {'Body': (0.14, 0, -0.03), 'Pelvis': (0, 0.30, 0), 'Spine': (0, 0.08, 0), 'Chest': (0, 0.05, 0), 'Neck1': (0, 0.45, 0), 'Neck2': (0, 0.10, 0), 'Head': (0, -0.28, 0),
           'Wing1': (0, -0.2, 0.2), 'WingWeb': (-0.3, 0, 0), 'ArmL_Upper': (0, -0.7, 0), 'ArmL_Lower': (0, -0.4, 0), 'ArmR_Upper': (0, 0, 0.5),
           'LegR.free': 1, 'LegR.reach': (0.13, 0, 0.05), 'LegR.turn': (0, -0.3, 0), 'LegL.free': 1, 'LegL.reach': (-0.10, 0, 0.04), 'LegL.turn': (0, 0.6, 0), 'Tail1': (0, 0.1, 0)}
    bite = plus(hit, {'Body': (0.015, 0, -0.005), 'Neck2': (0, 0.10, 0), 'Head': (0, 0.18, 0), 'LegR.reach': (0.0, 0, -0.03)})
    land = {'Body': (0.10, 0, -0.05), 'Pelvis': (0, 0.18, 0), 'Neck1': (0, 0.25, 0), 'Head': (0, -0.10, 0), 'Wing1': (0, 0.25, -0.2), 'LegL.free': 1, 'LegL.reach': (0.02, 0, 0.06), 'Tail1': (0, 0.1, 0)}
    gather = {'Body': (0.03, 0, -0.03), 'Pelvis': (0, 0.06, 0), 'Neck1': (0, 0.08, 0), 'Wing1': (0, 0.1, -0.1)}
    return played([(0.0, {}), (0.40, draw, 'out'), (0.56, coil), (0.60, plus(coil, {'Body': (0.004, 0, 0)})), (0.66, spring, 'in'), (0.71, hit, 'even'), (0.76, bite, 'even'),
                   (0.86, land), (1.0, gather), (1.30, {})], DRAKE_LATE, 1.35)


def drake_sweep():
    """It coils to its right, the tail wound round to the left; at 0.85 it whips round and the tail scythes across."""
    coil = plus(WING_OPEN, {'Body': (-0.02, 0, -0.03), 'Pelvis': (0, 0.05, -0.45), 'Spine': (0, 0, -0.15), 'Chest': (0, 0, -0.10), 'Neck1': (0, -0.1, 0.30), 'Neck2': (0, 0, 0.15), 'Head': (0, 0.1, 0.25),
                            'Tail1': (0, 0.15, -0.25), 'Tail2': (0, 0.12, -0.3), 'Tail3': (0, 0.05, -0.35), 'Tail4': (0, 0, -0.35)})
    whip = {'Body': (0.02, 0, -0.04), 'Pelvis': (0, 0.08, 0.50), 'Spine': (0, 0, 0.15), 'Chest': (0, 0, 0.10), 'Neck1': (0, 0.1, -0.30), 'Neck2': (0, 0, -0.15), 'Head': (0, 0, -0.2),
            'Wing1': (0, -0.15, 0.2), 'WingWeb': (-0.2, 0, 0), 'Tail1': (0, 0.15, 0.35), 'Tail2': (0, 0.1, 0.45), 'Tail3': (0, 0.05, 0.5), 'Tail4': (0, 0, 0.5)}
    held = plus(whip, {'Pelvis': (0, -0.02, -0.06), 'Tail2': (0, 0, -0.15), 'Tail3': (0, 0, -0.2), 'Tail4': (0, 0, -0.2), 'Wing1': (0, 0.15, -0.1)})
    return played([(0.0, {}), (0.50, coil, 'out'), (0.72, plus(coil, {'Pelvis': (0, 0, -0.06), 'Tail4': (0, 0, -0.1)})), (0.85, whip, 'in'), (1.05, held), (1.5, {})],
                  dict(DRAKE_LATE, Tail2=0.05, Tail3=0.08, Tail4=0.11), 1.5)


def drake_spits(back, snap, side):
    """The keys of a spit: the neck coiled back, and thrown out turned `side` to the left."""
    coiled = plus(back, {'Chest': (0, 0, side * 0.2), 'Neck1': (0, 0, side * 0.4), 'Head': (0, 0, side * 0.4)})
    thrown = plus(snap, {'Chest': (0, 0, side * 0.2), 'Neck1': (0, 0, side * 0.4), 'Head': (0, 0, side * 0.4)})
    return coiled, thrown


def drake_bolt():
    """It plants itself, the neck coiled back; at 0.60 the head is thrown out."""
    back = {'Body': (-0.03, 0, -0.02), 'Pelvis': (0, -0.08, 0), 'Neck1': (0, -0.35, 0), 'Neck2': (0, -0.20, 0), 'Head': (0, 0.32, 0), 'Wing1': (0, 0.3, -0.25), 'WingWeb': (0.25, 0, 0),
            'Tail1': (0, 0.15, 0), 'Tail2': (0, 0.1, 0)}
    snap = {'Body': (0.04, 0, -0.03), 'Pelvis': (0, 0.10, 0), 'Neck1': (0, 0.40, 0), 'Neck2': (0, 0.15, 0), 'Head': (0, -0.22, 0), 'Wing1': (0, -0.1, 0.1), 'Tail1': (0, 0.05, 0)}
    return played([(0.0, {}), (0.42, back, 'out'), (0.55, plus(back, {'Neck1': (0, -0.05, 0)})), (0.63, snap, 'in'), (0.75, plus(snap, {'Neck1': (0, -0.1, 0), 'Body': (-0.01, 0, 0.005)})), (1.1, {})],
                  DRAKE_LATE, 1.1)


def drake_volley():
    """The neck far back and the wing up; three spits, to its left at 0.90, ahead at 1.12, to its right at 1.34."""
    back = {'Body': (-0.035, 0, -0.02), 'Pelvis': (0, -0.10, 0), 'Neck1': (0, -0.40, 0), 'Neck2': (0, -0.25, 0), 'Head': (0, 0.36, 0), 'Wing1': (0, 0.45, -0.35), 'WingWeb': (0.4, 0, 0),
            'Tail1': (0, 0.18, 0), 'Tail2': (0, 0.12, 0)}
    snap = {'Body': (0.035, 0, -0.03), 'Pelvis': (0, 0.08, 0), 'Neck1': (0, 0.36, 0), 'Neck2': (0, 0.12, 0), 'Head': (0, -0.20, 0), 'Wing1': (0, 0.15, -0.15), 'Tail1': (0, 0.05, 0)}
    half = {'Body': (0.0, 0, -0.025), 'Neck1': (0, -0.12, 0), 'Neck2': (0, -0.10, 0), 'Head': (0, 0.14, 0), 'Wing1': (0, 0.3, -0.25), 'Tail1': (0, 0.1, 0)}
    side = math.radians(14)
    return played([(0.0, {}), (0.60, back, 'out'), (0.82, drake_spits(back, snap, side)[0]), (0.91, drake_spits(back, snap, side)[1], 'in'), (1.03, drake_spits(half, snap, 0.0)[0]),
                   (1.13, drake_spits(half, snap, 0.0)[1], 'in'), (1.25, drake_spits(half, snap, -side)[0]), (1.35, drake_spits(half, snap, -side)[1], 'in'),
                   (1.50, plus(drake_spits(half, snap, -side)[1], {'Neck1': (0, -0.1, 0)})), (1.9, {})], DRAKE_LATE, 1.9)


def drake_pounce():
    """It crouches under its raised wing; leaves the ground at 1.00 on one beat of it, legs trailing; brings the wing
    up to brake and the feet forward, and lands at 1.55, the fore foot first."""
    crouch = plus(WING_OPEN, {'Body': (-0.04, 0, -0.07), 'Pelvis': (0, 0.12, 0), 'Neck1': (0, -0.15, 0), 'Head': (0, 0.10, 0), 'Tail1': (0, 0.2, 0), 'Tail2': (0, 0.15, 0),
                              'ArmL_Upper': (0, -0.3, 0), 'ArmR_Upper': (0, 0, 0.3)})
    sway = plus(crouch, {'Body': (-0.01, 0.01, -0.01), 'Pelvis': (0.04, 0, 0.04), 'Wing1': (0, 0.1, -0.05), 'Tail3': (0, 0, 0.3), 'Tail4': (0, 0, 0.3)})
    thrust = {'Body': (0.04, 0, 0.0), 'Pelvis': (0, -0.05, 0), 'Neck1': (0, 0.05, 0), 'Wing1': (0, 0.15, -0.3), 'WingWeb': (0.2, 0, 0)}
    flight = {'Body': (0.05, 0, 0.03), 'Pelvis': (0, 0.24, 0), 'Neck1': (0, 0.20, 0), 'Head': (0, -0.12, 0), 'Wing1': (0, -0.3, -0.15), 'Wing2': (0, -0.1, 0), 'WingWeb': (-0.3, 0, 0),
              'ArmL_Upper': (0, 0.3, 0), 'LegR.free': 1, 'LegR.reach': (-0.16, 0, 0.10), 'LegR.turn': (0, 0.9, 0), 'LegL.free': 1, 'LegL.reach': (-0.10, 0, 0.10), 'LegL.turn': (0, 0.9, 0),
              'Tail1': (0, 0.05, 0)}
    brake = plus(WING_OPEN, {'Body': (0.03, 0, 0.03), 'Pelvis': (0, -0.06, 0), 'Neck1': (0, 0.05, 0), 'Head': (0, 0.05, 0), 'ArmL_Upper': (0, -0.4, 0),
                             'LegR.free': 1, 'LegR.reach': (0.06, 0, 0.08), 'LegR.turn': (0, -0.3, 0), 'LegL.free': 1, 'LegL.reach': (0.08, 0, 0.10), 'LegL.turn': (0, -0.3, 0),
                             'Tail1': (0, 0.2, 0), 'Tail2': (0, 0.15, 0)})
    touch = plus(WING_OPEN, {'Body': (0.03, 0, -0.03), 'Pelvis': (0, 0.10, 0), 'LegL.free': 1, 'LegL.reach': (0.04, 0, 0.04), 'Tail1': (0, 0.15, 0)})
    sunk = {'Body': (0.02, 0, -0.08), 'Pelvis': (0, 0.18, 0), 'Neck1': (0, 0.10, 0), 'Head': (0, 0.10, 0), 'Wing1': (0, 0.3, -0.3), 'WingWeb': (0.3, 0, 0), 'Tail1': (0, 0.1, 0)}
    return played([(0.0, {}), (0.45, crouch, 'out'), (0.70, sway), (0.92, crouch), (1.0, thrust, 'in'), (1.10, flight, 'out'), (1.38, brake), (1.55, touch, 'even'),
                   (1.66, plus(sunk, {'Body': (0, 0, 0.03)}), 'even'), (1.76, sunk, 'out'), (2.2, {})], DRAKE_LATE, 2.2)


def drake_cast():
    """Thunder: it rears back with the wing spread wide and high, and at 1.00 throws its head to the sky; holds, the
    wing shuddering, jolting again as the second and third bolts fall at 1.50 and 2.00; then comes down."""
    rear = plus(WING_OPEN, {'Body': (-0.05, 0, -0.01), 'Pelvis': (0, -0.26, 0), 'Spine': (0, -0.06, 0), 'Neck1': (0, 0.22, 0), 'Neck2': (0, 0.10, 0), 'Head': (0, 0.20, 0),
                            'Wing1': (0, 0.15, -0.15), 'Wing2': (0, 0.05, -0.05), 'WingWeb': (0.15, 0, 0), 'ArmL_Upper': (0, -0.7, 0), 'ArmL_Lower': (0, -0.3, 0), 'ArmR_Upper': (0.3, 0, 0.3),
                            'Tail1': (0, 0.36, 0), 'Tail2': (0, 0.26, 0), 'Tail3': (0, 0.12, 0)})
    call = plus(rear, {'Pelvis': (0, -0.04, 0), 'Chest': (0, -0.08, 0), 'Neck1': (0, -0.62, 0), 'Neck2': (0, -0.45, 0), 'Head': (0, -0.62, 0), 'Wing1': (0, 0.08, -0.05)})

    def jolt(k):
        return plus(call, {'Body': (0, 0, -0.012 * k), 'Head': (0, -0.06 * k, 0), 'Wing1': (0, 0.07 * k, -0.06 * k), 'WingWeb': (0.12 * k, 0, 0), 'Tail2': (0, 0.05 * k, 0)})
    keys = played([(0.0, {}), (0.62, rear, 'out'), (0.90, plus(rear, {'Neck1': (0, 0.06, 0), 'Head': (0, 0.05, 0)})), (1.0, jolt(1.0), 'in'), (1.2, jolt(-0.3)), (1.44, jolt(-0.3)),
                   (1.5, jolt(1.0), 'in'), (1.7, jolt(-0.3)), (1.94, jolt(-0.3)), (2.0, jolt(1.0), 'in'), (2.12, jolt(0.0)), (2.5, {})], DRAKE_LATE, 2.5)

    def clip(t):   # the shudder of the wing while the thunder lasts
        shake = 0.035 * math.sin(TAU * 8 * t) * smooth((t - 0.95) / 0.1) * smooth((2.15 - t) / 0.15)
        return plus(keys(t), {'Wing1': (0, shake, -shake), 'Wing2': (0, 1.5 * shake, 0), 'WingWeb': (2 * shake, 0, 0)})
    return clip


# ---------------------------------------------------------------- Rime Mammoth

# Four straight pillars for legs: it cannot crouch far or shift far over them, so its body moves little and slowly
# and the head, the tusks and the trunk do the acting.
MAMMOTH_LATE = {'Trunk1': 0.04, 'Trunk2': 0.09, 'Trunk3': 0.14, 'Tail1': 0.05, 'Tail2': 0.10}
TRUNK_UP = {'Trunk1': (0, -0.6, 0), 'Trunk2': (0, -0.7, 0), 'Trunk3': (0, -0.6, 0)}       # curled up before the face
TRUNK_OUT = {'Trunk1': (0, -1.1, 0), 'Trunk2': (0, -0.2, 0), 'Trunk3': (0, 0.1, 0)}      # thrown straight forward


def mammoth_idle(t):
    """It breathes, its head sways and its trunk and tail swing."""
    breath = 0.5 * (1 - math.cos(TAU * t / 3.0))
    return {'Body': (0, 0.004 * wave(t, 3.0), -0.004 * breath), 'Chest': (0, -0.012 * breath, 0), 'Neck': (0, 0.03 * breath, 0.05 * wave(t, 3.0)),
            'Head': (0, 0.03 * wave(t, 3.0, -0.8), 0.06 * wave(t, 3.0, -0.5)),
            'Trunk1': (0, 0.10 * wave(t, 3.0), 0.10 * wave(t, 3.0, 0.3)), 'Trunk2': (0, 0.14 * wave(t, 3.0, -0.6), 0.12 * wave(t, 3.0, -0.4)),
            'Trunk3': (0, 0.18 * wave(t, 3.0, -1.2), 0.12 * wave(t, 3.0, -1.0)), 'Tail1': (0, 0, 0.2 * wave(t, 3.0, 0, 2)), 'Tail2': (0, 0, 0.3 * wave(t, 3.0, -0.8, 2))}


def mammoth_stun():
    """Its head sinks, the trunk hanging slack, and the whole bulk rocks from side to side."""
    low = {'Body': (0, 0, -0.012), 'Chest': (0, 0.06, 0), 'Neck': (0, 0.28, 0), 'Head': (0, 0.32, 0), 'Trunk1': (0, -0.35, 0), 'Trunk2': (0, -0.15, 0), 'Tail1': (0, -0.1, 0)}
    left = plus(low, {'Body': (0, 0.018, -0.004), 'Pelvis': (0.035, 0, 0.02), 'Chest': (0.02, 0, 0.04), 'Neck': (0.05, 0, 0.12), 'Head': (0.08, 0, 0.15), 'Trunk1': (0.2, 0, 0), 'Trunk2': (0.2, 0, 0), 'Tail1': (0, 0, -0.2)})
    right = plus(low, {'Body': (0, -0.018, -0.004), 'Pelvis': (-0.035, 0, -0.02), 'Chest': (-0.02, 0, -0.04), 'Neck': (-0.05, 0, -0.12), 'Head': (-0.08, 0, -0.15), 'Trunk1': (-0.2, 0, 0), 'Trunk2': (-0.2, 0, 0), 'Tail1': (0, 0, 0.2)})
    return played([(0.0, {}), (0.40, low, 'out'), (0.80, left), (1.25, right), (1.65, low), (2.0, {})], MAMMOTH_LATE)


def mammoth_lunge():
    """It rocks back, head thrown up and trunk curled; charges, the tusks coming down and forward at 0.72 and then
    tossing; its feet come down heavily and it settles."""
    draw = plus(TRUNK_UP, {'Body': (-0.05, 0, -0.015), 'Chest': (0, -0.03, 0), 'Neck': (0, -0.24, 0), 'Head': (0, -0.30, 0), 'Tail1': (0, 0.5, 0), 'Tail2': (0, 0.3, 0)})
    hold = plus(draw, {'Body': (-0.01, 0, -0.004), 'Head': (0, -0.04, 0), 'Trunk3': (0, -0.2, 0)})
    start = {'Body': (0.0, 0, -0.01), 'Neck': (0, -0.05, 0), 'Head': (0, -0.05, 0), 'Trunk1': (0, -0.5, 0), 'Trunk2': (0, -0.4, 0),
             'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.04, 0, 0.03), 'FrontR.reach': (0.05, 0, 0.04), 'Tail1': (0, 0.6, 0)}
    hit = {'Body': (0.12, 0, -0.02), 'Pelvis': (0, 0.04, 0), 'Chest': (0, 0.05, 0), 'Neck': (0, 0.30, 0), 'Head': (0, 0.36, 0), 'Trunk1': (0, 0.2, 0), 'Trunk2': (0, 0.25, 0), 'Trunk3': (0, 0.2, 0),
           'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.08, 0, 0.04), 'FrontR.reach': (0.10, 0, 0.05), 'FrontL.turn': (0, -0.3, 0), 'FrontR.turn': (0, -0.3, 0),
           'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.08, 0, 0.02), 'HindR.reach': (-0.05, 0, 0.02), 'HindL.turn': (0, 0.5, 0), 'HindR.turn': (0, 0.5, 0), 'Tail1': (0, 0.8, 0)}
    toss = plus(hit, {'Body': (0.02, 0, 0.0), 'Neck': (0, -0.22, 0), 'Head': (0, -0.30, 0), 'Trunk1': (0, -0.5, 0), 'FrontL.reach': (0, 0, -0.03), 'FrontR.reach': (0, 0, -0.04)})
    land = {'Body': (0.09, 0, -0.03), 'Pelvis': (0, 0.03, 0), 'Neck': (0, 0.02, 0), 'Head': (0, -0.04, 0), 'Trunk1': (0, -0.3, 0),
            'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (0.03, 0, 0.04), 'HindR.reach': (0.05, 0, 0.04), 'Tail1': (0, 0.4, 0)}
    gather = {'Body': (0.03, 0, -0.025), 'Neck': (0, 0.05, 0), 'Head': (0, 0.05, 0)}
    return played([(0.0, {}), (0.42, draw, 'out'), (0.56, hold), (0.60, plus(hold, {'Body': (0.003, 0, 0)})), (0.66, start, 'in'), (0.72, hit, 'even'), (0.79, toss, 'out'),
                   (0.88, land), (1.0, gather), (1.32, {})], MAMMOTH_LATE, 1.35)


def mammoth_sweep():
    """It turns its lowered head far to the right, then at 0.85 swings the tusks round to the left and up."""
    coil = {'Body': (-0.02, -0.015, -0.012), 'Pelvis': (0, 0, 0.06), 'Chest': (0, 0.03, -0.20), 'Neck': (0, 0.12, -0.30), 'Head': (-0.1, 0.18, -0.35),
            'Trunk1': (0, -0.3, -0.3), 'Trunk2': (0, -0.3, -0.3), 'Trunk3': (0, -0.2, -0.3), 'Tail1': (0, 0.2, 0.3)}
    sweep = {'Body': (0.03, 0.02, -0.02), 'Pelvis': (0, 0, -0.07), 'Chest': (0, -0.02, 0.24), 'Neck': (0, -0.10, 0.34), 'Head': (0.1, -0.16, 0.40),
             'Trunk1': (0, -0.5, 0.4), 'Trunk2': (0, -0.3, 0.5), 'Trunk3': (0, -0.2, 0.5), 'Tail1': (0, 0.3, -0.4)}
    held = plus(sweep, {'Chest': (0, 0.02, -0.04), 'Neck': (0, 0.04, -0.05), 'Head': (0, 0.05, -0.06), 'Trunk2': (0, 0.2, -0.3), 'Trunk3': (0, 0.2, -0.4)})
    return played([(0.0, {}), (0.50, coil, 'out'), (0.72, plus(coil, {'Neck': (0, 0, -0.04), 'Head': (0, 0.03, -0.05)})), (0.85, sweep, 'in'), (1.05, held), (1.5, {})], MAMMOTH_LATE, 1.5)


def mammoth_shots(yaw):
    """The trunk coiled back with the head up, and thrown out at what it spits at, `yaw` to the left."""
    turn = {'Chest': (0, 0, yaw * 0.2), 'Neck': (0, 0, yaw * 0.4), 'Head': (0, 0, yaw * 0.4)}
    back = plus(turn, {'Body': (-0.02, 0, -0.008), 'Neck': (0, -0.15, 0), 'Head': (0, -0.20, 0), 'Trunk1': (0, -0.9, 0), 'Trunk2': (0, -0.9, 0), 'Trunk3': (0, -0.8, 0), 'Tail1': (0, 0.3, 0)})
    shot = plus(turn, plus(TRUNK_OUT, {'Body': (0.03, 0, -0.015), 'Chest': (0, 0.03, 0), 'Neck': (0, 0.10, 0), 'Head': (0, 0.14, 0), 'Tail1': (0, 0.5, 0)}))
    half = plus(turn, {'Body': (0.0, 0, -0.01), 'Neck': (0, -0.06, 0), 'Head': (0, -0.08, 0), 'Trunk1': (0, -0.9, 0), 'Trunk2': (0, -0.6, 0), 'Trunk3': (0, -0.5, 0), 'Tail1': (0, 0.3, 0)})
    return back, shot, half


def mammoth_bolt():
    """It braces, head up and trunk coiled; at 0.60 the trunk is thrown straight out."""
    back, shot, _ = mammoth_shots(0.0)
    return played([(0.0, {}), (0.42, back, 'out'), (0.55, plus(back, {'Head': (0, -0.04, 0)})), (0.63, shot, 'in'), (0.76, plus(shot, {'Trunk1': (0, 0.2, 0), 'Head': (0, -0.05, 0)})), (1.1, {})],
                  MAMMOTH_LATE, 1.1)


def mammoth_volley():
    """Three shots of the trunk: to its left at 0.90, ahead at 1.12, to its right at 1.34."""
    side = math.radians(14)
    return played([(0.0, {}), (0.60, mammoth_shots(0.0)[0], 'out'), (0.82, mammoth_shots(side)[0]), (0.91, mammoth_shots(side)[1], 'in'), (1.03, mammoth_shots(0.0)[2]),
                   (1.13, mammoth_shots(0.0)[1], 'in'), (1.25, mammoth_shots(-side)[2]), (1.35, mammoth_shots(-side)[1], 'in'),
                   (1.50, plus(mammoth_shots(-side)[1], {'Trunk1': (0, 0.2, 0)})), (1.9, {})], MAMMOTH_LATE, 1.9)


def mammoth_pounce():
    """It sinks on bent legs, head down; heaves itself off the ground at 1.00, forequarters first; comes down on its
    forefeet at 1.55 and its bulk sinks after them."""
    crouch = {'Body': (-0.012, 0, -0.03), 'Pelvis': (0, 0.03, 0), 'Neck': (0, 0.15, 0), 'Head': (0, 0.16, 0), 'Trunk1': (0, -0.5, 0), 'Trunk2': (0, -0.5, 0), 'Trunk3': (0, -0.4, 0),
              'Tail1': (0, 0.4, 0)}
    deeper = plus(crouch, {'Body': (-0.004, 0, -0.005), 'Head': (0, 0.05, 0), 'Tail2': (0, 0, 0.4)})
    thrust = {'Body': (0.03, 0, 0.0), 'Pelvis': (0, -0.05, 0), 'Neck': (0, -0.10, 0), 'Head': (0, -0.12, 0), 'Trunk1': (0, -0.6, 0), 'Tail1': (0, 0.7, 0)}
    flight = plus(TRUNK_UP, {'Body': (0.04, 0, 0.02), 'Pelvis': (0, -0.20, 0), 'Neck': (0, -0.12, 0), 'Head': (0, -0.16, 0),
                             'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.03, 0, 0.05), 'FrontR.reach': (0.05, 0, 0.07), 'FrontL.turn': (0, 0.5, 0), 'FrontR.turn': (0, 0.5, 0),
                             'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.07, 0, 0.03), 'HindR.reach': (-0.04, 0, 0.03), 'HindL.turn': (0, 0.5, 0), 'HindR.turn': (0, 0.5, 0), 'Tail1': (0, 0.9, 0)})
    falling = {'Body': (0.03, 0, 0.02), 'Pelvis': (0, 0.10, 0), 'Neck': (0, 0.05, 0), 'Head': (0, 0.0, 0), 'Trunk1': (0, -0.8, 0), 'Trunk2': (0, -0.3, 0),
               'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.05, 0, 0.03), 'FrontR.reach': (0.07, 0, 0.04), 'FrontL.turn': (0, -0.2, 0), 'FrontR.turn': (0, -0.2, 0),
               'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (0.02, 0, 0.06), 'HindR.reach': (0.04, 0, 0.06), 'Tail1': (0, 0.6, 0)}
    touch = {'Body': (0.03, 0, -0.01), 'Pelvis': (0, 0.08, 0), 'Neck': (0, 0.10, 0), 'Head': (0, 0.08, 0), 'Trunk1': (0, -0.6, 0),
             'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (0.02, 0, 0.04), 'HindR.reach': (0.04, 0, 0.04), 'Tail1': (0, 0.7, 0)}
    sunk = {'Body': (0.02, 0, -0.04), 'Pelvis': (0, 0.03, 0), 'Neck': (0, 0.22, 0), 'Head': (0, 0.22, 0), 'Trunk1': (0, -0.2, 0), 'Trunk2': (0, 0.2, 0), 'Tail1': (0, 0.2, 0)}
    return played([(0.0, {}), (0.50, crouch, 'out'), (0.92, deeper), (1.0, thrust, 'in'), (1.12, flight, 'out'), (1.38, falling), (1.55, touch, 'even'),
                   (1.66, plus(sunk, {'Body': (0, 0, 0.02)}), 'even'), (1.78, sunk, 'out'), (2.2, {})], MAMMOTH_LATE, 2.2)


def mammoth_cast():
    """Frost stomp: it rears on its hind legs, trunk flung up; at 1.00 both forefeet come down, the head low and the
    trunk out along the ground; it holds there braced, then straightens."""
    rear = {'Body': (-0.07, 0, -0.02), 'Pelvis': (0, -0.42, 0), 'Spine': (0, -0.08, 0), 'Chest': (0, -0.06, 0), 'Neck': (0, -0.10, 0), 'Head': (0, -0.20, 0),
            'Trunk1': (0, -1.2, 0), 'Trunk2': (0, -0.5, 0), 'Trunk3': (0, -0.4, 0), 'Tail1': (0, 0.9, 0), 'Tail2': (0, 0.3, 0),
            'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.02, 0, 0.03), 'FrontR.reach': (0.04, 0, 0.06), 'FrontL.turn': (0, 0.6, 0), 'FrontR.turn': (0, 0.5, 0)}
    top = plus(rear, {'Pelvis': (0, -0.06, 0), 'Head': (0, -0.06, 0), 'Trunk3': (0, -0.3, 0), 'FrontL.reach': (0.03, 0, 0.04), 'FrontR.reach': (0.03, 0, 0.05), 'FrontL.turn': (0, -0.5, 0), 'FrontR.turn': (0, -0.5, 0)})
    stomp = {'Body': (0.04, 0, -0.028), 'Pelvis': (0, 0.05, 0), 'Chest': (0, 0.05, 0), 'Neck': (0, 0.24, 0), 'Head': (0, 0.28, 0), 'Trunk1': (0, -0.75, 0), 'Trunk2': (0, -0.3, 0), 'Trunk3': (0, -0.2, 0),
             'Tail1': (0, 1.0, 0)}
    braced = plus(stomp, {'Body': (-0.005, 0, 0.012), 'Head': (0, -0.04, 0), 'Trunk1': (0, 0.1, 0), 'Tail1': (0, -0.6, 0)})
    return played([(0.0, {}), (0.30, {'Body': (0.01, 0, -0.02), 'Neck': (0, 0.1, 0), 'Head': (0, 0.1, 0)}, 'out'), (0.72, rear), (0.90, top), (1.0, stomp, 'in'), (1.15, braced), (1.55, plus(braced, {'Body': (0, 0, -0.004), 'Trunk2': (0, 0.1, 0.2)})),
                   (2.0, plus(braced, {'Trunk2': (0, 0.1, -0.2)})), (2.5, {})], MAMMOTH_LATE, 2.5)


# ---------------------------------------------------------------- Gloom Toad

# It squats: the belly is a hand from the ground, the hind legs are folded with a great deal of leg to spare, and
# the forelimbs prop the chest. So it cannot sink, but it can rear, and leap further than any of the others.
TOAD_LATE = {'Head': 0.03}


def toad_idle(t):
    """It breathes, its throat pulsing, and looks about."""
    breath = 0.5 * (1 - math.cos(TAU * t / 3.0))
    pulse = wave(t, 3.0, 0, 6)
    return {'Body': (0, 0, 0.005 * breath), 'Spine': (0, -0.012 * breath, 0), 'Chest': (0, -0.02 * breath, 0.02 * wave(t, 3.0)),
            'Head': (0, 0.02 * breath + 0.012 * pulse, 0.07 * wave(t, 3.0, -0.6))}


def toad_stun():
    """It sags, its head drooping, and lolls from side to side."""
    low = {'Body': (0.01, 0, 0.0), 'Spine': (0, 0.04, 0), 'Chest': (0, 0.10, 0), 'Head': (0, 0.30, 0)}
    left = plus(low, {'Body': (0, 0.02, 0.0), 'Pelvis': (0.035, 0, 0.03), 'Chest': (0.06, 0, 0.06), 'Head': (0.16, 0, 0.18)})
    right = plus(low, {'Body': (0, -0.02, 0.0), 'Pelvis': (-0.035, 0, -0.03), 'Chest': (-0.06, 0, -0.06), 'Head': (-0.16, 0, -0.18)})
    return played([(0.0, {}), (0.35, low, 'out'), (0.75, left), (1.25, right), (1.65, low), (2.0, {})], TOAD_LATE)


def toad_lunge():
    """It sinks back over its haunches; its hind legs throw it forward, forelimbs reaching, the jaws closing at 0.72;
    it lands on its forelimbs and folds its legs back under it."""
    sink = {'Body': (-0.08, 0, 0.0), 'Spine': (0, -0.04, 0), 'Head': (0, -0.12, 0)}
    hold = plus(sink, {'Body': (-0.012, 0, 0.0), 'Head': (0, -0.03, 0)})
    launch = {'Body': (0.08, 0, 0.02), 'Pelvis': (0, -0.12, 0), 'Head': (0, 0.04, 0),
              'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.06, 0, 0.10), 'FrontR.reach': (0.06, 0, 0.10), 'FrontL.turn': (0, -0.3, 0), 'FrontR.turn': (0, -0.3, 0)}
    hit = {'Body': (0.20, 0, 0.03), 'Pelvis': (0, -0.05, 0), 'Spine': (0, -0.03, 0), 'Head': (0, -0.06, 0),
           'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.12, 0.02, 0.10), 'FrontR.reach': (0.12, -0.02, 0.10), 'FrontL.turn': (0, -0.5, 0), 'FrontR.turn': (0, -0.5, 0),
           'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.50, 0.03, 0.03), 'HindR.reach': (-0.50, -0.03, 0.03), 'HindL.turn': (0, 2.2, 0), 'HindR.turn': (0, 2.2, 0)}
    bite = plus(hit, {'Body': (0.02, 0, -0.02), 'Chest': (0, 0.06, 0), 'Head': (0, 0.22, 0), 'FrontL.reach': (0, 0, -0.05), 'FrontR.reach': (0, 0, -0.05), 'FrontL.turn': (0, 0.4, 0), 'FrontR.turn': (0, 0.4, 0)})
    land = {'Body': (0.12, 0, 0.0), 'Pelvis': (0, 0.02, 0), 'Head': (0, 0.08, 0), 'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.12, 0, 0.09), 'HindR.reach': (-0.12, 0, 0.09), 'HindL.turn': (0, 0.4, 0), 'HindR.turn': (0, 0.4, 0)}
    gather = {'Body': (0.03, 0, 0.0), 'Head': (0, 0.04, 0)}
    return played([(0.0, {}), (0.40, sink, 'out'), (0.56, hold), (0.60, plus(hold, {'Body': (0.004, 0, 0)})), (0.66, launch, 'in'), (0.71, hit, 'even'), (0.76, bite, 'even'),
                   (0.86, land), (1.0, gather), (1.30, {})], TOAD_LATE, 1.35)


def toad_sweep():
    """It dips, rears on its haunches with its forelimbs spread, and at 0.85 slaps down on the ground."""
    dip = {'Body': (-0.02, 0, 0.0), 'Head': (0, 0.10, 0)}
    rear = {'Body': (-0.06, 0, 0.0), 'Pelvis': (0, -0.45, 0), 'Spine': (0, -0.10, 0), 'Head': (0, 0.28, 0),
            'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.02, 0.06, 0.04), 'FrontR.reach': (0.02, -0.06, 0.04), 'FrontL.turn': (0, -0.4, 0), 'FrontR.turn': (0, -0.4, 0)}
    top = plus(rear, {'Pelvis': (0, -0.07, 0), 'FrontL.reach': (0.03, 0.03, 0.05), 'FrontR.reach': (0.03, -0.03, 0.05)})
    slam = {'Body': (0.05, 0, 0.0), 'Pelvis': (0, 0.015, 0), 'Chest': (0, 0.05, 0), 'Head': (0, 0.12, 0)}
    held = plus(slam, {'Body': (-0.01, 0, 0.0), 'Head': (0, -0.07, 0)})
    return played([(0.0, {}), (0.25, dip, 'out'), (0.60, rear), (0.73, top), (0.85, slam, 'in'), (1.05, held), (1.5, {})], TOAD_LATE, 1.5)


def toad_spits(yaw):
    """Swollen and leant back, and the head thrown out at what it spits at, `yaw` to the left."""
    turn = {'Spine': (0, 0, yaw * 0.2), 'Chest': (0, 0, yaw * 0.3), 'Head': (0, 0, yaw * 0.5)}
    back = plus(turn, {'Body': (-0.05, 0, 0.0), 'Spine': (0, -0.05, 0), 'Chest': (0, -0.14, 0), 'Head': (0, -0.36, 0)})
    spit = plus(turn, {'Body': (0.07, 0, 0.0), 'Spine': (0, 0.03, 0), 'Chest': (0, 0.10, 0), 'Head': (0, 0.26, 0)})
    half = plus(turn, {'Body': (0.0, 0, 0.0), 'Chest': (0, -0.07, 0), 'Head': (0, -0.16, 0)})
    return back, spit, half


def toad_bolt():
    """It swells and leans back; at 0.60 the head is thrown forward."""
    back, spit, _ = toad_spits(0.0)
    return played([(0.0, {}), (0.42, back, 'out'), (0.55, plus(back, {'Head': (0, -0.04, 0)})), (0.63, spit, 'in'), (0.76, plus(spit, {'Head': (0, -0.07, 0), 'Body': (-0.01, 0, 0)})), (1.1, {})],
                  TOAD_LATE, 1.1)


def toad_volley():
    """Three spits: to its left at 0.90, ahead at 1.12, to its right at 1.34."""
    side = math.radians(14)
    return played([(0.0, {}), (0.60, toad_spits(0.0)[0], 'out'), (0.82, toad_spits(side)[0]), (0.91, toad_spits(side)[1], 'in'), (1.03, toad_spits(0.0)[2]), (1.13, toad_spits(0.0)[1], 'in'),
                   (1.25, toad_spits(-side)[2]), (1.35, toad_spits(-side)[1], 'in'), (1.50, plus(toad_spits(-side)[1], {'Head': (0, -0.06, 0)})), (1.9, {})], TOAD_LATE, 1.9)


def toad_pounce():
    """It gathers itself over its hind legs; they straighten and it is in the air at 1.00, legs trailing at full
    stretch; it folds, lands on its forelimbs at 1.55 and its hindquarters drop after them."""
    crouch = {'Body': (-0.08, 0, 0.0), 'Spine': (0, -0.05, 0), 'Head': (0, -0.12, 0)}
    deeper = plus(crouch, {'Body': (-0.015, 0, 0.0), 'Head': (0, -0.04, 0)})
    thrust = {'Body': (0.10, 0, 0.02), 'Pelvis': (0, -0.07, 0), 'Head': (0, 0.0, 0)}
    flight = {'Body': (0.10, 0, 0.04), 'Pelvis': (0, -0.24, 0), 'Spine': (0, 0.04, 0), 'Head': (0, 0.10, 0),
              'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.10, 0.03, 0.12), 'FrontR.reach': (0.10, -0.03, 0.12), 'FrontL.turn': (0, -0.5, 0), 'FrontR.turn': (0, -0.5, 0),
              'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.52, 0.03, 0.06), 'HindR.reach': (-0.52, -0.03, 0.06), 'HindL.turn': (0, 2.3, 0), 'HindR.turn': (0, 2.3, 0)}
    folded = {'Body': (0.06, 0, 0.05), 'Pelvis': (0, 0.05, 0), 'Head': (0, -0.08, 0),
              'FrontL.free': 1, 'FrontR.free': 1, 'FrontL.reach': (0.10, 0, 0.04), 'FrontR.reach': (0.10, 0, 0.04), 'FrontL.turn': (0, -0.2, 0), 'FrontR.turn': (0, -0.2, 0),
              'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.08, 0, 0.10), 'HindR.reach': (-0.08, 0, 0.10), 'HindL.turn': (0, 0.5, 0), 'HindR.turn': (0, 0.5, 0)}
    touch = {'Body': (0.06, 0, 0.0), 'Pelvis': (0, 0.02, 0), 'Head': (0, -0.05, 0), 'HindL.free': 1, 'HindR.free': 1, 'HindL.reach': (-0.05, 0, 0.06), 'HindR.reach': (-0.05, 0, 0.06)}
    sunk = {'Body': (0.03, 0, 0.0), 'Pelvis': (0, 0.015, 0), 'Chest': (0, 0.08, 0), 'Head': (0, 0.18, 0)}
    return played([(0.0, {}), (0.50, crouch, 'out'), (0.92, deeper), (1.0, thrust, 'in'), (1.10, flight, 'out'), (1.38, folded), (1.55, touch, 'even'),
                   (1.66, plus(sunk, {'Head': (0, -0.08, 0)}), 'even'), (1.76, sunk, 'out'), (2.2, {})], TOAD_LATE, 2.2)


def toad_cast():
    """Gloom spit: it swells and leans far back; at 1.00 the head snaps forward and low, and it stays down there, its
    throat pulsing, while the gloom pours out."""
    swell = {'Body': (-0.07, 0, 0.0), 'Spine': (0, -0.06, 0), 'Chest': (0, -0.16, 0), 'Head': (0, -0.42, 0)}
    spit = {'Body': (0.09, 0, 0.0), 'Spine': (0, 0.04, 0), 'Chest': (0, 0.12, 0), 'Head': (0, 0.30, 0)}
    keys = played([(0.0, {}), (0.62, swell, 'out'), (0.90, plus(swell, {'Body': (-0.01, 0, 0.0), 'Head': (0, -0.05, 0)})), (1.0, spit, 'in'), (1.5, plus(spit, {'Body': (0.01, 0, 0), 'Head': (0, 0.03, 0)})),
                   (2.0, spit), (2.5, {})], TOAD_LATE, 2.5)

    def clip(t):   # the throat while it pours
        pulse = math.sin(TAU * 4 * t) * smooth((t - 1.0) / 0.15) * smooth((2.05 - t) / 0.15)
        return plus(keys(t), {'Chest': (0, -0.02 * pulse, 0), 'Head': (0, 0.045 * pulse, 0)})
    return clip


# ---------------------------------------------------------------- Gale Mantis

# Six walking limbs, three and three; the first pair are also what it strikes with, with the two folded arms at its
# chest. Its limbs are named for the model's own left and right, which are the game's right and left.
MANTIS_LATE = {'Abdomen1': 0.03, 'Abdomen2': 0.07, 'Head': 0.03}
ARMS_UP = {'ArmL': (0, -0.9, 0.2), 'ArmR': (0, -0.9, -0.2)}
ARMS_DOWN = {'ArmL': (0, 0.8, -0.1), 'ArmR': (0, 0.8, 0.1)}


def mantis_free(first, second=None, third=None):
    """Limbs off the ground: (reach forward, outward, up) for the first pair, and for the second and third if given.
    The model's two forelimbs both stand to its right; in the air the one that crosses under the body is brought
    over to its own side, so that the pair is even."""
    pose = {}
    for pair, reach in (('1', first), ('2', second), ('3', third)):
        if reach is not None:
            for side, out in (('L', -1), ('R', 1)):
                pose['Limb%s%s.free' % (side, pair)] = 1
                pose['Limb%s%s.reach' % (side, pair)] = (reach[0], reach[1] * out, reach[2])
    if first is not None:
        pose['LimbR1.reach'] = (first[0] + 0.08, first[1] + 0.30, first[2])
    return pose


def mantis_idle(t):
    """It rocks from side to side as a leaf does, its arms and feelers working."""
    rock = wave(t, 3.0, 0, 2)
    return {'Body': (0, 0.012 * rock, -0.003 * abs(rock)), 'Thorax': (0.03 * rock, 0.02 * wave(t, 3.0), 0), 'Head': (0.05 * wave(t, 3.0, -0.6, 2), 0.04 * wave(t, 3.0, 0, 3), 0.10 * wave(t, 3.0)),
            'Abdomen1': (0, 0.03 * wave(t, 3.0, 0, 3), -0.03 * rock), 'Abdomen2': (0, 0.04 * wave(t, 3.0, -0.6, 3), -0.04 * rock),
            'ArmL': (0, 0.10 * wave(t, 3.0, 0, 2), 0), 'ArmR': (0, 0.10 * wave(t, 3.0, 1.0, 2), 0)}


def mantis_stun():
    """Its thorax droops until the head hangs, arms slack, and the body lolls on its legs."""
    low = {'Body': (0, 0, -0.03), 'Thorax': (0, 0.30, 0), 'Head': (0, 0.30, 0), 'Abdomen1': (0, -0.06, 0), 'ArmL': (0, 0.5, 0), 'ArmR': (0, 0.5, 0)}
    left = plus(low, {'Body': (0, 0.03, -0.006), 'Thorax': (0.08, 0, 0.06), 'Head': (0.15, 0, 0.2), 'Abdomen1': (0, 0, -0.08), 'Abdomen2': (0, 0, -0.1)})
    right = plus(low, {'Body': (0, -0.03, -0.006), 'Thorax': (-0.08, 0, -0.06), 'Head': (-0.15, 0, -0.2), 'Abdomen1': (0, 0, 0.08), 'Abdomen2': (0, 0, 0.1)})
    return played([(0.0, {}), (0.35, low, 'out'), (0.75, left), (1.25, right), (1.65, low), (2.0, {})], MANTIS_LATE)


def mantis_lunge():
    """It draws back on all six, thorax reared and arms cocked; darts, and the forelimbs and arms come down at 0.72;
    its other legs hop after it."""
    draw = plus(ARMS_UP, {'Body': (-0.10, 0, -0.03), 'Thorax': (0, -0.22, 0), 'Head': (0, 0.20, 0), 'Abdomen1': (0, 0.10, 0), 'Abdomen2': (0, 0.08, 0)})
    hold = plus(draw, {'Body': (-0.012, 0, -0.006), 'Thorax': (0, -0.04, 0)})
    dart = plus(ARMS_UP, plus(mantis_free((0.10, 0.02, 0.16)), {'Body': (0.03, 0, -0.02), 'Thorax': (0, -0.10, 0), 'Head': (0, 0.05, 0), 'Abdomen1': (0, 0.05, 0)}))
    hit = plus(ARMS_DOWN, plus(mantis_free((0.20, -0.02, 0.0), (-0.06, 0, 0.04), (-0.08, 0, 0.04)),
                               {'Body': (0.18, 0, -0.02), 'Thorax': (0, 0.30, 0), 'Head': (0, -0.15, 0), 'Abdomen1': (0, -0.08, 0), 'Abdomen2': (0, -0.06, 0)}))
    land = plus(ARMS_DOWN, plus(mantis_free(None, (0.02, 0, 0.05), (0.03, 0, 0.05)), {'Body': (0.12, 0, -0.04), 'Thorax': (0, 0.20, 0), 'Head': (0, -0.05, 0)}))
    gather = {'Body': (0.04, 0, -0.03), 'Thorax': (0, 0.06, 0), 'ArmL': (0, 0.2, 0), 'ArmR': (0, 0.2, 0)}
    return played([(0.0, {}), (0.40, draw, 'out'), (0.56, hold), (0.60, plus(hold, {'Body': (0.004, 0, 0)})), (0.66, dart, 'in'), (0.72, hit, 'even'), (0.78, plus(hit, {'Body': (0.01, 0, -0.01), 'Thorax': (0, 0.04, 0)})),
                   (0.87, land), (0.99, gather), (1.30, {})], MANTIS_LATE, 1.35)


def mantis_sweep():
    """It rears on four legs, forelimbs spread high, twists, and at 0.85 scythes them down and across."""
    rear = plus(ARMS_UP, plus(mantis_free((0.0, 0.16, 0.22)), {'Body': (-0.06, 0, -0.01), 'Thorax': (0, -0.40, 0), 'Head': (0, 0.30, 0), 'Abdomen1': (0, -0.15, 0), 'Abdomen2': (0, -0.05, 0)}))
    top = plus(rear, {'Thorax': (0, -0.05, -0.25), 'Head': (0, 0, 0.2), 'LimbL1.reach': (-0.04, 0, 0.05), 'LimbR1.reach': (-0.04, 0, 0.05)})
    cut = plus(ARMS_DOWN, plus(mantis_free((0.10, -0.12, 0.03)), {'Body': (0.05, 0, -0.03), 'Thorax': (0, 0.25, 0.30), 'Head': (0, -0.10, -0.25), 'Abdomen1': (0, 0.05, -0.1), 'Abdomen2': (0, 0.05, -0.15)}))
    down = plus(ARMS_DOWN, {'Body': (0.05, 0, -0.035), 'Thorax': (0, 0.22, 0.22), 'Head': (0, -0.08, -0.18)})
    return played([(0.0, {}), (0.22, {'Body': (0, 0, -0.03), 'Thorax': (0, 0.06, 0)}, 'out'), (0.58, rear), (0.74, top), (0.85, cut, 'in'), (0.90, down, 'even'), (1.05, plus(down, {'Body': (-0.01, 0, 0.01)})), (1.5, {})],
                  MANTIS_LATE, 1.5)


def mantis_spits(yaw):
    """Reared back with the head tucked, and the head thrown out, `yaw` to the left."""
    turn = {'Thorax': (0, 0, yaw * 0.5), 'Head': (0, 0, yaw * 0.5)}
    back = plus(turn, {'Body': (-0.04, 0, -0.01), 'Thorax': (0, -0.18, 0), 'Head': (0, 0.26, 0), 'ArmL': (0, -0.4, 0), 'ArmR': (0, -0.4, 0), 'Abdomen1': (0, -0.06, 0)})
    spit = plus(turn, {'Body': (0.05, 0, -0.015), 'Thorax': (0, 0.20, 0), 'Head': (0, -0.22, 0), 'ArmL': (0, 0.4, 0), 'ArmR': (0, 0.4, 0), 'Abdomen1': (0, 0.10, 0), 'Abdomen2': (0, 0.08, 0)})
    half = plus(turn, {'Body': (0.0, 0, -0.01), 'Thorax': (0, -0.06, 0), 'Head': (0, 0.10, 0), 'ArmL': (0, -0.2, 0), 'ArmR': (0, -0.2, 0)})
    return back, spit, half


def mantis_bolt():
    """It rears back on its six legs, head tucked; at 0.60 the head is thrown out."""
    back, spit, _ = mantis_spits(0.0)
    return played([(0.0, {}), (0.42, back, 'out'), (0.55, plus(back, {'Thorax': (0, -0.04, 0)})), (0.63, spit, 'in'), (0.76, plus(spit, {'Thorax': (0, -0.06, 0), 'Head': (0, 0.06, 0)})), (1.1, {})],
                  MANTIS_LATE, 1.1)


def mantis_volley():
    """Three spits: to its left at 0.90, ahead at 1.12, to its right at 1.34."""
    side = math.radians(14)
    return played([(0.0, {}), (0.60, mantis_spits(0.0)[0], 'out'), (0.82, mantis_spits(side)[0]), (0.91, mantis_spits(side)[1], 'in'), (1.03, mantis_spits(0.0)[2]), (1.13, mantis_spits(0.0)[1], 'in'),
                   (1.25, mantis_spits(-side)[2]), (1.35, mantis_spits(-side)[1], 'in'), (1.50, plus(mantis_spits(-side)[1], {'Thorax': (0, -0.05, 0)})), (1.9, {})], MANTIS_LATE, 1.9)


def mantis_pounce():
    """It folds its legs until the body hangs low between its knees; springs at 1.00 with every limb flung out;
    draws them under it and lands on the forelimbs at 1.55, the body dropping between its legs again."""
    crouch = plus(ARMS_UP, {'Body': (-0.04, 0, -0.09), 'Thorax': (0, 0.10, 0), 'Head': (0, -0.10, 0), 'Abdomen1': (0, 0.08, 0)})
    deeper = plus(crouch, {'Body': (-0.01, 0, -0.02), 'Thorax': (0, 0.03, 0), 'Abdomen2': (0, 0.08, 0)})
    thrust = {'Body': (0.05, 0, -0.005), 'Thorax': (0, -0.10, 0), 'Head': (0, 0.05, 0), 'ArmL': (0, -0.4, 0), 'ArmR': (0, -0.4, 0)}
    flight = plus(ARMS_UP, plus(mantis_free((0.10, 0.06, 0.14), (0.0, 0.10, 0.10), (-0.12, 0.06, 0.10)), {'Body': (0.05, 0, 0.02), 'Thorax': (0, -0.20, 0), 'Head': (0, 0.15, 0), 'Abdomen1': (0, 0.12, 0), 'Abdomen2': (0, 0.10, 0)}))
    drawn = plus(ARMS_DOWN, plus(mantis_free((0.08, 0, 0.04), (0.0, 0, 0.06), (0.02, 0, 0.07)), {'Body': (0.03, 0, 0.02), 'Thorax': (0, 0.15, 0), 'Head': (0, -0.10, 0), 'Abdomen1': (0, -0.05, 0)}))
    touch = plus(mantis_free(None, (0.0, 0, 0.04), (0.0, 0, 0.04)), {'Body': (0.03, 0, -0.02), 'Thorax': (0, 0.14, 0), 'Head': (0, -0.08, 0)})
    sunk = {'Body': (0.02, 0, -0.09), 'Thorax': (0, 0.12, 0), 'Head': (0, 0.0, 0), 'Abdomen1': (0, 0.06, 0), 'ArmL': (0, 0.3, 0), 'ArmR': (0, 0.3, 0)}
    return played([(0.0, {}), (0.50, crouch, 'out'), (0.92, deeper), (1.0, thrust, 'in'), (1.10, flight, 'out'), (1.38, drawn), (1.55, touch, 'even'), (1.66, plus(sunk, {'Body': (0, 0, 0.04)}), 'even'),
                   (1.76, sunk, 'out'), (2.2, {})], MANTIS_LATE, 2.2)


def mantis_cast():
    """Gale: both forelimbs lifted high and back, the body coiled under them; at 1.00 they slash down and forward,
    crossing; it holds stretched out after them while the wind goes."""
    lift = plus(ARMS_UP, plus(mantis_free((-0.10, 0.14, 0.28)), {'Body': (-0.07, 0, -0.03), 'Thorax': (0, -0.35, 0), 'Head': (0, 0.25, 0), 'Abdomen1': (0, -0.12, 0), 'Abdomen2': (0, -0.06, 0),
                                                                    'ArmL': (0, -0.2, 0.1), 'ArmR': (0, -0.2, -0.1)}))
    high = plus(lift, {'Body': (-0.01, 0, -0.01), 'Thorax': (0, -0.05, 0), 'LimbL1.reach': (-0.03, 0, 0.03), 'LimbR1.reach': (-0.03, 0, 0.03)})
    slash = plus(ARMS_DOWN, plus(mantis_free((0.18, -0.16, 0.04)), {'Body': (0.10, 0, -0.03), 'Thorax': (0, 0.32, 0), 'Head': (0, -0.15, 0), 'Abdomen1': (0, 0.10, 0), 'Abdomen2': (0, 0.10, 0)}))
    held = plus(slash, {'Body': (0.01, 0, 0.004), 'Thorax': (0, -0.03, 0), 'LimbL1.reach': (0.01, 0.03, 0.01), 'LimbR1.reach': (0.01, 0.03, 0.01)})
    return played([(0.0, {}), (0.62, lift, 'out'), (0.90, high), (1.0, slash, 'in'), (1.5, held), (2.0, slash), (2.5, {})], MANTIS_LATE, 2.5)


# ---------------------------------------------------------------- Seraph

# No legs: the robe's hem is its one foot and stays where it stands, so the body acts by bending at the hips and the
# wings and arms do the rest. A left wing or arm rises with a turn about +x and goes forward with one about -z;
# `both` gives the right side the mirror of what the left is given.
SERAPH_LATE = {'WingL2': 0.06, 'WingR2': 0.06, 'Head': 0.03}


def both(**left):
    """A pose for both sides from the left side's turns: both(Wing1=(x, y, z), Arm=...)."""
    pose = {}
    for bone, (x, y, z) in left.items():
        word = bone.rstrip('0123456789').split('_')[0]   # Wing1 is WingL1 and WingR1, Arm_Upper is ArmL_Upper and ArmR_Upper
        pose[word + 'L' + bone[len(word):]] = (x, y, z)
        pose[word + 'R' + bone[len(word):]] = (-x, y, -z)
    return pose


def seraph_idle(t):
    """Its wings open and close a little as it breathes; the head turns."""
    breath = 0.5 * (1 - math.cos(TAU * t / 3.0))
    return plus(both(Wing1=(0.10 * breath, 0, 0.04 * wave(t, 3.0)), Wing2=(0.08 * 0.5 * (1 - math.cos(TAU * t / 3.0 - 0.6)) - 0.08 * 0.5 * (1 - math.cos(-0.6)), 0, 0), Arm=(0.05 * breath, 0, 0)),
                {'Body': (0.004 * wave(t, 3.0), 0, 0), 'Chest': (0, -0.02 * breath, 0), 'Head': (0, 0.03 * wave(t, 3.0, -0.5), 0.07 * wave(t, 3.0))})


def seraph_stun():
    """It bows, wings and arms hanging, and sways."""
    low = plus(both(Wing1=(-0.7, 0, 0.3), Wing2=(-0.5, 0, 0.2), Arm=(-0.5, 0.2, 0)), {'Hips': (0, 0.14, 0), 'Chest': (0, 0.18, 0), 'Head': (0, 0.38, 0)})
    left = plus(low, {'Body': (0, 0.008, 0), 'Hips': (0.08, 0, 0.04), 'Chest': (0.05, 0, 0.05), 'Head': (0.10, 0, 0.12), 'WingL1': (-0.1, 0, 0), 'WingR1': (-0.1, 0, 0)})
    right = plus(low, {'Body': (0, -0.008, 0), 'Hips': (-0.08, 0, -0.04), 'Chest': (-0.05, 0, -0.05), 'Head': (-0.10, 0, -0.12), 'WingL1': (0.1, 0, 0), 'WingR1': (0.1, 0, 0)})
    return played([(0.0, {}), (0.35, low, 'out'), (0.75, left), (1.25, right), (1.65, low), (2.0, {})], SERAPH_LATE)


def seraph_lunge():
    """It leans back from the waist, wings and arms drawn behind it; throws its body forward over a robe that stands
    where it stood (the robe is one bone: leant, its rim would go into the ground), wings and arms sweeping round to
    close at 0.72; then straightens."""
    draw = plus(both(Wing1=(0.35, 0, 0.35), Wing2=(0.15, 0, 0.2), Arm=(0.2, 0, 0.9)), {'Hips': (0, -0.22, 0), 'Chest': (0, -0.16, 0), 'Head': (0, -0.10, 0)})
    hold = plus(draw, {'Hips': (0, -0.03, 0), 'WingL1': (0.05, 0, 0.05), 'WingR1': (-0.05, 0, -0.05)})
    hit = plus(both(Wing1=(-0.10, 0, -0.55), Wing2=(0.0, 0, -0.35), Arm=(0, -0.5, -0.9)), {'Hips': (0, 0.55, 0), 'Chest': (0, 0.25, 0), 'Head': (0, -0.40, 0)})
    close = plus(hit, {'Hips': (0, 0.04, 0), 'WingL1': (0, 0, -0.15), 'WingR1': (0, 0, 0.15), 'WingL2': (0, 0, -0.15), 'WingR2': (0, 0, 0.15)})
    land = plus(both(Wing1=(0.15, 0, 0.1), Arm=(0, -0.2, -0.4)), {'Hips': (0, 0.30, 0), 'Chest': (0, 0.10, 0), 'Head': (0, -0.15, 0)})
    settle = plus(both(Wing1=(0.1, 0, 0.0)), {'Hips': (0, 0.08, 0)})
    return played([(0.0, {}), (0.40, draw, 'out'), (0.56, hold), (0.60, plus(hold, {'Hips': (0, 0.01, 0)})), (0.71, hit, 'in'), (0.76, close, 'even'), (0.88, land), (1.02, settle), (1.30, {})],
                  SERAPH_LATE, 1.35)


def seraph_sweep():
    """It twists to its right with wings and arms high; at 0.85 turns the other way and both wings come round and
    down before it."""
    coil = plus(both(Wing1=(0.55, 0, 0.25), Wing2=(0.3, 0, 0.1), Arm=(1.1, 0, 0.4)), {'Hips': (0, -0.08, -0.35), 'Chest': (0, 0, -0.30), 'Head': (0, -0.1, 0.35)})
    sweep = plus(both(Wing1=(-0.25, 0, -0.45), Wing2=(-0.2, 0, -0.3), Arm=(0.2, 0, -0.7)), {'Hips': (0, 0.15, 0.40), 'Chest': (0, 0.08, 0.35), 'Head': (0, 0.05, -0.40)})
    held = plus(sweep, {'Hips': (0, -0.03, -0.06), 'WingL1': (0.08, 0, 0.08), 'WingR1': (-0.08, 0, -0.08)})
    return played([(0.0, {}), (0.50, coil, 'out'), (0.72, plus(coil, {'Hips': (0, 0, -0.06), 'WingL1': (0.06, 0, 0), 'WingR1': (-0.06, 0, 0)})), (0.85, sweep, 'in'), (1.05, held), (1.5, {})], SERAPH_LATE, 1.5)


def seraph_casts(yaw, arm):
    """Drawn back with one arm raised behind it, and that arm and the head thrown forward, `yaw` to the left."""
    turn = {'Chest': (0, 0, yaw * 0.4), 'Head': (0, 0, yaw * 0.6)}
    k = 1 if arm == 'L' else -1
    back = plus(turn, plus(both(Wing1=(0.25, 0, 0.15)), {'Hips': (0, -0.10, 0), 'Chest': (0, -0.10, 0), 'Head': (0, -0.25, 0), 'Arm' + arm: (1.2 * k, 0, 0.6 * k)}))
    cast = plus(turn, plus(both(Wing1=(0.0, 0, -0.2)), {'Hips': (0, 0.14, 0), 'Chest': (0, 0.12, 0), 'Head': (0, 0.22, 0), 'Arm' + arm: (0.2 * k, -0.4, -0.9 * k)}))
    half = plus(turn, plus(both(Wing1=(0.15, 0, 0.05)), {'Hips': (0, -0.03, 0), 'Chest': (0, -0.04, 0), 'Head': (0, -0.10, 0)}))
    return back, cast, half


def seraph_bolt():
    """It draws back, the right arm raised behind it; at 0.60 the arm and the head are thrown forward."""
    back, cast, _ = seraph_casts(0.0, 'R')
    return played([(0.0, {}), (0.42, back, 'out'), (0.55, plus(back, {'Head': (0, -0.04, 0)})), (0.63, cast, 'in'), (0.76, plus(cast, {'Hips': (0, -0.04, 0), 'Head': (0, -0.06, 0)})), (1.1, {})],
                  SERAPH_LATE, 1.1)


def seraph_volley():
    """Three casts, arm after arm: to its left at 0.90, ahead at 1.12, to its right at 1.34."""
    side = math.radians(14)
    left, mid, right = seraph_casts(side, 'L'), seraph_casts(0.0, 'R'), seraph_casts(-side, 'L')
    return played([(0.0, {}), (0.60, plus(seraph_casts(0.0, 'L')[0], {'ArmR': (-0.7, 0, -0.3)}), 'out'), (0.82, plus(left[0], {'ArmR': (-1.0, 0, -0.5)})), (0.91, plus(left[1], {'ArmR': (-1.2, 0, -0.6)}), 'in'),
                   (1.03, plus(mid[2], {'ArmR': (-1.2, 0, -0.6), 'ArmL': (0.7, 0, 0.3)})), (1.13, plus(mid[1], {'ArmL': (1.2, 0, 0.6)}), 'in'), (1.25, plus(right[2], {'ArmL': (1.2, 0, 0.6)})),
                   (1.35, right[1], 'in'), (1.50, plus(right[1], {'Hips': (0, -0.04, 0)})), (1.9, {})], SERAPH_LATE, 1.9)


def seraph_pounce():
    """It bows deep with its wings folded round it; rises off the ground at 1.00 on spread wings, robe trailing;
    beats once, brakes with wings high, and comes down at 1.55, bowing over the landing."""
    gather = plus(both(Wing1=(-0.35, 0, -0.6), Wing2=(-0.3, 0, -0.5), Arm=(-0.2, 0, -1.2)), {'Hips': (0, 0.30, 0), 'Chest': (0, 0.25, 0), 'Head': (0, 0.25, 0)})
    deeper = plus(gather, {'Hips': (0, 0.05, 0), 'WingL1': (-0.05, 0, -0.08), 'WingR1': (0.05, 0, 0.08)})
    thrust = plus(both(Wing1=(0.35, 0, 0.0), Wing2=(0.2, 0, 0), Arm=(0.4, 0, 0.2)), {'Hips': (0, -0.05, 0), 'Chest': (0, -0.10, 0), 'Head': (0, -0.10, 0)})
    flight = plus(both(Wing1=(0.55, 0, 0.1), Wing2=(0.3, 0, 0), Arm=(0.6, 0, 0.3)), {'Body': (0.04, 0, 0.03), 'Robe.free': 1, 'Robe': (0, 0.35, 0), 'Hips': (0, 0.15, 0), 'Chest': (0, -0.10, 0), 'Head': (0, -0.15, 0)})
    beat = plus(both(Wing1=(-0.30, 0, -0.1), Wing2=(-0.25, 0, 0), Arm=(0.2, 0, -0.4)), {'Body': (0.04, 0, 0.03), 'Robe.free': 1, 'Robe': (0, 0.20, 0), 'Hips': (0, 0.10, 0), 'Head': (0, -0.05, 0)})
    brake = plus(both(Wing1=(0.60, 0, 0.2), Wing2=(0.3, 0, 0.1), Arm=(0.9, 0, 0.3)), {'Body': (0.02, 0, 0.02), 'Robe.free': 1, 'Robe': (0, -0.15, 0), 'Hips': (0, -0.10, 0), 'Chest': (0, -0.05, 0)})
    down = plus(both(Wing1=(0.2, 0, 0.0), Arm=(0.3, 0, 0)), {'Hips': (0, 0.10, 0), 'Chest': (0, 0.05, 0)})
    sunk = plus(both(Wing1=(-0.2, 0, -0.3), Wing2=(-0.15, 0, -0.2), Arm=(-0.2, 0, -0.4)), {'Hips': (0, 0.28, 0), 'Chest': (0, 0.20, 0), 'Head': (0, 0.20, 0)})
    return played([(0.0, {}), (0.50, gather, 'out'), (0.92, deeper), (1.0, thrust, 'in'), (1.10, flight, 'out'), (1.28, beat), (1.44, brake), (1.55, down, 'even'), (1.70, sunk, 'out'), (2.2, {})],
                  SERAPH_LATE, 2.2)


def seraph_cast():
    """Light: wings spread wide and both arms raised to the sky, the face lifted; at 1.00 the arms sweep down and
    out and the wings flare; it holds so, the wings beating slowly, until the light is spent."""
    raised = plus(both(Wing1=(0.55, 0, 0.0), Wing2=(0.3, 0, 0), Arm=(1.7, 0, 0)), {'Hips': (0, -0.10, 0), 'Chest': (0, -0.12, 0), 'Head': (0, -0.30, 0)})
    given = plus(both(Wing1=(0.25, 0, -0.25), Wing2=(0.2, 0, -0.15), Arm=(0.5, 0, 0.4)), {'Hips': (0, 0.10, 0), 'Chest': (0, 0.05, 0), 'Head': (0, 0.10, 0)})
    keys = played([(0.0, {}), (0.62, raised, 'out'), (0.90, plus(raised, {'Head': (0, -0.05, 0), 'WingL1': (0.06, 0, 0), 'WingR1': (-0.06, 0, 0)})), (1.0, given, 'in'), (2.0, given), (2.5, {})], SERAPH_LATE, 2.5)

    def clip(t):   # two slow beats of the wings while it holds
        beat = 0.5 * (1 - math.cos(TAU * 2 * (t - 1.0))) * smooth((t - 1.0) / 0.05) * smooth((2.0 - t) / 0.05)
        return plus(keys(t), both(Wing1=(-0.22 * beat, 0, 0.05 * beat), Wing2=(-0.18 * beat, 0, 0)))
    return clip


# ---------------------------------------------------------------- Night Fiend

# Upright on two legs, one foot before the other in the stance. An arm hanging at its side goes forward and up with
# a turn about -y; a left wing or arm rises sideways with a turn about +x (`both` mirrors it for the right).
FIEND_LATE = {'WingL2': 0.06, 'WingR2': 0.06, 'Cloth': 0.08, 'Head': 0.02}


def fiend_idle(t):
    """Its chest heaves, its head turns and its wings and claws shift."""
    breath = 0.5 * (1 - math.cos(TAU * t / 3.0))
    return plus(both(Wing1=(0.07 * breath, 0, 0.03 * wave(t, 3.0)), Wing2=(0.05 * wave(t, 3.0, -0.7), 0, 0), Arm_Lower=(0, -0.10 * breath, 0)),
                {'Body': (0, 0.005 * wave(t, 3.0), -0.005 * breath), 'Spine': (0, -0.015 * breath, 0), 'Chest': (0, -0.03 * breath, 0), 'Head': (0, 0.03 * breath, 0.12 * wave(t, 3.0)),
                 'Cloth': (0, 0.04 * wave(t, 3.0, 0, 2), 0.03 * wave(t, 3.0))})


def fiend_stun():
    """It slumps forward, arms hanging, knees giving, and sways."""
    low = plus(both(Arm_Upper=(0, -0.40, 0), Arm_Lower=(0, -0.15, 0), Wing1=(0.1, 0, 0.15)), {'Body': (0, 0, -0.03), 'Pelvis': (0, 0.10, 0), 'Spine': (0, 0.15, 0), 'Chest': (0, 0.15, 0), 'Head': (0, 0.30, 0),
                                                                                              'Cloth': (0, -0.2, 0)})
    left = plus(low, {'Body': (0, 0.022, -0.006), 'Pelvis': (0.05, 0, 0.03), 'Spine': (0.04, 0, 0.05), 'Chest': (0.04, 0, 0.05), 'Head': (0.12, 0, 0.15), 'Cloth': (0, 0, -0.1)})
    right = plus(low, {'Body': (0, -0.022, -0.006), 'Pelvis': (-0.05, 0, -0.03), 'Spine': (-0.04, 0, -0.05), 'Chest': (-0.04, 0, -0.05), 'Head': (-0.12, 0, -0.15), 'Cloth': (0, 0, 0.1)})
    return played([(0.0, {}), (0.35, low, 'out'), (0.75, left), (1.25, right), (1.65, low), (2.0, {})], FIEND_LATE)


def fiend_lunge():
    """It sinks back, twisted, the right claw drawn high over its shoulder and its wings spread; springs, the claw
    raking down at 0.72; lands on the fore foot and brings the other up."""
    draw = plus(both(Wing1=(0.45, 0, -0.1), Wing2=(0.3, 0, 0)), {'Body': (-0.09, 0, -0.05), 'Pelvis': (0, -0.10, 0), 'Spine': (0, -0.08, -0.15), 'Chest': (0, -0.10, -0.20), 'Head': (0, -0.05, 0.30),
                                                                 'ArmR_Upper': (0, -2.6, 0), 'ArmR_Lower': (0, -0.9, 0), 'ArmL_Upper': (0, -0.6, 0), 'ArmL_Lower': (0, -0.8, 0), 'Cloth': (0, -0.3, 0)})
    hold = plus(draw, {'Body': (-0.012, 0, -0.008), 'Chest': (0, -0.03, -0.04), 'ArmR_Upper': (0, -0.1, 0)})
    spring = plus(both(Wing1=(0.3, 0, 0.1)), {'Body': (0.02, 0, -0.03), 'Pelvis': (0, 0.05, 0), 'Spine': (0, 0.05, 0), 'Chest': (0, 0.05, 0), 'Head': (0, -0.05, 0),
                                              'ArmR_Upper': (0, -2.3, 0), 'ArmR_Lower': (0, -0.6, 0), 'ArmL_Upper': (0, -0.3, 0), 'LegR.free': 1, 'LegR.reach': (0.05, 0, 0.05)})
    hit = plus(both(Wing1=(0.15, 0, 0.35), Wing2=(0.1, 0, 0.1)), {'Body': (0.15, 0, -0.04), 'Pelvis': (0, 0.15, 0), 'Spine': (0, 0.18, 0.20), 'Chest': (0, 0.22, 0.30), 'Head': (0, -0.18, -0.30),
                                                                  'ArmR_Upper': (0.2, -1.1, 0.3), 'ArmR_Lower': (0, -0.3, 0), 'ArmL_Upper': (0, 0.5, 0), 'ArmL_Lower': (0, -0.4, 0), 'Cloth': (0, 0.4, 0),
                                                                  'LegR.free': 1, 'LegR.reach': (0.12, 0, 0.05), 'LegR.turn': (0, -0.2, 0), 'LegL.free': 1, 'LegL.reach': (-0.10, 0, 0.04), 'LegL.turn': (0, 0.5, 0)})
    rake = plus(hit, {'Body': (0.015, 0, -0.01), 'Chest': (0, 0.06, 0.05), 'ArmR_Upper': (0.1, 0.8, 0.1), 'ArmR_Lower': (0, 0.1, 0), 'LegR.reach': (0, 0, -0.03)})
    land = plus(both(Wing1=(0.3, 0, 0.1)), {'Body': (0.10, 0, -0.06), 'Pelvis': (0, 0.12, 0), 'Spine': (0, 0.10, 0.05), 'Chest': (0, 0.10, 0.10), 'Head': (0, -0.10, -0.1), 'ArmR_Upper': (0, 0.2, 0), 'ArmL_Upper': (0, -0.2, 0),
                                            'LegL.free': 1, 'LegL.reach': (0.03, 0, 0.05)})
    gather = {'Body': (0.03, 0, -0.03), 'Pelvis': (0, 0.05, 0), 'Spine': (0, 0.04, 0)}
    return played([(0.0, {}), (0.40, draw, 'out'), (0.56, hold), (0.60, plus(hold, {'Body': (0.004, 0, 0)})), (0.66, spring, 'in'), (0.71, hit, 'even'), (0.76, rake, 'even'), (0.86, land), (1.0, gather), (1.30, {})],
                  FIEND_LATE, 1.35)


def fiend_sweep():
    """It coils to its right with wings and arms spread wide; at 0.85 it whirls and the wings scythe round it."""
    coil = plus(both(Wing1=(0.9, 0, 0), Wing2=(0.3, 0, 0), Arm_Upper=(0.9, 0, 0)), {'Body': (0, 0, -0.04), 'Pelvis': (0, 0, -0.15), 'Spine': (0, -0.05, -0.30), 'Chest': (0, -0.05, -0.35), 'Head': (0, 0, 0.5),
                                                                                    'Cloth': (0, 0, 0.2)})
    whirl = plus(both(Wing1=(0.8, 0, 0), Wing2=(0.3, 0, 0), Arm_Upper=(0.7, 0, 0)), {'Body': (0.02, 0, -0.05), 'Pelvis': (0, 0.05, 0.20), 'Spine': (0, 0.10, 0.40), 'Chest': (0, 0.10, 0.45), 'Head': (0, 0, -0.6),
                                                                                     'WingL1': (0, 0, 0.4), 'WingR1': (0, 0, 0.4), 'ArmL_Upper': (0, 0, 0.4), 'ArmR_Upper': (0, 0, 0.4), 'Cloth': (0, 0, -0.3)})
    held = plus(whirl, {'Spine': (0, -0.03, -0.06), 'Chest': (0, -0.03, -0.06), 'WingL1': (-0.15, 0, -0.1), 'WingR1': (0.15, 0, -0.1)})
    return played([(0.0, {}), (0.50, coil, 'out'), (0.72, plus(coil, {'Chest': (0, 0, -0.06), 'Spine': (0, 0, -0.04)})), (0.85, whirl, 'in'), (1.05, held), (1.5, {})], FIEND_LATE, 1.5)


def fiend_casts(yaw, arm):
    """Leant back with one claw drawn behind it, and the head and that claw thrown forward, `yaw` to the left."""
    turn = {'Spine': (0, 0, yaw * 0.3), 'Chest': (0, 0, yaw * 0.3), 'Head': (0, 0, yaw * 0.4)}
    back = plus(turn, plus(both(Wing1=(0.6, 0, 0.15), Wing2=(0.25, 0, 0)), {'Body': (-0.06, 0, -0.04), 'Pelvis': (0, -0.10, 0), 'Spine': (0, -0.16, 0), 'Chest': (0, -0.16, 0), 'Head': (0, -0.08, 0),
                                                                            'Arm%s_Upper' % arm: (0, 1.1, 0), 'Arm%s_Lower' % arm: (0, -1.3, 0), 'Cloth': (0, -0.3, 0)}))
    cast = plus(turn, plus(both(Wing1=(0.25, 0, -0.2), Wing2=(0.1, 0, 0)), {'Body': (0.06, 0, -0.05), 'Pelvis': (0, 0.08, 0), 'Spine': (0, 0.18, 0), 'Chest': (0, 0.20, 0), 'Head': (0, 0.12, 0),
                                                                            'Arm%s_Upper' % arm: (0, -1.5, 0), 'Arm%s_Lower' % arm: (0, -0.2, 0), 'Cloth': (0, 0.3, 0)}))
    half = plus(turn, plus(both(Wing1=(0.45, 0, 0.05), Wing2=(0.2, 0, 0)), {'Body': (-0.01, 0, -0.04), 'Spine': (0, -0.06, 0), 'Chest': (0, -0.08, 0), 'Head': (0, -0.05, 0)}))
    return back, cast, half


def fiend_bolt():
    """It leans back, the right claw drawn behind it; at 0.60 the head and the claw are thrown forward."""
    back, cast, _ = fiend_casts(0.0, 'R')
    return played([(0.0, {}), (0.42, back, 'out'), (0.55, plus(back, {'Chest': (0, -0.03, 0)})), (0.63, cast, 'in'), (0.76, plus(cast, {'Spine': (0, -0.04, 0), 'Head': (0, -0.05, 0)})), (1.1, {})],
                  FIEND_LATE, 1.1)


def fiend_volley():
    """Three casts, claw after claw: to its left at 0.90, ahead at 1.12, to its right at 1.34."""
    side = math.radians(14)
    left, mid, right = fiend_casts(side, 'L'), fiend_casts(0.0, 'R'), fiend_casts(-side, 'L')
    cocked = {'ArmR_Upper': (0, 1.1, 0), 'ArmR_Lower': (0, -1.3, 0)}
    return played([(0.0, {}), (0.60, fiend_casts(0.0, 'L')[0], 'out'), (0.82, plus(left[0], cocked)), (0.91, plus(left[1], cocked), 'in'), (1.03, plus(mid[2], plus(cocked, {'ArmL_Upper': (0, -0.6, 0)}))),
                   (1.13, plus(mid[1], {'ArmL_Upper': (0, 0.9, 0), 'ArmL_Lower': (0, -1.2, 0)}), 'in'), (1.25, plus(right[2], {'ArmL_Upper': (0, 1.1, 0), 'ArmL_Lower': (0, -1.3, 0)})),
                   (1.35, right[1], 'in'), (1.50, plus(right[1], {'Spine': (0, -0.04, 0)})), (1.9, {})], FIEND_LATE, 1.9)


def fiend_pounce():
    """It crouches, arms back and wings raised; springs at 1.00 on a beat of them, one knee up and the claws out
    before it; brakes with the wings and lands at 1.55, fore foot first, sinking to its hands."""
    crouch = plus(both(Wing1=(0.5, 0, 0.3), Wing2=(0.2, 0, 0), Arm_Upper=(0, 0.6, 0), Arm_Lower=(0, -0.5, 0)), {'Body': (-0.03, 0, -0.10), 'Pelvis': (0, 0.15, 0), 'Spine': (0, 0.10, 0), 'Head': (0, -0.20, 0),
                                                                                                             'Cloth': (0, -0.3, 0)})
    deeper = plus(crouch, {'Body': (-0.01, 0, -0.02), 'Pelvis': (0, 0.03, 0), 'WingL1': (0.1, 0, 0), 'WingR1': (-0.1, 0, 0)})
    thrust = plus(both(Wing1=(0.2, 0, 0.0), Arm_Upper=(0, -1.0, 0)), {'Body': (0.04, 0, -0.005), 'Pelvis': (0, -0.05, 0), 'Head': (0, -0.05, 0)})
    flight = plus(both(Wing1=(0.9, 0, 0.1), Wing2=(0.35, 0, 0), Arm_Upper=(0, -1.8, 0), Arm_Lower=(0, -0.3, 0)), {'Body': (0.05, 0, 0.02), 'Pelvis': (0, 0.20, 0), 'Spine': (0, 0.05, 0), 'Head': (0, -0.25, 0), 'Cloth': (0, 0.5, 0),
                                                                                                               'LegR.free': 1, 'LegR.reach': (0.04, 0, 0.10), 'LegR.turn': (0, 0.3, 0), 'LegL.free': 1, 'LegL.reach': (-0.08, 0, 0.06), 'LegL.turn': (0, 0.6, 0)})
    brake = plus(both(Wing1=(1.1, 0, 0.2), Wing2=(0.4, 0, 0), Arm_Upper=(0, -1.2, 0), Arm_Lower=(0, -0.5, 0)), {'Body': (0.03, 0, 0.03), 'Pelvis': (0, -0.05, 0), 'Head': (0, -0.05, 0), 'Cloth': (0, 0.2, 0),
                                                                                                             'LegR.free': 1, 'LegR.reach': (0.08, 0, 0.04), 'LegR.turn': (0, -0.2, 0), 'LegL.free': 1, 'LegL.reach': (0.06, 0, 0.05), 'LegL.turn': (0, -0.2, 0)})
    touch = plus(both(Wing1=(0.8, 0, 0.1), Arm_Upper=(0, -0.8, 0)), {'Body': (0.03, 0, -0.03), 'Pelvis': (0, 0.10, 0), 'LegL.free': 1, 'LegL.reach': (0.03, 0, 0.03)})
    sunk = plus(both(Wing1=(0.6, 0, 0.2), Wing2=(0.2, 0, 0), Arm_Upper=(0, -0.6, 0), Arm_Lower=(0, -0.2, 0)), {'Body': (0.02, 0, -0.11), 'Pelvis': (0, 0.18, 0), 'Spine': (0, 0.12, 0), 'Head': (0, -0.20, 0), 'Cloth': (0, -0.3, 0)})
    return played([(0.0, {}), (0.50, crouch, 'out'), (0.92, deeper), (1.0, thrust, 'in'), (1.10, flight, 'out'), (1.40, brake), (1.55, touch, 'even'), (1.66, plus(sunk, {'Body': (0, 0, 0.04)}), 'even'),
                   (1.76, sunk, 'out'), (2.2, {})], FIEND_LATE, 2.2)


def fiend_cast():
    """Rift: it crouches with its wings folded round it and its arms crossed; at 1.00 throws wings and left arm wide
    and drives the right hand at the ground ahead; it holds there while the rift stands open."""
    folded = plus(both(Wing1=(-0.15, 0, -0.9), Wing2=(-0.2, 0, -0.4), Arm_Upper=(-0.4, -0.6, 0), Arm_Lower=(0, -1.4, 0)), {'Body': (0, 0, -0.08), 'Pelvis': (0, 0.12, 0), 'Spine': (0, 0.15, 0), 'Chest': (0, 0.12, 0),
                                                                                                                        'Head': (0, 0.20, 0), 'Cloth': (0, -0.2, 0)})
    tight = plus(folded, {'Body': (0, 0, -0.015), 'Chest': (0, 0.04, 0), 'WingL1': (0, 0, -0.1), 'WingR1': (0, 0, 0.1)})
    thrown = plus(both(Wing1=(1.0, 0, 0.2), Wing2=(0.4, 0, 0)), {'Body': (0.05, 0, -0.14), 'Pelvis': (0, 0.50, 0), 'Spine': (0, 0.22, 0.10), 'Chest': (0, 0.15, 0.15), 'Head': (0, -0.50, -0.2),
                                                                 'ArmL_Upper': (1.3, 0.3, 0.3), 'ArmL_Lower': (0, -0.2, 0), 'ArmR_Upper': (0, -1.15, 0), 'ArmR_Lower': (0, 0.0, 0), 'Cloth': (0, 0.4, 0)})
    held = plus(thrown, {'Body': (0, 0, 0.008), 'WingL1': (-0.08, 0, 0), 'WingR1': (0.08, 0, 0), 'ArmL_Upper': (-0.1, 0, 0), 'Cloth': (0, -0.3, 0)})
    return played([(0.0, {}), (0.62, folded, 'out'), (0.90, tight), (1.0, thrown, 'in'), (1.5, held), (2.0, thrown), (2.5, {})], FIEND_LATE, 2.5)


# ---------------------------------------------------------------- what each monster is

# legs: each leg and the way its knee bends where the model does not show it (None: as it is bent at rest).
# fore: the legs that leave the ground when it rears; the others are the ones it stands on.
# knees: how near the ground a knee may come, in model units, by the beginning of a leg's name (a thick thigh).
# hem: the bone whose tail stands on the ground, for a monster with no legs.
# planted: where the game's table of planted feet (CLIPS) is not this monster's: it stays down where others bound.
# gait: the walk. seconds a cycle; stride, the way a foot goes over the ground under the body, and lift, in model
#   units; duty, the part of a cycle a foot is down; beat, where in its cycle each foot is when the walk begins
#   (0 it has just come down; it must be down, so less than duty); centre moves the middle of a foot's stride from
#   its place at rest; low is how far the body is carried under its height at rest, which gives the legs their bend;
#   bob and sway move the body with the steps, droop hangs a foot that is carried forward; body multiplies the old
#   walk's turns, carry is added to them all through (and so is part of the stance).
# span, view: the preview: how many model units a picture is wide, and how far the camera comes round to the front.
RIGS = {
    'PyreLion': dict(
        legs={'FrontL': 'back', 'FrontR': 'back', 'HindL': None, 'HindR': None}, fore=('FrontL', 'FrontR'),
        gait=dict(seconds=1.1, stride=0.22, duty=0.76, lift={'Front': 0.045, 'Hind': 0.03}, low=0.02, bob=0.003, droop=0.4, carry={'Pelvis': (0, 0.05, 0), 'Neck': (0, -0.03, 0)},
                  beat={'FrontL': 0.0, 'HindL': 0.25, 'FrontR': 0.5, 'HindR': 0.75}, centre={'FrontL': -0.02, 'FrontR': -0.02, 'HindL': -0.03, 'HindR': 0.077}),
        planted={'Cast': [(0.0, 2.5, 'all')]},
        clips={'Idle': lion_idle, 'Stun': lion_stun(), 'Lunge': lion_lunge(), 'Sweep': lion_sweep(), 'Bolt': lion_bolt(), 'Volley': lion_volley(),
               'Pounce': lion_pounce(), 'Cast': lion_cast()}),
    'StormDrake': dict(
        legs={'LegR': None, 'LegL': None}, span=1.8,
        gait=dict(seconds=1.4, stride=0.20, duty=0.62, lift={'Leg': 0.05}, low=0.008, bob=0.004, droop=0.35,
                  beat={'LegR': 0.02, 'LegL': 0.52}, centre={'LegR': -0.0935, 'LegL': 0.0677}),
        clips={'Idle': drake_idle, 'Stun': drake_stun(), 'Lunge': drake_lunge(), 'Sweep': drake_sweep(), 'Bolt': drake_bolt(), 'Volley': drake_volley(),
               'Pounce': drake_pounce(), 'Cast': drake_cast()}),
    'RimeMammoth': dict(
        legs={'FrontL': 'back', 'FrontR': 'back', 'HindL': 'fore', 'HindR': 'fore'}, fore=('FrontL', 'FrontR'), span=1.6,
        gait=dict(seconds=2.0, stride=0.20, duty=0.78, lift={'Front': 0.04, 'Hind': 0.035}, low=0.005, bob=0.002, droop=0.25,
                  beat={'FrontL': 0.0, 'HindL': 0.25, 'FrontR': 0.5, 'HindR': 0.75}, centre={'FrontL': -0.04, 'FrontR': -0.04}),
        planted={'Cast': [(0.0, 2.5, 'hind'), (1.0, 2.5, 'all')]},
        clips={'Idle': mammoth_idle, 'Stun': mammoth_stun(), 'Lunge': mammoth_lunge(), 'Sweep': mammoth_sweep(), 'Bolt': mammoth_bolt(), 'Volley': mammoth_volley(),
               'Pounce': mammoth_pounce(), 'Cast': mammoth_cast()}),
    'GloomToad': dict(
        legs={'FrontL': None, 'FrontR': None, 'HindL': None, 'HindR': None}, fore=('FrontL', 'FrontR'), span=2.0, knees={'Hind': 0.15},
        # its forefeet stand nearer its chest than the model has them: that leaves its forelimbs the length to lean back on
        gait=dict(seconds=1.0, stride=0.10, duty=0.72, lift={'Front': 0.05, 'Hind': 0.035}, low=0.0, bob=0.0, droop=0.3,
                  beat={'FrontL': 0.11, 'HindR': 0.21, 'FrontR': 0.61, 'HindL': 0.71}, centre={'FrontL': -0.06, 'FrontR': -0.06}),
        planted={'Cast': [(0.0, 2.5, 'all')]},
        clips={'Idle': toad_idle, 'Stun': toad_stun(), 'Lunge': toad_lunge(), 'Sweep': toad_sweep(), 'Bolt': toad_bolt(), 'Volley': toad_volley(),
               'Pounce': toad_pounce(), 'Cast': toad_cast()}),
    'GaleMantis': dict(
        legs={'LimbL1': None, 'LimbR1': None, 'LimbL2': None, 'LimbR2': None, 'LimbL3': None, 'LimbR3': None}, fore=('LimbL1', 'LimbR1'),
        gait=dict(seconds=0.9, stride=0.14, duty=0.62, lift={'Limb': 0.05}, low=0.01, bob=0.003,
                  beat={'LimbL1': 0.02, 'LimbR2': 0.02, 'LimbL3': 0.02, 'LimbR1': 0.52, 'LimbL2': 0.52, 'LimbR3': 0.52}),
        clips={'Idle': mantis_idle, 'Stun': mantis_stun(), 'Lunge': mantis_lunge(), 'Sweep': mantis_sweep(), 'Bolt': mantis_bolt(), 'Volley': mantis_volley(),
               'Pounce': mantis_pounce(), 'Cast': mantis_cast()}),
    'Seraph': dict(
        legs={}, hem='Robe', span=1.5, view=35.0, planted={'Lunge': [(0.0, 1.35, 'all')]},
        # it glides: no foot steps, so any speed fits its walk; `speed` is the one its lean and its wings are posed for
        gait=dict(seconds=2.4, speed=110.0, low=0.0, sway=0.004, body=1.8, beat={}, carry={'Hips': (0, 0.06, 0), 'Head': (0, -0.05, 0)}),
        clips={'Idle': seraph_idle, 'Stun': seraph_stun(), 'Lunge': seraph_lunge(), 'Sweep': seraph_sweep(), 'Bolt': seraph_bolt(), 'Volley': seraph_volley(),
               'Pounce': seraph_pounce(), 'Cast': seraph_cast()}),
    'NightFiend': dict(
        legs={'LegR': None, 'LegL': None}, span=1.6, view=25.0,
        gait=dict(seconds=1.3, stride=0.20, duty=0.62, lift={'Leg': 0.05}, low=0.015, bob=0.004, droop=0.25, beat={'LegR': 0.02, 'LegL': 0.52}),
        clips={'Idle': fiend_idle, 'Stun': fiend_stun(), 'Lunge': fiend_lunge(), 'Sweep': fiend_sweep(), 'Bolt': fiend_bolt(), 'Volley': fiend_volley(),
               'Pounce': fiend_pounce(), 'Cast': fiend_cast()}),
}


# ---------------------------------------------------------------- building

def open_rig(name, fresh=False):
    """The monster on its skeleton, from Saved/Creatures/rigs/<Name>.blend: (scene, armature, mesh). The file is the
    scene build_physis_monsters.build leaves when the mesh hangs on its bones, kept so that it need not be solved
    every time; it is made again when the model or the skeleton it was made from has changed."""
    spec = MONSTERS[name]
    model = monsters.MODELS / (spec['model'] + '.glb')
    code = Path(monsters.__file__)   # the skin is solved there: a change to it may change the rig
    made_from = json.dumps([spec['bones'], spec['turn'], spec['length_cm'], spec.get('roots'), model.stat().st_size, int(model.stat().st_mtime), code.stat().st_size, int(code.stat().st_mtime)])
    path = RIG_FILES / (name + '.blend')
    if path.exists() and not fresh:
        bpy.ops.wm.open_mainfile(filepath=str(path))
        arm = bpy.data.objects['Armature']
        if arm.get('made_from') == made_from:
            ob = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
            if not (RIG_FILES / (name + '.json')).exists():
                measure_soles(name, arm, ob)
            return bpy.context.scene, arm, ob
    scene, arm, ob = monsters.build(name, rig_only=True)
    arm['made_from'] = made_from
    RIG_FILES.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    measure_soles(name, arm, ob)
    return scene, arm, ob


def clip_of(name, clip_name):
    """(seconds, frames, pose at a time) of one of a monster's clips."""
    rig = RIGS[name]
    stance = walk(name, 0.0)
    if clip_name == 'Walk':
        seconds = rig['gait']['seconds']
        return seconds, int(round(seconds * FPS)), lambda t: walk(name, t % seconds)
    seconds, loops = CLIPS[clip_name][0], CLIPS[clip_name][1]
    added = rig['clips'][clip_name]
    frames = int(math.ceil(seconds * FPS - 1e-6))   # 1.35 s is 40.5 frames: the clip is 41 long and stands in the stance at the end
    return seconds, frames, lambda t: plus(stance, added(t % seconds if loops else min(t, seconds)))


def planted(sk, clip_name, t):
    """What the game's table says is on the ground at t: [(leg, or None for the hem, and its place)]."""
    hem = [(None, sk.tail[sk.hem])] if sk.hem is not None else []
    if clip_name == 'Walk':
        gait = sk.rig['gait']
        down = list(hem)
        for leg in sk.legs:
            x, up, swing = step(gait, leg.name, t)
            if swing is None:
                down.append((leg, leg.spot + np.array([x, 0.0, 0.0])))
        return down
    which = {feet for start, end, feet in sk.rig.get('planted', {}).get(clip_name, CLIPS[clip_name][2]) if start - 1e-6 <= t <= end + 1e-6}
    return (hem if which else []) + [(leg, leg.spot) for leg in sk.legs if 'all' in which or ('fore' if leg.fore else 'hind') in which]


def measure_soles(name, arm, ob):
    """Where the skin of each foot meets the ground, in model units, written beside the rig file as
    {leg: {'toe': point, 'sole': points}}. The toe is the foremost point of the sole (the joints are laid in by eye,
    and a foot that rolls about a toe an inch inside its sole pushes the sole's rim into the ground); for a leg with
    no foot bone it is the middle of the lowest skin of its tip. The sole is the outermost skin of the foot, low and
    to every side: what could touch the ground when the foot is turned."""
    size = arm.data.bones['Root'].length / 0.06
    count = len(ob.data.vertices)
    points = np.empty(count * 3)
    ob.data.vertices.foreach_get('co', points)
    points = points.reshape(-1, 3) / size
    rows = {row[0]: row for row in MONSTERS[name]['bones']}
    ways = np.array([(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)) for e in (-1.5708, -1.05, -0.52, 0.0) for a in np.arange(0, TAU - 0.01, TAU / 8)])
    out = {}
    for leg in RIGS[name]['legs']:
        bone = leg + '_Foot' if leg + '_Foot' in rows else leg + '_Lower'
        group = ob.vertex_groups[bone].index
        held = np.array([any(g.group == group and g.weight > 0.5 for g in v.groups) for v in ob.data.vertices])
        skin = points[held]
        low = skin[skin[:, 2] < skin[:, 2].min() + 0.008]
        if bone.endswith('_Foot'):
            head, tail = np.array(rows[bone][2]), np.array(rows[bone][3])
            ahead = (tail - head) * (1, 1, 0)
            ahead = ahead / np.linalg.norm(ahead)
            toe = tail + ahead * float(np.percentile((low - tail) @ ahead, 97))
        else:
            toe = low.mean(0)
            skin = skin[skin[:, 2] < skin[:, 2].min() + 0.06]   # a leg's tip, not its whole shin
        toe[2] = low[:, 2].min()
        sole = np.unique(np.vstack([skin[(skin @ ways.T).argmax(0)], toe]).round(4), axis=0)
        out[leg] = {'toe': [round(float(v), 4) for v in toe], 'sole': sole.tolist()}
    (RIG_FILES / (name + '.json')).write_text(json.dumps(out))
    return out


def build(name, out, preview=False, skeleton=False, fresh=False, before=None):
    """Every clip of one monster keyed, checked and written into `out`; returns its entry for moves.json. `before`
    is the entry the folder has now: it says which rig the folder's skeleton file is from."""
    scene, arm, ob = open_rig(name, fresh)
    sk = Skeleton(name)
    size = arm.data.bones['Root'].length / float(np.linalg.norm(sk.tail[0] - sk.head[0]))   # centimetres to a model unit
    count = len(ob.data.vertices)
    points = np.empty(count * 3)
    ob.data.vertices.foreach_get('co', points)
    points = points.reshape(-1, 3)
    ground = float(points[:, 2].min())   # cm
    rest = {bone.name: np.array(bone.matrix_local.to_3x3()) for bone in arm.data.bones}
    assert sorted(bone.name for bone in arm.data.bones) == sorted(sk.names)
    for bone in arm.data.bones:   # the armature is the one this file's arrays describe
        assert np.allclose(np.array(bone.head_local) / size, sk.head[sk.index[bone.name]], atol=1e-4), bone.name
    scene.render.fps = FPS
    for bone in arm.pose.bones:
        bone.rotation_mode = 'QUATERNION'
    gait = RIGS[name]['gait']
    owner = np.zeros(count, int)   # the bone that holds each vertex most: to say what it is that goes under the ground
    most = np.zeros(count)
    for vertex in ob.data.vertices:
        for group in vertex.groups:
            if group.weight > most[vertex.index]:
                most[vertex.index], owner[vertex.index] = group.weight, group.group
    report = {'skeleton': 'SK_MN_%s.fbx' % name, 'length_cm': MONSTERS[name]['length_cm'],
              'half_size_cm': [round(float(v), 1) for v in (points.max(0) - points.min(0)) / 2], 'floor_cm': round(-ground, 1),
              'walk_speed_cm_s': round(gait['speed'] if 'speed' in gait else gait['stride'] / gait['duty'] / gait['seconds'] * size, 1),
              'walk_cycle_s': gait['seconds'], 'walk_any_speed': not sk.legs, 'planted_feet': sk.feet,
              'rig': hashlib.md5(arm['made_from'].encode()).hexdigest()[:12], 'clips': {}}
    if skeleton or (before or {}).get('rig') != report['rig'] or not (out / report['skeleton']).exists():
        monsters.write_skeleton(arm, ob, name, out)
        print('SKELETON %s written' % report['skeleton'], flush=True)
    if preview:
        import tempfile
        ground_row, folder, tiles = studio(scene, name, size, ground), Path(tempfile.mkdtemp()), {}
    stance = sk.forward(*sk.solve(walk(name, 0.0)))[:2]
    for clip_name in CLIPS:
        seconds, frames, pose_at = clip_of(name, clip_name)
        arm.animation_data_clear()
        arm.animation_data_create()
        arm.animation_data.action = bpy.data.actions.new(clip_name)
        solved, last = [], {}
        drift = under = 0.0
        for frame_number in range(frames + 1):
            t = 0.0 if (CLIPS[clip_name][1] and frame_number == frames) else frame_number / FPS   # a loop ends as it began
            turns, shift = sk.solve(pose_at(t))
            heads, tails, whole = sk.forward(turns, shift)
            solved.append((heads, tails))
            for leg, place in planted(sk, clip_name, min(t, seconds)):
                if leg is None:
                    drift = max(drift, float(np.linalg.norm(tails[sk.hem] - place)) * size)
                else:   # how far its toe is from its place over the ground, and how far its sole is off the ground
                    toe, low = sk.toe(leg, heads, whole)
                    drift = max(drift, float(np.linalg.norm((toe - place)[:2])) * size, abs(low - place[2]) * size)
            under = max(under, min(ground, float(sk.tail[:, 2].min()) * size) - float(min(heads[1:, 2].min(), tails[1:, 2].min())) * size)
            for k, bone_name in enumerate(sk.names):
                if k == 0:
                    continue
                bone, b = arm.pose.bones[bone_name], rest[bone_name]
                q = Matrix(b.T @ turns[k] @ b).to_quaternion()
                if bone_name in last and last[bone_name].dot(q) < 0:
                    q.negate()
                last[bone_name] = q.copy()
                bone.rotation_quaternion = q
                bone.keyframe_insert('rotation_quaternion', frame=frame_number)
                if k in sk.body:
                    bone.location = Vector(b.T @ (shift * size))
                    bone.keyframe_insert('location', frame=frame_number)
        # the same frames as Blender has them: the bones against the arithmetic above, and the skin against the ground
        differ = mesh_under = 0.0
        lowest = ''
        for frame_number in range(frames + 1):
            scene.frame_set(frame_number)
            heads, tails = solved[frame_number]
            for k, bone_name in enumerate(sk.names):
                bone = arm.pose.bones[bone_name]
                differ = max(differ, float(np.linalg.norm(np.array(bone.head) - heads[k] * size)), float(np.linalg.norm(np.array(bone.tail) - tails[k] * size)))
            skin = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            skin.vertices.foreach_get('co', points.ravel())
            if ground - float(points[:, 2].min()) > mesh_under:
                mesh_under = ground - float(points[:, 2].min())
                lowest = '%s at %.2f s' % (ob.vertex_groups[owner[int(points[:, 2].argmin())]].name, frame_number / FPS)
        scene.frame_start, scene.frame_end = 0, frames
        for file_name in [clip_name] + [old for old, new in ALIASES.items() if new == clip_name]:
            arm.animation_data.action.name = file_name
            monsters.select(arm)
            bpy.ops.export_scene.fbx(filepath=str(out / ('A_MN_%s_%s.fbx' % (name, file_name))), object_types={'ARMATURE'}, bake_anim=True,
                                     bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
                                     bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0, bake_anim_step=1.0, **FBX)
        ends = max(float(np.abs(solved[0][k] - solved[-1][k]).max()) for k in (0, 1)) * size   # the last frame against the first
        starts = max(float(np.abs(solved[0][k] - stance[k]).max()) for k in (0, 1)) * size   # and the first against the stance
        ok = drift <= ALLOWED and under <= ALLOWED and mesh_under <= ALLOWED and differ < 0.01 and ends < 0.01 and starts < 0.01
        table = [] if clip_name == 'Walk' else [list(row) for row in RIGS[name].get('planted', {}).get(clip_name, CLIPS[clip_name][2])]
        report['clips'][clip_name] = {'seconds': round(seconds, 4), 'frames': frames, 'length_s': round(frames / FPS, 4), 'loop': CLIPS[clip_name][1], 'planted': table,
                                      'drift_cm': round(drift, 3), 'under_cm': round(max(under, 0.0), 3), 'mesh_under_cm': round(max(mesh_under, 0.0), 3),
                                      'blender_cm': round(differ, 4), 'ends_cm': round(max(ends, starts), 4), 'ok': bool(ok)}
        print('CHECK %-12s %-7s %2d frames  drift %.3f  under %.3f  mesh_under %.3f %s  blender %.4f  %s' % (
            name, clip_name, frames, drift, max(under, 0.0), max(mesh_under, 0.0), '(%s)' % lowest if lowest else '', differ, 'ok' if ok else 'FAILED'), flush=True)
        if preview:
            tiles[clip_name] = shots(scene, name, clip_name, seconds, frames, folder)
    for old, new in ALIASES.items():
        report['clips'][old] = dict(report['clips'][new], same_as=new)
    if preview:
        sheet(name, tiles, ground_row, (STRIPS if out == OUT else out) / (name + '.png'))
        shutil.rmtree(folder)
    return report


def studio(scene, name, size, ground):
    """The preview's camera and light: from the side (the monster faces right) at the height of the ground and with
    nothing foreshortened, so the ground is one line; RIGS 'view' brings it round towards the front for a monster
    whose wings spread sideways. Returns the row of the picture the ground is on."""
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'TEXTURE'
    scene.display.shading.show_cavity = True
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.resolution_x, scene.render.resolution_y = TILE
    scene.render.resolution_percentage = 100
    span = RIGS[name].get('span', 1.7) * size             # cm across a tile
    ground_row = TILE[1] - 26
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = 'ORTHO', span, 100000
    turn = math.radians(RIGS[name].get('view', 0.0))      # degrees the camera is brought round towards the front
    cam.location = (math.sin(turn) * 20 * size, -math.cos(turn) * 20 * size, ground + (ground_row - TILE[1] / 2) * span / TILE[0])
    cam.rotation_euler = (math.radians(90), 0, turn)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return ground_row


def shots(scene, name, clip_name, seconds, frames, folder):
    """Eight moments of the clip now keyed: [(seconds, picture)]."""
    from PIL import Image
    out = []
    for k, t in enumerate(MOMENTS.get(clip_name) or [seconds * k / 8 for k in range(8)]):
        frame_number = min(int(round(t * FPS)), frames)
        scene.frame_set(frame_number)
        scene.render.filepath = str(folder / ('%s_%s_%d.png' % (name, clip_name, k)))
        bpy.ops.render.render(write_still=True)
        out.append((frame_number / FPS, Image.open(scene.render.filepath).convert('RGBA')))
    return out


def sheet(name, rows, ground_row, path):
    """The preview sheet: a row a clip, its name at the left, the ground drawn over the monster so that anything
    under it shows."""
    from PIL import Image, ImageDraw, ImageFont
    margin, (wide, high) = 104, TILE
    big, small = ImageFont.load_default(22), ImageFont.load_default(14)
    page = Image.new('RGB', (margin + 8 * wide, len(rows) * high), (118, 124, 134))
    draw = ImageDraw.Draw(page, 'RGBA')
    for row, (clip_name, tiles) in enumerate(rows.items()):
        top = row * high
        for k, (t, picture) in enumerate(tiles):
            page.paste(picture, (margin + k * wide, top), picture)
            draw.text((margin + k * wide + 6, top + 4), '%.2f s' % t, font=small, fill=(255, 255, 255, 255))
        draw.rectangle([margin, top + ground_row, margin + 8 * wide, top + high], fill=(40, 44, 52, 110))
        draw.line([margin, top + ground_row, margin + 8 * wide, top + ground_row], fill=(20, 22, 26, 255), width=2)
        draw.line([0, top, margin + 8 * wide, top], fill=(70, 74, 82, 255), width=1)
        for k in range(1, 8):
            draw.line([margin + k * wide, top, margin + k * wide, top + high], fill=(100, 105, 114, 255), width=1)
        draw.text((8, top + high // 2 - 12), clip_name, font=big, fill=(255, 255, 255, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    page.save(path)


def main():
    words = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    folder = Path(words.pop(words.index('--out') + 1)) if '--out' in words else OUT
    switches = {w for w in words if w.startswith('--')}
    names = [w for w in words if not w.startswith('--')] or list(RIGS)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'moves.json'
    out = json.loads(path.read_text()) if path.exists() else {}
    for name in names:
        out[name] = build(name, folder, '--preview' in switches, '--skeleton' in switches, '--fresh' in switches, out.get(name))
    path.write_text(json.dumps({name: out[name] for name in MONSTERS if name in out}, indent=1))
    failed = ['%s %s' % (name, clip) for name in names for clip, row in out[name]['clips'].items() if not row['ok']]
    if failed:
        raise SystemExit('CHECK FAILED: ' + ', '.join(failed))


if __name__ == '__main__':
    main()
