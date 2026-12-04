# The Storm Drake calls thunder down on her; she outruns the marks, holds it fast with Resonance Link (its guard
# asks for that), and answers with the gun and a charged shot.
FRAMES = 420
PRE = 3
S = {}


def setup():
    drake = enemy('Monster Lair 2')
    l = drake.get_actor_location()
    stand(l.x + 1150.0, l.y - 250.0, l.z, yaw_to(drake))
    S['gone'] = clear(keep=(drake,))
    ready()
    ready_health()
    put('ForceMove', 6, drake)
    S['fight'] = Fight(drake, off=[(0, 22.0), (240, 32.0), (780, 20.0)], pitch=[(0, -12.0), (240, -9.0)], answer='dodge', lock_at=0.0, step_cast=False)
    S['fight'].camera(0)
    S['cast'] = S['linked'] = S['gun'] = None
    S['shots'] = 0
    S['charge'] = None


def act(f):
    quiet()
    fight = S['fight']
    drake = fight.foe
    if not fight.alive():
        if 'down' not in S:
            S['down'] = f
            ev('drake down')
        cam(cam_yaw(), -10.0)
        return
    mv, t, lands = fight.clock()
    now = SL.get_game_time_in_seconds(W)
    if f % 30 == 0:
        ev('state', move=mv, t=round(t, 2), dist=round(dist(drake)), health=round(get('Health', drake), 1), hers=round(get('PhysisHealth'), 1),
           ammo=get('GunAmmo'), open=round(get('OpenUntil', drake) - now, 1))
    if S['cast'] is None:
        fight.camera(f)
        if mv == 6:
            S['cast'] = f
            ev('cast')
        elif f > 200:
            S['cast'] = -1
        return
    if mv == 6 and t < 2.25:
        fight.camera(f)
        move(side_of(drake, False, 80.0))                 # the thunder: run, and each bolt falls where she was
        return
    if S['linked'] is None:
        l = drake.get_actor_location()
        look(l.x, l.y, l.z)
        call('PhysisLink')                                # held fast, and its guard is open
        S['linked'] = f
        return
    if f - S['linked'] < 16:
        fight.camera(f)
        return
    if S['gun'] is None:
        fight.camera(f)
        call('PhysisSwitchWeapon')                        # the gun, and lock-on: the shots go where the lock is
        lock()
        fight.locked = True
        S['gun'] = f
        return
    fight.frame(f, attack=False, approach=False)
    if f - S['gun'] < 34 or GS.get_global_time_dilation(W) < 0.9:
        return
    d = dist(drake)
    move(side_of(drake, True, 62.0 if d > 620.0 else 100.0), 0.8)      # circles it, closing, as she fires
    if get('Guard', drake) > 0 and get('OpenUntil', drake) < now + 0.2 and f - S['linked'] > 60 and S['charge'] is None:
        l = drake.get_actor_location()
        look(l.x, l.y, l.z)
        call('PhysisLink')
        S['linked'] = f
        return
    if S['charge'] is not None:
        if f - S['charge'] >= 62:
            call('PhysisFireRelease')                     # the charged shot, let go
            S['charge'] = None
            S['shots'] = 0
        return
    if (f - S['gun']) % 20 == 0:
        if S['shots'] >= 4 and get('GunAmmo') >= 6:
            call('PhysisAttack')                          # the trigger held
            S['charge'] = f
        elif get('GunAmmo') <= 0:
            call('PhysisReload')
        else:
            call('PhysisAttack')
            S['shots'] += 1
