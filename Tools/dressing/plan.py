"""Works out one level's set dressing (author, 2026-11-22: "Most levels are too barren. Please fill them up with assets
that are fitting for each level.") without the editor.

    python3 Tools/dressing/plan.py L_Halcyon [L_Morrow ...]

Reads the level's recipe (Tools/dressing/recipes.py), its plan module (Content/Python/physis_<level>_plan.py: streets,
places, what is water), its height grid (Art/Meshes/<Level>/height.bin) and the editor survey of what already stands in
it (Saved/Dressing/<Level>/survey.json, from `physis_dressing` survey:<Level>), and the bounds of every mesh
(Saved/Dressing/meshes.json). Writes Art/Meshes/<Level>/dressing.json (what `physis_dressing` apply:<Level> places)
and Saved/Dressing/<Level>/preview.png (from above: streets tan, buildings grey, gameplay keep-outs red, water blue,
the dressing in its layer's colour) with a few close-ups.

Nothing is placed on a street, in water or the void, on steep ground, inside or against what stands there (each kind of
thing has its own margin per layer), or near anything the game uses (Still Points, people and how far they roam,
currents, relics, enemies, triggers, the plan's KEEP_CLEAR circles and PADS). Placement is seeded, so a rerun with the
same inputs gives the same dressing.
"""
import importlib
import json
import math
import pathlib
import random
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Content/Python'))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import recipes  # noqa: E402

CM = 100.0
FOLDERS = {'L_Arche': 'Arche', 'L_Halcyon': 'Halcyon', 'L_Hesper': 'Hesper', 'L_Morrow': 'Morrow', 'L_Asteria': 'Asteria',
           'L_Threshold': 'Threshold', 'L_Ardent': 'Ardent', 'L_Fallow': 'Fallow', 'L_Eschatia': 'Eschatia', 'L_Mneme': 'Mneme'}
# Roaming people, from Tools/blueprint_logic/smooth_logic.py ROAMERS (cm); read from there so the two never disagree.
BUCKET = 16.0
REACH = 18.0          # the largest footprint plus margin a query may ask about


def roamers():
    text = (ROOT / 'Tools/blueprint_logic/smooth_logic.py').read_text()
    start = text.index('ROAMERS = {')
    depth, end = 0, start
    for index in range(text.index('{', start), len(text)):
        depth += {'{': 1, '}': -1}.get(text[index], 0)
        if depth == 0:
            end = index + 1
            break
    import ast
    return ast.literal_eval(text[text.index('{', start):end])


def level_constants(key, name):
    """RULES and OVERRIDES of physis_<key>_level.py, read as literals (the module needs the editor)."""
    import ast
    tree = ast.parse((ROOT / 'Content/Python' / ('physis_%s_level.py' % key)).read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            try:
                return ast.literal_eval(node.value)
            except Exception:
                return {}
    return {}


# ---------------------------------------------------------------- the ground

class Ground:
    def __init__(self, folder):
        art = ROOT / 'Art/Meshes' / folder
        meta = json.loads((art / 'height.json').read_text())
        self.half_x, self.half_y, self.cell = float(meta['half_x']), float(meta['half_y']), float(meta['cell'])
        self.nx, self.ny = int(meta['nx']), int(meta['ny'])
        self.water = meta.get('water')
        self.h = struct.unpack('<%df' % (self.nx * self.ny), (art / 'height.bin').read_bytes()[:self.nx * self.ny * 4])

    def at(self, x, y):
        fx, fy = (x + self.half_x) / self.cell, (y + self.half_y) / self.cell
        i, j = max(0, min(int(math.floor(fx)), self.nx - 2)), max(0, min(int(math.floor(fy)), self.ny - 2))
        u, v = min(max(fx - i, 0.0), 1.0), min(max(fy - j, 0.0), 1.0)
        h, n = self.h, self.ny
        return h[i * n + j] * (1 - u) * (1 - v) + h[(i + 1) * n + j] * u * (1 - v) + h[i * n + j + 1] * (1 - u) * v + h[(i + 1) * n + j + 1] * u * v

    def slope(self, x, y, d=1.5):
        """Steepest slope at (x, y) in degrees, over +-d metres."""
        gx = (self.at(x + d, y) - self.at(x - d, y)) / (2 * d)
        gy = (self.at(x, y + d) - self.at(x, y - d)) / (2 * d)
        return math.degrees(math.atan(math.hypot(gx, gy)))

    def normal_tilt(self, x, y, d=1.0):
        """(pitch, roll) in degrees that lay a mesh along the ground (Unreal: pitch turns x up, roll turns y up)."""
        gx = (self.at(x + d, y) - self.at(x - d, y)) / (2 * d)
        gy = (self.at(x, y + d) - self.at(x, y - d)) / (2 * d)
        return math.degrees(math.atan(gx)), -math.degrees(math.atan(gy))

    def low(self, x, y, r):
        """The lowest ground under a footprint of radius r (centre and eight points round it)."""
        z = self.at(x, y)
        if r > .05:
            for k in range(8):
                a = k * math.pi / 4
                z = min(z, self.at(x + r * math.cos(a), y + r * math.sin(a)))
        return z

    def high(self, x, y, r):
        z = self.at(x, y)
        if r > .05:
            for k in range(8):
                a = k * math.pi / 4
                z = max(z, self.at(x + r * math.cos(a), y + r * math.sin(a)))
        return z


# ---------------------------------------------------------------- shapes that dressing keeps away from

class Shapes:
    """Boxes, circles and street segments in a bucket hash. Each has a kind (building, solid, set, gameplay, keep, pad,
    path, tree, rock, placed ...) and its own pad (metres it always wants clear); a query adds the layer's margin for
    that kind."""

    def __init__(self):
        self.items = []
        self.buckets = {}

    def _add(self, shape, x0, y0, x1, y1):
        index = len(self.items)
        self.items.append(shape)
        for i in range(int(math.floor((x0 - REACH) / BUCKET)), int(math.floor((x1 + REACH) / BUCKET)) + 1):
            for j in range(int(math.floor((y0 - REACH) / BUCKET)), int(math.floor((y1 + REACH) / BUCKET)) + 1):
                self.buckets.setdefault((i, j), []).append(index)
        return index

    def box(self, cx, cy, hx, hy, yaw, kind, pad=0.0, tag=None):
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        ex, ey = abs(c) * hx + abs(s) * hy + pad, abs(s) * hx + abs(c) * hy + pad
        return self._add(('box', cx, cy, hx, hy, c, s, kind, pad, tag), cx - ex, cy - ey, cx + ex, cy + ey)

    def circle(self, cx, cy, r, kind, pad=0.0, tag=None):
        return self._add(('circle', cx, cy, r, kind, pad, tag), cx - r - pad, cy - r - pad, cx + r + pad, cy + r + pad)

    def segment(self, ax, ay, bx, by, half, kind, pad=0.0, tag=None):
        return self._add(('segment', ax, ay, bx, by, half, kind, pad, tag), min(ax, bx) - half - pad, min(ay, by) - half - pad,
                         max(ax, bx) + half + pad, max(ay, by) + half + pad)

    @staticmethod
    def distance(shape, x, y):
        """Metres from (x, y) to the shape's edge (0 inside), its kind, pad and tag."""
        if shape[0] == 'box':
            _, cx, cy, hx, hy, c, s, kind, pad, tag = shape
            dx, dy = x - cx, y - cy
            lx, ly = dx * c + dy * s, -dx * s + dy * c
            qx, qy = max(abs(lx) - hx, 0.0), max(abs(ly) - hy, 0.0)
            return math.hypot(qx, qy), kind, pad, tag
        if shape[0] == 'circle':
            _, cx, cy, r, kind, pad, tag = shape
            return max(math.hypot(x - cx, y - cy) - r, 0.0), kind, pad, tag
        _, ax, ay, bx, by, half, kind, pad, tag = shape
        vx, vy = bx - ax, by - ay
        length = vx * vx + vy * vy
        t = 0.0 if length <= 0 else max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / length))
        return max(math.hypot(x - ax - t * vx, y - ay - t * vy) - half, 0.0), kind, pad, tag

    def clear(self, x, y, r, margins, ignore=None, open_r=None):
        """True when a footprint of radius r at (x, y) keeps every shape's pad plus the layer's margin for its kind
        (margins['*'] for kinds the layer does not name). ignore: a tag whose shapes do not count (the building a yard
        prop stands against)."""
        default = margins.get('*', .5)
        for index in self.buckets.get((int(math.floor(x / BUCKET)), int(math.floor(y / BUCKET))), ()):
            shape = self.items[index]
            d, kind, pad, tag = self.distance(shape, x, y)
            if ignore is not None and tag == ignore:
                continue
            if open_r is not None and kind in ('keep', 'pad') and shape[3] <= open_r:
                continue
            if d < r + pad + margins.get(kind, default):
                return False
        return True

    def nearest(self, x, y, kinds):
        best = None
        for index in self.buckets.get((int(math.floor(x / BUCKET)), int(math.floor(y / BUCKET))), ()):
            shape = self.items[index]
            d, kind, pad, tag = self.distance(shape, x, y)
            if kind in kinds and (best is None or d < best[0]):
                best = (d, shape)
        return best


# ---------------------------------------------------------------- the level

class Level:
    def __init__(self, name):
        self.name = name
        self.folder = FOLDERS[name]
        self.key = self.folder.lower()
        self.recipe = recipes.RECIPES[name]
        self.plan = importlib.import_module('physis_%s_plan' % self.key)
        self.g = Ground(self.folder)
        self.survey = json.loads((ROOT / 'Saved/Dressing' / name / 'survey.json').read_text())
        self.facts = json.loads((ROOT / 'Saved/Dressing/meshes.json').read_text())
        self.facts.update({k: {'min': v[0], 'max': v[1], 'mats': []} for k, v in self.survey['meshes'].items() if k not in self.facts})
        self.by_short = {}
        for path in self.facts:
            self.by_short.setdefault(path.rsplit('/', 1)[-1], []).append(path)
        self.overrides = level_constants(self.key, 'OVERRIDES')
        self.mats_folder = '/Game/%s/Materials' % self.folder
        self.shapes = Shapes()
        self.placed = []          # (layer, mesh path, x, y, z, pitch, yaw, roll, scale, solid, item)
        self.blockers = []        # (x, y, z centre, yaw, size x, y, z) in metres: hidden boxes
        self.buildings = []       # (tag, cx, cy, hx, hy, yaw, mesh short name)
        self.report = {'skipped': {}, 'layers': {}}
        self.water = self.recipe.get('water', self.g.water if isinstance(self.g.water, (int, float)) else None)

    # -------------------------------------------------- meshes

    def path(self, short):
        found = self.by_short.get(short)
        if not found:
            raise KeyError('no mesh ' + short)
        if len(found) > 1:
            found = sorted(found, key=len)
        return found[0]

    def size(self, short):
        f = self.facts[self.path(short)]
        return [(f['max'][i] - f['min'][i]) / CM for i in range(3)], f['min'][2] / CM

    def foliage(self, short):
        f = self.facts[self.path(short)]
        return any(m and (m[1] in ('BLEND_MASKED', 'BLEND_TRANSLUCENT') or m[2]) for m in f.get('mats', []))

    # -------------------------------------------------- what is already there

    def read_survey(self):
        r = self.recipe
        ignore_folders = tuple(r.get('ignore_folders', ())) + (self.folder + 'Dressing',)
        roam = roamers().get(self.name, {})
        building_names = tuple(r.get('buildings', ()))
        trees = tuple(r.get('tree_meshes', ('SM_GV_Pine', 'SM_GV_Birch', 'SM_GV_Oak', 'SM_GV_Beech', 'SM_GV_Snag', 'SM_GV_GiantTree', 'SM_GV_Heartwood')))
        skip_meshes = tuple(r.get('skip_meshes', ())) + ('Terrain_', '_Sky', 'SM_HT_Sea', 'Backdrop', 'SM_GV_Grass')
        counts = {}
        tag = 0
        for a in self.survey['actors']:
            folder, cls, label = a['folder'], a['class'], a['label']
            if folder == self.folder + 'Dressing' or folder.startswith(self.folder + 'Dressing/') or any(folder.startswith(f) for f in ignore_folders):
                continue
            x, y = a['loc'][0] / CM, a['loc'][1] / CM
            aabb = a.get('aabb')
            if cls.startswith('BP_') or cls.endswith('_C') or cls in ('PlayerStart', 'TriggerBox', 'TriggerVolume', 'TriggerSphere', 'BlockingVolume'):
                pad = self.gameplay_pad(cls, a, roam)
                if pad is None:
                    continue
                kind = 'solid' if cls == 'BlockingVolume' else 'gameplay'
                if aabb and max(aabb[3], aabb[4]) / CM < 40.0 and max(aabb[3], aabb[4]) > 1.0:
                    self.shapes.box(aabb[0] / CM, aabb[1] / CM, aabb[3] / CM, aabb[4] / CM, 0.0, kind, pad)
                else:
                    self.shapes.circle(x, y, 1.0, kind, pad)
                counts[kind] = counts.get(kind, 0) + 1
            for part in a.get('parts', ()):
                mesh = part['mesh']
                short = mesh.rsplit('/', 1)[-1]
                if any(s in short for s in skip_meshes):
                    continue
                lo, hi = self.survey['meshes'][mesh]
                solid = part['profile'] != 'NoCollision'
                transforms = part.get('rows') or ([part['world']] if 'world' in part else [])
                for t in transforms:
                    tx, ty, tz, roll, pitch, yaw, sx, sy, sz = t
                    hx, hy = (hi[0] - lo[0]) * abs(sx) / 2 / CM, (hi[1] - lo[1]) * abs(sy) / 2 / CM
                    if max(hx, hy) > 150.0 or (hx < .05 and hy < .05):
                        continue
                    # the box's centre: the bounds' middle carried through the transform
                    mx, my = (hi[0] + lo[0]) / 2 * sx / CM, (hi[1] + lo[1]) / 2 * sy / CM
                    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                    cx, cy = tx / CM + mx * c - my * s, ty / CM + mx * s + my * c
                    bottom = (tz + lo[2] * sz) / CM
                    if bottom - self.g.at(cx, cy) > r.get('overhead', 3.5):
                        continue   # high above the ground (a bridge deck, a jib, a hanging lamp): walk under it
                    if short.startswith(trees):
                        self.shapes.circle(cx, cy, .45 * max(sx, .5), 'tree', 0.0)
                        counts['tree'] = counts.get('tree', 0) + 1
                    elif building_names and short.startswith(building_names):
                        tag += 1
                        self.shapes.box(cx, cy, hx, hy, yaw, 'building', 0.0, tag=('b', tag))
                        self.buildings.append((('b', tag), cx, cy, hx, hy, yaw, short))
                        counts['building'] = counts.get('building', 0) + 1
                    elif not solid and max(hx, hy) < 1.5:
                        continue   # small non-colliding cover
                    else:
                        kind = 'set' if (folder.endswith('Scene') or folder.startswith(self.folder + 'Scene') or label.startswith('Scene ')) else ('solid' if solid else 'soft')
                        if 'Boulder' in short or 'Rock' in short or 'Stone' in short:
                            kind = 'rock'
                        self.shapes.box(cx, cy, hx, hy, yaw, kind, 0.0)
                        counts[kind] = counts.get(kind, 0) + 1
        for name, kind, half, points in self.plan.PATHS:
            for (ax, ay), (bx, by) in zip(points, points[1:]):
                self.shapes.segment(ax, ay, bx, by, half, 'path', 0.0)
        if hasattr(self.plan, 'rail_segments'):
            for seg in self.plan.rail_segments():
                ax, ay, bx, by = seg[:4]
                half = seg[4] if len(seg) > 4 and isinstance(seg[4], (int, float)) else 2.5
                self.shapes.segment(ax, ay, bx, by, half, 'path', 0.0)
        for x, y, radius in self.plan.KEEP_CLEAR:
            self.shapes.circle(x, y, radius, 'keep', 0.0)
        for x, y, radius, _height in self.plan.PADS:
            self.shapes.circle(x, y, radius, 'pad', 0.0)
        keep = r.get('keep', ())
        for x, y, radius in (keep(self.plan) if callable(keep) else keep):
            self.shapes.circle(x, y, radius, 'keep', 0.0)
        for (ax, ay), (bx, by), half in r.get('lanes', ()):
            self.shapes.segment(ax, ay, bx, by, half, 'path', 0.0)
        self.report['survey'] = counts

    def gameplay_pad(self, cls, a, roam):
        """How far dressing stays from a gameplay actor (metres beyond its box); None to ignore it."""
        quiet = self.recipe.get('quiet_classes', ())
        if cls in ('BP_Awakening_C', 'BP_SwimDirector_C', 'BP_CutGrass_C') or 'Director' in cls or cls in quiet:
            return None
        key = (a.get('props') or {}).get('Key')
        if 'NPC' in cls or 'Stilled' in cls:
            return 1.5 + roam.get(key, 0) / CM
        fixed = {'BP_ScanTarget_C': .8, 'BP_LogVoice_C': .5, 'BP_Pickup_C': 1.5, 'BP_DivinityRay_C': 2.0, 'BP_Relic_C': 2.0,
                 'BP_Encounter_C': 1.0, 'BP_Trace_C': 3.0, 'BP_Weave_C': 3.0, 'BP_LinkNode_C': 3.0, 'BP_TutorialTrigger_C': 1.0}
        if cls in fixed:
            return fixed[cls]
        if 'Checkpoint' in cls or 'Still' in cls:
            return 4.5
        if 'Current' in cls or cls == 'PlayerStart':
            return 6.0
        if 'Drone' in cls or 'Enemy' in cls or 'Pack' in cls:
            return 4.0
        if 'Trigger' in cls or 'Volume' in cls:
            return 1.0
        return 2.5

    # -------------------------------------------------- placing

    def allowed(self, x, y, layer):
        r = self.recipe
        if self.plan.rim(x, y) > layer.get('rim', r.get('rim', .9)):
            return 'rim'
        if r.get('exclude') and r['exclude'](self.plan, x, y):
            return 'excluded'
        z = self.g.at(x, y)
        if self.water is not None and z < self.water + layer.get('above_water', .3):
            return 'water'
        if layer.get('below') is not None and z > layer['below']:
            return 'height'
        if layer.get('above') is not None and z < layer['above']:
            return 'height'
        if self.g.slope(x, y) > layer.get('max_slope', 22.0):
            return 'slope'
        where = layer.get('where')
        if where is not None and not where(self.plan, x, y):
            return 'where'
        return None

    def at_door(self, x, y, depth=3.0):
        """In front of a building's door: within depth metres of its +x face and near the face's middle."""
        for tag, cx, cy, hx, hy, yaw, short in self.door_check(x, y):
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            dx, dy = x - cx, y - cy
            lx, ly = dx * c + dy * s, -dx * s + dy * c
            if hx - .5 < lx < hx + depth and abs(ly) < .3 * hy + .8:
                return True
        return False

    def door_check(self, x, y):
        key = (int(math.floor(x / BUCKET)), int(math.floor(y / BUCKET)))
        if not hasattr(self, '_doors'):
            self._doors = {}
            for b in self.buildings:
                for i in range(int(math.floor((b[1] - 20) / BUCKET)), int(math.floor((b[1] + 20) / BUCKET)) + 1):
                    for j in range(int(math.floor((b[2] - 20) / BUCKET)), int(math.floor((b[2] + 20) / BUCKET)) + 1):
                        self._doors.setdefault((i, j), []).append(b)
        return self._doors.get(key, ())

    def pick(self, kit, rnd):
        total = sum(item[1] for item in kit)
        roll, acc = rnd.random() * total, 0.0
        for item in kit:
            acc += item[1]
            if roll < acc:
                return item
        return kit[-1]

    def footprint(self, short, scale, opts):
        if opts.get('loose'):
            return .2
        if 'radius' in opts:
            return opts['radius'] * scale
        (sx, sy, sz), _ = self.size(short)
        return .5 * max(sx, sy) * scale * opts.get('fp', .9)

    def put(self, layer, item, x, y, yaw, rnd, margins, ignore=None, scale=None, z=None, check=True):
        """Places one item at (x, y) if it fits: returns the footprint radius, or None."""
        short, _w, (s0, s1) = item[:3]
        opts = item[3] if len(item) > 3 else {}
        scale = scale if scale is not None else (s0 + (s1 - s0) * rnd.random())
        rad = self.footprint(short, scale, opts)
        if check and not self.shapes.clear(x, y, rad, margins, ignore=ignore, open_r=layer.get('open_under')):
            return None
        (sx, sy, sz), zmin = self.size(short)
        height = sz * scale
        pitch = roll = 0.0
        align = opts.get('align', 0.0)
        if align:
            p, q = self.g.normal_tilt(x, y)
            pitch, roll = p * align, q * align
        pitch += opts.get('pitch', 0.0)
        roll += opts.get('roll', 0.0)
        tilt = opts.get('tilt', 0.0)
        if tilt:
            pitch += rnd.uniform(-tilt, tilt)
            roll += rnd.uniform(-tilt, tilt)
        if z is None:
            ground = self.g.at(x, y) if align else self.g.low(x, y, min(rad, 1.2))
            z = ground - (height * opts['sink_frac'] if 'sink_frac' in opts else opts.get('sink', .03))
        z = z - zmin * scale
        solid = opts.get('solid')
        if solid is None:
            solid = (max(sx, sy) * scale >= .45) and not self.foliage(short)
        self.placed.append((layer['set'], self.path(short), x, y, z, pitch, yaw, roll, scale, solid, opts))
        if opts.get('box'):
            # a long piece keeps its whole footprint clear of what comes later
            self.shapes.box(x, y, .5 * sx * scale, .5 * sy * scale, yaw, opts.get('as', 'placed'), 0.0)
        elif not opts.get('loose'):
            self.shapes.circle(x, y, rad, opts.get('as', 'placed'), 0.0)
        if solid:
            self.blocker(short, x, y, z + zmin * scale, yaw, scale, opts)
        return rad

    def blocker(self, short, x, y, bottom, yaw, scale, opts):
        """A hidden box that gives a solid item its collision (the scans have no collision shapes of their own):
        the mesh's footprint (or a trunk), up to 2.6 m tall, turned with the item."""
        f = self.facts[self.path(short)]
        if 'trunk' in opts:
            bx = by = 2 * opts['trunk'] * scale
            ox = oy = 0.0
            bz = 3.0
        else:
            k = opts.get('block', .85)
            bx, by = (f['max'][0] - f['min'][0]) / CM * scale * k, (f['max'][1] - f['min'][1]) / CM * scale * k
            ox, oy = (f['max'][0] + f['min'][0]) / 2 / CM * scale, (f['max'][1] + f['min'][1]) / 2 / CM * scale
            bz = min((f['max'][2] - f['min'][2]) / CM * scale, opts.get('block_h', 2.6))
        if max(bx, by) < .2:
            return
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.blockers.append((x + ox * c - oy * s, y + ox * s + oy * c, bottom + bz / 2, yaw, max(bx, .15), max(by, .15), max(bz, .3)))

    def margins(self, layer, base):
        out = dict(base)
        out.update(layer.get('margins', {}))
        return out

    # ---- layers

    def layer_yards(self, layer, rnd):
        base = {'building': 1.3, 'solid': 1.0, 'set': 1.5, 'gameplay': 1.0, 'keep': .5, 'pad': .5, 'path': .35, 'placed': .03,
                'tree': .25, 'rock': .15, 'soft': .1, '*': .4}
        margins = self.margins(layer, base)
        made = 0
        names = layer.get('buildings')
        for tag, cx, cy, hx, hy, yaw, short in self.buildings:
            if names and not short.startswith(tuple(names)):
                continue
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            sides = ((1, 0, hy, hx), (-1, 0, hy, hx), (0, 1, hx, hy), (0, -1, hx, hy))   # normal (local), half length along, half depth
            for nx_, ny_, along, depth in sides:
                if rnd.random() > layer.get('chance', .6):
                    continue
                front = nx_ == 1
                for _ in range(rnd.randint(*layer.get('clusters', (1, 2)))):
                    t = rnd.uniform(-.85, .85)
                    if front and abs(t) < layer.get('front_clear', .4):
                        continue
                    gap = rnd.uniform(*layer.get('gap', (.25, .7)))
                    # anchor in the building's frame: on the side, gap out from the wall
                    lx = nx_ * (depth + gap) if nx_ else t * along
                    ly = ny_ * (depth + gap) if ny_ else t * along
                    ax, ay = cx + lx * c - ly * s, cy + lx * s + ly * c
                    if self.allowed(ax, ay, layer):
                        continue
                    wall_yaw = yaw + math.degrees(math.atan2(ny_, nx_))   # facing out from the wall
                    tx, ty = (-s, c) if nx_ else (c, s)                     # along the wall, in the world
                    count = rnd.randint(*layer.get('items', (2, 4)))
                    offset = 0.0
                    kit = layer['kit']
                    theme = self.pick(layer['themes'], rnd)[3]['kit'] if 'themes' in layer else kit
                    for k in range(count):
                        item = self.pick(theme, rnd)
                        opts = item[3] if len(item) > 3 else {}
                        scale = item[2][0] + (item[2][1] - item[2][0]) * rnd.random()
                        rad = self.footprint(item[0], scale, opts)
                        if k:
                            offset += rad * rnd.choice((-1, 1)) * 1.9
                        px, py = ax + tx * offset, ay + ty * offset
                        # push it out so its back is on the wall's gap line
                        nwx, nwy = (nx_ * c - ny_ * s), (nx_ * s + ny_ * c)
                        px, py = px + nwx * rad, py + nwy * rad
                        if self.allowed(px, py, layer) or self.at_door(px, py, 2.0):
                            continue
                        yawv = wall_yaw + (180.0 if opts.get('face_wall') else 0.0) + rnd.uniform(-12, 12)
                        if opts.get('yaw') == 'random':
                            yawv = rnd.uniform(0, 360)
                        if self.put(layer, item, px, py, yawv, rnd, margins, ignore=tag, scale=scale) is not None:
                            made += 1
        return made

    def layer_edges(self, layer, rnd):
        base = {'building': .15, 'solid': .4, 'set': 1.0, 'gameplay': 1.0, 'keep': .5, 'pad': .5, 'path': .15, 'placed': .6,
                'tree': .4, 'rock': .3, 'soft': .2, '*': .5}
        margins = self.margins(layer, base)
        made = 0
        kinds = layer.get('paths')
        names = layer.get('names')
        polylines = []
        for name, kind, half, points in self.plan.PATHS:
            if kinds and kind not in kinds:
                continue
            if names and name not in names:
                continue
            polylines.append((half, points))
        for fn in layer.get('lines', ()):
            polylines += fn(self.plan)
        for half, points in polylines:
            dist = rnd.uniform(0, layer['step'][1])
            side = rnd.choice((-1, 1))
            for (ax, ay), (bx, by) in zip(points, points[1:]):
                length = math.hypot(bx - ax, by - ay)
                if length < .1:
                    continue
                ux, uy = (bx - ax) / length, (by - ay) / length
                heading = math.degrees(math.atan2(uy, ux))
                while dist < length:
                    sides = (side,) if layer.get('one_side') else ((-1, 1) if layer.get('both') else (side,))
                    for sd0 in sides:
                        if rnd.random() > layer.get('chance', 1.0):
                            continue
                        item = self.pick(layer['kit'], rnd)
                        opts = item[3] if len(item) > 3 else {}
                        scale = item[2][0] + (item[2][1] - item[2][0]) * rnd.random()
                        rad = self.footprint(item[0], scale, opts)
                        # 'tries': when the spot is taken, try again a few metres along the street, on either side
                        for attempt in range(layer.get('tries', 1)):
                            sd = sd0 if attempt == 0 else rnd.choice((-1, 1))
                            at = dist if attempt == 0 else min(max(dist + rnd.uniform(-6.0, 6.0), 0.0), length)
                            off = half + rnd.uniform(*layer.get('offset', (.5, 1.5))) + (rad if not layer.get('centre') else 0.0)
                            px, py = ax + ux * at - uy * off * sd, ay + uy * at + ux * off * sd
                            if self.allowed(px, py, layer) or self.at_door(px, py):
                                continue
                            mode = opts.get('yaw', layer.get('yaw', 'face'))
                            yawv = rnd.uniform(0, 360) if mode == 'random' else heading + (90.0 if sd > 0 else -90.0) + (180 if mode == 'face' else 0) + rnd.uniform(-6, 6)
                            if mode == 'along':
                                yawv = heading + rnd.choice((0, 180)) + rnd.uniform(-4, 4)
                            if self.put(layer, item, px, py, yawv, rnd, margins, scale=scale) is not None:
                                made += 1
                                break
                    if not layer.get('one_side'):
                        side = -side
                    dist += rnd.uniform(*layer['step'])
                dist -= length
        return made

    def layer_groves(self, layer, rnd):
        base = {'building': 2.0, 'solid': 1.0, 'set': 3.0, 'gameplay': 3.0, 'keep': 2.0, 'pad': 1.5, 'path': 1.2, 'placed': .4,
                'tree': 1.0, 'rock': .4, 'soft': .4, '*': 1.0}
        margins = self.margins(layer, base)
        made = 0
        spacing = layer['spacing']
        x0, x1 = -self.plan.HALF_X, self.plan.HALF_X
        y0, y1 = -self.plan.HALF_Y, self.plan.HALF_Y
        x = x0
        while x < x1:
            y = y0
            while y < y1:
                cx, cy = x + rnd.uniform(0, spacing), y + rnd.uniform(0, spacing)
                weight = layer.get('weight', lambda p, a, b: 1.0)(self.plan, cx, cy)
                if rnd.random() < layer.get('chance', .5) * weight and not self.allowed(cx, cy, layer):
                    for _ in range(rnd.randint(*layer['count'])):
                        a, d = rnd.uniform(0, 2 * math.pi), abs(rnd.gauss(0, layer.get('spread', 8.0)))
                        px, py = cx + d * math.cos(a), cy + d * math.sin(a)
                        if self.allowed(px, py, layer):
                            continue
                        item = self.pick(layer['kit'], rnd)
                        if self.put(layer, item, px, py, rnd.uniform(0, 360), rnd, margins) is not None:
                            made += 1
                y += spacing
            x += spacing
        return made

    def grid(self, layer, rnd):
        """Jittered grid points over the level, each kept with the layer's chance times its weight."""
        spacing = layer['spacing']
        weight = layer.get('weight', lambda p, a, b: 1.0)
        x = -self.plan.HALF_X
        while x < self.plan.HALF_X:
            y = -self.plan.HALF_Y
            while y < self.plan.HALF_Y:
                cx, cy = x + rnd.uniform(0, spacing), y + rnd.uniform(0, spacing)
                y += spacing
                if rnd.random() < layer.get('chance', .5) * weight(self.plan, cx, cy):
                    yield cx, cy
            x += spacing

    def street_heading(self, x, y):
        """The heading (degrees) of the nearest street."""
        best, heading = 1e9, 0.0
        for ax, ay, bx, by, half, kind in self.plan.path_segments():
            vx, vy = bx - ax, by - ay
            length = vx * vx + vy * vy
            t = 0.0 if length <= 0 else max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / length))
            d = math.hypot(x - ax - t * vx, y - ay - t * vy)
            if d < best:
                best, heading = d, math.degrees(math.atan2(vy, vx))
        return heading

    def layer_runs(self, layer, rnd):
        """Straight runs of one module end to end (fence panels, barriers, a row of columns): count modules, pitch
        metres apart, on a random heading or the nearest street's ('heading': 'street'); a run is placed only where
        every module fits. 'post' stands at each joint and both ends; 'turn' is added to the modules' yaw."""
        base = {'building': .6, 'solid': .5, 'set': 2.0, 'gameplay': 1.5, 'keep': 1.0, 'pad': 1.0, 'path': 1.0, 'placed': .25,
                'tree': .4, 'rock': .2, 'soft': .2, '*': .6}
        margins = self.margins(layer, base)
        made = 0
        item, post, pitch = layer['module'], layer.get('post'), layer['pitch']
        for cx, cy in self.grid(layer, rnd):
            heading = self.street_heading(cx, cy) + rnd.choice((0.0, 90.0)) if layer.get('heading') == 'street' else rnd.uniform(0, 360)
            ux, uy = math.cos(math.radians(heading)), math.sin(math.radians(heading))
            count = rnd.randint(*layer['count'])
            scale = item[2][0] + (item[2][1] - item[2][0]) * rnd.random()
            step = pitch * scale
            spots = [(cx + ux * step * k, cy + uy * step * k) for k in range(count)]
            rad = layer.get('radius', step / 2)
            if any(self.allowed(px, py, layer) or not self.shapes.clear(px, py, rad, margins) for px, py in spots):
                continue
            heights = [self.g.at(px, py) for px, py in spots]
            if max(heights) - min(heights) > layer.get('max_drop', 1.2):
                continue
            kit = layer.get('kit')
            for px, py in spots:
                piece = self.pick(kit, rnd) if kit else item
                self.put(layer, piece, px, py, heading + layer.get('turn', 0.0), rnd, margins, scale=scale, check=False)
            if post:
                for k in range(count + 1):
                    px, py = cx + ux * step * (k - .5), cy + uy * step * (k - .5)
                    self.put(layer, post, px, py, heading, rnd, margins, scale=scale, check=False)
            made += count
        return made

    def layer_courts(self, layer, rnd):
        """Small composed places on level ground: a centre piece with rings of pieces round it (a basin ringed by benches
        and urns). rings: (kit, metres out from the centre piece's edge, (count min, max), 'in' to face the centre)."""
        base = {'building': 1.5, 'solid': .8, 'set': 3.0, 'gameplay': 3.0, 'keep': 1.5, 'pad': 1.0, 'path': 1.2, 'placed': .3,
                'tree': .6, 'rock': .3, 'soft': .3, '*': .8}
        margins = self.margins(layer, base)
        inner = dict(margins, placed=.02)
        made = 0
        centre = layer['centre']
        opts = centre[3] if len(centre) > 3 else {}
        reach = max(ring[1] for ring in layer['rings']) + 1.2
        for cx, cy in self.grid(layer, rnd):
            scale = centre[2][0] + (centre[2][1] - centre[2][0]) * rnd.random()
            rad = self.footprint(centre[0], scale, opts)
            if self.allowed(cx, cy, layer) or not self.shapes.clear(cx, cy, rad + reach, margins):
                continue
            if self.g.slope(cx, cy, rad + reach) > layer.get('flat', 5.0) or self.g.high(cx, cy, rad) - self.g.low(cx, cy, rad) > .6:
                continue
            self.put(layer, centre, cx, cy, rnd.uniform(0, 360), rnd, margins, scale=scale, check=False)
            made += 1
            for kit, out, count, face in layer['rings']:
                n = rnd.randint(*count)
                phase = rnd.uniform(0, 360)
                for k in range(n):
                    a = math.radians(phase + 360.0 * k / n + rnd.uniform(-8, 8))
                    px, py = cx + (rad + out) * math.cos(a), cy + (rad + out) * math.sin(a)
                    if self.allowed(px, py, layer):
                        continue
                    piece = self.pick(kit, rnd)
                    yaw = math.degrees(a) + 180.0 if face == 'in' else rnd.uniform(0, 360)
                    if self.put(layer, piece, px, py, yaw, rnd, inner) is not None:
                        made += 1
        return made

    def layer_scatter(self, layer, rnd):
        """Jittered grid over the level (or the layer's zones), each point kept with the layer's chance times its
        weight and a slow noise, so cover comes in patches."""
        base = {'building': .3, 'solid': .2, 'set': .8, 'gameplay': 1.0, 'keep': .5, 'pad': .3, 'path': .1, 'placed': .05,
                'tree': .1, 'rock': .05, 'soft': .05, '*': .3}
        margins = self.margins(layer, base)
        made = 0
        spacing = layer['spacing']
        zones = layer.get('zones')
        boxes = []
        if zones:
            for zone in (zones(self.plan) if callable(zones) else zones):
                zx, zy, zr = zone[:3]
                boxes.append((zx - zr, zx + zr, zy - zr, zy + zr, zone))
        else:
            boxes.append((-self.plan.HALF_X, self.plan.HALF_X, -self.plan.HALF_Y, self.plan.HALF_Y, None))
        seed = rnd.random() * 1000
        patch = layer.get('patch', 0.0)
        for xa, xb, ya, yb, zone in boxes:
            x = xa
            while x < xb:
                y = ya
                while y < yb:
                    px, py = x + rnd.uniform(0, spacing), y + rnd.uniform(0, spacing)
                    y += spacing
                    if zone is not None and math.hypot(px - zone[0], py - zone[1]) > zone[2]:
                        continue
                    chance = layer.get('chance', 1.0) * layer.get('weight', lambda p, a, b: 1.0)(self.plan, px, py)
                    if zone is not None and len(zone) > 3:
                        chance *= zone[3]
                    if patch:
                        n = noise(px / patch + seed, py / patch - seed)
                        chance *= max(0.0, min(1.0, (n - layer.get('patch_cut', .35)) * 2.2))
                    if rnd.random() >= chance or self.allowed(px, py, layer):
                        continue
                    item = self.pick(layer['kit'], rnd)
                    if self.put(layer, item, px, py, rnd.uniform(0, 360), rnd, margins) is not None:
                        made += 1
                x += spacing
        return made

    def layer_points(self, layer, rnd):
        """Set pieces at given places: rows of (mesh, x, y, yaw, scale[, z]) in metres (z absolute, else on the ground)."""
        base = {'building': .2, 'solid': .2, 'set': .5, 'gameplay': .8, 'keep': 0.0, 'pad': 0.0, 'path': .1, 'placed': .02,
                'tree': .2, 'rock': .1, 'soft': .1, '*': .3}
        margins = self.margins(layer, base)
        made = 0
        rows = layer['rows'](self.plan) if callable(layer['rows']) else layer['rows']
        for row in rows:
            short, x, y, yaw, scale = row[:5]
            z = row[5] if len(row) > 5 else None
            opts = row[6] if len(row) > 6 else {}
            if self.allowed(x, y, dict(layer, max_slope=layer.get('max_slope', 40.0))) and z is None:
                self.report['skipped'][short] = self.report['skipped'].get(short, 0) + 1
                continue
            item = (short, 1, (scale, scale), opts)
            if self.put(layer, item, x, y, yaw, rnd, margins, scale=scale, z=z, check=not layer.get('force')) is None:
                self.report['skipped'][short] = self.report['skipped'].get(short, 0) + 1
            else:
                made += 1
        return made

    def build(self):
        self.read_survey()
        for index, layer in enumerate(self.recipe['layers']):
            rnd = random.Random('%s:%d:%s' % (self.name, index, layer['set']))
            made = getattr(self, 'layer_' + layer['kind'])(layer, rnd)
            self.report['layers']['%d %s %s' % (index, layer['kind'], layer['set'])] = made

    # -------------------------------------------------- output

    def groups(self):
        out = {}
        for set_name, path, x, y, z, pitch, yaw, roll, scale, solid, opts in self.placed:
            short = path.rsplit('/', 1)[-1]
            material = opts.get('material')
            if material is None and short in self.overrides:
                material = self.mats_folder + '/' + self.overrides[short]
            key = (set_name, path, material)
            group = out.get(key)
            if group is None:
                (sx, sy, sz), _ = self.size(short)
                big = max(sx, sy, sz) * scale
                cull = opts.get('cull', 5000 if big < .5 else 12000 if big < 1.5 else 30000 if big < 4.0 else 0)
                group = out[key] = {'set': set_name, 'label': 'Dress %s %s' % (set_name, short[3:]),
                                    'mesh': path, 'solid': False, 'cull': cull, 'shadow': opts.get('shadow', big >= .3),
                                    'rt': opts.get('rt', big >= 1.0), 'material': material, 'rows': []}
            group['rows'].append([round(x * CM, 1), round(y * CM, 1), round(z * CM, 1), round(pitch, 2), round(yaw % 360.0, 2),
                                  round(roll, 2), round(scale, 3), round(scale, 3), round(scale, 3)])
        groups = list(out.values())
        if self.blockers:
            groups.append({'set': 'Blockers', 'label': 'Dress Blockers', 'mesh': '/Engine/BasicShapes/Cube', 'solid': True,
                           'hidden': True, 'cull': 0, 'shadow': False, 'rt': False, 'material': None,
                           'rows': [[round(x * CM, 1), round(y * CM, 1), round(z * CM, 1), 0.0, round(yaw % 360.0, 2), 0.0,
                                     round(bx, 3), round(by, 3), round(bz, 3)] for x, y, z, yaw, bx, by, bz in self.blockers]})
        return groups

    def write(self):
        groups = self.groups()
        data = {'level': self.name, 'groups': groups, 'report': self.report}
        (ROOT / 'Art/Meshes' / self.folder / 'dressing.json').write_text(json.dumps(data))
        return data


# ---------------------------------------------------------------- value noise for patches

def _hash(i, j):
    n = (i * 374761393 + j * 668265263) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return (n & 0xffff) / 65535.0


def noise(x, y):
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b, c, d = _hash(i, j), _hash(i + 1, j), _hash(i, j + 1), _hash(i + 1, j + 1)
    return a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v


# ---------------------------------------------------------------- the picture

COLOURS = [(230, 80, 60), (60, 160, 230), (240, 200, 40), (90, 200, 90), (200, 90, 220), (240, 140, 40), (60, 220, 200),
           (250, 250, 250), (150, 110, 70), (120, 120, 250)]


def preview(level, scale=1.6, crops=()):
    from PIL import Image, ImageDraw
    plan, g = level.plan, level.g
    w, h = int(2 * plan.HALF_Y * scale), int(2 * plan.HALF_X * scale)

    def px(x, y):   # north up: x up, y right
        return (y + plan.HALF_Y) * scale, (plan.HALF_X - x) * scale

    import numpy as np
    heights = np.array(g.h, dtype=np.float32).reshape(g.nx, g.ny)[::-1, :]      # rows from north to south
    xs = np.linspace(g.half_x, -g.half_x, g.nx)[:, None]
    ys = np.linspace(-g.half_y, g.half_y, g.ny)[None, :]
    lo, hi = float(np.percentile(heights, 1)), float(np.percentile(heights, 99))
    shade = np.clip(40 + 150 * (heights - lo) / max(hi - lo, 1e-3), 0, 255)
    rgb = np.stack([shade] * 3, axis=-1)
    rim = np.hypot(xs / plan.RIM[0], ys / plan.RIM[1]) > .93
    rgb[rim] *= .5
    if level.water is not None:
        rgb[heights < level.water + .3] = (30, 50, 90)
    image = Image.fromarray(rgb.astype(np.uint8)).resize((w, h), Image.BILINEAR)
    draw = ImageDraw.Draw(image)
    for shape in level.shapes.items:
        kind = shape[7] if shape[0] == 'box' else shape[4] if shape[0] == 'circle' else shape[6]
        if kind == 'placed':
            continue
        colour = {'path': (170, 140, 100), 'building': (110, 110, 120), 'solid': (90, 90, 100), 'set': (150, 120, 160),
                  'gameplay': (220, 40, 40), 'keep': (200, 60, 60), 'pad': (180, 90, 90), 'tree': (40, 110, 40),
                  'rock': (120, 110, 100), 'soft': (100, 120, 100)}.get(kind, (90, 90, 90))
        if shape[0] == 'box':
            _, cx, cy, hx, hy, c, s, kind, pad, tag = shape
            corners = [(cx + a * hx * c - b * hy * s, cy + a * hx * s + b * hy * c) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
            draw.polygon([px(*p) for p in corners], outline=colour, fill=colour if kind in ('building', 'solid', 'set', 'rock') else None)
        elif shape[0] == 'circle':
            _, cx, cy, r, kind, pad, tag = shape
            a, b = px(cx, cy)
            rr = (r + pad) * scale
            draw.ellipse([a - rr, b - rr, a + rr, b + rr], outline=colour)
        else:
            _, ax, ay, bx, by, half, kind, pad, tag = shape
            draw.line([px(ax, ay), px(bx, by)], fill=colour, width=max(1, int(2 * half * scale)))
    sets = sorted({p[0] for p in level.placed})
    for set_name, path, x, y, z, pitch, yaw, roll, sc, solid, opts in level.placed:
        colour = COLOURS[sets.index(set_name) % len(COLOURS)]
        a, b = px(x, y)
        short = path.rsplit('/', 1)[-1]
        r = max(.6, level.footprint(short, sc, opts) * scale)
        draw.ellipse([a - r, b - r, a + r, b + r], fill=colour)
    for k, name in enumerate(sets):
        draw.rectangle([8, 8 + 18 * k, 22, 22 + 18 * k], fill=COLOURS[k % len(COLOURS)])
        draw.text((28, 9 + 18 * k), name, fill=(255, 255, 255))
    out = ROOT / 'Saved/Dressing' / level.name
    out.mkdir(parents=True, exist_ok=True)
    image.save(out / 'preview.png')
    for k, (x, y, half) in enumerate(crops):
        a, b = px(x + half, y - half)
        c, d = px(x - half, y + half)
        image.crop((int(a), int(b), int(c), int(d))).resize((900, 900), Image.NEAREST).save(out / ('crop%d.png' % k))
    return out / 'preview.png'


def views(level):
    """Camera spots for checking the dressing in the editor (cm, degrees): on each of the first streets, 40 % along it,
    3 m up, looking along it; and an overview from 25 m over the first street's start, looking north and down."""
    out = []
    for name, kind, half, pts in level.plan.PATHS[:5]:
        total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
        d = .4 * total
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            seg = math.hypot(bx - ax, by - ay)
            if d <= seg and seg > 0:
                x, y = ax + (bx - ax) * d / seg, ay + (by - ay) * d / seg
                yaw = math.degrees(math.atan2(by - ay, bx - ax))
                out.append([round(x * CM), round(y * CM), round((level.g.at(x, y) + 3.0) * CM), -6.0, round(yaw, 1)])
                break
            d -= seg
    (x, y) = level.plan.PATHS[0][3][0]
    out.append([round(x * CM), round(y * CM), round((level.g.at(x, y) + 25.0) * CM), -18.0, 0.0])
    return out


def main(names):
    for name in names:
        level = Level(name)
        level.build()
        data = level.write()
        spots = views(level)
        crops = [(x / CM, y / CM, 55.0) for x, y, z, pitch, yaw in spots[:4]]
        picture = preview(level, crops=crops)
        (ROOT / 'Saved/Dressing' / name / 'views.json').write_text(json.dumps(spots))
        total = sum(len(gr['rows']) for gr in data['groups'])
        print(name, 'instances', total, 'groups', len(data['groups']), 'picture', picture)
        print(' survey', level.report['survey'])
        print(' layers', level.report['layers'])
        if level.report['skipped']:
            print(' skipped', level.report['skipped'])


if __name__ == '__main__':
    main(sys.argv[1:])
