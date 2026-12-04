"""Blueprint logic for level 9, Asteria, the City of Hidden Stars (Tools/asteria/README.md). Run from the project folder
with the editor open, after `asteria:blueprints` has made the Blueprint assets:
    python3 Tools/blueprint_logic/asteria_logic.py [director] [current] [physis] [shared] [hud] [relic] [music]

director  BP_AsteriaDirector: the arrival, tagged actors by token, the quests that follow from a token, the way into the
          Night Within and back out, falling in the Night Within, the stars coming out (the sky dome tagged AsteriaSky,
          its custom primitive data 0; the moon tagged AsteriaMoon), the hush
current   BP_AsteriaCurrent: the Divinity current between the Center's sanctum and the Moon Gate
physis    BP_Physis: PhysisToAsteria, PhysisAsteriaHome
shared    Asteria branches in graphs other levels own: fidelity and augmentations, music, load, save and restore, the
          menu's Continue (asteria_shared.py)
hud       BP_PhysisHUD.PageMap: Asteria's map page (after asteria:map_art)
relic     BP_Relic.RelicTag: Asteria's relics' own Logbook entries
music     PhysisMusicPick plays S_Music_Asteria (after asteria:audio)

Asteria teaches no ability: BP_Weave (arche_logic.py), BP_Unison (hesper_logic.py), BP_Stilled and BP_SitWith
(morrow_logic.py) play it as they are.

It stands on grove_logic.py's helpers (the 5.9 dialect layer: var, shell, write, patch, comp, save). In the text
below @P is BP_Physis, @B the Blueprint folder.
"""
import json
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
import physis_asteria_lore as lore  # noqa: E402
import physis_asteria_plan as plan  # noqa: E402

B = gl.B
var, shell, write, patch, comp, defaults, lit = gl.var, gl.shell, gl.write, gl.patch, gl.comp, gl.defaults, gl.lit
has, empty, same, vec, pick, snd = gl.has, gl.empty, gl.same, gl.vec, gl.pick, gl.snd
PHYSIS, NOW, TICK, PF, MINE = gl.PHYSIS, gl.NOW, gl.TICK, gl.PF, gl.MINE
AS = '/Game/Asteria/Audio/'
SOUNDS = {'travel': (AS + 'S_CurrentTravel', '/Game/Arche/Audio/S_CurrentTravel'), 'music': (AS + 'S_Music_Asteria', '/Game/Hesper/Audio/S_Music_Hesper'),
          'inner': (AS + 'S_Inner', '/Game/Morrow/Audio/S_Inner')}
STARRISE = 30.0          # seconds the stars take to come out once the Averted is sat with
MOON_FROM, MOON_TO = 1.1, 1.6     # the moonlight before and after (physis_asteria_level MOON_LUX, LIFTED_LUX)
INNER_X = 1000.0         # plan metres: east of this is the Night Within (a death or a load outside it while she is in it brings her back)


def sound(key):
    own, other = SOUNDS[key]
    for path in (own, other, '/Game/Audio/S_PickupDivinity'):
        if (ROOT / ('Content' + path[5:] + '.uasset')).exists():
            return path
    return '/Game/Audio/S_PickupDivinity'


def terrain_top(x, y, reach=3.0):
    info = json.loads((ROOT / 'Art/Meshes/Asteria/height.json').read_text())
    hx, hy, cell, ny = info['half_x'], info['half_y'], info['cell'], int(info['ny'])
    nx = int(info['nx'])
    data = (ROOT / 'Art/Meshes/Asteria/height.bin').read_bytes()
    steps = int(reach / cell) + 1
    i0, j0 = int(round((x + hx) / cell)), int(round((y + hy) / cell))
    return max(struct.unpack_from('<f', data, 4 * (i * ny + j))[0]
               for i in range(i0 - steps, i0 + steps + 1) for j in range(j0 - steps, j0 + steps + 1) if 0 <= i < nx and 0 <= j < ny)


ARRIVE = plan.GATE_STILL
ARRIVE_CM = (ARRIVE[0] * 100.0, ARRIVE[1] * 100.0, round((terrain_top(*ARRIVE) + 1.6) * 100.0))
# The Center: the temple's top tier, south-west of the Heartbloom; she comes back 11 m out from it (TargetPoint
# AsteriaReturn, placed by asteria:portal).
HOME_CM = (76000.0 - 778.0, -778.0, 4000.0 + 130.0)


def lerp(a, b, t):
    return '(`KismetMathLibrary.Lerp` %s %s %s)' % (a, b, t)


# ---------------------------------------------------------------- BP_AsteriaDirector

def director():
    N = 'BP_AsteriaDirector'
    for name, kind in (('Motion', 'float'), ('Rise', 'float'), ('StarsAt', 'float'), ('Live', 'bool'), ('Hushed', 'bool')):
        var(N, name, kind)
    for name in ('Arrive', 'State', 'Stars'):
        shell(N, name)
    write(N, 'Arrive', """(fn `Arrive`
  """ + PHYSIS + """
  (if (not """ + has(PF, ',asteria,') + """)
    (`@P.PhysisGive` p ",asteria,"))
  (if (not """ + has(PF, ',at_asteria,') + """)
    (`@P.PhysisGive` p ",at_asteria,"))
  (if (and (or """ + empty('(`@P.Objective` p)') + ' (not ' + has(PF, ',asteria_seen,') + ')) (not ' + has(PF, ',aeon_a,') + """))
    (`@P.PhysisQuest` p """ + lit(gl.wrap(lore.QUEST_ARRIVE)) + """))
  (if (not """ + has(PF, ',asteria_seen,') + """)
    (`@P.PhysisGive` p ",asteria_seen,")
    (`@P.PhysisSay` p """ + lit(lore.MESSAGES['arrive']) + """)
    (`@P.PhysisNarrate` p """ + lit(lore.ARRIVAL_LINE[0]) + """)))""")
    done = has(PF, ',averted,')
    inside = '(and %s (not %s))' % (has(PF, ',as_in,'), has(PF, ',as_out,'))
    cam = '(`GameplayStatics.GetPlayerCameraManager` 0)'

    def go(tag, name):
        return """(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (`Actor.K2_SetActorLocation` p (`Actor.K2_GetActorLocation` %s) false true)
      (`@P.PhysisCheckpoint` p (.x (`Actor.K2_GetActorLocation` %s)) (.y (`Actor.K2_GetActorLocation` %s)) (.z (`Actor.K2_GetActorLocation` %s))))""" % (
            (name, tag) + (name,) * 4)
    fade = '(`PlayerCameraManager.StartCameraFade` %s 1.0 0.0 3.0 (make `LinearColor` 0.02 0.02 0.06 1.0) false false)' % cam
    # When the Shroud lifts, star-stone seals still whole break with it (they hide with ,averted,, and the Hall and
    # Ithril's reward would otherwise be lost for good); ,as_stones, too, so the Hall's requirement says nothing there.
    stones = '\n    '.join('(if (not %s)\n      (`@P.PhysisGive` p ",as_stone%d,"))' % (has(PF, ',as_stone%d,' % k), k) for k in (1, 2, 3)) + \
        '\n    (`@P.PhysisGive` p ",as_stones,")'
    # Quests are set wrapped (gl.wrap, as the scenario wraps a Still Point's Objective), so the same quest set by a Still
    # Point and by the director is one string: PhysisQuest files a different string as completed.
    write(N, 'State', """(fn `State`
  """ + PHYSIS + """
  """ + gl.tagged('AsteriaScar', done, 'scar') + """
  """ + gl.tagged('AsteriaBloom', '(not %s)' % done, 'bloom') + """
  """ + gl.tagged('AsteriaRoom1', has(PF, ',as_room1,'), 'room1') + """
  """ + gl.tagged('AsteriaRoom2', has(PF, ',as_room2,'), 'room2') + """
  """ + gl.tagged('AsteriaWay', '(not %s)' % has(PF, ',as_room3,'), 'way') + """
  """ + gl.tagged('AsteriaHall', has(PF, ',as_stones,'), 'halldark') + """
  """ + gl.once(',as_wendgone,', '(or %s %s)' % (has(PF, ',lens,'), done), '_') + """
  """ + gl.once(',as_q_bridge,', '(and %s (not %s))' % (has(PF, ',aeon_a,'), has(PF, ',as_bridge,')), '(`@P.PhysisQuest` p %s)' % lit(gl.wrap(lore.QUEST_BRIDGE))) + """
  """ + gl.once(',as_aeonwait,', '(or (and %s %s) %s)' % (has(PF, ',aeon_a,'), has(PF, ',as_bridge,'), done), '_') + """
  """ + gl.once(',as_house,', '(or %s %s)' % (has(PF, ',aeon_a,'), has(PF, ',as_bridge,')), '_') + """
  """ + gl.once(',as_q_three,', has(PF, ',as_bridge,'), '(`@P.PhysisQuest` p %s)' % lit(gl.wrap(lore.QUEST_THREE))) + """
  """ + gl.once(',as_q_hall,', '(and %s (not %s))' % (done, has(PF, ',as_stones,')), stones) + """
  """ + gl.once(',as_q_orrery,', has(PF, ',as_mems,'), '(`@P.PhysisQuest` p %s)' % lit(gl.wrap(lore.QUEST_ORRERY))) + """
  """ + gl.once(',as_q_averted,', has(PF, ',as_room3,'), '(`@P.PhysisQuest` p %s)' % lit(gl.wrap(lore.QUEST_AVERTED))) + """
  """ + gl.once(',asteria_done,', has(PF, ',as_ring,'), '_') + """
  (if (and """ + has(PF, ',as_inner,') + ' (not ' + has(PF, ',as_in,') + """))
    (`@P.PhysisGive` p ",as_in,")
    (`@P.PhysisStand` p)
    """ + go('AsteriaInner', 'inner') + """
    """ + fade + """
    """ + snd(sound('inner'), .8) + """
    (`@P.PhysisQuest` p """ + lit(gl.wrap(lore.QUEST_WITHIN)) + """)
    (`@P.PhysisSay` p """ + lit(gl.wrap(lore.WITHIN_LINE[1])) + """)
    (`@P.PhysisNarrate` p """ + lit(lore.WITHIN_LINE[0]) + """))
  (if (and """ + done + ' (not ' + has(PF, ',as_out,') + """))
    (`@P.PhysisGive` p ",as_out,")
    (`@P.PhysisStand` p)
    """ + go('AsteriaCourt', 'court') + """
    """ + fade + """
    (set `self.StarsAt` """ + NOW + """)
    (`@P.PhysisQuest` p """ + lit(gl.wrap(lore.QUEST_CAEDRA)) + """)
    (`@P.PhysisSay` p """ + lit(gl.wrap(lore.MESSAGES['stars'])) + """))
  (if (and """ + inside + """ (or (< (.z (`Actor.K2_GetActorLocation` p)) """ + '%.1f' % (plan.INNER_KILL_Z * 100.0) + """) (< (.x (`Actor.K2_GetActorLocation` p)) """ + '%.1f' % (INNER_X * 100.0) + """)))
    """ + go('AsteriaInner', 'again') + """
    (`@P.PhysisSay` p """ + lit(lore.MESSAGES['fell']) + """))
  (set `self.Motion` """ + pick(has(PF, ',resonance,'), '1.0', '0.12') + """)
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Motion" (`self.Motion`))
  """ + gl.hush('AsteriaHush', done) + ')')   # 3 s in play, at once after a load that finds it done
    # The stars: hidden under the Shroud until the Averted is sat with, then coming out over STARRISE seconds from the
    # moment she comes out (StarsAt; a loaded game that already has it starts with them out: StarsAt's default is long
    # ago). The moonlight brightens with them.
    t = '(`KismetMathLibrary.FClamp` (/ (- %s (`self.StarsAt`)) %.1f) 0.0 1.0)' % (NOW, STARRISE)
    rise = pick(done, '(* (* (`self.Rise`) (`self.Rise`)) (- 3.0 (* 2.0 (`self.Rise`))))', '0.0')
    write(N, 'Stars', """(fn `Stars`
  """ + PHYSIS + """
  (set `self.Rise` """ + t + """)
  (bind _r """ + rise + """)
  (for sky (`GameplayStatics.GetAllActorsWithTag` "AsteriaSky")
    (bind dome (cast `/Script/Engine.StaticMeshActor` sky))
    (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`StaticMeshActor.StaticMeshComponent` dome) 0 _r))
  (for moon (`GameplayStatics.GetAllActorsWithTag` "AsteriaMoon")
    (bind light (cast `/Script/Engine.DirectionalLight` moon))
    (`LightComponent.SetIntensity` (`Light.LightComponent` light) """ + lerp(MOON_FROM, MOON_TO, '_r') + """))
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Heal" _r))""")
    write(N, 'EventGraph', """(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.K2_SetTimer` self "Arrive" 0.5 false)
  (`KismetSystemLibrary.K2_SetTimer` self "State" 0.25 true)
  (`KismetSystemLibrary.K2_SetTimer` self "Stars" 0.1 true))""")
    comp(N)
    defaults(N, {'StarsAt': -1000.0})


# ---------------------------------------------------------------- BP_AsteriaCurrent

def current():
    """BP_MorrowCurrent's graph for Asteria: tags AsteriaArrival (here) and AsteriaReturn (the Center), token ,trip_y,."""
    N = 'BP_AsteriaCurrent'
    for name, kind in (('Need', 'string'), ('Dest', 'int'), ('Radius', 'float')):
        var(N, name, kind, True)
    for name, kind in (('Stay', 'float'), ('Armed', 'bool'), ('Gone', 'bool')):
        var(N, name, kind)
    land = '\n    '.join("""(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (`Actor.K2_SetActorLocation` p (`Actor.K2_GetActorLocation` %s) false true)
      (`@P.PhysisCheckpoint` p (.x (`Actor.K2_GetActorLocation` %s)) (.y (`Actor.K2_GetActorLocation` %s)) (.z (`Actor.K2_GetActorLocation` %s))))"""
                           % ((spot, tag) + (spot,) * 4) for spot, tag in (('spot', 'AsteriaArrival'), ('back', 'AsteriaReturn')))
    ready = '(or %s %s)' % (empty('(`self.Need`)'), has(PF, '(`self.Need`)'))
    reach = pick('(> (`self.Radius`) 0.0)', '(`self.Radius`)', '180.0')
    gap = '(`self.GetDistanceTo` p)'
    glow_ = '(/ (`self.Stay`) 0.8)'
    cam = '(`GameplayStatics.GetPlayerCameraManager` 0)'
    write(N, 'EventGraph', """(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (if """ + has(PF, ',trip_y,') + """
    (set `@P.Flags` (`KismetStringLibrary.Replace` """ + PF + """ ",trip_y," "" "CaseSensitive") p)
    """ + land + """)
  (if (and (and """ + ready + """ (== (`self.Dest`) 1)) (and (not """ + has(PF, ',asteria,') + ') (not ' + has(PF, ',as_currenthint,') + """)))
    (`@P.PhysisGive` p ",as_currenthint,")
    (`@P.PhysisQuest` p """ + lit(lore.QUEST_CURRENT) + """))
  (`self.SetActorHiddenInGame` (not """ + ready + """))
  (if (> """ + gap + ' (+ ' + reach + """ 150.0))
    (set `self.Armed` true))
  (if (and (and """ + ready + """ (`self.Armed`)) (and (< """ + gap + ' ' + reach + """) (and (not (`@P.Cinematic` p)) (not (`@P.PhysisDead` p)))))
    (if (<= (`self.Stay`) 0.0)
      """ + snd(sound('travel')) + """)
    (set `self.Stay` (+ (`self.Stay`) DeltaSeconds))
    (`PlayerCameraManager.SetManualCameraFade` """ + cam + ' ' + pick('(> %s 1.0)' % glow_, '1.0', glow_) + """ (make `LinearColor` 0.8 0.86 1.0 1.0) false)
    (if (and (>= (`self.Stay`) 0.8) (not (`self.Gone`)))
      (set `self.Gone` true)
      (if (== (`self.Dest`) 2)
        (`@P.PhysisAsteriaHome` p)
        (elif (== (`self.Dest`) 1)
          (`@P.PhysisToAsteria` p))))
    (elif (> (`self.Stay`) 0.0)
      (set `self.Stay` 0.0)
      (`PlayerCameraManager.StopCameraFade` """ + cam + """))))""")
    comp(N)
    defaults(N, {'Radius': 180.0})


# ---------------------------------------------------------------- BP_Physis

def physis_shells():
    P = 'BP_Physis'
    for name in ('PhysisToAsteria', 'PhysisAsteriaHome'):
        shell(P, name)
    comp(P)


def physis():
    P = 'BP_Physis'
    write(P, 'PhysisToAsteria', """(fn `PhysisToAsteria`
  (if (not """ + has(MINE, ',asteria,') + """)
    (`self.PhysisGive` ",asteria,"))
  (if (not """ + has(MINE, ',at_asteria,') + """)
    (`self.PhysisGive` ",at_asteria,"))
  (`self.PhysisGive` ",trip_y,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_Asteria" true "nocine,load"))""" % ARRIVE_CM)
    write(P, 'PhysisAsteriaHome', """(fn `PhysisAsteriaHome`
  (set `self.Flags` (`KismetStringLibrary.Replace` (`self.Flags`) ",at_asteria," "" "CaseSensitive"))
  (`self.PhysisGive` ",trip_y,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_CenterOfTheUniverse" true "nocine,load"))""" % HOME_CM)
    comp(P)


PARTS = {'director': director, 'current': current, 'physis': physis}
OWN = ('director', 'current', 'physis')

if __name__ == '__main__':
    import asteria_shared
    PARTS.update(asteria_shared.PARTS)
    parts = ARGS or list(OWN)
    print('Asteria arrival %s cm, Center arrival %s cm' % (ARRIVE_CM, HOME_CM))
    if any(part in OWN for part in parts):
        physis_shells()
    for part in parts:
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
