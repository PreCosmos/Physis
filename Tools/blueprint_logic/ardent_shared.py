"""Ardent's branches in the graphs other levels own (parts shared, hud, relic, music, tanks of ardent_logic.py; part
travel is ardent_travel.py's).

Each edit reads the live graph, changes its text and writes it back (arche_shared.edit): an Ardent branch goes in front
of the Threshold's, found by its whole form (arche_shared.form), so nothing at the far end of a chain is counted. A graph
that already holds an edit's marker is left alone. The canonical read renames bindings, so the Threshold's director is
found by its class path and its branch by the binding the read gives it (threshold_binding()).
"""
import re

import arche_shared as ash
import grove_logic as gl
import ardent_logic as al

B = gl.B
ARDENT = '(> (`KismetArrayLibrary.Array_Length` _ardent) 0)'
BIND = '(bind _ardent (`GameplayStatics.GetAllActorsOfClass` "%sBP_ArdentDirector.BP_ArdentDirector_C"))' % B
THRESHOLD_CLASS = 'BP_ThresholdDirector.BP_ThresholdDirector_C'
edit, once, form, before_form, has, flag = ash.edit, ash.once, ash.form, ash.before_form, ash.has, ash.flag


def bind_before(code, anchor):
    at = code.index(anchor)
    line = code.rfind('\n', 0, at) + 1
    indent = code[line:len(code) - len(code[line:].lstrip(' '))]
    return code[:line] + indent + BIND + '\n' + code[line:]


def threshold_binding(code):
    """The name the canonical read gave the Threshold's director list (e.g. _outactors_7)."""
    found = re.search(r'\(bind (\S+) \(`GameplayStatics\.GetAllActorsOfClass` "[^"]*%s"\)\)' % re.escape(THRESHOLD_CLASS), code)
    if not found:
        raise ValueError('no Threshold director binding')
    return found.group(1)


def shared():
    P = 'BP_Physis'

    def fidelity(code):
        # Ardent's own flag counts as at least stage 2, as every level's does; two more Health tanks.
        old = has(',threshold,')
        code = once(code, old, '(or %s %s)' % (old, has(',ardent,')))
        for last, new in ((',aug_hp14,', ',aug_hp15,'), (',aug_hp15,', ',aug_hp16,')):
            code = once(code, flag(last), '(+ %s %s)' % (flag(last), flag(new)))
        return code
    edit(P, 'PhysisFidelity', ',aug_hp16,', fidelity)

    music = al.sound('music')

    def pick(code):
        name = threshold_binding(code)
        code = bind_before(code, THRESHOLD_CLASS)
        opening = '(if (> (`KismetArrayLibrary.Array_Length` %s) 0)' % name
        return before_form(code, opening, '(if %s\n    (bind _ardentmusic (`GameplayStatics.SpawnSound2D` "%s.%s" (* 0.1 (`self.MusicVol`))))\n'
                                          '    (set `self.MusicComp` _ardentmusic)\n    (else\n    {old}))' % (ARDENT, music, music.split('/')[-1]))
    edit(P, 'PhysisMusicPick', 'BP_ArdentDirector', pick)

    def load(code):
        opening = '(if (`KismetStringLibrary.Contains` (`%sBP_PhysisSave.Flags` _asbp_physis_save) ",at_threshold,")' % B
        at = code.index(opening)
        end = form(code, at)
        old = '(elif' + code[at + 3:end]
        return code[:at] + ('(if (`KismetStringLibrary.Contains` (`%sBP_PhysisSave.Flags` _asbp_physis_save) ",at_ardent,")\n'
                            '(`GameplayStatics.OpenLevel` "L_Ardent" true "nocine,load")\n%s)' % (B, old)) + code[end:]
    edit(P, 'PhysisLoadGame', ',at_ardent,', load)
    edit('BP_MenuHUD', 'MenuContinue', ',at_ardent,', load)
    gl.comp('BP_MenuHUD')

    def world(anchor):
        def change(code):
            code = bind_before(code, THRESHOLD_CLASS)
            at = code.index(anchor) + len(anchor)
            assert code[at] == '(', code[at:at + 30]
            end = form(code, at)
            return code[:at] + '(select `bool` %s :`false` %s :`true` 11)' % (ARDENT, code[at:end]) + code[end:]
        return change
    # The save's exact spot: world 11 while a BP_ArdentDirector stands in the level.
    edit(P, 'PhysisSaveGame', 'BP_ArdentDirector', world('SpotWorld` (select `bool` (`self.SpotSafe`) :`true` '))
    edit(P, 'PhysisRestore', 'BP_ArdentDirector', world('(== (`%sBP_PhysisSave.SpotWorld` _asbp_physis_save) ' % B))
    gl.comp(P)


MAP_NAMES = (('The Pump House', 'Pump House'), ('Ardent', 'Ardent'), ('The Boathouse', 'Boathouse'), ('The Rent', 'Rent'), ('The Junction', 'Junction'),
             ('The White Pan', 'White Pan'), ('The Quarry', 'Quarry'), ('The Rail Yard', 'Rail Yard'), ('The Mirror Field', 'Mirror Field'), ('The Kiln', 'Kiln'))


def hud():
    plan = al.plan
    size = '(* (* _returnvalue 0.85) 0.35)'
    font = '"/Game/UI/F_Physis.F_Physis"'
    labels = []
    for region, name in MAP_NAMES:
        x, y = plan.REGIONS[region][:2]
        u, v = (y + plan.MAP_HALF) / (2 * plan.MAP_HALF), (plan.MAP_HALF - x) / (2 * plan.MAP_HALF)
        px = '(- (+ _returnvalue_2 (* %.5f _returnvalue_4)) (* _returnvalue %.1f))' % (u, len(name) * 4.4)
        py = '(- (+ _returnvalue_3 (* %.5f _returnvalue_4)) (* _returnvalue 30.0))' % v
        labels.append('(`self.DrawTextPlate` "%s" %s %s %s)' % (name, px, py, size))
        labels.append('(`self.DrawText` "%s" (struct :`R` 0.95 :`G` 0.93 :`B` 0.88 :`A` 1.0) %s %s %s %s)' % (name, px, py, font, size))
    draw = '_returnvalue_2 _returnvalue_3 _returnvalue_4 _returnvalue_4 0.0 0.0 1.0 1.0)'
    title = '(* _returnvalue 960.0) (* _returnvalue 150.0)'
    big = '(* (* _returnvalue 1.5) 0.35)'

    def change(code):
        name = threshold_binding(code)
        code = bind_before(code, THRESHOLD_CLASS)
        threshold = '(elif (> (`KismetArrayLibrary.Array_Length` %s) 0)' % name
        if code.count(threshold) != 3:
            raise ValueError('%d Threshold branches, expected 3' % code.count(threshold))
        code = before_form(code, threshold, '(elif %s\n(`self.DrawTextPlate` "ARDENT: THE BURNING PLAIN" %s %s)\n'
                                            '(`self.DrawText` "ARDENT: THE BURNING PLAIN" (struct :`R` 1.0 :`G` 0.9 :`B` 0.72 :`A` 1.0) %s %s %s)\n{old})'
                           % (ARDENT, title, big, title, font, big), 2)
        code = before_form(code, threshold, '(elif %s\n%s\n{old})' % (ARDENT, '\n'.join(labels)), 1)
        code = before_form(code, threshold, '(elif %s\n(`self.DrawTexture` "/Game/UI/T_UI_MapArdent.T_UI_MapArdent" %s\n{old})' % (ARDENT, draw), 0)
        # The legend's cache row: the Threshold's select (Station) inside Ardent's (Works).
        legend = re.compile(r'\(select `bool` \(> \(`KismetArrayLibrary\.Array_Length` %s\) 0\) :`false` (\(select `bool` .*?\)) :`true` "Station Cache \(cyan ray\)"\)'
                            % re.escape(name))
        found = legend.findall(code)
        if len(found) != 2:
            raise ValueError('%d legend rows, expected 2' % len(found))
        return legend.sub(lambda m: '(select `bool` %s :`false` %s :`true` "Works Cache (cyan ray)")' % (ARDENT, m.group(0)), code)
    edit('BP_PhysisHUD', 'PageMap', 'BP_ArdentDirector', change)
    gl.comp('BP_PhysisHUD')


def relic():
    lore = al.lore
    rows = {row[1]: row for row in lore.ARDENT_SCANS}
    chain = ((',ad_waybill,', 'Tally\'s Waybill'), (',aug_hp16,', 'The Crucible\'s Heart'), (',aug_hp15,', 'The Regatta Bell'), (',ad_cache', 'Works Cache'))

    def change(code):
        opening = '(if (`KismetStringLibrary.Contains` _token ",th_drum,")'
        at = code.index(opening)
        end = form(code, at)
        head = ''
        for index, (token, title) in enumerate(chain):
            head += '(%s (`KismetStringLibrary.Contains` _token "%s")\n(`self.RelicTagAs` %s %s %s)\n' % (
                'if' if index == 0 else 'elif', token, gl.lit(title), gl.lit(gl.wrap(rows[title][2])), 'true' if rows[title][4] else 'false')
        return code[:at] + head + '(elif' + code[at + 3:end] + ')' * len(chain) + code[end:]
    edit('BP_Relic', 'RelicTag', ',ad_waybill,', change)
    gl.comp('BP_Relic')


def music():
    """PhysisMusicPick plays S_Music_Ardent: part shared wrote it there already when the music had been imported."""
    own = al.AD + 'S_Music_Ardent'
    if not (al.ROOT / ('Content' + own[5:] + '.uasset')).exists():
        print('music: S_Music_Ardent is not imported yet')
        gl.FAILED.append('music (no S_Music_Ardent)')
        return
    threshold = '"/Game/Threshold/Audio/S_Music_Threshold.S_Music_Threshold"'

    def change(code):
        if 'S_Music_Ardent' in code:
            return code
        if code.count(threshold) < 2:
            raise ValueError('%d uses of the Threshold\'s music, expected 2 or more' % code.count(threshold))
        return code.replace(threshold, '"%s.S_Music_Ardent"' % own, 1)
    edit('BP_Physis', 'PhysisMusicPick', 'S_Music_Ardent', change)
    gl.comp('BP_Physis')


def travel():
    import ardent_travel
    ardent_travel.travel()


# The reserve tanks' row in BP_PhysisHUD.DrawTimer. Tools/blueprint_logic/augment_fix.py drew sixteen icons 26 px apart
# from x 106 (1080p), inside the health bar that ends at 546; Ardent's two Health tanks make seventeen reserves and
# Aithra's two more make nineteen (review, 2026-11-22). Every icon now stands STEP apart, or closer when the row would
# pass LAST (the furthest a 20 px icon may start), and the row holds ICONS: one row, 26 px until it would overflow.
TANK_ICONS, TANK_FIRST, TANK_STEP, TANK_LAST = 24, 106.0, 26.0, 526.0


def tanks():
    H = 'BP_PhysisHUD'
    icon_name = 'T_UI_IconHealth'

    def change(code):
        forms = []
        at = code.find('(`self.DrawTexture` "/Game/UI/%s' % icon_name)
        while at >= 0:
            end = form(code, at)
            forms.append((at, end))
            at = code.find('(`self.DrawTexture` "/Game/UI/%s' % icon_name, end)
        icons = {}
        for start, end in forms:
            text = code[start:end]
            found = re.search(r'\(\* (_returnvalue[_0-9]*) (\d+\.\d+)\)', text)
            if not found:
                raise ValueError('a tank icon with no x: ' + text[:120])
            k = (float(found.group(2)) - TANK_FIRST) / TANK_STEP + 1
            if abs(k - round(k)) > 1e-6 or not 1 <= round(k) <= 16:
                raise ValueError('a tank icon at x %s' % found.group(2))
            if round(k) in icons:
                raise ValueError('two tank icons at x %s' % found.group(2))
            icons[int(round(k))] = (start, end, found.group(1), found.group(0))
        if sorted(icons) != list(range(1, 17)):
            raise ValueError('tank icons %s, expected 1-16' % sorted(icons))
        scale = icons[16][2]
        # The reserve count (the row's length) and the filled count, as the sixteenth icon tests them.
        start16, end16 = icons[16][0], icons[16][1]
        opening = code.rfind('(if (> ', 0, start16)
        reserve = re.match(r'\(if \(> (\S+) 15\.5\)', code[opening:])
        filled = re.search(r'\(> (\S+) 15\.5\)', code[start16:end16])
        if not reserve or not filled:
            raise ValueError('the sixteenth icon is not inside (if (> <reserves> 15.5) ...) or lacks its fill test')
        reserves, full = reserve.group(1), filled.group(1)
        step = '(`KismetMathLibrary.FMin` %.1f (/ %.1f (`KismetMathLibrary.FMax` (- %s 1.0) 1.0)))' % (TANK_STEP, TANK_LAST - TANK_FIRST, reserves)
        x = lambda k: '(* %s (+ %.1f (* %.1f %s)))' % (scale, TANK_FIRST, k - 1.0, step)
        sixteenth = code[start16:end16].replace(icons[16][3], x(16), 1)
        more = ''
        for k in range(TANK_ICONS, 16, -1):
            icon = sixteenth.replace(x(16), x(k), 1).replace('(> %s 15.5)' % full, '(> %s %.1f)' % (full, k - 0.5))
            more = '(if (> %s %.1f)\n  %s%s)' % (reserves, k - 0.5, icon, ('\n  ' + more) if more else '')
        # Rewrite from the last icon back, so the earlier indices stay right.
        for k in range(16, 0, -1):
            start, end, _, old = icons[k]
            text = code[start:end].replace(old, x(k), 1)
            if k == 16:
                text = text + '\n  ' + more
            code = code[:start] + text + code[end:]
        return code
    edit(H, 'DrawTimer', '(/ %.1f (`KismetMathLibrary.FMax`' % (TANK_LAST - TANK_FIRST), change)
    gl.comp(H)


PARTS = {'shared': shared, 'hud': hud, 'relic': relic, 'music': music, 'travel': travel, 'tanks': tanks}
