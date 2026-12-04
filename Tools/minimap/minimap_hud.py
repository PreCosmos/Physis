"""The minimap's HUD logic (Tools/minimap/README.md), written into BP_PhysisHUD through the 5.9 Blueprint DSL tools with
the editor open:

    python3 Tools/minimap/minimap_hud.py fn      DrawMinimap (and the variables MiniArt, MiniTried, MiniConclave)
    python3 Tools/minimap/minimap_hud.py hook    ReceiveDrawHUD calls DrawMinimap after DrawCombat
    python3 Tools/minimap/minimap_hud.py preload ReceiveBeginPlay calls DrawMinimap 0 0: the level's map is loaded
                                                 while the level starts, not at the first frame after its cinematic
    python3 Tools/minimap/minimap_hud.py fn --dry   prints the graph instead of sending it

BP_PhysisHUD takes one DSL write per editor launch: run `fn`, then relaunch the editor and run `hook`, relaunch, run
`preload` (each compiles and saves). `hook` and `preload` patch the live event graph and do nothing when their call is
already there. DrawMinimap with SizeY 0 only loads the map (MiniTried, MiniArt) and draws nothing.

What it draws, below the main quest and level with the weapon panel on the right (u = SizeY / 1080):
  - a 300u square 24u from the left and 40u from the bottom: the level's map (/Game/UI/Minimap/T_UI_MiniMap<Level>,
    4096 pixels, the pause menu's map drawn larger) cut to a window of WINDOW of its width (147 m) around her, north up
    like the pause menu's map; the window stops at the map's edges and she moves off the middle instead;
  - a dark border, a thin gold frame and "N" just above it;
  - the pause map's marks inside the window: checkpoints (white once used), Divinity Rays by kind (puzzle gold, vault
    violet, cache light blue; red and cyan in the Conclave, as the pause map), grey once solved;
  - the green story ray while it is lit, kept on the frame's edge in its direction when it is outside the window;
  - her arrow (T_UI_MiniArrow) turned to where she faces.
It is not drawn during cinematics (ReceiveDrawHUD draws only the cinema then), with the pause menu open, during a
conversation, or in a level without minimap art (the Battle Station). The level's map is loaded once, by path, when
the HUD begins play (or on its first frame), so only that one is in memory.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools/blueprint_logic'))
import grove_logic as gl  # noqa: E402

HUD = 'BP_PhysisHUD'
HALF, SPAN = 92000.0, 184000.0       # the map art's frame: centre_overrides.MAP_HALF, x and y in [-HALF, HALF] cm
WINDOW = 0.08                        # of the map's width shown: 147 m
SIDE, LEFT, BOTTOM = 300.0, 24.0, 40.0
LEVELS = ('Center', 'Conclave', 'Grove', 'Arche', 'Halcyon', 'Hesper', 'Morrow', 'Asteria', 'Threshold', 'Ardent', 'Aithra',
          'Fallow', 'Eschatia', 'Mneme')
FONT = '"/Game/UI/F_Physis.F_Physis"'
P = '/Game/Characters/Physis/Blueprints/BP_Physis'
RAY = '/Game/Characters/Physis/Blueprints/BP_DivinityRay'
CHECKPOINT = '/Game/Characters/Physis/Blueprints/BP_Checkpoint'


def sx(loc):
    """Screen x of a world location (a bound vector) in the window."""
    return '(+ _left (* (/ (- (/ (+ (.y %s) %.1f) %.1f) _u0) %.4f) _side))' % (loc, HALF, SPAN, WINDOW)


def sy(loc):
    return '(+ _top (* (/ (- (/ (- %.1f (.x %s)) %.1f) _v0) %.4f) _side))' % (HALF, loc, SPAN, WINDOW)


def inside(x, y, inset):
    return ('(and (> %s (+ _left (* _u %.1f))) (< %s (- (+ _left _side) (* _u %.1f))) (> %s (+ _top (* _u %.1f))) '
            '(< %s (- (+ _top _side) (* _u %.1f))))' % (x, inset, x, inset, y, inset, y, inset))


def mark(x, y, size, colour):
    """A square mark with a dark edge, as the pause map's MapMark; size in u."""
    return ('(`self.DrawRect` (struct :`G` 0.01 :`B` 0.02 :`A` 0.85) (- %s (* _u %.2f)) (- %s (* _u %.2f)) (* _u %.2f) (* _u %.2f))\n'
            '        (`self.DrawRect` %s (- %s (* _u %.2f)) (- %s (* _u %.2f)) (* _u %.2f) (* _u %.2f))'
            % (x, size / 2 + 2, y, size / 2 + 2, size + 4, size + 4, colour, x, size / 2, y, size / 2, size, size))


def colour(done, kind, conclave):
    """The pause map's ray colours (PageMap): puzzle gold, vault violet (red in the Conclave), cache light blue (cyan in
    the Conclave), grey once its DoneToken is held."""
    def pick(puzzle, vault, cache, grey):
        return ('(select `bool` %s :`false` (select `bool` (== %s 1) :`false` (select `bool` (== %s 2) :`false` %s :`true` %s) '
                ':`true` %s) :`true` %s)' % (done, kind, kind, puzzle, cache, vault, grey))
    red = pick('1.0', '(select `bool` %s :`false` 0.78 :`true` 0.92)' % conclave, '(select `bool` %s :`false` 0.5 :`true` 0.55)' % conclave, '0.35')
    green = pick('0.8', '(select `bool` %s :`false` 0.45 :`true` 0.16)' % conclave, '(select `bool` %s :`false` 0.92 :`true` 0.8)' % conclave, '0.35')
    blue = pick('0.45', '(select `bool` %s :`false` 1.0 :`true` 0.12)' % conclave, '1.0', '0.38')
    return '(make `LinearColor` %s %s %s 1.0)' % (red, green, blue)


def frame_code():
    gold = '(struct :`R` 1.0 :`G` 0.78 :`B` 0.36 :`A` 0.6)'
    return '\n    '.join((
        '(`self.DrawRect` %s _left _top _side (* _u 2.0))' % gold,
        '(`self.DrawRect` %s _left (- (+ _top _side) (* _u 2.0)) _side (* _u 2.0))' % gold,
        '(`self.DrawRect` %s _left _top (* _u 2.0) _side)' % gold,
        '(`self.DrawRect` %s (- (+ _left _side) (* _u 2.0)) _top (* _u 2.0) _side)' % gold,
    ))


def draw_minimap():
    names = ',' + ','.join(LEVELS) + ','
    path = ('(`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` '
            '"/Game/UI/Minimap/T_UI_MiniMap" _name) ".T_UI_MiniMap") _name)')
    half_window = WINDOW / 2
    done = ('(and (not (`KismetStringLibrary.EqualEqual_StrStr` (`%s.DoneToken` _asbp_divinity_ray) "")) '
            '(`KismetStringLibrary.Contains` (`%s.Flags` _asbp_physis) (`%s.DoneToken` _asbp_divinity_ray)))' % (RAY, P, RAY))
    size = '(select `bool` (== _kind 1) :`false` (select `bool` (== _kind 2) :`false` 11.0 :`true` 9.0) :`true` 13.0)'
    # The story ray outside the window: on the frame's edge, along the line from the window's middle towards it.
    edge_t = ('(`KismetMathLibrary.FMin` 1.0 (`KismetMathLibrary.FMin` (/ _reach (`KismetMathLibrary.FMax` (`KismetMathLibrary.Abs` _dx) 0.001)) '
              '(/ _reach (`KismetMathLibrary.FMax` (`KismetMathLibrary.Abs` _dy) 0.001))))')
    code = '''(fn `DrawMinimap`
  (params (SizeX :type "Float (double-precision)") (SizeY :type "Float (double-precision)"))
  (if (not (`self.MiniTried`))
    (set `self.MiniTried` true)
    (bind _level (`GameplayStatics.GetCurrentLevelName` true))
    (bind _name (select `bool` (== _level "L_CenterOfTheUniverse") :`false` (`KismetStringLibrary.RightChop` _level 2) :`true` "Center"))
    (set `self.MiniConclave` (== _name "Conclave"))
    (if (`KismetStringLibrary.Contains` "NAMES" (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "," _name) ","))
      (bind _loaded (`KismetSystemLibrary.LoadAsset_Blocking` (`KismetSystemLibrary.Conv_SoftObjPathToSoftObjRef` (`KismetSystemLibrary.MakeSoftObjectPath` PATH))))
      (bind (_texture _isTexture) (cast `Texture2D` _loaded :!pure true))
      (set `self.MiniArt` _texture)))
  (bind _asbp_physis (cast `P` (`self.GetOwningPawn`)))
  (if (and (> SizeY 0.0) (`KismetSystemLibrary.IsValid` (`self.MiniArt`)) (not (`P.LogOpen` _asbp_physis)) (not (`P.Talking` _asbp_physis)))
    (bind _u (/ SizeY 1080.0))
    (bind _side (* _u SIDE))
    (bind _left (* _u LEFT))
    (bind _top (- SizeY (* _u TOPU)))
    (bind _here (`self.K2_GetActorLocation` _asbp_physis))
    (bind _u0 (`KismetMathLibrary.FClamp` (- (/ (+ (.y _here) HALF) SPAN) HALFWIN) 0.0 LASTWIN))
    (bind _v0 (`KismetMathLibrary.FClamp` (- (/ (- HALF (.x _here)) SPAN) HALFWIN) 0.0 LASTWIN))
    (`self.DrawRect` (struct :`R` 0.01 :`G` 0.02 :`B` 0.04 :`A` 0.72) (- _left (* _u 5.0)) (- _top (* _u 5.0)) (+ _side (* _u 10.0)) (+ _side (* _u 10.0)))
    (`self.DrawTexture` (`self.MiniArt`) _left _top _side _side _u0 _v0 WINDOW WINDOW)
    FRAME
    (bind _checkpoints (`GameplayStatics.GetAllActorsOfClass` "CHECKPOINT.BP_Checkpoint_C"))
    (for _checkpoint _checkpoints
      (bind _asbp_checkpoint (cast `CHECKPOINT` _checkpoint))
      (bind _cp_at (`self.K2_GetActorLocation` _asbp_checkpoint))
      (bind _used (`CHECKPOINT.Used` _asbp_checkpoint))
      (bind _cx CP_X)
      (bind _cy CP_Y)
      (if INSIDE_CP
        MARK_CP))
    (bind _rays (`GameplayStatics.GetAllActorsOfClass` "RAY.BP_DivinityRay_C"))
    (for _ray _rays
      (bind _asbp_divinity_ray (cast `RAY` _ray))
      (bind _ray_at (`self.K2_GetActorLocation` _asbp_divinity_ray))
      (bind _kind (`RAY.Kind` _asbp_divinity_ray))
      (bind _rx RAY_X)
      (bind _ry RAY_Y)
      (if (!= _kind 3)
        (if INSIDE_RAY
          (bind _size SIZE)
          (bind _done DONE)
          MARK_RAY)))
    (for _story _rays
      (bind _asbp_story (cast `RAY` _story))
      (bind _story_at (`self.K2_GetActorLocation` _asbp_story))
      (if (and (== (`RAY.Kind` _asbp_story) 3) (`RAY.Lit` _asbp_story))
        (bind _dx (- STORY_X (+ _left (/ _side 2.0))))
        (bind _dy (- STORY_Y (+ _top (/ _side 2.0))))
        (bind _reach (- (/ _side 2.0) (* _u 11.0)))
        (bind _edge EDGE_T)
        (bind _ex (+ (+ _left (/ _side 2.0)) (* _dx _edge)))
        (bind _ey (+ (+ _top (/ _side 2.0)) (* _dy _edge)))
        MARK_STORY))
    (bind (_nw _nh) (`self.GetTextSize` "N" FONT (* _u 0.35)))
    (`self.DrawTextPlate` "N" (- (+ _left (/ _side 2.0)) (/ _nw 2.0)) (- _top (+ _nh (* _u 7.0))) (* _u 0.35))
    (`self.DrawText` "N" (struct :`R` 1.0 :`G` 0.9 :`B` 0.7 :`A` 1.0) (- (+ _left (/ _side 2.0)) (/ _nw 2.0)) (- _top (+ _nh (* _u 7.0))) FONT (* _u 0.35))
    (bind _facing (`self.GetActorForwardVector` _asbp_physis))
    (bind _px (+ _left (* (/ (- (/ (+ (.y _here) HALF) SPAN) _u0) WINDOW) _side)))
    (bind _py (+ _top (* (/ (- (/ (- HALF (.x _here)) SPAN) _v0) WINDOW) _side)))
    (`self.DrawTexture` "/Game/UI/Minimap/T_UI_MiniArrow.T_UI_MiniArrow" (- _px (* _u 17.0)) (- _py (* _u 17.0)) (* _u 34.0) (* _u 34.0) 0.0 0.0 1.0 1.0 (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 1.0) "BLEND_Translucent" 1.0 false (`KismetMathLibrary.DegAtan2` (.y _facing) (.x _facing)) (0.5 0.5))))'''
    swaps = {
        'NAMES': names, 'PATH': path, 'SIDE': '%.1f' % SIDE, 'LEFT': '%.1f' % LEFT, 'TOPU': '%.1f' % (SIDE + BOTTOM),
        'HALFWIN': '%.4f' % half_window, 'LASTWIN': '%.4f' % (1.0 - WINDOW), 'HALF': '%.1f' % HALF, 'SPAN': '%.1f' % SPAN,
        'WINDOW': '%.4f' % WINDOW, 'FRAME': frame_code(), 'FONT': FONT,
        'CP_X': sx('_cp_at'), 'CP_Y': sy('_cp_at'), 'INSIDE_CP': inside('_cx', '_cy', 8.0),
        'MARK_CP': mark('_cx', '_cy', 12.0,
                        '(make `LinearColor` (select `bool` _used :`false` 0.45 :`true` 1.0) (select `bool` _used :`false` 0.5 :`true` 1.0) '
                        '(select `bool` _used :`false` 0.55 :`true` 1.0) 1.0)'),
        'RAY_X': sx('_ray_at'), 'RAY_Y': sy('_ray_at'), 'INSIDE_RAY': inside('_rx', '_ry', 8.0), 'SIZE': size, 'DONE': done,
        'MARK_RAY': mark_sized('_rx', '_ry', '_size', colour('_done', '_kind', '(`self.MiniConclave`)')),
        'STORY_X': sx('_story_at'), 'STORY_Y': sy('_story_at'), 'EDGE_T': edge_t,
        'MARK_STORY': mark('_ex', '_ey', 16.0, '(struct :`R` 0.3 :`G` 1.0 :`B` 0.4 :`A` 1.0)'),
    }
    # Longest keys first, so HALFWIN is not read as HALF + WIN, and P only where it is a whole backticked name.
    for key in sorted(swaps, key=len, reverse=True):
        code = code.replace(key, swaps[key])
    code = code.replace('`P`', '`%s`' % P).replace('`P.', '`%s.' % P)
    code = code.replace('`RAY`', '`%s`' % RAY).replace('`RAY.', '`%s.' % RAY).replace('"RAY.', '"%s.' % RAY)
    code = code.replace('`CHECKPOINT`', '`%s`' % CHECKPOINT).replace('`CHECKPOINT.', '`%s.' % CHECKPOINT).replace('"CHECKPOINT.', '"%s.' % CHECKPOINT)
    return code


def mark_sized(x, y, size, colour):
    """mark() with a size that is an expression (u units) rather than a number."""
    return ('(`self.DrawRect` (struct :`G` 0.01 :`B` 0.02 :`A` 0.85) (- %s (* _u (+ (/ %s 2.0) 2.0))) (- %s (* _u (+ (/ %s 2.0) 2.0))) '
            '(* _u (+ %s 4.0)) (* _u (+ %s 4.0)))\n'
            '          (`self.DrawRect` %s (- %s (* _u (/ %s 2.0))) (- %s (* _u (/ %s 2.0))) (* _u %s) (* _u %s))'
            % (x, size, y, size, size, size, colour, x, size, y, size, size, size))


HOOK_OLD = ('(`self.DrawCombat` (`KismetMathLibrary.Conv_IntToDouble` SizeX) (`KismetMathLibrary.Conv_IntToDouble` SizeY))')
PRELOAD_OLD = '(event `self.ReceiveBeginPlay`\n  (`self.ShowTutorial` ""))'
PRELOAD_NEW = '(event `self.ReceiveBeginPlay`\n  (`self.ShowTutorial` "")\n  (`self.DrawMinimap` 0.0 0.0))'
HOOK_NEW = HOOK_OLD + '\n      (`self.DrawMinimap` (`KismetMathLibrary.Conv_IntToDouble` SizeX) (`KismetMathLibrary.Conv_IntToDouble` SizeY))'


def main():
    parts = [a for a in sys.argv[1:] if not a.startswith('--')]
    if 'fn' in parts:
        if gl.DRY:
            print(draw_minimap())
        else:
            gl.var(HUD, 'MiniArt', 'object:/Script/Engine.Texture2D')
            gl.var(HUD, 'MiniTried', 'bool')
            gl.var(HUD, 'MiniConclave', 'bool')
            gl.shell(HUD, 'DrawMinimap')
            gl.write(HUD, 'DrawMinimap', draw_minimap())
            gl.comp(HUD)
            gl.save(HUD)
    if 'hook' in parts:
        gl.patch(HUD, 'EventGraph', [(HOOK_OLD, HOOK_NEW)], 'DrawMinimap')
        gl.comp(HUD)
        gl.save(HUD)
    if 'preload' in parts:
        code = gl.read(HUD, 'EventGraph') or ''
        begin = code[code.find('(event `self.ReceiveBeginPlay`'):]
        begin = begin[:begin.find('\n\n')] if '\n\n' in begin else begin
        if 'DrawMinimap' in begin:
            print('BeginPlay already loads the minimap')
        else:
            gl.patch(HUD, 'EventGraph', [(PRELOAD_OLD, PRELOAD_NEW)], PRELOAD_NEW)
            gl.comp(HUD)
            gl.save(HUD)
    if gl.FAILED:
        print('FAILED:', gl.FAILED)
        sys.exit(1)


if __name__ == '__main__':
    main()
