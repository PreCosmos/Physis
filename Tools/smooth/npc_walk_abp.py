#!/usr/bin/env python3
"""npc_walk_abp.py : ABP_NPC_Walk, the animation Blueprint a roaming MetaHuman person's Body takes (2026-11-21).
Walking (bool) blends over 0.45 s between the people's idle and Physis's forward walk slowed to a stroll. The walk
clip carries 285 cm/s of root travel, so at WALK_RATE the feet match BP_NPC's 285 * WALK_RATE cm/s.
Run from the project folder with the editor open and not in Play. Makes the asset once."""
import sys, json, time
sys.path.insert(0, '/mnt/Games/Unreal Projects/Physis/Tools')
from unreal_mcp import UnrealMCP

FOLDER = '/Game/Characters/Physis/Animations/AnimBP'
NAME = 'ABP_NPC_Walk'
A = '%s/%s.%s' % (FOLDER, NAME, NAME)
WALK_RATE = 0.5
BPT = 'BlueprintToolsets.BlueprintToolset'
PY = 'editor_toolset.toolsets.python_scripting.PythonScriptingTools'
c = UnrealMCP(300); c.initialize()


def raw(toolset, tool, args):
    r = c.call('call_tool', {'toolset_name': toolset, 'tool_name': tool, 'arguments': args})
    text = ''.join(p.get('text', '') for p in r.get('content', []))
    if r.get('isError'):
        raise RuntimeError('%s: %s' % (tool, text[:800]))
    try:
        d = json.loads(text)
        return d.get('returnValue', d) if isinstance(d, dict) else d
    except Exception:
        return text


def call(tool, args):
    return raw(BPT, tool, args)


def python(code):
    return raw(PY, 'execute_python', {'script': {'content': code, 'language': 'Python'}})


def create(g, type_id, x, y):
    v = call('CreateNode', {'graph': {'refPath': A + ':' + g}, 'typeId': type_id, 'pos': {'x': x, 'y': y}})
    v = v.get('node', v) if isinstance(v, dict) else v
    return v.get('refPath') if isinstance(v, dict) else v


def pin(node, name, out=False):
    rows = call('GetNodeInfos', {'nodes': [{'refPath': node}]})[0]['outputPins' if out else 'inputPins']
    for p in rows:
        if p['name'] == name:
            return p['pinId']
    raise RuntimeError('%s has no pin %s (has %s)' % (node, name, [p['name'] for p in rows]))


def connect(a, a_pin, b, b_pin):
    call('ConnectPins', {'outputPin': pin(a, a_pin, True), 'inputPin': pin(b, b_pin)})


python('''import unreal
path = %r
if not unreal.EditorAssetLibrary.does_asset_exist(path):
    f = unreal.AnimBlueprintFactory()
    f.set_editor_property('target_skeleton', unreal.load_asset('/Game/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel'))
    unreal.AssetToolsHelpers.get_asset_tools().create_asset(%r, %r, unreal.AnimBlueprint, f)
''' % (FOLDER + '/' + NAME, NAME, FOLDER))
have = {row['name'] for row in call('ListVariables', {'blueprint': {'refPath': A}})}
if 'Walking' in have:
    print('already built')
else:
    call('AddVariable', {'blueprint': {'refPath': A}, 'name': 'Walking', 'typeName': 'bool'})
    call('CompileBlueprint', {'blueprint': {'refPath': A}})
    root = [n['refPath'] for n in call('FindNodes', {'graph': {'refPath': A + ':AnimGraph'}}) if 'Root' in n['refPath']][0]
    walk = create('AnimGraph', "Animation|Sequences|Play'Physis_MF_Unarmed_Walk_Fwd'", -700, 0)
    idle = create('AnimGraph', "Animation|Sequences|Play'Physis_MM_Idle'", -700, 220)
    blend = create('AnimGraph', 'Animation|Blends|BlendPosesbybool', -380, 80)
    flag = create('AnimGraph', 'Variables|Default|GetWalking', -640, 420)
    connect(flag, 'Walking', blend, 'bActiveValue')
    connect(walk, 'Pose', blend, 'BlendPose_0')
    connect(idle, 'Pose', blend, 'BlendPose_1')
    for name in ('BlendTime_0', 'BlendTime_1'):
        call('SetPinValue', {'pin': pin(blend, name), 'value': '0.45'})
    connect(blend, 'Pose', root, 'Result')
    print(python('''import unreal
done = []
for o in unreal.ObjectIterator(unreal.AnimGraphNode_SequencePlayer):
    if %r in o.get_path_name() and 'Walk_Fwd' in o.get_editor_property('node').export_text():
        n = o.get_editor_property('node'); n.set_editor_property('play_rate', %r); o.set_editor_property('node', n); done.append(o.get_name())
ab = unreal.load_asset(%r)
unreal.BlueprintEditorLibrary.compile_blueprint(ab)
unreal.EditorAssetLibrary.save_loaded_asset(ab, False)
print('RESULT', done, ab.get_editor_property('status'))
''' % (NAME + '.' + NAME + ':', WALK_RATE, FOLDER + '/' + NAME)))
