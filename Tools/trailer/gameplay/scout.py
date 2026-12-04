#!/usr/bin/env python3
"""scout.py : what the level now playing holds, to choose places for clips: classes, Still Points, rays, people,
groups of enemies (three or more within 15 m, with their kinds), monsters and bosses, hazards, and where she stands."""
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODE = r'''
alla = GS.get_all_actors_of_class(W, unreal.Actor)
count = {}
for a in alla:
    k = a.get_class().get_name()
    count[k] = count.get(k, 0) + 1
R['level'] = W.get_name()
R['classes'] = sorted([(k, n) for k, n in count.items() if k.startswith('BP_')], key=lambda r: -r[1])[:40]
R['her'] = v(P)
R['flags'] = flags()[-200:]
for cls, name in (('BP_Checkpoint_C', 'still_points'), ('BP_DivinityRay_C', 'rays'), ('BP_NPC_C', 'people'), ('BP_Hazard_C', 'hazards'),
                  ('BP_SettleBarrier_C', 'barriers'), ('BP_Weave_C', 'weaves'), ('BP_LinkNode_C', 'link_nodes'), ('BP_Encounter_C', 'encounters')):
    rows = sorted([(label(a).replace('Scene ', ''), v(a)) for a in actors(cls)])
    if rows:
        R[name] = rows[:40]
foes = []
for a in actors('BP_TrainingDrone_C'):
    mesh = ''
    for b in a.get_components_by_class(unreal.SkeletalMeshComponent):
        m = b.get_skeletal_mesh_asset()
        if m:
            mesh = m.get_name()
    foes.append((a, mesh))
R['big'] = sorted([(label(a).replace('Scene ', ''), v(a), round(get('Health', a)), get('Rank', a), get('Guard', a), m) for a, m in foes
                   if m.startswith('SK_MN') or get('Rank', a) >= 1 or get('Health', a) >= 40])[:40]
groups, used = [], set()
for i, (a, m) in enumerate(foes):
    if i in used:
        continue
    la = a.get_actor_location()
    near = [j for j, (b, _) in enumerate(foes) if (b.get_actor_location() - la).length() < 1500.0]
    if len(near) >= 3:
        used.update(near)
        xs = [foes[j][0].get_actor_location() for j in near]
        kinds = {}
        for j in near:
            key_ = (foes[j][1] or 'machine') + ' h%d' % round(get('Health', foes[j][0]))
            kinds[key_] = kinds.get(key_, 0) + 1
        groups.append(([round(sum(p.x for p in xs) / len(xs)), round(sum(p.y for p in xs) / len(xs)), round(sum(p.z for p in xs) / len(xs))], len(near), kinds))
R['groups'] = sorted(groups, key=lambda g: -g[1])[:24]
R['enemies'] = len(foes)
'''
out = subprocess.run(['python3', str(ROOT / 'Saved/Grove/pie/pie.py')], input=(HERE / 'pie_lib.py').read_text() + '\n' + CODE, capture_output=True, text=True).stdout
for line in out.split('\n'):
    print(line[:2600])
