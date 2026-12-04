"""The Threshold's branches in the graphs other levels own (parts shared, hud, relic, music, quality of threshold_logic.py).

Each edit reads the live graph, changes its text and writes it back (arche_shared.edit): a Threshold branch goes in
front of Asteria's, found by its whole form (arche_shared.form), so nothing at the far end of a chain is counted. A
graph that already holds an edit's marker is left alone. The canonical read renames bindings, so Asteria's director is
found by its class path and its branch by the binding the read gives it (asteria_binding()).

Part quality is the author's fidelity stage 4 (2026-11-20): the Reckoning (,reckoning,) raises the ladder past max
graphics. PhysisFidelity gives 4; PhysisFidelityApply caps Quality at 3 (Ultra: sg 4, the engine's Cinematic, for
shadows, effects, post-processing and textures) and sets r.ViewDistanceScale 2.0; PhysisSetting stores 3 only when the
player picks Ultra (picking the top level stores High below stage 4, as before, so the game never switches to Ultra by
itself) and says that more unlocks while stage 4 is still ahead; the pause menu's Graphics row names Ultra.
"""
import re

import arche_shared as ash
import grove_logic as gl
import threshold_logic as tl

B = gl.B
THRESHOLD = '(> (`KismetArrayLibrary.Array_Length` _threshold) 0)'
BIND = '(bind _threshold (`GameplayStatics.GetAllActorsOfClass` "%sBP_ThresholdDirector.BP_ThresholdDirector_C"))' % B
ASTERIA_CLASS = 'BP_AsteriaDirector.BP_AsteriaDirector_C'
edit, once, form, before_form, has, flag = ash.edit, ash.once, ash.form, ash.before_form, ash.has, ash.flag


def bind_before(code, anchor):
    at = code.index(anchor)
    line = code.rfind('\n', 0, at) + 1
    indent = code[line:len(code) - len(code[line:].lstrip(' '))]
    return code[:line] + indent + BIND + '\n' + code[line:]


def asteria_binding(code):
    """The name the canonical read gave Asteria's director list (e.g. _outactors_6)."""
    found = re.search(r'\(bind (\S+) \(`GameplayStatics\.GetAllActorsOfClass` "[^"]*%s"\)\)' % re.escape(ASTERIA_CLASS), code)
    if not found:
        raise ValueError('no Asteria director binding')
    return found.group(1)


def shared():
    P = 'BP_Physis'

    def fidelity(code):
        # The Threshold's own flag counts as at least stage 2, as every level's does; the Reckoning is stage 4.
        old = has(',asteria,')
        code = once(code, old, '(or %s %s)' % (old, has(',threshold,')))
        lightstep = '(select `bool` %s :`false` ' % has(',lightstep,')
        at = code.index(lightstep)
        end = form(code, at)
        code = code[:at] + '(select `bool` %s :`false` %s :`true` 4)' % (has(',reckoning,'), code[at:end]) + code[end:]
        for last, new in ((',aug_hp12,', ',aug_hp13,'), (',aug_hp13,', ',aug_hp14,')):
            code = once(code, flag(last), '(+ %s %s)' % (flag(last), flag(new)))
        return code
    edit(P, 'PhysisFidelity', ',aug_hp14,', fidelity)

    music = tl.sound('music')

    def pick(code):
        name = asteria_binding(code)
        code = bind_before(code, ASTERIA_CLASS)
        opening = '(if (> (`KismetArrayLibrary.Array_Length` %s) 0)' % name
        return before_form(code, opening, '(if %s\n    (bind _thresholdmusic (`GameplayStatics.SpawnSound2D` "%s.%s" (* 0.1 (`self.MusicVol`))))\n'
                                          '    (set `self.MusicComp` _thresholdmusic)\n    (else\n    {old}))' % (THRESHOLD, music, music.split('/')[-1]))
    edit(P, 'PhysisMusicPick', 'BP_ThresholdDirector', pick)

    def load(code):
        opening = '(if (`KismetStringLibrary.Contains` (`%sBP_PhysisSave.Flags` _asbp_physis_save) ",at_asteria,")' % B
        at = code.index(opening)
        end = form(code, at)
        old = '(elif' + code[at + 3:end]
        return code[:at] + ('(if (`KismetStringLibrary.Contains` (`%sBP_PhysisSave.Flags` _asbp_physis_save) ",at_threshold,")\n'
                            '(`GameplayStatics.OpenLevel` "L_Threshold" true "nocine,load")\n%s)' % (B, old)) + code[end:]
    edit(P, 'PhysisLoadGame', ',at_threshold,', load)
    edit('BP_MenuHUD', 'MenuContinue', ',at_threshold,', load)
    gl.comp('BP_MenuHUD')

    def world(anchor):
        def change(code):
            code = bind_before(code, ASTERIA_CLASS)
            at = code.index(anchor) + len(anchor)
            assert code[at] == '(', code[at:at + 30]
            end = form(code, at)
            return code[:at] + '(select `bool` %s :`false` %s :`true` 10)' % (THRESHOLD, code[at:end]) + code[end:]
        return change
    # The save's exact spot: world 10 while a BP_ThresholdDirector stands in the level.
    edit(P, 'PhysisSaveGame', 'BP_ThresholdDirector', world('SpotWorld` (select `bool` (`self.SpotSafe`) :`true` '))
    edit(P, 'PhysisRestore', 'BP_ThresholdDirector', world('(== (`%sBP_PhysisSave.SpotWorld` _asbp_physis_save) ' % B))
    gl.comp(P)


def quality():
    """Fidelity stage 4: Ultra and 200% view distance (see the module's docstring)."""
    P = 'BP_Physis'

    def apply(code):
        code = once(code, '(set `self.QualityCap` (select `bool` (> Stage 2) :`false` Stage :`true` 2))',
                    '(set `self.QualityCap` (select `bool` (> Stage 3) :`false` (select `bool` (> Stage 2) :`false` Stage :`true` 2) :`true` 3))')
        code = once(code, '(select `bool` (== Stage 2) :`false` 1.4 :`true` 1.0)',
                    '(select `bool` (== Stage 2) :`false` (select `bool` (> Stage 3) :`false` 1.4 :`true` 2.0) :`true` 1.0)')
        menu = '(select `bool` (== (`self.Quality`) 2) :`false` 1 :`true` 3)'
        if code.count(menu) != 2:
            raise ValueError('%d menu detail selects, expected 2' % code.count(menu))
        return code.replace(menu, '(select `bool` (>= (`self.Quality`) 2) :`false` 1 :`true` 3)')
    edit(P, 'PhysisFidelityApply', '(> Stage 3)', apply)

    def setting(code):
        code = once(code, '(if (< (`self.QualityCap`) 2)', '(if (< (`self.QualityCap`) 3)')
        return once(code, '(set `self.QualityWanted` (select `bool` (== _returnvalue (`self.QualityCap`)) :`false` _returnvalue :`true` 2))',
                    '(set `self.QualityWanted` (select `bool` (and (== _returnvalue (`self.QualityCap`)) (< (`self.QualityCap`) 3)) :`false` _returnvalue :`true` 2))')
    edit(P, 'PhysisSetting', '(< (`self.QualityCap`) 3)', setting)
    gl.comp(P)

    def row(code):
        quality_ = '(`/Game/Characters/Physis/Blueprints/BP_Physis.Quality` _asbp_physis)'
        return once(code, ':`false` "High" :`true` "Medium")', ':`false` (select `bool` (> %s 2) :`false` "High" :`true` "Ultra") :`true` "Medium")' % quality_)
    edit('BP_PhysisHUD', 'DrawPauseMenu', '"Ultra"', row)
    gl.comp('BP_PhysisHUD')


MAP_NAMES = (('The Landing', 'Landing'), ("The Observers' Lodge", 'Lodge'), ('The First Night Rooms', 'First Night Rooms'), ('The Cut', 'Cut'),
             ('The Concourse', 'Concourse'), ('The Earthward Dock', 'Earthward Dock'), ('The Archeward Dock', 'Archeward Dock'), ('The Mast', 'Mast'),
             ('The Long Gallery', 'Long Gallery'), ('The Observatory', 'Observatory'))


def hud():
    plan = tl.plan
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
        name = asteria_binding(code)
        code = bind_before(code, ASTERIA_CLASS)
        asteria = '(elif (> (`KismetArrayLibrary.Array_Length` %s) 0)' % name
        if code.count(asteria) != 3:
            raise ValueError('%d Asteria branches, expected 3' % code.count(asteria))
        code = before_form(code, asteria, '(elif %s\n(`self.DrawTextPlate` "THE THRESHOLD: THE STATION BETWEEN" %s %s)\n'
                                          '(`self.DrawText` "THE THRESHOLD: THE STATION BETWEEN" (struct :`R` 1.0 :`G` 0.9 :`B` 0.72 :`A` 1.0) %s %s %s)\n{old})'
                           % (THRESHOLD, title, big, title, font, big), 2)
        code = before_form(code, asteria, '(elif %s\n%s\n{old})' % (THRESHOLD, '\n'.join(labels)), 1)
        code = before_form(code, asteria, '(elif %s\n(`self.DrawTexture` "/Game/UI/T_UI_MapThreshold.T_UI_MapThreshold" %s\n{old})' % (THRESHOLD, draw), 0)
        # The legend's cache row: Asteria's select (Night) inside the Threshold's (Station).
        legend = re.compile(r'\(select `bool` \(> \(`KismetArrayLibrary\.Array_Length` %s\) 0\) :`false` (\(select `bool` .*?\)) :`true` "Night Cache \(cyan ray\)"\)'
                            % re.escape(name))
        found = legend.findall(code)
        if len(found) != 2:
            raise ValueError('%d legend rows, expected 2' % len(found))
        return legend.sub(lambda m: '(select `bool` %s :`false` %s :`true` "Station Cache (cyan ray)")' % (THRESHOLD, m.group(0)), code)
    edit('BP_PhysisHUD', 'PageMap', 'BP_ThresholdDirector', change)
    gl.comp('BP_PhysisHUD')


def relic():
    lore = tl.lore
    rows = {row[1]: row for row in lore.THRESHOLD_SCANS}
    chain = ((',th_drum,', "The Ear's First Drum"), (',aug_hp13,', "The Commands' Core"), (',aug_hp14,', "The Observers' Cell"), (',th_log', 'Log-plate'),
             (',th_cache', 'Station Cache'))

    def change(code):
        opening = '(if (`KismetStringLibrary.Contains` _token ",lens,")'
        at = code.index(opening)
        end = form(code, at)
        head = ''
        for index, (token, title) in enumerate(chain):
            head += '(%s (`KismetStringLibrary.Contains` _token "%s")\n(`self.RelicTagAs` %s %s %s)\n' % (
                'if' if index == 0 else 'elif', token, gl.lit(title), gl.lit(gl.wrap(rows[title][2])), 'true' if rows[title][4] else 'false')
        return code[:at] + head + '(elif' + code[at + 3:end] + ')' * len(chain) + code[end:]
    edit('BP_Relic', 'RelicTag', ',th_drum,', change)
    gl.comp('BP_Relic')


def music():
    """PhysisMusicPick plays S_Music_Threshold: part shared wrote it there already when the music had been imported."""
    own = tl.TH + 'S_Music_Threshold'
    if not (tl.ROOT / ('Content' + own[5:] + '.uasset')).exists():
        print('music: S_Music_Threshold is not imported yet')
        gl.FAILED.append('music (no S_Music_Threshold)')
        return
    asteria = '"/Game/Asteria/Audio/S_Music_Asteria.S_Music_Asteria"'

    def change(code):
        if 'S_Music_Threshold' in code:
            return code
        if code.count(asteria) < 2:
            raise ValueError('%d uses of Asteria\'s music, expected 2 or more' % code.count(asteria))
        return code.replace(asteria, '"%s.S_Music_Threshold"' % own, 1)
    edit('BP_Physis', 'PhysisMusicPick', 'S_Music_Threshold', change)
    gl.comp('BP_Physis')


PARTS = {'shared': shared, 'hud': hud, 'relic': relic, 'music': music, 'quality': quality}
