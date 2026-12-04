# Resonance Link: a node across the chasm, and the pull along it.
FRAMES = 420
PRE = 45
S = {}


def setup():
    nodes = {label(a): a for a in actors('BP_LinkNode_C')}
    S['south'], S['north'] = nodes['Scene Chasm South'], nodes['Scene Chasm North']
    s, n = S['south'].get_actor_location(), S['north'].get_actor_location()
    R['nodes'] = [v(S['south']), v(S['north'])]
    stand(s.x - 700.0, s.y + 200.0, s.z - 300.0, yaw_to(S['south']))
    S['gone'] = clear(reach=4000.0)
    ready()
    ready_health()
    look(s.x, s.y, s.z)


def act(f):
    quiet()
    s, n = S['south'].get_actor_location(), S['north'].get_actor_location()
    if f < 40:
        look(s.x, s.y, s.z)
    elif f == 40:
        look(s.x, s.y, s.z)
        call('PhysisLink')
    elif f == 170:
        look(n.x, n.y, n.z)
        call('PhysisLink')
    elif f > 170:
        look(n.x, n.y, n.z)
    if f % 20 == 0:
        h = here()
        ev('state', at=[round(h.x), round(h.y), round(h.z)], pulling=get('LinkPulling'), aim=str(get('LinkAim'))[:40])
