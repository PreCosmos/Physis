#!/usr/bin/env python3
"""ft.py EXPR: evaluates EXPR in the running editor with the finale's trailer_ue as t (finale_ue.py) and prints the
result as JSON. e.g. ft.py "t.build('Test')"   ft.py "t.floor([(x, y)])"   ft.py "t.preset(name='MRQ_Finale')" """
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools'))
from unreal_mcp import UnrealMCP  # noqa: E402

res = ROOT / 'Saved/Finale/_result.json'
if res.exists():
    res.unlink()
src = '''
import sys
import json
import traceback
import importlib
sys.path.insert(0, %r)
import finale_ue
importlib.reload(finale_ue)
t = finale_ue.t
try:
    out = {'ok': %s}
except Exception:
    out = {'error': traceback.format_exc()}
open(%r, 'w').write(json.dumps(out, default=str))
''' % (str(ROOT / 'Tools/finale'), sys.argv[1], str(res))
c = UnrealMCP(900)
c.initialize()
r = c.call('call_tool', {'toolset_name': 'editor_toolset.toolsets.python_scripting.PythonScriptingTools', 'tool_name': 'execute_python', 'arguments': {'script': {'content': src, 'language': 'Python'}}})
if r.get('isError'):
    print(''.join(p.get('text', '') for p in r.get('content', []))[:1500])
if res.exists():
    out = json.loads(res.read_text())
    print(out.get('error') or json.dumps(out['ok']))
else:
    print('NO RESULT')
