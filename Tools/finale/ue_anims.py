"""Runs physis_finale's animation steps in the editor (through Saved/AuditTools/ue.py py); the step list is read from
Saved/Finale/anims_want.json ({"moves": [names] or null, "walk": bool, "faces": bool}); the report goes to
Saved/Finale/anims.json."""
import importlib
import json
import traceback

import physis_finale

ROOT = '/mnt/Games/Unreal Projects/Physis'
importlib.reload(physis_finale)
R = {}
try:
    want = json.load(open(ROOT + '/Saved/Finale/anims_want.json'))
    if want.get('moves') is not False:
        R['moves'] = physis_finale.moves(want.get('moves'))
    if want.get('walk'):
        R['walk'] = physis_finale.walk()
    if want.get('faces'):
        R['faces'] = physis_finale.faces()
except Exception:
    R['error'] = traceback.format_exc()[-1500:]
open(ROOT + '/Saved/Finale/anims.json', 'w').write(json.dumps(R, indent=1))
