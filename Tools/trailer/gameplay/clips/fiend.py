# The Night Fiend opens a rift along the ground; she steps through it as light, holds it with Resonance Link and strikes.
FRAMES = 420
PRE = 30
S = {}


def setup():
    foe = enemy('Monster Lair 7')
    l = foe.get_actor_location()
    f = foe.get_actor_forward_vector()
    stand(l.x + f.x * 820.0, l.y + f.y * 820.0, l.z, yaw_to(foe))
    S['gone'] = clear(keep=(foe,))
    ready()
    ready_health()
    put('ForceMove', 6, foe)
    S['fight'] = Fight(foe, off=[(0, -26.0), (420, -26.0 * 0.7)], pitch=-8.0, answer='parry', heavy=4)
    S['fight'].camera(0)


def act(f):
    quiet()
    fight = S['fight']
    if fight.frame(f):
        if f % 20 == 0:
            mv, t, lands = fight.clock()
            ev('state', move=mv, t=round(t, 2), dist=round(dist(fight.foe)), health=round(get('Health', fight.foe), 1), hers=round(get('PhysisHealth'), 1))
        S['yaw'] = cam_yaw()
        return
    if 'down' not in S:
        S['down'] = f
        ev('down')
    cam(S.get('yaw', cam_yaw()), -10.0)
