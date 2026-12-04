# Reweave: the Span over the Great Chasm remembers its shape, and she crosses it.
FRAMES = 450
PRE = 60
S = {}


def setup():
    span = [a for a in actors('BP_Weave_C') if label(a) == 'Scene The Span'][0]
    S['span'] = span
    l = span.get_actor_location()
    stand(l.x - 2300.0, l.y, l.z + 100.0, 0.0)
    S['gone'] = clear(reach=4000.0)
    ready()
    ready_health()
    cam(0.0, -10.0)
    S['from'] = here()


def act(f):
    quiet()
    span = S['span']
    if f < 70:
        move(0.0, 0.55)                                    # she walks to the edge
        cam(key(f, [(0, 8.0), (70, 0.0)]), key(f, [(0, -6.0), (70, -11.0)]))
    elif f == 70:
        l = span.get_actor_location()
        look(l.x, l.y, l.z + 60.0)
        call('PhysisReweave')
    elif f < 190:
        cam(key(f, [(70, 0.0), (190, -5.0)]), key(f, [(70, -11.0), (140, -6.0), (190, -8.0)]))
    else:
        move(0.0)                                          # and across
        cam(key(f, [(190, -5.0), (330, 5.0), (450, 0.0)]), key(f, [(190, -8.0), (450, -11.0)]))
    if f % 30 == 0:
        h = here()
        ev('state', x=round(h.x), z=round(h.z), aim=str(get('WeaveAim'))[:40], speed=round(P.get_velocity().length()))
