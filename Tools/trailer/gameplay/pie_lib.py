# Helpers a clip may use. This text runs inside the editor's Python, in the running Play session, after pie.py's own
# prelude (W the game world, P Physis, PC her controller, v, flags, give, go, look, actors, label, find, near).
SL = unreal.SystemLibrary
GS = unreal.GameplayStatics
EVENTS = []          # [frame, name, data] rows a clip notes with ev(); the cut reads them from done.json
NOW = {'f': 0}       # the frame act() is being called for


def ev(name, **data):
    EVENTS.append([NOW['f'], name, data])


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def key(f, rows, smooth=True):
    """The value at frame f of [(frame, value), ...]: held before the first and after the last, eased between."""
    if f <= rows[0][0]:
        return rows[0][1]
    for (f0, a), (f1, b) in zip(rows, rows[1:]):
        if f <= f1:
            t = (f - f0) / float(f1 - f0)
            return a + (b - a) * (ease(t) if smooth else t)
    return rows[-1][1]


def cam(yaw, pitch=-10.0):
    """Where the player looks (the game's own camera follows it): what the mouse or the right stick sets."""
    PC.set_control_rotation(unreal.Rotator(0.0, pitch, yaw))


def cam_yaw():
    return PC.get_control_rotation().yaw


def move(yaw, scale=1.0):
    """One frame of the left stick, pushed toward a world yaw."""
    P.add_movement_input(unreal.Vector(math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0.0), scale, False)


def call(name, *args):
    """One of her own functions, as its key or button calls it (PhysisAttack, PhysisDodge, PhysisSettle, ...)."""
    ev(name)
    return P.call_method(name, args=tuple(args)) if args else P.call_method(name)


def get(name, of=None):
    return (of or P).get_editor_property(name)


def put(name, value, of=None):
    (of or P).set_editor_property(name, value)


def here():
    return P.get_actor_location()


def yaw_to(x, y=None):
    """The world yaw from her to a point or an actor."""
    if y is None:
        l = x.get_actor_location() if hasattr(x, 'get_actor_location') else x
        x, y = l.x, l.y
    h = here()
    return math.degrees(math.atan2(y - h.y, x - h.x))


def turn(a, b, t):
    """From yaw a to yaw b by the short way, t in 0..1."""
    d = (b - a + 180.0) % 360.0 - 180.0
    return a + d * t


def dist(a):
    l = a.get_actor_location() if hasattr(a, 'get_actor_location') else a
    return (l - here()).length()


def ground(x, y, z, drop=6000.0, skip=()):
    """The height of the ground under a point (z: where to start looking down from)."""
    hit = SL.line_trace_single(W, unreal.Vector(x, y, z), unreal.Vector(x, y, z - drop), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True,
                               [P] + list(skip), unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[5].z if hit and hit.to_tuple()[0] else None


def stand(x, y, z, yaw=None, up=96.0):
    """Stands her on the ground under (x, y, z), facing yaw; the camera behind her."""
    g = ground(x, y, z + 150.0)
    lag(False)      # or the camera would fly here from where she was (pie_core.py puts the lag back two frames on)
    P.set_actor_location(unreal.Vector(x, y, (g if g is not None else z) + up), False, True)
    P.character_movement.set_editor_property('velocity', unreal.Vector(0, 0, 0))
    if yaw is not None:
        P.set_actor_rotation(unreal.Rotator(0.0, 0.0, yaw), False)
        cam(yaw)


def lag(on):
    """The camera boom's lag: off for a placing, so the picture starts where she stands."""
    for arm in P.get_components_by_class(unreal.SpringArmComponent):
        arm.set_editor_property('enable_camera_lag', on)
        arm.set_editor_property('enable_camera_rotation_lag', False)


def enemy(text, cls='BP_TrainingDrone_C'):
    rows = [a for a in actors(cls) if text in label(a)]
    return sorted(rows, key=dist)[0] if rows else None


def enemies(reach=3000.0, cls='BP_TrainingDrone_C'):
    return sorted([a for a in actors(cls) if dist(a) < reach], key=dist)


def sound(path, volume=1.0):
    GS.play_sound2d(W, unreal.load_asset(path), volume)


def slow(rate):
    GS.set_global_time_dilation(W, rate)


def console(text):
    SL.execute_console_command(W, text)


# ---- what most clips need at their start
def ready(abilities=',settle,,mend,,lightstep,,resonance,,reweave,', divinity=100.0, music=False):
    """Her abilities for this stretch of the game, a full Divinity bar, and the level's music silent (the trailer has its own)."""
    have = flags()
    for token in [t for t in abilities.split(',') if t]:
        if ',%s,' % token not in have:
            give(',%s,' % token)
    put('Divinity', divinity)
    if get('Cinematic'):
        P.call_method('PhysisCinemaEnd')              # a level's opening scene, skipped as its button skips it
    hush()
    if not music:
        quiet()


def hush():
    """Ends a narration that is being spoken and takes its plate off the screen (a level speaks as she arrives)."""
    P.call_method('PhysisVoiceStop')
    try:
        PC.get_hud().set_editor_property('TutorialHideAt', 0.0)
    except Exception:
        pass


def quiet():
    comp = get('MusicComp')
    if comp:
        comp.set_volume_multiplier(0.0)


def clear(keep=(), reach=3000.0):
    """Sends away the enemies near her that a clip is not about (they would join in from off screen)."""
    gone = 0
    for a in actors('BP_TrainingDrone_C'):
        if a not in keep and dist(a) < reach:
            a.destroy_actor()
            gone += 1
    return gone


def lock(on=True):
    """Lock-on, as holding its button does: the game's own camera then keeps the enemy in view."""
    if on:
        P.call_method('PhysisScan')
    else:
        put('LockHeld', False)
        P.call_method('PhysisLockClear')


def strike():
    """The light attack button, pressed: the game ignores it until the chain is open, as it does a player's."""
    P.call_method('PhysisAttack')


def side_of(target, right=True, off=90.0):
    """The world yaw that carries her round a target: toward it, turned off by so many degrees."""
    return yaw_to(target) + (off if right else -off)


def ready_health():
    put('PhysisHealth', max(get('MaxHealth'), 10.0))


# ---- a fight, played with her own buttons
class Fight:
    """One enemy, fought as a player would: close in, strike when in reach, and answer each of its moves by the
    warning it shows (the enemy's own Move and clock are read, which is what the marks on the ground tell a player).

      answer   what she does to a close blow: 'parry' (the block button just before it lands), 'dodge', or 'none'
      off      degrees the camera stands off the line from her to the enemy, so both are seen (a number, or rows for key())
    """

    OPEN = {1: 'PhysisSettle', 2: 'PhysisLink', 3: 'PhysisTraceRead', 4: 'PhysisDissonance'}
    view = None              # the camera's yaw, kept between one enemy and the next
    ease = 1.0               # under 1: the camera comes round to a new enemy instead of jumping to it

    def __init__(self, foe, off=28.0, pitch=-9.0, reach=235.0, answer='parry', lock_at=650.0, step_cast=True, heavy=0, opens=True):
        self.opens, self.opened = opens, -999
        self.foe, self.off, self.pitch, self.reach, self.answer, self.lock_at, self.step_cast = foe, off, pitch, reach, answer, lock_at, step_cast
        self.heavy = heavy       # every so many presses is the heavy attack's button (0: never)
        self.locked = False
        self.acted = None        # the (move, its start) she has already answered
        self.hold = -1           # frames to leave her alone until (a parry's counter plays by itself)
        self.creature = bool(foe) and get('Footing', foe) == 2
        self.last_health = get('Health', foe) if foe else 0

    def alive(self):
        return bool(self.foe) and SL.is_valid(self.foe) and not self.foe.is_actor_being_destroyed() and get('Health', self.foe) > 0

    def clock(self):
        """(move, seconds into it, seconds at which its blow lands) of the enemy's current move."""
        foe = self.foe
        mv = get('Move', foe)
        if mv == 0:
            return 0, 0.0, 0.0
        if self.creature:
            lands = {1: 0.60, 2: 0.85, 3: 0.60, 4: 0.90, 5: 1.55, 6: 1.0}.get(mv, 1.0)
            return mv, get('CrT', foe) / max(get('CrRate', foe), 0.1) if False else get('CrT', foe), lands
        return mv, SL.get_game_time_in_seconds(W) - get('MoveAt', foe), get('MoveLen', foe)

    def camera(self, f):
        off = key(f, self.off) if isinstance(self.off, (list, tuple)) else self.off
        pitch = key(f, self.pitch) if isinstance(self.pitch, (list, tuple)) else self.pitch
        goal = yaw_to(self.foe) + off
        Fight.view = goal if Fight.view is None or self.ease >= 1.0 else turn(Fight.view, goal, self.ease)
        cam(Fight.view, pitch)

    def frame(self, f, attack=True, approach=True):
        if not self.alive():
            if self.locked:
                lock(False)
                self.locked = False
            return False
        foe = self.foe
        d = dist(foe)
        self.camera(f)
        health = get('Health', foe)
        if health < self.last_health - 0.01:
            ev('hit', left=round(health, 1))
        self.last_health = health
        if not self.locked and d < self.lock_at:
            lock()
            self.locked = True
        if GS.get_global_time_dilation(W) < 0.9 or f < self.hold:
            return True                                   # a parry's slow motion and its counter
        mv, t, lands = self.clock()
        mark = (mv, round(get('MoveAt', foe), 2) if not self.creature else get('MoveCount', foe))
        if mv and self.acted != mark:
            if self.creature and mv == 6 and self.step_cast:
                if t >= 0.92:                             # its element: through it and past its shoulder, as light
                    move(side_of(foe, True, 50.0))
                    if t >= 1.0:
                        call('PhysisLightStep')
                        self.acted = mark
                    return True
            elif mv == 5:
                if t >= lands - 0.30:                     # the slam: out from under it
                    move(side_of(foe, f % 2 == 0, 95.0))
                    call('PhysisDodge')
                    self.acted = mark
                    return True
            elif mv in (1, 2) and d < 520.0:
                if self.answer == 'parry' and t >= lands - 0.12:
                    call('PhysisBlock')                   # the block button itself (the pad's one button dodges when the blow is not yet near)
                    self.acted = mark
                    self.hold = f + 20
                    return True
                if self.answer == 'dodge' and t >= lands - 0.28:
                    move(side_of(foe, True, 95.0))
                    call('PhysisDodge')
                    self.acted = mark
                    return True
            elif mv in (3, 4):
                bolts = [b for b in actors('BP_EnemyBolt_C') if dist(b) < 520.0]
                if bolts and self.answer != 'none':
                    call('PhysisParryDodge')
                    self.acted = mark
                    self.hold = f + 12
                    return True
        if self.opens and mv == 0 and d < 1400.0 and f - self.opened > 45:
            guard = get('Guard', foe)                     # an elite's or a boss's guard: the ability its ring asks for opens it
            if guard in self.OPEN and get('OpenUntil', foe) < SL.get_game_time_in_seconds(W) + 0.2:
                l = foe.get_actor_location()
                look(l.x, l.y, l.z)
                call(self.OPEN[guard])
                self.opened = f
                return True
        if approach and d > self.reach:
            move(yaw_to(foe))
        if attack and d < self.reach + 70.0 and f % 5 == 0:
            if self.heavy and (f // 5) % self.heavy == self.heavy - 1:
                P.call_method('PhysisAttackHeavy')
            else:
                strike()
        return True


# ---- going somewhere
class Run:
    """She runs along points on the ground, the camera behind her and coming round after her turns, as a player's
    right stick does. points: (x, y) pairs; off and pitch: numbers or rows for key(); things: {frame: 'jump' |
    'step' (Light Step) | 'sprint' | 'walk' | a function}."""

    def __init__(self, points, off=0.0, pitch=-9.0, lag=0.045, things=None, speed=1.0):
        self.points, self.off, self.pitch, self.lag, self.things, self.speed = list(points), off, pitch, lag, things or {}, speed
        self.i = 0
        self.yaw = None

    def frame(self, f):
        h = here()
        while self.i < len(self.points) - 1 and math.hypot(self.points[self.i][0] - h.x, self.points[self.i][1] - h.y) < 180.0:
            self.i += 1
        x, y = self.points[self.i]
        yaw = math.degrees(math.atan2(y - h.y, x - h.x))
        far = math.hypot(x - h.x, y - h.y)
        if far > 60.0:
            move(yaw, self.speed)
        off = key(f, self.off) if isinstance(self.off, (list, tuple)) else self.off
        pitch = key(f, self.pitch) if isinstance(self.pitch, (list, tuple)) else self.pitch
        self.yaw = yaw + off if self.yaw is None else turn(self.yaw, yaw + off, self.lag)
        cam(self.yaw, pitch)
        thing = self.things.get(f)
        if thing == 'jump':
            ev('jump')
            P.jump()
        elif thing == 'step':
            call('PhysisLightStep')
        elif thing == 'sprint':
            call('PhysisSprintOn')
        elif thing == 'walk':
            call('PhysisSprintOff')
        elif callable(thing):
            thing()
        return far


def ahead(start, yaw, lengths, side=0.0):
    """Points along a heading from a start: for a straight run. lengths: distances in cm; side: cm to the right."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return [(start[0] + c * d - s * side, start[1] + s * d + c * side) for d in lengths]
