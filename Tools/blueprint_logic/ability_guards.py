"""Ability guards (author, 2026-11-23: "Make bosses and elites require the new moves and other enemies be beaten more
easily with the proper abilities."). Every enemy is a BP_TrainingDrone. Run with the editor open, after enemy_moves.py:

    python3 Tools/blueprint_logic/ability_guards.py [tell] [drone] [--dry]

Rank (from the health an enemy starts with): 0 ordinary, 1 elite (26 or more: Threshers, Reavers, Stalkers, Harrows,
Siegeframes, Leviathans), 2 boss (90 or more). The station's Mecha Breacher (30) keeps its own eye-and-back fight.

Guard: an elite or a boss takes no damage until the newest ability she has learned opens it. A boss's guard follows
Settle, Resonance Link, Trace Reading, Dissonance, Sit With; an elite's stops at Dissonance (nobody sits down among
elites). Until she has learned Settle there is no guard, so nothing can be made unbeatable.
  1 Settle          open for 6 s after she Settles within 15 m
  2 Resonance Link  open for 6 s after she links it (alone, or to another)
  3 Trace Reading   open while her reading lasts
  4 Dissonance      open for 6 s once it is inside her field (9 m)
  5 Sit With        open for 6 s once she has sat within 8 m of it for 0.4 s (1.5 s could not be held under attack)
A guarded enemy carries a ring in its guard's colour under it; a turned blow sparks and a note names the ability.

Fixed guards (author, 2026-11-23: "make the later levels vary and with their own specific log entries"): in the
levels after the last ability (Asteria, Threshold, Ardent, Aithra, Fallow, Eschatia) each elite and boss asks for one ability of its own,
PLAN below, keyed by level and by the title on the scan tag attached to it. A fixed guard holds only if she has learned
that ability; otherwise the newest-ability rule above applies. The Logbook lines: Saved/Moves/guard_lines.py.

Ease: an ordinary enemy (and an elite or boss whose guard is open) takes double damage while any ability she has
learned is acting on it by the same tests. A blow of 99 or more (the scripts' own kills) passes every guard.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import grove_logic as gl  # noqa: E402
import enemy_moves as em  # noqa: E402

TELL = em.TELL
VARS = (('Want', 'int'), ('Rank', 'int'), ('RankSet', 'bool'), ('Guard', 'int'), ('OpenUntil', 'float'), ('EaseUntil', 'float'), ('RingIn', 'float'))


# 1 Settle, 2 Resonance Link, 3 Trace Reading, 4 Dissonance, 5 Sit With (bosses only)
PLAN = {
    'L_Asteria': {'Night Reaver': 4, 'Night Siegeframe': 2, 'Night Stalker': 1, 'Night Leviathan': 3, 'The Averted': 5},
    'L_Threshold': {'Cordon Reaver': 3, 'Cordon Siegeframe': 2, 'The Precept': 4, 'Picket Thresher': 1, 'Picket Harrow': 3, 'The Marshal': 2},
    'L_Ardent': {'Kiln Thresher': 4, 'Kiln Harrow': 1, 'The Crucible': 3},
    'L_Aithra': {'Ward Reaver': 1, 'Ward Siegeframe': 2, 'The Thunderhead': 4},
    'L_Fallow': {'Order Thresher': 2, 'Order Harrow': 4, 'The Adjutant': 1},
    'L_Eschatia': {'Watch Reaver': 2, 'Watch Siegeframe': 4, 'The Warder': 3},
    'L_Mneme': {'Compact Thresher': 3, 'Compact Harrow': 2, 'Compact Reaver': 4, 'Compact Siegeframe': 1, 'The Surety': 5},
}
PLAN_TEXT = ',' + ','.join('%s/%s=%d' % (level, title, kind) for level, rows in PLAN.items() for title, kind in rows.items()) + ','


def by_want(values, other):
    out = other
    for kind, value in reversed(values):
        out = '(select `bool` (== (`self.Want`) %d) :`false` %s :`true` %s)' % (kind, out, value)
    return out


def by_kind(values, other):
    out = other
    for kind, value in reversed(values):
        out = '(select `bool` (== (`self.Kind`) %d) :`false` %s :`true` %s)' % (kind, out, value)
    return out


def by_guard(values, other):
    out = other
    for kind, value in reversed(values):
        out = '(select `bool` (== (`self.Guard`) %d) :`false` %s :`true` %s)' % (kind, out, value)
    return out


# The ring's colours: Settle pale cyan, Link green, Trace silver, Dissonance blue-white, Sit With rose.
RING = ((1, (.35, 1.0, 1.0)), (2, (.3, 1.0, .35)), (3, (.8, .8, .9)), (4, (.45, .6, 1.0)), (5, (1.0, .45, .6)))
TELL_TICK = '''(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.Age` (+ (`self.Age`) DeltaSeconds))
  (bind k (`KismetMathLibrary.FClamp` (/ (`self.Age`) (select `bool` (> (`self.Life`) 0.05) :`false` 0.05 :`true` (`self.Life`))) 0.0 1.0))
  (if (> (`self.Kind`) 0)
    (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.Shape`) "Colour" (`KismetMathLibrary.MakeVector` %s %s %s))
    (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.Shape`) "Glow" (`KismetMathLibrary.MakeVector` (* 4.0 %s) (* 4.0 %s) (* 4.0 %s)))
    (else
      (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.Shape`) "Colour" (`KismetMathLibrary.MakeVector` 1.0 (- 0.55 (* 0.5 k)) 0.04))
      (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.Shape`) "Glow" (`KismetMathLibrary.MakeVector` (+ 2.0 (* 9.0 k)) (* 1.4 (- 1.0 k)) 0.05))))
  (if (>= (`self.Age`) (`self.Life`))
    (`self.K2_DestroyActor`)))
''' % (tuple(by_kind([(k, str(c[i])) for k, c in RING], '1.0') for i in range(3)) * 2)

WARD = '''(fn `DroneWard`
  (params (Dt :type "Float (double-precision)") (Dist :type "Float (double-precision)"))
  (bind now (`KismetSystemLibrary.GetGameTimeInSeconds`))
  (bind p (cast `@P` (`GameplayStatics.GetPlayerPawn` 0)))
  (bind hs (`KismetStringLibrary.Contains` (`@P.Flags` p) ",settle,"))
  (bind hl (`KismetStringLibrary.Contains` (`@P.Flags` p) ",resonance,"))
  (bind ht (`KismetStringLibrary.Contains` (`@P.Flags` p) ",trace,"))
  (bind hd (`KismetStringLibrary.Contains` (`@P.Flags` p) ",dissonance,"))
  (bind hw (`KismetStringLibrary.Contains` (`@P.Flags` p) ",sitwith,"))
  (bind os (and hs (and (< (- now (`@P.SettleAt` p)) 0.5) (and (> (`@P.SettleAt` p) 0.0) (< Dist 1500.0)))))
  (bind ol (and hl (and (or (== (`@P.LinkA` p) self) (== (`@P.LinkB` p) self)) (and (> (`@P.LinkReady` p) 0.0) (< (- now (`@P.LinkReady` p)) 0.5)))))
  (bind ot (and ht (< now (`@P.TraceUntil` p))))
  (bind od (and hd (and (< now (`@P.DissonanceUntil` p)) (< Dist 900.0))))
  (bind ow (and hw (and (`@P.Sitting` p) (and (< Dist 800.0) (> (- now (`@P.SitAt` p)) 0.4)))))
  (if (not (`self.RankSet`))
    (set `self.RankSet` true)
    (set `self.Rank` (select `bool` (>= (`self.Health`) 90) :`false` (select `bool` (>= (`self.Health`) 26) :`false` 0 :`true` 1) :`true` 2))
    (bind kids (`self.GetAttachedActors` true false))
    (for kid kids
      (bind tag (cast `@BBP_ScanTarget` kid))
      (`/Engine/EditorBlueprintResources/StandardMacros.IsValid` tag
        (:`Is Valid`
          (bind (left right found) (`KismetStringLibrary.Split` "PLAN_TEXT" (`KismetStringLibrary.Concat_StrStr` "," (`KismetStringLibrary.Concat_StrStr` (`GameplayStatics.GetCurrentLevelName` true) (`KismetStringLibrary.Concat_StrStr` "/" (`KismetStringLibrary.Concat_StrStr` (`@BBP_ScanTarget.ScanTitle` tag) "="))))))
          (if found
            (set `self.Want` (`KismetStringLibrary.Conv_StringToInt` (`KismetStringLibrary.GetSubstring` right 0 1))))))))
  (set `self.Guard` (select `bool` (and (> (`self.Rank`) 0) (not (`self.Boss`))) :`false` 0 :`true` (select `bool` WANT_HAS :`true` (`self.Want`) :`false` (select `bool` (and hw (== (`self.Rank`) 2)) :`false` (select `bool` hd :`false` (select `bool` ht :`false` (select `bool` hl :`false` (select `bool` hs :`false` 0 :`true` 1) :`true` 2) :`true` 3) :`true` 4) :`true` 5))))
  (if (or (or os ol) (or (or ot od) ow))
    (set `self.EaseUntil` (+ now (select `bool` (or ot od) :`false` 6.0 :`true` 0.3))))
  (if GUARD_OPEN
    (set `self.OpenUntil` (+ now (select `bool` (== (`self.Guard`) 3) :`false` 6.0 :`true` 0.3))))
  (if (and (> (`self.Guard`) 0) (>= now (`self.OpenUntil`)))
    (set `self.RingIn` (- (`self.RingIn`) Dt))
    (if (<= (`self.RingIn`) 0.0)
      (set `self.RingIn` 0.45)
      (bind t (`|SpawnActorFromClass` "@BTELL.TELL_C" (`KismetMathLibrary.MakeTransform` (- (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeVector` 0.0 0.0 60.0)) (`KismetMathLibrary.MakeRotator` 0.0) (select `bool` (== (`self.Rank`) 2) :`false` (`KismetMathLibrary.MakeVector` 2.4 2.4 0.03) :`true` (`KismetMathLibrary.MakeVector` 4.2 4.2 0.03))) "AlwaysSpawn" "MultiplyWithRoot" null null))
      (set `@BTELL.Life` 0.5 t)
      (set `@BTELL.Kind` (`self.Guard`) t))))
'''.replace('WANT_HAS', by_want([(1, 'hs'), (2, 'hl'), (3, 'ht'), (4, 'hd'), (5, 'hw')], 'false')).replace('PLAN_TEXT', PLAN_TEXT).replace('GUARD_OPEN', by_guard([(1, 'os'), (2, 'ol'), (3, 'ot'), (4, 'od'), (5, 'ow')], 'false')).replace('TELL', TELL)

NOTES = ((1, '"Its guard holds. Settle it, then strike"'), (2, '"Its guard holds. Link it, then strike"'),
         (3, '"Its guard holds. Read its trace, then strike"'), (4, '"Its guard holds. Bring it into your Dissonance, then strike"'),
         (5, '"Its guard holds. Sit with it, then strike"'))
GUARD_HIT = '''(fn `DroneGuardHit`
  (params (Amount :type Integer))
  (bind now (`KismetSystemLibrary.GetGameTimeInSeconds`))
  (bind p (cast `@P` (`GameplayStatics.GetPlayerPawn` 0)))
  (if (and (and (> (`self.Guard`) 0) (< Amount 99)) (>= now (`self.OpenUntil`)))
    (set `self.Dealt` 0)
    (`|SpawnActorFromClass` "@BBP_Spark.BP_Spark_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeRotator` 0.0) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" null null)
    (`GameplayStatics.PlaySoundAtLocation` "/Game/Audio/S_Block.S_Block" (`self.K2_GetActorLocation`) (struct) 0.9)
    (if (> now (`self.NoteAt`))
      (set `self.NoteAt` (+ now 4.0))
      (`@P.PhysisNote` p %s))
    (elif (and (< now (`self.EaseUntil`)) (< Amount 99))
      (set `self.Dealt` (* (`self.Dealt`) 2)))))
''' % by_guard(NOTES, '"Its guard holds"')

HIT_AT = '      (set `self.HitPower` 0)'
MOVE_AT = '  (bind now (`KismetSystemLibrary.GetGameTimeInSeconds`))\n  (bind p (cast `@P`'


def tell():
    gl.var(TELL, 'Kind', 'int')
    gl.write(TELL, 'EventGraph', TELL_TICK)
    gl.comp(TELL)
    gl.save(TELL)


def drone():
    for name, kind in VARS:
        gl.var('BP_TrainingDrone', name, kind)
    for name in ('DroneWard', 'DroneGuardHit'):
        gl.shell('BP_TrainingDrone', name)
    gl.write('BP_TrainingDrone', 'DroneWard', WARD)
    gl.write('BP_TrainingDrone', 'DroneGuardHit', GUARD_HIT)
    move = em.MOVE
    assert move.count(MOVE_AT) == 1
    gl.write('BP_TrainingDrone', 'DroneMove', move.replace(MOVE_AT, '  (`self.DroneWard` Dt Dist)\n' + MOVE_AT))
    gl.patch('BP_TrainingDrone', 'TakeHit', [(HIT_AT, '      (`self.DroneGuardHit` Amount)\n' + HIT_AT)], 'DroneGuardHit')
    gl.comp('BP_TrainingDrone')
    gl.save('BP_TrainingDrone')


PARTS = {'tell': tell, 'drone': drone}

if __name__ == '__main__':
    for part in gl.ARGS or ['tell', 'drone']:
        PARTS[part]()
    print('FAILED', gl.FAILED) if gl.FAILED else print('done')
