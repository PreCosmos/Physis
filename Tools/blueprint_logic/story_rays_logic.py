"""Main-story Divinity Rays (author, 2026-12-03: "The Settle location is not made clear. Please make main story
objectives have a bigger light ray than the rest of the rays and with a distinct green color."). Run from the project
folder with the editor open (Unreal 5.9 Blueprint tools), before Content/Python/physis_story_rays.py places the rays:
    python3 Tools/blueprint_logic/story_rays_logic.py [ray] [map] [--dry]
ray   BP_DivinityRay: NeedToken (instance editable: one or more tokens, ",a,b," meaning ,a, and ,b, are both needed;
      empty, as on every ray placed before, means none), Open, Done and Lit. A ray shows while every NeedToken token
      is in her Flags and no token of its DoneToken is (",a,|,b,": out at the first held; 2026-12-04, for crossings
      that no token records); a story ray (Kind 3) also hides while she is in a cinematic (the Center's
      awakening looks out over the Settle Shrine's ray). Lit says so for the map and the minimap, which read it.
map   BP_PhysisHUD.PageMap: a story ray (Kind 3) is marked in green, larger than the other kinds, drawn after them so
      nothing covers it, and only while it is Lit (a step not yet reached, or done, has no mark). The legend gains
      "Main story (green ray)" and a line saying what the green ray means.
Kinds: 0 puzzle (gold), 1 vault, 2 cache (each level's colours), 3 the main story (green: MI_DivinityRay_Story in the
Center, MI_CNRay_Story everywhere else).
"""
import sys

import grove_logic as gl  # noqa: E402  (the 5.9 dialect helpers: var, write, patch, comp, save)

RAY = 'BP_DivinityRay'
HUD = 'BP_PhysisHUD'
GREEN = (0.3, 1.0, 0.4)   # the map mark's colour: the rays' green, lifted to read on the map art


def ray():
    gl.var(RAY, 'NeedToken', 'string', True)
    gl.var(RAY, 'Open', 'bool')
    gl.var(RAY, 'Done', 'bool')
    gl.var(RAY, 'Lit', 'bool')
    gl.comp(RAY)
    # Open and Done are members, not bound values: the loops set them, and a bound pure expression would be read again.
    # DoneToken may name several tokens, ",a,|,b," (2026-12-04, crossings no token records): done at the first held.
    # A single token, as every ray placed before has, reads as it always did; an empty one is never done.
    gl.write(RAY, 'EventGraph', """(event `self.ReceiveBeginPlay`)

(event `self.ReceiveActorBeginOverlap`
  (params (OtherActor :type "Actor Object Reference")))

(event `self.ReceiveTick`
  """ + gl.TICK + """
  """ + gl.PHYSIS + """
  (set `self.Open` true)
  (for _need (`KismetStringLibrary.ParseIntoArray` (`self.NeedToken`) "," true)
    (if (not """ + gl.has(gl.PF, '(`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "," _need) ",")') + """)
      (set `self.Open` false)))
  (set `self.Done` false)
  (for _done (`KismetStringLibrary.ParseIntoArray` (`self.DoneToken`) "|" true)
    (if (`KismetStringLibrary.Contains` """ + gl.PF + """ _done)
      (set `self.Done` true)))
  (set `self.Lit` (and (and (`self.Open`) (not (and (== (`self.Kind`) 3) (`@P.Cinematic` p)))) (not (`self.Done`))))
  (`SceneComponent.SetVisibility` (`self.Shape`) (`self.Lit`) false))
""", 'BP_DivinityRay ray')
    gl.comp(RAY)


def map_page():
    """Edits the live PageMap: its ray loop and its legend, each matched exactly once, or nothing is written."""
    code = gl.read(HUD, 'PageMap')
    if code is None:
        gl.FAILED.append('PageMap (not read)')
        return
    lines = code.split('\n')
    kind = '      (bind _kind (`/Game/Characters/Physis/Blueprints/BP_DivinityRay.Kind` _asbp_divinity_ray))'
    if 'BP_DivinityRay.Lit' in code:
        print('PageMap already has the story rays', flush=True)
        return
    if lines.count(kind) != 1:
        gl.FAILED.append('PageMap: the ray loop has changed (%d matches)' % lines.count(kind))
        return
    at = lines.index(kind)
    mark = lines[at + 1]
    if not (mark.startswith('      (`self.MapMark` (.x _returnvalue_8)') and mark.endswith('))')):
        gl.FAILED.append('PageMap: the ray mark has changed')
        return
    # The old mark for the other kinds, then a second pass over the same rays for the story's, so a story mark is
    # drawn over any other mark at the same place.
    r, g, b = GREEN
    ray_loop = (kind + '\n      (if (!= _kind 3)\n        ' + mark.strip()[:-1] + '))\n'
                '    (for _story _outactors_16\n'
                '      (bind _asbp_story (cast `/Game/Characters/Physis/Blueprints/BP_DivinityRay` _story))\n'
                '      (if (and (== (`/Game/Characters/Physis/Blueprints/BP_DivinityRay.Kind` _asbp_story) 3) '
                '(`/Game/Characters/Physis/Blueprints/BP_DivinityRay.Lit` _asbp_story))\n'
                '        (bind _story_at (`self.K2_GetActorLocation` _asbp_story))\n'
                '        (`self.MapMark` (.x _story_at) (.y _story_at) (* _returnvalue 24.0) %s %s %s _returnvalue_2 _returnvalue_3 _returnvalue_4)))'
                % (r, g, b))
    cream = '(struct :`R` 1.0 :`G` 0.92 :`B` 0.78 :`A` 1.0)'
    dim = '(struct :`R` 0.62 :`G` 0.68 :`B` 0.74 :`A` 1.0)'
    font = '"/Game/UI/F_Physis.F_Physis"'

    def row(text, y, colour=cream, x=994.0, scale=1.05):
        return ('    (`self.DrawTextPlate` "%s" (* _returnvalue %s) (* _returnvalue %s) (* (* _returnvalue %s) 0.35))\n'
                '    (`self.DrawText` "%s" %s (* _returnvalue %s) (* _returnvalue %s) %s (* (* _returnvalue %s) 0.35))'
                % (text, x, y, scale, text, colour, x, y, font, scale))

    def key(rgb, y):
        return ('    (`self.DrawRect` (struct :`R` %s :`G` %s :`B` %s :`A` 1.0) (* _returnvalue 962.0) (* _returnvalue %s) '
                '(* _returnvalue 16.0) (* _returnvalue 16.0))' % (rgb + (y,)))
    note = 'A Divinity Ray rises over every puzzle until it is solved.'
    old_legend = '\n'.join([key((0.35, 0.35, 0.38), 476.0), row('Solved: its ray has gone out', 470.0),
                            row(note, 530.0, dim, 960.0, 1.0)])
    new_legend = '\n'.join([key(GREEN, 476.0), row('Main story (green ray)', 470.0),
                            key((0.35, 0.35, 0.38), 520.0), row('Solved: its ray has gone out', 514.0),
                            row(note, 574.0, dim, 960.0, 1.0),
                            row('A green ray rises over the next step of the story.', 606.0, dim, 960.0, 1.0)])
    old_loop = kind + '\n' + mark
    gl.patch(HUD, 'PageMap', [(old_loop, ray_loop), (old_legend, new_legend)], 'BP_DivinityRay.Lit', 'BP_PhysisHUD PageMap')
    gl.comp(HUD)


PARTS = {'ray': ray, 'map': map_page}

if __name__ == '__main__':
    for part in gl.ARGS or list(PARTS):
        PARTS[part]()
    for bp in gl.TOUCHED:
        gl.save(bp)
    print('FAILED:', gl.FAILED or 'none')
    sys.exit(1 if gl.FAILED else 0)
