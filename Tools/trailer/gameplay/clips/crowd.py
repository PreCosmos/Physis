# The Ward at the foot of Arche's first stair: she runs in, Settle stills them all at once, and the katana goes
# from one to the next.
FRAMES = 660
PRE = 30
S = {}
AT = (6500.0, 0.0, 900.0)


def near_foes(reach=1700.0):
    return [a for a in actors('BP_TrainingDrone_C') if SL.is_valid(a) and get('Health', a) > 0
            and math.hypot(a.get_actor_location().x - AT[0], a.get_actor_location().y - AT[1]) < reach]


def setup():
    stand(AT[0] - 1500.0, AT[1] - 120.0, AT[2], 0.0)
    ready()
    ready_health()
    cam(6.0, -9.0)
    S['settled'] = None
    S['fight'] = None
    S['count'] = len(near_foes())
    Fight.view = 6.0
    R['foes'] = [(label(a), round(get('Health', a)), round(dist(a))) for a in near_foes()]


def act(f):
    quiet()
    foes = sorted(near_foes(), key=dist)
    if f % 30 == 0:
        ev('state', left=len(foes), nearest=round(dist(foes[0])) if foes else -1, hers=round(get('PhysisHealth'), 1), divinity=round(get('Divinity')))
    if not foes:
        cam(cam_yaw(), -9.0)
        return
    if S['settled'] is None:
        move(yaw_to(foes[0]))                               # in at a run
        Fight.view = turn(Fight.view, yaw_to(foes[0]) + 14.0, 0.05)
        cam(Fight.view, -9.0)
        if dist(foes[0]) < 520.0:
            call('PhysisSettle')
            S['settled'] = f
        return
    if f - S['settled'] < 12:
        cam(Fight.view, -9.0)
        return
    fight = S['fight']
    if fight is None or not fight.alive():
        fight = S['fight'] = Fight(foes[0], off=18.0, pitch=-9.0, answer='parry', heavy=3, lock_at=500.0)
        fight.ease = 0.07
        ev('next', foe=label(foes[0]), health=round(get('Health', foes[0])))
    fight.frame(f)
