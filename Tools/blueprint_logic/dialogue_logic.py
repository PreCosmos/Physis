"""Spoken conversations in the Blueprints (the C++ side is Source/Physis PhysisDialogueSubsystem). Run from the project
folder with the editor open and not playing:
    python3 Tools/blueprint_logic/dialogue_logic.py [npc] [hud] [--dry]

npc   BP_NPC: RoamBegin (every person's BeginPlay) starts the speech and language engines loading; TalkStart opens the
      spoken conversation with this person (by Key, at the voice volume); TalkEnd closes it.
hud   BP_PhysisHUD: TalkVoicePoll (hold T, or Y on a pad, to speak; the microphone is live only while it is held),
      DrawTalkVoice (what was heard, the person's answer as it comes, a hint for each state), and DrawTalk showing
      them in place of the topics while the player is speaking with the person.

The authored conversation stays as it was and is the path without a microphone. All edits are of live graphs other
scripts own (conclave_logic.py, conclave_hud.py, smooth_logic.py): each is refused unless its text matches exactly
once, and a graph that already holds the edit is left alone.
"""
import sys

import arche_shared as shared
import grove_logic as gl

B = gl.B
LIB = '`PhysisDialogueLibrary.%s`'
NPC = B + 'BP_NPC'
PHYSIS = B + 'BP_Physis'
FLOAT = ':type "Float (double-precision)"'
FONT = '"/Game/UI/F_Physis.F_Physis"'
# The talk key: T on the keyboard, the top face button on a pad (neither is used by the talk panel).
HELD = ('(or (`PlayerController.IsInputKeyDown` _pc (struct :`KeyName` T)) '
        '(`PlayerController.IsInputKeyDown` _pc (struct :`KeyName` Gamepad_FaceButton_Top)))')


def once(code, old, new):
    if code.count(old) != 1:
        raise ValueError('%d matches of %s' % (code.count(old), old[:80]))
    return code.replace(old, new)


def npc():
    def begin(code):
        return once(code, '(set `self.FaceYaw` (`self.HomeYaw`))', '(set `self.FaceYaw` (`self.HomeYaw`))\n  (%s)' % (LIB % 'DialogueWarm'))

    def start(code):
        return once(code, '(set `self.Fresh` true)',
                    '(set `self.Fresh` true)\n  (set `self.Voiced` (%s (`self.Key`) (/ (`%s.VoiceVol` _asbp_physis) 8.0)))' % (LIB % 'DialogueOpen', PHYSIS))

    def end(code):
        return once(code, '(set `self.Talking` false)', '(set `self.Talking` false)\n  (%s)' % (LIB % 'DialogueClose'))

    gl.var('BP_NPC', 'Voiced', 'bool')
    shared.edit('BP_NPC', 'RoamBegin', 'DialogueWarm', begin)
    shared.edit('BP_NPC', 'TalkStart', 'DialogueOpen', start)
    shared.edit('BP_NPC', 'TalkEnd', 'DialogueClose', end)
    gl.comp('BP_NPC')
    gl.save('BP_NPC')


def voice_poll():
    """The talk key this frame. While the voice panel shows, confirm returns to the authored panel once the person has
    finished, up and down do nothing, and leave (4) still ends the talk."""
    state = '(%s)' % (LIB % 'DialogueState')
    return """(fn `TalkVoicePoll`
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (bind _physis (cast `%(physis)s` (`GameplayStatics.GetPlayerPawn` 0)))
  (if (%(open)s)
    (set `self.TalkHeld` (and (> %(state)s 1) %(held)s))
    (if (and (`self.TalkHeld`) (not (`self.TalkVoice`)))
      (set `self.TalkVoice` true)
      (`%(physis)s.PhysisVoiceStop` _physis))
    (%(listen)s (`self.TalkHeld`))
    (if (`self.TalkVoice`)
      (if (and (== (`self.TalkCode`) 1) (== %(state)s 2))
        (set `self.TalkVoice` false))
      (if (< (`self.TalkCode`) 4)
        (set `self.TalkCode` 0)))
    (else
      (set `self.TalkVoice` false)
      (set `self.TalkHeld` false))))""" % dict(physis=PHYSIS, open=LIB % 'DialogueIsOpen', state=state, held=HELD, listen=LIB % 'DialogueListen')


def line(text, x, y, scale, colour):
    return ('(`self.DrawTextPlate` %s %s %s (* (* U %s) 0.35))\n  (`self.DrawText` %s (struct %s) %s %s %s (* (* U %s) 0.35))'
            % (text, x, y, scale, text, colour, x, y, FONT, scale))


def draw_voice():
    """The voice panel inside the talk panel: (X, Y) is the panel's top left and U a 1080th of the screen height."""
    cool = ':`R` 0.55 :`G` 0.8 :`B` 1.0 :`A` 1.0'
    state = '(%s)' % (LIB % 'DialogueState')
    hint = lambda text: line('"%s"' % text, '(+ X (* U 44.0))', '(+ Y (* U 284.0))', '0.95', cool)   # noqa: E731
    return """(fn `DrawTalkVoice`
  (params (X %(f)s) (Y %(f)s) (U %(f)s))
  (if (== %(state)s 3)
    (`self.DrawLines` "Listening..." (+ X (* U 44.0)) (+ Y (* U 98.0)) (* U 1.0) (* U 34.0) 0.55 0.8 1.0)
    (`self.DrawRect` (struct :`R` 0.55 :`G` 0.8 :`B` 1.0 :`A` 0.25) (+ X (* U 250.0)) (+ Y (* U 108.0)) (* U 420.0) (* U 8.0))
    (`self.DrawRect` (struct :`R` 0.55 :`G` 0.8 :`B` 1.0 :`A` 0.95) (+ X (* U 250.0)) (+ Y (* U 108.0)) (* (* U 420.0) (%(level)s)) (* U 8.0))
    (else
      (`self.DrawLines` (`KismetStringLibrary.Concat_StrStr` "Physis:  " (%(wrap)s (%(heard)s) 92 1)) (+ X (* U 44.0)) (+ Y (* U 98.0)) (* U 1.0) (* U 34.0) 0.55 0.8 1.0)
      (if (== %(state)s 4)
        (`self.DrawLines` ". . ." (+ X (* U 44.0)) (+ Y (* U 138.0)) (* U 1.0) (* U 34.0) 1.0 0.95 0.88)
        (else
          (`self.DrawLines` (%(wrap)s (%(reply)s) 96 4) (+ X (* U 44.0)) (+ Y (* U 138.0)) (* U 1.0) (* U 34.0) 1.0 0.95 0.88)))))
  (if (== %(state)s 3)
    %(listening)s
    (elif (== %(state)s 2)
      %(ready)s
      (else
        %(busy)s))))""" % dict(f=FLOAT, state=state, level=LIB % 'DialogueLevel', wrap=LIB % 'DialogueWrap', heard=LIB % 'DialogueHeard',
                               reply=LIB % 'DialogueReply', listening=hint('Let go of T / Y when you have finished speaking'),
                               ready=hint('Hold T / Y: speak      E / A: back      Backspace / B: leave'),
                               busy=hint('Hold T / Y: speak over them      Backspace / B: leave'))


def draw_voice_hint():
    """Beside the speaker's name while the authored panel shows: that this person can be spoken with."""
    warm = ':`R` 1.0 :`G` 0.82 :`B` 0.42 :`A` 0.85'
    state = '(%s)' % (LIB % 'DialogueState')
    return """(fn `DrawTalkVoiceHint`
  (params (X %(f)s) (Y %(f)s) (U %(f)s))
  (if (%(open)s)
    (if (> %(state)s 1)
      %(ready)s
      (elif (== %(state)s 1)
        %(loading)s))))""" % dict(f=FLOAT, open=LIB % 'DialogueIsOpen', state=state,
                                 ready=line('"Hold T / Y: speak to them"', '(+ X (* U 800.0))', '(+ Y (* U 30.0))', '0.95', warm),
                                 loading=line('"(their voice is waking)"', '(+ X (* U 800.0))', '(+ Y (* U 30.0))', '0.95', warm))


def hud():
    for name in ('TalkVoice', 'TalkHeld'):
        gl.var('BP_PhysisHUD', name, 'bool')
    for name in ('TalkVoicePoll', 'DrawTalkVoice', 'DrawTalkVoiceHint'):
        gl.shell('BP_PhysisHUD', name)
    gl.write('BP_PhysisHUD', 'TalkVoicePoll', voice_poll())
    gl.write('BP_PhysisHUD', 'DrawTalkVoice', draw_voice())
    gl.write('BP_PhysisHUD', 'DrawTalkVoiceHint', draw_voice_hint())

    def talk(code):
        # The topics or the page, or in their place the voice panel.
        mode = '(if (== (`%s.Mode` _asbp_npc) 1)' % NPC
        if code.count(mode) != 1:
            raise ValueError('%d matches of the Mode test' % code.count(mode))
        start = code.index(mode)
        end = shared.form(code, start)
        panel = '_returnvalue_2 _returnvalue_3 _returnvalue'
        code = (code[:start] + '(if (`self.TalkVoice`)\n(`self.DrawTalkVoice` %s)\n(else\n(`self.DrawTalkVoiceHint` %s)\n%s))' % (panel, panel, code[start:end])
                + code[end:])
        return once(code, '(`self.TalkPoll`)', '(`self.TalkPoll`)\n(`self.TalkVoicePoll`)')

    shared.edit('BP_PhysisHUD', 'DrawTalk', 'DrawTalkVoice', talk)
    gl.comp('BP_PhysisHUD')
    gl.save('BP_PhysisHUD')


def main():
    parts = gl.ARGS or ['npc', 'hud']
    for part in parts:
        {'npc': npc, 'hud': hud}[part]()
    if gl.FAILED:
        sys.exit('FAILED: ' + '; '.join(gl.FAILED))


if __name__ == '__main__':
    main()
