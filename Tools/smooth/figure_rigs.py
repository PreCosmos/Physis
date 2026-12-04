"""Skeletons, skin weights and walk and idle cycles for the sculpted figures (2026-11-21).

The robots, Cassian, Tally and the First Ones are built as single posed meshes (Tools/*_meshes). This module gives
each a `rig` in the form Tools/build_physis_arche_rigs.py reads (bones, four weights per vertex, animations as pose(t)
functions), worked out from the finished mesh:

- A figure is made of separate shells (plates, joints, garments). A hard shell rides one bone whole, chosen by where
  its centre is, so no plate bends. A shell that spans a knee is split by height.
- Cloth (the slot CN_Cloth) is blended: an apron follows both thighs, a First One's skirt is two halves that swing in
  turn like steps under a robe, and a mantle hangs from the shoulders.
- Legs are posed by two-bone IK from a foot path (flat while it stands, lifted while it swings), with the pelvis
  lowered just enough that the standing foot reaches the ground, so the feet do not slide at `speed` cm/s.

FIGURES lists every figure: kit folder, module, builder, kind and its measures in metres (taken from
Tools/smooth/figure_probe.py's gridded silhouettes). rig(name) returns the built Part with part.rig and part.speed.
A pose maps a bone to a rotation vector in mesh axes; the key 'Pelvis.loc' is an offset in metres.
"""
import importlib
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TAU = 2 * math.pi

FIGURES = {
    'SM_CP_Robot': dict(kit='conclave', module='people', builder='robot', kind='biped',
                        hip=.9, knee=.5, ankle=.1, leg_y=.1, leg_reach=(.2, .2), leg_top=.86, waist=1.15, neck=1.56,
                        arm_y=.2, shoulder=1.43, stride=.46, seconds=1.15, lift=.07, arm_swing=14),
    'SM_CP_Mechanoid': dict(kit='conclave', module='people', builder='mechanoid', kind='biped',
                            hip=1.32, knee=.9, ankle=.14, leg_y=.2, leg_reach=(.42, .3), leg_top=1.22, waist=1.62, neck=2.42,
                            arm_y=None, shoulder=2.2, stride=.62, seconds=1.5, lift=.09, arm_swing=0, upper=(.36, .3, 1.0)),
    'SM_GP_Thessaly': dict(kit='grove', module='machines', builder='thessaly', kind='biped',
                           hip=.9, knee=.5, ankle=.08, leg_y=.085, leg_reach=(.2, .2), leg_top=.9, waist=1.02, neck=1.56,
                           arm_y=None, shoulder=1.45, stride=.4, seconds=1.1, lift=.06, arm_swing=0, apron=(.54, .92), upper=(.19, .25, .7)),
    'SM_TP_Cassian': dict(kit='threshold', module='figures', builder='cassian', kind='biped',
                          hip=1.0, knee=.55, ankle=.13, leg_y=.12, leg_reach=(.22, .2), leg_top=.95, waist=1.18, neck=1.7,
                          arm_y=.25, shoulder=1.55, stride=.52, seconds=1.2, lift=.08, arm_swing=12),
    'SM_DP_Tally': dict(kit='ardent', module='figures', builder='tally', kind='tracked', deck=.5, arm_y=.4, shoulder=1.78, speed=70.0),
    'SM_AP_Aeon': dict(kit='arche', module='figures', builder='aeon', kind='robed', built=2.3, speed=48.0, seconds=2.0),
    'SM_AP_Serene0': dict(kit='arche', module='figures', builder='serene', arg=0, kind='robed', built=2.3, speed=62.0, seconds=1.7),
    'SM_AP_Serene1': dict(kit='arche', module='figures', builder='serene', arg=1, kind='robed', built=2.3, speed=62.0, seconds=1.7),
    'SM_AP_Serene2': dict(kit='arche', module='figures', builder='serene', arg=2, kind='robed', built=2.3, speed=62.0, seconds=1.7),
    'SM_AP_Vigil': dict(kit='arche', module='figures', builder='vigil', kind='robed', built=2.3, speed=58.0, seconds=1.8),
    'SM_YP_Caedra': dict(kit='asteria', module='figures', builder='caedra', kind='robed', built=2.3, speed=58.0, seconds=1.8),
}
IDLE_SECONDS = 8.0


def build(name):
    spec = FIGURES[name]
    sys.path.insert(0, str(ROOT / 'Tools' / (spec['kit'] + '_meshes')))
    builder = getattr(importlib.import_module(spec['module']), spec['builder'])
    return builder(spec['arg']) if 'arg' in spec else builder()


def shells(part):
    """A shell number per vertex (vertices joined by faces), and each vertex's material slot name."""
    n = len(part.v)
    parent = np.arange(n)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    slot = np.full(n, -1)
    for face, m in zip(part.f, part.m):
        a = find(face[0])
        for i in face[1:]:
            b = find(i)
            if a != b:
                parent[b] = a
        for i in face:
            slot[i] = m
    roots = np.array([find(i) for i in range(n)])
    _, label = np.unique(roots, return_inverse=True)
    names = np.array(part.slots + ['?'])[slot]
    return label, names


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Rig:
    def __init__(self, part, bones):
        self.part, self.bones = part, bones
        self.names = [b[0] for b in bones]
        self.v = np.asarray(part.v, np.float64)
        self.W = np.zeros((len(self.v), len(bones)))

    def give(self, mask, bone, amount=1.0):
        self.W[mask, self.names.index(bone)] += amount if np.isscalar(amount) else amount[mask]

    def finish(self, anims, speed):
        total = self.W.sum(1)
        if (total < 1e-6).any():
            raise ValueError('%s: %d vertices without weights' % (self.part.name, int((total < 1e-6).sum())))
        W = self.W / total[:, None]
        index = np.argsort(-W, 1)[:, :4]
        weight = np.take_along_axis(W, index, 1)
        weight = weight / weight.sum(1, keepdims=True)
        index = np.where(weight > 0, index, 0)
        self.part.rig = {'bones': self.bones, 'index': index.astype(np.int32), 'weight': weight, 'anims': anims}
        self.part.speed = speed
        return self.part


def up(z, y=0.0, x=0.0, length=.12):
    return (x, y, z), (x, y, z + length)


def biped(part, s):
    hip, knee, ankle, ly = s['hip'], s['knee'], s['ankle'], s['leg_y']
    bones = [('Root', None, (0, 0, 0), (.2, 0, 0)), ('Pelvis', 'Root') + up(hip), ('Spine', 'Pelvis') + up(s['waist']), ('Head', 'Spine') + up(s['neck'])]
    for side, y in (('L', -ly), ('R', ly)):
        bones += [('Thigh' + side, 'Pelvis', (0, y, hip), (0, y, knee)), ('Shin' + side, 'Thigh' + side, (0, y, knee), (0, y, ankle)),
                  ('Foot' + side, 'Shin' + side, (0, y, ankle), (.14, y, ankle))]
        if s['arm_y']:
            ay = math.copysign(s['arm_y'] + .05, y)
            bones.append(('Arm' + side, 'Spine', (0, ay, s['shoulder']), (0, ay, s['shoulder'] - .3)))
    r = Rig(part, bones)
    v = r.v
    label, slots = shells(part)
    reach_y, reach_x = s['leg_reach']
    apron = s.get('apron')
    upper = s.get('upper')      # (|y|, |x|, z): a hard shell centred outside these and above z hangs from the torso (arms, tools)
    for k in range(label.max() + 1):
        mask = label == k
        p = v[mask]
        c, low, high = p.mean(0), p[:, 2].min(), p[:, 2].max()
        side = 'L' if c[1] < 0 else 'R'
        cloth = slots[mask][0] == 'CN_Cloth'
        if apron and cloth and low < apron[1] and c[2] < s['waist']:
            # An apron or skirt: glued to the pelvis at its top, following each thigh more toward the hem.
            z, y = v[:, 2], v[:, 1]
            follow = .55 * smooth((apron[1] - z) / (apron[1] - apron[0]))
            right = smooth((y + .06) / .12)
            r.give(mask, 'Pelvis', 1 - follow)
            r.give(mask, 'ThighL', follow * (1 - right))
            r.give(mask, 'ThighR', follow * right)
        elif s['arm_y'] and abs(c[1]) > s['arm_y'] and not cloth and c[2] > ankle + .3:
            r.give(mask, 'Arm' + side)
        elif upper and not cloth and (abs(c[1]) > upper[0] or abs(c[0]) > upper[1]) and (c[2] > upper[2] or abs(c[0]) > upper[1]):
            r.give(mask, 'Spine')
        elif c[2] < s['leg_top'] and .03 < abs(c[1]) < reach_y and abs(c[0]) < reach_x and not cloth:
            if low < knee - .07 and high > knee + .07:      # one shell for thigh and shin: split it at the knee
                z = v[:, 2]
                upper = smooth((z - (knee - .03)) / .06)
                r.give(mask, 'Thigh' + side, upper)
                r.give(mask, 'Shin' + side, 1 - upper)
            elif c[2] > knee:
                r.give(mask, 'Thigh' + side)
            elif c[2] > ankle + .04 and high > ankle + .12:
                r.give(mask, 'Shin' + side)
            else:
                r.give(mask, 'Foot' + side)
        elif c[2] > s['neck']:
            r.give(mask, 'Head')
        elif c[2] > s['waist']:
            r.give(mask, 'Spine')
        else:
            r.give(mask, 'Pelvis')
    a, b = hip - knee, knee - ankle
    S, T, lift = s['stride'], round(s['seconds'] * 30) / 30, s['lift']     # whole frames at 30 fps, so the loop closes
    H = math.sqrt((.995 * (a + b)) ** 2 - (S / 2) ** 2)
    drop = (a + b) - H
    swing = math.radians(s['arm_swing'])

    def leg(phase, pose, side):
        phase %= 1.0
        if phase < .5:
            x, rise = S / 2 - S * (phase / .5), 0.0
        else:
            u = (phase - .5) / .5
            x, rise = -S / 2 + S * (.5 - .5 * math.cos(math.pi * u)), lift * math.sin(math.pi * u)
        h = H - rise
        d = min(math.hypot(x, h), .9999 * (a + b))
        thigh = math.atan2(x, h) + math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))
        flex = math.pi - math.acos(max(-1, min(1, (a * a + b * b - d * d) / (2 * a * b))))
        toe = -.25 * math.sin(math.pi * u) if phase >= .5 else 0.0
        pose['Thigh' + side] = (0, -thigh, 0)
        pose['Shin' + side] = (0, flex, 0)
        pose['Foot' + side] = (0, thigh - flex + toe, 0)

    def walk(t):
        f = t / T
        pose = {'Pelvis.loc': (0, 0, -drop),
                'Pelvis': (math.radians(1.2) * math.sin(TAU * f), 0, math.radians(3.0) * math.cos(TAU * f)),
                'Spine': (math.radians(-1.8) * math.sin(TAU * f), math.radians(-1.5), math.radians(-5.0) * math.cos(TAU * f)),
                'Head': (0, math.radians(1.0), math.radians(2.0) * math.cos(TAU * f))}
        leg(f, pose, 'L')
        leg(f + .5, pose, 'R')
        if swing:
            pose['ArmL'] = (0, swing * math.cos(TAU * f), 0)
            pose['ArmR'] = (0, -swing * math.cos(TAU * f), 0)
        return pose

    def idle(t):
        f = t / IDLE_SECONDS
        pose = {'Spine': (math.radians(.5) * math.sin(TAU * f), math.radians(.4) * math.sin(2 * TAU * f), 0),
                'Head': (0, math.radians(.8) * math.sin(TAU * f), math.radians(5.0) * math.sin(TAU * f))}
        if swing:
            pose['ArmL'] = (0, math.radians(1.0) * math.sin(2 * TAU * f), 0)
            pose['ArmR'] = (0, math.radians(-1.0) * math.sin(2 * TAU * f), 0)
        return pose
    return r.finish({'Walk': {'seconds': T, 'loop': True, 'pose': walk}, 'Idle': {'seconds': IDLE_SECONDS, 'loop': True, 'pose': idle}}, 100.0 * 2 * S / T)


def tracked(part, s):
    deck, sh = s['deck'], s['shoulder']
    bones = [('Root', None, (0, 0, 0), (.2, 0, 0)), ('Body', 'Root') + up(deck)]
    for side, y in (('L', -1), ('R', 1)):
        bones.append(('Arm' + side, 'Body', (0, y * (s['arm_y'] + .05), sh), (0, y * (s['arm_y'] + .05), sh - .4)))
    r = Rig(part, bones)
    label, slots = shells(part)
    for k in range(label.max() + 1):
        mask = label == k
        c = r.v[mask].mean(0)
        if c[2] < deck:
            r.give(mask, 'Root')
        elif abs(c[1]) > s['arm_y'] and c[2] < sh + .12:
            r.give(mask, 'Arm' + ('L' if c[1] < 0 else 'R'))
        else:
            r.give(mask, 'Body')
    T = 1.6

    def roll(t):
        f = t / T
        return {'Body': (math.radians(.5) * math.sin(TAU * f), math.radians(-1.2 + .7 * math.sin(2 * TAU * f)), 0),
                'ArmL': (0, math.radians(5) * math.sin(TAU * f), 0), 'ArmR': (0, math.radians(-5) * math.sin(TAU * f), 0)}

    def idle(t):
        f = t / IDLE_SECONDS
        return {'Body': (0, math.radians(.4) * math.sin(TAU * f), math.radians(2.5) * math.sin(TAU * f)),
                'ArmL': (0, math.radians(1.5) * math.sin(TAU * f), 0), 'ArmR': (0, math.radians(1.5) * math.sin(TAU * f + 1), 0)}
    return r.finish({'Walk': {'seconds': T, 'loop': True, 'pose': roll}, 'Idle': {'seconds': IDLE_SECONDS, 'loop': True, 'pose': idle}}, s['speed'])


def robed(part, s):
    v0 = np.asarray(part.v, np.float64)
    k = v0[:, 2].max() / s['built']                     # the figure was built at about 2.3 m and scaled
    waist, sash, head, shoulder = 1.2 * k, .95 * k, 1.72 * k, 1.5 * k
    bones = [('Root', None, (0, 0, 0), (.2, 0, 0)), ('Body', 'Root') + up(waist), ('Head', 'Body') + up(head),
             ('SkirtL', 'Root', (0, -.08 * k, waist), (0, -.08 * k, .1)), ('SkirtR', 'Root', (0, .08 * k, waist), (0, .08 * k, .1)),
             ('Mantle', 'Body', (-.1 * k, 0, shoulder), (-.2 * k, 0, shoulder - .5 * k))]
    r = Rig(part, bones)
    v = r.v
    label, slots = shells(part)
    z, y = v[:, 2], v[:, 1]
    for n in range(label.max() + 1):
        mask = label == n
        p = v[mask]
        c, low, high = p.mean(0), p[:, 2].min(), p[:, 2].max()
        cloth = slots[mask][0] == 'CN_Cloth'
        if cloth and low < .5 * k and c[2] < .9 * k:
            # The skirt and what hangs on it: fixed at the waist, its two halves swinging in turn below the sash.
            hang = smooth((waist - z) / (waist - sash))
            right = smooth((y + .1 * k) / (.2 * k))
            r.give(mask, 'Body', 1 - hang)
            r.give(mask, 'SkirtL', hang * (1 - right))
            r.give(mask, 'SkirtR', hang * right)
        elif cloth and c[0] < -.06 * k and low < 1.05 * k and high > 1.3 * k:
            sway = .85 * smooth((shoulder - z) / (.55 * k))
            r.give(mask, 'Mantle', sway)
            r.give(mask, 'Body', 1 - sway)
        elif c[2] > head:
            r.give(mask, 'Head')
        else:
            r.give(mask, 'Body')
    T = s['seconds']
    step = math.radians(5.0)

    def walk(t):
        f = t / T
        return {'SkirtL': (0, -step * math.cos(TAU * f), 0), 'SkirtR': (0, step * math.cos(TAU * f), 0),
                'Body': (math.radians(1.3) * math.sin(TAU * f), math.radians(-1.6 + .5 * math.cos(2 * TAU * f)), math.radians(-2.5) * math.cos(TAU * f)),
                'Head': (math.radians(-.8) * math.sin(TAU * f), math.radians(.8), math.radians(1.5) * math.cos(TAU * f)),
                'Mantle': (math.radians(1.5) * math.sin(TAU * f + .6), math.radians(3.0 + 1.5 * math.cos(2 * TAU * f + .8)), 0)}

    def idle(t):
        f = t / IDLE_SECONDS
        return {'Body': (math.radians(.5) * math.sin(TAU * f), math.radians(.5) * math.sin(2 * TAU * f), 0),
                'Head': (0, math.radians(1.0) * math.sin(TAU * f), math.radians(3.0) * math.sin(TAU * f)),
                'Mantle': (0, math.radians(.8) * math.sin(TAU * f + 1), 0),
                'SkirtL': (0, math.radians(.4) * math.sin(TAU * f), 0), 'SkirtR': (0, math.radians(.4) * math.sin(TAU * f + 2), 0)}
    return r.finish({'Walk': {'seconds': T, 'loop': True, 'pose': walk}, 'Idle': {'seconds': IDLE_SECONDS, 'loop': True, 'pose': idle}}, s['speed'])


def rig(name):
    part = build(name)
    return {'biped': biped, 'tracked': tracked, 'robed': robed}[FIGURES[name]['kind']](part, FIGURES[name])


if __name__ == '__main__':
    # python3 Tools/smooth/figure_rigs.py NAME : the silhouettes coloured by each vertex's strongest bone
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for name in sys.argv[1:]:
        part = rig(name)
        v, top = np.asarray(part.v), part.rig['index'][:, 0]
        names = [b[0] for b in part.rig['bones']]
        fig, ax = plt.subplots(1, 2, figsize=(11, 9))
        for a, (i, j) in zip(ax, ((1, 2), (0, 2))):
            for b, bone in enumerate(names):
                m = top == b
                a.scatter(v[m, i], v[m, j], s=.4, label='%s %d' % (bone, m.sum()))
            a.set_aspect('equal'); a.grid(True, lw=.3)
        ax[0].legend(markerscale=12, fontsize=7, loc='upper left')
        ax[0].set_title('%s  %.0f cm/s' % (name, part.speed))
        fig.tight_layout(); fig.savefig(str(ROOT / 'Saved/Smooth/fig' / (name + '_rig.png')), dpi=90)
        print(name, 'bones', len(names), 'speed %.0f' % part.speed, {n: int((top == b).sum()) for b, n in enumerate(names)})
