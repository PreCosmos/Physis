"""Blueprint logic for level 15, Mneme, the Moon of the Eleven (Tools/mneme/README.md). Run from the project folder
with the editor open, after `mneme:blueprints` has made the Blueprint assets:
    python3 Tools/blueprint_logic/mneme_logic.py [weight] [director] [current] [physis] [whud] [shared] [hud] [relic] [music] [travel]

weight    BP_Weight: one act of The Weight. While she holds The Weight (J, or LB with it chosen) standing still within
          Radius, Held counts up, the pages are said at their Times, and at the end Give is given without a sound.
          Letting go lets Held fall back (Fall seconds a second), and the pages with it.
director  BP_MnemeDirector: the arrival, tagged actors by token and by time (before, after, the Edge), ,mn_over, and
          ,mn_deck, by where she stands, the quests, The Weight given and taken away, the stand-down at ,stay, (no
          sound), the Stay's seams drained (MPC_Grove Heal), the years (a white fade, the memorial, ,after,), the
          sounds and the music by time, the small universes grown, the closing narration, the credits, the end
current   BP_MnemeCurrent: the Center's sanctum and the Fall (Dest 1, 2); the memorial and the Edge (Dest 3, 4)
physis    BP_Physis: PhysisToMneme, PhysisMnemeHome, PhysisWeight (the cycle's ninth place; it does nothing by itself),
          the members Weighing, WeighForce, WeighFear, WeighAt
whud      BP_PhysisHUD.DrawWeight: one thin bar while an act is held or falling back (called from DrawCombat)
shared    Mneme's branches in graphs other levels own (mneme_shared.py); hud, relic, music, travel as Eschatia's

In the text below @P is BP_Physis, @D BP_TrainingDrone, @B the Blueprint folder.
"""
import json
import math
import pathlib
import re
import struct
import sys
import wave

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools'))
sys.path.insert(0, str(ROOT / 'Content/Python'))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
ARGS = [a for a in sys.argv[1:] if a != '--dry']
_argv, sys.argv = sys.argv, [a for a in sys.argv if a == '--dry' or a == sys.argv[0]]
import grove_logic as gl  # noqa: E402
sys.argv = _argv
import physis_mneme_lore as lore  # noqa: E402
import physis_mneme_plan as plan  # noqa: E402

B = gl.B
var, shell, write, patch, comp, defaults, lit = gl.var, gl.shell, gl.write, gl.patch, gl.comp, gl.defaults, gl.lit
has, empty, same, vec, pick, snd = gl.has, gl.empty, gl.same, gl.vec, gl.pick, gl.snd
PHYSIS, NOW, TICK, PF, MINE = gl.PHYSIS, gl.NOW, gl.TICK, gl.PF, gl.MINE
AD = '/Game/Mneme/Audio/'
SOUNDS = {'travel': ('/Game/Arche/Audio/S_CurrentTravel', '/Game/Grove/Audio/S_CurrentTravel'), 'music': (AD + 'S_Music_Mneme', '/Game/Eschatia/Audio/S_Music_Eschatia'),
          'after': (AD + 'S_Music_MnemeAfter', '/Game/Eschatia/Audio/S_Music_Eschatia'), 'hold': (AD + 'S_WeightHold', '/Game/Arche/Audio/S_WeaveRestless')}
OPEN = 40.0              # seconds the Stay's seams take to drain once it is undone
WEIGHT_INDEX = 8         # The Weight's place in pad_abilities.ABILITIES
ENCOUNTERS = (',mn_g1,', ',mn_g2,', ',mn_gh,', ',mn_gw,', ',mn_g3,', ',mn_gk,', ',surety,', ',mn_siege,', ',mn_harrow,')
M = 100.0
EDGE_FROM = (plan.EDGE_Z - 60.0) * M      # above this height she is at the Edge
WHITE = '(make `LinearColor` 1.0 0.98 0.94 1.0)'
BLACK = '(make `LinearColor` 0.0 0.0 0.0 1.0)'
CAM = '(`GameplayStatics.GetPlayerCameraManager` 0)'
YEARS_FADE, YEARS_HOLD, YEARS_BACK = 3.0, 2.5, 4.0     # white in, held, and out again
CREDIT_STEP = 6.0


def sound(key):
    own, other = SOUNDS[key]
    for path in (own, other, '/Game/Audio/S_PickupDivinity'):
        if (ROOT / ('Content' + path[5:] + '.uasset')).exists():
            return path
    return '/Game/Audio/S_PickupDivinity'


def terrain_top(x, y, reach=3.0):
    info = json.loads((ROOT / 'Art/Meshes/Mneme/height.json').read_text())
    hx, hy, cell, ny = info['half_x'], info['half_y'], info['cell'], int(info['ny'])
    nx = int(info['nx'])
    data = (ROOT / 'Art/Meshes/Mneme/height.bin').read_bytes()
    steps = int(reach / cell) + 1
    i0, j0 = int(round((x + hx) / cell)), int(round((y + hy) / cell))
    return max(struct.unpack_from('<f', data, 4 * (i * ny + j))[0]
               for i in range(i0 - steps, i0 + steps + 1) for j in range(j0 - steps, j0 + steps + 1) if 0 <= i < nx and 0 <= j < ny)


def spot_cm(spot):
    return (spot[0] * M, spot[1] * M, round((terrain_top(*spot) + 1.6) * M))


ARRIVE_CM = spot_cm(plan.LANDING_STILL)
MEMORIAL_CM = spot_cm(plan.MEMORIAL_ARRIVE)
_B = math.radians(180.0)
HOME_CM = (round(76000.0 + math.cos(_B) * 1100.0, 1), round(math.sin(_B) * 1100.0, 1), 4000.0 + 130.0)


def level_number(name, fallback):
    """A constant of physis_mneme_level.py read as text (the module itself needs the editor)."""
    try:
        found = re.search(r'^%s\s*=\s*([-0-9.]+)' % name, (ROOT / 'Content/Python/physis_mneme_level.py').read_text(), re.M)
        return float(found.group(1)) if found else fallback
    except OSError:
        return fallback


def wrap(text):
    return '~'.join(gl.wrap(part) for part in text.split('~'))


def smooth(t):
    return '(* (* %s %s) (- 3.0 (* 2.0 %s)))' % (t, t, t)


def lerp(a, b, t):
    return '(`KismetMathLibrary.Lerp` %s %s %s)' % (a, b, t)


def clamp01(v):
    return '(`KismetMathLibrary.FClamp` %s 0.0 1.0)' % v


def line_times(stage, key):
    """Start of each line and the end, in seconds: a recorded line lasts its recording and .6 s more, another its
    reading at three words a second and a second more; never less than 4 s."""
    from physis_lore import voice_name
    starts, t = [], 0.0
    for k, (_who, line) in enumerate(stage):
        starts.append(t)
        length = len(line.split()) / 3.0 + 1.0
        clip = ROOT / 'Art/Audio/Mneme/Voice' / (voice_name(lore.person_key(key, k)) + '.wav')
        if clip.exists():
            with wave.open(str(clip)) as w:
                length = w.getnframes() / float(w.getframerate()) + .6
        t += max(4.0, length)
    return starts, t


def spoken(stage, key, counter, clock, offset):
    """Each line of a narrated passage, said once when `clock` passes its time (the director's int `counter` counts them)."""
    starts, _end = line_times(stage, key)
    out = []
    for k, (start, (_who, line)) in enumerate(zip(starts, stage)):
        out.append("""(if (and (== (`self.%s`) %d) (>= %s %.2f))
    (set `self.%s` %d)
    (`@P.PhysisSay` p %s)
    (`@P.PhysisNarrate` p "Talk %s %d"))""" % (counter, k, clock, offset + start, counter, k + 1, lit(wrap(line)), key, k))
    return '\n  '.join(out)


def faded(tag, cond, latch, into, seconds=6.0):
    """The AmbientSounds tagged `tag` faded in (or out) once when `cond` first holds; `latch` is a bool of the director."""
    call = '(`AudioComponent.FadeIn` (`AmbientSound.AudioComponent` snd) %.1f 1.0 0.0 "Linear")' % seconds if into else \
        '(`AudioComponent.FadeOut` (`AmbientSound.AudioComponent` snd) %.1f 0.0 "Linear")' % seconds
    return """(if (and %s (not (`self.%s`)))
    (set `self.%s` true)
    (for s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (bind snd (cast `/Script/Engine.AmbientSound` s))
      (if (`KismetSystemLibrary.IsValid` snd)
        %s)))
  (if (and (not %s) (`self.%s`))
    (set `self.%s` false))""" % (cond, latch, latch, tag, call, cond, latch, latch)


def land(tag, name='spot'):
    return """(for %s (`GameplayStatics.GetAllActorsWithTag` "%s")
      (`Actor.K2_SetActorLocation` p (`Actor.K2_GetActorLocation` %s) false true)
      (`@P.PhysisCheckpoint` p (.x (`Actor.K2_GetActorLocation` %s)) (.y (`Actor.K2_GetActorLocation` %s)) (.z (`Actor.K2_GetActorLocation` %s))))""" % (
        name, tag, name, name, name, name)


# ---------------------------------------------------------------- BP_Weight

def weight():
    W = 'BP_Weight'
    for name, kind in (('Show', 'string'), ('Hide', 'string'), ('Need', 'string'), ('Give', 'string'), ('Denied', 'string'), ('Key', 'string'),
                       ('Pages', 'string'), ('Times', 'string'), ('Radius', 'float'), ('Fall', 'float')):
        var(W, name, kind, True)
    for name, kind in (('Held', 'float'), ('Wait', 'float'), ('Said', 'int'), ('Count', 'int'), ('Shown', 'bool'), ('Done', 'bool'), ('Near', 'bool'),
                       ('Ready', 'bool'), ('Refused', 'bool'), ('Holding', 'bool'), ('Was', 'bool'), ('NextAt', 'float'), ('EndAt', 'float'), ('ShownAt', 'float'),
                       ('ToneAt', 'float'), ('Current', 'string')):
        var(W, name, kind)
    for name in ('Finish', 'Page', 'Seek'):
        shell(W, name)
    # The end of an act: the token, and nothing else. No sound, no message, no gift.
    write(W, 'Finish', """(fn `Finish`
  """ + PHYSIS + """
  (set `self.Done` true)
  (if (and (not """ + empty('(`self.Give`)') + """) (not """ + has(PF, '(`self.Give`)') + """))
    (`@P.PhysisGive` p (`self.Give`))))""")
    write(W, 'Page', """(fn `Page`
  """ + PHYSIS + """
  (for (line k) (`KismetStringLibrary.ParseIntoArray` (`self.Pages`) "|" false)
    (if (== k (`self.Said`))
      (set `self.Current` line)
      (`@P.PhysisSay` p line)
      (`@P.PhysisNarrate` p (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "Talk " (`self.Key`)) " ") (`KismetStringLibrary.Conv_IntToString` k)))))
  (set `self.Said` (+ (`self.Said`) 1))
  (set `self.NextAt` (`self.EndAt`))
  (for (mark n) (`KismetStringLibrary.ParseIntoArray` (`self.Times`) "|" false)
    (if (== n (`self.Said`))
      (set `self.NextAt` (+ (`KismetStringLibrary.Conv_StringToDouble` mark) 0.4))))
  (set `self.ShownAt` """ + NOW + """))""")
    # After Held has fallen back: Said is the number of pages whose time lies behind it, NextAt the next one's.
    write(W, 'Seek', """(fn `Seek`
  (set `self.Said` 0)
  (for (mark k) (`KismetStringLibrary.ParseIntoArray` (`self.Times`) "|" false)
    (if (and (< k (`self.Count`)) (< (+ (`KismetStringLibrary.Conv_StringToDouble` mark) 0.4) (`self.Held`)))
      (set `self.Said` (+ k 1))))
  (set `self.NextAt` (`self.EndAt`))
  (for (mark n) (`KismetStringLibrary.ParseIntoArray` (`self.Times`) "|" false)
    (if (== n (`self.Said`))
      (set `self.NextAt` (+ (`KismetStringLibrary.Conv_StringToDouble` mark) 0.4)))))""")
    held = ('(and ' + has(PF, ',theweight,') + ' (or (`@P.WeighForce` p) (or (`PlayerController.IsInputKeyDown` _pc (struct :`KeyName` J)) '
            '(and (`PlayerController.IsInputKeyDown` _pc (struct :`KeyName` Gamepad_LeftShoulder)) (== (`@P.AbilityPick` p) %d)))))' % WEIGHT_INDEX)
    write(W, 'EventGraph', """(event `self.ReceiveBeginPlay`
  (set `self.Count` (`KismetArrayLibrary.Array_Length` (`KismetStringLibrary.ParseIntoArray` (`self.Pages`) "|" false)))
  (set `self.NextAt` 0.4)
  (set `self.EndAt` 60.0)
  (for (mark k) (`KismetStringLibrary.ParseIntoArray` (`self.Times`) "|" false)
    (if (== k 0)
      (set `self.NextAt` (+ (`KismetStringLibrary.Conv_StringToDouble` mark) 0.4)))
    (if (== k (`self.Count`))
      (set `self.EndAt` (+ (`KismetStringLibrary.Conv_StringToDouble` mark) 0.4)))))

(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (set `self.Shown` (and (or """ + empty('(`self.Show`)') + ' ' + has(PF, '(`self.Show`)') + """) (or """ + empty('(`self.Hide`)') + ' (not ' + has(PF, '(`self.Hide`)') + """))))
  (if (and (not """ + empty('(`self.Give`)') + ') ' + has(PF, '(`self.Give`)') + """)
    (set `self.Done` true))
  (`self.SetActorHiddenInGame` (not (`self.Shown`)))
  (set `self.Ready` (or """ + empty('(`self.Need`)') + ' ' + has(PF, '(`self.Need`)') + """))
  (set `self.Holding` """ + held + """)
  (set `self.Near` (and (and (`self.Shown`) (not (`self.Done`))) (and (`self.Holding`) (and (< (`self.GetDistanceTo` p) (`self.Radius`)) (< (`KismetMathLibrary.VSize` (`Actor.GetVelocity` p)) 80.0)))))
  (if (`self.Near`)
    (if (`self.Ready`)
      (if (not (`self.Was`))
        (set `self.Was` true)
        (`self.Seek`)
        (if (> (`self.Said`) 0)
          (`@P.PhysisSay` p (`self.Current`))
          (set `self.ShownAt` """ + NOW + """))
        (set `self.ToneAt` """ + NOW + """))
      (set `self.Held` (+ (`self.Held`) DeltaSeconds))
      (if (and (< (`self.Said`) (`self.Count`)) (>= (`self.Held`) (`self.NextAt`)))
        (`self.Page`))
      (if (and (> (`self.Said`) 0) (and (< (`self.Held`) (`self.NextAt`)) (>= (- """ + NOW + """ (`self.ShownAt`)) 7.5)))
        (`@P.PhysisSay` p (`self.Current`))
        (set `self.ShownAt` """ + NOW + """))
      (if (>= (`self.Held`) (`self.EndAt`))
        (`self.Finish`))
      (else
        (set `self.Wait` (+ (`self.Wait`) DeltaSeconds))
        (if (and (>= (`self.Wait`) 1.5) (not (`self.Refused`)))
          (set `self.Refused` true)
          (`@P.PhysisSay` p (`self.Denied`)))))
    (else
      (set `self.Was` false)
      (set `self.Wait` 0.0)
      (if (not (`self.Holding`))
        (set `self.Refused` false))
      (if (and (> (`self.Held`) 0.0) (not (`self.Done`)))
        (set `self.Held` (`KismetMathLibrary.FMax` 0.0 (- (`self.Held`) (* DeltaSeconds (`self.Fall`))))))))
  (if (and (and (`self.Shown`) (not (`self.Done`))) (or (`self.Near`) (> (`self.Held`) 0.0)))
    (set `@P.WeighFear` (- 1.0 (/ (`self.Held`) (`self.EndAt`))) p)
    (set `@P.WeighAt` """ + NOW + """ p)
    (set `@P.Weighing` (`self.Near`) p))
  (`LightComponent.SetIntensity` (`self.Glow`) (* 12.0 """ + pick('(`self.Done`)', '0.0', '(/ (`self.Held`) (`self.EndAt`))') + """)))""")
    comp(W)
    defaults(W, {'Radius': 330.0, 'Fall': 2.0})


# ---------------------------------------------------------------- BP_MnemeDirector

def dark(tag, hidden, name):
    """The lights among the actors tagged `tag` switched with them: hiding a light's actor in game is not relied on to
    put the light out, so its component's visibility is set too."""
    return """(for %s_k (`GameplayStatics.GetAllActorsWithTag` "%s")
    (bind %s_l (cast `/Script/Engine.Light` %s_k))
    (if (`KismetSystemLibrary.IsValid` %s_l)
      (`SceneComponent.SetVisibility` (`Light.LightComponent` %s_l) (not %s) false)))""" % (name, tag, name, name, name, name, hidden)


def director():
    N = 'BP_MnemeDirector'
    for name, kind in (('Motion', 'float'), ('OpenAt', 'float'), ('OpenT', 'float'), ('Live', 'bool'), ('Hushed', 'bool'), ('IceOff', 'bool'), ('AfterOn', 'bool'),
                       ('EdgeOn', 'bool'), ('MusicOff', 'bool'), ('MusicAfter', 'bool'), ('AtEdge', 'bool'), ('YearsAt', 'float'), ('YearsSaid', 'int'),
                       ('ClosingAt', 'float'), ('ClosingSaid', 'int'), ('CreditSaid', 'int'), ('Ended', 'bool'), ('MusicGone', 'bool'), ('Warm', 'bool'), ('Awake', 'bool'), ('ToneOn', 'bool'),
                       ('Made1', 'float'), ('Made2', 'float'), ('Made3', 'float'), ('Made4', 'float'), ('Made5', 'float'),
                       ('AfterComp', 'object:/Script/Engine.AudioComponent'), ('OffComp', 'object:/Script/Engine.AudioComponent')):
        var(N, name, kind)
    for name in ('Arrive', 'State', 'Move'):
        shell(N, name)
    tagged = lambda tag, hidden, name: gl.tagged(tag, hidden, name) + '\n  ' + dark(tag, hidden, name)
    done = has(PF, ',stay,')
    after = has(PF, ',after,')
    where = '(`Actor.K2_GetActorLocation` p)'
    quest = lambda text: '(`@P.PhysisQuest` p %s)' % lit(wrap(text))
    say = lambda key: '(`@P.PhysisSay` p %s)' % lit(wrap(lore.MESSAGES[key]))
    write(N, 'Arrive', """(fn `Arrive`
  """ + PHYSIS + """
  (if (not """ + has(PF, ',mneme,') + """)
    (`@P.PhysisGive` p ",mneme,"))
  (if (not """ + has(PF, ',at_mneme,') + """)
    (`@P.PhysisGive` p ",at_mneme,"))
  (if (and (not """ + has(PF, ',mn_q_arrive,') + ') (not ' + has(PF, ',cassian_m,') + """))
    (`@P.PhysisGive` p ",mn_q_arrive,")
    (`@P.PhysisQuest` p """ + lit(wrap(lore.QUEST_ARRIVE)) + """))
  (if (not """ + has(PF, ',mneme_seen,') + """)
    (`@P.PhysisGive` p ",mneme_seen,")
    (`@P.PhysisSay` p """ + lit(lore.MESSAGES['arrive']) + """)
    (`@P.PhysisNarrate` p """ + lit(lore.ARRIVAL_LINE[0]) + """))
  (set `self.Awake` true)
  (if (not """ + done + """)
    (set `self.OpenAt` 1000000000.0)))""")
    give_all = '\n    '.join('(if (not %s)\n      (`@P.PhysisGive` p "%s"))' % (has(PF, token), token) for token in ENCOUNTERS)
    made = '\n  '.join("""(if (and %s (and (< (`self.Made%d`) -100.0) (`self.Awake`)))
    (set `self.Made%d` %s))
  %s""" % (has(PF, ',mn_made%d,' % k), k, k, NOW, tagged('MnemeCosmos%d' % k, '(or (not (`self.AtEdge`)) (not %s))' % has(PF, ',mn_made%d,' % k), 'cosmos%d' % k))
                       for k in range(1, 6))
    music_after = sound('after')
    wx, wy = plan.polar(plan.MEMORIAL, 135.0, 10.0)
    write(N, 'State', """(fn `State`
  """ + PHYSIS + """
  (set `self.AtEdge` (> (.z """ + where + """) %.1f))
  """ % EDGE_FROM + tagged('MnemeScar', done, 'scar') + """
  """ + tagged('MnemeBloom', '(not %s)' % done, 'bloom') + """
  """ + tagged('MnemeVeil', has(PF, ',mn_roots,'), 'veil') + """
  """ + tagged('MnemeHeartVeil', has(PF, ',surety,'), 'hveil') + """
  """ + tagged('MnemeRoll', has(PF, ',mn_record,'), 'roll') + """
  """ + tagged('MnemeBefore', after, 'before') + """
  """ + tagged('MnemeAfter', '(not %s)' % after, 'later') + """
  """ + tagged('MnemeStone', '(not %s)' % has(PF, ',mn_stone,'), 'stone') + """
  """ + tagged('MnemeSledge', '(or (not %s) %s)' % (after, has(PF, ',mn_stone,')), 'sledge') + """
  """ + tagged('MnemeEdge', '(not (`self.AtEdge`))', 'edge') + """
  """ + tagged('MnemeWay', has(PF, ',mn_shown,'), 'way') + """
  """ + made + """
  (if (and (not """ + has(PF, ',mn_over,') + ') (and (> (.x ' + where + ') %.1f) (and (> (.z ' % ((plan.RIFT_N + 2.0) * M) + where + ') %.1f) (not (`self.AtEdge`)))))' % ((plan.PLAIN_LOW - 1.0) * M) + """
    (`@P.PhysisGive` p ",mn_over,"))
  (if (and (not """ + has(PF, ',mn_deck,') + ') (and (> (.x ' + where + ') %.1f) (and (> (.z ' % ((plan.HEAD_X + 2.0) * M) + where + ') %.1f) (not (`self.AtEdge`)))))' % (plan.HEAD_Z * M + 40.0) + """
    (`@P.PhysisGive` p ",mn_deck,"))
  (if (and """ + has(PF, ',cassian_m,') + ' (not ' + has(PF, ',mn_ask_plate,') + """))
    (`@P.PhysisGive` p ",mn_ask_plate,"))
  (if (and (and """ + has(PF, ',mn_roth,') + ' ' + has(PF, ',mn_serith,') + ') (not ' + has(PF, ',mn_both,') + """))
    (`@P.PhysisGive` p ",mn_both,"))
  """ + gl.once(',mn_q_rift,', '(and %s (not %s))' % (has(PF, ',cassian_m,'), has(PF, ',mn_over,')), quest(lore.QUEST_RIFT)) + """
  """ + gl.once(',mn_q_roots,', '(and %s (not %s))' % (has(PF, ',mn_over,'), has(PF, ',mn_roots,')), quest(lore.QUEST_ROOTS) + '\n    ' + say('over')) + """
  """ + gl.once(',mn_q_keel,', '(and %s (not %s))' % (has(PF, ',mn_roots,'), has(PF, ',mn_deck,')), quest(lore.QUEST_KEEL)) + """
  """ + gl.once(',mn_q_surety,', '(and %s (not %s))' % (has(PF, ',mn_deck,'), has(PF, ',surety,')), quest(lore.QUEST_SURETY) + '\n    ' + say('deck')) + """
  """ + gl.once(',mn_q_weight,', '(and %s (not %s))' % (has(PF, ',mn_sat,'), done), quest(lore.QUEST_WEIGHT) + '\n    ' + say('weight_learn')
                + '\n    (`@P.PhysisGive` p ",theweight,")\n    (set `@P.AbilityPick` %d p)' % WEIGHT_INDEX) + """
  """ + gl.once(',mn_q_roth,', has(PF, ',mn_roth,'), say('weight_roth')) + """
  """ + gl.once(',mn_q_serith,', has(PF, ',mn_serith,'), say('weight_serith')) + """
  (if (and """ + has(PF, ',mn_all,') + ' (not ' + done + """))
    (`@P.PhysisGive` p ",stay,")
    (set `@P.Flags` (`KismetStringLibrary.Replace` """ + PF + """ ",theweight," "," "CaseSensitive") p)
    (set `@P.AbilityPick` 7 p)
    (set `@P.Weighing` false p)
    """ + quest(lore.QUEST_AFTER) + """
    """ + say('stay') + """)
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
  (if (and (and """ + has(PF, ',mneme_done,') + ' (not ' + after + """)) (> (`self.YearsAt`) 100000000.0))
    (set `self.YearsAt` """ + NOW + """)
    (set `self.YearsSaid` 0))
  """ + gl.once(',mn_q_memorial,', '(and %s (not %s))' % (after, has(PF, ',mn_cassian_m,')), quest(lore.QUEST_MEMORIAL)) + """
  """ + gl.once(',mn_q_stone,', '(and %s (not %s))' % (has(PF, ',mn_cassian_m,'), has(PF, ',mn_stone,')), quest(lore.QUEST_STONE)) + """
  """ + gl.once(',mn_q_edge,', '(and %s (not %s))' % (has(PF, ',mn_stone,'), has(PF, ',mn_edge,')), quest(lore.QUEST_EDGE)) + """
  """ + gl.once(',mn_q_edged,', has(PF, ',mn_edge,'), say('edge')) + """
  """ + gl.once(',mn_q_make,', '(and %s (not %s))' % (has(PF, ',mn_shown,'), has(PF, ',mn_made1,')), quest(lore.QUEST_MAKE) + '\n    ' + say('shown')) + """
  """ + gl.once(',mn_warmth,', '(and (and %s (not (`self.AtEdge`))) (< (`KismetMathLibrary.VSize` (- %s %s)) 500.0))'
                % (after, where, vec(wx * M, wy * M, terrain_top(wx, wy) * M + 96.0)), say('warmth')) + """
  (if (and (and """ + has(PF, ',mn_made1,') + ' (not ' + has(PF, ',physis_done,') + """)) (and (`self.AtEdge`) (> (`self.ClosingAt`) 100000000.0)))
    (set `self.ClosingAt` """ + NOW + """)
    (set `self.ClosingSaid` 0)
    (set `self.CreditSaid` 0))
  (if (and """ + has(PF, ',mn_sat,') + """ (not (`self.MusicOff`)))
    (set `self.MusicOff` true)
    (set `self.OffComp` (`@P.MusicComp` p))
    (if (`KismetSystemLibrary.IsValid` (`@P.MusicComp` p))
      (`AudioComponent.FadeOut` (`@P.MusicComp` p) """ + pick('(`self.Live`)', '6.0', '0.05') + """ 0.0 "Linear")))
  (if (and """ + after + """ (not (`self.MusicAfter`)))
    (set `self.MusicAfter` true)
    (bind _aftermusic (`GameplayStatics.SpawnSound2D` \"""" + music_after + '.' + music_after.split('/')[-1] + """\" (* 0.1 (`@P.MusicVol` p))))
    (set `self.AfterComp` _aftermusic)
    (set `@P.MusicComp` _aftermusic p))
  (if (and (`self.MusicAfter`) (and (`KismetSystemLibrary.IsValid` (`self.AfterComp`)) (!= (`@P.MusicComp` p) (`self.AfterComp`))))
    (if (`KismetSystemLibrary.IsValid` (`@P.MusicComp` p))
      (`AudioComponent.FadeOut` (`@P.MusicComp` p) 0.05 0.0 "Linear"))
    (set `@P.MusicComp` (`self.AfterComp`) p))
  (if (and (and (`self.MusicOff`) (not (`self.MusicAfter`))) (and (`KismetSystemLibrary.IsValid` (`@P.MusicComp` p)) (!= (`@P.MusicComp` p) (`self.OffComp`))))
    (set `self.OffComp` (`@P.MusicComp` p))
    (`AudioComponent.FadeOut` (`@P.MusicComp` p) 0.05 0.0 "Linear"))
  """ + faded('MnemeIceSound', after, 'IceOff', False) + """
  """ + faded('MnemeAfterSound', '(and %s (not (`self.AtEdge`)))' % after, 'AfterOn', True) + """
  """ + faded('MnemeEdgeSound', '(`self.AtEdge`)', 'EdgeOn', True) + """
  (bind _weighing (and (`@P.Weighing` p) (< (- """ + NOW + """ (`@P.WeighAt` p)) 0.6)))
  (if (!= _weighing (`self.ToneOn`))
    (set `self.ToneOn` _weighing)
    (for ws (`GameplayStatics.GetAllActorsWithTag` "MnemeWeightSound")
      (bind wsnd (cast `/Script/Engine.AmbientSound` ws))
      (if (`KismetSystemLibrary.IsValid` wsnd)
        (if _weighing
          (`AudioComponent.FadeIn` (`AmbientSound.AudioComponent` wsnd) 2.0 1.0 0.0 "Linear")
          (else
            (`AudioComponent.FadeOut` (`AmbientSound.AudioComponent` wsnd) 1.5 0.0 "Linear"))))))
  (set `self.Motion` """ + pick(after, '1.0', '0.0') + """)
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Motion" (`self.Motion`))
  """ + gl.hush('MnemeHush', done) + ')')
    sun = level_number('SUN_LUX', 5.0)
    sun_after = level_number('SUN_AFTER', 6.5)
    y_starts, y_end = line_times(lore.YEARS, lore.YEARS_KEY)
    c_starts, c_end = line_times(lore.CLOSING, lore.CLOSING_KEY)
    yt = '(- %s (`self.YearsAt`))' % NOW
    ct = '(- %s (`self.ClosingAt`))' % NOW
    back = YEARS_FADE + YEARS_HOLD
    # The credits are no longer said here (2026-12-03): they open the finale, L_Finale (Tools/finale/README.md), on
    # black with the song. A beat after the closing narration the picture and the music fade out together; then
    # ,physis_done,, the save, and the finale, which goes on to the main menu when the song ends.
    credits = []
    finish = c_end + 4.0
    grow = '\n  '.join("""(for c%d (`GameplayStatics.GetAllActorsWithTag` "MnemeCosmos%d")
    (bind _g%d (+ 0.02 (* 1.5 %s)))
    (`Actor.SetActorScale3D` c%d (`KismetMathLibrary.MakeVector` _g%d _g%d _g%d)))""" % (k, k, k, smooth(clamp01('(/ (- %s (`self.Made%d`)) 9.0)' % (NOW, k))), k, k, k, k)
                       for k in range(1, 6))
    write(N, 'Move', """(fn `Move`
  """ + PHYSIS + """
  (set `self.OpenT` (`KismetMathLibrary.FClamp` (/ (- """ + NOW + """ (`self.OpenAt`)) """ + '%.1f' % OPEN + """) 0.0 1.0))
  (`KismetMaterialLibrary.SetScalarParameterValue` """ + gl.MPC + """ "Heal" """ + smooth('(`self.OpenT`)') + """)
  (for sun (`GameplayStatics.GetAllActorsWithTag` "MnemeSun")
    (bind sun_light (cast `/Script/Engine.DirectionalLight` sun))
    (`LightComponent.SetIntensity` (`Light.LightComponent` sun_light) """ + pick('(`self.AtEdge`)', '0.0', pick(has(PF, ',after,'), '%.2f' % sun_after, '%.2f' % sun)) + """))
  (for dome (`GameplayStatics.GetAllActorsOfClass` "/Script/Engine.SkyLight")
    (bind dome_light (cast `/Script/Engine.SkyLight` dome))
    (`SkyLightComponent.SetIntensity` (`SkyLight.LightComponent` dome_light) """ + pick('(`self.AtEdge`)', '0.04', '%.2f' % level_number('SKY_LUX', 1.0)) + """))
  (for land (`GameplayStatics.GetAllActorsWithTag` "MnemeTerrain")
    (bind land_mesh (cast `/Script/Engine.StaticMeshActor` land))
    (if (`KismetSystemLibrary.IsValid` land_mesh)
      (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`StaticMeshActor.StaticMeshComponent` land_mesh) 0 """ + pick(has(PF, ',after,'), '1.0', '0.0') + """)))
  """ + grow + """
  (if (and (>= """ + yt + """ 0.0) (< """ + yt + """ %.1f))
    (`PlayerCameraManager.SetManualCameraFade` """ % (back + YEARS_BACK + .2) + CAM + """ (`KismetMathLibrary.FMin` """ + clamp01('(/ %s %.1f)' % (yt, YEARS_FADE)) + ' '
          + clamp01('(- 1.0 (/ (- %s %.1f) %.1f))' % (yt, back, YEARS_BACK)) + """) """ + WHITE + """ false)
    (if (and (>= """ + yt + """ %.1f) (not """ % YEARS_FADE + has(PF, ',after,') + """))
      (`@P.PhysisGive` p ",after,")
      """ + land('MnemeMemorialSpot') + """
      (`@P.PhysisSaveGame` p)))
  (if (and (>= """ + yt + """ %.1f) (< (`self.YearsAt`) 100000000.0))
    (if (not (`self.Warm`))
      (set `self.Warm` true)
      (`PlayerCameraManager.StopCameraFade` """ % (back + YEARS_BACK + .2) + CAM + """)))
  (if (< (`self.YearsAt`) 100000000.0)
    """ + spoken(lore.YEARS, lore.YEARS_KEY, 'YearsSaid', yt, YEARS_FADE + .5).replace('\n', '\n  ') + """)
  (if (and (< (`self.ClosingAt`) 100000000.0) (not (`self.Ended`)))
    """ + spoken(lore.CLOSING, lore.CLOSING_KEY, 'ClosingSaid', ct, 3.0).replace('\n', '\n  ') + """
    """ + '\n  '.join(credits).replace('\n', '\n  ') + """
    (if (>= """ + ct + """ %.1f)
      (`PlayerCameraManager.SetManualCameraFade` """ % finish + CAM + ' ' + clamp01('(/ (- %s %.1f) 4.0)' % (ct, finish)) + ' ' + BLACK + """ false)
      (if (not (`self.MusicGone`))
        (set `self.MusicGone` true)
        (if (`KismetSystemLibrary.IsValid` (`@P.MusicComp` p))
          (`AudioComponent.FadeOut` (`@P.MusicComp` p) 4.0 0.0 "Linear"))))
    (if (>= """ + ct + (""" %.1f)
      (set `self.Ended` true)
      (`@P.PhysisGive` p ",physis_done,")
      (`@P.PhysisAchieveCheck` p false)
      """ % (finish + 4.5)) + land('MnemeMemorialSpot', 'home') + """
      (`@P.PhysisSaveGame` p)
      (`GameplayStatics.OpenLevel` "L_Finale" true ""))))""")
    write(N, 'EventGraph', """(event `self.ReceiveBeginPlay`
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
    defaults(N, {'OpenAt': -1000.0, 'YearsAt': 1000000000.0, 'ClosingAt': 1000000000.0, 'Made1': -1000.0, 'Made2': -1000.0, 'Made3': -1000.0,
                 'Made4': -1000.0, 'Made5': -1000.0})


# ---------------------------------------------------------------- BP_MnemeCurrent

def current():
    """BP_EschatiaCurrent's graph for Mneme (tags MnemeArrival here, MnemeReturn in the Center, token ,trip_n,), with a
    Hide token and two more destinations inside the level: 3 the Edge (gives ,mn_edge,), 4 back to the memorial."""
    N = 'BP_MnemeCurrent'
    for name, kind in (('Need', 'string'), ('Hide', 'string'), ('Dest', 'int'), ('Radius', 'float')):
        var(N, name, kind, True)
    for name, kind in (('Stay', 'float'), ('Armed', 'bool'), ('Gone', 'bool')):
        var(N, name, kind)
    arrive = '\n    '.join(land(tag, spot) for spot, tag in (('spot', 'MnemeArrival'), ('back', 'MnemeReturn')))
    ready = '(and (or %s %s) (or %s (not %s)))' % (empty('(`self.Need`)'), has(PF, '(`self.Need`)'), empty('(`self.Hide`)'), has(PF, '(`self.Hide`)'))
    reach = pick('(> (`self.Radius`) 0.0)', '(`self.Radius`)', '180.0')
    gap = '(`self.GetDistanceTo` p)'
    glow_ = '(/ (`self.Stay`) 0.8)'
    inside = """(set `self.Stay` 0.0)
        (set `self.Armed` false)
        (`PlayerCameraManager.StopCameraFade` """ + CAM + """)"""
    write(N, 'EventGraph', """(event `self.ReceiveTick`
  """ + TICK + """
  """ + PHYSIS + """
  (if (and """ + has(PF, ',trip_n,') + """ (< (`self.Dest`) 3))
    (set `@P.Flags` (`KismetStringLibrary.Replace` """ + PF + """ ",trip_n," "," "CaseSensitive") p)
    """ + arrive + """)
  (if (and (and """ + ready + """ (== (`self.Dest`) 1)) (and (not """ + has(PF, ',mneme,') + ') (not ' + has(PF, ',mn_currenthint,') + """)))
    (`@P.PhysisGive` p ",mn_currenthint,")
    (`@P.PhysisQuest` p """ + lit(wrap(lore.QUEST_CURRENT)) + """))
  (`self.SetActorHiddenInGame` (not """ + ready + """))
  (if (> """ + gap + ' (+ ' + reach + """ 150.0))
    (set `self.Armed` true))
  (if (and (and """ + ready + """ (`self.Armed`)) (and (< """ + gap + ' ' + reach + """) (and (not (`@P.Cinematic` p)) (not (`@P.PhysisDead` p)))))
    (if (<= (`self.Stay`) 0.0)
      """ + snd(sound('travel')) + """)
    (set `self.Stay` (+ (`self.Stay`) DeltaSeconds))
    (`PlayerCameraManager.SetManualCameraFade` """ + CAM + ' ' + pick('(> %s 1.0)' % glow_, '1.0', glow_) + """ (make `LinearColor` 1.0 0.96 0.88 1.0) false)
    (if (and (>= (`self.Stay`) 0.8) (not (`self.Gone`)))
      (if (== (`self.Dest`) 2)
        (set `self.Gone` true)
        (`@P.PhysisMnemeHome` p)
        (elif (== (`self.Dest`) 1)
          (set `self.Gone` true)
          (`@P.PhysisToMneme` p)
          (elif (== (`self.Dest`) 3)
            (if (not """ + has(PF, ',mn_edge,') + """)
              (`@P.PhysisGive` p ",mn_edge,"))
            """ + gl.tagged('MnemeEdge', 'false', 'shown') + """
            """ + land('MnemeEdgeSpot', 'far') + """
            """ + inside + """
            (elif (== (`self.Dest`) 4)
              """ + land('MnemeMemorialSpot', 'near') + """
              """ + inside + """)))))
    (elif (> (`self.Stay`) 0.0)
      (set `self.Stay` 0.0)
      (`PlayerCameraManager.StopCameraFade` """ + CAM + """))))""")
    comp(N)
    defaults(N, {'Radius': 180.0})


# ---------------------------------------------------------------- BP_Physis

def physis_shells():
    P = 'BP_Physis'
    for name, kind in (('Weighing', 'bool'), ('WeighForce', 'bool'), ('WeighFear', 'float'), ('WeighAt', 'float')):
        var(P, name, kind, name == 'WeighForce')      # WeighForce is instance-editable: the play tests hold The Weight through it
    for name in ('PhysisToMneme', 'PhysisMnemeHome', 'PhysisWeight'):
        shell(P, name)
    comp(P)


def physis():
    P = 'BP_Physis'
    write(P, 'PhysisToMneme', """(fn `PhysisToMneme`
  (if (not """ + has(MINE, ',mneme,') + """)
    (`self.PhysisGive` ",mneme,"))
  (if (not """ + has(MINE, ',at_mneme,') + """)
    (`self.PhysisGive` ",at_mneme,"))
  (`self.PhysisGive` ",trip_n,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_Mneme" true "nocine,load"))""" % ARRIVE_CM)
    write(P, 'PhysisMnemeHome', """(fn `PhysisMnemeHome`
  (set `self.Flags` (`KismetStringLibrary.Replace` (`self.Flags`) ",at_mneme," "," "CaseSensitive"))
  (`self.PhysisGive` ",trip_n,")
  (`self.PhysisCheckpoint` %.1f %.1f %.1f)
  (`self.PhysisSaveGame`)
  (`GameplayStatics.OpenLevel` "L_CenterOfTheUniverse" true "nocine,load"))""" % HOME_CM)
    # The Weight has no act of its own: each BP_Weight reads the held key. Choosing it on a pad reports the ability.
    write(P, 'PhysisWeight', """(fn `PhysisWeight`
  (if """ + has(MINE, ',theweight,') + """
    (`self.PhysisUsedAbility` ",theweight,")))""")
    comp(P)


def whud():
    H = 'BP_PhysisHUD'
    shell(H, 'DrawWeight')
    write(H, 'DrawWeight', """(fn `DrawWeight`
  (params (SizeX :type "Float (double-precision)") (SizeY :type "Float (double-precision)"))
  (bind _u (/ SizeY 1080.0))
  (bind _asbp_physis (cast `@P` (`self.GetOwningPawn`)))
  (if (< (- (`KismetSystemLibrary.GetGameTimeInSeconds`) (`@P.WeighAt` _asbp_physis)) 0.4)
    (bind _w (* _u 520.0))
    (bind _x (- (* SizeX 0.5) (* _w 0.5)))
    (bind _y (- SizeY (* _u 150.0)))
    (`self.DrawRect` (struct :`R` 0.02 :`G` 0.02 :`B` 0.03 :`A` 0.6) _x _y _w (* _u 6.0))
    (`self.DrawRect` (struct :`R` 0.82 :`G` 0.80 :`B` 0.78 :`A` 0.9) _x _y (* _w (`KismetMathLibrary.FClamp` (`@P.WeighFear` _asbp_physis) 0.0 1.0)) (* _u 6.0))))""",
          'BP_PhysisHUD DrawWeight')
    call = '(`self.DrawAbility` SizeX SizeY)'
    patch(H, 'DrawCombat', [(call, call + '\n  (`self.DrawWeight` SizeX SizeY)')], 'DrawWeight', 'BP_PhysisHUD DrawCombat')
    comp(H)


PARTS = {'weight': weight, 'director': director, 'current': current, 'physis': physis, 'whud': whud}
OWN = ('weight', 'director', 'current', 'physis')

if __name__ == '__main__':
    import mneme_shared
    PARTS.update(mneme_shared.PARTS)
    parts = ARGS or list(OWN)
    print('Mneme arrival %s cm, memorial %s cm, Center arrival %s cm' % (ARRIVE_CM, MEMORIAL_CM, HOME_CM))
    if any(part in OWN for part in parts):
        physis_shells()
    for part in parts:
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
