#!/usr/bin/env python3
"""smooth_abp.py : one animation Blueprint for Physis with blended branches (2026-11-21).

Physis_ABP_Unarmed gains Armed, Sitting, Swimming and SwimBlend. Its Idle and Walk / Run states blend to the pistol
clips by Armed, and the main graph blends to the swim blend space and to the held sit pose, so nothing switches
animation Blueprint or animation mode any more (those switches snapped the pose in one frame).
Runs once: a Blueprint that already has Armed is left alone. Needs the editor (not in Play)."""
import sys, json, time
sys.path.insert(0, '/mnt/Games/Unreal Projects/Physis/Tools')
from unreal_mcp import UnrealMCP

A = '/Game/Characters/Physis/Animations/AnimBP/Physis_ABP_Unarmed.Physis_ABP_Unarmed'
BPT = 'BlueprintToolsets.BlueprintToolset'
c = UnrealMCP(300); c.initialize()


def call(tool, args):
    for attempt in range(40):
        r = c.call('call_tool', {'toolset_name': BPT, 'tool_name': tool, 'arguments': args})
        text = ''.join(p.get('text', '') for p in r.get('content', []))
        if not (r.get('isError') and 'slow task' in text):
            break
        time.sleep(3)
    if r.get('isError'):
        raise RuntimeError('%s %s: %s' % (tool, json.dumps(args)[:300], text[:800]))
    try:
        d = json.loads(text)
        return d.get('returnValue', d) if isinstance(d, dict) else d
    except Exception:
        return text


def graph(path):
    return {'refPath': A + ':' + path}


def create(g, type_id, x, y):
    return call('CreateNode', {'graph': graph(g), 'typeId': type_id, 'pos': {'x': x, 'y': y}})['node']['refPath'] \
        if isinstance(call.__defaults__, type(None)) and False else _create(g, type_id, x, y)


def _create(g, type_id, x, y):
    v = call('CreateNode', {'graph': graph(g), 'typeId': type_id, 'pos': {'x': x, 'y': y}})
    if isinstance(v, dict):
        v = v.get('node', v)
        return v.get('refPath') if isinstance(v, dict) else v
    return v


def info(node):
    return call('GetNodeInfos', {'nodes': [{'refPath': node}]})[0]


def pin(node, name, out=False):
    rows = info(node)['outputPins' if out else 'inputPins']
    for p in rows:
        if p['name'] == name:
            return p
    raise RuntimeError('%s has no %s pin %s (has %s)' % (node, 'output' if out else 'input', name, [p['name'] for p in rows]))


def connect(a, a_pin, b, b_pin):
    call('ConnectPins', {'outputPin': pin(a, a_pin, True)['pinId'], 'inputPin': pin(b, b_pin)['pinId']})


def disconnect(a, a_pin, b, b_pin):
    call('DisconnectPins', {'outputPin': pin(a, a_pin, True)['pinId'], 'inputPin': pin(b, b_pin)['pinId']})


def value(node, name, text):
    call('SetPinValue', {'pin': pin(node, name)['pinId'], 'value': text})


def nodes(g):
    return [n['refPath'] for n in call('FindNodes', {'graph': graph(g)})]


def blend(g, flag, true_node, true_pin, false_node, false_pin, into, into_pin, x, y, t_on, t_off):
    """false_node -> into becomes BlendPosesByBool(flag ? true_node : false_node) -> into."""
    disconnect(false_node, false_pin, into, into_pin)
    b = _create(g, 'Animation|Blends|BlendPosesbybool', x, y)
    get = _create(g, 'Variables|Default|Get' + flag, x - 220, y + 120)
    connect(get, flag, b, 'bActiveValue')
    connect(true_node, true_pin, b, 'BlendPose_0')
    connect(false_node, false_pin, b, 'BlendPose_1')
    value(b, 'BlendTime_0', str(t_on))
    value(b, 'BlendTime_1', str(t_off))
    connect(b, 'Pose', into, into_pin)
    return b


def one(g, part):
    hit = [n for n in nodes(g) if part in n.rsplit('.', 1)[-1]]
    if len(hit) != 1:
        raise RuntimeError('%s: %d nodes match %s' % (g, len(hit), part))
    return hit[0]


def main():
    have = {row['name'] for row in call('ListVariables', {'blueprint': {'refPath': A}})}
    if 'Armed' in have:
        print('already built'); return
    for name, kind in (('Armed', 'bool'), ('Sitting', 'bool'), ('Swimming', 'bool'), ('SwimBlend', 'float')):
        call('AddVariable', {'blueprint': {'refPath': A}, 'name': name, 'typeName': kind})
    call('CompileBlueprint', {'blueprint': {'refPath': A}})

    idle = 'AnimGraph.AnimGraphNode_StateMachine_0.Locomotion.AnimStateNode_1.Idle'
    play, result = one(idle, 'SequencePlayer'), one(idle, 'StateResult')
    gun_idle = _create(idle, "Animation|Sequences|Play'Physis_MF_Pistol_Idle_ADS'", -420, 260)
    blend(idle, 'Armed', gun_idle, 'Pose', play, 'Pose', result, 'Result', -160, 120, 0.3, 0.3)
    print('idle state done', flush=True)

    walk = 'AnimGraph.AnimGraphNode_StateMachine_0.Locomotion.AnimStateNode_2.Walk / Run'
    space, result = one(walk, 'BlendSpacePlayer'), one(walk, 'StateResult')
    gun_space = _create(walk, "Animation|BlendSpaces|BlendspacePlayer'Physis_BS_Pistol'", -420, 320)
    for p in info(space)['inputPins']:
        for src in p['connectedPins']:
            call('ConnectPins', {'outputPin': src, 'inputPin': pin(gun_space, p['name'])['pinId']})
    blend(walk, 'Armed', gun_space, 'Pose', space, 'Pose', result, 'Result', -160, 160, 0.3, 0.3)
    print('walk state done', flush=True)

    top = 'AnimGraph'
    states, slot = A + ':AnimGraph.AnimGraphNode_StateMachine_1', A + ':AnimGraph.AnimGraphNode_Slot_0'
    swim = _create(top, "Animation|BlendSpaces|BlendspacePlayer'BS_Physis_Swim'", -1200, 420)
    amount = _create(top, 'Variables|Default|GetSwimBlend', -1420, 460)
    connect(amount, 'SwimBlend', swim, 'X')
    swum = blend(top, 'Swimming', swim, 'Pose', states, 'Pose', slot, 'Source', -940, 200, 0.35, 0.35)
    sit = _create(top, "Animation|Sequences|Evaluate'A_Physis_GetUp'", -940, 520)
    value(sit, 'ExplicitTime', '14.1')
    blend(top, 'Sitting', sit, 'Pose', swum, 'Pose', slot, 'Source', -760, 200, 0.6, 0.55)
    print('main graph done', flush=True)
    print('compile', call('CompileBlueprint', {'blueprint': {'refPath': A}}))


main()
