# Settle: the thorns that seal an Echo Cache in the Center are violence held in Divinity; she calms it and they go.
FRAMES = 330
PRE = 45
S = {}


def setup():
    stand(-61500.0, 9000.0, 900.0, 0.0)
    S['gone'] = clear(reach=2500.0)
    ready(',settle,,mend,')
    ready_health()
    cam(8.0, -7.0)
    S['thorns'] = [a for a in actors('BP_SettleBarrier_C') if dist(a) < 3000.0]
    R['thorns'] = [(label(a), round(dist(a))) for a in S['thorns']]


def act(f):
    quiet()
    if f < 50:
        move(0.0, 0.6)
        cam(key(f, [(0, 8.0), (50, 2.0)]), -7.0)
    elif f == 50:
        call('PhysisSettle')
    elif f < 170:
        cam(key(f, [(50, 2.0), (170, -4.0)]), key(f, [(50, -7.0), (170, -9.0)]))
    else:
        move(0.0)
        cam(key(f, [(170, -4.0), (330, 4.0)]), -9.0)
    if f % 30 == 0:
        h = here()
        ev('state', x=round(h.x), left=len([a for a in S['thorns'] if SL.is_valid(a) and not a.is_hidden_ed()]) if False else len(actors('BP_SettleBarrier_C')), divinity=round(get('Divinity')))
