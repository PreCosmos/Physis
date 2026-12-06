"""Four changes the author asked for on 2026-12-06: "make ALL enemies do 1.5 times more damage and reduce their
chances to drop something by 50% for each item they drop. Also, make sure the current objective shown as the main
quest follows the Green Ray indicators. Finally, add a run mode toggle to Physis that doubles her running speed with
a key of your choosing on keyboard and L3 on controller. Make sure Physis cannot do ANYTHING else while in water
apart from swim and jump."

Run from the project folder with the editor open (Unreal 5.9 Blueprint tools), not in Play:
    python3 Tools/blueprint_logic/harder_run_swim_quest.py [balance] [run] [swim] [quest] [--dry]
On Windows without a system Python, the engine's own runs it:
    "<UE_5.9>/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/blueprint_logic/harder_run_swim_quest.py

balance  Every enemy is a BP_TrainingDrone, and every hit of theirs (a melee, area or creature move through
         DroneHit, a bolt through BP_EnemyBolt) lands in BP_Physis.PhysisHurt, which takes HurtTaken (1.0, times 0.85
         for each defence augmentation) from her health: now 1.5 times that. A burning hit's three ticks (PhysisBurn)
         take 0.75 each instead of 0.5. PhysisHazard (the levels' own vents and plasma, BP_Hazard) is not an enemy and
         is unchanged, as are the other elements (chill, shock, throw, drain, light), which do no damage.
         Drops: each item an enemy would drop now appears half as often, rolled on its own (DroneDropOne, and the
         Battle Station's two pickups in TakeHit). That includes a boss's, and the drops an enemy always gave while she
         was under 25 Divinity or 30% health. A Static lock or prism is a puzzle's object, not an enemy: it still
         always gives its crystal.
run      IA_Run (new), Left Ctrl and the left stick's click (L3): PhysisRunToggle turns RunMode on or off, and
         PhysisLockTick, which sets her speed every frame, gives 1500 instead of 750 while it is on (390 locked on, as
         before). The toggle is kept with the settings, so it is still on after a death, in the next level and in the
         next session; the water does not turn it off (it changes nothing there: swimming has its own speed), but the
         button is one of those the water refuses. On the ground, while no montage plays, her body's animation rate
         follows her speed (to 1.6 at 1500) so the jog's feet keep up. The pause menu's controls list names it.
swim     While she is in the water (Afloat: swimming, or in the air after a water jump, the swim director's modes in
         which the katana and the sidearm are put away) she can move, look, jump, choose on the ability wheel, pause
         and read the map and the Logbook: every other press does nothing but a short note, at most every four seconds
         ("In the water she can only swim and jump"). Entering the water ends a block, a held shot's charge and the
         visor. Releases are never refused, and a scan's pause, a cinematic and a conversation still take their button.
quest    The HUD's main quest (and the pause menu's Main Quest page) shows the line of every lit green ray (a story
         ray: BP_DivinityRay, Kind 3, Open and not Done), in the story's order. BP_Physis.PhysisStory reads them four
         times a second into StoryGoal. The lines are Content/Python/physis_story_rays.py's QUESTS, found by a ray's
         NeedToken and DoneToken, so no level is touched; a ray QUESTS does not know says "Follow the green ray:" and
         its title. Where no story ray is lit (the Battle Station, a finished level's Center) the objective shows as
         it always did. Objective itself is written and saved as before, so what a Still Point, a fight or anything
         else says no longer replaces the main quest on the HUD: while a ray is lit, the objective is drawn under the
         main quest, smaller (StoryNote), unless it is itself a line of the main quest (QUESTS or a lore QUEST_*), and
         no longer once the lit rays have changed since it was said (StoryMuted: the place's hint is spent when the
         story moves on). Rerun this part after any change to STEPS or QUESTS.
"""
import sys

import grove_logic as gl  # noqa: E402  (the 5.9 dialect helpers: var, shell, write, patch, comp, defaults, save)
import physis_story_rays as rays  # noqa: E402  (Content/Python is on the path once grove_logic is read)

P = 'BP_Physis'
D = 'BP_TrainingDrone'
HALF = '(< (`KismetMathLibrary.RandomFloatInRange` 0.0 1.0) 0.5)'


def balance():
    # ---- damage: PhysisHurt's last branch is a hit that was neither parried nor blocked.
    hurt = '(select `bool` (> (`self.HurtTaken`) 0.0) :`false` 1.0 :`true` (`self.HurtTaken`))'
    gl.patch(P, 'PhysisHurt', [('(set `self.PhysisHealth` (- (`self.PhysisHealth`) %s))' % hurt,
                                '(set `self.PhysisHealth` (- (`self.PhysisHealth`) (* 1.5 %s)))' % hurt)],
             '(* 1.5 ', 'BP_Physis PhysisHurt (enemy damage x1.5)')
    gl.patch(P, 'PhysisBurn', [('(set `self.PhysisHealth` (- (`self.PhysisHealth`) 0.5))',
                                '(set `self.PhysisHealth` (- (`self.PhysisHealth`) 0.75))')],
             ' 0.75)', 'BP_Physis PhysisBurn (burn tick x1.5)')
    gl.comp(P)
    # ---- drops: every item rolls its own 50%; a Static lock or prism keeps its crystal.
    spawn = ('(bind _returnvalue (`|SpawnActorFromClass` "@BBP_Pickup.BP_Pickup_C" (`KismetMathLibrary.MakeTransform` '
             '(+ (`self.LootAt`) (`KismetMathLibrary.MakeVector` DX DY)) (`KismetMathLibrary.MakeRotator` 0.0) '
             '(`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" null null))\n'
             '  (`@BBP_Pickup.PickupSetup` _returnvalue Kind)\n'
             '  (`self.SetLifeSpan` _returnvalue 180.0))')
    gl.patch(D, 'DroneDropOne', [(spawn, '(if (or (`self.Static`) %s)\n    %s)' % (HALF, spawn.replace('\n  ', '\n    ')))],
             '(or (`self.Static`) (< (`KismetMathLibrary.RandomFloatInRange` 0.0 1.0) 0.5))', 'BP_TrainingDrone DroneDropOne (each item 50%)')
    at = ('(`|SpawnActorFromClass` "@BBP_Pickup.BP_Pickup_C" (`KismetMathLibrary.MakeTransform` %s '
          '(`KismetMathLibrary.MakeRotator` 0.0) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" null null)')
    first = ('(bind _returnvalue_3 %s)\n            (`@BBP_Pickup.PickupSetup` _returnvalue_3 1)' % (at % '_returnvalue'))
    second = ('(bind _returnvalue_4 %s)\n            (`@BBP_Pickup.PickupSetup` _returnvalue_4 (select `bool` '
              '(> (`KismetMathLibrary.RandomFloatInRange` 0.0 1.0) 0.5) :`false` 2))'
              % (at % '(+ _returnvalue (`KismetMathLibrary.MakeVector` 70.0 40.0))'))
    roll = '(if (or (`self.Static`) %s)\n              %s)'
    gl.patch(D, 'TakeHit', [(first, roll % (HALF, first.replace('\n            ', '\n              '))),
                            (second, roll % (HALF, second.replace('\n            ', '\n              ')))],
             '(or (`self.Static`) (< (`KismetMathLibrary.RandomFloatInRange` 0.0 1.0) 0.5))', 'BP_TrainingDrone TakeHit (station drops 50% each)')
    gl.comp(D)


# ---------------------------------------------------------------- run mode and the water

ACT = '/Game/Input/Actions/'
SAVE = 'BP_PhysisSave'
H = 'BP_PhysisHUD'
# IA_Run is a copy of IA_Sprint (a plain button; the template's IA_Sprint itself stays unmapped, as it was) with two
# keys in IMC_Default. Left Ctrl and the left stick's click were free; a key someone else has taken is reported.
RUN_INPUT = r"""
out = []
SRC, DST, IMC = '/Game/Input/Actions/IA_Sprint', '/Game/Input/Actions/IA_Run', '/Game/Input/IMC_Default'
eal = unreal.EditorAssetLibrary
if not eal.does_asset_exist(DST):
    out.append('made %s' % eal.duplicate_asset(SRC, DST).get_path_name())
ia, imc = unreal.load_asset(DST), unreal.load_asset(IMC)
def rows():
    return [(m.get_editor_property('action').get_name() if m.get_editor_property('action') else None,
             str(m.get_editor_property('key').get_editor_property('key_name')))
            for m in imc.get_editor_property('default_key_mappings').get_editor_property('mappings')]
have, changed = rows(), False
for key_name in ('LeftControl', 'Gamepad_LeftThumbstick'):
    if ('IA_Run', key_name) in have:
        out.append('%s already mapped' % key_name)
    elif [a for a, k in have if k == key_name]:
        out.append('KEY TAKEN %s by %s' % (key_name, [a for a, k in have if k == key_name]))
    else:
        key = unreal.Key()
        key.set_editor_property('key_name', key_name)
        imc.map_key(ia, key)
        out.append('%s mapped' % key_name)
        changed = True
if changed:
    for path in (DST, IMC):
        out.append('saved %s %s' % (path, eal.save_asset(path, False)))
'; '.join(out)
"""


def event(action, pins, tail='', label=None):
    """One input event of BP_Physis's EventGraph: an upsert, so every other event stays as it is."""
    body = '\n'.join('  (:`%s`\n    %s)' % (pin, code.replace('\n', '\n    ')) for pin, code in pins)
    gl.write(P, 'EventGraph', '(event `EnhancedInput|%s%s`\n%s%s)' % (ACT, action, body, '\n  ' + tail if tail else ''),
             label or 'input ' + action)


def dry(call, also=''):
    """`call` unless she is in the water (Afloat); there a short note says why nothing happened. `also` names states
    in which the press must always get through (a scan's pause is ended by the same button)."""
    test = '(not (`self.Afloat`))' if not also else '(or %s (not (`self.Afloat`)))' % also
    return '(if %s\n  %s\n  (else\n    (`self.PhysisWetNote`)))' % (test, call)


def pace():
    """PhysisPaceTick, every frame from PhysisFeelTick: Afloat, what entering the water ends, and the run's cadence."""
    for name, kind in (('Afloat', 'bool'), ('RunMode', 'bool'), ('WetNoteAt', 'float')):
        gl.var(P, name, kind)
    gl.comp(P)
    for name in ('PhysisPaceTick', 'PhysisWetNote'):
        gl.shell(P, name)
    gl.write(P, 'PhysisWetNote', """(fn `PhysisWetNote`
  (if (> (`KismetSystemLibrary.GetGameTimeInSeconds`) (`self.WetNoteAt`))
    (set `self.WetNoteAt` (+ (`KismetSystemLibrary.GetGameTimeInSeconds`) 4.0))
    (`self.PhysisNote` "In the water she can only swim and jump")))""", 'BP_Physis PhysisWetNote')
    # In the water: swimming, or in the air after a water jump (BP_SwimDirector's modes 1 to 3, in which it hides the
    # katana and the sidearm). WaterJumped is cleared on the ground here too, for a level without a swim director.
    # The jog is authored for 600 cm/s and plays at 750 unscaled; in run mode her body's animation rate follows her
    # speed (to 1.6 at 1500 cm/s) so the feet keep up, but only on the ground and while no montage plays, so no
    # attack, dodge or reload is sped up.
    wet = '(or _swims (and _falls (`self.WaterJumped`)))'
    gl.write(P, 'PhysisPaceTick', """(fn `PhysisPaceTick`
  (bind _swims (`NavMovementInterface.IsSwimming` (`self.CharacterMovement`)))
  (bind _falls (`NavMovementInterface.IsFalling` (`self.CharacterMovement`)))
  (bind _anim (`SkeletalMeshComponent.GetAnimInstance` (`self.Body`)))
  (if (and (not _swims) (not _falls))
    (set `self.WaterJumped` false))
  (if (and %s (not (`self.Afloat`)))
    (if (`self.Charging`)
      (set `self.Charging` false)
      (`self.PhysisOrbClear`))
    (set `self.BlockUntil` 0.0)
    (set `self.ParryUntil` 0.0)
    (if (`self.ScanVisorOn`)
      (`self.PhysisVisorToggle`))
    (`self.PhysisScanRelease`))
  (set `self.Afloat` %s)
  (set `SkeletalMeshComponent.GlobalAnimRateScale` (select `bool` (and (and (`self.RunMode`) (and (not _swims) (not _falls))) (not (`AnimInstance.IsAnyMontagePlaying` _anim))) :`false` 1.0 :`true` (`KismetMathLibrary.FClamp` (/ (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)) 750.0) 1.0 1.6)) (`self.Body`)))""" % (wet, wet),
             'BP_Physis PhysisPaceTick')
    gl.patch(P, 'PhysisFeelTick', [('  (`self.PhysisDuck`)\n', '  (`self.PhysisDuck`)\n  (`self.PhysisPaceTick`)\n')],
             'PhysisPaceTick', 'BP_Physis PhysisFeelTick (calls PhysisPaceTick)')


def run():
    ok, value = gl.python(RUN_INPUT)
    print('input IA_Run:', value if ok else 'FAILED', flush=True)
    if not gl.DRY and (not ok or 'TAKEN' in str(value)):
        gl.FAILED.append('input IA_Run')
        return
    # The toggle is kept with the settings (BP_PhysisSave, slot PhysisSettings), so it survives a death, a new level
    # and a new session, as the other toggles do.
    gl.var(SAVE, 'RunMode', 'bool')
    gl.comp(SAVE)
    pace()
    gl.shell(P, 'PhysisRunToggle')
    gl.write(P, 'PhysisRunToggle', """(fn `PhysisRunToggle`
  (if (and (not (`self.PhysisDead`)) (not (`self.Cinematic`)))
    (set `self.RunMode` (not (`self.RunMode`)))
    (`GameplayStatics.PlaySound2D` "/Game/Conclave/Audio/S_TalkOpen.S_TalkOpen" 0.45 (select `bool` (`self.RunMode`) :`false` 1.2 :`true` 1.6))
    (`self.PhysisNote` (select `bool` (`self.RunMode`) :`false` "Run mode off" :`true` "Run mode on"))
    (`self.PhysisSettingsSave`)))""", 'BP_Physis PhysisRunToggle')
    # PhysisLockTick writes her speed every frame: 390 locked on (unchanged), else 750, or 1500 in run mode.
    walk = '(set `CharacterMovementComponent.MaxWalkSpeed` %s (`self.CharacterMovement`))'
    gl.patch(P, 'PhysisLockTick', [(walk % '750.0', walk % '(select `bool` (`self.RunMode`) :`false` 750.0 :`true` 1500.0)')],
             'self.RunMode', 'BP_Physis PhysisLockTick (run mode 1500)')
    save = '(set `@BBP_PhysisSave.%s` (`self.%s`) _asbp_physis_save)'
    load = '(set `self.%s` (`@BBP_PhysisSave.%s` _asbp_physis_save))'
    gl.patch(P, 'PhysisSettingsSave', [(save % ('AutoParry', 'AutoParry'), save % ('AutoParry', 'AutoParry') + '\n  ' + save % ('RunMode', 'RunMode'))],
             'BP_PhysisSave.RunMode', 'BP_Physis PhysisSettingsSave (RunMode)')
    gl.patch(P, 'PhysisSettingsLoad', [(load % ('AutoParry', 'AutoParry'), load % ('AutoParry', 'AutoParry') + '\n        ' + load % ('RunMode', 'RunMode'))],
             'BP_PhysisSave.RunMode', 'BP_Physis PhysisSettingsLoad (RunMode)')
    event('IA_Run', [('Started', dry('(`self.PhysisRunToggle`)'))])
    gl.comp(P)
    # The pause menu's controls list: one more row under "Pause Menu" (46u a row).
    plate = '(`self.DrawTextPlate` "%s" (* _returnvalue_2 960.0) (* _returnvalue_2 %s) (* (* _returnvalue_2 1.05) 0.35))'
    text = ('(`self.DrawText` "%s" (struct :`R` 0.5 :`G` 1.0 :`B` 0.88 :`A` 1.0) (* _returnvalue_2 960.0) (* _returnvalue_2 %s) '
            '"/Game/UI/F_Physis.F_Physis" (* (* _returnvalue_2 1.05) 0.35))')
    last, row = 'Pause Menu: Esc / Menu', 'Run on or off: Left Ctrl / L3'
    gl.patch(H, 'DrawPauseMenu', [(text % (last, '702.0'), text % (last, '702.0') + '\n    ' + plate % (row, '748.0') + '\n    ' + text % (row, '748.0'))],
             row, 'BP_PhysisHUD DrawPauseMenu (controls: run)')
    gl.comp(H)


def swim():
    pace()
    # Every press that makes her do something. Move, look, jump (with the water jump), the ability wheel's choice and
    # the menus (pause, map, Logbook) are not here: they stay as they were. Releases are never refused, so nothing
    # held when she went in stays held.
    paused = '(`self.ScanPaused`)'
    for action, pin, call in (('IA_AbilityUse', 'Started', 'PhysisAbilityUse'), ('IA_SitWith', 'Triggered', 'PhysisSitWith'),
                              ('IA_Dissonance', 'Triggered', 'PhysisDissonance'), ('IA_TraceRead', 'Triggered', 'PhysisTraceRead'),
                              ('IA_Reweave', 'Started', 'PhysisReweave'), ('IA_Link', 'Started', 'PhysisLink'),
                              ('IA_Dodge', 'Started', 'PhysisDodge'), ('IA_ScanVisor', 'Started', 'PhysisVisorToggle'),
                              ('IA_AttackHeavy', 'Started', 'PhysisAttackHeavy'), ('IA_SwitchWeapon', 'Started', 'PhysisSwitchWeapon'),
                              ('IA_Reload', 'Started', 'PhysisReload'), ('IA_ParryDodge', 'Started', 'PhysisParryDodge'),
                              ('IA_Settle', 'Started', 'PhysisSettle'), ('IA_Mend', 'Started', 'PhysisMend'),
                              ('IA_LightStep', 'Started', 'PhysisLightStep'), ('IA_Run', 'Started', 'PhysisRunToggle')):
        event(action, [(pin, dry('(`self.%s`)' % call))])
    event('IA_Attack', [('Started', dry('(`self.PhysisAttack`)')), ('Completed', '(`self.PhysisFireRelease`)')])
    # A scan's result pauses the game, and the same buttons end the pause: those presses always get through.
    event('IA_Scan', [('Started', dry('(`self.PhysisScan`)', paused)), ('Canceled', '(`self.PhysisScanRelease`)'),
                      ('Completed', '(`self.PhysisScanRelease`)')])
    event('IA_Block', [('Started', dry('(`self.PhysisBlock`)', paused)), ('Canceled', '_'), ('Completed', '_')], '(`self.PhysisBlockEnd`)')
    # Interact also skips a cinematic and answers in a conversation.
    event('IA_Interact', [('Started', dry('(`self.PhysisInteract`)', '(or (`self.Cinematic`) (`self.Talking`))'))])
    gl.comp(P)


# ---------------------------------------------------------------- the main quest follows the green rays

RAY = '@BBP_DivinityRay'
ROW, MARK = '#', '[%s]'     # between the table's entries, and round a ray's key in the lists of lit and shown rays


def cat(*parts):
    out = parts[-1]
    for part in reversed(parts[:-1]):
        out = '(`KismetStringLibrary.Concat_StrStr` %s %s)' % (part, out)
    return out


def plain(text):
    return '(`KismetStringLibrary.Replace` %s "~" " ")' % text


def within(text, part):
    """gl.has for a part that is a local name (gl.has would quote it)."""
    return '(`KismetStringLibrary.Contains` %s %s)' % (text, part)


def strings(bp, name):
    """A member array of strings, added only when the Blueprint lacks it."""
    if gl.DRY:
        print('--- var %s.%s string array' % (bp, name))
        return
    if name in gl.variables(bp):
        return
    ok, _ = gl.call(gl.BPT, 'AddVariable', {'blueprint': {'refPath': gl.ref(bp)}, 'name': name, 'typeName': 'string',
                                             'options': {'containerType': 'Array'}})
    if not ok:
        gl.FAILED.append('var %s.%s' % (bp, name))
        gl.BROKEN.add(bp)
    else:
        gl.variables(bp).add(name)


def story():
    """BP_Physis.PhysisStory: StoryGoal (the lit rays' lines) and StoryNote (the objective, when it says something
    else: a Still Point's hint about its place, a fight's count)."""
    rows, known = rays.quest_rows(), rays.quest_known()
    for text in [part for row in rows for part in row] + known:
        if any(mark in text for mark in ROW + '[]"\\'):
            raise ValueError('a quest text holds a character the table needs: %r' % text)
    keys, tokens, texts = (gl.lit(ROW.join(row[index] for row in rows)) for index in range(3))
    for name in ('StoryGoal', 'StoryNote', 'StoryLit', 'StorySeen', 'StoryKnown', 'StoryTold', 'StoryMuted'):
        gl.var(P, name, 'string')
    for name in ('StoryKeys', 'StoryTokens', 'StoryTexts'):
        strings(P, name)
    gl.comp(P)
    gl.shell(P, 'PhysisStory')
    local = '(`local.%s`)'
    lit = ('(and (== (`%s.Kind` %%s) 3) (and (`%s.Open` %%s) (not (`%s.Done` %%s))))' % (RAY, RAY, RAY))
    mark = cat('"["', '(`%s.NeedToken` %%s)' % RAY, '">"', '(`%s.DoneToken` %%s)' % RAY, '"]"')
    add = '(set `local.Out` %s)' % gl.pick(gl.empty(local % 'Out'), '%s', cat(local % 'Out', '"~"', '%s'))
    token = '(`KismetArrayLibrary.Array_Get` (`self.StoryTokens`) _i)'
    block = gl.lit(rays.QUEST_BLOCK)
    # The table is read once into three arrays (a literal on a loop's pin would be parsed again at every step). The
    # lines are worked out again only when the lit rays or her flags have changed. When the lit rays change, the
    # objective that stood at the last look (StoryTold) is muted: one said with the change itself is newer, and shows.
    # A row's blocks (a head and its item) are added one by one, and a block already in is not added again: the head
    # three places share shows once, and so does a line two lit rays have in common.
    gl.write(P, 'PhysisStory', """(fn `PhysisStory`
  (locals (Lit :type String) (Have :type String) (Out :type String) (Blocks :type String))
  (if (== (`KismetArrayLibrary.Array_Length` (`self.StoryKeys`)) 0)
    (set `self.StoryKeys` (`KismetStringLibrary.ParseIntoArray` """ + keys + """ "#" false))
    (set `self.StoryTokens` (`KismetStringLibrary.ParseIntoArray` """ + tokens + """ "#" false))
    (set `self.StoryTexts` (`KismetStringLibrary.ParseIntoArray` """ + texts + """ "#" false))
    (set `self.StoryKnown` """ + gl.lit(ROW + ROW.join(known) + ROW) + """))
  (bind _rays (`GameplayStatics.GetAllActorsOfClass` \"""" + RAY + """.BP_DivinityRay_C"))
  (for _actor _rays
    (bind _ray (cast `""" + RAY + """` _actor))
    (if """ + lit % ('_ray', '_ray', '_ray') + """
      (set `local.Lit` """ + cat(local % 'Lit', mark % ('_ray', '_ray')) + """)))
  (if (or (not """ + gl.same(local % 'Lit', '(`self.StoryLit`)') + """) (not """ + gl.same('(`self.Flags`)', '(`self.StorySeen`)') + """))
    (if (and (not """ + gl.empty('(`self.StoryLit`)') + """) (not """ + gl.same(local % 'Lit', '(`self.StoryLit`)') + """))
      (set `self.StoryMuted` (`self.StoryTold`)))
    (set `self.StoryLit` (`local.Lit`))
    (set `self.StorySeen` (`self.Flags`))
    (for (_key _i) (`self.StoryKeys`)
      (bind _mark """ + cat('"["', '_key', '"]"') + """)
      (if (and """ + within(local % 'Lit', '_mark') + """ (and (not """ + within(local % 'Have', '_mark') + """) (or """ + gl.empty(token) + ' ' + within('(`self.Flags`)', token) + """)))
        (set `local.Have` """ + cat(local % 'Have', '_mark') + """)
        (for _part (`KismetStringLibrary.ParseIntoArray` (`KismetArrayLibrary.Array_Get` (`self.StoryTexts`) _i) """ + block + """ false)
          (if (not """ + gl.has(cat(local % 'Blocks', block), cat(block, '_part', block)) + """)
            (set `local.Blocks` """ + cat(local % 'Blocks', block, '_part', block) + """)
            """ + add % ('_part', '_part') + """))))
    (for _actor_2 _rays
      (bind _ray_2 (cast `""" + RAY + """` _actor_2))
      (if (and """ + lit % ('_ray_2', '_ray_2', '_ray_2') + """ (not """ + gl.has(local % 'Have', mark % ('_ray_2', '_ray_2')) + """))
        (set `local.Have` """ + cat(local % 'Have', mark % ('_ray_2', '_ray_2')) + """)
        """ + add % ((cat('"Follow the green ray: "', '(`%s.Title` _ray_2)' % RAY),) * 2) + """))
    (set `self.StoryGoal` (`local.Out`)))
  (set `self.StoryTold` (`self.Objective`))
  (set `self.StoryNote` """ + gl.pick('(or (or %s %s) (or %s %s))' % (gl.empty('(`self.StoryGoal`)'),
                                                                    gl.same('(`self.Objective`)', '(`self.StoryMuted`)'),
                                                                    gl.has('(`self.StoryKnown`)', cat('"#"', plain('(`self.Objective`)'), '"#"')),
                                                                    gl.has(plain('(`self.StoryGoal`)'), plain('(`self.Objective`)'))),
                                        '""', '(`self.Objective`)') + """))""", 'BP_Physis PhysisStory (%d lines of %d steps)' % (len(rows), len({row[0] for row in rows})))


def quest():
    story()
    # The timer starts with her (BeginPlay held one call, PhysisEquip; anything else there is left to its author).
    begin = '(event `self.ReceiveBeginPlay`\n  (`self.PhysisEquip`)'
    code = '' if gl.DRY else (gl.read(P, 'EventGraph') or '')
    if 'PhysisStory' in code:
        print('BP_Physis BeginPlay already has it', flush=True)
    elif gl.DRY or begin + ')' in code:
        gl.write(P, 'EventGraph', begin + '\n  (`KismetSystemLibrary.K2_SetTimer` self "PhysisStory" 0.25 true))', 'BP_Physis BeginPlay (PhysisStory, 4 a second)')
    else:
        print('BP_Physis BeginPlay FAILED: it is not the one call this part knows', flush=True)
        gl.FAILED.append('BP_Physis BeginPlay')
    gl.comp(P)
    # The HUD: the lit rays' lines when there are any, else the objective; under them the objective, when it says
    # something else.
    gl.var(H, 'GoalLines', 'int')
    gl.comp(H)
    u = '_returnvalue'
    under = '(+ (* %s %%s) (* %s (* 30.0 (`KismetMathLibrary.Conv_IntToDouble` (`self.GoalLines`)))))' % (u, u)
    none = '(`KismetStringLibrary.EqualEqual_StrStr` Note)'
    params = '(Goal :type String) (BossHealth :type "Float (double-precision)")'
    measure = '(`self.MeasureLine` _array_element (* %s 1.3)))' % u
    tall = '(+ (* %s 84.0) (* %s (* 30.0 (`KismetMathLibrary.Conv_IntToDouble` (`self.LineCount`)))))' % (u, u)
    lines = '(`self.DrawLines` Goal (* %s 46.0) (* %s 318.0) (* %s 1.3) (* %s 30.0) 1.0 0.93 0.8)' % (u, u, u, u)
    gl.patch(H, 'DrawObjective', [
        (params, params + ' (Note :type String)'),
        (measure, measure + '\n    (set `self.GoalLines` (`self.LineCount`))\n    (if (not ' + none + ')\n      (for _note_line '
         '(`KismetStringLibrary.ParseIntoArray` Note "~" false)\n        (`self.MeasureLine` _note_line (* %s 1.1))))' % u),
        (tall, '(+ %s %s)' % (tall, gl.pick(none, '0.0', '(* %s 12.0)' % u))),
        (lines, lines + '\n    (if (not ' + none + ')\n      (`self.DrawRect` (struct :`R` 1.0 :`G` 0.8 :`B` 0.45 :`A` 0.3) (* %s 46.0) ' % u
         + under % '322.0' + ' (- _returnvalue_5 (* %s 50.0)) (* %s 1.0))\n      (`self.DrawLines` Note (* %s 46.0) ' % (u, u, u) + under % '330.0'
         + ' (* %s 1.1) (* %s 30.0) 0.72 0.9 0.86))' % (u, u))], 'self.GoalLines', 'BP_PhysisHUD DrawObjective (the note under the main quest)')
    goal = gl.pick(gl.empty('(`@P.StoryGoal` _asbp_physis)'), '(`@P.Objective` _asbp_physis)', '(`@P.StoryGoal` _asbp_physis)')
    size = '(`KismetMathLibrary.Conv_IntToDouble` SizeX) (`KismetMathLibrary.Conv_IntToDouble` SizeY)'
    gl.patch(H, 'EventGraph', [('(`self.DrawObjective` %s (`@P.Objective` _asbp_physis) (`@P.BossShown` _asbp_physis))' % size,
                                '(`self.DrawObjective` %s %s (`@P.BossShown` _asbp_physis) (`@P.StoryNote` _asbp_physis))' % (size, goal))],
             'BP_Physis.StoryGoal', 'BP_PhysisHUD ReceiveDrawHUD (the main quest follows the rays)')
    page = '(`self.DrawLines` %s (* _returnvalue_2 420.0) (* _returnvalue_2 196.0) (* _returnvalue_2 1.2) (* _returnvalue_2 36.0) 1.0 0.92 0.78)'
    gl.patch(H, 'DrawPauseMenu', [(page % '(`@P.Objective` _asbp_physis)', page % goal)], 'BP_Physis.StoryGoal',
             'BP_PhysisHUD DrawPauseMenu (Main Quest page)')
    gl.comp(H)


PARTS = {'balance': balance, 'run': run, 'swim': swim, 'quest': quest}


if __name__ == '__main__':
    for part in gl.ARGS or list(PARTS):
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
    sys.exit(1 if gl.FAILED else 0)
