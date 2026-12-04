"""Blueprint logic for level 12, Aithra, the City Under the Storm (Tools/aithra/README.md). Run from the project folder
with the editor open, after `aithra:blueprints` has made the Blueprint assets:
    python3 Tools/blueprint_logic/aithra_logic.py [director] [current] [physis] [shared] [hud] [relic] [music] [travel]

director  BP_AithraDirector: the arrival, tagged actors by token, the quests that follow from a token, the Eye seen
          (,ai_eye,), the Standing Bolt mending the Thunderhead until the Crown's vanes stop, the stand-down when the
          Mantle opens, the storm (lightning: a light shown for an instant, the sky lit from inside, thunder after it;
          the rain kept on Physis, hidden in the Eye), the sky opening (the dome torn open, the overcast light let fall,
          the low sun brought up, the charged seams drained through MPC_Grove Heal), the rain's and the Mantle's sound
          faded and the clear valley's faded in, and every frame the link's and the weave's aim
current   BP_AithraCurrent: the Divinity current between the Center's sanctum and the Lee
physis    BP_Physis: PhysisToAithra, PhysisAithraHome
shared    Aithra's branches in graphs other levels own: fidelity and augmentations, music, load, save and restore (world
          12), the menu's Continue (aithra_shared.py)
hud       BP_PhysisHUD.PageMap: Aithra's map page (after aithra:map_art)
relic     BP_Relic.RelicTag: Aithra's relics' own Logbook entries
music     PhysisMusicPick plays S_Music_Aithra (after aithra:audio)
travel    Still Point travel's table with Aithra's Still Points (ardent_travel.py, after Saved/Aithra/run/dump_stills.py)

Aithra teaches no ability: BP_LinkNode and BP_SettleBarrier (grove_logic.py), BP_Trace (halcyon_logic.py), BP_Weave
(arche_logic.py), BP_Unison (hesper_logic.py) play it as they are.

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
import physis_aithra_lore as lore  # noqa: E402
import physis_aithra_plan as plan  # noqa: E402

B = gl.B
var, shell, write, patch, comp, defaults, lit = gl.var, gl.shell, gl.write, gl.patch, gl.comp, gl.defaults, gl.lit
has, empty, same, vec, pick, snd = gl.has, gl.empty, gl.same, gl.vec, gl.pick, gl.snd
PHYSIS, NOW, TICK, PF, MINE = gl.PHYSIS, gl.NOW, gl.TICK, gl.PF, gl.MINE
AD = '/Game/Aithra/Audio/'
SOUNDS = {'travel': ('/Game/Arche/Audio/S_CurrentTravel', '/Game/Grove/Audio/S_CurrentTravel'), 'music': (AD + 'S_Music_Aithra', '/Game/Ardent/Audio/S_Music_Ardent'),
          'gate': ('/Game/Center/Audio/S_PuzzleSolved', '/Game/Audio/S_PickupDivinity'), 'mantle': ('/Game/Center/Audio/S_PuzzleSolved', '/Game/Audio/S_PickupDivinity'),
          'thunder': (AD + 'S_Thunder', '/Game/Audio/S_PickupDivinity')}
OPEN = 40.0              # seconds the sky takes to tear open once the keystone closes
OVERCAST = (1.6, .35)    # the overcast light's lux while the Mantle stands, and under the torn cloud (physis_aithra_level)
SUN_LUX = 9.0            # the low sun's lux once the sky is open
FLASH_GAP = (7.0, 19.0)  # seconds between lightning
THUNDER_GAP = (.6, 2.8)  # and from a flash to its thunder
BOSS_HEALTH = lore.AITHRA_ENEMIES[7][1]
EYE_SEEN = 2800.0        # cm from the Bolt: close enough to see it mend the Thunderhead
# Every encounter's token at Aithra: given when the Mantle opens, before the stand-down, so no fight announces itself won.
ENCOUNTERS = (',ai_rim,', ',ai_cg,', ',ai_tg,', ',ai_hg,', ',ai_gg,', ',ai_crown,', ',thunderhead,', ',ai_siege,')


def sound(key):
    own, other = SOUNDS[key]
    for path in (own, other, '/Game/Audio/S_PickupDivinity'):
        if (ROOT / ('Content' + path[5:] + '.uasset')).exists():
            return path
    return '/Game/Audio/S_PickupDivinity'


def terrain_top(x, y, reach=3.0):
    info = json.loads((ROOT / 'Art/Meshes/Aithra/height.json').read_text())
    hx, hy, cell, ny = info['half_x'], info['half_y'], info['cell'], int(info['ny'])
    nx = int(info['nx'])
    data = (ROOT / 'Art/Meshes/Aithra/height.bin').read_bytes()
    steps = int(reach / cell) + 1
    i0, j0 = int(round((x + hx) / cell)), int(round((y + hy) / cell))
    return max(struct.unpack_from('<f', data, 4 * (i * ny + j))[0]
               for i in range(i0 - steps, i0 + steps + 1) for j in range(j0 - steps, j0 + steps + 1) if 0 <= i < nx and 0 <= j < ny)


ARRIVE = plan.LEE_STILL
ARRIVE_CM = (ARRIVE[0] * 100.0, ARRIVE[1] * 100.0, round((terrain_top(*ARRIVE) + 1.6) * 100.0))
# The Center: the temple's top tier, west-south-west of the Heartbloom; she comes back 11 m out from it (TargetPoint
# AithraReturn, placed by aithra:portal).
_B = math.radians(247.5)
HOME_CM = (round(76000.0 + math.cos(_B) * 1100.0, 1), round(math.sin(_B) * 1100.0, 1), 4000.0 + 130.0)


def wrap(text):
    """gl.wrap on each paragraph of a message: the '~' breaks already in it are kept (gl.wrap alone counts across them, so
    a paragraph's first line came out short or long)."""
    return '~'.join(gl.wrap(part) for part in text.split('~'))


def smooth(t):
    return '(* (* %s %s) (- 3.0 (* 2.0 %s)))' % (t, t, t)


def lerp(a, b, t):
    return '(`KismetMathLibrary.Lerp` %s %s %s)' % (a, b, t)


def dome_data(index, value, name='sky'):
    """Sets custom primitive data `index` on the storm sky's dome."""
    return """(for %s (`GameplayStatics.GetAllActorsWithTag` "AithraSky")
    (bind %s_dome (cast `/Script/Engine.StaticMeshActor` %s))
    (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`StaticMeshActor.StaticMeshComponent` %s_dome) %d %s))""" % (name, name, name, name, index, value)


def light_lux(tag, value, name):
    return """(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
    (bind %s_light (cast `/Script/Engine.DirectionalLight` %s))
    (`LightComponent.SetIntensity` (`Light.LightComponent` %s_light) %s))""" % (name, tag, name, name, name, value)


# ---------------------------------------------------------------- BP_AithraDirector

def director():
    N = 'BP_AithraDirector'
    for name, kind in (('Motion', 'float'), ('OpenAt', 'float'), ('OpenT', 'float'), ('Live', 'bool'), ('Hushed', 'bool'), ('Cleared', 'bool')):
        var(N, name, kind)
    for name in ('Arrive', 'State', 'Move', 'Flash', 'Unflash', 'Thunder'):
        shell(N, name)
    write(N, 'Arrive', """(fn `Arrive`
  """ + PHYSIS + """
  (if (not """ + has(PF, ',aithra,') + """)
    (`@P.PhysisGive` p ",aithra,"))
  (if (not """ + has(PF, ',at_aithra,') + """)
    (`@P.PhysisGive` p ",at_aithra,"))
  (if (and (not """ + has(PF, ',ai_q_arrive,') + ') (not ' + has(PF, ',vaelun_a,') + """))
    (`@P.PhysisGive` p ",ai_q_arrive,")
    (`@P.PhysisQuest` p """ + lit(lore.QUEST_ARRIVE) + """))
  (if (not """ + has(PF, ',aithra_seen,') + """)
    (`@P.PhysisGive` p ",aithra_seen,")
    (`@P.PhysisSay` p """ + lit(lore.MESSAGES['arrive']) + """)
    (`@P.PhysisNarrate` p """ + lit(lore.ARRIVAL_LINE[0]) + """))
  (if (not """ + has(PF, ',mantle,') + """)
    (set `self.OpenAt` 1000000000.0)))""")
    done = has(PF, ',mantle,')
    give_all = '\n    '.join('(if (not %s)\n      (`@P.PhysisGive` p "%s"))' % (has(PF, token), token) for token in ENCOUNTERS)
    hearth = vec('%.1f' % (plan.SPIRE[0] * 100.0), '%.1f' % (plan.SPIRE[1] * 100.0), '%.1f' % (plan.EYE_Z * 100.0 + 100.0))
    gap = '(`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation` p) %s)' % hearth
    write(N, 'State', """(fn `State`
  """ + PHYSIS + """
  """ + gl.tagged('AithraScar', done, 'scar') + """
  """ + gl.tagged('AithraBloom', '(not %s)' % done, 'bloom') + """
  """ + gl.tagged('AithraGate', has(PF, ',ai_gate,'), 'gate') + """
  """ + gl.tagged('AithraBolt', has(PF, ',ai_crown,'), 'bolt') + """
  """ + gl.tagged('AithraKeep', has(PF, ',thunderhead,'), 'door') + """
  """ + gl.tagged('AithraGnomon', has(PF, ',ai_sky,'), 'gnomon') + """
  """ + gl.once(',ai_q_anchors,', has(PF, ',ai_spate,'), '(`@P.PhysisQuest` p %s)' % lit(lore.QUEST_ANCHORS)) + """
  """ + gl.once(',ai_q_gate,', has(PF, ',ai_gate,'), '(`@P.PhysisQuest` p %s)' % lit(lore.QUEST_GATE)) + """
  (if (and (and """ + has(PF, ',ai_gate,') + ' (not ' + has(PF, ',ai_eye,') + """)) (< """ + gap + ' %.1f' % EYE_SEEN + """))
    (`@P.PhysisGive` p ",ai_eye,"))
  """ + gl.once(',ai_q_bolt,', '(and %s (not %s))' % (has(PF, ',ai_eye,'), has(PF, ',ai_crown,')),
                '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)' % (lit(lore.QUEST_BOLT), lit(wrap(lore.MESSAGES['eye'])))) + """
  (if (not """ + has(PF, ',ai_crown,') + """)
    (for c (`GameplayStatics.GetAllActorsWithTag` "AithraThunderhead")
      (bind boss (cast `@D` c))
      (if (`KismetSystemLibrary.IsValid` boss)
        (if (< (`@D.Health` boss) """ + str(BOSS_HEALTH) + """)
          (set `@D.Health` """ + str(BOSS_HEALTH) + """ boss)))))
  """ + gl.once(',ai_q_mantle,', done, '(`@P.PhysisQuest` p %s)\n    (`@P.PhysisSay` p %s)\n    %s'
                % (lit(lore.QUEST_VAELUN), lit(wrap(lore.MESSAGES['mantle'])), snd(sound('mantle'), .9))) + """
  """ + gl.once(',ai_rung,', '(and %s %s)' % (done, has(PF, ',met_TirrenThanks,')), '(`@P.PhysisSay` p "A chime is ringing in Lower Aithra.")') + """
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
  (for r (`GameplayStatics.GetAllActorsWithTag` "AithraTraceRamp")
    (bind past (cast `@BBP_Trace` (`Actor.GetAttachParentActor` r)))
    (if (`KismetSystemLibrary.IsValid` past)
      (`Actor.SetActorEnableCollision` r (`@BBP_Trace.Solid` past))))
  (if (and """ + done + """ (not (`self.Cleared`)))
    (set `self.Cleared` true)
    (for w (`GameplayStatics.GetAllActorsWithTag` "AithraClearSound")
      (bind clear (cast `/Script/Engine.AmbientSound` w))
      (if (`KismetSystemLibrary.IsValid` clear)
        (`AudioComponent.FadeIn` (`AmbientSound.AudioComponent` clear) """ + pick('(`self.Live`)', '8.0', '0.05') + """ 1.0 0.0 "Linear"))))
  (set `self.Motion` """ + pick(has(PF, ',resonance,'), '1.0', '0.12') + """)
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Motion" (`self.Motion`))
  """ + gl.hush('AithraHush', done) + ')')
    # The sky opens over OPEN s from the moment the keystone closes (OpenAt; a loaded game that already holds ,mantle,
    # starts with it open: OpenAt's default is long ago). The dome tears (custom primitive data 0), the overcast light
    # falls, the low sun comes up, and the charged seams drain (MPC_Grove Heal).
    write(N, 'Move', """(fn `Move`
  (set `self.OpenT` (`KismetMathLibrary.FClamp` (/ (- """ + NOW + """ (`self.OpenAt`)) """ + '%.1f' % OPEN + """) 0.0 1.0))
  (bind _r """ + smooth('(`self.OpenT`)') + """)
  """ + dome_data(0, '_r') + """
  """ + light_lux('AithraOvercast', lerp('%.2f' % OVERCAST[0], '%.2f' % OVERCAST[1], '_r'), 'grey') + """
  """ + light_lux('AithraSun', lerp('0.0', '%.2f' % SUN_LUX, '_r'), 'sun') + """
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Heal" _r))""")
    # Lightning: the flash light shown for an instant and the sky lit from inside (custom primitive data 1); its
    # thunder follows after a moment; the next flash is 7 to 19 s on. None once the Mantle has opened.
    write(N, 'Flash', """(fn `Flash`
  """ + PHYSIS + """
  (if (not """ + done + """)
    (for f (`GameplayStatics.GetAllActorsWithTag` "AithraFlash")
      (`Actor.SetActorHiddenInGame` f false))
    """ + dome_data(1, '1.0', 'lit') + """
    (`KismetSystemLibrary.K2_SetTimer` self "Unflash" (`KismetMathLibrary.RandomFloatInRange` 0.08 0.2) false)
    (`KismetSystemLibrary.K2_SetTimer` self "Thunder" (`KismetMathLibrary.RandomFloatInRange` %.1f %.1f) false)))""" % THUNDER_GAP)
    write(N, 'Unflash', """(fn `Unflash`
  (for f (`GameplayStatics.GetAllActorsWithTag` "AithraFlash")
    (`Actor.SetActorHiddenInGame` f true))
  """ + dome_data(1, '0.0', 'unlit') + """
  (`KismetSystemLibrary.K2_SetTimer` self "Flash" (`KismetMathLibrary.RandomFloatInRange` %.1f %.1f) false))""" % FLASH_GAP)
    write(N, 'Thunder', """(fn `Thunder`
  (`GameplayStatics.PlaySound2D` "%s.%s" (`KismetMathLibrary.RandomFloatInRange` 0.35 0.9)))""" % (sound('thunder'), sound('thunder').split('/')[-1]))
    spire = vec('%.1f' % (plan.SPIRE[0] * 100.0), '%.1f' % (plan.SPIRE[1] * 100.0), '(.z (`Actor.K2_GetActorLocation` p))')
    dry = '(or %s (< (`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation` p) %s) %.1f))' % (done, spire, (plan.RING_R - 1.5) * 100.0)
    write(N, 'EventGraph', """(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.K2_SetTimer` self "Arrive" 0.5 false)
  (`KismetSystemLibrary.K2_SetTimer` self "State" 0.25 true)
  (`KismetSystemLibrary.K2_SetTimer` self "Move" 0.1 true)
  (`KismetSystemLibrary.K2_SetTimer` self "Flash" 6.0 false))

(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (for r (`GameplayStatics.GetAllActorsWithTag` "AithraRain")
    (`Actor.K2_SetActorLocation` r (`Actor.K2_GetActorLocation` p) false false)
    (`Actor.SetActorHiddenInGame` r """ + dry + """))
  (if (and """ + has(PF, ',resonance,') + """ (not (`@P.LinkPulling` p)))
    (`@P.PhysisLinkFind` p))
  (if """ + has(PF, ',reweave,') + """
    (`@P.PhysisWeaveFind` p)))""")
    comp(N)
    defaults(N, {'OpenAt': -1000.0})


# ---------------------------------------------------------------- BP_AithraCurrent

def current():
    """BP_ArdentCurrent's graph for Aithra: tags AithraArrival (here) and AithraReturn (the Center), token ,trip_i,."""
    N = 'BP_AithraCurrent'
    for name, kind in (('Need', 'string'), ('Dest', 'int'), ('Radius', 'float')):
        var(N, name, kind, True)
    for name, kind in (('Stay', 'float'), ('Armed', 'bool'), ('Gone', 'bool')):
        var(N, name, kind)
    land = '\n    '.join("""(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (`Actor.K2_SetActorLocation` p (`Actor.K2_GetActorLocation` %s) false true)
      (`@P.PhysisCheckpoint` p (.x (`Actor.K2_GetActorLocation` %s)) (.y (`Actor.K2_GetActorLocation` %s)) (.z (`Actor.K2_GetActorLocation` %s))))"""
                           % ((spot, tag) + (spot,) * 4) for spot, tag in (('spot', 'AithraArrival'), ('back', 'AithraReturn')))
    ready = '(or %s %s)' % (empty('(`self.Need`)'), has(PF, '(`self.Need`)'))
    reach = pick('(> (`self.Radius`) 0.0)', '(`self.Radius`)', '180.0')
    gap = '(`self.GetDistanceTo` p)'
    glow_ = '(/ (`self.Stay`) 0.8)'
    cam = '(`GameplayStatics.GetPlayerCameraManager` 0)'
    write(N, 'EventGraph', """(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (if """ + has(PF, ',trip_i,') + """
    (set `@P.Flags` (`KismetStringLibrary.Replace` """ + PF + """ ",trip_i," "" "CaseSensitive") p)
    """ + land + """)
  (if (and (and """ + ready + """ (== (`self.Dest`) 1)) (and (not """ + has(PF, ',aithra,') + ') (not ' + has(PF, ',ai_currenthint,') + """)))
    (`@P.PhysisGive` p ",ai_currenthint,")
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
        (`@P.PhysisAithraHome` p)
        (elif (== (`self.Dest`) 1)
          (`@P.PhysisToAithra` p))))
    (elif (> (`self.Stay`) 0.0)
      (set `self.Stay` 0.0)
      (`PlayerCameraManager.StopCameraFade` """ + cam + """))))""")
    comp(N)
    defaults(N, {'Radius': 180.0})


# ---------------------------------------------------------------- BP_Physis

def physis_shells():
    P = 'BP_Physis'
    for name in ('PhysisToAithra', 'PhysisAithraHome'):
        shell(P, name)
    comp(P)


def physis():
    P = 'BP_Physis'
    write(P, 'PhysisToAithra', """(fn `PhysisToAithra`
  (if (not """ + has(MINE, ',aithra,') + """)
    (`self.PhysisGive` ",aithra,"))
  (if (not """ + has(MINE, ',at_aithra,') + """)
    (`self.PhysisGive` ",at_aithra,"))
  (`self.PhysisGive` ",trip_i,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_Aithra" true "nocine,load"))""" % ARRIVE_CM)
    write(P, 'PhysisAithraHome', """(fn `PhysisAithraHome`
  (set `self.Flags` (`KismetStringLibrary.Replace` (`self.Flags`) ",at_aithra," "" "CaseSensitive"))
  (`self.PhysisGive` ",trip_i,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_CenterOfTheUniverse" true "nocine,load"))""" % HOME_CM)
    comp(P)


PARTS = {'director': director, 'current': current, 'physis': physis}
OWN = ('director', 'current', 'physis')

if __name__ == '__main__':
    import aithra_shared
    PARTS.update(aithra_shared.PARTS)
    parts = ARGS or list(OWN)
    print('Aithra arrival %s cm, Center arrival %s cm' % (ARRIVE_CM, HOME_CM))
    if any(part in OWN for part in parts):
        physis_shells()
    for part in parts:
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
