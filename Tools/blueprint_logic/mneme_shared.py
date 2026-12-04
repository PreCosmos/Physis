"""Mneme's branches in the graphs other levels own (parts shared, hud, relic, music of mneme_logic.py; part travel
re-bakes ardent_travel.py's table).

Each edit reads the live graph, changes its text and writes it back (arche_shared.edit): a Mneme branch goes in front
of Eschatia's, found by its whole form (arche_shared.form), so nothing at the far end of a chain is counted. A graph that
already holds an edit's marker is left alone. The canonical read renames bindings, so Eschatia's director is found by its
class path and its branch by the binding the read gives it (prev_binding()).
"""
import re

import arche_shared as ash
import grove_logic as gl
import mneme_logic as al

B = gl.B
MNEME = '(> (`KismetArrayLibrary.Array_Length` _mneme) 0)'
BIND = '(bind _mneme (`GameplayStatics.GetAllActorsOfClass` "%sBP_MnemeDirector.BP_MnemeDirector_C"))' % B
PREV_CLASS = 'BP_EschatiaDirector.BP_EschatiaDirector_C'
edit, once, form, before_form, has, flag = ash.edit, ash.once, ash.form, ash.before_form, ash.has, ash.flag


def bind_before(code, anchor):
    at = code.index(anchor)
    line = code.rfind('\n', 0, at) + 1
    indent = code[line:len(code) - len(code[line:].lstrip(' '))]
    return code[:line] + indent + BIND + '\n' + code[line:]


def prev_binding(code):
    """The name the canonical read gave Eschatia's director list (e.g. _outactors_8)."""
    found = re.search(r'\(bind (\S+) \(`GameplayStatics\.GetAllActorsOfClass` "[^"]*%s"\)\)' % re.escape(PREV_CLASS), code)
    if not found:
        raise ValueError('no Eschatia director binding')
    return found.group(1)


def shared():
    P = 'BP_Physis'

    def fidelity(code):
        # Mneme's own flag counts as at least stage 2, as every level's does; two more Health tanks.
        old = has(',eschatia,')
        code = once(code, old, '(or %s %s)' % (old, has(',mneme,')))
        for last, new in ((',aug_hp22,', ',aug_hp23,'), (',aug_hp23,', ',aug_hp24,')):
            code = once(code, flag(last), '(+ %s %s)' % (flag(last), flag(new)))
        return code
    edit(P, 'PhysisFidelity', ',aug_hp24,', fidelity)

    music = al.sound('music')

    def pick(code):
        name = prev_binding(code)
        code = bind_before(code, PREV_CLASS)
        opening = '(if (> (`KismetArrayLibrary.Array_Length` %s) 0)' % name
        return before_form(code, opening, '(if %s\n    (bind _mnememusic (`GameplayStatics.SpawnSound2D` "%s.%s" (* 0.1 (`self.MusicVol`))))\n'
                                          '    (set `self.MusicComp` _mnememusic)\n    (else\n    {old}))' % (MNEME, music, music.split('/')[-1]))
    edit(P, 'PhysisMusicPick', 'BP_MnemeDirector', pick)

    def load(code):
        opening = '(if (`KismetStringLibrary.Contains` (`%sBP_PhysisSave.Flags` _asbp_physis_save) ",at_eschatia,")' % B
        at = code.index(opening)
        end = form(code, at)
        old = '(elif' + code[at + 3:end]
        return code[:at] + ('(if (`KismetStringLibrary.Contains` (`%sBP_PhysisSave.Flags` _asbp_physis_save) ",at_mneme,")\n'
                            '(`GameplayStatics.OpenLevel` "L_Mneme" true "nocine,load")\n%s)' % (B, old)) + code[end:]
    edit(P, 'PhysisLoadGame', ',at_mneme,', load)
    edit('BP_MenuHUD', 'MenuContinue', ',at_mneme,', load)
    gl.comp('BP_MenuHUD')

    def world(anchor):
        def change(code):
            code = bind_before(code, PREV_CLASS)
            at = code.index(anchor) + len(anchor)
            assert code[at] == '(', code[at:at + 30]
            end = form(code, at)
            return code[:at] + '(select `bool` %s :`false` %s :`true` 15)' % (MNEME, code[at:end]) + code[end:]
        return change
    # The save's exact spot: world 15 while a BP_MnemeDirector stands in the level.
    edit(P, 'PhysisSaveGame', 'BP_MnemeDirector', world('SpotWorld` (select `bool` (`self.SpotSafe`) :`true` '))
    edit(P, 'PhysisRestore', 'BP_MnemeDirector', world('(== (`%sBP_PhysisSave.SpotWorld` _asbp_physis_save) ' % B))
    gl.comp(P)


MAP_NAMES = (('The Fall', 'Fall'), ('The Lee', 'Lee'), ('The Curlew', 'Curlew'), ('The Rift', 'Rift'), ('The Field', 'Field'), ('The Hold', 'Hold'),
             ('The Mirror', 'Mirror'), ('The Albatross', 'Albatross'), ('The Godwit', 'Godwit'), ('The Keel', 'Keel'), ('The Engine Deck', 'Engine Deck'))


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
        name = prev_binding(code)
        code = bind_before(code, PREV_CLASS)
        threshold = '(elif (> (`KismetArrayLibrary.Array_Length` %s) 0)' % name
        if code.count(threshold) != 3:
            raise ValueError('%d Eschatia branches, expected 3' % code.count(threshold))
        code = before_form(code, threshold, '(elif %s\n(`self.DrawTextPlate` "MNEME: THE MOON OF THE ELEVEN" %s %s)\n'
                                            '(`self.DrawText` "MNEME: THE MOON OF THE ELEVEN" (struct :`R` 0.88 :`G` 0.86 :`B` 1.0 :`A` 1.0) %s %s %s)\n{old})'
                           % (MNEME, title, big, title, font, big), 2)
        code = before_form(code, threshold, '(elif %s\n%s\n{old})' % (MNEME, '\n'.join(labels)), 1)
        code = before_form(code, threshold, '(elif %s\n(`self.DrawTexture` "/Game/UI/T_UI_MapMneme.T_UI_MapMneme" %s\n{old})' % (MNEME, draw), 0)
        # The legend's cache row: Eschatia's select (Order) inside Mneme's (Watch).
        legend = re.compile(r'\(select `bool` \(> \(`KismetArrayLibrary\.Array_Length` %s\) 0\) :`false` (\(select `bool` .*?\)) :`true` "Watch Cache \(cyan ray\)"\)'
                            % re.escape(name))
        found = legend.findall(code)
        if len(found) != 2:
            raise ValueError('%d legend rows, expected 2' % len(found))
        return legend.sub(lambda m: '(select `bool` %s :`false` %s :`true` "Compact Cache (cyan ray)")' % (MNEME, m.group(0)), code)
    edit('BP_PhysisHUD', 'PageMap', 'BP_MnemeDirector', change)
    gl.comp('BP_PhysisHUD')


def relic():
    lore = al.lore
    rows = {row[1]: row for row in lore.MNEME_SCANS}
    chain = ((',mn_plate,', 'The Tern\'s Nameplate'), (',aug_hp24,', 'The Surety\'s Bond'), (',aug_hp23,', 'The Roll'), (',mn_cache', 'Compact Cache'))

    def change(code):
        opening = '(if (`KismetStringLibrary.Contains` _token ",es_bowl,")'
        at = code.index(opening)
        end = form(code, at)
        head = ''
        for index, (token, title) in enumerate(chain):
            head += '(%s (`KismetStringLibrary.Contains` _token "%s")\n(`self.RelicTagAs` %s %s %s)\n' % (
                'if' if index == 0 else 'elif', token, gl.lit(title), gl.lit(gl.wrap(rows[title][2])), 'true' if rows[title][4] else 'false')
        return code[:at] + head + '(elif' + code[at + 3:end] + ')' * len(chain) + code[end:]
    edit('BP_Relic', 'RelicTag', ',mn_plate,', change)
    gl.comp('BP_Relic')


def music():
    """PhysisMusicPick plays S_Music_Mneme: part shared wrote it there already when the music had been imported."""
    own = al.AD + 'S_Music_Mneme'
    if not (al.ROOT / ('Content' + own[5:] + '.uasset')).exists():
        print('music: S_Music_Mneme is not imported yet')
        gl.FAILED.append('music (no S_Music_Mneme)')
        return
    threshold = '"/Game/Eschatia/Audio/S_Music_Eschatia.S_Music_Eschatia"'

    def change(code):
        if 'S_Music_Mneme' in code:
            return code
        if code.count(threshold) < 2:
            raise ValueError('%d uses of Eschatia\'s music, expected 2 or more' % code.count(threshold))
        return code.replace(threshold, '"%s.S_Music_Mneme"' % own, 1)
    edit('BP_Physis', 'PhysisMusicPick', 'S_Music_Mneme', change)
    gl.comp('BP_Physis')


def travel():
    """Still Point travel's table re-baked with Mneme's Still Points (ardent_travel.py reads Saved/Ardent/run/stills.json)."""
    import ardent_travel
    ardent_travel.travel()


PARTS = {'shared': shared, 'hud': hud, 'relic': relic, 'music': music, 'travel': travel}
