"""Steam achievements in every level (author, 2026-11-29: "add Steam achievements in the game in all levels where it's
appropriate"). The table is Content/Python/physis_achievements.py; this writes the logic that unlocks them.

Before this the first map had two achievements (Meridian Holds, Swift as Light) and a call to the online subsystem
that could never reach Steam: the tick cleared the name before it passed it on, and that route also wants every
achievement listed in an ini. Now:

  PhysisAchieve(Id, Name)      unlocks Id on Steam (UPhysisSteamStatsLibrary.UnlockAchievement, C++: straight through
                               Steamworks) and shows the game's own "Achievement unlocked" line, unless Steam says she
                               had it already. Marks it sent for this level (AchSent).
  PhysisAchieveCheck(Quiet)    reads every row's condition off her Flags, her Logbook and the first map's switches.
                               A row that holds and was not sent is unlocked: with the line, or without it when Quiet.
  PhysisClock                  (her tick) calls the check once a second. The first check of a level, two seconds in, is
                               quiet: it gives Steam what an older save had already earned, and says nothing.
  PhysisHurt                   a parry of her own gives ,ach_parry,
  BP_TrainingDrone.TakeHit     an elite or a boss that falls to a real blow while it carries a guard gives ,ach_guard,
  BP_MnemeDirector.Move        the ending gives ,physis_done, and opens the main menu in the same frame, before her once-a-
                               second check could see it: it runs the check itself there (mneme_logic.py has it too)

Nothing is saved for this: Steam remembers, and a level's first check tells it again (it answers "had it already").
In the editor and in a copy started without Steam the call answers 0 and only the game's own line shows.

    python3 Tools/blueprint_logic/achievements.py [physis] [drone] [ending] [--dry]
(the editor on a map with no enemies; safe to run again. The pause menu's list is side_quests.py's fourth section.)
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'Content/Python'))
import grove_logic as gl  # noqa: E402
import physis_achievements as data  # noqa: E402

CAT = '(`KismetStringLibrary.Concat_StrStr` %s %s)'
NOW = '(`KismetSystemLibrary.GetGameTimeInSeconds`)'

ACHIEVE = '''(fn `PhysisAchieve`
  (params (Id :type String) (Name :type String))
  (set `self.AchSent` %s)
  (bind _steam (`PhysisSteamStatsLibrary.UnlockAchievement` Id))
  (if (!= _steam 2)
    (set `self.AchText` Name)
    (set `self.AchUntil` (+ (`GameplayStatics.GetRealTimeSeconds`) 6.0))
    (`GameplayStatics.PlaySound2D` "/Game/Audio/S_PickupFuse.S_PickupFuse"))
  (`self.PhysisSettingsSave`))
''' % (CAT % ('(`self.AchSent`)', CAT % ('","', CAT % ('Id', '","'))))


def check():
    rows = []
    for api, name, _text, _hidden, cond, _icon in data.ACHIEVEMENTS:
        holds = data.condition(cond, '(`self.Flags`)', '(`self.LogData`)', '(`self.%s`)')
        rows.append('''  (if (and (not (`KismetStringLibrary.Contains` (`self.AchSent`) ",%(api)s,")) %(holds)s)
    (if Quiet
      (set `self.AchSent` %(sent)s)
      (`PhysisSteamStatsLibrary.UnlockAchievement` "%(api)s")
      (else
        (`self.PhysisAchieve` "%(api)s" %(name)s))))''' % {'api': api, 'holds': holds, 'name': gl.lit(name),
                                                          'sent': CAT % ('(`self.AchSent`)', '",%s,"' % api)})
    return '(fn `PhysisAchieveCheck`\n  (params (Quiet :type Boolean))\n' + '\n'.join(rows) + ')\n'


CLOCK_AT = '(fn `PhysisClock`\n  (params (DeltaSeconds :type "Float (double-precision)"))\n'
CLOCK = '''  (if (> %(now)s (`self.AchNextAt`))
    (set `self.AchNextAt` (+ %(now)s 1.0))
    (if (> %(now)s 2.0)
      (`self.PhysisAchieveCheck` (not (`self.AchChecked`)))
      (set `self.AchChecked` true)))
''' % {'now': NOW}
PARRY_AT = '\n      (`GameplayStatics.PlaySound2D` "/Game/Audio/S_Parry.S_Parry")'
PARRY = '''
      (if (not (`KismetStringLibrary.Contains` (`self.Flags`) ",ach_parry,"))
        (`self.PhysisGive` ",ach_parry,"))'''
FALL_AT = '      (if (<= (`self.Health`) 0)\n'
# Amount < 99: a blow of 99 or more is a script's own kill (it passes every guard), so only a blow that landed through
# an opened guard counts.
FALL = gl.expand('''        (if (and (and (> (`self.Rank`) 0) (> (`self.Guard`) 0)) (< Amount 99))
          (bind _achp (cast `@P` (`GameplayStatics.GetPlayerPawn` 0)))
          (if (not (`KismetStringLibrary.Contains` (`@P.Flags` _achp) ",ach_guard,"))
            (`@P.PhysisGive` _achp ",ach_guard,")))
''')


def physis():
    for name, kind in (('AchSent', 'string'), ('AchChecked', 'bool'), ('AchNextAt', 'float')):
        gl.var('BP_Physis', name, kind)
    gl.shell('BP_Physis', 'PhysisAchieveCheck')
    gl.write('BP_Physis', 'PhysisAchieve', ACHIEVE)
    gl.write('BP_Physis', 'PhysisAchieveCheck', check())
    gl.patch('BP_Physis', 'PhysisClock', [(CLOCK_AT, CLOCK_AT + CLOCK)], 'PhysisAchieveCheck')
    gl.patch('BP_Physis', 'PhysisHurt', [(PARRY_AT, PARRY_AT + PARRY)], 'ach_parry')
    gl.comp('BP_Physis')
    gl.save('BP_Physis')


def drone():
    gl.patch('BP_TrainingDrone', 'TakeHit', [(FALL_AT, FALL_AT + FALL)], 'ach_guard')
    # the first form of this patch (2026-11-29, the same afternoon) counted a script's kill too
    gl.patch('BP_TrainingDrone', 'TakeHit', [('        (if (and (> (`self.Rank`) 0) (> (`self.Guard`) 0))\n',
                                              '        (if (and (and (> (`self.Rank`) 0) (> (`self.Guard`) 0)) (< Amount 99))\n')],
             '(> (`self.Guard`) 0)) (< Amount 99))', 'BP_TrainingDrone TakeHit (real blows only)')
    gl.comp('BP_TrainingDrone')
    gl.save('BP_TrainingDrone')


ENDING_AT = '      (`@P.PhysisGive` _asbp_physis ",physis_done,")\n'


def ending():
    gl.patch('BP_MnemeDirector', 'Move', [(ENDING_AT, ENDING_AT + '      (`@P.PhysisAchieveCheck` _asbp_physis false)\n')], 'PhysisAchieveCheck')
    gl.comp('BP_MnemeDirector')
    gl.save('BP_MnemeDirector')


PARTS = {'physis': physis, 'drone': drone, 'ending': ending}

if __name__ == '__main__':
    for part in gl.ARGS or list(PARTS):
        PARTS[part]()
    print('FAILED', gl.FAILED) if gl.FAILED else print('done')
