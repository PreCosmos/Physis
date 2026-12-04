"""The elemental monsters' own logic: they walk, stand and fight on the ground, each move with its own clip.

Author, 2026-11-28: "We need to make the creatures have proper attack animations that stay on the ground at ALL
times unless they jump. Create these animations and completely rewrite their logic."

Before this the monsters ran the logic of the air-swimming animals (DroneThink, DroneAnimal, DroneMove): one walk loop
played always, the whole actor was pitched to look at her and swum toward her through the air, the body was swung,
squashed and spun by code for every attack over one Strike clip, and the Slam rose straight up and reappeared over
her. Now an enemy that stands (Footing 2: a body rigged from an SK_MN_ mesh; Tools/blueprint_logic/standing.py) does
not run any of that. Its Tick goes to CreatureThink:

  CreatureSetup   once: its clips and gait by its mesh's name, the height of its middle over its feet, its length
  CreatureThink   every tick: what it knows of her, then one of: stunned, in a move, moving about, standing
  CreatureGround  keeps its feet on the ground: three rays (middle, fore, hind), the median height, and for a
                  four-legged body the pitch of the slope between fore and hind. It never rises or sinks faster
                  than 9 m/s, so a stone under one ray does not throw it
  CreatureStep    one step along the ground, if nothing stands in the way at the height of its middle
  CreatureBegin   starts a move: the warning mark (the same BP_EnemyTell marks as before), the clip
  CreatureAct     carries the move through by the clip's own clock
  CreatureFire    one bolt along the line the warning showed
  CreaturePlay    plays a clip once it is not already playing; CreatureEnd ends a move and sets the pause
  CreatureCastBegin, CreatureCast, CreatureStrike, CreatureFX   the move of its element (below)

The five moves keep their names, warnings, reach and damage (GAME_ROADMAP.md "Enemy moves and their warnings"), so
what the player learned still holds; what changes is that the body does them on the ground:

  move      clip     its clock (seconds of the clip; the quick kind plays everything 25 % faster)
  Strike    Lunge    0.60 the warning ends and it lunges 3.8 m along the ground; 0.85 stops; 1.35 over
  Sweep     Sweep    0.85 everything within 1.15 of its reach is hit; 1.5 over
  Bolt      Bolt     0.60 one bolt; 1.1 over
  Volley    Volley   0.90, 1.12, 1.34 a bolt each, 14 degrees left, straight, 14 right; 1.9 over
  Slam      Pounce   1.00 it leaves the ground; 1.55 it lands with its nose at where she stood (its whole length
                     short of it: a body landing on her could press her through the ground), and she is hit
                     within 3 m of that spot; 2.2 over. THE ONLY TIME ITS FEET LEAVE THE GROUND

Each creature also has one move of its element (author, the same day: "add some elemental attacks as well to the 7
creatures only. Like the Lion can breath fire, the dragon can cast Thunder"). It comes every fourth move when she is
in its range, on the Cast clip: 1.0 s of warning, the element from 1.0 to 2.0, over at 2.5. One hit at most per cast,
through DroneHit, so the element does what it always does to her (burn, slow, lock, throw, drain, unblockable).

  Pyre Lion      fire breath   a fan of three lanes, 9 m; then flame along it for a second, and its head follows her slowly
  Storm Drake    thunder       a disc where she stands at 0.0, 0.5 and 1.0; a bolt falls on each a second later
  Gale Mantis    gale          one broad lane, 12 m; then a gust runs down it in 0.8 s
  Rime Mammoth   frost stomp   a wide disc round it, 8 m; then the frost takes all of it at once
  Gloom Toad     gloom         a disc where she stands; the glob lands there and lies 4.5 s, taking Divinity each second she stays in it
  Seraph         radiance      five discs, where she stands and four round it; light bursts on all five
  Night Fiend    rift          a lane, 10 m; then five bursts run down it

The effect is BP_ElementFX: the creatures' own cloud mesh (SM_FX_Puffs) in the element's material, for a moment.

Between moves it turns to her at its own rate (yaw only: it is never pitched to look at her), walks up to its reach,
backs off if she is inside half of it, and stands. When it has lost her it walks back to where the level stood it. Each goes at its own pace (PACE below), and the Walk clip's rate follows the speed it moves at, so the feet do
not slide. A stun ends a move and plays Stun. Static creatures only stand (the trailer's binds use that).

Kept as they were and still called: DroneWard (ranks and ability guards), DroneHit, DroneBolt, DroneTell, TakeHit
(whose clearing of a dead enemy's attached clouds is mended here: leftovers()).
Not called any more by a creature: DroneThink, DroneAnimal, DroneMove, DroneStuckCheck, DroneHover, DroneArena (no
monster stands in the Center's arena) and DroneSeparate (the small ones step aside from a monster; it is not shoved).

  python3 Tools/blueprint_logic/creatures.py [--dry] [clips]      (ForceMove on a placed creature, 1 to 6, picks its next move: for tests)
(the GUI editor running on a map with no enemies; safe to run again; `clips` rewrites only CreatureSetup, after
new clips were imported by physis_monster_moves.import_all()). The Blueprint as it was: Saved/Creatures/backup.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import grove_logic as g  # noqa: E402  (the 5.9 helpers: var, shell, write, patch, comp, save)

D = 'BP_TrainingDrone'
ROOT = pathlib.Path(__file__).resolve().parents[2]
RIGGED = '/Game/Arche/Rigged'
MONSTERS = ('PyreLion', 'StormDrake', 'GaleMantis', 'RimeMammoth', 'GloomToad', 'Seraph', 'NightFiend')
CLIPS = ('Idle', 'Walk', 'Stun', 'Lunge', 'Sweep', 'Bolt', 'Volley', 'Pounce', 'Cast')     # CreaturePlay's numbers, in order
FX = 'BP_ElementFX'
# The move of its element: (kind, the range within which it is used, cm)
CAST = {'PyreLion': (1, 850.0), 'StormDrake': (2, 1500.0), 'GaleMantis': (3, 1150.0), 'RimeMammoth': (4, 900.0), 'GloomToad': (5, 1500.0),
        'Seraph': (6, 1500.0), 'NightFiend': (7, 1050.0)}
# Degrees a second each turns to face her; the walk's own speed comes from the clips (moves.json: walk_speed_cm_s).
TURN = {'PyreLion': 200.0, 'StormDrake': 150.0, 'GaleMantis': 300.0, 'RimeMammoth': 110.0, 'GloomToad': 170.0, 'Seraph': 220.0, 'NightFiend': 220.0}
MOVES = ROOT / 'Art/Meshes/Monsters/Rigged/moves.json'
# How fast each goes over the ground, cm/s. The Walk clips' own speeds are slow (a lion's stride carries it 79 cm/s) and the clip is played
# faster to match, so these are kept to what a walk can show: two to three times its own speed, no more (the swimmers' logic moved every
# monster at 300, the quick kind at 570: at that speed a walk would be a blur). The Seraph glides: its clip suits any speed.
PACE = {'PyreLion': 190.0, 'StormDrake': 200.0, 'GaleMantis': 250.0, 'RimeMammoth': 100.0, 'GloomToad': 80.0, 'Seraph': 300.0, 'NightFiend': 170.0}

M = 'KismetMathLibrary'
VEC = '(`%s.MakeVector` %%s %%s %%s)' % M
ROT = '(`%s.MakeRotator` 0.0 %%s %%s)' % M          # roll, pitch, yaw
LOC = '(`self.K2_GetActorLocation`)'
NOW = '(`KismetSystemLibrary.GetGameTimeInSeconds`)'
SHE = '(bind _asbp_physis (cast `@P` (`GameplayStatics.GetPlayerPawn` 0)))'
HER = '(`self.K2_GetActorLocation` _asbp_physis)'
QUICK = '(== (`self.EnemyKind`) 3)'
MONSTER = ('(`KismetStringLibrary.StartsWith` (`KismetSystemLibrary.GetObjectName` '
           '(`SkeletalMeshComponent.GetSkeletalMeshAsset` (`self.Body`))) "SK_MN_")')
FACE = '(`self.K2_SetActorRotation` %s false)' % (ROT % ('(`self.CrPitch`)', '(`self.CrYaw`)'))
FWD = '(`%s.GetForwardVector` %s)' % (M, ROT % ('0.0', '%s'))      # the level direction of a yaw
SPARK = ('(`|SpawnActorFromClass` "@BBP_Spark.BP_Spark_C" (`%s.MakeTransform` %%s (`%s.MakeRotator` 0.0) %s) '
         '"AlwaysSpawn" "MultiplyWithRoot" null null)') % (M, M, VEC % ('2.0', '2.0', '2.0'))


def turn_to(yaw, dt):
    """Turns CrYaw toward a yaw at the creature's own rate."""
    return ('(set `self.CrYaw` (+ (`self.CrYaw`) (`%s.FClamp` (`%s.NormalizeAxis` (- %s (`self.CrYaw`))) '
            '(* %s (- (`self.TurnRate`))) (* %s (`self.TurnRate`)))))' % (M, M, yaw, dt, dt))


def variables():
    for name, kind in (('CrClip', 'int'), ('CrFired', 'int'), ('CrT', 'float'), ('CrRate', 'float'), ('CrYaw', 'float'), ('CrPitch', 'float'),
                       ('CrAimPitch', 'float'), ('CrAimYaw', 'float'), ('CrHigh', 'float'), ('CrFrom', 'Vector'), ('CrTo', 'Vector'),
                       ('FootDrop', 'float'), ('HalfLen', 'float'), ('WalkSpeed', 'float'), ('Pace', 'float'), ('TurnRate', 'float'), ('Quad', 'bool'),
                       ('CastKind', 'int'), ('CastRange', 'float'), ('CastNext', 'float'), ('CastHit', 'bool'), ('CastA', 'Vector'), ('CastB', 'Vector'),
                       ('CastC', 'Vector'), ('PoolSpot', 'Vector'), ('PoolUntil', 'float'), ('PoolNext', 'float')):
        g.var(D, name, kind)
    g.var(D, 'ForceMove', 'int', True)
    for clip in CLIPS:
        g.var(D, 'Clip' + clip, 'object:/Script/Engine.AnimSequence')


def setup():
    """CreatureSetup. Every rigged creature can stand with its two old clips; a monster whose new clips are in the
    project (imported from Tools/build_physis_monster_moves.py) gets them, and its walk's own speed."""
    speeds = json.loads(MOVES.read_text()) if MOVES.exists() else {}
    have = set()
    if not g.DRY:
        # editor Python prints nothing back over MCP: the list goes through a file
        listed = ROOT / 'Saved/Creatures/rigged_assets.json'
        g.python('import unreal, json\nopen(%r, "w").write(json.dumps([str(a).split(".")[-1] for a in unreal.EditorAssetLibrary.list_assets(%r, False)]))' % (str(listed), RIGGED))
        names = set(json.loads(listed.read_text())) if listed.exists() else set()
        have = {name for name in MONSTERS if all('A_MN_%s_%s' % (name, clip) in names for clip in CLIPS)}
    kinds = ''
    for name in MONSTERS:
        kinds += '\n  (if (== _name "SK_MN_%s")\n    (set `self.CastKind` %d)\n    (set `self.CastRange` %.1f))' % ((name,) + CAST[name])
        if name not in have:
            continue
        sets = '\n    '.join('(set `self.Clip%s` "%s/A_MN_%s_%s.A_MN_%s_%s")' % (clip, RIGGED, name, clip, name, clip) for clip in CLIPS)
        made = speeds.get(name, {})
        own = PACE[name] if made.get('walk_any_speed') else float(made.get('walk_speed_cm_s', PACE[name]))
        kinds += ('\n  (if (== _name "SK_MN_%s")\n    %s\n    (set `self.WalkSpeed` %.1f)\n    (set `self.Pace` %.1f)\n    (set `self.TurnRate` %.1f))'
                  % (name, sets, own, PACE[name], TURN[name]))
    print('creatures with their own clips:', sorted(have) or 'none yet (they use Swim and Strike)')
    old = ''.join('\n  (set `self.Clip%s` (`self.%s`))' % (clip, 'Swim' if clip in ('Idle', 'Walk', 'Stun') else 'Strike') for clip in CLIPS)
    g.write(D, 'CreatureSetup', """(fn `CreatureSetup`
  (bind _name (`KismetSystemLibrary.GetObjectName` (`SkeletalMeshComponent.GetSkeletalMeshAsset` (`self.Body`))))
  (bind (_min _max) (`StaticMeshComponent.GetLocalBounds` (`self.Shape`)))
  (bind _scale (`SceneComponent.K2_GetComponentScale` (`self.Shape`)))
  (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "@BBP_Awakening.BP_Awakening_C"))
  (set `self.HomeSet` true)
  (set `self.Home` %(loc)s)
  (set `self.OpenWorld` (> (`KismetArrayLibrary.Array_Length` _outactors) 0))
  (set `self.FootDrop` (* (- (.z _min)) (.z _scale)))
  (set `self.HalfLen` (* (.x _max) (.x _scale)))
  (set `self.Quad` (> (.x _max) (* 0.8 (.z _max))))
  (set `self.CrYaw` (.yaw (`self.K2_GetActorRotation`)))
  (set `self.CrClip` -1)
  (set `self.CrRate` 1.0)
  (set `self.WalkSpeed` 300.0)
  (set `self.Pace` 300.0)
  (set `self.TurnRate` 200.0)
  (`SceneComponent.SetVisibility` (`self.Shape`) false false)%(old)s%(kinds)s)""" % dict(loc=LOC, old=old, kinds=kinds))


def play():
    cases = ' '.join(':`%d` (`self.Clip%s`)' % (k, clip) for k, clip in enumerate(CLIPS))
    g.write(D, 'CreaturePlay', """(fn `CreaturePlay`
  (params (Clip :type Integer) (Rate :type "Float (double-precision)") (Loop :type Boolean))
  (if (!= (`self.CrClip`) Clip)
    (set `self.CrClip` Clip)
    (`SkeletalMeshComponent.PlayAnimation` (`self.Body`) (select `int` Clip %s) Loop))
  (`SkeletalMeshComponent.SetPlayRate` (`self.Body`) Rate))""" % cases)
    g.write(D, 'CreatureEnd', """(fn `CreatureEnd`
  (set `self.Move` 0)
  (set `self.Warned` false)
  (set `self.Cooldown` (select `bool` %s :`false` (`%s.RandomFloatInRange` 2.8 4.6) :`true` (`%s.RandomFloatInRange` 1.4 2.4))))""" % (QUICK, M, M))
    g.write(D, 'CreatureFire', """(fn `CreatureFire`
  (params (Turn :type "Float (double-precision)"))
  (`self.K2_SetActorRotation` %s false)
  (`GameplayStatics.PlaySoundAtLocation` "/Game/Audio/S_Laser1.S_Laser1" %s)
  (`self.DroneBolt` Turn)
  %s)""" % (ROT % ('(`self.CrAimPitch`)', '(`self.CrAimYaw`)'), LOC, FACE))


def ground():
    ray = '(`KismetSystemLibrary.LineTraceSingle` %s (- %s ' + VEC % ('0.0', '0.0', '2000.0') + ') "TraceTypeQuery1" true)'
    fore, hind = '(+ _loc (* _fwd _reach))', '(- _loc (* _fwd _reach))'
    g.write(D, 'CreatureStep', """(fn `CreatureStep`
  (params (Dir :type "Vector Structure") (Far :type "Float (double-precision)"))
  (bind (_outhit _blocked) (`KismetSystemLibrary.LineTraceSingle` %(loc)s (+ %(loc)s (* Dir (+ (`self.HalfLen`) 60.0)))))
  (if (not _blocked)
    (`self.K2_AddActorWorldOffset` (* Dir Far))
    (else
      (set `self.Blocked` true))))""" % dict(loc=LOC))
    g.write(D, 'CreatureGround', """(fn `CreatureGround`
  (params (Dt :type "Float (double-precision)"))
  (bind _loc %(loc)s)
  (bind _fwd (`%(m)s.GetForwardVector` %(flat)s))
  (bind _reach (* 0.55 (`self.HalfLen`)))
  (bind _feet (- (.z _loc) (`self.FootDrop`)))
  (bind (_hitc _foundc) %(rayc)s)
  (bind (_bc _ic _tc _dc _lc _pointc _nc) (`GameplayStatics.BreakHitResult` _hitc))
  (bind (_hitf _foundf) %(rayf)s)
  (bind (_bf _if _tf _df _lf _pointf _nf) (`GameplayStatics.BreakHitResult` _hitf))
  (bind (_hitb _foundb) %(rayb)s)
  (bind (_bb _ib _tb _db _lb _pointb _nb) (`GameplayStatics.BreakHitResult` _hitb))
  (bind _gc (select `bool` _foundc :`false` _feet :`true` (.z _pointc)))
  (bind _gf (select `bool` (and _foundf (< (`%(m)s.Abs` (- (.z _pointf) _feet)) 150.0)) :`false` _gc :`true` (.z _pointf)))
  (bind _gb (select `bool` (and _foundb (< (`%(m)s.Abs` (- (.z _pointb) _feet)) 150.0)) :`false` _gc :`true` (.z _pointb)))
  (bind _median (- (+ (+ _gc _gf) _gb) (+ (`%(m)s.FMax` (`%(m)s.FMax` _gc _gf) _gb) (`%(m)s.FMin` (`%(m)s.FMin` _gc _gf) _gb))))
  (bind _slope (select `bool` (`self.Quad`) :`false` 0.0 :`true` (`%(m)s.FClamp` (`%(m)s.DegAtan2` (- _gf _gb) (* 2.0 _reach)) -25.0 25.0)))
  (set `self.CrPitch` (`%(m)s.FInterpTo` (`self.CrPitch`) _slope Dt 6.0))
  (`self.K2_AddActorWorldOffset` %(rise)s)
  %(face)s)""" % dict(loc=LOC, m=M, flat=ROT % ('0.0', '(`self.CrYaw`)'), rayc=ray % ('_loc', '_loc'), rayf=ray % (fore, fore), rayb=ray % (hind, hind),
                      rise=VEC % ('0.0', '0.0', '(`%s.FClamp` (- (+ _median (`self.FootDrop`)) (.z _loc)) (* Dt -900.0) (* Dt 900.0))' % M), face=FACE))


def begin():
    look = '(`%s.FindLookAtRotation` _loc (+ _her %s))' % (M, VEC % ('0.0', '0.0', '30.0'))
    beam = ('(`self.DroneTell` (* 0.5 (+ _loc _her)) (- 90.0 (.pitch (`%s.FindLookAtRotation` _loc _her))) (+ (.yaw (`%s.FindLookAtRotation` _loc _her)) %%s) '
            + VEC % ('0.07', '0.07', '(* 0.01 (`self.GetDistanceTo` _asbp_physis))') + ' _warn)') % (M, M)
    g.write(D, 'CreatureBegin', """(fn `CreatureBegin`
  (params (Kind :type Integer))
  %(she)s
  (bind _loc %(loc)s)
  (bind _her %(her)s)
  (bind _feet (- (.z _loc) (`self.FootDrop`)))
  (bind _warn (/ (select `int` Kind :`0` 0.6 :`1` 0.6 :`2` 0.85 :`3` 0.6 :`4` 0.9 :`5` 1.0 :`6` 1.0) (`self.CrRate`)))
  (set `self.CrRate` (select `bool` %(quick)s :`false` 1.0 :`true` 1.25))
  (set `self.Move` Kind)
  (set `self.CrT` 0.0)
  (set `self.CrFired` 0)
  (set `self.CrClip` -1)
  (set `self.CastNext` 0.0)
  (set `self.CastHit` false)
  (set `self.ForceMove` 0)
  (set `self.Warned` true)
  (set `self.MoveLen` 380.0)
  (set `self.MoveSpot` %(spot)s)
  (set `self.MoveDir` (`%(m)s.Normal` (`%(m)s.MakeVector` (- (.x _her) (.x _loc)) (- (.y _her) (.y _loc)))))
  (set `self.CrAimPitch` (.pitch %(look)s))
  (set `self.CrAimYaw` (.yaw %(look)s))
  (`GameplayStatics.PlaySoundAtLocation` "/Game/Arche/Audio/S_AnimalCry.S_AnimalCry" _loc (struct) 0.8 (+ 0.7 (* 0.1 (`%(m)s.Conv_IntToDouble` Kind))))
  (if (== Kind 1)
    (`self.DroneTell` (+ %(low)s (* (`self.MoveDir`) (* 0.5 (+ 380.0 (`self.Reach`))))) 90.0 (.yaw (`%(m)s.MakeRotFromX` (`self.MoveDir`))) %(lane)s _warn)
    (`self.CreaturePlay` 3 (`self.CrRate`) false))
  (if (== Kind 2)
    (`self.DroneTell` %(under)s 0.0 0.0 %(disc)s _warn)
    (`self.CreaturePlay` 4 (`self.CrRate`) false))
  (if (== Kind 3)
    %(beam0)s
    (`self.CreaturePlay` 5 (`self.CrRate`) false))
  (if (== Kind 4)
    %(beam0)s
    %(beam1)s
    %(beam2)s
    (`self.CreaturePlay` 6 (`self.CrRate`) false))
  (if (== Kind 5)
    (`self.DroneTell` (+ (`self.MoveSpot`) %(up6)s) 0.0 0.0 %(six)s _warn)
    (`self.CreaturePlay` 7 (`self.CrRate`) false))
  (if (== Kind 6)
    (`self.CreatureCastBegin` _warn)
    (`self.CreaturePlay` 8 (`self.CrRate`) false)))""" % dict(
        she=SHE, loc=LOC, her=HER, quick=QUICK, m=M, look=look,
        spot=VEC % ('(.x _her)', '(.y _her)', '(- (.z _her) 86.0)'),
        low=VEC % ('(.x _loc)', '(.y _loc)', '(+ _feet 60.0)'), lane=VEC % ('0.12', '0.8', '(* 0.01 (+ 380.0 (`self.Reach`)))'),
        under=VEC % ('(.x _loc)', '(.y _loc)', '(+ _feet 6.0)'), disc=VEC % ('(* 0.023 (`self.Reach`))', '(* 0.023 (`self.Reach`))', '0.04'),
        beam0=beam % '0.0', beam1=beam % '14.0', beam2=beam % '-14.0', up6=VEC % ('0.0', '0.0', '6.0'), six=VEC % ('6.0', '6.0', '0.04')))


def act():
    g.write(D, 'CreatureAct', """(fn `CreatureAct`
  (params (Dt :type "Float (double-precision)"))
  %(she)s
  (bind _her %(her)s)
  (bind _step (* Dt (`self.CrRate`)))
  (bind _along (.yaw (`%(m)s.MakeRotFromX` (`self.MoveDir`))))
  (bind _u (`%(m)s.FClamp` (/ (- (`self.CrT`) 1.0) 0.55) 0.0 1.0))
  (set `self.CrT` (+ (`self.CrT`) _step))
  (if (and (!= (`self.Move`) 2) (select `bool` (== (`self.Move`) 6) :`false` (== (`self.CrFired`) 0) :`true` (< (`self.CrT`) 1.0)))
    %(turn)s)
  (if (== (`self.Move`) 6)
    (`self.CreatureCast` Dt)
    (if (>= (`self.CrT`) 2.5)
      (`self.CreatureEnd`)))
  (if (== (`self.Move`) 1)
    (if (and (>= (`self.CrT`) 0.6) (< (`self.CrT`) 0.85))
      (set `self.CrYaw` _along)
      (`self.CreatureStep` (`self.MoveDir`) (* _step 1520.0))
      (if (and (== (`self.CrFired`) 0) (< (`self.GetDistanceTo` _asbp_physis) (* 0.8 (`self.Reach`))))
        (set `self.CrFired` 1)
        (`self.DroneHit`)))
    (if (>= (`self.CrT`) 1.35)
      (`self.CreatureEnd`)))
  (if (== (`self.Move`) 2)
    (if (and (== (`self.CrFired`) 0) (>= (`self.CrT`) 0.85))
      (set `self.CrFired` 1)
      %(spark_here)s
      (if (< (`self.GetDistanceTo` _asbp_physis) (* 1.15 (`self.Reach`)))
        (`self.DroneHit`)))
    (if (>= (`self.CrT`) 1.5)
      (`self.CreatureEnd`)))
  (if (== (`self.Move`) 3)
    (if (and (== (`self.CrFired`) 0) (>= (`self.CrT`) 0.6))
      (set `self.CrFired` 1)
      (`self.CreatureFire` 0.0))
    (if (>= (`self.CrT`) 1.1)
      (`self.CreatureEnd`)))
  (if (== (`self.Move`) 4)
    (if (and (== (`self.CrFired`) 2) (>= (`self.CrT`) 1.34))
      (set `self.CrFired` 3)
      (`self.CreatureFire` 14.0))
    (if (and (== (`self.CrFired`) 1) (>= (`self.CrT`) 1.12))
      (set `self.CrFired` 2)
      (`self.CreatureFire` 0.0))
    (if (and (== (`self.CrFired`) 0) (>= (`self.CrT`) 0.9))
      (set `self.CrFired` 1)
      (`self.CreatureFire` -14.0))
    (if (>= (`self.CrT`) 1.9)
      (`self.CreatureEnd`)))
  (if (== (`self.Move`) 5)
    (if (and (== (`self.CrFired`) 1) (>= (`self.CrT`) 1.0))
      (`self.K2_SetActorLocation` (+ (`%(m)s.VLerp` (`self.CrFrom`) (`self.CrTo`) _u) %(arc)s) false true)
      (set `self.CrPitch` (select `bool` (`self.Quad`) :`false` 0.0 :`true` (* 22.0 (- 1.0 (* 2.0 _u)))))
      %(face)s
      (if (>= _u 1.0)
        (set `self.CrFired` 2)
        %(spark_spot)s
        (`GameplayStatics.PlaySoundAtLocation` "/Game/Audio/S_DroneExplosion.S_DroneExplosion" (`self.MoveSpot`) (struct) 0.5 1.4)
        (if (< (`%(m)s.VSize` (`%(m)s.MakeVector` (- (.x _her) (.x (`self.MoveSpot`))) (- (.y _her) (.y (`self.MoveSpot`))))) 300.0)
          (`self.DroneHit`))))
    (if (and (== (`self.CrFired`) 0) (>= (`self.CrT`) 1.0))
      (set `self.CrFired` 1)
      (set `self.CrYaw` _along)
      (set `self.CrFrom` %(loc)s)
      (set `self.CrTo` (+ (- (`self.MoveSpot`) (* (`self.MoveDir`) (+ (`self.HalfLen`) 60.0))) %(drop)s))
      (set `self.CrHigh` (`%(m)s.FClamp` (* 0.3 (`%(m)s.VSize` (- (`self.CrTo`) (`self.CrFrom`)))) 120.0 350.0)))
    (if (>= (`self.CrT`) 2.2)
      (`self.CreatureEnd`))))""" % dict(
        she=SHE, her=HER, m=M, loc=LOC, face=FACE,
        turn=turn_to('(select `bool` (or (== (`self.Move`) 3) (== (`self.Move`) 4)) :`false` _along :`true` (`self.CrAimYaw`))', 'Dt'),
        spark_here=SPARK % LOC, spark_spot=SPARK % '(`self.MoveSpot`)',
        arc=VEC % ('0.0', '0.0', '(* (* 4.0 (`self.CrHigh`)) (* _u (- 1.0 _u)))'), drop=VEC % ('0.0', '0.0', '(`self.FootDrop`)')))


def think():
    room = ('(or (<= (.x (`self.RoomMax`)) (.x (`self.RoomMin`))) (and (and (> (.x _her) (.x (`self.RoomMin`))) (< (.x _her) (.x (`self.RoomMax`)))) '
            '(and (> (.y _her) (.y (`self.RoomMin`))) (< (.y _her) (.y (`self.RoomMax`))))))')
    close = '(select `bool` (== _k 0) :`false` (select `bool` (== _k 1) :`false` 5 :`true` 2) :`true` 1)'
    far = '(select `bool` (== _k 0) :`false` (select `bool` (and (== _k 2) (< _dist 900.0)) :`false` 4 :`true` 5) :`true` 3)'
    g.write(D, 'CreatureThink', """(fn `CreatureThink`
  (params (DeltaSeconds :type "Float (double-precision)"))
  (bind _dt (`%(m)s.FMin` DeltaSeconds 0.1))
  (if (not (`self.HomeSet`))
    (`self.CreatureSetup`))
  %(she)s
  (bind _loc %(loc)s)
  (bind _her %(her)s)
  (bind _dist (`self.GetDistanceTo` _asbp_physis))
  (bind _flat (`%(m)s.VSize` (`%(m)s.MakeVector` (- (.x _her) (.x _loc)) (- (.y _her) (.y _loc)))))
  (bind _sees (`Controller.LineOfSightTo` (`GameplayStatics.GetPlayerController` 0) self (0.0 0.0 0.0) false))
  (bind _stunned (< %(now)s (`self.StunUntil`)))
  (bind _turn (`%(m)s.NormalizeAxis` (- (.yaw (`%(m)s.FindLookAtRotation` _loc _her)) (`self.CrYaw`))))
  (bind _speed (`self.Pace`))
  (bind _fwd (`%(m)s.GetForwardVector` %(flat)s))
  (bind _side (* (`%(m)s.MakeVector` (- (.y _fwd)) (.x _fwd)) (select `bool` (> (`%(m)s.Sin` (* (`self.Phase`) 0.7)) 0.0) :`false` -1.0 :`true` 1.0)))
  (bind _k (mod (+ (`self.MoveCount`) 1) 3))
  (bind _due (and (== (mod (+ (`self.MoveCount`) 1) 4) 0) (and (> (`self.CastKind`) 0) (< _dist (`self.CastRange`)))))
  (bind _kind (select `bool` (> (`self.ForceMove`) 0) :`false` (select `bool` _due :`false` (select `bool` (< _flat (* 1.25 (`self.Reach`))) :`false` %(far)s :`true` %(close)s) :`true` 6) :`true` (`self.ForceMove`)))
  (set `self.InRoom` %(room)s)
  (set `self.Blocked` false)
  (set `self.Holding` false)
  (set `self.Phase` (+ (`self.Phase`) _dt))
  (set `self.Cooldown` (- (`self.Cooldown`) _dt))
  (if (and (not (`self.InRoom`)) (< (`self.Cooldown`) 1.2))
    (set `self.Cooldown` 1.2))
  (if (not (`self.Static`))
    (`self.DroneWard` _dt _dist))
  (if (and (< %(now)s (`self.PoolUntil`)) (and (>= %(now)s (`self.PoolNext`)) (< (`%(m)s.VSize` (`%(m)s.MakeVector` (- (.x _her) (.x (`self.PoolSpot`))) (- (.y _her) (.y (`self.PoolSpot`))))) 300.0)))
    (set `self.PoolNext` (+ %(now)s 1.0))
    (`@P.PhysisElement` _asbp_physis 5 (.x (`self.PoolSpot`)) (.y (`self.PoolSpot`))))
  (if (`self.Static`)
    (`self.CreaturePlay` 0 1.0 true)
    (elif _stunned
      (if (> (`self.Move`) 0)
        (set `self.Move` 0)
        (set `self.Warned` false))
      (`self.CreaturePlay` 2 1.0 true)
      (`self.CreatureGround` _dt)
      (elif (> (`self.Move`) 0)
        (`self.CreatureAct` _dt)
        (if (not (and (== (`self.Move`) 5) (== (`self.CrFired`) 1)))
          (`self.CreatureGround` _dt))
        (elif (and (and (< _dist 1800.0) _sees) (`self.InRoom`))
          %(turn)s
          (if (and (> _flat (* 0.85 (`self.Reach`))) (< (`%(m)s.Abs` _turn) 70.0))
            (`self.CreatureStep` _fwd (* _dt _speed))
            (if (`self.Blocked`)
              (`self.CreatureStep` _side (* _dt (* 0.6 _speed))))
            (`self.CreaturePlay` 1 (/ _speed (`self.WalkSpeed`)) true)
            (elif (< _flat (* 0.5 (`self.Reach`)))
              (`self.CreatureStep` (* _fwd -1.0) (* _dt (* 0.5 _speed)))
              (`self.CreaturePlay` 1 (/ (* -0.5 _speed) (`self.WalkSpeed`)) true)
              (elif (> (`%(m)s.Abs` _turn) 25.0)
                (`self.CreaturePlay` 1 0.6 true)
                (else
                  (set `self.Holding` true)
                  (`self.CreaturePlay` 0 1.0 true)))))
          (if (and (and (<= (`self.Cooldown`) 0.0) (< _dist 1500.0)) (or (< (`%(m)s.Abs` _turn) 30.0) (or (== _kind 2) (== _kind 5))))
            (`self.CreatureBegin` _kind)
            (set `self.MoveCount` (+ (`self.MoveCount`) 1)))
          (`self.CreatureGround` _dt)
          (else
            (if (> (`%(m)s.VSize` (`%(m)s.MakeVector` (- (.x (`self.Home`)) (.x _loc)) (- (.y (`self.Home`)) (.y _loc)))) 150.0)
              %(home)s
              (`self.CreatureStep` _fwd (* _dt (* 0.7 _speed)))
              (if (`self.Blocked`)
                (`self.CreatureStep` _side (* _dt (* 0.6 _speed))))
              (`self.CreaturePlay` 1 (/ (* 0.7 _speed) (`self.WalkSpeed`)) true)
              (else
                (`self.CreaturePlay` 0 1.0 true)))
            (`self.CreatureGround` _dt)))))))""" % dict(
        m=M, she=SHE, loc=LOC, her=HER, now=NOW, quick=QUICK, flat=ROT % ('0.0', '(`self.CrYaw`)'), room=room, close=close, far=far,
        turn=turn_to('(.yaw (`%s.FindLookAtRotation` _loc _her))' % M, '_dt'),
        home=turn_to('(.yaw (`%s.FindLookAtRotation` _loc (`self.Home`)))' % M, '_dt')))


MAKE_FX = r"""
import unreal
lib = unreal.EditorAssetLibrary
src, dst = '%(B)sBP_EnemyTell', '%(B)s%(F)s'
if not lib.does_asset_exist(dst):
    lib.duplicate_asset(src, dst)
bp = unreal.load_asset(dst)
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
    part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle))
    if isinstance(part, unreal.StaticMeshComponent):
        part.set_editor_property('static_mesh', unreal.load_asset('/Game/Monsters/SM_FX_Puffs'))
        part.set_material(0, unreal.load_asset('/Game/Monsters/MI_FX_Flame'))
        part.set_collision_profile_name('NoCollision')
        part.set_editor_property('cast_shadow', False)
        part.set_editor_property('bounds_scale', 4.0)
"""
# element: its material, and the numbers that differ for a blow from those of the cloud a creature wears (the worn mist of ice and of wind is
# thin air, and a worn bolt is lit one time in six: a blow has to be seen). Fire is the mesh's own material.
FX_LOOKS = {2: ('MI_FX_Mist_Ice', {'Bright': 1.3}), 3: ('MI_FX_Bolt', {'Twinkle': 1.0, 'Bright': 30.0}), 4: ('MI_FX_Mist_Wind', {'Bright': 0.8}),
            5: ('MI_FX_Mist_Dark', {}), 6: ('MI_FX_Glow_Light', {'Bright': 2.5})}


def fx():
    """BP_ElementFX: the creatures' cloud mesh in one element's material, at the size it is spawned with, for Life
    seconds: it swells in over a tenth of a second and shrinks out over the last fifth. A creature dresses it as it
    spawns it (Dress); one that a sequence spawned (the trailer: Life and Element come with its template) dresses
    itself on its first tick, at the size its template names (Born)."""
    ok, value = g.python(MAKE_FX % {'B': g.B, 'F': FX})
    print('made', FX, 'ok' if ok else 'FAILED %s' % value, flush=True)
    if not ok:
        g.FAILED.append('make ' + FX)
        return
    for name, kind in (('Life', 'float'), ('Age', 'float'), ('Element', 'int'), ('Size', 'Vector'), ('Born', 'Vector'), ('Dressed', 'bool')):
        g.var(FX, name, kind)
    for name in ('Life', 'Element', 'Born'):     # a sequence that spawns one sets these on its template: they must be editable on instances
        g.call(g.BPT, 'SetVariableInstanceEditable', {'blueprint': {'refPath': g.ref(FX)}, 'variableName': name, 'bInstanceEditable': True})
    g.shell(FX, 'Dress')
    looks = '\n  '.join('(if (== Kind %d)\n    (`PrimitiveComponent.SetMaterial` (`self.Shape`) 0 "/Game/Monsters/%s.%s")%s)' % (
        k, v, v, ''.join('\n    (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Shape`) "%s" %s)' % (name, value) for name, value in numbers.items()))
        for k, (v, numbers) in FX_LOOKS.items())
    g.write(FX, 'Dress', """(fn `Dress`
  (params (Kind :type Integer))
  (set `self.Dressed` true)
  (set `self.Element` Kind)
  (if (> (`%s.VSize` (`self.Born`)) 0.0)
    (`self.SetActorScale3D` (`self.Born`)))
  (set `self.Size` (`self.GetActorScale3D`))
  (`self.SetActorScale3D` (* (`self.Size`) 0.05))
  %s)""" % (M, looks))
    g.write(FX, 'EventGraph', """(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (if (not (`self.Dressed`))
    (`self.Dress` (`self.Element`)))
  (set `self.Age` (+ (`self.Age`) DeltaSeconds))
  (`self.SetActorScale3D` (* (`self.Size`) (`%(m)s.FClamp` (`%(m)s.FMin` (/ (`self.Age`) 0.12) (/ (- (`self.Life`) (`self.Age`)) 0.2)) 0.05 1.0)))
  (if (>= (`self.Age`) (`self.Life`))
    (`self.K2_DestroyActor`)))""" % dict(m=M))
    g.comp(FX)
    g.save(FX)


def cast():
    disc = '(`self.DroneTell` %s 0.0 0.0 ' + VEC % ('%s', '%s', '0.04') + ' %s)'
    lane = '(`self.DroneTell` (+ _low (* %s %s)) 90.0 %s ' + VEC % ('0.12', '%s', '%s') + ' Warn)'
    up6 = VEC % ('0.0', '0.0', '6.0')
    sound = '(`GameplayStatics.PlaySoundAtLocation` "%s" %s (struct) %s %s)'
    g.write(D, 'CreatureFX', """(fn `CreatureFX`
  (params (Spot :type "Vector Structure") (Size :type "Vector Structure") (Yaw :type "Float (double-precision)") (Life :type "Float (double-precision)"))
  (bind _fx (`|SpawnActorFromClass` "@B%(f)s.%(f)s_C" (`%(m)s.MakeTransform` Spot %(rot)s Size) "AlwaysSpawn" "MultiplyWithRoot" null null))
  (set `@B%(f)s.Life` Life _fx)
  (`@B%(f)s.Dress` _fx (`self.Element`)))""" % dict(f=FX, m=M, rot=ROT % ('0.0', 'Yaw')))
    g.write(D, 'CreatureStrike', """(fn `CreatureStrike`
  (params (Spot :type "Vector Structure") (Radius :type "Float (double-precision)") (Size :type "Vector Structure") (Life :type "Float (double-precision)"))
  %(she)s
  (bind _her %(her)s)
  (`self.CreatureFX` (+ Spot %(stand)s) Size 0.0 Life)
  %(spark)s
  (if (and (not (`self.CastHit`)) (and (< (`%(m)s.VSize` (`%(m)s.MakeVector` (- (.x _her) (.x Spot)) (- (.y _her) (.y Spot)))) Radius) (< (`%(m)s.Abs` (- (- (.z _her) 86.0) (.z Spot))) 250.0)))
    (set `self.CastHit` true)
    (`self.DroneHit`)))""" % dict(she=SHE, her=HER, m=M, stand=VEC % ('0.0', '0.0', '(* 100.0 (.z Size))'), spark=SPARK % 'Spot'))
    ring = ''.join('\n    ' + disc % ('(+ (+ (`self.MoveSpot`) %s) (* %s 420.0))' % (up6, FWD % ('(+ _yaw %.1f)' % a)), '4.0', '4.0', 'Warn') for a in (45.0, 135.0, 225.0, 315.0))
    g.write(D, 'CreatureCastBegin', """(fn `CreatureCastBegin`
  (params (Warn :type "Float (double-precision)"))
  (bind _loc %(loc)s)
  (bind _feet (- (.z _loc) (`self.FootDrop`)))
  (bind _yaw (.yaw (`%(m)s.MakeRotFromX` (`self.MoveDir`))))
  (bind _low %(low)s)
  (if (== (`self.CastKind`) 1)
    %(roar)s
    %(fan0)s
    %(fan1)s
    %(fan2)s)
  (if (== (`self.CastKind`) 2)
    (set `self.CastA` (+ (`self.MoveSpot`) %(up6)s))
    %(mark_a)s)
  (if (== (`self.CastKind`) 3)
    %(gale)s)
  (if (== (`self.CastKind`) 4)
    %(frost)s)
  (if (== (`self.CastKind`) 5)
    %(pool)s)
  (if (== (`self.CastKind`) 6)
    %(mid)s%(ring)s)
  (if (== (`self.CastKind`) 7)
    %(rift)s))""" % dict(
        loc=LOC, m=M, up6=up6, low=VEC % ('(.x _loc)', '(.y _loc)', '(+ _feet 60.0)'),
        roar=sound % ('/Game/Center/Audio/S_Sentinel_Roar.S_Sentinel_Roar', '_loc', '0.7', '1.1'),
        fan0=lane % ('(`self.MoveDir`)', '450.0', '_yaw', '1.6', '9.0'),
        fan1=lane % (FWD % '(+ _yaw 18.0)', '450.0', '(+ _yaw 18.0)', '1.6', '9.0'),
        fan2=lane % (FWD % '(- _yaw 18.0)', '450.0', '(- _yaw 18.0)', '1.6', '9.0'),
        mark_a=disc % ('(`self.CastA`)', '5.2', '5.2', 'Warn'),
        gale=lane % ('(`self.MoveDir`)', '600.0', '_yaw', '3.4', '12.0'),
        frost=disc % (VEC % ('(.x _loc)', '(.y _loc)', '(+ _feet 6.0)'), '16.0', '16.0', 'Warn'),
        pool=disc % ('(+ (`self.MoveSpot`) %s)' % up6, '6.0', '6.0', 'Warn'),
        mid=disc % ('(+ (`self.MoveSpot`) %s)' % up6, '4.0', '4.0', 'Warn'), ring=ring,
        rift=lane % ('(`self.MoveDir`)', '500.0', '_yaw', '2.4', '10.0')))
    pillar = VEC % ('1.6', '1.6', '4.5')
    pillars = ''.join('\n      (`self.CreatureStrike` (+ (`self.MoveSpot`) (* %s 420.0)) 200.0 %s 0.8)' % (FWD % ('(+ _yaw %.1f)' % a), pillar) for a in (45.0, 135.0, 225.0, 315.0))
    bolt = VEC % ('0.7', '0.7', '9.0')
    thunder = sound % ('/Game/Aithra/Audio/S_Thunder.S_Thunder', '%s', '0.8', '1.25')
    mark = disc % ('%s', '5.2', '5.2', '(/ 1.0 (`self.CrRate`))')
    g.write(D, 'CreatureCast', """(fn `CreatureCast`
  (params (Dt :type "Float (double-precision)"))
  %(she)s
  (bind _loc %(loc)s)
  (bind _her %(her)s)
  (bind _t (`self.CrT`))
  (bind _feet (- (.z _loc) (`self.FootDrop`)))
  (bind _ground %(ground)s)
  (bind _under %(under)s)
  (bind _yaw (.yaw (`%(m)s.MakeRotFromX` (`self.MoveDir`))))
  (bind _off (`%(m)s.MakeVector` (- (.x _her) (.x _loc)) (- (.y _her) (.y _loc))))
  (bind _dir %(dir)s)
  (bind _along (`%(m)s.Dot_VectorVector` _off _dir))
  (bind _aside (`%(m)s.Abs` (`%(m)s.Dot_VectorVector` _off (`%(m)s.MakeVector` (- (.y _dir)) (.x _dir)))))
  (bind _lane (`%(m)s.Dot_VectorVector` _off (`self.MoveDir`)))
  (bind _wide (`%(m)s.Abs` (`%(m)s.Dot_VectorVector` _off (`%(m)s.MakeVector` (- (.y (`self.MoveDir`))) (.x (`self.MoveDir`))))))
  (bind _level (< (`%(m)s.Abs` (- (.z _her) (.z _loc))) 260.0))
  (bind _front (+ (`self.HalfLen`) (* 1500.0 (- _t 1.0))))
  (if (and (== (`self.CastKind`) 1) (and (>= _t 1.0) (< _t 2.0)))
    (set `self.CrYaw` (+ (`self.CrYaw`) (`%(m)s.FClamp` (`%(m)s.NormalizeAxis` (- (.yaw (`%(m)s.FindLookAtRotation` _loc _her)) (`self.CrYaw`))) (* Dt -30.0) (* Dt 30.0))))
    (if (>= _t (`self.CastNext`))
      (if (== (`self.CrFired`) 0)
        %(burn)s)
      (set `self.CrFired` 1)
      (set `self.CastNext` (+ _t 0.1))
      (`self.CreatureFX` (+ %(mouth)s (* _dir (+ (`self.HalfLen`) 330.0))) %(flame)s (`self.CrYaw`) 0.4))
    (if (and (not (`self.CastHit`)) (and _level (and (and (> _along (* 0.5 (`self.HalfLen`))) (< _along (+ (`self.HalfLen`) 700.0))) (< _aside (+ 60.0 (* 0.36 _along))))))
      (set `self.CastHit` true)
      (`self.DroneHit`)))
  (if (== (`self.CastKind`) 2)
    (if (and (== (`self.CrFired`) 3) (>= _t 2.0))
      (set `self.CrFired` 4)
      %(thunder_c)s
      (`self.CreatureStrike` (`self.CastC`) 260.0 %(bolt)s 0.5))
    (if (and (== (`self.CrFired`) 2) (>= _t 1.5))
      (set `self.CrFired` 3)
      %(thunder_b)s
      (`self.CreatureStrike` (`self.CastB`) 260.0 %(bolt)s 0.5))
    (if (and (== (`self.CrFired`) 1) (>= _t 1.0))
      (set `self.CrFired` 2)
      (set `self.CastC` _under)
      %(mark_c)s
      %(thunder_a)s
      (`self.CreatureStrike` (`self.CastA`) 260.0 %(bolt)s 0.5))
    (if (and (== (`self.CrFired`) 0) (>= _t 0.5))
      (set `self.CrFired` 1)
      (set `self.CastB` _under)
      %(mark_b)s))
  (if (and (== (`self.CastKind`) 3) (and (>= _t 1.0) (< _t 1.8)))
    (if (>= _t (`self.CastNext`))
      (if (== (`self.CrFired`) 0)
        %(whoosh)s)
      (set `self.CrFired` 1)
      (set `self.CastNext` (+ _t 0.08))
      (`self.CreatureFX` (+ %(chest)s (* (`self.MoveDir`) _front)) %(gust)s _yaw 0.3))
    (if (and (not (`self.CastHit`)) (and _level (and (and (> _lane (- _front 220.0)) (< _lane (+ _front 120.0))) (< _wide 190.0))))
      (set `self.CastHit` true)
      (`self.DroneHit`)))
  (if (and (== (`self.CastKind`) 4) (and (== (`self.CrFired`) 0) (>= _t 1.0)))
    (set `self.CrFired` 1)
    %(crack)s
    (`self.CreatureStrike` _ground 800.0 %(sheet)s 1.4))
  (if (and (== (`self.CastKind`) 5) (and (== (`self.CrFired`) 0) (>= _t 1.0)))
    (set `self.CrFired` 1)
    (set `self.PoolSpot` (`self.MoveSpot`))
    (set `self.PoolUntil` (+ %(now)s 4.5))
    (set `self.PoolNext` (+ %(now)s 1.0))
    %(splash)s
    (`self.CreatureStrike` (`self.MoveSpot`) 300.0 %(pool)s 4.5))
  (if (and (== (`self.CastKind`) 6) (and (== (`self.CrFired`) 0) (>= _t 1.0)))
    (set `self.CrFired` 1)
    %(chime)s
    (`self.CreatureStrike` (`self.MoveSpot`) 200.0 %(pillar)s 0.8)%(pillars)s)
  (if (and (== (`self.CastKind`) 7) (and (< (`self.CrFired`) 5) (>= _t (+ 1.0 (* 0.13 (`%(m)s.Conv_IntToDouble` (`self.CrFired`)))))))
    %(burst)s
    (`self.CreatureStrike` (+ _ground (* (`self.MoveDir`) (+ (+ (`self.HalfLen`) 200.0) (* 190.0 (`%(m)s.Conv_IntToDouble` (`self.CrFired`)))))) 180.0 %(spout)s 0.7)
    (set `self.CrFired` (+ (`self.CrFired`) 1))))""" % dict(
        she=SHE, loc=LOC, her=HER, m=M, now=NOW,
        ground=VEC % ('(.x _loc)', '(.y _loc)', '_feet'), under=VEC % ('(.x _her)', '(.y _her)', '(- (.z _her) 80.0)'),
        dir=FWD % '(`self.CrYaw`)', mouth=VEC % ('(.x _loc)', '(.y _loc)', '(+ _feet (* 0.9 (`self.FootDrop`)))'),
        chest=VEC % ('(.x _loc)', '(.y _loc)', '(+ _feet 110.0)'),
        flame=VEC % ('3.3', '1.4', '1.1'), gust=VEC % ('1.2', '1.7', '1.1'), bolt=bolt, sheet=VEC % ('8.0', '8.0', '1.0'), pool=VEC % ('3.2', '3.2', '1.0'),
        pillar=pillar, pillars=pillars, spout=VEC % ('1.5', '1.5', '2.4'),
        burn=sound % ('/Game/Audio/S_PlasmaBurn.S_PlasmaBurn', '_loc', '1.0', '0.8'),
        whoosh=sound % ('/Game/Audio/S_SwordSwing3.S_SwordSwing3', '_loc', '1.0', '0.5'),
        crack=sound % ('/Game/Audio/S_Explosion2.S_Explosion2', '_loc', '0.9', '0.6'),
        splash=sound % ('/Game/Center/Audio/S_Splash.S_Splash', '(`self.MoveSpot`)', '1.0', '0.7'),
        chime=sound % ('/Game/Audio/S_ChargedShot.S_ChargedShot', '(`self.MoveSpot`)', '0.9', '0.8'),
        burst=sound % ('/Game/Audio/S_Explosion3.S_Explosion3', '_loc', '0.5', '0.7'),
        thunder_a=thunder % '(`self.CastA`)', thunder_b=thunder % '(`self.CastB`)', thunder_c=thunder % '(`self.CastC`)',
        mark_b=mark % '(`self.CastB`)', mark_c=mark % '(`self.CastC`)'))


def leftovers():
    """TakeHit, the death of any enemy: it destroyed what was attached to it in one pass over a list that is read
    again at every step, so every second thing was skipped, and a dead monster left one of its clouds hanging in the
    air for good (seen 2026-11-28: the Gloom Toad's tag and one cloud gone, the other cloud still there). Three
    passes clear up to seven attached things; a monster has at most four."""
    loop = "        (for _array_element (`self.GetAttachedActors` true)\n          (`self.K2_DestroyActor` _array_element))\n"
    g.patch(D, 'TakeHit', [(loop, loop + loop.replace('_array_element', '_again') + loop.replace('_array_element', '_last'))], '_array_element_2')


def tick():
    g.patch(D, 'EventGraph', [('  (`self.DroneThink` DeltaSeconds))', """  (if (== (`self.Footing`) 0)
    (set `self.Footing` (select `bool` %s :`false` 1 :`true` 2)))
  (if (== (`self.Footing`) 2)
    (`self.CreatureThink` DeltaSeconds)
    (else
      (`self.DroneThink` DeltaSeconds))))""" % MONSTER)], 'CreatureThink')


def main():
    if 'clips' in g.ARGS:
        setup()
    else:
        variables()
        fx()
        for name in ('CreatureSetup', 'CreaturePlay', 'CreatureEnd', 'CreatureFire', 'CreatureStep', 'CreatureGround', 'CreatureFX', 'CreatureStrike',
                     'CreatureCastBegin', 'CreatureCast', 'CreatureBegin', 'CreatureAct', 'CreatureThink'):
            g.shell(D, name)
        play()
        ground()
        setup()
        cast()
        begin()
        act()
        think()
        tick()
        leftovers()
    g.comp(D)
    g.save(D)
    print('FAILED', g.FAILED) if g.FAILED else print('done')


if __name__ == '__main__':
    main()
