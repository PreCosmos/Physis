"""Blueprint logic of the finale (Tools/finale/README.md). Run from the project folder with the editor open, after
Tools/finale/finale_assets.py has made the assets:
    python3 Tools/finale/finale_logic.py [hud] [--dry]

hud   BP_FinaleHUD: L_Finale's whole show. Black over the screen; the finale video (Content/Movies/Physis_Finale.webm,
      the credits on black and then the scenes) drawn fitted to the screen; the song started the moment the video
      plays, so the two run together (both are the song's length); the main menu once the song has ended. The song's
      volume follows the Music Volume setting as the game's music does (0.1 x MusicVol for the levels' scores; this
      song is mastered 3 dB quieter than they are, so 0.145 x MusicVol, at most 1).
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools/blueprint_logic'))
ARGS = [a for a in sys.argv[1:] if a != '--dry']
_argv, sys.argv = sys.argv, [a for a in sys.argv if a == '--dry' or a == sys.argv[0]]
import grove_logic as gl  # noqa: E402
sys.argv = _argv

H = 'BP_FinaleHUD'
CLOSING_END = 132.6      # Mneme's closing narration ends 132.6 s after ClosingAt (mneme_logic.line_times: its voiced lines)
OLD_GAP = 4.0 + 2.0      # the old ending: closing end + 4 + 6 a credit + 2
LENGTH = 249.36          # the song and the video, in seconds
GAIN = 0.145             # x MusicVol (default 6: 0.87)
WAIT = 6.0               # if the video has not started playing by then, the song starts anyway (black, no picture)
VIDEO_W, VIDEO_H = 1920.0, 1080.0
SAVE = '`/Game/Characters/Physis/Blueprints/BP_PhysisSave`'
NOW = '(`GameplayStatics.GetRealTimeSeconds`)'


def hud():
    for name, kind in (('Player', 'object:/Script/MediaAssets.MediaPlayer'), ('Source', 'object:/Script/MediaAssets.FileMediaSource'),
                       ('Video', 'object:/Script/MediaAssets.MediaTexture'), ('Song', 'object:/Script/Engine.SoundBase'),
                       ('SongComp', 'object:/Script/Engine.AudioComponent')):
        gl.var(H, name, kind)
    for name, kind in (('Started', 'bool'), ('Ended', 'bool'), ('StartAt', 'float'), ('OpenedAt', 'float'), ('Gain', 'float')):
        gl.var(H, name, kind, name == 'StartAt')       # StartAt editable: a test can skip to the song's end
    gl.write(H, 'EventGraph', """(event `self.ReceiveBeginPlay`
  (set `self.OpenedAt` """ + NOW + """)
  (set `self.Gain` %.3f)
  (if (`GameplayStatics.DoesSaveGameExist` "PhysisSettings" 0)
    (bind saved (cast """ % (GAIN * 6.0) + SAVE + """ (`GameplayStatics.LoadGameFromSlot` "PhysisSettings" 0)))
    (if (`KismetSystemLibrary.IsValid` saved)
      (set `self.Gain` (`KismetMathLibrary.FMin` 1.0 (* %.3f (""" % GAIN + SAVE[:-1] + """.MusicVol` saved))))))
  (`MediaPlayer.OpenSource` (`self.Player`) (`self.Source`)))

(event `self.ReceiveDrawHUD`
  (params (SizeX :type Integer) (SizeY :type Integer))
  (bind w (`KismetMathLibrary.Conv_IntToDouble` SizeX))
  (bind h (`KismetMathLibrary.Conv_IntToDouble` SizeY))
  (`self.DrawRect` (struct :`R` 0.0 :`G` 0.0 :`B` 0.0 :`A` 1.0) 0.0 0.0 w h)
  (if (and (not (`self.Started`)) (or (`MediaPlayer.IsPlaying` (`self.Player`)) (> (- """ + NOW + """ (`self.OpenedAt`)) %.1f)))
    (set `self.Started` true)
    (set `self.StartAt` """ % WAIT + NOW + """)
    (set `self.SongComp` (`GameplayStatics.SpawnSound2D` (`self.Song`) (`self.Gain`))))
  (if (`self.Started`)
    (bind fit (`KismetMathLibrary.FMin` (/ w %.1f) (/ h %.1f)))""" % (VIDEO_W, VIDEO_H) + """
    (`self.DrawTexture` (`self.Video`) (/ (- w (* fit %.1f)) 2.0) (/ (- h (* fit %.1f)) 2.0) (* fit %.1f) (* fit %.1f) 0.0 0.0 1.0 1.0 (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 1.0)))""" % (VIDEO_W, VIDEO_H, VIDEO_W, VIDEO_H) + """
  (if (and (`self.Started`) (and (not (`self.Ended`)) (> (- """ + NOW + """ (`self.StartAt`)) %.2f)))
    (set `self.Ended` true)
    (`GameplayStatics.OpenLevel` "L_MainMenu" true "")))""" % (LENGTH + 0.8))
    gl.comp(H)
    gl.save(H)


def forms(code, start, end):
    """The top-level S-expressions between start and end: [(begin, finish)]."""
    out, depth, begin, i, quoted = [], 0, None, start, False
    while i < end:
        ch = code[i]
        if quoted:
            if ch == '\\':
                i += 1
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch == '(':
            if depth == 0:
                begin = i
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                out.append((begin, i + 1))
        i += 1
    return out


def closing(code, i):
    """Index just after the form that opens at i."""
    return forms(code, i, len(code))[0][1]


def mneme():
    """BP_MnemeDirector.Move as it stands in the editor, changed in place (the director Blueprint is not rewritten, so
    the level's director stays): the credit lines removed, the fade to black a beat after the closing narration with
    the music faded out with it, and L_Finale opened instead of the main menu. Tools/blueprint_logic/mneme_logic.py
    (director) writes the same."""
    N = 'BP_MnemeDirector'
    code = gl.read(N, 'Move')
    if code is None:
        gl.FAILED.append('read Move')
        return
    if '"L_Finale"' in code:
        print('Move already opens L_Finale')
        return
    gl.var(N, 'MusicGone', 'bool')
    sys.path.insert(0, str(ROOT / 'Content/Python'))
    import physis_mneme_lore as lore
    old_finish = round(OLD_GAP + 6.0 * len(lore.CREDITS), 1)        # was: closing end + 4 + 6 a credit + 2
    # The credit lines: every form inside Move that sets CreditSaid and says a line.
    body_start = code.index('(', 1)
    cut = []
    def walk(lo, hi):
        for a, b in forms(code, lo, hi):
            text = code[a:b]
            if '`self.CreditSaid`' in text and 'PhysisSay' in text and text.count('(if ') == 1:
                cut.append((a, b))
            elif text.startswith('(if') or text.startswith('(fn') or text.startswith('(for') or text.startswith('(else'):
                walk(a + 1, b - 1)
    walk(0, len(code))
    if len(cut) != len(lore.CREDITS):
        print('FAILED: found %d credit lines, expected %d' % (len(cut), len(lore.CREDITS)))
        gl.FAILED.append('credit lines')
        return
    for a, b in reversed(cut):
        line_start = code.rfind('\n', 0, a)
        code = code[:line_start] + code[b:]
    numbers = re.findall(r'\b(\d+\.\d+)\b', code)
    fade_at = [n for n in numbers if abs(float(n) - CLOSING_END - old_finish) < .06]
    end_at = [n for n in numbers if abs(float(n) - CLOSING_END - old_finish - 4.5) < .06]
    if len(set(fade_at)) != 1 or len(set(end_at)) != 1:
        print('FAILED: fade times', fade_at, end_at)
        gl.FAILED.append('fade times')
        return
    new_fade = round(CLOSING_END + 4.0, 1)
    new_end = round(new_fade + 4.5, 1)
    code = code.replace(fade_at[0], '%.1f' % new_fade).replace(end_at[0], '%.1f' % new_end)
    # the final fade to black: the camera fade inside the form that waits for the new fade time (the first fade in
    # Move is the white one into the years, which must keep its music)
    i = code.index('`PlayerCameraManager.SetManualCameraFade`', code.index('%.1f)' % new_fade)) - 1
    j = closing(code, i)
    indent = code[code.rfind('\n', 0, i) + 1:i]
    music = ('\n' + indent + '(if (not (`self.MusicGone`))\n' + indent + '  (set `self.MusicGone` true)\n' + indent +
             '  (if (`KismetSystemLibrary.IsValid` (`/Game/Characters/Physis/Blueprints/BP_Physis.MusicComp` _asbp_physis))\n' + indent +
             '    (`AudioComponent.FadeOut` (`/Game/Characters/Physis/Blueprints/BP_Physis.MusicComp` _asbp_physis) 4.0 0.0 "Linear")))')
    if '_asbp_physis' not in code:
        print('FAILED: the pawn is not bound as _asbp_physis in Move')
        gl.FAILED.append('pawn name')
        return
    code = code[:j] + music + code[j:]
    if code.count('"L_MainMenu"') != 1:
        print('FAILED: %d main menu openings' % code.count('"L_MainMenu"'))
        gl.FAILED.append('main menu')
        return
    code = code.replace('"L_MainMenu"', '"L_Finale"')
    (ROOT / 'Saved/Finale/Move_after.dsl').write_text(code)
    if gl.write(N, 'Move', code):
        gl.comp(N)
        gl.save(N)


PARTS = {'hud': hud, 'mneme': mneme}
for part in ARGS or list(PARTS):
    PARTS[part]()
if gl.FAILED:
    print('FAILED:', gl.FAILED)
    sys.exit(1)
