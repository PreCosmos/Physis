#!/usr/bin/env python3
"""steam_input.py : Physis's Steam Input action manifest and one configuration per controller type (author, 2026-12-01:
"create a manifest file for all controllers Steam supports (XBox, Dual Sense, Nintendo and Generic controller)").

Physis reads a controller as an ordinary Xbox pad (Unreal: XInput on Windows, SDL on Linux) and does not call the
ISteamInput API. Steam Input then shows the game an emulated Xbox pad, and a configuration maps each physical control
to an Xbox one. Unreal on Windows reads XInput alone, so PlayStation, Nintendo and generic pads reach the game only
through Steam Input there.

Each configuration starts from Valve's own "Gamepad" template for that controller type, as the Steam client ships it
(controller_base/templates/controller_<type>_gamepad_joystick.vdf), so every group, mode and binding is in the form
Steam writes itself. Then, for Physis:
  - the title "Physis" and a description of the game's controls, in English;
  - an action set "Default" with legacy_set 1, as the client saves a configuration for a game without the API;
  - Steam Deck: its four back grips (unbound in Valve's template) repeat the face buttons as Valve's Xbox Elite
    template does with the paddles: R4 parry or dodge (B), R5 jump (A), L4 interact (X), L5 Divinity Sense (Y), so
    the right thumb can stay on the camera;
  - the controller type named by the manifest key: Elite, DualSense Edge, Switch 2 Pro and a Joy-Con pair have no
    template of their own and start from their family's (Xbox One, DualSense, Switch Pro); the Steam Controller's is
    the client's plain gamepad_joystick.vdf;
  - the new Steam Controller (2026, with its "Puck" dongle), added 2026-12-03 when the author's did nothing in Physis:
    Steam calls it controller_triton (its own chord_triton.vdf and config sets; Valve's manifest page did not list it
    yet). Its controls are the Steam Deck's, source for source (sticks, trackpads, face buttons, d-pad, triggers,
    grips, gyro), and the client ships no template of its own, so it takes the Deck's, grips included.
Valve's templates already split the PlayStation touchpad (left half View: the map; right half Menu: pause) and map the
other controllers' extra buttons; that is kept.

Writes Content/SteamInput/, staged loose into the packaged game (Config/DefaultGame.ini, as Content/Dialogue is), so
both depots carry it at Physis/Content/SteamInput/:
  steam_input_manifest.vdf          "Action Manifest": a configuration for every controller type key of Valve's action
                                    manifest page (partner.steamgames.com/doc/features/steam_controller/action_manifest_file)
  physis_<type>.vdf                 one configuration per controller type

    python3 Tools/steam/steam_input.py            write the files
    python3 Tools/steam/steam_input.py --show ps5 print what a template binds, group by group
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'Content/SteamInput'
TEMPLATES = pathlib.Path.home() / '.steam/steam/controller_base/templates'
MANIFEST = 'steam_input_manifest.vdf'


# ---------------------------------------------------------------- KeyValues (VDF) text: read and write, keeping order
# and repeated keys ("group" appears once per group), as a list of (key, value) where a value is a string or a list.

def parse(text):
    tokens, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c.isspace():
            i += 1
        elif text.startswith('//', i):
            i = text.find('\n', i) if '\n' in text[i:] else n
        elif c in '{}':
            tokens.append(c)
            i += 1
        elif c == '"':
            j, out = i + 1, []
            while text[j] != '"':
                if text[j] == '\\' and j + 1 < n:
                    out.append(text[j:j + 2])
                    j += 2
                    continue
                out.append(text[j])
                j += 1
            tokens.append(('s', ''.join(out)))
            i = j + 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in '{}"':
                j += 1
            tokens.append(('s', text[i:j]))
            i = j

    def block(k):
        items = []
        while k < len(tokens) and tokens[k] != '}':
            key = tokens[k][1]
            if tokens[k + 1] == '{':
                value, k = block(k + 2)
                k += 1
            else:
                value, k = tokens[k + 1][1], k + 2
            items.append((key, value))
        return items, k
    items, _ = block(0)
    return items


def dump(items, depth=0):
    out, tab = [], '\t' * depth
    for key, value in items:
        if isinstance(value, list):
            out.append('%s"%s"\n%s{\n%s%s}' % (tab, key, tab, dump(value, depth + 1), tab))
        else:
            out.append('%s"%s"\t\t"%s"' % (tab, key, value))
    return ''.join(line + '\n' for line in out)


def get(items, key):
    return next((v for k, v in items if k == key), None)


def put(items, key, value, after=None):
    """Sets key (the first of its name) or inserts it after the key `after` (or at the end)."""
    for k, (name, _) in enumerate(items):
        if name == key:
            items[k] = (key, value)
            return
    at = next((k + 1 for k, (name, _) in enumerate(items) if name == after), len(items))
    items.insert(at, (key, value))


def bindings(node):
    """Every "binding" under an input, in order."""
    found = []
    for key, value in node:
        if key == 'binding':
            found.append(value)
        elif isinstance(value, list):
            found += bindings(value)
    return found


def show(kind):
    path = TEMPLATES / ('controller_%s_gamepad_joystick.vdf' % kind)
    if not path.exists():
        path = TEMPLATES / ('%s.vdf' % kind)
    root = get(parse(path.read_text(encoding='utf-8-sig')), 'controller_mappings')
    print(path.name, '| controller_type', get(root, 'controller_type'))
    for key, value in root:
        if key == 'group':
            inputs = get(value, 'inputs') or []
            print('  group %-3s %-14s %s %s' % (get(value, 'id'), get(value, 'mode'), {name: bindings(node) for name, node in inputs},
                                               dict(get(value, 'settings') or [])))
        elif key == 'preset':
            print('  preset', get(value, 'name'), dict(get(value, 'group_source_bindings')))
        elif key == 'settings':
            print('  settings', dict(value))


# ---------------------------------------------------------------- Physis's configurations

# Every controller type key of Valve's action manifest page -> the client's template it starts from, and its file.
TYPES = (
    ('controller_xbox360', 'controller_xbox360_gamepad_joystick.vdf', 'xbox360'),
    ('controller_xboxone', 'controller_xboxone_gamepad_joystick.vdf', 'xboxone'),
    ('controller_xboxelite', 'controller_xboxone_gamepad_joystick.vdf', 'xboxelite'),
    ('controller_ps3', 'controller_ps3_gamepad_joystick.vdf', 'ps3'),
    ('controller_ps4', 'controller_ps4_gamepad_joystick.vdf', 'ps4'),
    ('controller_ps5', 'controller_ps5_gamepad_joystick.vdf', 'ps5'),
    ('controller_ps5_edge', 'controller_ps5_gamepad_joystick.vdf', 'ps5_edge'),
    ('controller_switch_pro', 'controller_switch_pro_gamepad_joystick.vdf', 'switch_pro'),
    ('controller_switch2_pro', 'controller_switch_pro_gamepad_joystick.vdf', 'switch2_pro'),
    ('controller_switch_joycon_left', 'controller_switch_joycon_left_gamepad_joystick.vdf', 'switch_joycon_left'),
    ('controller_switch_joycon_right', 'controller_switch_joycon_right_gamepad_joystick.vdf', 'switch_joycon_right'),
    ('controller_switch_joycon_pair', 'controller_switch_pro_gamepad_joystick.vdf', 'switch_joycon_pair'),
    ('controller_neptune', 'controller_neptune_gamepad_joystick.vdf', 'steamdeck'),
    ('controller_triton', 'controller_neptune_gamepad_joystick.vdf', 'steamcontroller2'),
    ('controller_steamcontroller_gordon', 'gamepad_joystick.vdf', 'steamcontroller'),
    ('controller_mobile_touch', 'controller_mobile_touch_gamepad_joystick.vdf', 'mobile_touch'),
    ('controller_generic', 'controller_generic_gamepad_joystick.vdf', 'generic'),
)
HEAD = ('version', 'revision', 'game', 'title', 'description', 'creator', 'controller_type', 'major_revision',
        'minor_revision', 'Timestamp', 'actions', 'action_layers', 'localization')
# Positions, not labels: the same text serves Xbox, PlayStation and Nintendo pads.
CONTROLS = ('Physis\'s own controls. Left stick: move (click: run on or off); right stick: camera. Bottom face button: jump; right: parry or '
            'dodge; left: interact; top: Divinity Sense. Right bumper: light attack; right trigger: heavy attack. Left '
            'bumper: use the chosen ability; d-pad left and right: choose it; left trigger: scan. D-pad up: switch '
            'weapon; down: reload. Button left of centre: map; right of centre: pause.')
DECK = ' The back grips repeat the face buttons: R4 parry or dodge, R5 jump, L4 interact, L5 Divinity Sense.'
# Steam Deck grips as Valve's Xbox Elite template binds the paddles: upper right B, lower right A, upper left X,
# lower left Y (L4 and R4 are the upper grips).
GRIPS = (('button_back_right_upper', 'B'), ('button_back_right', 'A'), ('button_back_left_upper', 'X'), ('button_back_left', 'Y'))
GRIPPED = ('controller_neptune', 'controller_triton')     # controllers with the four back grips


def press(button):
    return [('activators', [('Full_Press', [('bindings', [('binding', 'xinput_button ' + button)])])])]


def template(name):
    return get(parse((TEMPLATES / name).read_text(encoding='utf-8-sig')), 'controller_mappings')


def configuration(key, name):
    body = [(k, v) for k, v in template(name) if k not in HEAD]
    words = CONTROLS + (DECK if key in GRIPPED else '')
    head = [('version', '3'), ('revision', '1'), ('game', 'Physis'), ('title', '#Title'), ('description', '#Description'),
            ('controller_type', key), ('major_revision', '0'), ('minor_revision', '0'), ('Timestamp', '0'),
            # what the client writes for a game without the Steam Input API: one legacy set, named like the preset
            ('actions', [('Default', [('title', 'Default'), ('legacy_set', '1')])]),
            ('action_layers', []),
            ('localization', [('english', [('title', 'Physis'), ('description', words)])])]
    if key in GRIPPED:
        for k, group in body:
            if k == 'group' and get(group, 'mode') == 'switches':
                for source, button in GRIPS:
                    put(get(group, 'inputs'), source, press(button))
    return [('controller_mappings', head + body)]


def manifest(files):
    return [('Action Manifest', [
        ('configurations', [(key, [('0', [('path', name)])]) for key, name in files]),
        ('actions', [('Default', [('title', '#Set_Default'), ('legacy_set', '1')])]),
        ('localization', [('english', [('Set_Default', 'Physis')])]),
    ])]


def check(files):
    """Reads every file back: the manifest names each type once and each file exists; each configuration has its
    type, unique group ids, presets that name only its groups, and the template's groups, presets and settings
    unchanged (the Steam Deck's grips apart)."""
    problems = []
    root = get(parse((OUT / MANIFEST).read_text(encoding='utf-8')), 'Action Manifest')
    keys = [k for k, _ in get(root, 'configurations')]
    if len(keys) != len(set(keys)) or len(keys) != len(TYPES):
        problems.append('manifest keys %s' % keys)
    for (key, value), (tkey, name, _short) in zip(get(root, 'configurations'), TYPES):
        path = get(get(value, '0'), 'path')
        if not (OUT / path).exists():
            problems.append('%s: no file %s' % (key, path))
            continue
        mine = get(parse((OUT / path).read_text(encoding='utf-8')), 'controller_mappings')
        if get(mine, 'controller_type') != key:
            problems.append('%s: controller_type %s' % (key, get(mine, 'controller_type')))
        ids = [get(v, 'id') for k, v in mine if k == 'group']
        if len(ids) != len(set(ids)):
            problems.append('%s: repeated group ids %s' % (key, ids))
        for k, v in mine:
            if k == 'preset' and not set(dict(get(v, 'group_source_bindings'))) <= set(ids):
                problems.append('%s: preset %s names missing groups' % (key, get(v, 'name')))
        presets = {get(v, 'name') for k, v in mine if k == 'preset'}
        sets = {k for k, _ in get(mine, 'actions')}
        if not presets <= sets:
            problems.append('%s: presets %s without an action set %s' % (key, presets, sets))
        theirs = [(k, v) for k, v in template(name) if k not in HEAD]
        body = [(k, v) for k, v in mine if k not in HEAD]
        if key not in GRIPPED and body != theirs:
            problems.append('%s: differs from its template' % key)
    return problems


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    files = []
    for key, name, short in TYPES:
        path = 'physis_%s.vdf' % short
        (OUT / path).write_text(dump(configuration(key, name)), encoding='utf-8')
        files.append((key, path))
    (OUT / MANIFEST).write_text(dump(manifest(files)), encoding='utf-8')
    problems = check(files)
    print('wrote %d configurations and %s to %s' % (len(files), MANIFEST, OUT.relative_to(ROOT)))
    print('problems: %s' % (problems or 'none'))
    return not problems


if __name__ == '__main__':
    if '--show' in sys.argv:
        show(sys.argv[sys.argv.index('--show') + 1])
    else:
        sys.exit(0 if build() else 1)
