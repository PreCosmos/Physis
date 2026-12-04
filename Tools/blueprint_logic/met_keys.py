"""BP_NPC.MetKey: a conversation that shares its Key with an earlier level's is still heard and still rewards.

Found in the final sweep, 2026-11-29. BP_NPC remembers that a greeting has been heard as ",met_<Key>," in BP_Physis.Flags
(TalkReward gives it; TalkStart reads it, and then skips the greeting when the row has topics and never calls TalkReward
again). Flags travel with her from level to level, and four keys are used in more than one level:

  KairosDone    the Conclave, Halcyon, the Threshold        AeonDone      Arche, Hesper, the Threshold
  PetraThanks   the Conclave, the Threshold                 LedgerThanks  Halcyon, the Threshold

So whoever heard Kairos close the Conclave never heard him close Halcyon (four pages), and never got that row's
Agility Augmentation, its 60 Divinity or its healing; the same for Aeon at Hesper and at the Threshold, and for Petra's
and Ledger's thanks at the Threshold. The levels' own tests never saw it: each starts from that level's tokens alone.

The fix keeps every Key (voices, roaming and the spoken conversations go by it) and adds MetKey, shown on placed
actors: when it is not empty the token is ",met_<MetKey>,". The later rows get one (LATER below; the scenario scripts
of Halcyon, Hesper and the Threshold set it, and Saved/Sweep/text/patch_level.py set it on the placed actors).

    python3 Tools/blueprint_logic/met_keys.py [--dry]      (the editor on a map with no people; safe to run again)
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import grove_logic as gl  # noqa: E402

LATER = {'halcyon': {'KairosDone': 'KairosDoneHalcyon'}, 'hesper': {'AeonDone': 'AeonDoneHesper'},
         'threshold': {'KairosDone': 'KairosDoneThreshold', 'AeonDone': 'AeonDoneThreshold', 'PetraThanks': 'PetraThanksThreshold',
                       'LedgerThanks': 'LedgerThanksThreshold'}}
OLD = '(`KismetStringLibrary.Concat_StrStr` ",met_" (`KismetStringLibrary.Concat_StrStr` (`self.Key`) ","))'
NEW = ('(`KismetStringLibrary.Concat_StrStr` ",met_" (`KismetStringLibrary.Concat_StrStr` (select `bool` (`KismetStringLibrary.IsEmpty` (`self.MetKey`)) '
       ':`false` (`self.MetKey`) :`true` (`self.Key`)) ","))')


def main():
    gl.var('BP_NPC', 'MetKey', 'string', edit=True)
    for graph in ('TalkStart', 'TalkReward'):
        gl.patch('BP_NPC', graph, [(OLD, NEW)], 'MetKey')
    gl.comp('BP_NPC')
    gl.save('BP_NPC')
    print('FAILED', gl.FAILED) if gl.FAILED else print('done')


if __name__ == '__main__':
    main()
