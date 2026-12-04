"""Small logic faults mended in the final sweep (2026-11-29). Run with the editor on a map without gameplay actors:

    python3 Tools/blueprint_logic/sweep_fixes.py [spire] [--dry]

spire   BP_ConclaveDirector.Spine: when the third Spine Pylon is relit the objective becomes physis_conclave_lore.QUEST_SPIRE
        ("The Spine burns again. Enter the Lightform Spire..."). The text was in the lore and nothing ever set it, so the HUD
        kept asking for pylons. Set once (,cn_q_spire,), and not for a save already past the Spire (,lightstep, ,shepherd,).
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'Content/Python'))
import grove_logic as gl  # noqa: E402

P = '/Game/Characters/Physis/Blueprints/BP_Physis'


def spire():
    import physis_conclave_lore as lore
    has = lambda token: '(`KismetStringLibrary.Contains` _flags "%s")' % token
    old = '    (set `self.LitMask` _returnvalue_4)\n    (`self.SpineThirds`))'
    new = ('    (set `self.LitMask` _returnvalue_4)\n    (`self.SpineThirds`)\n'
           '    (if (and (== _returnvalue_4 7) (and (not %s) (and (not %s) (not %s))))\n'
           '      (`%s.PhysisGive` _asbp_physis ",cn_q_spire,")\n'
           '      (`%s.PhysisQuest` _asbp_physis %s)))') % (has(',cn_q_spire,'), has(',lightstep,'), has(',shepherd,'), P, P, gl.lit(gl.wrap(lore.QUEST_SPIRE)))
    gl.patch('BP_ConclaveDirector', 'Spine', [(old, new)], 'cn_q_spire')
    gl.comp('BP_ConclaveDirector')
    gl.save('BP_ConclaveDirector')


PARTS = {'spire': spire}

if __name__ == '__main__':
    for part in gl.ARGS or list(PARTS):
        PARTS[part]()
    print('FAILED', gl.FAILED) if gl.FAILED else print('done')
