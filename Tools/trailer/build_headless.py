"""Run by build.sh in a windowless editor: build_headless.py LEVEL [LEVEL ...] builds each level's trailer sequence
(loading its map first, since the Awakening binds actors in it) and writes Saved/Trailer/v2/build.json."""
import json
import sys
import traceback

import unreal

sys.path.insert(0, '/mnt/Games/Unreal Projects/Physis/Tools/trailer')
import trailer_ue as t
import shots

out = {}
try:
    loaded = None
    for level in sys.argv[1:]:
        m = shots.LEVELS[level]['map']
        data = shots.LEVELS[level]
        needs_level = 'anim' in data['shots'][0] or data.get('bind') or any(shot.get('bind') for shot in data['shots'])
        if needs_level and m != loaded:  # a sequence that binds actors of its level is built with that level open
            # This process is windowless and saves nothing but sequences: a staging actor spawned and removed in the
            # level before leaves it marked changed, and that copy is thrown away.
            policy = [getattr(unreal, n) for n in dir(unreal) if 'UnsavedChangesPolicy' in n]
            subsystem = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
            if policy:
                discard = [getattr(policy[0], v) for v in dir(policy[0]) if v.upper() == 'DISCARD']
                subsystem.load_level(m, unsaved_changes_policy=discard[0])
            else:
                subsystem.load_level(m)
            loaded = m
        out[level] = t.build(level)
    if 'Awakening' in sys.argv[1:]:
        out['face'] = t.face_report()
except Exception:
    out['error'] = traceback.format_exc()
open('/mnt/Games/Unreal Projects/Physis/Saved/Trailer/v2/build.json', 'w').write(json.dumps(out, indent=1, default=str))
