# She walks up to one of Arche's people and speaks with them: every line in the game is voiced.
FRAMES = 360
PRE = 30
WHO = 'Scene Person Thessin'
S = {}


def setup():
    who = [a for a in actors('BP_NPC_C') if label(a) == WHO][0]
    S['who'] = who
    l = who.get_actor_location()
    f = who.get_actor_forward_vector()
    stand(l.x + f.x * 520.0 + f.y * 140.0, l.y + f.y * 520.0 - f.x * 140.0, l.z + 100.0, yaw_to(who))   # in front of them, a little to one side
    S['gone'] = clear(reach=3000.0)
    ready()
    ready_health()
    cam(yaw_to(who) + 40.0, -3.0)
    S['asked'] = None
    R['npc'] = [v(who), get('Reach', who), get('Shown', who), str(get('Key', who))]


def act(f):
    quiet()
    who = S['who']
    d = dist(who)
    if S['asked'] is None:
        cam(yaw_to(who) + key(f, [(0, 40.0), (90, 34.0)]), -3.0)      # from her side, so both are seen
        if d > 235.0:
            move(yaw_to(who), 0.6)
        elif f > 20:
            call('PhysisInteract')
            S['asked'] = f
    if f % 30 == 0:
        ev('state', dist=round(d), talking=get('Talking'), npc=get('Talking', who), paused=GS.is_game_paused(W))


def after():
    try:
        S['who'].call_method('TalkEnd')
    except Exception:
        pass
    GS.set_game_paused(W, False)
