"""Still Point travel, level 11's gain (author, 2026-11-20): from the pause menu's Map tab Physis can travel to any Still
Point she has reached, on any world. Part `travel` of ardent_logic.py (python3 Tools/blueprint_logic/ardent_logic.py travel).

Why it needs more than the map: a Still Point records itself with a token ,sp_<x>_<y>, in whole metres, which names no
level, and the later levels share one layout, so 84 Still Points give only 56 tokens. From now on every
PhysisCheckpoint also records ,spw<world>_<x>_<y>, (the world as PhysisSaveGame numbers it: 2 the Center ... 11 Ardent, 12 Aithra).
For saves made before, a Still Point counts as reached when its old token names no other level's Still Point, or when it
is a level's arrival and the level has been visited.

The table (TABLE) is baked here from every level's placed BP_Checkpoint actors (Saved/Ardent/run/stills.json, dumped
headless by Saved/Ardent/run/dump_stills.py): one entry per Still Point, `;` between entries, `|` between fields:
  world | level | world's name | Still Point | x | y | z (cm) | ,spw..., | ,sp_..., | unique (1/0) | arrival (1/0) |
  the level's visit token | its ,at_..., token
The Morning (Morrow) and the Night Within (Asteria) are inner spaces and are left out; the station is never reached
again, so it has none.

BP_Physis  WorldNow (int) and PhysisWorldNow (the level's world number, once per level); PhysisCheckpoint records the
           world-qualified token; PhysisStillTravel(Entry): refused inside an inner space; on this level it moves her
           there at once; elsewhere it strips every ,at_, and trip token, gives the destination's ,at_,, sets WorldNow to
           the destination's world (so the checkpoint's token names that world, not the one she leaves: review,
           2026-11-22), sets the checkpoint there, saves and opens the level (the load puts her at the checkpoint: the save's exact spot
           belongs to the world she left)
BP_PhysisHUD  PageTravel, drawn on the Map tab while ,travel, is held (the Kiln stopped): the reached Still Points of
           every world in a list under the legend, the chosen one ringed on its own world's map (another world's map is
           drawn over this one's); DrawPauseMenu's Map page reads up and down (MenuRow) and confirm, twice within 4 s
           of real time, to travel
"""
import collections
import json
import math
import re

import arche_shared as ash
import grove_logic as gl
import ardent_logic as al

B = gl.B
var, shell, write, comp, lit = gl.var, gl.shell, gl.write, gl.comp, gl.lit
edit, once, form = ash.edit, ash.once, ash.form
STILLS = al.ROOT / 'Saved/Ardent/run/stills.json'
# world: (level, name, visit token, ,at_ token, map art)
WORLDS = {2: ('L_CenterOfTheUniverse', 'The Center', ',center,', '', 'T_UI_MapCenter'), 3: ('L_Conclave', 'The Conclave', ',conclave,', ',at_conclave,', 'T_UI_MapConclave'),
          4: ('L_Grove', 'The Grove', ',grove,', ',at_grove,', 'T_UI_MapGrove'), 5: ('L_Arche', 'Arche', ',arche,', ',at_arche,', 'T_UI_MapArche'),
          6: ('L_Halcyon', 'Halcyon', ',halcyon,', ',at_halcyon,', 'T_UI_MapHalcyon'), 7: ('L_Hesper', 'Hesper', ',hesper,', ',at_hesper,', 'T_UI_MapHesper'),
          8: ('L_Morrow', 'Morrow', ',morrow,', ',at_morrow,', 'T_UI_MapMorrow'), 9: ('L_Asteria', 'Asteria', ',asteria,', ',at_asteria,', 'T_UI_MapAsteria'),
          10: ('L_Threshold', 'The Threshold', ',threshold,', ',at_threshold,', 'T_UI_MapThreshold'), 11: ('L_Ardent', 'Ardent', ',ardent,', ',at_ardent,', 'T_UI_MapArdent'),
          12: ('L_Aithra', 'Aithra', ',aithra,', ',at_aithra,', 'T_UI_MapAithra'), 13: ('L_Fallow', 'Fallow', ',fallow,', ',at_fallow,', 'T_UI_MapFallow'),
          14: ('L_Eschatia', 'Eschatia', ',eschatia,', ',at_eschatia,', 'T_UI_MapEschatia'),
          15: ('L_Mneme', 'Mneme', ',mneme,', ',at_mneme,', 'T_UI_MapMneme')}
INNER = ('The Morning', 'The Night Within')
# A level's arrival Still Point (where its current sets her down): reached by visiting the level.
ARRIVALS = {4: 'Hollow', 5: 'Landing', 6: 'Cliff Garden', 7: 'Sunward Stair', 8: 'Pass Chapel', 9: 'Moon Gate', 10: 'Landing', 11: 'Pump House', 12: 'The Lee', 13: 'The Verge', 14: 'The Landing'}
DIRECTORS = ((15, 'BP_MnemeDirector'), (14, 'BP_EschatiaDirector'), (13, 'BP_FallowDirector'), (12, 'BP_AithraDirector'), (11, 'BP_ArdentDirector'), (10, 'BP_ThresholdDirector'), (9, 'BP_AsteriaDirector'), (8, 'BP_MorrowDirector'), (7, 'BP_HesperDirector'),
             (6, 'BP_HalcyonDirector'), (5, 'BP_ArcheDirector'), (4, 'BP_GroveDirector'), (3, 'BP_ConclaveDirector'), (2, 'BP_Awakening'))
TRIPS = (',trip,', ',trip_g,', ',trip_a,', ',trip_h,', ',trip_s,', ',trip_m,', ',trip_y,', ',trip_t,', ',trip_d,', ',trip_i,', ',trip_f,', ',trip_e,')
ROWS = 10                 # list rows shown at once
CONFIRM = 4.0             # seconds of real time a first confirm waits for the second


def trunc(v):
    return int(v / 100.0)          # FTrunc of metres: toward zero, as the Blueprints do


def table():
    """(entries, count per world): the baked Still Points (see the module's docstring)."""
    data = json.loads(STILLS.read_text())
    plain = collections.Counter()
    for level in data.values():
        for row in level['rows']:
            plain[(trunc(row['x']), trunc(row['y']))] += 1
    entries, per = [], collections.Counter()
    for path, level in sorted(data.items(), key=lambda item: item[1]['world']):
        world = level['world']
        name, title, visit, at, _art = WORLDS[world][0], WORLDS[world][1], WORLDS[world][2], WORLDS[world][3], WORLDS[world][4]
        for row in level['rows']:
            label = re.sub(r'^(Scene )?Still Point ', '', row['label'])
            if label in INNER:
                continue
            x, y, z = row['x'], row['y'], row['z']
            key = (trunc(x), trunc(y))
            fields = (str(world), name, title, label, '%.0f' % x, '%.0f' % y, '%.0f' % z, ',spw%d_%d_%d,' % (world, key[0], key[1]), ',sp_%d_%d,' % key,
                      '1' if plain[key] == 1 else '0', '1' if ARRIVALS.get(world) == label else '0', visit, at)
            for field in fields:
                assert '|' not in field and ';' not in field and '"' not in field, field
            entries.append('|'.join(fields))
            per[world] += 1
    return entries, per


def world_chain():
    """The level's world number: nested selects over the directors' counts (bound as w<k> before it)."""
    expr = '1'
    for world, _bp in reversed(DIRECTORS):
        expr = '(select `bool` (> (`KismetArrayLibrary.Array_Length` w%d) 0) :`false` %s :`true` %d)' % (world, expr, world)
    return expr


def physis():
    P = 'BP_Physis'
    var(P, 'WorldNow', 'int')
    for name in ('PhysisWorldNow', 'PhysisStillTravel'):
        shell(P, name)
    binds = '\n    '.join('(bind w%d (`GameplayStatics.GetAllActorsOfClass` "@B%s.%s_C"))' % (world, bp, bp) for world, bp in DIRECTORS)
    write(P, 'PhysisWorldNow', """(fn `PhysisWorldNow`
  (if (<= (`self.WorldNow`) 0)
    """ + binds + """
    (set `self.WorldNow` """ + world_chain() + """)))""")
    cat = lambda *parts: parts[0] if len(parts) == 1 else '(`KismetStringLibrary.Concat_StrStr` %s %s)' % (parts[0], cat(*parts[1:]))
    spw = cat('",spw"', '(`KismetStringLibrary.Conv_IntToString` (`self.WorldNow`))', '"_"', '(`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.FTrunc` (/ X 100.0)))',
              '"_"', '(`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.FTrunc` (/ Y 100.0)))', '","')
    write(P, 'PhysisCheckpoint', """(fn `PhysisCheckpoint`
  (params (X :type "Float (double-precision)") (Y :type "Float (double-precision)") (Z :type "Float (double-precision)"))
  (set `self.CheckX` X)
  (set `self.CheckY` Y)
  (set `self.CheckZ` Z)
  (`self.PhysisWorldNow`)
  (if (and (> (`self.WorldNow`) 1) (not (`KismetStringLibrary.Contains` (`self.Flags`) """ + spw + """)))
    (set `self.Flags` (`KismetStringLibrary.Concat_StrStr` (`self.Flags`) """ + spw + """))))""")
    field = lambda k: '(`KismetArrayLibrary.Array_Get` (`KismetStringLibrary.ParseIntoArray` Entry "|" false) %d)' % k
    num = lambda k: '(`KismetStringLibrary.Conv_StringToDouble` %s)' % field(k)
    inner = '(or (and %s (not %s)) (and %s (not %s)))' % (gl.has(gl.MINE, ',mw_in,'), gl.has(gl.MINE, ',mw_out,'), gl.has(gl.MINE, ',as_in,'), gl.has(gl.MINE, ',as_out,'))
    strip = '\n        '.join('(set `self.Flags` (`KismetStringLibrary.Replace` (`self.Flags`) "%s" "" "CaseSensitive"))' % token
                               for token in [w[3] for w in WORLDS.values() if w[3]] + list(TRIPS))
    write(P, 'PhysisStillTravel', """(fn `PhysisStillTravel`
  (params (Entry :type String))
  (`self.PhysisWorldNow`)
  (if (or """ + inner + """ (`self.PhysisDead`))
    (set `self.MenuNote` """ + lit(al.lore.TRAVEL_REFUSE) + """)
    (else
      (`self.PhysisMenu` 4)
      (`GameplayStatics.PlaySound2D` "%s.%s" 1.0)""" % (al.sound('travel'), al.sound('travel').split('/')[-1]) + """
      (if (== (`KismetStringLibrary.Conv_StringToInt` """ + field(0) + """) (`self.WorldNow`))
        (`Actor.K2_SetActorLocation` self (`KismetMathLibrary.MakeVector` """ + num(4) + ' ' + num(5) + ' ' + num(6) + """) false true)
        (`self.PhysisCheckpoint` """ + num(4) + ' ' + num(5) + ' ' + num(6) + """)
        (`self.PhysisNote` (`KismetStringLibrary.Concat_StrStr` "Still Point: " """ + field(3) + """))
        (else
        """ + strip + """
        (if (not (`KismetStringLibrary.EqualEqual_StrStr` """ + field(12) + """ ""))
          (`self.PhysisGive` """ + field(12) + """))
        (set `self.WorldNow` (`KismetStringLibrary.Conv_StringToInt` """ + field(0) + """))
        (`self.PhysisCheckpoint` """ + num(4) + ' ' + num(5) + ' ' + num(6) + """)
        (`self.PhysisSaveGame`)
        (`GameplayStatics.OpenLevel` (`KismetStringLibrary.Conv_StringToName` """ + field(1) + """) true "nocine,load"))))))""")
    comp(P)


def hud():
    H = 'BP_PhysisHUD'
    entries, per = table()
    text = ';'.join(entries)
    for name, kind in (('TravelCount', 'int'), ('TravelPick', 'string'), ('TravelArmed', 'int'), ('TravelArmedAt', 'float')):
        var(H, name, kind)
    shell(H, 'PageTravel')
    font = '"/Game/UI/F_Physis.F_Physis"'
    u = '(/ SizeY 1080.0)'
    get = lambda array, k: '(`KismetArrayLibrary.Array_Get` %s %d)' % (array, k)
    parse = lambda value: '(`KismetStringLibrary.ParseIntoArray` %s "|" false)' % value
    reached = '(or (`KismetStringLibrary.Contains` flags {q}) (or (and (`KismetStringLibrary.EqualEqual_StrStr` {u_} "1") (`KismetStringLibrary.Contains` flags {p})) ' \
              '(and (`KismetStringLibrary.EqualEqual_StrStr` {a} "1") (`KismetStringLibrary.Contains` flags {v}))))'
    f = parse('entry')
    ok = reached.format(q=get(f, 7), u_=get(f, 9), p=get(f, 8), a=get(f, 10), v=get(f, 11))
    arts = ''
    for index, (world, row) in enumerate(sorted(WORLDS.items())):
        art = '(`self.DrawTexture` "/Game/UI/%s.%s" (* %s 110.0) (* %s 146.0) (* %s 800.0) (* %s 800.0) 0.0 0.0 1.0 1.0)' % (row[4], row[4], u, u, u, u)
        arts += '\n        (%s (== pw %d)\n          %s' % ('if' if index == 0 else 'elif', world, art)
    arts += ')' * len(WORLDS)
    mark = lambda array, size, r, g, b: '(`self.MapMark` %s %s (* %s %s) %s %s %s (* %s 110.0) (* %s 146.0) (* %s 800.0))' % (
        '(`KismetStringLibrary.Conv_StringToDouble` %s)' % get(array, 4), '(`KismetStringLibrary.Conv_StringToDouble` %s)' % get(array, 5), u, size, r, g, b, u, u, u)
    write(H, 'PageTravel', """(fn `PageTravel`
  (params (SizeX :type "Float (double-precision)") (SizeY :type "Float (double-precision)"))
  (locals (List :type "Array of String") (Row :type Integer) (First :type Integer))
  (bind physis (cast `@P` (`GameplayStatics.GetPlayerPawn` 0)))
  (bind flags (`@P.Flags` physis))
  (if (`KismetStringLibrary.Contains` flags ",travel,")
    (`@P.PhysisWorldNow` physis)
    (bind world (`@P.WorldNow` physis))
    (for entry (`KismetStringLibrary.ParseIntoArray` """ + lit(text) + """ ";" true)
      (if """ + ok + """
        (`KismetArrayLibrary.Array_Add` (`local.List`) entry)))
    (set `self.TravelCount` (`KismetArrayLibrary.Array_Length` (`local.List`)))
    (set `local.Row` (`KismetMathLibrary.Clamp` (`@P.MenuRow` physis) 0 (`KismetMathLibrary.Max` 0 (- (`self.TravelCount`) 1))))
    (set `local.First` (`KismetMathLibrary.Clamp` (- (`local.Row`) 4) 0 (`KismetMathLibrary.Max` 0 (- (`self.TravelCount`) """ + str(ROWS) + """))))
    (`self.DrawTextPlate` """ + lit(al.lore.TRAVEL_TITLE) + ' (* ' + u + ' 962.0) (* ' + u + ' 566.0) (* (* ' + u + """ 1.1) 0.35))
    (`self.DrawText` """ + lit(al.lore.TRAVEL_TITLE) + ' (struct :`R` 1.0 :`G` 0.9 :`B` 0.72 :`A` 1.0) (* ' + u + ' 962.0) (* ' + u + ' 566.0) ' + font + ' (* (* ' + u + """ 1.1) 0.35))
    (for (entry k) (`local.List`)
      (if (and (>= k (`local.First`)) (< k (+ (`local.First`) """ + str(ROWS) + """)))
        (bind fields """ + parse('entry') + """)
        (bind label (`KismetStringLibrary.Concat_StrStr` """ + get('fields', 2) + ' (`KismetStringLibrary.Concat_StrStr` ": " ' + get('fields', 3) + """)))
        (bind y (+ (* """ + u + ' 604.0) (* (* ' + u + """ 27.0) (- k (`local.First`)))))
        (if (== k (`local.Row`))
          (`self.DrawRect` (struct :`R` 1.0 :`G` 0.78 :`B` 0.36 :`A` 0.28) (* """ + u + ' 956.0) (- y (* ' + u + ' 3.0)) (* ' + u + ' 560.0) (* ' + u + """ 26.0)))
        (`self.DrawTextPlate` label (* """ + u + ' 968.0) y (* (* ' + u + """ 0.95) 0.35))
        (`self.DrawText` label """ + '(select `bool` (== k (`local.Row`)) :`false` (struct :`R` 0.75 :`G` 0.8 :`B` 0.84 :`A` 1.0) :`true` (struct :`R` 1.0 :`G` 0.95 :`B` 0.82 :`A` 1.0))' + ' (* ' + u + ' 968.0) y ' + font + ' (* (* ' + u + """ 0.95) 0.35))))
    (if (> (`self.TravelCount`) 0)
      (set `self.TravelPick` (`KismetArrayLibrary.Array_Get` (`local.List`) (`local.Row`)))
      (bind pick """ + parse('(`self.TravelPick`)') + """)
      (bind pw (`KismetStringLibrary.Conv_StringToInt` """ + get('pick', 0) + """))
      (if (not (== pw world))""" + arts + """
        (for other (`local.List`)
          (bind of """ + parse('other') + """)
          (if (== (`KismetStringLibrary.Conv_StringToInt` """ + get('of', 0) + """) pw)
            """ + mark('of', '18.0', '1.0', '1.0', '1.0') + """)))
      """ + mark('pick', '34.0', '1.0', '0.62', '0.18') + """
      (bind armed (and (== (`self.TravelArmed`) (`local.Row`)) (and (> (`self.TravelArmedAt`) 0.0) (< (- (`GameplayStatics.GetRealTimeSeconds`) (`self.TravelArmedAt`)) """ + '%.1f' % CONFIRM + """))))
      (bind ask (select `bool` armed :`false` """ + lit(al.lore.TRAVEL_HELP) + ' :`true` (`KismetStringLibrary.Concat_StrStr` "Confirm again to travel to " (`KismetStringLibrary.Concat_StrStr` ' + get('pick', 3) + """ "."))))
      (`self.DrawTextPlate` ask (* """ + u + ' 962.0) (* ' + u + ' 886.0) (* (* ' + u + """ 0.9) 0.35))
      (`self.DrawText` ask (struct :`R` 0.5 :`G` 1.0 :`B` 0.88 :`A` 1.0) (* """ + u + ' 962.0) (* ' + u + ' 886.0) ' + font + ' (* (* ' + u + """ 0.9) 0.35))
      (else
        (set `self.TravelPick` "")
        (`self.DrawTextPlate` "None reached yet." (* """ + u + ' 968.0) (* ' + u + ' 604.0) (* (* ' + u + """ 0.95) 0.35))
        (`self.DrawText` "None reached yet." (struct :`R` 0.62 :`G` 0.68 :`B` 0.74 :`A` 1.0) (* """ + u + ' 968.0) (* ' + u + ' 604.0) ' + font + ' (* (* ' + u + """ 0.95) 0.35))))))""",
          label='BP_PhysisHUD PageTravel')
    comp(H)

    keys = lambda names: ' '.join(['(or'] * (len(names) - 1)) + ' ' + ' '.join(
        ('(`PlayerController.WasInputKeyJustPressed` _returnvalue (struct :`KeyName` %s))' % n) + (')' if i else '') for i, n in enumerate(names))
    up = keys(('Up', 'W', 'Gamepad_DPad_Up', 'Gamepad_LeftStick_Up'))
    down = keys(('Down', 'S', 'Gamepad_DPad_Down', 'Gamepad_LeftStick_Down'))
    confirm = keys(('E', 'Enter', 'SpaceBar', 'Gamepad_FaceButton_Bottom'))
    row = '(`/Game/Characters/Physis/Blueprints/BP_Physis.MenuRow` _asbp_physis)'

    def change(code):
        old = '(if (== _menupage_2 4)\n    (`self.PageMap` SizeX SizeY))'
        if code.count(old) != 1:
            raise ValueError('%d map-page calls, expected 1' % code.count(old))
        new = ('(if (== _menupage_2 4)\n    (`self.PageMap` SizeX SizeY)\n    (`self.PageTravel` SizeX SizeY)\n'
               '    (if (and (`KismetStringLibrary.Contains` (`/Game/Characters/Physis/Blueprints/BP_Physis.Flags` _asbp_physis) ",travel,") (> (`self.TravelCount`) 0))\n'
               '      (bind _trow %s)\n'
               '      (if %s\n        (set `/Game/Characters/Physis/Blueprints/BP_Physis.MenuRow` (select `bool` (> _trow 0) :`false` 0 :`true` (- _trow 1)) _asbp_physis)\n'
               '        (set `self.TravelArmed` -1))\n'
               '      (if %s\n        (set `/Game/Characters/Physis/Blueprints/BP_Physis.MenuRow` (select `bool` (< _trow (- (`self.TravelCount`) 1)) :`false` (- (`self.TravelCount`) 1) :`true` (+ _trow 1)) _asbp_physis)\n'
               '        (set `self.TravelArmed` -1))\n'
               '      (if %s\n'
               '        (if (and (== (`self.TravelArmed`) _trow) (and (> (`self.TravelArmedAt`) 0.0) (< (- (`GameplayStatics.GetRealTimeSeconds`) (`self.TravelArmedAt`)) %.1f)))\n'
               '          (set `self.TravelArmed` -1)\n'
               '          (`/Game/Characters/Physis/Blueprints/BP_Physis.PhysisStillTravel` _asbp_physis (`self.TravelPick`))\n'
               '          (else\n            (set `self.TravelArmed` _trow)\n            (set `self.TravelArmedAt` (`GameplayStatics.GetRealTimeSeconds`)))))))'
               % (row, up, down, confirm, CONFIRM))
        return code.replace(old, new)
    edit(H, 'DrawPauseMenu', 'PageTravel', change)

    # A graph written before 2026-11-22 holds the confirm without its "armed at all" test: TravelArmed and TravelArmedAt
    # start at 0, so row 0 counted as armed for the first 4 s of real time in every level (review, 2026-11-22).
    def armed(code):
        old = '(< (- (`GameplayStatics.GetRealTimeSeconds`) (`self.TravelArmedAt`)) %.1f)' % CONFIRM
        if code.count(old) != 1:
            raise ValueError('%d armed tests, expected 1' % code.count(old))
        return code.replace(old, '(and (> (`self.TravelArmedAt`) 0.0) %s)' % old)
    edit(H, 'DrawPauseMenu', '(> (`self.TravelArmedAt`) 0.0)', armed)
    comp(H)


def travel():
    entries, per = table()
    print('Still Point travel: %d Still Points (%s)' % (len(entries), ', '.join('%d: %d' % item for item in sorted(per.items()))))
    physis()
    hud()
