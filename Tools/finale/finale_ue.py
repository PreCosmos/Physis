"""Editor side of the finale's scenes: Tools/trailer/trailer_ue.py with the finale's own shots (finale_shots.py), its
own folder (/Game/Finale/Seq), sequence names (SEQ_F_<scene>) and frames (Saved/Finale/frames). Use through ft.py."""
import importlib
import sys

ROOT = '/mnt/Games/Unreal Projects/Physis'
for folder in (ROOT + '/Tools/trailer', ROOT + '/Tools/finale'):
    if folder not in sys.path:
        sys.path.insert(0, folder)
import trailer_ue as t  # noqa: E402
import finale_shots  # noqa: E402

importlib.reload(t)
importlib.reload(finale_shots)
t.FOLDER = '/Game/Finale/Seq'
t.FRAMES = ROOT + '/Saved/Finale/frames'
t.PREFIX = 'SEQ_F_'
t.shots_for = lambda level: finale_shots.LEVELS[level]


def ground_at(x, y, lift=0.0):
    """The first ground-like surface under (x, y) in the open level (cm), plus lift."""
    hits = t.floor([(x, y)])[0]
    return (x, y, (hits[-1][0] if hits else 0.0) + lift)


def grounded(level):
    """The scene with every staged position whose height is None set on the ground of the open level (people stand
    on it; their Blueprints' origins are at the feet)."""
    import copy
    data = copy.deepcopy(finale_shots.LEVELS[level])
    for shot in data['shots']:
        for member in shot.get('cast', ()):
            lift = member.get('lift', 0.0)
            at = member.get('at')
            if at is not None and at[2] is None:
                member['at'] = ground_at(at[0], at[1], lift)
            if member.get('path'):
                member['path'] = [(u, ground_at(p[0], p[1], lift) if p[2] is None else p, f) for u, p, f in member['path']]
    return data


t.shots_for = grounded
