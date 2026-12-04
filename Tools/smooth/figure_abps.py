#!/usr/bin/env python3
"""figure_abps.py [NAME...] : /Game/Figures/ABP_<Name> for each skinned figure (after physis_figure_rigs.import_all).
Each blends A_<Name>_Idle and A_<Name>_Walk by Walking over 0.5 s, as ABP_NPC_Walk does for the MetaHuman people.
Run from the project folder with the editor open and not in Play. A Blueprint that already has Walking is left alone
(delete the asset to rebuild it, for example after a rig's bones changed)."""
import sys, json, time
sys.path.insert(0, '/mnt/Games/Unreal Projects/Physis/Tools')
sys.path.insert(0, '/mnt/Games/Unreal Projects/Physis/Tools/smooth')
from unreal_mcp import UnrealMCP
from figure_rigs import FIGURES

FOLDER = '/Game/Figures'
BPT = 'BlueprintToolsets.BlueprintToolset'
PY = 'editor_toolset.toolsets.python_scripting.PythonScriptingTools'
c = UnrealMCP(300); c.initialize()


def raw(toolset, tool, args):
    for attempt in range(40):
        r = c.call('call_tool', {'toolset_name': toolset, 'tool_name': tool, 'arguments': args})
        text = ''.join(p.get('text', '') for p in r.get('content', []))
        if not (r.get('isError') and 'slow task' in text):
            break
        time.sleep(3)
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


def make(name):
    abp = 'ABP_' + name
    A = '%s/%s.%s' % (FOLDER, abp, abp)

    def create(type_id, x, y):
        v = call('CreateNode', {'graph': {'refPath': A + ':AnimGraph'}, 'typeId': type_id, 'pos': {'x': x, 'y': y}})
        v = v.get('node', v) if isinstance(v, dict) else v
        return v.get('refPath') if isinstance(v, dict) else v

    def pin(node, pin_name, out=False):
        rows = call('GetNodeInfos', {'nodes': [{'refPath': node}]})[0]['outputPins' if out else 'inputPins']
        for p in rows:
            if p['name'] == pin_name:
                return p['pinId']
        raise RuntimeError('%s has no pin %s (has %s)' % (node, pin_name, [p['name'] for p in rows]))

    def connect(a, a_pin, b, b_pin):
        call('ConnectPins', {'outputPin': pin(a, a_pin, True), 'inputPin': pin(b, b_pin)})

    python('''import unreal
path = %r
if not unreal.EditorAssetLibrary.does_asset_exist(path):
    f = unreal.AnimBlueprintFactory()
    f.set_editor_property('target_skeleton', unreal.load_asset(%r).get_editor_property('skeleton'))
    unreal.AssetToolsHelpers.get_asset_tools().create_asset(%r, %r, unreal.AnimBlueprint, f)
''' % (FOLDER + '/' + abp, FOLDER + '/SK_' + name, abp, FOLDER))
    if 'Walking' in {row['name'] for row in call('ListVariables', {'blueprint': {'refPath': A}})}:
        return 'already built'
    call('AddVariable', {'blueprint': {'refPath': A}, 'name': 'Walking', 'typeName': 'bool'})
    call('CompileBlueprint', {'blueprint': {'refPath': A}})
    root = [n['refPath'] for n in call('FindNodes', {'graph': {'refPath': A + ':AnimGraph'}}) if 'Root' in n['refPath']][0]
    walk = create("Animation|Sequences|Play'A_%s_Walk'" % name, -700, 0)
    idle = create("Animation|Sequences|Play'A_%s_Idle'" % name, -700, 220)
    blend = create('Animation|Blends|BlendPosesbybool', -380, 80)
    flag = create('Variables|Default|GetWalking', -640, 420)
    connect(flag, 'Walking', blend, 'bActiveValue')
    connect(walk, 'Pose', blend, 'BlendPose_0')
    connect(idle, 'Pose', blend, 'BlendPose_1')
    for pin_name in ('BlendTime_0', 'BlendTime_1'):
        call('SetPinValue', {'pin': pin(blend, pin_name), 'value': '0.5'})
    connect(blend, 'Pose', root, 'Result')
    python('''import unreal
ab = unreal.load_asset(%r)
unreal.BlueprintEditorLibrary.compile_blueprint(ab)
unreal.EditorAssetLibrary.save_loaded_asset(ab, False)
''' % (FOLDER + '/' + abp))
    return 'built'


for full in sys.argv[1:] or FIGURES:
    print(full[3:], make(full[3:]), flush=True)
