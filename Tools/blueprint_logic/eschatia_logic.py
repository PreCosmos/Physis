"""Blueprint logic for level 14, Eschatia, the Far Terraces (Tools/eschatia/README.md). Run from the project folder
with the editor open, after `eschatia:blueprints` has made the Blueprint assets:
    python3 Tools/blueprint_logic/eschatia_logic.py [director] [current] [physis] [shared] [hud] [relic] [music] [travel]

director  BP_EschatiaDirector: the arrival, tagged actors by token, ,es_t1,..,es_t4, when she first stands on each
          terrace, the quests that follow from a token, the stand-down when the Pale is drawn in, crystal back to
          leaf and the white seams drained through MPC_Grove Heal, the rings' light raised a little, the Pale's tone
          faded and the living night faded in, the seed-lights kept on Physis, and every frame the link's and the
          weave's aim
current   BP_EschatiaCurrent: the Divinity current between the Center's sanctum and the Landing
physis    BP_Physis: PhysisToEschatia, PhysisEschatiaHome
shared    Eschatia's branches in graphs other levels own: fidelity and augmentations, music, load, save and restore
          (world 14), the menu's Continue (eschatia_shared.py)
hud       BP_PhysisHUD.PageMap: Eschatia's map page (after eschatia:map_art)
relic     BP_Relic.RelicTag: Eschatia's relics' own Logbook entries
music     PhysisMusicPick plays S_Music_Eschatia (after eschatia:audio)
travel    Still Point travel's table with Eschatia's Still Points (ardent_travel.py, after Saved/Ardent/run/dump_stills.py)

Eschatia teaches no ability. It stands on grove_logic.py's helpers (the 5.9 dialect layer: var, shell, write, patch,
comp, save). In the text below @P is BP_Physis, @D BP_TrainingDrone, @B the Blueprint folder.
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
import physis_eschatia_lore as lore  # noqa: E402
import physis_eschatia_plan as plan  # noqa: E402

B = gl.B
var, shell, write, patch, comp, defaults, lit = gl.var, gl.shell, gl.write, gl.patch, gl.comp, gl.defaults, gl.lit
has, empty, same, vec, pick, snd = gl.has, gl.empty, gl.same, gl.vec, gl.pick, gl.snd
PHYSIS, NOW, TICK, PF, MINE = gl.PHYSIS, gl.NOW, gl.TICK, gl.PF, gl.MINE
AD = '/Game/Eschatia/Audio/'
SOUNDS = {'travel': ('/Game/Arche/Audio/S_CurrentTravel', '/Game/Grove/Audio/S_CurrentTravel'), 'music': (AD + 'S_Music_Eschatia', '/Game/Fallow/Audio/S_Music_Fallow'),
          'pale': ('/Game/Center/Audio/S_PuzzleSolved', '/Game/Audio/S_PickupDivinity')}
OPEN = 40.0              # seconds the mountain takes to come back once the Pale is drawn in
RING = (1.5, 1.9)        # the rings' light before and after (physis_eschatia_level)
# Every encounter's token at Eschatia: given when the Pale is drawn in, before the stand-down, so no fight announces itself won.
ENCOUNTERS = (',es_g1,', ',es_g2,', ',es_g3,', ',es_g4,', ',es_gb1,', ',es_gb2,', ',es_gb3,', ',warder,', ',es_siege,')


def sound(key):
    own, other = SOUNDS[key]
    for path in (own, other, '/Game/Audio/S_PickupDivinity'):
        if (ROOT / ('Content' + path[5:] + '.uasset')).exists():
            return path
    return '/Game/Audio/S_PickupDivinity'


def terrain_top(x, y, reach=3.0):
    info = json.loads((ROOT / 'Art/Meshes/Eschatia/height.json').read_text())
    hx, hy, cell, ny = info['half_x'], info['half_y'], info['cell'], int(info['ny'])
    nx = int(info['nx'])
    data = (ROOT / 'Art/Meshes/Eschatia/height.bin').read_bytes()
    steps = int(reach / cell) + 1
    i0, j0 = int(round((x + hx) / cell)), int(round((y + hy) / cell))
    return max(struct.unpack_from('<f', data, 4 * (i * ny + j))[0]
               for i in range(i0 - steps, i0 + steps + 1) for j in range(j0 - steps, j0 + steps + 1) if 0 <= i < nx and 0 <= j < ny)


ARRIVE = plan.LANDING_STILL
ARRIVE_CM = (ARRIVE[0] * 100.0, ARRIVE[1] * 100.0, round((terrain_top(*ARRIVE) + 1.6) * 100.0))
# The Center: the temple's top tier, west-south-west of the Heartbloom; she comes back 11 m out from it (TargetPoint
# EschatiaReturn, placed by eschatia:portal).
_B = math.radians(292.5)
HOME_CM = (round(76000.0 + math.cos(_B) * 1100.0, 1), round(math.sin(_B) * 1100.0, 1), 4000.0 + 130.0)


def wrap(text):
    """gl.wrap on each paragraph of a message: the '~' breaks already in it are kept (gl.wrap alone counts across them, so
    a paragraph's first line came out short or long)."""
    return '~'.join(gl.wrap(part) for part in text.split('~'))


def smooth(t):
    return '(* (* %s %s) (- 3.0 (* 2.0 %s)))' % (t, t, t)


def lerp(a, b, t):
    return '(`KismetMathLibrary.Lerp` %s %s %s)' % (a, b, t)


def light_lux(tag, value, name):
    return """(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
    (bind %s_light (cast `/Script/Engine.DirectionalLight` %s))
    (`LightComponent.SetIntensity` (`Light.LightComponent` %s_light) %s))""" % (name, tag, name, name, name, value)


# ---------------------------------------------------------------- BP_EschatiaDirector

def director():
    N = 'BP_EschatiaDirector'
    for name, kind in (('Motion', 'float'), ('OpenAt', 'float'), ('OpenT', 'float'), ('Live', 'bool'), ('Hushed', 'bool'), ('Cleared', 'bool')):
        var(N, name, kind)
    for name in ('Arrive', 'State', 'Move'):
        shell(N, name)
    write(N, 'Arrive', """(fn `Arrive`
  """ + PHYSIS + """
  (if (not """ + has(PF, ',eschatia,') + """)
    (`@P.PhysisGive` p ",eschatia,"))
  (if (not """ + has(PF, ',at_eschatia,') + """)
    (`@P.PhysisGive` p ",at_eschatia,"))
  (if (and (not """ + has(PF, ',es_q_arrive,') + ') (not ' + has(PF, ',aeon_e,') + """))
    (`@P.PhysisGive` p ",es_q_arrive,")
    (`@P.PhysisQuest` p """ + lit(wrap(lore.QUEST_ARRIVE)) + """))
  (if (not """ + has(PF, ',eschatia_seen,') + """)
    (`@P.PhysisGive` p ",eschatia_seen,")
    (`@P.PhysisSay` p """ + lit(lore.MESSAGES['arrive']) + """)
    (`@P.PhysisNarrate` p """ + lit(lore.ARRIVAL_LINE[0]) + """))
  (if (not """ + has(PF, ',pale,') + """)
    (set `self.OpenAt` 1000000000.0)))""")
    done = has(PF, ',pale,')
    give_all = '\n    '.join('(if (not %s)\n      (`@P.PhysisGive` p "%s"))' % (has(PF, token), token) for token in ENCOUNTERS)
    where = '(`Actor.K2_GetActorLocation` p)'
    terraces = '\n  '.join(
        '(if (and (not %s) (and (> (.x %s) %.1f) (> (.z %s) %.1f)))\n    (`@P.PhysisGive` p ",es_t%d,"))'
        % (has(PF, ',es_t%d,' % k), where, (plan.RISE_X[k - 1] - 20.0) * 100.0, where, plan.TERRACE_Z[k] * 100.0 + 50.0, k) for k in range(1, 5))
    quest = lambda text: '(`@P.PhysisQuest` p %s)' % lit(wrap(text))
    say = lambda key: '(`@P.PhysisSay` p %s)' % lit(wrap(lore.MESSAGES[key]))
    write(N, 'State', """(fn `State`
  """ + PHYSIS + """
  """ + gl.tagged('EschatiaScar', done, 'scar') + """
  """ + gl.tagged('EschatiaPale', done, 'dome') + """
  """ + gl.tagged('EschatiaBloom', '(not %s)' % done, 'bloom') + """
  """ + gl.tagged('EschatiaVeil', has(PF, ',es_asked,'), 'veil') + """
  """ + gl.tagged('EschatiaTally', has(PF, ',es_record,'), 'tally') + """
  """ + terraces + """
  """ + gl.once(',es_q_climb,', '(and %s (not %s))' % (has(PF, ',aeon_e,'), has(PF, ',es_t4,')), quest(lore.QUEST_CLIMB)) + """
  """ + gl.once(',es_q_sit,', '(and %s (not %s))' % (has(PF, ',es_t4,'), has(PF, ',es_asked,')), quest(lore.QUEST_SIT)) + """
  """ + gl.once(',es_q_warder,', '(and %s (not %s))' % (has(PF, ',es_asked,'), has(PF, ',warder,')), quest(lore.QUEST_WARDER) + '\n    ' + say('asked')) + """
  """ + gl.once(',es_q_bounds,', '(and %s (not %s))' % (has(PF, ',es_key,'), has(PF, ',es_drawn,')), quest(lore.QUEST_BOUNDS)) + """
  """ + gl.once(',es_q_close,', '(and %s (not %s))' % (has(PF, ',es_drawn,'), done), quest(lore.QUEST_CLOSE)) + """
  """ + gl.once(',es_q_done,', done, quest(lore.QUEST_AEON) + '\n    ' + snd(sound('pale'), .9)) + """
  """ + gl.once(',es_sung,', '(and %s %s)' % (done, has(PF, ',met_IoneThanks,')), say('sung')) + """
  (if (and (and """ + done + ' ' + has(PF, ',met_VaelunRecord,') + ') (not ' + has(PF, ',es_vaelun_after,') + """))
    (`@P.PhysisGive` p ",es_vaelun_after,"))
  (if (and """ + done + """ (> (`self.OpenAt`) 100000000.0))
    (set `self.OpenAt` """ + NOW + """))
  (if """ + done + """
    (for f (`GameplayStatics.GetAllActorsOfClass` "@BBP_Encounter.BP_Encounter_C")
      (bind fight (cast `@BBP_Encounter` f))
      (if (`KismetSystemLibrary.IsValid` fight)
        (set `@BBP_Encounter.Done` true fight)))
    """ + give_all + """
    (bind drones (`GameplayStatics.GetAllActorsOfClass` "@BBP_TrainingDrone.BP_TrainingDrone_C"))
    (if (> (`KismetArrayLibrary.Array_Length` drones) 0)
      (for s (`GameplayStatics.GetAllActorsOfClass` "@BBP_ScanTarget.BP_ScanTarget_C")
        (bind owner (cast `@D` (`Actor.GetAttachParentActor` s)))
        (if (`KismetSystemLibrary.IsValid` owner)
          (`Actor.K2_DestroyActor` s)))
      (for e drones
        (`Actor.K2_DestroyActor` e))))
  (if (and """ + done + """ (not (`self.Cleared`)))
    (set `self.Cleared` true)
    (for w (`GameplayStatics.GetAllActorsWithTag` "EschatiaClearSound")
      (bind clear (cast `/Script/Engine.AmbientSound` w))
      (if (`KismetSystemLibrary.IsValid` clear)
        (`AudioComponent.FadeIn` (`AmbientSound.AudioComponent` clear) """ + pick('(`self.Live`)', '10.0', '0.05') + """ 1.0 0.0 "Linear"))))
  (set `self.Motion` """ + pick(has(PF, ',resonance,'), '1.0', '0.12') + """)
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Motion" (`self.Motion`))
  """ + gl.hush('EschatiaHush', done) + ')')
    # The mountain comes back over OPEN s from the moment the Pale is drawn in (OpenAt; a loaded game that already holds
    # ,pale, starts with it so: OpenAt's default is long ago): crystal to leaf and the white seams drained (MPC_Grove
    # Heal), the rings' light a little stronger.
    write(N, 'Move', """(fn `Move`
  (set `self.OpenT` (`KismetMathLibrary.FClamp` (/ (- """ + NOW + """ (`self.OpenAt`)) """ + '%.1f' % OPEN + """) 0.0 1.0))
  (bind _r """ + smooth('(`self.OpenT`)') + """)
  """ + light_lux('EschatiaRing', lerp('%.2f' % RING[0], '%.2f' % RING[1], '_r'), 'ring') + """
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Heal" _r))""")
    write(N, 'EventGraph', """(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.K2_SetTimer` self "Arrive" 0.5 false)
  (`KismetSystemLibrary.K2_SetTimer` self "State" 0.25 true)
  (`KismetSystemLibrary.K2_SetTimer` self "Move" 0.1 true))

(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (for r (`GameplayStatics.GetAllActorsWithTag` "EschatiaMotes")
    (`Actor.K2_SetActorLocation` r (`Actor.K2_GetActorLocation` p) false false)
    (`Actor.SetActorHiddenInGame` r (not """ + done + """)))
  (if (and """ + has(PF, ',resonance,') + """ (not (`@P.LinkPulling` p)))
    (`@P.PhysisLinkFind` p))
  (if """ + has(PF, ',reweave,') + """
    (`@P.PhysisWeaveFind` p)))""")
    comp(N)
    defaults(N, {'OpenAt': -1000.0})


# ---------------------------------------------------------------- BP_EschatiaCurrent

def current():
    """BP_ArdentCurrent's graph for Eschatia: tags EschatiaArrival (here) and EschatiaReturn (the Center), token ,trip_e,."""
    N = 'BP_EschatiaCurrent'
    for name, kind in (('Need', 'string'), ('Dest', 'int'), ('Radius', 'float')):
        var(N, name, kind, True)
    for name, kind in (('Stay', 'float'), ('Armed', 'bool'), ('Gone', 'bool')):
        var(N, name, kind)
    land = '\n    '.join("""(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (`Actor.K2_SetActorLocation` p (`Actor.K2_GetActorLocation` %s) false true)
      (`@P.PhysisCheckpoint` p (.x (`Actor.K2_GetActorLocation` %s)) (.y (`Actor.K2_GetActorLocation` %s)) (.z (`Actor.K2_GetActorLocation` %s))))"""
                           % ((spot, tag) + (spot,) * 4) for spot, tag in (('spot', 'EschatiaArrival'), ('back', 'EschatiaReturn')))
    ready = '(or %s %s)' % (empty('(`self.Need`)'), has(PF, '(`self.Need`)'))
    reach = pick('(> (`self.Radius`) 0.0)', '(`self.Radius`)', '180.0')
    gap = '(`self.GetDistanceTo` p)'
    glow_ = '(/ (`self.Stay`) 0.8)'
    cam = '(`GameplayStatics.GetPlayerCameraManager` 0)'
    write(N, 'EventGraph', """(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (if """ + has(PF, ',trip_e,') + """
    (set `@P.Flags` (`KismetStringLibrary.Replace` """ + PF + """ ",trip_e," "" "CaseSensitive") p)
    """ + land + """)
  (if (and (and """ + ready + """ (== (`self.Dest`) 1)) (and (not """ + has(PF, ',eschatia,') + ') (not ' + has(PF, ',es_currenthint,') + """)))
    (`@P.PhysisGive` p ",es_currenthint,")
    (`@P.PhysisQuest` p """ + lit(wrap(lore.QUEST_CURRENT)) + """))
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
        (`@P.PhysisEschatiaHome` p)
        (elif (== (`self.Dest`) 1)
          (`@P.PhysisToEschatia` p))))
    (elif (> (`self.Stay`) 0.0)
      (set `self.Stay` 0.0)
      (`PlayerCameraManager.StopCameraFade` """ + cam + """))))""")
    comp(N)
    defaults(N, {'Radius': 180.0})


# ---------------------------------------------------------------- BP_Physis

def physis_shells():
    P = 'BP_Physis'
    for name in ('PhysisToEschatia', 'PhysisEschatiaHome'):
        shell(P, name)
    comp(P)


def physis():
    P = 'BP_Physis'
    write(P, 'PhysisToEschatia', """(fn `PhysisToEschatia`
  (if (not """ + has(MINE, ',eschatia,') + """)
    (`self.PhysisGive` ",eschatia,"))
  (if (not """ + has(MINE, ',at_eschatia,') + """)
    (`self.PhysisGive` ",at_eschatia,"))
  (`self.PhysisGive` ",trip_e,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_Eschatia" true "nocine,load"))""" % ARRIVE_CM)
    write(P, 'PhysisEschatiaHome', """(fn `PhysisEschatiaHome`
  (set `self.Flags` (`KismetStringLibrary.Replace` (`self.Flags`) ",at_eschatia," "" "CaseSensitive"))
  (`self.PhysisGive` ",trip_e,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_CenterOfTheUniverse" true "nocine,load"))""" % HOME_CM)
    comp(P)


PARTS = {'director': director, 'current': current, 'physis': physis}
OWN = ('director', 'current', 'physis')

if __name__ == '__main__':
    import eschatia_shared
    PARTS.update(eschatia_shared.PARTS)
    parts = ARGS or list(OWN)
    print('Eschatia arrival %s cm, Center arrival %s cm' % (ARRIVE_CM, HOME_CM))
    if any(part in OWN for part in parts):
        physis_shells()
    for part in parts:
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
