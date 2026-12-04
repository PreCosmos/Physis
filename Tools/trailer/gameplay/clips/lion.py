# The Pyre Lion breathes fire; she steps through it as light and answers with the katana; then its pounce, and the loot.
FRAMES = 720
PRE = 45
S = {}


def setup():
    lion = enemy('Monster Lair 1')
    l = lion.get_actor_location()
    stand(l.x + 800.0, l.y - 120.0, l.z, yaw_to(lion))
    S['gone'] = clear(keep=(lion,))
    ready()
    ready_health()
    put('ForceMove', 6, lion)
    S['fight'] = Fight(lion, off=[(0, 34.0), (200, 24.0), (600, 40.0)], pitch=-8.0, heavy=4)
    S['fight'].camera(0)


def act(f):
    quiet()
    fight = S['fight']
    if fight.frame(f):
        if f % 30 == 0:
            mv, t, lands = fight.clock()
            ev('state', move=mv, t=round(t, 2), dist=round(dist(fight.foe)), health=round(get('Health', fight.foe), 1), hers=round(get('PhysisHealth'), 1))
        S['yaw'] = cam_yaw()
        return
    if 'down' not in S:
        S['down'] = f
        ev('lion down')
    drops = sorted(actors('BP_Pickup_C'), key=dist)          # what it left: she walks over it
    if drops and dist(drops[0]) < 900.0 and f - S['down'] > 25:
        move(yaw_to(drops[0]))
        S['yaw'] = turn(S['yaw'], yaw_to(drops[0]), 0.03)
    cam(S['yaw'], -10.0)
