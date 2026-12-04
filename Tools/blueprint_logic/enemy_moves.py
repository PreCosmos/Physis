"""Enemy moves (author, 2026-11-22: "All enemies have 1 move. I need 5 distinct moves by every enemy in the game and
they should show that they're about to hit some moments before they do so the player can dodge if they're fast
enough."). Every enemy in the game is a BP_TrainingDrone, so the moves live there. Run with the editor open:

    python3 Tools/blueprint_logic/enemy_moves.py [tell] [drone] [--dry]

tell    BP_EnemyTell: the warning mark (a copy of BP_EnemyBolt's glowing shape on a cylinder that harms nothing): a
        disc on the ground where a blow will land, or a beam along the line a shot or a rush will take. It brightens
        from amber to red over its Life and goes out as the blow lands.
drone   BP_TrainingDrone: DroneHit (the blow, as the old attack dealt it), DroneBolt (one bolt, as the old attack
        fired it), DroneTell, DroneMove (the moves), and DroneThink calls DroneMove where it warned and attacked.

The moves (Move; the wind-up in seconds is how long the mark shows before the blow; quick kinds wind up 20 % faster):
  1 Strike   0.60  close: draws back, then darts 3.8 m along the marked line; hits within reach
  2 Sweep    0.85  close: a disc round itself; hits everything inside it
  3 Bolt     0.60  far, machines and spitting animals: a thin beam on her, then one bolt (a boss fires three)
  4 Volley   0.90  far, the same: three beams in a fan, then three bolts 0.22 s apart
  5 Slam     1.00  any range under 9 m: rises, a disc where she stood, then lands on it
  6 Rush     0.80  far, animals that cannot spit: a broad beam, then a rush along it up to 11 m
  7 Roar     1.20  animals that cannot spit, 6 m or nearer: a wide disc round itself
A machine or a spitting animal has 1 2 3 4 5; any other animal has 1 2 5 6 7: five each. Up close the turn goes
1, 2, 5; at range 3, 4, 5 (or 6, 7). A stun ends a move. Her dodge is safe for 0.6 s, so every wind-up can be dodged,
and a parry still works on anything that hits from ahead.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import grove_logic as gl  # noqa: E402

TELL = 'BP_EnemyTell'
VARS = (('Move', 'int'), ('MoveStage', 'int'), ('MoveCount', 'int'), ('MoveShots', 'int'), ('MoveAt', 'float'), ('MoveLen', 'float'),
        ('MoveSpot', 'Vector'), ('MoveDir', 'Vector'))

MAKE_TELL = r'''
import unreal
lib = unreal.EditorAssetLibrary
src, dst = '%(B)sBP_EnemyBolt', '%(B)s%(T)s'
if not lib.does_asset_exist(dst):
    lib.duplicate_asset(src, dst)
bp = unreal.load_asset(dst)
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
    part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle))
    if isinstance(part, unreal.StaticMeshComponent):
        part.set_editor_property('static_mesh', unreal.load_asset('/Engine/BasicShapes/Cylinder'))
        part.set_collision_profile_name('NoCollision')
        part.set_editor_property('cast_shadow', False)
'''

TELL_TICK = '''(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.Age` (+ (`self.Age`) DeltaSeconds))
  (bind k (`KismetMathLibrary.FClamp` (/ (`self.Age`) (select `bool` (> (`self.Life`) 0.05) :`false` 0.05 :`true` (`self.Life`))) 0.0 1.0))
  (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.Shape`) "Colour" (`KismetMathLibrary.MakeVector` 1.0 (- 0.55 (* 0.5 k)) 0.04))
  (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.Shape`) "Glow" (`KismetMathLibrary.MakeVector` (+ 2.0 (* 9.0 k)) (* 1.4 (- 1.0 k)) 0.05))
  (if (>= (`self.Age`) (`self.Life`))
    (`self.K2_DestroyActor`)))
'''

HIT = '''(fn `DroneHit`
  (bind p (cast `@P` (`GameplayStatics.GetPlayerPawn` 0)))
  (set `self.HealthBefore` (`@P.PhysisHealth` p))
  (`@P.PhysisHurt` p (> (`self.GetDotProductTo` p self) 0.0))
  (if (and (> (`self.Element`) 0) (< (`@P.PhysisHealth` p) (`self.HealthBefore`)))
    (`@P.PhysisElement` p (`self.Element`) (.x (`self.K2_GetActorLocation`)) (.y (`self.K2_GetActorLocation`)))))
'''

TELL_FN = '''(fn `DroneTell`
  (params (Spot :type "Vector Structure") (Pitch :type "Float (double-precision)") (Yaw :type "Float (double-precision)") (Size :type "Vector Structure") (Life :type "Float (double-precision)"))
  (bind t (`|SpawnActorFromClass` "@B%s.%s_C" (`KismetMathLibrary.MakeTransform` Spot (`KismetMathLibrary.MakeRotator` 0.0 Pitch Yaw) Size) "AlwaysSpawn" "MultiplyWithRoot" null null))
  (set `@B%s.Life` Life t))
''' % (TELL, TELL, TELL)

# One bolt, turned Turn degrees from where it faces. ELEMENT is the old attack's own colouring of an elemental bolt.
BOLT = '''(fn `DroneBolt`
  (params (Turn :type "Float (double-precision)"))
  (bind b (`|SpawnActorFromClass` "@BBP_EnemyBolt.BP_EnemyBolt_C" (`KismetMathLibrary.MakeTransform` (+ (`self.K2_GetActorLocation`) (* (`self.GetActorForwardVector`) 100.0)) (`KismetMathLibrary.ComposeRotators` (`KismetMathLibrary.MakeRotator` 0.0 0.0 Turn) (`self.K2_GetActorRotation`)) (`KismetMathLibrary.MakeVector` 1.5 0.07 0.07)) "AlwaysSpawn" "MultiplyWithRoot" null null))
  %s)
'''

REACH = '(select `bool` (`self.Organic`) :`false` (select `bool` (`self.Boss`) :`false` (select `bool` (== (`self.EnemyKind`) 1) :`false` 240.0 :`true` 300.0) :`true` 340.0) :`true` (`self.Reach`))'
COOL = ('(select `bool` (== (`self.EnemyKind`) 3) :`false` (select `bool` (`self.Boss`) :`false` (`KismetMathLibrary.RandomFloatInRange` 2.8 4.6) '
        ':`true` (`KismetMathLibrary.RandomFloatInRange` 1.7 2.6)) :`true` (`KismetMathLibrary.RandomFloatInRange` 1.4 2.4))')


def pick(*rows):
    """A nested select over Move: rows of (move, value), the last value for any other move."""
    out = rows[-1][1]
    for move, value in reversed(rows[:-1]):
        out = '(select `bool` (== (`self.Move`) %d) :`false` %s :`true` %s)' % (move, out, value)
    return out


WIND = '(* (select `bool` (== (`self.EnemyKind`) 3) :`false` 1.0 :`true` 0.8) %s)' % pick((1, '0.6'), (2, '0.85'), (3, '0.6'), (4, '0.9'), (5, '1.0'), (6, '0.8'), (7, '1.2'))
END = '''(set `self.Move` 0)
      (set `self.Warned` false)
      (set `self.Cooldown` %s)''' % COOL

MOVE = '''(fn `DroneMove`
  (params (Dt :type "Float (double-precision)") (Dist :type "Float (double-precision)") (Sees :type Boolean))
  (bind now (`KismetSystemLibrary.GetGameTimeInSeconds`))
  (bind p (cast `@P` (`GameplayStatics.GetPlayerPawn` 0)))
  (bind here (`self.K2_GetActorLocation`))
  (bind there (`self.K2_GetActorLocation` p))
  (bind reach REACH)
  (bind ok (and (`self.InRoom`) (not (or (`self.Static`) (< now (`self.StunUntil`))))))
  (bind ranged (or (not (`self.Organic`)) (and (> (`self.Element`) 0) (`self.Spits`))))
  (bind turn (mod (`self.MoveCount`) 3))
  (bind feet (- (.z there) 86.0))
  (bind yaw (.yaw (`KismetMathLibrary.MakeRotFromX` (`self.MoveDir`))))
  (bind wind WIND)
  (bind k (/ (- now (`self.MoveAt`)) wind))
  (if (and (> (`self.Move`) 0) (not ok))
    (set `self.Move` 0)
    (set `self.Warned` false))
  (if (and (and (== (`self.Move`) 0) ok) (and (<= (`self.Cooldown`) 0.0) (and (< Dist 1500.0) Sees)))
    (set `self.MoveCount` (+ (`self.MoveCount`) 1))
    (set `self.MoveAt` now)
    (set `self.MoveStage` 0)
    (set `self.MoveShots` 0)
    (set `self.Warned` true)
    (set `self.MoveSpot` (`KismetMathLibrary.MakeVector` (.x there) (.y there) feet))
    (set `self.MoveDir` (`KismetMathLibrary.Normal` (`KismetMathLibrary.MakeVector` (- (.x there) (.x here)) (- (.y there) (.y here)) 0.0)))
    (if (< Dist (* reach 1.25))
      (set `self.Move` (select `bool` (== turn 0) :`false` (select `bool` (== turn 1) :`false` 5 :`true` 2) :`true` 1))
      (elif ranged
        (set `self.Move` (select `bool` (== turn 0) :`false` (select `bool` (and (== turn 2) (< Dist 900.0)) :`false` 4 :`true` 5) :`true` 3))
        (else
          (set `self.Move` (select `bool` (and (== turn 1) (< Dist 600.0)) :`false` (select `bool` (and (== turn 2) (< Dist 900.0)) :`false` 6 :`true` 5) :`true` 7)))))
    (set `self.MoveLen` (select `bool` (== (`self.Move`) 6) :`false` 380.0 :`true` (`KismetMathLibrary.FClamp` (+ Dist 250.0) 500.0 1100.0)))
    (if (`self.Organic`)
      (set `self.StrikeAt` now)
      (`GameplayStatics.PlaySoundAtLocation` "/Game/Arche/Audio/S_AnimalCry.S_AnimalCry" here (struct) 0.8 (+ 0.7 (* 0.1 (`KismetMathLibrary.Conv_IntToDouble` (`self.Move`)))))
      (else
        (`GameplayStatics.PlaySoundAtLocation` "/Game/Audio/S_SwordHeavy.S_SwordHeavy" here (struct) 0.9 (+ 0.6 (* 0.12 (`KismetMathLibrary.Conv_IntToDouble` (`self.Move`)))))
        (`|SpawnActorFromClass` "@BBP_Spark.BP_Spark_C" (`KismetMathLibrary.MakeTransform` here (`KismetMathLibrary.MakeRotator` 0.0) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" null null)))
    (if (or (== (`self.Move`) 1) (== (`self.Move`) 6))
      (`self.DroneTell` (+ (`KismetMathLibrary.MakeVector` (.x here) (.y here) (+ feet 60.0)) (* (`self.MoveDir`) (* 0.5 (+ (`self.MoveLen`) reach)))) 90.0 yaw (`KismetMathLibrary.MakeVector` 0.12 (select `bool` (== (`self.Move`) 6) :`false` 0.8 :`true` 1.6) (* 0.01 (+ (`self.MoveLen`) reach))) wind))
    (if (== (`self.Move`) 2)
      (`self.DroneTell` (`KismetMathLibrary.MakeVector` (.x here) (.y here) (+ feet 6.0)) 0.0 0.0 (`KismetMathLibrary.MakeVector` (* 0.023 reach) (* 0.023 reach) 0.04) wind))
    (if (== (`self.Move`) 7)
      (`self.DroneTell` (`KismetMathLibrary.MakeVector` (.x here) (.y here) (+ feet 6.0)) 0.0 0.0 (`KismetMathLibrary.MakeVector` 10.4 10.4 0.04) wind))
    (if (== (`self.Move`) 5)
      (`self.DroneTell` (+ (`self.MoveSpot`) (`KismetMathLibrary.MakeVector` 0.0 0.0 6.0)) 0.0 0.0 (select `bool` (`self.Boss`) :`false` (`KismetMathLibrary.MakeVector` 6.0 6.0 0.04) :`true` (`KismetMathLibrary.MakeVector` 8.4 8.4 0.04)) wind))
    (if (or (== (`self.Move`) 3) (== (`self.Move`) 4))
      (`self.DroneTell` (* 0.5 (+ here there)) (- 90.0 (.pitch (`KismetMathLibrary.FindLookAtRotation` here there))) (.yaw (`KismetMathLibrary.FindLookAtRotation` here there)) (`KismetMathLibrary.MakeVector` 0.07 0.07 (* 0.01 Dist)) wind))
    (if (== (`self.Move`) 4)
      (`self.DroneTell` (* 0.5 (+ here there)) (- 90.0 (.pitch (`KismetMathLibrary.FindLookAtRotation` here there))) (+ (.yaw (`KismetMathLibrary.FindLookAtRotation` here there)) 14.0) (`KismetMathLibrary.MakeVector` 0.07 0.07 (* 0.01 Dist)) wind)
      (`self.DroneTell` (* 0.5 (+ here there)) (- 90.0 (.pitch (`KismetMathLibrary.FindLookAtRotation` here there))) (- (.yaw (`KismetMathLibrary.FindLookAtRotation` here there)) 14.0) (`KismetMathLibrary.MakeVector` 0.07 0.07 (* 0.01 Dist)) wind))
    (elif (and (> (`self.Move`) 0) (== (`self.MoveStage`) 0))
      (if (or (== (`self.Move`) 1) (== (`self.Move`) 6))
        (`self.K2_AddActorWorldOffset` (* (`self.MoveDir`) (* Dt -200.0))))
      (if (== (`self.Move`) 5)
        (`self.K2_AddActorWorldOffset` (`KismetMathLibrary.MakeVector` 0.0 0.0 (* Dt 240.0))))
      (if (or (== (`self.Move`) 2) (== (`self.Move`) 7))
        (`self.K2_AddActorWorldOffset` (`KismetMathLibrary.MakeVector` 0.0 0.0 (* 5.0 (`KismetMathLibrary.Sin` (* k 30.0))))))
      (if (>= k 1.0)
        (set `self.MoveStage` 1)
        (set `self.MoveAt` now)
        (if (`self.Organic`)
          (`GameplayStatics.PlaySoundAtLocation` "/Game/Arche/Audio/S_AnimalStrike.S_AnimalStrike" here))
        (if (or (== (`self.Move`) 2) (== (`self.Move`) 7))
          (`|SpawnActorFromClass` "@BBP_Spark.BP_Spark_C" (`KismetMathLibrary.MakeTransform` here (`KismetMathLibrary.MakeRotator` 0.0) (`KismetMathLibrary.MakeVector` 2.0 2.0 2.0)) "AlwaysSpawn" "MultiplyWithRoot" null null)
          (if (< Dist (select `bool` (== (`self.Move`) 7) :`false` (* 1.15 reach) :`true` 520.0))
            (`self.DroneHit`))
          END)
        (if (== (`self.Move`) 3)
          (`GameplayStatics.PlaySoundAtLocation` "/Game/Audio/S_Laser1.S_Laser1" here)
          (`self.DroneBolt` 0.0)
          (if (`self.Boss`)
            (`self.DroneBolt` 18.0)
            (`self.DroneBolt` -18.0))
          END)
        (if (== (`self.Move`) 5)
          (`self.K2_SetActorLocation` (+ (`self.MoveSpot`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (select `bool` (`self.Boss`) :`false` 170.0 :`true` 240.0))) false true)
          (`|SpawnActorFromClass` "@BBP_Spark.BP_Spark_C" (`KismetMathLibrary.MakeTransform` (`self.MoveSpot`) (`KismetMathLibrary.MakeRotator` 0.0) (`KismetMathLibrary.MakeVector` 2.0 2.0 2.0)) "AlwaysSpawn" "MultiplyWithRoot" null null)
          (`GameplayStatics.PlaySoundAtLocation` "/Game/Audio/S_DroneExplosion.S_DroneExplosion" (`self.MoveSpot`) (struct) 0.5 1.4)
          (if (< (`KismetMathLibrary.VSize` (`KismetMathLibrary.MakeVector` (- (.x there) (.x (`self.MoveSpot`))) (- (.y there) (.y (`self.MoveSpot`))) 0.0)) (select `bool` (`self.Boss`) :`false` 300.0 :`true` 420.0))
            (`self.DroneHit`))
          END))
      (elif (> (`self.Move`) 0)
        (if (or (== (`self.Move`) 1) (== (`self.Move`) 6))
          (bind (_hit _blocked) (`KismetSystemLibrary.LineTraceSingle` here (+ here (* (`self.MoveDir`) 160.0))))
          (if (not _blocked)
            (`self.K2_AddActorWorldOffset` (* (`self.MoveDir`) (* Dt 2400.0))))
          (if (and (== (`self.MoveShots`) 0) (< (`self.GetDistanceTo` p) (* 0.8 reach)))
            (set `self.MoveShots` 1)
            (`self.DroneHit`))
          (if (or _blocked (> (* (- now (`self.MoveAt`)) 2400.0) (`self.MoveLen`)))
            END))
        (if (== (`self.Move`) 4)
          (if (>= (- now (`self.MoveAt`)) (* 0.22 (`KismetMathLibrary.Conv_IntToDouble` (`self.MoveShots`))))
            (`GameplayStatics.PlaySoundAtLocation` "/Game/Audio/S_Laser1.S_Laser1" here)
            (`self.DroneBolt` (- (* 14.0 (`KismetMathLibrary.Conv_IntToDouble` (`self.MoveShots`))) 14.0))
            (set `self.MoveShots` (+ (`self.MoveShots`) 1)))
          (if (>= (`self.MoveShots`) 3)
            END))))))
'''.replace('REACH', REACH).replace('WIND', WIND).replace('END', END)

STILL = '(or (`self.Static`) (< (`KismetSystemLibrary.GetGameTimeInSeconds`) (`self.StunUntil`)))'
STILL_NEW = '(or (or (`self.Static`) (> (`self.Move`) 0)) (< (`KismetSystemLibrary.GetGameTimeInSeconds`) (`self.StunUntil`)))'
WARN_AT = '  (if (and (and (< (`self.Cooldown`) 0.6) (and (`self.InRoom`)'


def tell():
    ok, value = gl.python(MAKE_TELL % {'B': gl.B, 'T': TELL})
    print('made', TELL, 'ok' if ok else 'FAILED %s' % value, flush=True)
    if not ok:
        gl.FAILED.append('make ' + TELL)
        return
    gl.var(TELL, 'Life', 'float')
    gl.write(TELL, 'EventGraph', TELL_TICK)
    gl.comp(TELL)
    gl.save(TELL)


def element_block(code):
    """The old attack's colouring of an elemental bolt, with its bolt renamed b."""
    start = code.index('(if (> (`self.Element`) 0)\n          (set `/Game/Characters/Physis/Blueprints/BP_EnemyBolt.Element`')
    end = code.index('(if _boss', start)
    name = code[code.rindex('(bind ', 0, start) + 6:].split(' ', 1)[0]
    return code[start:end].rstrip().replace(name, 'b')


def drone():
    code = gl.read('BP_TrainingDrone', 'DroneThink') if not gl.DRY else open(str(gl.ROOT / 'Saved/Moves/drone.dsl')).read()
    if code is None:
        gl.FAILED.append('DroneThink not read')
        return
    if not gl.DRY:
        (gl.ROOT / 'Saved/Moves/DroneThink.before.dsl').write_text(code) if '`self.DroneMove`' not in code else None
    for name, kind in VARS:
        gl.var('BP_TrainingDrone', name, kind)
    for name in ('DroneHit', 'DroneBolt', 'DroneTell', 'DroneMove'):
        gl.shell('BP_TrainingDrone', name)
    gl.write('BP_TrainingDrone', 'DroneHit', HIT)
    gl.write('BP_TrainingDrone', 'DroneTell', TELL_FN)
    if '`self.DroneMove`' in code:
        print('DroneThink already calls DroneMove: the bolt is rewritten only with --bolt', flush=True)
    else:
        gl.write('BP_TrainingDrone', 'DroneBolt', BOLT % element_block(code))
    gl.write('BP_TrainingDrone', 'DroneMove', MOVE)
    if '`self.DroneMove`' not in code:
        start = code.index('(fn `DroneThink`')
        end = code.index('\n(fn `', start + 5) if '\n(fn `' in code[start + 5:] else len(code)
        think = code[start:end].rstrip()
        cut = think.index(WARN_AT)
        head = think[:cut]
        if head.count(STILL) != 3:
            gl.FAILED.append('DroneThink: %d movement conditions, expected 3' % head.count(STILL))
            return
        sees = think[think.index('(bind ') + 6:].split(' ', 1)[0]
        dist = think[:think.index(' (`self.GetDistanceTo` _asbp_physis))')].rsplit('(bind ', 1)[1]
        dt = think[:think.index(' (select `bool` (> DeltaSeconds 0.05)')].rsplit('(bind ', 1)[1]
        new = head.replace(STILL, STILL_NEW) + '  (`self.DroneMove` %s %s %s))\n' % (dt, dist, sees)
        gl.write('BP_TrainingDrone', 'DroneThink', new)
    gl.comp('BP_TrainingDrone')
    gl.save('BP_TrainingDrone')


PARTS = {'tell': tell, 'drone': drone}

if __name__ == '__main__':
    for part in gl.ARGS or ['tell', 'drone']:
        PARTS[part]()
    print('FAILED', gl.FAILED) if gl.FAILED else print('done')
