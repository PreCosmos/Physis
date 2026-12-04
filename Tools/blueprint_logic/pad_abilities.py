"""Abilities on a pad (the author, 2026-11-20): "Make L1 the button that applies the currently selected ability which
can be changed with left and right on the D-Pad." The keyboard keeps every key it had (V, Z, X, G, B, T, C, H).
Run from the project folder with the editor open:
    python3 Tools/blueprint_logic/pad_abilities.py [input] [physis] [hud] [prompts] [--dry]

input     IMC_Default: IA_AbilityUse on LB, IA_AbilityPrev on D-pad left, IA_AbilityNext on D-pad right; the abilities'
          own pad bindings removed (LB Light Step, D-pad left Mend and its Sit With hold, D-pad right Settle, L3 Link,
          R3 Reweave, the D-pad down hold Trace Reading, the D-pad up hold Dissonance). The D-pad up and down taps keep
          switching weapon and reloading; keyboard mappings are not touched.
physis    BP_Physis: AbilityPick (the selected slot), PhysisAbilityCheck (keeps the pick on a learned ability and
          selects one as soon as it is learned), PhysisAbilityStep (D-pad left and right: the previous or next learned
          ability), PhysisAbilityUse (LB: calls the selected ability's own function, which checks it is learned and
          ready, as its key does), and the three input events
hud       BP_PhysisHUD: DrawAbility, a strip above the weapon panel with LB, the selected ability, its key and the
          D-pad glyphs; it brightens for a moment when the selection changes. DrawCombat calls it
prompts   the ability prompts in the lore and scenario sources and in every placed level's tutorial strips and
          "learned" lines: "<key> / |LB|" instead of the old pad inputs; Settle's learned line also tells how to choose

ABILITIES is the cycle, in the order she learns them. A later ability joins it by adding its row here (token, the
BP_Physis function its key calls, its name, its key) and rerunning `physis hud` (they rewrite their graphs whole).
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools'))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
ARGS = [a for a in sys.argv[1:] if a != "--dry" and not a.startswith("only=")]
_argv, sys.argv = sys.argv, [a for a in sys.argv if a == '--dry' or a == sys.argv[0]]
import grove_logic as gl  # noqa: E402
sys.argv = _argv

var, shell, write, patch, comp, defaults = gl.var, gl.shell, gl.write, gl.patch, gl.comp, gl.defaults
P, H = 'BP_Physis', 'BP_PhysisHUD'
ACTIONS = '/Game/Input/Actions'

# (token, BP_Physis function, name, keyboard key), in the order she learns them (Settle before Mend in the Center).
ABILITIES = (
    (',settle,', 'PhysisSettle', 'Settle', 'V'),
    (',mend,', 'PhysisMend', 'Mend', 'Z'),
    (',lightstep,', 'PhysisLightStep', 'Light Step', 'X'),
    (',resonance,', 'PhysisLink', 'Resonance Link', 'G'),
    (',reweave,', 'PhysisReweave', 'Reweave', 'B'),
    (',trace,', 'PhysisTraceRead', 'Trace Reading', 'T'),
    (',dissonance,', 'PhysisDissonance', 'Dissonance', 'C'),
    (',sitwith,', 'PhysisSitWith', 'Sit With', 'H'),
    (',theweight,', 'PhysisWeight', 'The Weight', 'J'),      # level 15: held, not pressed (BP_Weight reads the key); taken away again at ,stay,
)
TOKENS = '|'.join(row[0] for row in ABILITIES)
NAMES = '|'.join(row[2] for row in ABILITIES)
KEYS = '|'.join(row[3] for row in ABILITIES)

# The pad bindings the abilities had before (action, key), removed by `input`.
OLD_PAD = (('IA_LightStep', 'Gamepad_LeftShoulder'), ('IA_Mend', 'Gamepad_DPad_Left'), ('IA_SitWith', 'Gamepad_DPad_Left'),
           ('IA_Settle', 'Gamepad_DPad_Right'), ('IA_Link', 'Gamepad_LeftThumbstick'), ('IA_Reweave', 'Gamepad_RightThumbstick'),
           ('IA_TraceRead', 'Gamepad_DPad_Down'), ('IA_Dissonance', 'Gamepad_DPad_Up'))
NEW_PAD = (('IA_AbilityUse', 'Gamepad_LeftShoulder'), ('IA_AbilityPrev', 'Gamepad_DPad_Left'), ('IA_AbilityNext', 'Gamepad_DPad_Right'))


def pad_input():
    code = r'''
import json
import unreal
library = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
imc = unreal.load_asset('/Game/Input/IMC_Default')
OLD, NEW, ACTIONS = %r, %r, %r
report = {'made': [], 'removed': [], 'added': []}
actions = {}
for name, _ in NEW:
    path = ACTIONS + '/' + name
    if library.does_asset_exist(path):
        actions[name] = unreal.load_asset(path)
    else:
        actions[name] = tools.create_asset(name, ACTIONS, unreal.InputAction, unreal.InputAction_Factory())
        library.save_loaded_asset(actions[name], False)
        report['made'].append(name)
data = imc.get_editor_property('default_key_mappings')
kept = []
for m in data.get_editor_property('mappings'):
    pair = (m.action.get_name() if m.action else None, str(m.key.get_editor_property('key_name')))
    if pair in [tuple(o) for o in OLD]:
        report['removed'].append(pair)
        continue
    kept.append(m)
data.set_editor_property('mappings', kept)
imc.set_editor_property('default_key_mappings', data)
have = {(m.action.get_name() if m.action else None, str(m.key.get_editor_property('key_name'))) for m in kept}
for name, key in NEW:
    if (name, key) in have:
        continue
    bound = unreal.Key()
    bound.set_editor_property('key_name', key)
    imc.map_key(actions[name], bound)
    report['added'].append((name, key))
library.save_loaded_asset(imc, False)
after = imc.get_editor_property('default_key_mappings').get_editor_property('mappings')
report['pad'] = sorted('%%s %%s' %% (str(m.key.get_editor_property('key_name')), m.action.get_name()) for m in after
                       if str(m.key.get_editor_property('key_name')).startswith('Gamepad'))
open('/mnt/Games/Unreal Projects/Physis/Saved/PadAbilities/input.json', 'w').write(json.dumps(report, indent=1))
''' % (OLD_PAD, NEW_PAD, ACTIONS)
    if gl.DRY:
        print(code)
        return
    ok, _ = gl.python(code)
    print('input', 'ok' if ok else 'FAILED', flush=True)
    if not ok:
        gl.FAILED.append('input')
    else:
        print(open(ROOT / 'Saved/PadAbilities/input.json').read())


def chain(index=0):
    """PhysisAbilityUse's branches: (if pick==0 call0 (elif pick==1 call1 ...))."""
    head = '(if' if index == 0 else '(elif'
    rest = ('\n' + chain(index + 1)) if index + 1 < len(ABILITIES) else ''
    return '%s (== (`self.AbilityPick`) %d)\n  (`self.%s`)%s)' % (head, index, ABILITIES[index][1], rest)


def physis():
    for name, kind in (('AbilityPick', 'int'), ('AbilityKnown', 'int'), ('AbilityCount', 'int'), ('AbilityNewest', 'int'),
                       ('AbilityNewestAt', 'int'), ('AbilityTry', 'int'), ('AbilityChangedAt', 'float')):
        var(P, name, kind)
    for name in ('PhysisAbilityCheck', 'PhysisAbilityStep', 'PhysisAbilityUse'):
        shell(P, name)
    # The pick follows what she learns: whenever she holds more abilities than at the last check (a new one, or the
    # first check after a level loads), the one she learned last is picked (its token stands last in Flags).
    write(P, 'PhysisAbilityCheck', """(fn `PhysisAbilityCheck`
  (set `self.AbilityCount` 0)
  (set `self.AbilityNewest` -1)
  (set `self.AbilityNewestAt` -1)
  (for (_token _index) (`KismetStringLibrary.ParseIntoArray` "%s" "|" false)
    (if (`KismetStringLibrary.Contains` (`self.Flags`) _token)
      (set `self.AbilityCount` (+ (`self.AbilityCount`) 1))
      (if (> (`KismetStringLibrary.FindSubstring` (`self.Flags`) _token) (`self.AbilityNewestAt`))
        (set `self.AbilityNewestAt` (`KismetStringLibrary.FindSubstring` (`self.Flags`) _token))
        (set `self.AbilityNewest` _index))))
  (if (and (> (`self.AbilityCount`) (`self.AbilityKnown`)) (>= (`self.AbilityNewest`) 0))
    (set `self.AbilityPick` (`self.AbilityNewest`))
    (set `self.AbilityChangedAt` (`KismetSystemLibrary.GetGameTimeInSeconds`)))
  (set `self.AbilityKnown` (`self.AbilityCount`)))""" % TOKENS, 'BP_Physis PhysisAbilityCheck')
    # Dir is -1 or 1: the next learned ability that way round the cycle; nothing changes when she knows none other.
    write(P, 'PhysisAbilityStep', """(fn `PhysisAbilityStep`
  (params (Dir :type Integer))
  (`self.PhysisAbilityCheck`)
  (if (and (not (`self.Cinematic`)) (> (`self.AbilityCount`) 0))
    (set `self.AbilityTry` (`self.AbilityPick`))
    (for _step (range %d)
      (set `self.AbilityTry` (mod (+ (+ (`self.AbilityTry`) Dir) %d) %d))
      (if (`KismetStringLibrary.Contains` (`self.Flags`) (`|GetArrayItem` (`KismetStringLibrary.ParseIntoArray` "%s" "|" false) (`self.AbilityTry`)))
        (break)))
    (if (!= (`self.AbilityTry`) (`self.AbilityPick`))
      (set `self.AbilityPick` (`self.AbilityTry`))
      (set `self.AbilityChangedAt` (`KismetSystemLibrary.GetGameTimeInSeconds`))
      (`GameplayStatics.PlaySound2D` "/Game/Conclave/Audio/S_TalkOpen.S_TalkOpen" 0.45 1.6))))""" % (
        len(ABILITIES), len(ABILITIES), len(ABILITIES), TOKENS), 'BP_Physis PhysisAbilityStep')
    write(P, 'PhysisAbilityUse', """(fn `PhysisAbilityUse`
  (`self.PhysisAbilityCheck`)
  %s)""" % chain().replace('\n', '\n  '), 'BP_Physis PhysisAbilityUse')
    for action, body in (('IA_AbilityUse', '(`self.PhysisAbilityUse`)'), ('IA_AbilityPrev', '(`self.PhysisAbilityStep` -1)'),
                         ('IA_AbilityNext', '(`self.PhysisAbilityStep` 1)')):
        write(P, 'EventGraph', """(event `EnhancedInput|%s/%s`
  (:`Started`
    %s))""" % (ACTIONS, action, body), 'input ' + action)
    comp(P)
    gl.save(P)


def hud():
    shell(H, 'DrawAbility')
    # Above the weapon panel (DrawCombat: x SizeX - 350, y SizeY - 200, 320 x 160 at 1080p): LB, the selected
    # ability's name and its key, then the D-pad's left and right. Drawn once she has learned an ability.
    write(H, 'DrawAbility', """(fn `DrawAbility`
  (params (SizeX :type "Float (double-precision)") (SizeY :type "Float (double-precision)"))
  (bind _u (/ SizeY 1080.0))
  (bind _x (- SizeX (* _u 350.0)))
  (bind _y (- SizeY (* _u 262.0)))
  (bind _asbp_physis (cast `@P` (`self.GetOwningPawn`)))
  (`@P.PhysisAbilityCheck` _asbp_physis)
  (if (> (`@P.AbilityCount` _asbp_physis) 0)
    (bind _fresh (< (- (`KismetSystemLibrary.GetGameTimeInSeconds`) (`@P.AbilityChangedAt` _asbp_physis)) 0.6))
    (bind _name (`|GetArrayItem` (`KismetStringLibrary.ParseIntoArray` "%s" "|" false) (`@P.AbilityPick` _asbp_physis)))
    (bind _key (`|GetArrayItem` (`KismetStringLibrary.ParseIntoArray` "%s" "|" false) (`@P.AbilityPick` _asbp_physis)))
    (`self.DrawRect` (struct :`R` 0.02 :`G` 0.03 :`B` 0.05 :`A` 0.55) _x _y (* _u 320.0) (* _u 54.0))
    (if _fresh
      (`self.DrawRect` (struct :`R` 1.0 :`G` 0.82 :`B` 0.42 :`A` 0.22) _x _y (* _u 320.0) (* _u 54.0)))
    (`self.DrawRect` (struct :`R` 1.0 :`G` 0.82 :`B` 0.42 :`A` 1.0) _x (+ _y (* _u 52.0)) (* _u 320.0) (* _u 2.0))
    (`self.DrawPadGlyph` "LB" (+ _x (* _u 8.0)) (+ _y (* _u 5.0)) (* _u 44.0))
    (`self.DrawTextPlate` _name (+ _x (* _u 62.0)) (+ _y (* _u 9.0)) (* (* _u 1.15) 0.35))
    (`self.DrawText` _name (struct :`R` 1.0 :`G` 0.82 :`B` 0.42 :`A` 1.0) (+ _x (* _u 62.0)) (+ _y (* _u 9.0)) "/Game/UI/F_Physis.F_Physis" (* (* _u 1.15) 0.35))
    (`self.DrawText` _key (struct :`R` 1.0 :`G` 0.92 :`B` 0.78 :`A` 0.6) (+ _x (+ (* _u 70.0) (`self.GetTextSize` _name "/Game/UI/F_Physis.F_Physis" (* (* _u 1.15) 0.35)))) (+ _y (* _u 15.0)) "/Game/UI/F_Physis.F_Physis" (* (* _u 0.8) 0.35))
    (if (> (`@P.AbilityCount` _asbp_physis) 1)
      (`self.DrawPadGlyph` "DL" (+ _x (* _u 248.0)) (+ _y (* _u 11.0)) (* _u 32.0))
      (`self.DrawPadGlyph` "DR" (+ _x (* _u 282.0)) (+ _y (* _u 11.0)) (* _u 32.0)))))""" % (NAMES, KEYS),
          'BP_PhysisHUD DrawAbility')
    weapon = '(`self.DrawTexture` "/Game/UI/T_UI_Weapon.T_UI_Weapon" _returnvalue_2 _returnvalue_3 (* _returnvalue 320.0) (* _returnvalue 160.0) 0.0 0.0 1.0 1.0)'
    patch(H, 'DrawCombat', [(weapon, weapon + '\n  (`self.DrawAbility` SizeX SizeY)')], 'DrawAbility', 'BP_PhysisHUD DrawCombat')
    comp(H)
    gl.save(H)


# ---------------------------------------------------------------- prompts

# Exact substrings: each ability's old pad input in a prompt becomes LB (the selected ability). Settle is the first
# ability she learns, so its learned line also says how a pad chooses one.
SWAPS = (
    ('Settle learned: V / |DR|.', 'Settle learned: V / |LB| (on a pad, |DL| |DR| choose the ability).'),
    ('V / |DR|', 'V / |LB|'),
    ('Z / |DL|', 'Z / |LB|'),
    ('G / |L3|', 'G / |LB|'),
    ('B / |R3|', 'B / |LB|'),
    ('B / |RightStick|', 'B / |LB|'),
    ('T / hold |DPadDown|', 'T / |LB|'),
    ('C / hold |DPadUp|', 'C / |LB|'),
    ('H / hold |DPadLeft|', 'H / |LB|'),
)
# A scenario's line wrap can fall between the key and its glyph ("Resonance Link: G /~|L3|" in L_Threshold).
SWAPS = SWAPS + tuple((old.replace(' / ', ' /~', 1), new.replace(' / ', ' /~', 1)) for old, new in SWAPS if ' / ' in old)
SOURCES = sorted(str(p.relative_to(ROOT)) for p in (ROOT / 'Content/Python').glob('physis_*.py'))
LEVELS = {'/Game/Levels/L_CenterOfTheUniverse': None, '/Game/Levels/L_Conclave': 'Conclave Director',
          '/Game/Levels/L_Grove': 'Grove Director', '/Game/Levels/L_Arche': 'Arche Director',
          '/Game/Levels/L_Halcyon': 'Halcyon Director', '/Game/Levels/L_Hesper': 'Hesper Director',
          '/Game/Levels/L_Morrow': 'Morrow Director', '/Game/Levels/L_Asteria': 'Asteria Director',
          '/Game/Levels/L_Threshold': 'Threshold Director'}
FIELDS = ('Message', 'Done', 'Denied', 'Note', 'Text', 'Pages')


def swap(text):
    for old, new in SWAPS:
        text = text.replace(old, new)
    return text


def prompts():
    changed = []
    for name in SOURCES:
        path = ROOT / name
        text = path.read_text()
        new = swap(text)
        if new != text:
            changed.append(name)
            if not gl.DRY:
                path.write_text(new)
    print('sources', 'would change' if gl.DRY else 'changed', changed, flush=True)
    only = [a.split('=', 1)[1] for a in sys.argv if a.startswith('only=')]
    for level, director in LEVELS.items():
        if only and level.rsplit('/', 1)[1] not in only:
            continue
        code = r'''
import json
import unreal
LEVEL, DIRECTOR, FIELDS, SWAPS = %r, %r, %r, %r
OUT = '/mnt/Games/Unreal Projects/Physis/Saved/PadAbilities/prompts_%s.json'
report = {'level': LEVEL, 'changed': [], 'error': None}
try:
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError('unsaved maps %%s' %% dirty)
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if unreal.EditorLevelLibrary.get_editor_world().get_path_name().split('.')[0] != LEVEL and not levels.load_level(LEVEL):
        raise RuntimeError('could not open ' + LEVEL)
    everyone = actors.get_all_level_actors()
    directors = sorted(a.get_actor_label() for a in everyone if 'Director' in a.get_actor_label())
    if DIRECTOR and DIRECTOR not in directors:
        raise RuntimeError('%%s lacks %%s (has %%s): not touched' %% (LEVEL, DIRECTOR, directors))
    for actor in everyone:
        for field in FIELDS:
            try:
                value = actor.get_editor_property(field)
            except Exception:
                continue
            if not isinstance(value, str) or '|' not in value:
                continue
            new = value
            for old, rep in SWAPS:
                new = new.replace(old, rep)
            if new != value:
                actor.set_editor_property(field, new)
                report['changed'].append([actor.get_actor_label(), field])
    if len(actors.get_all_level_actors()) != len(everyone):
        raise RuntimeError('the actor count changed')
    if report['changed']:
        if not unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False):
            raise RuntimeError('save refused')
    report['directors'] = directors
except Exception as problem:
    report['error'] = repr(problem)
open(OUT, 'w').write(json.dumps(report, indent=1))
''' % (level, director, FIELDS, SWAPS, level.rsplit('/', 1)[1])
        if gl.DRY:
            print('--- prompts in', level)
            continue
        ok, _ = gl.python(code)
        out = ROOT / ('Saved/PadAbilities/prompts_%s.json' % level.rsplit('/', 1)[1])
        report = json.loads(out.read_text()) if out.exists() else {'error': 'no report'}
        print(level, 'FAILED %s' % report['error'] if (not ok or report.get('error')) else 'ok: %d texts' % len(report['changed']), flush=True)
        if not ok or report.get('error'):
            gl.FAILED.append('prompts ' + level)


PARTS = {'input': pad_input, 'physis': physis, 'hud': hud, 'prompts': prompts}

if __name__ == '__main__':
    for part in ARGS or ['input', 'physis', 'hud', 'prompts']:
        PARTS[part]()
    print('FAILED', gl.FAILED) if gl.FAILED else print('done')
