"""Blueprint logic for level 13, Fallow, the City Given Back (Tools/fallow/README.md). Run from the project folder
with the editor open, after `fallow:blueprints` has made the Blueprint assets:
    python3 Tools/blueprint_logic/fallow_logic.py [director] [current] [physis] [shared] [hud] [relic] [music] [travel]

director  BP_FallowDirector: the arrival, tagged actors by token, ,fa_cut, when she first stands north of the Cut, the
          quests that follow from a token, the Adjutant mended while any Repeater sounds (and seen so: ,fa_seen,), the
          Cipher's carrier kept out of reach until Roth has spoken, the stand-down when the Cipher is settled, the sun
          warmed and the red seams drained through MPC_Grove Heal, the Cipher's hum faded and the full chorus faded in,
          the blossom kept on Physis, and every frame the link's and the weave's aim
current   BP_FallowCurrent: the Divinity current between the Center's sanctum and the Verge
physis    BP_Physis: PhysisToFallow, PhysisFallowHome
shared    Fallow's branches in graphs other levels own: fidelity and augmentations, music, load, save and restore (world
          13), the menu's Continue (fallow_shared.py)
hud       BP_PhysisHUD.PageMap: Fallow's map page (after fallow:map_art)
relic     BP_Relic.RelicTag: Fallow's relics' own Logbook entries
music     PhysisMusicPick plays S_Music_Fallow (after fallow:audio)
travel    Still Point travel's table with Fallow's Still Points (ardent_travel.py, after Saved/Ardent/run/dump_stills.py)

Fallow teaches no ability. It stands on grove_logic.py's helpers (the 5.9 dialect layer: var, shell, write, patch, comp,
save). In the text below @P is BP_Physis, @D BP_TrainingDrone, @B the Blueprint folder.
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
import physis_fallow_lore as lore  # noqa: E402
import physis_fallow_plan as plan  # noqa: E402

B = gl.B
var, shell, write, patch, comp, defaults, lit = gl.var, gl.shell, gl.write, gl.patch, gl.comp, gl.defaults, gl.lit
has, empty, same, vec, pick, snd = gl.has, gl.empty, gl.same, gl.vec, gl.pick, gl.snd
PHYSIS, NOW, TICK, PF, MINE = gl.PHYSIS, gl.NOW, gl.TICK, gl.PF, gl.MINE
AD = '/Game/Fallow/Audio/'
SOUNDS = {'travel': ('/Game/Arche/Audio/S_CurrentTravel', '/Game/Grove/Audio/S_CurrentTravel'), 'music': (AD + 'S_Music_Fallow', '/Game/Aithra/Audio/S_Music_Aithra'),
          'cipher': ('/Game/Center/Audio/S_PuzzleSolved', '/Game/Audio/S_PickupDivinity')}
OPEN = 30.0              # seconds the light takes to warm once the Cipher is settled
SUN = (16.0, 18.0)       # the sun's lux before and after (physis_fallow_level)
BOSS_HEALTH = lore.FALLOW_ENEMIES[7][1]
CLOSE_SEEN = 2800.0      # cm from the Close's middle: close enough to see the Cipher mend the Adjutant
# Every encounter's token at Fallow: given when the Cipher is settled, before the stand-down, so no fight announces itself won.
ENCOUNTERS = (',fa_bank,', ',fa_lg,', ',fa_bg,', ',fa_sg,', ',fa_gg,', ',fa_xg,', ',fa_horns,', ',adjutant,', ',fa_harrow,')
NORTH_OF_CUT = (plan.CUT_X + plan.CUT_WAVE + plan.CUT_RIM + 1.5) * 100.0
CIPHER_CM = (lore.CIPHER_SPOT[0] * 100.0, lore.CIPHER_SPOT[1] * 100.0, plan.CLOSE_Z * 100.0 + 13.0)


def sound(key):
    own, other = SOUNDS[key]
    for path in (own, other, '/Game/Audio/S_PickupDivinity'):
        if (ROOT / ('Content' + path[5:] + '.uasset')).exists():
            return path
    return '/Game/Audio/S_PickupDivinity'


def terrain_top(x, y, reach=3.0):
    info = json.loads((ROOT / 'Art/Meshes/Fallow/height.json').read_text())
    hx, hy, cell, ny = info['half_x'], info['half_y'], info['cell'], int(info['ny'])
    nx = int(info['nx'])
    data = (ROOT / 'Art/Meshes/Fallow/height.bin').read_bytes()
    steps = int(reach / cell) + 1
    i0, j0 = int(round((x + hx) / cell)), int(round((y + hy) / cell))
    return max(struct.unpack_from('<f', data, 4 * (i * ny + j))[0]
               for i in range(i0 - steps, i0 + steps + 1) for j in range(j0 - steps, j0 + steps + 1) if 0 <= i < nx and 0 <= j < ny)


ARRIVE = plan.VERGE_STILL
ARRIVE_CM = (ARRIVE[0] * 100.0, ARRIVE[1] * 100.0, round((terrain_top(*ARRIVE) + 1.6) * 100.0))
# The Center: the temple's top tier, west-south-west of the Heartbloom; she comes back 11 m out from it (TargetPoint
# FallowReturn, placed by fallow:portal).
_B = math.radians(112.5)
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


# ---------------------------------------------------------------- BP_FallowDirector

def director():
    N = 'BP_FallowDirector'
    for name, kind in (('Motion', 'float'), ('OpenAt', 'float'), ('OpenT', 'float'), ('Live', 'bool'), ('Hushed', 'bool'), ('Cleared', 'bool')):
        var(N, name, kind)
    for name in ('Arrive', 'State', 'Move'):
        shell(N, name)
    write(N, 'Arrive', """(fn `Arrive`
  """ + PHYSIS + """
  (if (not """ + has(PF, ',fallow,') + """)
    (`@P.PhysisGive` p ",fallow,"))
  (if (not """ + has(PF, ',at_fallow,') + """)
    (`@P.PhysisGive` p ",at_fallow,"))
  (if (and (not """ + has(PF, ',fa_q_arrive,') + ') (not ' + has(PF, ',cassian_f,') + """))
    (`@P.PhysisGive` p ",fa_q_arrive,")
    (`@P.PhysisQuest` p """ + lit(wrap(lore.QUEST_ARRIVE)) + """))
  (if (not """ + has(PF, ',fallow_seen,') + """)
    (`@P.PhysisGive` p ",fallow_seen,")
    (`@P.PhysisSay` p """ + lit(lore.MESSAGES['arrive']) + """)
    (`@P.PhysisNarrate` p """ + lit(lore.ARRIVAL_LINE[0]) + """))
  (if (not """ + has(PF, ',cipher,') + """)
    (set `self.OpenAt` 1000000000.0)))""")
    done = has(PF, ',cipher,')
    quiet = has(PF, ',fa_quiet,')
    horns = has(PF, ',fa_horns,')
    give_all = '\n    '.join('(if (not %s)\n      (`@P.PhysisGive` p "%s"))' % (has(PF, token), token) for token in ENCOUNTERS)
    court = vec('%.1f' % (plan.CLOSE[0] * 100.0), '%.1f' % (plan.CLOSE[1] * 100.0), '%.1f' % (plan.CLOSE_Z * 100.0 + 100.0))
    gap = '(`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation` p) %s)' % court
    here = vec('%.1f' % CIPHER_CM[0], '%.1f' % CIPHER_CM[1], '%.1f' % CIPHER_CM[2])
    away = vec('%.1f' % CIPHER_CM[0], '%.1f' % CIPHER_CM[1], '%.1f' % (CIPHER_CM[2] - 60000.0))
    write(N, 'State', """(fn `State`
  """ + PHYSIS + """
  """ + gl.tagged('FallowScar', done, 'scar') + """
  """ + gl.tagged('FallowBloom', '(not %s)' % done, 'bloom') + """
  """ + gl.tagged('FallowGate', horns, 'gate') + """
  """ + gl.tagged('FallowFeed', quiet, 'feed') + """
  """ + gl.tagged('FallowHall', has(PF, ',adjutant,'), 'door') + """
  """ + gl.tagged('FallowClock', has(PF, ',fa_record,'), 'clock') + """
  (if (and (not """ + has(PF, ',fa_cut,') + """) (> (.x (`Actor.K2_GetActorLocation` p)) """ + '%.1f' % NORTH_OF_CUT + """))
    (`@P.PhysisGive` p ",fa_cut,"))
  """ + gl.once(',fa_q_four,', has(PF, ',fa_cut,'), '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)' % (lit(wrap(lore.QUEST_FOUR)), lit(wrap(lore.MESSAGES['cut'])))) + """
  (if (and (and """ + horns + ' (not ' + quiet + ')) (and (not ' + has(PF, ',fa_seen,') + ') (< ' + gap + ' %.1f' % CLOSE_SEEN + """)))
    (`@P.PhysisGive` p ",fa_seen,"))
  """ + gl.once(',fa_q_feed,', '(and %s (not %s))' % (has(PF, ',fa_seen,'), quiet),
                '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)' % (lit(wrap(lore.QUEST_FEED)), lit(wrap(lore.MESSAGES['seen'])))) + """
  """ + gl.once(',fa_q_adj,', '(and (and %s %s) (not %s))' % (quiet, horns, has(PF, ',adjutant,')), '(`@P.PhysisQuest` p %s)' % lit(wrap(lore.QUEST_ADJUTANT))) + """
  (if (not """ + quiet + """)
    (for c (`GameplayStatics.GetAllActorsWithTag` "FallowAdjutant")
      (bind boss (cast `@D` c))
      (if (`KismetSystemLibrary.IsValid` boss)
        (if (< (`@D.Health` boss) """ + str(BOSS_HEALTH) + """)
          (set `@D.Health` """ + str(BOSS_HEALTH) + """ boss)))))
  (for k (`GameplayStatics.GetAllActorsWithTag` "FallowCipher")
    (`Actor.K2_SetActorLocation` k """ + pick(has(PF, ',fa_roth,'), here, away) + """ false true))
  """ + gl.once(',fa_q_cipher,', '(and %s (not %s))' % (has(PF, ',fa_roth,'), done),
                '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)' % (lit(wrap(lore.QUEST_CIPHER)), lit(wrap(lore.MESSAGES['roth'])))) + """
  """ + gl.once(',fa_q_done,', done, '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)\n    %s'
                % (lit(wrap(lore.QUEST_CASSIAN)), lit(wrap(lore.MESSAGES['cipher'])), snd(sound('cipher'), .9))) + """
  """ + gl.once(',fa_planted,', '(and %s %s)' % (done, has(PF, ',met_TillerThanks,')), '(`@P.PhysisSay` p %s)' % lit(wrap(lore.MESSAGES['planted']))) + """
  (if (and (and """ + done + ' ' + has(PF, ',met_MarenRecord,') + ') (not ' + has(PF, ',fa_maren_after,') + """))
    (`@P.PhysisGive` p ",fa_maren_after,"))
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
  (for r (`GameplayStatics.GetAllActorsWithTag` "FallowTraceRamp")
    (bind past (cast `@BBP_Trace` (`Actor.GetAttachParentActor` r)))
    (if (`KismetSystemLibrary.IsValid` past)
      (`Actor.SetActorEnableCollision` r (`@BBP_Trace.Solid` past))))
  (if (and """ + done + """ (not (`self.Cleared`)))
    (set `self.Cleared` true)
    (for w (`GameplayStatics.GetAllActorsWithTag` "FallowClearSound")
      (bind clear (cast `/Script/Engine.AmbientSound` w))
      (if (`KismetSystemLibrary.IsValid` clear)
        (`AudioComponent.FadeIn` (`AmbientSound.AudioComponent` clear) """ + pick('(`self.Live`)', '8.0', '0.05') + """ 1.0 0.0 "Linear"))))
  (set `self.Motion` """ + pick(has(PF, ',resonance,'), '1.0', '0.12') + """)
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Motion" (`self.Motion`))
  """ + gl.hush('FallowHush', done) + ')')
    # The light warms over OPEN s from the moment the Cipher is settled (OpenAt; a loaded game that already holds
    # ,cipher, starts with it so: OpenAt's default is long ago), and the red seams drain (MPC_Grove Heal).
    write(N, 'Move', """(fn `Move`
  (set `self.OpenT` (`KismetMathLibrary.FClamp` (/ (- """ + NOW + """ (`self.OpenAt`)) """ + '%.1f' % OPEN + """) 0.0 1.0))
  (bind _r """ + smooth('(`self.OpenT`)') + """)
  """ + light_lux('FallowSun', lerp('%.2f' % SUN[0], '%.2f' % SUN[1], '_r'), 'sun') + """
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Heal" _r))""")
    write(N, 'EventGraph', """(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.K2_SetTimer` self "Arrive" 0.5 false)
  (`KismetSystemLibrary.K2_SetTimer` self "State" 0.25 true)
  (`KismetSystemLibrary.K2_SetTimer` self "Move" 0.1 true))

(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (for r (`GameplayStatics.GetAllActorsWithTag` "FallowPetals")
    (`Actor.K2_SetActorLocation` r (`Actor.K2_GetActorLocation` p) false false)
    (`Actor.SetActorHiddenInGame` r (not """ + done + """)))
  (if (and """ + has(PF, ',resonance,') + """ (not (`@P.LinkPulling` p)))
    (`@P.PhysisLinkFind` p))
  (if """ + has(PF, ',reweave,') + """
    (`@P.PhysisWeaveFind` p)))""")
    comp(N)
    defaults(N, {'OpenAt': -1000.0})


# ---------------------------------------------------------------- BP_FallowCurrent

def current():
    """BP_ArdentCurrent's graph for Fallow: tags FallowArrival (here) and FallowReturn (the Center), token ,trip_f,."""
    N = 'BP_FallowCurrent'
    for name, kind in (('Need', 'string'), ('Dest', 'int'), ('Radius', 'float')):
        var(N, name, kind, True)
    for name, kind in (('Stay', 'float'), ('Armed', 'bool'), ('Gone', 'bool')):
        var(N, name, kind)
    land = '\n    '.join("""(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (`Actor.K2_SetActorLocation` p (`Actor.K2_GetActorLocation` %s) false true)
      (`@P.PhysisCheckpoint` p (.x (`Actor.K2_GetActorLocation` %s)) (.y (`Actor.K2_GetActorLocation` %s)) (.z (`Actor.K2_GetActorLocation` %s))))"""
                           % ((spot, tag) + (spot,) * 4) for spot, tag in (('spot', 'FallowArrival'), ('back', 'FallowReturn')))
    ready = '(or %s %s)' % (empty('(`self.Need`)'), has(PF, '(`self.Need`)'))
    reach = pick('(> (`self.Radius`) 0.0)', '(`self.Radius`)', '180.0')
    gap = '(`self.GetDistanceTo` p)'
    glow_ = '(/ (`self.Stay`) 0.8)'
    cam = '(`GameplayStatics.GetPlayerCameraManager` 0)'
    write(N, 'EventGraph', """(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (if """ + has(PF, ',trip_f,') + """
    (set `@P.Flags` (`KismetStringLibrary.Replace` """ + PF + """ ",trip_f," "" "CaseSensitive") p)
    """ + land + """)
  (if (and (and """ + ready + """ (== (`self.Dest`) 1)) (and (not """ + has(PF, ',fallow,') + ') (not ' + has(PF, ',fa_currenthint,') + """)))
    (`@P.PhysisGive` p ",fa_currenthint,")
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
        (`@P.PhysisFallowHome` p)
        (elif (== (`self.Dest`) 1)
          (`@P.PhysisToFallow` p))))
    (elif (> (`self.Stay`) 0.0)
      (set `self.Stay` 0.0)
      (`PlayerCameraManager.StopCameraFade` """ + cam + """))))""")
    comp(N)
    defaults(N, {'Radius': 180.0})


# ---------------------------------------------------------------- BP_Physis

def physis_shells():
    P = 'BP_Physis'
    for name in ('PhysisToFallow', 'PhysisFallowHome'):
        shell(P, name)
    comp(P)


def physis():
    P = 'BP_Physis'
    write(P, 'PhysisToFallow', """(fn `PhysisToFallow`
  (if (not """ + has(MINE, ',fallow,') + """)
    (`self.PhysisGive` ",fallow,"))
  (if (not """ + has(MINE, ',at_fallow,') + """)
    (`self.PhysisGive` ",at_fallow,"))
  (`self.PhysisGive` ",trip_f,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_Fallow" true "nocine,load"))""" % ARRIVE_CM)
    write(P, 'PhysisFallowHome', """(fn `PhysisFallowHome`
  (set `self.Flags` (`KismetStringLibrary.Replace` (`self.Flags`) ",at_fallow," "" "CaseSensitive"))
  (`self.PhysisGive` ",trip_f,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_CenterOfTheUniverse" true "nocine,load"))""" % HOME_CM)
    comp(P)


PARTS = {'director': director, 'current': current, 'physis': physis}
OWN = ('director', 'current', 'physis')

if __name__ == '__main__':
    import fallow_shared
    PARTS.update(fallow_shared.PARTS)
    parts = ARGS or list(OWN)
    print('Fallow arrival %s cm, Center arrival %s cm' % (ARRIVE_CM, HOME_CM))
    if any(part in OWN for part in parts):
        physis_shells()
    for part in parts:
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
