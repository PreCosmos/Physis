# The Gale Mantis sweeps; she parries on the instant (Perfect Parry: sparks, the cyclone counter), and finishes it.
FRAMES = 420
PRE = 40
S = {}


def setup():
    foe = enemy('Monster Lair 3')
    l = foe.get_actor_location()
    f = foe.get_actor_forward_vector()
    stand(l.x + f.x * 330.0, l.y + f.y * 330.0, l.z, yaw_to(foe))
    S['gone'] = clear(keep=(foe,))
    ready()
    ready_health()
    put('ForceMove', 2, foe)
    S['fight'] = Fight(foe, off=[(0, -30.0), (200, -22.0), (420, -34.0)], pitch=-8.0, answer='parry', heavy=4)
    S['fight'].camera(0)
    S['forced'] = 2


def act(f):
    quiet()
    fight = S['fight']
    foe = fight.foe
    if fight.frame(f):
        mv, t, lands = fight.clock()
        if mv == 0 and S['forced'] == 2 and fight.acted is not None:
            put('ForceMove', 1, foe)                       # then its lunge, parried too
            S['forced'] = 1
        if f % 20 == 0:
            ev('state', move=mv, t=round(t, 2), dist=round(dist(foe)), health=round(get('Health', foe), 1), hers=round(get('PhysisHealth'), 1))
        S['yaw'] = cam_yaw()
        return
    if 'down' not in S:
        S['down'] = f
        ev('mantis down')
    drops = sorted(actors('BP_Pickup_C'), key=dist)
    if drops and dist(drops[0]) < 900.0 and f - S['down'] > 30:
        move(yaw_to(drops[0]))
        S['yaw'] = turn(S['yaw'], yaw_to(drops[0]), 0.03)
    cam(S['yaw'], -10.0)
