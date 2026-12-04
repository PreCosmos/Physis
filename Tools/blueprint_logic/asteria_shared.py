"""Asteria branches in the graphs other levels own (parts shared, hud, relic, music of asteria_logic.py).

Each edit reads the live graph, changes its text and writes it back (arche_shared.edit): an Asteria branch goes in front
of Morrow's, found by its whole form (arche_shared.form), so nothing at the far end of a chain is counted. A graph that
already holds an edit's marker is left alone. The canonical read renames bindings, so Morrow's director is found by its
class path and its branch by the binding the read gives it (morrow_binding()).
"""
import re

import arche_shared as ash
import grove_logic as gl
import asteria_logic as al

B = gl.B
ASTERIA = '(> (`KismetArrayLibrary.Array_Length` _asteria) 0)'
BIND = '(bind _asteria (`GameplayStatics.GetAllActorsOfClass` "%sBP_AsteriaDirector.BP_AsteriaDirector_C"))' % B
MORROW_CLASS = 'BP_MorrowDirector.BP_MorrowDirector_C'
edit, once, form, before_form, has, flag = ash.edit, ash.once, ash.form, ash.before_form, ash.has, ash.flag


def bind_before(code, anchor):
    at = code.index(anchor)
    line = code.rfind('\n', 0, at) + 1
    indent = code[line:len(code) - len(code[line:].lstrip(' '))]
    return code[:line] + indent + BIND + '\n' + code[line:]


def morrow_binding(code):
    """The name the canonical read gave Morrow's director list (e.g. _outactors_5)."""
    found = re.search(r'\(bind (\S+) \(`GameplayStatics\.GetAllActorsOfClass` "[^"]*%s"\)\)' % re.escape(MORROW_CLASS), code)
    if not found:
        raise ValueError('no Morrow director binding')
    return found.group(1)


def shared():
    P = 'BP_Physis'

    def fidelity(code):
        stage = '(or (or (or (or (or %s %s) %s) %s) %s) %s)' % (has(',settle,'), has(',conclave,'), has(',grove,'), has(',arche,'), has(',halcyon,'),
                                                               has(',hesper,'))
        stage = '(or %s %s)' % (stage, has(',morrow,'))
        code = once(code, stage, '(or %s %s)' % (stage, has(',asteria,')))
        for last, new in ((',aug_hp11,', ',aug_hp12,'), (',aug_katana9,', ',aug_katana10,'), (',aug_pistol8,', ',aug_pistol9,'),
                          (',aug_defense9,', ',aug_defense10,'), (',aug_agility9,', ',aug_agility10,')):
            code = once(code, flag(last), '(+ %s %s)' % (flag(last), flag(new)))
        return code
    edit(P, 'PhysisFidelity', ',aug_hp12,', fidelity)

    music = al.sound('music')

    def pick(code):
        name = morrow_binding(code)
        code = bind_before(code, MORROW_CLASS)
        opening = '(if (> (`KismetArrayLibrary.Array_Length` %s) 0)' % name
        return before_form(code, opening, '(if %s\n    (bind _asteriamusic (`GameplayStatics.SpawnSound2D` "%s.%s" (* 0.1 (`self.MusicVol`))))\n'
                                          '    (set `self.MusicComp` _asteriamusic)\n    (else\n    {old}))' % (ASTERIA, music, music.split('/')[-1]))
    edit(P, 'PhysisMusicPick', 'BP_AsteriaDirector', pick)

    def load(code):
        opening = '(if (`KismetStringLibrary.Contains` (`%sBP_PhysisSave.Flags` _asbp_physis_save) ",at_morrow,")' % B
        at = code.index(opening)
        end = form(code, at)
        old = '(elif' + code[at + 3:end]
        return code[:at] + ('(if (`KismetStringLibrary.Contains` (`%sBP_PhysisSave.Flags` _asbp_physis_save) ",at_asteria,")\n'
                            '(`GameplayStatics.OpenLevel` "L_Asteria" true "nocine,load")\n%s)' % (B, old)) + code[end:]
    edit(P, 'PhysisLoadGame', ',at_asteria,', load)
    edit('BP_MenuHUD', 'MenuContinue', ',at_asteria,', load)
    gl.comp('BP_MenuHUD')

    def world(anchor):
        def change(code):
            code = bind_before(code, MORROW_CLASS)
            at = code.index(anchor) + len(anchor)
            assert code[at] == '(', code[at:at + 30]
            end = form(code, at)
            return code[:at] + '(select `bool` %s :`false` %s :`true` 9)' % (ASTERIA, code[at:end]) + code[end:]
        return change
    # The save's exact spot: world 9 while a BP_AsteriaDirector stands in the level.
    edit(P, 'PhysisSaveGame', 'BP_AsteriaDirector', world('SpotWorld` (select `bool` (`self.SpotSafe`) :`true` '))
    edit(P, 'PhysisRestore', 'BP_AsteriaDirector', world('(== (`%sBP_PhysisSave.SpotWorld` _asbp_physis_save) ' % B))
    gl.comp(P)


MAP_NAMES = (('The Moon Gate', 'Moon Gate'), ('The House of Lamps', 'House of Lamps'), ('The Hall of Charts', 'Hall of Charts'), ('The Rift', 'Rift'),
             ('The Star Market', 'Star Market'), ('The Moon Pools', 'Moon Pools'), ('The Lantern Galleries', 'Galleries'),
             ('The Watch Rock', 'Watch Rock'), ('The Night Road', 'Night Road'), ('The Orrery', 'Orrery'))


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
        labels.append('(`self.DrawText` "%s" (struct :`R` 0.86 :`G` 0.9 :`B` 1.0 :`A` 1.0) %s %s %s %s)' % (name, px, py, font, size))
    draw = '_returnvalue_2 _returnvalue_3 _returnvalue_4 _returnvalue_4 0.0 0.0 1.0 1.0)'
    title = '(* _returnvalue 960.0) (* _returnvalue 150.0)'
    big = '(* (* _returnvalue 1.5) 0.35)'

    def change(code):
        name = morrow_binding(code)
        code = bind_before(code, MORROW_CLASS)
        morrow = '(elif (> (`KismetArrayLibrary.Array_Length` %s) 0)' % name
        if code.count(morrow) != 3:
            raise ValueError('%d Morrow branches, expected 3' % code.count(morrow))
        code = before_form(code, morrow, '(elif %s\n(`self.DrawTextPlate` "ASTERIA: THE CITY OF HIDDEN STARS" %s %s)\n'
                                         '(`self.DrawText` "ASTERIA: THE CITY OF HIDDEN STARS" (struct :`R` 0.8 :`G` 0.78 :`B` 1.0 :`A` 1.0) %s %s %s)\n{old})'
                           % (ASTERIA, title, big, title, font, big), 2)
        code = before_form(code, morrow, '(elif %s\n%s\n{old})' % (ASTERIA, '\n'.join(labels)), 1)
        code = before_form(code, morrow, '(elif %s\n(`self.DrawTexture` "/Game/UI/T_UI_MapAsteria.T_UI_MapAsteria" %s\n{old})' % (ASTERIA, draw), 0)
        # The legend's cache row: Morrow's select (Echo / Frost) inside Asteria's (Night).
        legend = re.compile(r'\(select `bool` \(> \(`KismetArrayLibrary\.Array_Length` %s\) 0\) :`false` "Echo Cache \(cyan ray\)" :`true` "Frost Cache \(cyan ray\)"\)'
                            % re.escape(name))
        found = legend.findall(code)
        if len(found) != 2:
            raise ValueError('%d legend rows, expected 2' % len(found))
        return legend.sub(lambda m: '(select `bool` %s :`false` %s :`true` "Night Cache (cyan ray)")' % (ASTERIA, m.group(0)), code)
    edit('BP_PhysisHUD', 'PageMap', 'BP_AsteriaDirector', change)
    gl.comp('BP_PhysisHUD')


def relic():
    lore = al.lore
    rows = {row[1]: row for row in lore.ASTERIA_SCANS}
    chain = ((',lens,', "Wend's Lens"), (',aug_hp12,', "The Shroud's Heart"), (',as_firstchart,', 'The First Chart'), (',as_cache', 'Night Cache'))

    def change(code):
        opening = '(if (`KismetStringLibrary.Contains` _token ",satchel,")'
        at = code.index(opening)
        end = form(code, at)
        head = ''
        for index, (token, title) in enumerate(chain):
            head += '(%s (`KismetStringLibrary.Contains` _token "%s")\n(`self.RelicTagAs` %s %s %s)\n' % (
                'if' if index == 0 else 'elif', token, gl.lit(title), gl.lit(gl.wrap(rows[title][2])), 'true' if rows[title][4] else 'false')
        return code[:at] + head + '(elif' + code[at + 3:end] + ')' * len(chain) + code[end:]
    edit('BP_Relic', 'RelicTag', ',aug_hp12,', change)
    gl.comp('BP_Relic')


def music():
    """PhysisMusicPick plays S_Music_Asteria (after asteria:audio). Part `shared` wrote Asteria's branch with Hesper's
    music while Asteria had none: it is the first of Hesper's uses."""
    own = al.AS + 'S_Music_Asteria'
    if not (al.ROOT / ('Content' + own[5:] + '.uasset')).exists():
        print('music: S_Music_Asteria is not imported yet')
        gl.FAILED.append('music (no S_Music_Asteria)')
        return
    hesper = '"/Game/Hesper/Audio/S_Music_Hesper.S_Music_Hesper"'

    def change(code):
        if code.count(hesper) < 2:
            raise ValueError('%d uses of Hesper\'s music, expected 2 or more' % code.count(hesper))
        return code.replace(hesper, '"%s.S_Music_Asteria"' % own, 1)
    edit('BP_Physis', 'PhysisMusicPick', 'S_Music_Asteria', change)
    gl.comp('BP_Physis')


PARTS = {'shared': shared, 'hud': hud, 'relic': relic, 'music': music}
