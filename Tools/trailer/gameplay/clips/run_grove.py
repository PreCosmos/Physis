# The Wounded Grove: the rise to the Array's gate, the Heartwood over the wall.
FRAMES = 240
PRE = 45
START = (23300.0, -2000.0, 4002.0)
YAW = 0.0
S = {}


def setup():
    stand(START[0], START[1], START[2], YAW)
    S['gone'] = clear(reach=2500.0)
    ready()
    ready_health()
    call('PhysisSprintOn')
    S['run'] = Run(ahead(START, YAW, (800.0, 1600.0, 2400.0, 3200.0, 4200.0)), off=[(0, 10.0), (240, -6.0)], pitch=[(0, -6.0), (240, -10.0)], things={150: 'jump'})


def act(f):
    quiet()
    S['run'].frame(f)
    if f % 40 == 0:
        h = here()
        ev('state', at=[round(h.x), round(h.y), round(h.z)], speed=round(P.get_velocity().length()))
