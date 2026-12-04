"""Blueprint logic for level 11, Ardent, the Burning Plain (Tools/ardent/README.md). Run from the project folder with the
editor open, after `ardent:blueprints` has made the Blueprint assets:
    python3 Tools/blueprint_logic/ardent_logic.py [director] [current] [physis] [shared] [hud] [relic] [music] [travel]

director  BP_ArdentDirector: the arrival, tagged actors by token, the quests that follow from a token, the Forge seen
          (,ad_forge,), the beam mending the Crucible until the Crown's drives stop, the stand-down when the Kiln stops,
          the Pan's water rising, the Kiln's sound faded and the water's faded in, MPC_Grove Heal (the forced cracks drain),
          and every frame the link's and the weave's aim (the aimed knot or weave swells, as in the Grove and Arche);
          the past flights' hidden ramps (tag ArdentTraceRamp) solid only while their BP_Trace is
current   BP_ArdentCurrent: the Divinity current between the Center's sanctum and the Pump House
physis    BP_Physis: PhysisToArdent, PhysisArdentHome
shared    Ardent's branches in graphs other levels own: fidelity and augmentations, music, load, save and restore (world
          11), the menu's Continue (ardent_shared.py)
hud       BP_PhysisHUD.PageMap: Ardent's map page (after ardent:map_art)
relic     BP_Relic.RelicTag: Ardent's relics' own Logbook entries
music     PhysisMusicPick plays S_Music_Ardent (after ardent:audio)
travel    Still Point travel, the level's gain (ardent_travel.py): BP_Checkpoint's world-qualified tokens, the Map tab's
          list of reached Still Points on every world, and the travel itself

Ardent teaches no ability: BP_LinkNode and BP_SettleBarrier (grove_logic.py), BP_Trace (halcyon_logic.py), BP_Weave
(arche_logic.py), BP_Unison (hesper_logic.py), BP_Stilled (morrow_logic.py) play it as they are.

It stands on grove_logic.py's helpers (the 5.9 dialect layer: var, shell, write, patch, comp, save). In the text below
@P is BP_Physis, @D BP_TrainingDrone, @B the Blueprint folder.
"""
import json
import math
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools'))
sys.path.insert(0, str(ROOT / 'Content/Python'))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
ARGS = [a for a in sys.argv[1:] if a != '--dry']
_argv, sys.argv = sys.argv, [a for a in sys.argv if a == '--dry' or a == sys.argv[0]]
import grove_logic as gl  # noqa: E402
sys.argv = _argv
import physis_ardent_lore as lore  # noqa: E402
import physis_ardent_plan as plan  # noqa: E402

B = gl.B
var, shell, write, patch, comp, defaults, lit = gl.var, gl.shell, gl.write, gl.patch, gl.comp, gl.defaults, gl.lit
has, empty, same, vec, pick, snd = gl.has, gl.empty, gl.same, gl.vec, gl.pick, gl.snd
PHYSIS, NOW, TICK, PF, MINE = gl.PHYSIS, gl.NOW, gl.TICK, gl.PF, gl.MINE
AD = '/Game/Ardent/Audio/'
SOUNDS = {'travel': ('/Game/Arche/Audio/S_CurrentTravel', '/Game/Grove/Audio/S_CurrentTravel'), 'music': (AD + 'S_Music_Ardent', '/Game/Threshold/Audio/S_Music_Threshold'),
          'gate': ('/Game/Center/Audio/S_PuzzleSolved', '/Game/Audio/S_PickupDivinity'), 'kiln': ('/Game/Center/Audio/S_PuzzleSolved', '/Game/Audio/S_PickupDivinity')}
RISE = 30.0              # seconds the Pan's water takes to come up through the salt once the Kiln stops
WATER_LIFT = 38.0        # cm it comes up (from 30 cm under the crust to 8 cm over it)
CRUCIBLE_HEALTH = lore.ARDENT_ENEMIES[7][1]
FORGE_SEEN = 2800.0      # cm from the beam: close enough to see it mend the Crucible
# Every encounter's token at Ardent, given when the Kiln stops. BP_Encounter never reads Flags while it runs (only
# PhysisRestore does, at a load), so the stand-down also marks every encounter Done before the machines go, or each
# unfinished fight would announce itself won and replace the Kiln's message (review, 2026-11-22).
ENCOUNTERS = (',ad_rim,', ',ad_pg,', ',ad_qg,', ',ad_yg,', ',ad_gg,', ',ad_crown,', ',crucible,', ',ad_harrow,')


def sound(key):
    own, other = SOUNDS[key]
    for path in (own, other, '/Game/Audio/S_PickupDivinity'):
        if (ROOT / ('Content' + path[5:] + '.uasset')).exists():
            return path
    return '/Game/Audio/S_PickupDivinity'


def terrain_top(x, y, reach=3.0):
    info = json.loads((ROOT / 'Art/Meshes/Ardent/height.json').read_text())
    hx, hy, cell, ny = info['half_x'], info['half_y'], info['cell'], int(info['ny'])
    nx = int(info['nx'])
    data = (ROOT / 'Art/Meshes/Ardent/height.bin').read_bytes()
    steps = int(reach / cell) + 1
    i0, j0 = int(round((x + hx) / cell)), int(round((y + hy) / cell))
    return max(struct.unpack_from('<f', data, 4 * (i * ny + j))[0]
               for i in range(i0 - steps, i0 + steps + 1) for j in range(j0 - steps, j0 + steps + 1) if 0 <= i < nx and 0 <= j < ny)


ARRIVE = plan.PUMP_STILL
ARRIVE_CM = (ARRIVE[0] * 100.0, ARRIVE[1] * 100.0, round((terrain_top(*ARRIVE) + 1.6) * 100.0))
# The Center: the temple's top tier, south-south-east of the Heartbloom; she comes back 11 m out from it (TargetPoint
# ArdentReturn, placed by ardent:portal).
_B = math.radians(157.5)
HOME_CM = (round(76000.0 + math.cos(_B) * 1100.0, 1), round(math.sin(_B) * 1100.0, 1), 4000.0 + 130.0)


def wrapped(text):
    """HUD lines, as the scenario's props() wraps them (each '~' paragraph on its own): a quest the director sets must be
    the very string a Still Point's Objective holds, or PhysisQuest files it as Completed while it is still the quest."""
    return '~'.join(gl.wrap(part) for part in text.split('~'))


def smooth(t):
    return '(* (* %s %s) (- 3.0 (* 2.0 %s)))' % (t, t, t)


# ---------------------------------------------------------------- BP_ArdentDirector

def director():
    N = 'BP_ArdentDirector'
    for name, kind in (('Motion', 'float'), ('Heal', 'float'), ('WaterAt', 'float'), ('WaterT', 'float'), ('WaterHome', 'Vector'), ('Live', 'bool'),
                       ('Hushed', 'bool'), ('Watered', 'bool')):
        var(N, name, kind)
    for name in ('Arrive', 'State', 'Move'):
        shell(N, name)
    write(N, 'Arrive', """(fn `Arrive`
  """ + PHYSIS + """
  (if (not """ + has(PF, ',ardent,') + """)
    (`@P.PhysisGive` p ",ardent,"))
  (if (not """ + has(PF, ',at_ardent,') + """)
    (`@P.PhysisGive` p ",at_ardent,"))
  (if (and (or """ + empty('(`@P.Objective` p)') + ' (not ' + has(PF, ',ardent_seen,') + ')) (not ' + has(PF, ',marr_a,') + """))
    (`@P.PhysisQuest` p """ + lit(wrapped(lore.QUEST_ARRIVE)) + """))
  (if (not """ + has(PF, ',ardent_seen,') + """)
    (`@P.PhysisGive` p ",ardent_seen,")
    (`@P.PhysisSay` p """ + lit(lore.MESSAGES['arrive']) + """)
    (`@P.PhysisNarrate` p """ + lit(lore.ARRIVAL_LINE[0]) + """))
  (if (not """ + has(PF, ',kiln,') + """)
    (set `self.WaterAt` 1000000000.0)))""")
    done = has(PF, ',kiln,')
    give_all = '\n    '.join('(if (not %s)\n      (`@P.PhysisGive` p "%s"))' % (has(PF, token), token) for token in ENCOUNTERS)
    forge = vec('%.1f' % (plan.KILN[0] * 100.0), '%.1f' % (plan.KILN[1] * 100.0), '%.1f' % (plan.FORGE_Z * 100.0 + 100.0))
    gap = '(`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation` p) %s)' % forge
    write(N, 'State', """(fn `State`
  """ + PHYSIS + """
  """ + gl.tagged('ArdentScar', done, 'scar') + """
  """ + gl.tagged('ArdentBloom', '(not %s)' % done, 'bloom') + """
  """ + gl.tagged('ArdentGate', has(PF, ',ad_gate,'), 'gate') + """
  """ + gl.tagged('ArdentBeam', has(PF, ',ad_crown,'), 'beam') + """
  """ + gl.tagged('ArdentControl', has(PF, ',crucible,'), 'door') + """
  """ + gl.tagged('ArdentLake', has(PF, ',ad_lake,'), 'lake') + """
  (if (and """ + has(PF, ',ad_rent,') + ' (not ' + has(PF, ',marr_a,') + """))
    (`@P.PhysisGive` p ",marr_a,"))
  """ + gl.once(',ad_q_draws,', has(PF, ',ad_rent,'), '(`@P.PhysisQuest` p %s)' % lit(wrapped(lore.QUEST_DRAWS))) + """
  """ + gl.once(',ad_q_gate,', has(PF, ',ad_gate,'), '(`@P.PhysisQuest` p %s)' % lit(wrapped(lore.QUEST_GATE))) + """
  (if (and (and """ + has(PF, ',ad_gate,') + ' (not ' + has(PF, ',ad_forge,') + """)) (< """ + gap + ' %.1f' % FORGE_SEEN + """))
    (`@P.PhysisGive` p ",ad_forge,"))
  """ + gl.once(',ad_q_beam,', '(and %s (not %s))' % (has(PF, ',ad_forge,'), has(PF, ',ad_crown,')),
                '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)' % (lit(wrapped(lore.QUEST_BEAM)), lit(wrapped(lore.MESSAGES['forge'])))) + """
  (if (not """ + has(PF, ',ad_crown,') + """)
    (for c (`GameplayStatics.GetAllActorsWithTag` "ArdentCrucible")
      (bind crucible (cast `@D` c))
      (if (`KismetSystemLibrary.IsValid` crucible)
        (if (< (`@D.Health` crucible) """ + str(CRUCIBLE_HEALTH) + """)
          (set `@D.Health` """ + str(CRUCIBLE_HEALTH) + """ crucible)))))
  """ + gl.once(',ad_q_kiln,', done, '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)\n    (`@P.PhysisGive` p ",travel,")\n    %s'
                % (lit(wrapped(lore.QUEST_MARR)), lit(wrapped(lore.MESSAGES['kiln'])), snd(sound('kiln'), .9))) + """
  (if (and """ + done + """ (> (`self.WaterAt`) 100000000.0))
    (set `self.WaterAt` """ + NOW + """))
  (if """ + done + """
    """ + give_all + """
    (bind drones (`GameplayStatics.GetAllActorsOfClass` "@BBP_TrainingDrone.BP_TrainingDrone_C"))
    (if (> (`KismetArrayLibrary.Array_Length` drones) 0)
      (for f (`GameplayStatics.GetAllActorsOfClass` "@BBP_Encounter.BP_Encounter_C")
        (bind fight (cast `@BBP_Encounter` f))
        (if (`KismetSystemLibrary.IsValid` fight)
          (set `@BBP_Encounter.Done` true fight)))
      (for s (`GameplayStatics.GetAllActorsOfClass` "@BBP_ScanTarget.BP_ScanTarget_C")
        (bind owner (cast `@D` (`Actor.GetAttachParentActor` s)))
        (if (`KismetSystemLibrary.IsValid` owner)
          (`Actor.K2_DestroyActor` s)))
      (for e drones
        (`Actor.K2_DestroyActor` e))))
  (for r (`GameplayStatics.GetAllActorsWithTag` "ArdentTraceRamp")
    (bind past (cast `@BBP_Trace` (`Actor.GetAttachParentActor` r)))
    (if (`KismetSystemLibrary.IsValid` past)
      (`Actor.SetActorEnableCollision` r (`@BBP_Trace.Solid` past))))
  (if (and """ + done + """ (not (`self.Watered`)))
    (set `self.Watered` true)
    (for w (`GameplayStatics.GetAllActorsWithTag` "ArdentWaterSound")
      (bind water (cast `/Script/Engine.AmbientSound` w))
      (if (`KismetSystemLibrary.IsValid` water)
        (`AudioComponent.FadeIn` (`AmbientSound.AudioComponent` water) """ + pick('(`self.Live`)', '6.0', '0.05') + """ 1.0 0.0 "Linear"))))
  (set `self.Motion` """ + pick(has(PF, ',resonance,'), '1.0', '0.12') + """)
  (set `self.Heal` """ + pick(done, '1.0', '0.0') + """)
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Motion" (`self.Motion`))
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Heal" (`self.Heal`))
  """ + gl.hush('ArdentHush', done) + ')')
    # The Pan's water comes up through the salt over RISE s from the moment the Kiln stops (WaterAt; a loaded game that
    # already holds ,kiln, starts with it up: WaterAt's default is long ago).
    write(N, 'Move', """(fn `Move`
  (set `self.WaterT` (`KismetMathLibrary.FClamp` (/ (- """ + NOW + """ (`self.WaterAt`)) """ + '%.1f' % RISE + """) 0.0 1.0))
  (for water (`GameplayStatics.GetAllActorsWithTag` "ArdentWater")
    (`Actor.K2_SetActorLocation` water (`KismetMathLibrary.Add_VectorVector` (`self.WaterHome`) """ + vec('0.0', '0.0', '(* %s %.1f)' % (smooth('(`self.WaterT`)'), WATER_LIFT)) + """) false false)))""")
    write(N, 'EventGraph', """(event `self.ReceiveBeginPlay`
  (for w (`GameplayStatics.GetAllActorsWithTag` "ArdentWater")
    (set `self.WaterHome` (`Actor.K2_GetActorLocation` w)))
  (`KismetSystemLibrary.K2_SetTimer` self "Arrive" 0.5 false)
  (`KismetSystemLibrary.K2_SetTimer` self "State" 0.25 true)
  (`KismetSystemLibrary.K2_SetTimer` self "Move" 0.1 true))

(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (if (and """ + has(PF, ',resonance,') + """ (not (`@P.LinkPulling` p)))
    (`@P.PhysisLinkFind` p))
  (if """ + has(PF, ',reweave,') + """
    (`@P.PhysisWeaveFind` p)))""")
    comp(N)
    defaults(N, {'WaterAt': -1000.0})


# ---------------------------------------------------------------- BP_ArdentCurrent

def current():
    """BP_ThresholdCurrent's graph for Ardent: tags ArdentArrival (here) and ArdentReturn (the Center), token ,trip_d,."""
    N = 'BP_ArdentCurrent'
    for name, kind in (('Need', 'string'), ('Dest', 'int'), ('Radius', 'float')):
        var(N, name, kind, True)
    for name, kind in (('Stay', 'float'), ('Armed', 'bool'), ('Gone', 'bool')):
        var(N, name, kind)
    land = '\n    '.join("""(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (`Actor.K2_SetActorLocation` p (`Actor.K2_GetActorLocation` %s) false true)
      (`@P.PhysisCheckpoint` p (.x (`Actor.K2_GetActorLocation` %s)) (.y (`Actor.K2_GetActorLocation` %s)) (.z (`Actor.K2_GetActorLocation` %s))))"""
                           % ((spot, tag) + (spot,) * 4) for spot, tag in (('spot', 'ArdentArrival'), ('back', 'ArdentReturn')))
    ready = '(or %s %s)' % (empty('(`self.Need`)'), has(PF, '(`self.Need`)'))
    reach = pick('(> (`self.Radius`) 0.0)', '(`self.Radius`)', '180.0')
    gap = '(`self.GetDistanceTo` p)'
    glow_ = '(/ (`self.Stay`) 0.8)'
    cam = '(`GameplayStatics.GetPlayerCameraManager` 0)'
    write(N, 'EventGraph', """(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (if """ + has(PF, ',trip_d,') + """
    (set `@P.Flags` (`KismetStringLibrary.Replace` """ + PF + """ ",trip_d," "" "CaseSensitive") p)
    """ + land + """)
  (if (and (and """ + ready + """ (== (`self.Dest`) 1)) (and (not """ + has(PF, ',ardent,') + ') (not ' + has(PF, ',ad_currenthint,') + """)))
    (`@P.PhysisGive` p ",ad_currenthint,")
    (`@P.PhysisQuest` p """ + lit(lore.QUEST_CURRENT) + """))
  (`self.SetActorHiddenInGame` (not """ + ready + """))
  (if (> """ + gap + ' (+ ' + reach + """ 150.0))
    (set `self.Armed` true))
  (if (and (and """ + ready + """ (`self.Armed`)) (and (< """ + gap + ' ' + reach + """) (and (not (`@P.Cinematic` p)) (not (`@P.PhysisDead` p)))))
    (if (<= (`self.Stay`) 0.0)
      """ + snd(sound('travel')) + """)
    (set `self.Stay` (+ (`self.Stay`) DeltaSeconds))
    (`PlayerCameraManager.SetManualCameraFade` """ + cam + ' ' + pick('(> %s 1.0)' % glow_, '1.0', glow_) + """ (make `LinearColor` 1.0 0.96 0.88 1.0) false)
    (if (and (>= (`self.Stay`) 0.8) (not (`self.Gone`)))
      (set `self.Gone` true)
      (if (== (`self.Dest`) 2)
        (`@P.PhysisArdentHome` p)
        (elif (== (`self.Dest`) 1)
          (`@P.PhysisToArdent` p))))
    (elif (> (`self.Stay`) 0.0)
      (set `self.Stay` 0.0)
      (`PlayerCameraManager.StopCameraFade` """ + cam + """))))""")
    comp(N)
    defaults(N, {'Radius': 180.0})


# ---------------------------------------------------------------- BP_Physis

def physis_shells():
    P = 'BP_Physis'
    for name in ('PhysisToArdent', 'PhysisArdentHome'):
        shell(P, name)
    comp(P)


def physis():
    P = 'BP_Physis'
    write(P, 'PhysisToArdent', """(fn `PhysisToArdent`
  (if (not """ + has(MINE, ',ardent,') + """)
    (`self.PhysisGive` ",ardent,"))
  (if (not """ + has(MINE, ',at_ardent,') + """)
    (`self.PhysisGive` ",at_ardent,"))
  (`self.PhysisGive` ",trip_d,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_Ardent" true "nocine,load"))""" % ARRIVE_CM)
    write(P, 'PhysisArdentHome', """(fn `PhysisArdentHome`
  (set `self.Flags` (`KismetStringLibrary.Replace` (`self.Flags`) ",at_ardent," "" "CaseSensitive"))
  (`self.PhysisGive` ",trip_d,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_CenterOfTheUniverse" true "nocine,load"))""" % HOME_CM)
    comp(P)


PARTS = {'director': director, 'current': current, 'physis': physis}
OWN = ('director', 'current', 'physis')

if __name__ == '__main__':
    import ardent_shared
    PARTS.update(ardent_shared.PARTS)
    parts = ARGS or list(OWN)
    print('Ardent arrival %s cm, Center arrival %s cm' % (ARRIVE_CM, HOME_CM))
    if any(part in OWN for part in parts):
        physis_shells()
    for part in parts:
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
