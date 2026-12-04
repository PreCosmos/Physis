"""Smooth animation for Physis (2026-11-21). Run from the project folder with the editor open and not in Play, after
smooth_abp.py has given Physis_ABP_Unarmed its Armed, Sitting, Swimming and SwimBlend branches:
    python3 Tools/blueprint_logic/smooth_logic.py [physis] [swim] [npc] [--dry]

physis  BP_Physis: the weapon switch no longer swaps the animation Blueprint, Sit With and standing no longer switch
        the animation mode (both snapped the pose in one frame); PhysisFeelTick hands GunEquipped and Sitting to the
        animation Blueprint, which blends; the lock-on turns her toward the target instead of snapping.
swim    BP_SwimDirector: sets Swimming and SwimBlend on the animation Blueprint instead of playing the swim blend
        space in single-node mode.
npc     BP_NPC: people who need not stay in place walk about near where they were placed (after
        Tools/smooth/npc_walk_abp.py has made ABP_NPC_Walk). ROAMERS below says who and how far.
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import grove_logic as gl  # noqa: E402

ABP = '/Game/Characters/Physis/Animations/AnimBP/Physis_ABP_Unarmed'
ANIM = '(cast `%s` (`SkeletalMeshComponent.GetAnimInstance` %%s))' % ABP


def once(bp, scope, swaps, marker=None):
    """gl.patch, but a graph that no longer holds the old text (a rerun of a removal) is left alone."""
    code = gl.read(bp, scope)
    if code is not None and all(gl.expand(old) not in code for old, _ in swaps):
        print(bp, scope, 'already has it', flush=True)
        return True
    return gl.patch(bp, scope, swaps, marker or 'NO_MARKER')


def physis():
    once('BP_Physis', 'PhysisSwitchWeapon', [(
        """    (if _gunequipped
      (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Body`) "/Game/Characters/Physis/Animations/AnimBP/Physis_ABP_Pistol.Physis_ABP_Pistol_C")
      (`AnimInstance.Montage_Play` (`SkeletalMeshComponent.GetAnimInstance` (`self.Body`)) "/Game/Characters/Physis/Animations/Katana/Montages/AM_Physis_Pistol_Equip.AM_Physis_Pistol_Equip" 1.6 "MontageLength" 0.0 true)
      (else
        (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Body`) "/Game/Characters/Physis/Animations/AnimBP/Physis_ABP_Unarmed.Physis_ABP_Unarmed_C")))""",
        """    (if _gunequipped
      (`AnimInstance.Montage_Play` (`SkeletalMeshComponent.GetAnimInstance` (`self.Body`)) "/Game/Characters/Physis/Animations/Katana/Montages/AM_Physis_Pistol_Equip.AM_Physis_Pistol_Equip" 1.6 "MontageLength" 0.0 true))""")],
        'NO_MARKER_SWITCH')
    once('BP_Physis', 'PhysisFeelTick', [(
        "  (`self.PhysisDuck`)",
        "  (`self.PhysisDuck`)\n  (bind _pose %s)\n  (set `%s.Armed` (`self.GunEquipped`) _pose)\n  (set `%s.Sitting` (`self.Sitting`) _pose)"
        % (ANIM % '(`self.Body`)', ABP, ABP))], 'Physis_ABP_Unarmed.Armed')
    once('BP_Physis', 'PhysisSitWith', [(
        """      (`SkeletalMeshComponent.PlayAnimation` (`self.Body`) "/Game/Characters/Physis/Animations/A_Physis_GetUp.A_Physis_GetUp" false)
      (`SkeletalMeshComponent.SetPosition` (`self.Body`) 14.1 false)
      (`SkeletalMeshComponent.SetPlayRate` (`self.Body`) 0.0)
""",
        "      (`AnimInstance.Montage_Stop` (`SkeletalMeshComponent.GetAnimInstance` (`self.Body`)) 0.25 null)\n")],
        'Montage_Stop')
    once('BP_Physis', 'PhysisStand', [(
        "    (`SkeletalMeshComponent.SetAnimationMode` (`self.Body`) \"AnimationBlueprint\" true)\n", "")], 'NO_MARKER_STAND')
    once('BP_Physis', 'PhysisLockTick', [(
        "(`self.K2_SetActorRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`KismetMathLibrary.FindLookAtRotation` (`self.K2_GetActorLocation`) _returnvalue))))",
        "(`self.K2_SetActorRotation` (`KismetMathLibrary.RInterpTo` (`self.K2_GetActorRotation`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`KismetMathLibrary.FindLookAtRotation` (`self.K2_GetActorLocation`) _returnvalue))) DeltaSeconds 14.0))")],
        'RInterpTo` (`self.K2_GetActorRotation`)')
    gl.comp('BP_Physis')
    gl.save('BP_Physis')


def swim():
    pose = ANIM % '_body'
    once('BP_SwimDirector', 'EventGraph', [
        ("(`SkeletalMeshComponent.SetAnimationMode` _body \"AnimationBlueprint\" true)", "(set `%s.Swimming` false %s)" % (ABP, pose)),
        ("(`SkeletalMeshComponent.PlayAnimation` _body \"/Game/Characters/Physis/Animations/BS_Physis_Swim.BS_Physis_Swim\" true)", "(set `%s.Swimming` true %s)" % (ABP, pose)),
        ("""    (bind _asanim_single_node_instance (cast `AnimSingleNodeInstance` (`SkeletalMeshComponent.GetAnimInstance` _body)))
    (`AnimSingleNodeInstance.SetBlendSpacePosition` _asanim_single_node_instance (`KismetMathLibrary.MakeVector` (* 100.0 (* (* (`self.Blend`) (`self.Blend`)) (- 3.0 (* 2.0 (`self.Blend`)))))))""",
         "    (set `%s.SwimBlend` (* 100.0 (* (* (`self.Blend`) (`self.Blend`)) (- 3.0 (* 2.0 (`self.Blend`))))) %s)" % (ABP, pose)),
    ], 'Physis_ABP_Unarmed.Swimming')
    gl.comp('BP_SwimDirector')
    gl.save('BP_SwimDirector')


# ---------------------------------------------------------------- roaming people (BP_NPC)

WALK = '/Game/Characters/Physis/Animations/AnimBP/ABP_NPC_Walk'
# Who roams, and how far from where they were placed (cm): ,<level>/<Key>=<radius>, ... Everyone else stays: people at
# a post (a stall, a gate, a console, the quiet table), and every sculpted figure (robots, First Ones, the Mecha),
# which has no rig to walk with. The two Lightforms drift. A placed BP_NPC's own Roam, when above 0, wins.
ROAMERS = {
    'L_Conclave': {'Orsolya': 320, 'OrsolyaThanks': 320, 'Kairos': 200, 'KairosSpire': 200, 'KairosDone': 200,
                   'Petra': 200, 'PetraThanks': 200, 'Tamsin': 350, 'TamsinThanks': 350, 'Marek': 300, 'Ama': 250,
                   'Iriel': 220, 'IrielBase': 220, 'IrielCrown': 150, 'Wisp': 150,
                   'Halden': 200, 'HaldenThanks': 200, 'Ilex': 250, 'IlexThanks': 250},
    'L_Grove': {'Voss': 260, 'Thessaly': 250, 'ThessalyLink': 250, 'ThessalyDone': 250},
    'L_Arche': {'Aeon': 150, 'AeonWeave': 150, 'AeonDone': 150, 'Ilun': 180, 'IlunThanks': 180, 'Oreth': 200, 'OrethThanks': 200,
                'Sael': 200, 'SaelThanks': 200, 'Maruth': 180, 'Thessin': 200, 'Vael': 200, 'Corun': 200, 'Halae': 200, 'Imreth': 200,
                'Sova': 200, 'Deluin': 200, 'Arath': 200, 'Nemi': 200},
    'L_Halcyon': {'KairosH': 280, 'KairosRead': 280, 'KairosDone': 280, 'PetraH': 280, 'PetraHThanks': 280, 'Marr': 220,
                  'Ledger': 220, 'LedgerThanks': 220},
    'L_Hesper': {'AeonH': 150, 'AeonNote': 150, 'AeonDone': 150, 'Liss': 200, 'LissThanks': 200, 'Tavor': 200, 'TavorThanks': 200,
                 'Anwe': 200, 'AnweThanks': 200, 'Vaelun': 180},
    'L_Morrow': {'CorinH': 280, 'CorinThanks': 280, 'Maren': 200, 'Pilgrim': 260, 'PilgrimThanks': 260},
    'L_Asteria': {'AeonA': 150, 'AeonThree': 150, 'AeonStars': 150, 'IthrilA': 200, 'IthrilThanks': 200, 'WendA': 200, 'WendThanks': 200,
                  'WendStars': 200, 'Caedra': 180},
    'L_Threshold': {'KairosT': 220, 'PetraT': 220, 'PetraThanks': 220, 'MarrDock': 160, 'MarenDock': 160,
                    'AeonT': 150, 'AeonWait': 150, 'Cassian': 200, 'LedgerT': 200, 'LedgerThanks': 200, 'VaelunDock': 160, 'CaedraDock': 160},
    'L_Ardent': {'MarrA': 280, 'MarrWait': 280, 'PetraA': 260, 'PetraLake': 260, 'CalderDone': 220, 'MarrKiln': 220},   # Tally stays: he is parked inside the station's platform, so every step is blocked
    'L_Fallow': {'MarenFallow': 260, 'MarenRecord': 260, 'MarenAfter': 260, 'CassianQuiet': 200},   # Cassian at the depot, Tiller and the horns stay
    'L_Eschatia': {'AeonWaitE': 220, 'AeonAfterE': 220, 'VaelunRecord': 200, 'VaelunAfter': 200, 'IoneSung': 240, 'SerithAfter': 200},   # Serith keeps her place on each terrace
    'L_Mneme': {'CassianWaitM': 200, 'MarenMneme': 240, 'VaelunMneme': 200, 'CassianStone': 240, 'MarenAfterM': 260, 'VaelunAfterM': 220, 'RothAfterM': 220, 'SerithAfterM': 220},
    'L_Aithra': {'VaelunAithra': 200, 'VaelunWait12': 200, 'NerisA': 200, 'NerisSky': 200, 'VaelunOpen': 180},   # Tirren stays (he is shown smaller than his rig); Sarel has no rig
}
# The sculpted figures that have a skinned twin in /Game/Figures (Tools/smooth/figure_rigs.py): a roaming BP_NPC whose
# Shape shows one of these wears SK_<name> on its Body instead, with ABP_<name>. Their order is BP_NPC.Figure (1..).
FIGURES = ['CP_Robot', 'CP_Mechanoid', 'GP_Thessaly', 'TP_Cassian', 'DP_Tally', 'AP_Aeon', 'AP_Serene0', 'AP_Serene1', 'AP_Serene2', 'AP_Vigil', 'YP_Caedra']
NOW = '(`KismetSystemLibrary.GetGameTimeInSeconds`)'
UP = '(`KismetMathLibrary.MakeVector` 0.0 0.0 %s)'
IGNORE = '(`|MakeArray` (`self.Person`) :!type "Actor Object Reference")'


def npc():
    for name, kind in (('Roam', 'float'), ('RoamPlan', 'string'), ('Home', 'Vector'), ('Goal', 'Vector'),
                       ('Walking', 'bool'), ('Moving', 'bool'), ('Posed', 'bool'), ('WasShown', 'bool'),
                       ('WaitUntil', 'float'), ('WalkUntil', 'float'), ('SeenAt', 'float'), ('Pace', 'float'),
                       ('Speed', 'float'), ('FaceYaw', 'float'), ('Figure', 'int'), ('Gait', 'float'),
                       ('Legs', 'object:/Script/Engine.SkeletalMeshComponent'), ('Person', 'object:/Script/Engine.Actor')):
        gl.var('BP_NPC', name, kind, edit=name == 'Roam')
    for name in ('RoamBegin', 'RoamTick', 'RoamStep', 'RoamJoin', 'RoamFigure', 'RoamPose'):
        gl.shell('BP_NPC', name)
    gl.comp('BP_NPC')
    import json as _json
    speeds = {n: _json.loads((gl.ROOT / 'Art/Meshes/Figures/Rigged' / (n + '.json')).read_text())['speed'] for n in FIGURES}
    wear = '\n'.join("""    (:`SM_%(n)s`
      (`SkeletalMeshComponent.SetSkeletalMeshAsset` (`self.Body`) "/Game/Figures/SK_%(n)s.SK_%(n)s")
      (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Body`) "/Game/Figures/ABP_%(n)s.ABP_%(n)s_C")
      (set `self.Speed` %(speed).1f)
      (set `self.Figure` %(i)d))""" % {'n': n, 'i': i + 1, 'speed': speeds[n]} for i, n in enumerate(FIGURES))
    gl.write('BP_NPC', 'RoamFigure', """(fn `RoamFigure`
  (bind _shape (`self.Shape`))
  (switch `string` (`KismetSystemLibrary.GetObjectName` (`StaticMeshComponent.StaticMesh` _shape))
%s
    (:`Default`))
  (if (> (`self.Figure`) 0)
    (`SceneComponent.K2_SetRelativeTransform` (`self.Body`) (`SceneComponent.GetRelativeTransform` _shape) false false)
    (for _slot (range (`PrimitiveComponent.GetNumMaterials` _shape))
      (`PrimitiveComponent.SetMaterial` (`self.Body`) _slot (`PrimitiveComponent.GetMaterial` _shape _slot)))
    (`SceneComponent.SetVisibility` (`self.Body`) true false)
    (`SceneComponent.SetHiddenInGame` (`self.Body`) false false)
    (`SceneComponent.SetVisibility` _shape false false)
    (set `self.Legs` (`self.Body`))))""" % wear)
    cases = ["      (:`0`\n        (set `%s.Walking` (`self.Posed`) (cast `%s` (`SkeletalMeshComponent.GetAnimInstance` (`self.Legs`)))))" % (WALK, WALK)]
    cases += ["      (:`%d`\n        (set `/Game/Figures/ABP_%s.Walking` (`self.Posed`) (cast `/Game/Figures/ABP_%s` (`SkeletalMeshComponent.GetAnimInstance` (`self.Legs`)))))" % (i + 1, n, n)
              for i, n in enumerate(FIGURES)]
    gl.write('BP_NPC', 'RoamPose', """(fn `RoamPose`
  (`/Engine/EditorBlueprintResources/StandardMacros.IsValid` (`self.Legs`)
    (:`Is Valid`
      (switch `int` (`self.Figure`)
%s
        (:`Default`)))
    (:`Is Not Valid`)))""" % '\n'.join(cases))
    gl.write('BP_NPC', 'RoamJoin', """(fn `RoamJoin`
  (for _other (`GameplayStatics.GetAllActorsOfClass` "@BBP_NPC.BP_NPC_C")
    (bind _kin (cast `@BBP_NPC` _other))
    (if (and (and (!= _kin self) (> (`@BBP_NPC.Roam` _kin) 0.0)) (and (`KismetStringLibrary.EqualEqual_StrStr` (`@BBP_NPC.Speaker` _kin) (`self.Speaker`)) (and (< (- %(now)s (`@BBP_NPC.SeenAt` _kin)) 1.0) (< (`KismetMathLibrary.VSize` (- (`@BBP_NPC.Home` _kin) (`self.Home`))) 200.0))))
      (`self.K2_SetActorLocation` (`self.K2_GetActorLocation` _kin) false true)
      (`self.K2_SetActorRotation` (`self.K2_GetActorRotation` _kin) true)
      (set `self.FaceYaw` (`@BBP_NPC.FaceYaw` _kin))
      (set `self.Walking` false)
      (set `self.WaitUntil` (+ %(now)s (`KismetMathLibrary.RandomFloatInRange` 2.0 5.0))))))""" % {'now': NOW})
    gl.write('BP_NPC', 'RoamBegin', """(fn `RoamBegin`
  (set `self.FaceYaw` (`self.HomeYaw`))
  (set `self.Home` (`self.K2_GetActorLocation`))
  (bind _level (`GameplayStatics.GetCurrentLevelName` true))
  (if (<= (`self.Roam`) 0.0)
    (bind (_left _right _found) (`KismetStringLibrary.Split` (`self.RoamPlan`) (`KismetStringLibrary.Concat_StrStr` "," (`KismetStringLibrary.Concat_StrStr` _level (`KismetStringLibrary.Concat_StrStr` "/" (`KismetStringLibrary.Concat_StrStr` (`self.Key`) "="))))))
    (if _found
      (bind (_number _rest _ok) (`KismetStringLibrary.Split` _right ","))
      (set `self.Roam` (`KismetStringLibrary.Conv_StringToDouble` _number))))
  (if (> (`self.Roam`) 0.0)
    (set `self.Speed` 55.0)
    (set `self.WaitUntil` (+ %(now)s (`KismetMathLibrary.RandomFloatInRange` 2.0 8.0)))
    (bind _person (`ChildActorComponent.ChildActor` (`self.Look`)))
    (`/Engine/EditorBlueprintResources/StandardMacros.IsValid` _person
      (:`Is Valid`
        (set `self.Person` _person)
        (for _part (`Actor.K2_GetComponentsByClass` _person "/Script/Engine.SkeletalMeshComponent")
          (if (`KismetStringLibrary.EqualEqual_StrStr` (`KismetSystemLibrary.GetObjectName` _part) "Body")
            (set `self.Legs` (cast `SkeletalMeshComponent` _part))
            (set `self.Speed` (* 142.5 (.x (`SceneComponent.K2_GetComponentScale` (`self.Look`)))))
            (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Legs`) "%(walk)s.ABP_NPC_Walk_C"))))
      (:`Is Not Valid`
        (`self.RoamFigure`)))))""" % {'now': NOW, 'walk': WALK})
    gl.write('BP_NPC', 'RoamStep', """(fn `RoamStep`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind _loc (`self.K2_GetActorLocation`))
  (bind _there (`self.K2_GetActorLocation` (`GameplayStatics.GetPlayerPawn` 0)))
  (bind _away (`KismetMathLibrary.VSize` (- _there _loc)))
  (bind _goal (`self.Goal`))
  (bind _to (`KismetMathLibrary.MakeVector` (- (.x _goal) (.x _loc)) (- (.y _goal) (.y _loc)) 0.0))
  (bind _dist (`KismetMathLibrary.VSize` _to))
  (bind _dir (`KismetMathLibrary.Normal` _to))
  (set `self.Moving` false)
  (if (> _away 9000.0)
    (set `self.Walking` false)
    (elif (< _away (+ (`self.Reach`) 30.0))
      (set `self.Walking` false)
      (set `self.FaceYaw` (`KismetMathLibrary.DegAtan2` (- (.y _there) (.y _loc)) (- (.x _there) (.x _loc))))
      (if (< (`self.WaitUntil`) (+ %(now)s 2.0))
        (set `self.WaitUntil` (+ %(now)s 2.0)))
      (elif (`self.Walking`)
        (if (or (< _dist 20.0) (> %(now)s (`self.WalkUntil`)))
          (set `self.Walking` false)
          (set `self.WaitUntil` (+ %(now)s (`KismetMathLibrary.RandomFloatInRange` 3.0 9.0)))
          (else
            (set `self.FaceYaw` (`KismetMathLibrary.DegAtan2` (.y _dir) (.x _dir)))
            (if (< (`KismetMathLibrary.Abs` (.yaw (`KismetMathLibrary.NormalizedDeltaRotator` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.FaceYaw`)) (`self.K2_GetActorRotation`)))) 40.0)
              (bind _ahead (+ _loc (* _dir 45.0)))
              (bind (_ghit _gok) (`KismetSystemLibrary.LineTraceSingle` (+ _ahead %(up60)s) (- _ahead %(up80)s) "TraceTypeQuery1" false %(ignore)s))
              (bind (_g1 _g2 _g3 _g4 _ground) (`GameplayStatics.BreakHitResult` _ghit))
              (bind (_ohit _blocked) (`KismetSystemLibrary.SphereTraceSingle` (+ (+ _loc (* _dir 38.0)) %(up85)s) (+ (+ _loc (* _dir 90.0)) %(up85)s) 30.0 "TraceTypeQuery1" false %(ignore)s))
              (if (or (or (not _gok) _blocked) (or (> (`KismetMathLibrary.Abs` (- (.z _ground) (.z _loc))) 24.0) (> (`KismetMathLibrary.Abs` (- (.z _ground) (.z (`self.Home`)))) 140.0)))
                (set `self.Walking` false)
                (set `self.WaitUntil` (+ %(now)s (`KismetMathLibrary.RandomFloatInRange` 0.8 2.0)))
                (else
                  (set `self.Moving` true)
                  (set `self.Gait` (* (`self.Pace`) (`KismetMathLibrary.FClamp` (/ _dist 60.0) 0.3 1.0)))
                  (bind _new (+ _loc (* _dir (* (`self.Gait`) DeltaSeconds))))
                  (bind (_zhit _zok) (`KismetSystemLibrary.LineTraceSingle` (+ _new %(up50)s) (- _new %(up60)s) "TraceTypeQuery1" false %(ignore)s))
                  (bind (_z1 _z2 _z3 _z4 _floor) (`GameplayStatics.BreakHitResult` _zhit))
                  (`self.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` (.x _new) (.y _new) (select `bool` _zok :`false` (.z _loc) :`true` (`KismetMathLibrary.FInterpTo` (.z _loc) (.z _floor) DeltaSeconds 12.0))) false false))))))
        (elif (> %(now)s (`self.WaitUntil`))
          (set `self.Goal` (`KismetMathLibrary.MakeVector` (+ (.x (`self.Home`)) (* (`self.Roam`) (`KismetMathLibrary.RandomFloatInRange` -0.75 0.75))) (+ (.y (`self.Home`)) (* (`self.Roam`) (`KismetMathLibrary.RandomFloatInRange` -0.75 0.75))) (.z (`self.Home`))))
          (set `self.WalkUntil` (+ %(now)s 30.0))
          (set `self.Walking` true))))))""" % {'now': NOW, 'ignore': IGNORE, 'up50': UP % '50.0', 'up60': UP % '60.0', 'up80': UP % '80.0', 'up85': UP % '85.0'})
    gl.write('BP_NPC', 'RoamTick', """(fn `RoamTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (if (> (`self.Roam`) 0.0)
    (if (and (`self.Shown`) (not (`self.WasShown`)))
      (`self.RoamJoin`))
    (set `self.WasShown` (`self.Shown`))
    (if (`self.Shown`)
      (set `self.SeenAt` %(now)s)
      (if (`self.Talking`)
        (set `self.Walking` false)
        (set `self.Moving` false)
        (else
          (`self.RoamStep` DeltaSeconds)))
      (set `self.Pace` (`KismetMathLibrary.FInterpTo` (`self.Pace`) (select `bool` (`self.Moving`) :`false` 0.0 :`true` (`self.Speed`)) DeltaSeconds 5.0))
      (`/Engine/EditorBlueprintResources/StandardMacros.IsValid` (`self.Legs`)
        (:`Is Valid`
          (set `SkeletalMeshComponent.GlobalAnimRateScale` (select `bool` (`self.Moving`) :`false` 1.0 :`true` (`KismetMathLibrary.FClamp` (/ (`self.Gait`) (`self.Speed`)) 0.3 1.0)) (`self.Legs`)))
        (:`Is Not Valid`))
      (if (xor (`self.Moving`) (`self.Posed`))
        (set `self.Posed` (`self.Moving`))
        (`self.RoamPose`)))))""" % {'now': NOW, 'walk': WALK})
    once('BP_NPC', 'EventGraph', [
        ("  (`SkeletalMeshComponent.SetPosition` (`self.Body`) (`KismetMathLibrary.RandomFloatInRange` 0.0 1.5) false))",
         "  (`SkeletalMeshComponent.SetPosition` (`self.Body`) (`KismetMathLibrary.RandomFloatInRange` 0.0 1.5) false)\n  (`self.RoamBegin`))"),
        ("  (`self.SetActorEnableCollision` (`self.Shown`))\n", "  (`self.SetActorEnableCollision` (`self.Shown`))\n  (`self.RoamTick` DeltaSeconds)\n"),
        (":`false` (`self.HomeYaw`) :`true` (`KismetMathLibrary.DegAtan2`", ":`false` (`self.FaceYaw`) :`true` (`KismetMathLibrary.DegAtan2`"),
    ], 'self.RoamTick')
    gl.comp('BP_NPC')
    plan = ',' + ','.join('%s/%s=%d' % (level, key, radius) for level, people in ROAMERS.items() for key, radius in people.items()) + ','
    gl.defaults('BP_NPC', {'RoamPlan': plan})
    gl.save('BP_NPC')


if __name__ == '__main__':
    parts = gl.ARGS or ['physis', 'swim']
    for part in parts:
        globals()[part]()
    print('FAILED:', gl.FAILED) if gl.FAILED else print('all ok')
