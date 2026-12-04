# The Sunderer, the boss of Arche's great installation. It hangs out of the katana's reach: its guard is opened with
# Resonance Link, and the gun does the rest, between its volleys and its slams.
FRAMES = 660
PRE = 30
S = {}


def setup():
    boss = enemy('L7 Sunderer')
    l = boss.get_actor_location()
    stand(l.x - 1650.0, l.y + 150.0, l.z - 300.0, 0.0)
    ready()
    ready_health()
    S['fight'] = Fight(boss, off=[(0, 10.0), (200, 22.0), (660, 14.0)], pitch=[(0, 2.0), (200, 4.0)], answer='dodge', lock_at=0.0, step_cast=False)
    S['fight'].camera(0)
    S['linked'] = S['gun'] = None
    S['shots'] = 0
    S['charge'] = None


def act(f):
    quiet()
    fight = S['fight']
    boss = fight.foe
    if not fight.alive():
        if 'down' not in S:
            S['down'] = f
            ev('boss down')
        cam(cam_yaw(), 0.0)
        return
    d = dist(boss)
    now = SL.get_game_time_in_seconds(W)
    mv, t, lands = fight.clock()
    if f % 30 == 0:
        ev('state', move=mv, t=round(t, 2), dist=round(d), health=round(get('Health', boss), 1), hers=round(get('PhysisHealth'), 1),
           ammo=get('GunAmmo'), open=round(get('OpenUntil', boss) - now, 1))
    if f < 45:
        fight.camera(f)
        move(yaw_to(boss), 0.8)                            # she walks in under its first volley
        return
    shut = get('OpenUntil', boss) < now + 0.15
    if shut and S['charge'] is None and (S['linked'] is None or f - S['linked'] > 50):
        l = boss.get_actor_location()
        look(l.x, l.y, l.z)
        call('PhysisLink')                                 # its guard asks for Resonance Link
        S['linked'] = f
        return
    if S['gun'] is None:
        if f - S['linked'] < 14:
            fight.camera(f)
            return
        fight.camera(f)
        call('PhysisSwitchWeapon')
        lock()
        fight.locked = True
        S['gun'] = f
        return
    fight.frame(f, attack=False, approach=False)
    if f - S['gun'] < 30 or GS.get_global_time_dilation(W) < 0.9:
        return
    move(side_of(boss, True, 70.0 if d > 900.0 else 96.0 if d > 700.0 else 125.0), 0.85)     # circles it at range
    if S['charge'] is not None:
        if f - S['charge'] >= 62:
            call('PhysisFireRelease')                      # the charged shot
            S['charge'] = None
            S['shots'] = 0
        return
    if (f - S['gun']) % 20 == 0:
        if S['shots'] >= 4 and get('GunAmmo') >= 6:
            call('PhysisAttack')
            S['charge'] = f
        elif get('GunAmmo') <= 0:
            call('PhysisReload')
        else:
            call('PhysisAttack')
            S['shots'] += 1
