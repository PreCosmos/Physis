"""Blueprint logic for level 10, the Threshold, the Reckoning (Tools/threshold/README.md). Run from the project folder with
the editor open, after `threshold:blueprints` has made the Blueprint assets:
    python3 Tools/blueprint_logic/threshold_logic.py [director] [current] [physis] [shared] [hud] [relic] [music] [quality]

director  BP_ThresholdDirector: the arrival, tagged actors by token, the quests that follow from a token, the two ships
          coming down to their pads, the Great Ear turning to the zenith, the stand-down at the Reckoning, the hush
current   BP_ThresholdCurrent: the Divinity current between the Center's sanctum and the Landing
physis    BP_Physis: PhysisToThreshold, PhysisThresholdHome
shared    the Threshold's branches in graphs other levels own: fidelity (stage 4) and augmentations, music, load, save
          and restore (world 10), the menu's Continue (threshold_shared.py)
hud       BP_PhysisHUD.PageMap: the Threshold's map page (after threshold:map_art)
relic     BP_Relic.RelicTag: the Threshold's relics' own Logbook entries
music     PhysisMusicPick plays S_Music_Threshold (after threshold:audio)
quality   fidelity stage 4: PhysisFidelityApply's Ultra cap and 200% view distance, PhysisSetting's Ultra choice, the
          pause menu's Graphics row (threshold_shared.py)

The Threshold teaches no ability: BP_LinkNode and BP_SettleBarrier (grove_logic.py), BP_Trace (halcyon_logic.py),
BP_Weave (arche_logic.py), BP_Unison (hesper_logic.py), BP_Stilled and BP_SitWith (morrow_logic.py) play it as they are.

It stands on grove_logic.py's helpers (the 5.9 dialect layer: var, shell, write, patch, comp, save). In the text
below @P is BP_Physis, @B the Blueprint folder.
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
import physis_threshold_lore as lore  # noqa: E402
import physis_threshold_plan as plan  # noqa: E402

B = gl.B
var, shell, write, patch, comp, defaults, lit = gl.var, gl.shell, gl.write, gl.patch, gl.comp, gl.defaults, gl.lit
has, empty, same, vec, pick, snd = gl.has, gl.empty, gl.same, gl.vec, gl.pick, gl.snd
PHYSIS, NOW, TICK, PF, MINE = gl.PHYSIS, gl.NOW, gl.TICK, gl.PF, gl.MINE
TH = '/Game/Threshold/Audio/'
SOUNDS = {'travel': ('/Game/Arche/Audio/S_CurrentTravel', '/Game/Grove/Audio/S_CurrentTravel'), 'music': (TH + 'S_Music_Threshold', '/Game/Asteria/Audio/S_Music_Asteria'),
          'beacon': ('/Game/Center/Audio/S_PuzzleSolved', '/Game/Audio/S_PickupDivinity')}
DESCENT = 20.0           # seconds a ship takes to come down once its beacon is lit
DROP = 30000.0           # cm it comes down from
EARTURN = 30.0           # seconds the Ear takes to turn to the zenith at the Reckoning
EAR_FROM, EAR_TO = 14.0, 84.0
# Every encounter's token on the station: given at the Reckoning before the stand-down, so no fight announces itself won.
ENCOUNTERS = (',th_field1,', ',th_field2,', ',th_rim,', ',th_ed,', ',th_ad,', ',th_mg,', ',th_gallery,', ',th_commands,', ',th_harrow,', ',th_siege,')


def sound(key):
    own, other = SOUNDS[key]
    for path in (own, other, '/Game/Audio/S_PickupDivinity'):
        if (ROOT / ('Content' + path[5:] + '.uasset')).exists():
            return path
    return '/Game/Audio/S_PickupDivinity'


def terrain_top(x, y, reach=3.0):
    info = json.loads((ROOT / 'Art/Meshes/Threshold/height.json').read_text())
    hx, hy, cell, ny = info['half_x'], info['half_y'], info['cell'], int(info['ny'])
    nx = int(info['nx'])
    data = (ROOT / 'Art/Meshes/Threshold/height.bin').read_bytes()
    steps = int(reach / cell) + 1
    i0, j0 = int(round((x + hx) / cell)), int(round((y + hy) / cell))
    return max(struct.unpack_from('<f', data, 4 * (i * ny + j))[0]
               for i in range(i0 - steps, i0 + steps + 1) for j in range(j0 - steps, j0 + steps + 1) if 0 <= i < nx and 0 <= j < ny)


ARRIVE = plan.LANDING_STILL
ARRIVE_CM = (ARRIVE[0] * 100.0, ARRIVE[1] * 100.0, round((terrain_top(*ARRIVE) + 1.6) * 100.0))
# The Center: the temple's top tier, south-south-west of the Heartbloom; she comes back 11 m out from it (TargetPoint
# ThresholdReturn, placed by threshold:portal).
_B = math.radians(202.5)
HOME_CM = (round(76000.0 + math.cos(_B) * 1100.0, 1), round(math.sin(_B) * 1100.0, 1), 4000.0 + 130.0)


def lerp(a, b, t):
    return '(`KismetMathLibrary.Lerp` %s %s %s)' % (a, b, t)


def smooth(t):
    return '(* (* %s %s) (- 3.0 (* 2.0 %s)))' % (t, t, t)


# ---------------------------------------------------------------- BP_ThresholdDirector

def director():
    N = 'BP_ThresholdDirector'
    for name, kind in (('Motion', 'float'), ('DockAt1', 'float'), ('DockAt2', 'float'), ('EarAt', 'float'), ('ShipT1', 'float'), ('ShipT2', 'float'),
                       ('EarT', 'float'), ('Berth1', 'Vector'), ('Berth2', 'Vector'), ('Live', 'bool'), ('Hushed', 'bool')):
        var(N, name, kind)
    for name in ('Arrive', 'State', 'Move'):
        shell(N, name)
    write(N, 'Arrive', """(fn `Arrive`
  """ + PHYSIS + """
  (if (not """ + has(PF, ',threshold,') + """)
    (`@P.PhysisGive` p ",threshold,"))
  (if (not """ + has(PF, ',at_threshold,') + """)
    (`@P.PhysisGive` p ",at_threshold,"))
  (if (and """ + empty('(`@P.Objective` p)') + ' (not ' + has(PF, ',aeon_t,') + """))
    (`@P.PhysisQuest` p """ + lit(lore.QUEST_ARRIVE) + """))
  (if (not """ + has(PF, ',threshold_seen,') + """)
    (`@P.PhysisGive` p ",threshold_seen,")
    (`@P.PhysisSay` p """ + lit(lore.MESSAGES['arrive']) + """)
    (`@P.PhysisNarrate` p """ + lit(lore.ARRIVAL_LINE[0]) + """))
  (if (not """ + has(PF, ',th_dock1,') + """)
    (set `self.DockAt1` 1000000000.0))
  (if (not """ + has(PF, ',th_dock2,') + """)
    (set `self.DockAt2` 1000000000.0))
  (if (not """ + has(PF, ',reckoning,') + """)
    (set `self.EarAt` 1000000000.0)))""")
    done = has(PF, ',reckoning,')
    give_all = '\n    '.join('(if (not %s)\n      (`@P.PhysisGive` p "%s"))' % (has(PF, token), token) for token in ENCOUNTERS)
    write(N, 'State', """(fn `State`
  """ + PHYSIS + """
  """ + gl.tagged('ThresholdScar', done, 'scar') + """
  """ + gl.tagged('ThresholdBloom', '(not %s)' % done, 'bloom') + """
  """ + gl.tagged('ThresholdDock1', '(not %s)' % has(PF, ',th_dock1,'), 'dock1') + """
  """ + gl.tagged('ThresholdDock2', '(not %s)' % has(PF, ',th_dock2,'), 'dock2') + """
  """ + gl.tagged('ThresholdMast', '(not %s)' % has(PF, ',th_mast,'), 'mast') + """
  """ + gl.tagged('ThresholdTable', '(not %s)' % has(PF, ',th_open,'), 'table') + """
  """ + gl.once(',th_q_three,', has(PF, ',th_cut,'), '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)' % (lit(lore.QUEST_THREE), lit(lore.MESSAGES['cut']))) + """
  """ + gl.once(',th_q_gallery,', '(and %s (not %s))' % (has(PF, ',th_called,'), has(PF, ',th_commands,')), '(`@P.PhysisQuest` p %s)' % lit(lore.QUEST_GALLERY)) + """
  """ + gl.once(',th_q_table,', has(PF, ',th_open,'), '(`@P.PhysisQuest` p %s)' % lit(lore.QUEST_TABLE)) + """
  """ + gl.once(',th_q_maren,', has(PF, ',th_rk1,'), '(`@P.PhysisQuest` p %s)' % lit(lore.QUEST_MAREN)) + """
  """ + gl.once(',th_q_room,', has(PF, ',th_rk2,'), '(`@P.PhysisQuest` p %s)' % lit(lore.QUEST_ROOM)) + """
  """ + gl.once(',th_q_answer,', has(PF, ',th_rk3,'), '(`@P.PhysisQuest` p %s)' % lit(lore.QUEST_ANSWER)) + """
  """ + gl.once(',th_q_aeon,', done, '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)' % (lit(lore.QUEST_AEON), lit(gl.wrap(lore.MESSAGES['reckoning'])))) + """
  (if (and """ + has(PF, ',th_dock1,') + """ (> (`self.DockAt1`) 100000000.0))
    (set `self.DockAt1` """ + NOW + """)
    """ + snd(sound('beacon'), .8) + """)
  (if (and """ + has(PF, ',th_dock2,') + """ (> (`self.DockAt2`) 100000000.0))
    (set `self.DockAt2` """ + NOW + """)
    """ + snd(sound('beacon'), .8) + """)
  (if (and """ + done + """ (> (`self.EarAt`) 100000000.0))
    (set `self.EarAt` """ + NOW + """))
  (if """ + done + """
    """ + give_all + """
    (for e (`GameplayStatics.GetAllActorsOfClass` "@BBP_TrainingDrone.BP_TrainingDrone_C")
      (`Actor.K2_DestroyActor` e)))
  (set `self.Motion` """ + pick(has(PF, ',resonance,'), '1.0', '0.12') + """)
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Motion" (`self.Motion`))
  """ + gl.hush('ThresholdHush', done) + ')')
    # The ships come down to their berths from DROP cm over DESCENT s from the moment their beacon is lit (DockAt; a
    # loaded game that already has the token starts with them down: DockAt's default is long ago). The Ear turns from
    # the horizon to the zenith over EARTURN s from EarAt the same way.
    ships = ''
    for k in (1, 2):
        ships += """
  (set `self.ShipT%d` (`KismetMathLibrary.FClamp` (/ (- %s (`self.DockAt%d`)) %.1f) 0.0 1.0))
  (for ship%d (`GameplayStatics.GetAllActorsWithTag` "ThresholdShip%d")
    (`Actor.K2_SetActorLocation` ship%d (`KismetMathLibrary.Add_VectorVector` (`self.Berth%d`) %s) false false))""" % (
            k, NOW, k, DESCENT, k, k, k, k, vec('0.0', '0.0', '(* (- 1.0 %s) %.1f)' % (smooth('(`self.ShipT%d`)' % k), DROP)))
    write(N, 'Move', """(fn `Move`""" + ships + """
  (set `self.EarT` (`KismetMathLibrary.FClamp` (/ (- """ + NOW + """ (`self.EarAt`)) """ + '%.1f' % EARTURN + """) 0.0 1.0))
  (for ear (`GameplayStatics.GetAllActorsWithTag` "ThresholdEar")
    (`Actor.K2_SetActorRotation` ear (`KismetMathLibrary.MakeRotator` 0.0 """ + lerp('%.1f' % EAR_FROM, '%.1f' % EAR_TO, smooth('(`self.EarT`)')) + """ 180.0) false)))""")
    write(N, 'EventGraph', """(event `self.ReceiveBeginPlay`
  (for s1 (`GameplayStatics.GetAllActorsWithTag` "ThresholdShip1")
    (set `self.Berth1` (`Actor.K2_GetActorLocation` s1)))
  (for s2 (`GameplayStatics.GetAllActorsWithTag` "ThresholdShip2")
    (set `self.Berth2` (`Actor.K2_GetActorLocation` s2)))
  (`KismetSystemLibrary.K2_SetTimer` self "Arrive" 0.5 false)
  (`KismetSystemLibrary.K2_SetTimer` self "State" 0.25 true)
  (`KismetSystemLibrary.K2_SetTimer` self "Move" 0.1 true))""")
    comp(N)
    defaults(N, {'DockAt1': -1000.0, 'DockAt2': -1000.0, 'EarAt': -1000.0})


# ---------------------------------------------------------------- BP_ThresholdCurrent

def current():
    """BP_AsteriaCurrent's graph for the Threshold: tags ThresholdArrival (here) and ThresholdReturn (the Center), token ,trip_t,."""
    N = 'BP_ThresholdCurrent'
    for name, kind in (('Need', 'string'), ('Dest', 'int'), ('Radius', 'float')):
        var(N, name, kind, True)
    for name, kind in (('Stay', 'float'), ('Armed', 'bool'), ('Gone', 'bool')):
        var(N, name, kind)
    land = '\n    '.join("""(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (`Actor.K2_SetActorLocation` p (`Actor.K2_GetActorLocation` %s) false true)
      (`@P.PhysisCheckpoint` p (.x (`Actor.K2_GetActorLocation` %s)) (.y (`Actor.K2_GetActorLocation` %s)) (.z (`Actor.K2_GetActorLocation` %s))))"""
                           % ((spot, tag) + (spot,) * 4) for spot, tag in (('spot', 'ThresholdArrival'), ('back', 'ThresholdReturn')))
    ready = '(or %s %s)' % (empty('(`self.Need`)'), has(PF, '(`self.Need`)'))
    reach = pick('(> (`self.Radius`) 0.0)', '(`self.Radius`)', '180.0')
    gap = '(`self.GetDistanceTo` p)'
    glow_ = '(/ (`self.Stay`) 0.8)'
    cam = '(`GameplayStatics.GetPlayerCameraManager` 0)'
    write(N, 'EventGraph', """(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (if """ + has(PF, ',trip_t,') + """
    (set `@P.Flags` (`KismetStringLibrary.Replace` """ + PF + """ ",trip_t," "" "CaseSensitive") p)
    """ + land + """)
  (if (and (and """ + ready + """ (== (`self.Dest`) 1)) (and (not """ + has(PF, ',threshold,') + ') (not ' + has(PF, ',th_currenthint,') + """)))
    (`@P.PhysisGive` p ",th_currenthint,")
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
        (`@P.PhysisThresholdHome` p)
        (elif (== (`self.Dest`) 1)
          (`@P.PhysisToThreshold` p))))
    (elif (> (`self.Stay`) 0.0)
      (set `self.Stay` 0.0)
      (`PlayerCameraManager.StopCameraFade` """ + cam + """))))""")
    comp(N)
    defaults(N, {'Radius': 180.0})


# ---------------------------------------------------------------- BP_Physis

def physis_shells():
    P = 'BP_Physis'
    for name in ('PhysisToThreshold', 'PhysisThresholdHome'):
        shell(P, name)
    comp(P)


def physis():
    P = 'BP_Physis'
    write(P, 'PhysisToThreshold', """(fn `PhysisToThreshold`
  (if (not """ + has(MINE, ',threshold,') + """)
    (`self.PhysisGive` ",threshold,"))
  (if (not """ + has(MINE, ',at_threshold,') + """)
    (`self.PhysisGive` ",at_threshold,"))
  (`self.PhysisGive` ",trip_t,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_Threshold" true "nocine,load"))""" % ARRIVE_CM)
    write(P, 'PhysisThresholdHome', """(fn `PhysisThresholdHome`
  (set `self.Flags` (`KismetStringLibrary.Replace` (`self.Flags`) ",at_threshold," "" "CaseSensitive"))
  (`self.PhysisGive` ",trip_t,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_CenterOfTheUniverse" true "nocine,load"))""" % HOME_CM)
    comp(P)


PARTS = {'director': director, 'current': current, 'physis': physis}
OWN = ('director', 'current', 'physis')

if __name__ == '__main__':
    import threshold_shared
    PARTS.update(threshold_shared.PARTS)
    parts = ARGS or list(OWN)
    print('Threshold arrival %s cm, Center arrival %s cm' % (ARRIVE_CM, HOME_CM))
    if any(part in OWN for part in parts):
        physis_shells()
    for part in parts:
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
