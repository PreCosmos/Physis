#!/usr/bin/env python3
"""achievements.py : the Steamworks side of the game's achievements. The table is Content/Python/physis_achievements.py
(the game unlocks from the same rows: Tools/blueprint_logic/achievements.py). Writes Marketing/Steam/Achievements/:

  upload/            everything the Bulk Import/Export tab of Steamworks' achievement editor takes, in one drop (the
                     format of Valve's achievement guide, partner.steamgames.com/doc/features/achievements/ach_guide,
                     read 2026-11-29):
      4673680-achievements-definitions.csv    api_name, setid, permission (Client), spoiler (true or false: Steam's
                                              "Hidden" is now "Spoiler"), archived, progress_stat_name/_min/_max
      4673680-achievements-localization.csv   api_name, field (name or description), english
      <API>_ACHIEVED.png, <API>_UNACHIEVED.png   256 x 256; Steamworks assigns each by its file name
  achievements.md    the list as a table, the steps in Steamworks, and how each one unlocks in the game
  preview.png        every icon, achieved beside unachieved, to look over

Pictures: the final sweep's survey shots (Saved/Sweep/shots/<level>/*_000.png, *_180.png; the station also the store
screenshots), cut square from the part of the frame the HUD leaves clear, the best-scoring cut that no other icon uses,
unless PICK names one. The story's achievements are a framed picture of their level; the others carry a medallion in the
gold of the ability icons (Art/UI/Abilities) over a darkened picture. A locked icon is its achieved icon in grey.

    python3 Tools/steam/achievements.py
"""
import csv
import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ImageStat

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_achievements as data  # noqa: E402

OUT = ROOT / 'Marketing/Steam/Achievements'
UPLOAD = OUT / 'upload'
APP = 4673680
SIZE = 256
SHOTS = ROOT / 'Saved/Sweep/shots'
ABILITY = ROOT / 'Art/UI/Abilities'

# A medallion for the achievements that are not one level's story: an ability icon, the logo mark, or a glyph drawn here
# in the same gold (speech, cross, seven).
GLYPH = {
    'ACH_PHYSIS_SWIFT': 'DivinityShot',       # light and a line: swift as light
    'ACH_PHYSIS_PARRY': 'PerfectParry',
    'ACH_PHYSIS_GUARD': 'Dodge',              # a ring with its opening: a guard opened
    'ACH_PHYSIS_REQUEST': 'draw:speech',
    'ACH_PHYSIS_REQUESTS': 'draw:speeches',
    'ACH_PHYSIS_COMPOSURE': 'draw:cross',     # the HUD's health cross
    'ACH_PHYSIS_CREATURES': 'draw:seven',
    'ACH_PHYSIS_LOG100': 'ScanVisor',         # Divinity Sense was the Scan Visor
    'ACH_PHYSIS_LOG300': 'logo',
}
TRAILER = ROOT / 'Saved/Trailer/v2/frames'


def trailer(level, shot):
    """The middle frame of one of the trailer's rendered shots (Tools/trailer: 1920 x 1080, no HUD)."""
    frames = sorted((TRAILER / ('SEQ_T2_' + level)).glob(shot + '.*.jpeg'))
    return str(frames[len(frames) // 2].relative_to(ROOT)) if frames else None


# The picture of each, named outright: API name -> (path under the project, x, y, side) on the image as it is. The
# trailer's shots first (composed, and several show the very thing: the Lens, the Concord, the table, the valley).
PICK = {api: (trailer(level, shot), x, y, side) for api, level, shot, x, y, side in (
    ('ACH_PHYSIS_SWIFT', 'Station', 'hs_walk', 420, 0, 1080),
    ('ACH_PHYSIS_CENTER', 'Center', 'c5_temple', 520, 30, 900),            # the temple at the Center
    ('ACH_PHYSIS_CONCLAVE', 'Conclave', 'hc_well', 420, 0, 1080),          # the street to the Spine
    ('ACH_PHYSIS_GROVE', 'Grove', 'g1_valley', 300, 0, 1080),
    ('ACH_PHYSIS_ARCHE', 'Arche', 'r6_lens', 460, 0, 1000),                # the Sundering Lens
    ('ACH_PHYSIS_HALCYON', 'Halcyon', 'h2_light', 650, 100, 900),          # the lighthouse over the harbour
    ('ACH_PHYSIS_HESPER', 'Hesper', 'e2_concord', 250, 80, 1000),          # the Concord
    ('ACH_PHYSIS_MORROW', 'Morrow', 'm1_valley', 520, 0, 1080),            # the valley at dawn
    ('ACH_PHYSIS_ASTERIA', 'Asteria', 't2_orrery', 40, 0, 1000),           # the Orrery at night
    ('ACH_PHYSIS_THRESHOLD', 'Threshold', 'tt_wide', 430, 0, 1080),        # the table under the dish
    ('ACH_PHYSIS_ARDENT', 'Ardent', 'd1_field', 0, 0, 1080),               # the Burning Plain
    ('ACH_PHYSIS_AITHRA', 'Aithra', 'hi_rain', 560, 0, 1080),              # the storm
    ('ACH_PHYSIS_FALLOW', 'Fallow', 'f1_air', 80, 0, 1060),                # the city, overgrown (left of the beams)
    ('ACH_PHYSIS_ESCHATIA', 'Eschatia', 'hz_rings', 420, 0, 1080),         # the ringed sky
    ('ACH_PHYSIS_WEIGHT', 'Mneme', 'hq_heart', 420, 0, 1080),
    ('ACH_PHYSIS_MEMORIAL', 'Mneme', 'q4_spires', 420, 0, 1080),
    ('ACH_PHYSIS_CREATION', 'Awakening', 'a3_above', 610, 113, 700),       # her, in the light she woke to
    ('ACH_PHYSIS_PARRY', 'Station', 'hs_boss', 420, 0, 1080),
    ('ACH_PHYSIS_GUARD', 'Halcyon', 'h1_harbour', 420, 0, 1080),
    ('ACH_PHYSIS_REQUEST', 'Conclave', 'n3_patience', 420, 0, 1080),
    ('ACH_PHYSIS_REQUESTS', 'Hesper', 'e1_market', 420, 0, 1080),
    ('ACH_PHYSIS_COMPOSURE', 'Center', 'c1_rays', 420, 0, 1080),
    ('ACH_PHYSIS_CREATURES', 'Creatures', 'mn_lion', 420, 0, 1080),        # the Pyre Lion
    ('ACH_PHYSIS_LOG100', 'Grove', 'g3_thorn', 420, 0, 1080),
    ('ACH_PHYSIS_LOG300', 'Center', 'c2_ring', 420, 0, 1080),
) if trailer(level, shot)}
PICK['ACH_PHYSIS_STATION'] = ('Marketing/Steam/Screenshots/07_space_battle.png', 900, 40, 1000)    # the fleets at Meridian


def shots(level):
    files = sorted((SHOTS / level).glob('*_000.png')) + sorted((SHOTS / level).glob('*_180.png'))
    if level == 'L_BattleStation':
        files += sorted((ROOT / 'Marketing/Steam/Screenshots').glob('*.png'))
    return files


def cuts(size):
    """Squares of the scenery beside and above her: the survey stood her at a Still Point in the middle of the frame,
    ringed by its white pillars, with the HUD on the left and at the bottom right. So right of her (x >= 57 %) and above
    the pillars (y <= 62 %)."""
    w, h = size
    left, bottom = int(.57 * w), int(.62 * h)
    out = []
    for frac in (.48, .55, .62):
        side = int(frac * h)
        if side > bottom or left + side > w:
            continue
        for x in range(left, w - side + 1, max(1, (w - side - left) // 3 or 1)):
            for y in range(0, bottom - side + 1, max(1, (bottom - side) // 2 or 1)):
                out.append((x, y, side))
    return out


def score(im):
    """Colour, contrast and detail, less for a frame that is mostly sky, black or glare."""
    small = im.convert('RGB').resize((64, 64), Image.BILINEAR)
    px = list(small.getdata())
    rg = [abs(r - g) for r, g, b in px]
    yb = [abs((r + g) / 2 - b) for r, g, b in px]
    mean = lambda v: sum(v) / len(v)
    std = lambda v: math.sqrt(max(0.0, mean([x * x for x in v]) - mean(v) ** 2))
    colour = math.hypot(std(rg), std(yb)) + .3 * math.hypot(mean(rg), mean(yb))
    grey = ImageOps.grayscale(small)
    light = ImageStat.Stat(grey)
    edges = ImageStat.Stat(grey.filter(ImageFilter.FIND_EDGES)).mean[0]
    flat = sum(1 for v in grey.getdata() if v < 18 or v > 238) / 4096.0
    lum = light.mean[0]
    return colour + 1.2 * light.stddev[0] + 1.5 * edges - 120 * flat - (40 - lum if lum < 40 else 0) - (lum - 200 if lum > 200 else 0)


def picture(api, level, used):
    if api in PICK:
        path, x, y, side = PICK[api]
        return Image.open(ROOT / path).convert('RGB').crop((x, y, x + side, y + side)), path
    best = None
    for path in shots(level):
        if path.name in used:
            continue
        im = Image.open(path).convert('RGB')
        for x, y, side in cuts(im.size):
            s = score(im.crop((x, y, x + side, y + side)))
            if not best or s > best[0]:
                best = (s, path, (x, y, side))
    if not best:
        raise SystemExit('no picture left for %s in %s' % (api, level))
    _, path, (x, y, side) = best
    used.add(path.name)
    return Image.open(path).convert('RGB').crop((x, y, x + side, y + side)), str(path.relative_to(ROOT))


def gold_of(icon):
    """The gold of the ability icons: the median of their bright, opaque pixels."""
    px = sorted((r, g, b) for r, g, b, a in icon.getdata() if a > 240 and r > 150 and r > b + 60)
    return px[len(px) // 2] if px else (232, 178, 72)


def blank(icon):
    """An ability icon's disc and rings without its glyph: everything inside the inner ring painted the disc's colour."""
    disc = icon.getpixel((128, 128))            # the Dodge glyph is an open ring: its centre is bare disc
    profile = []
    for r in range(60, 128):
        hits = 0
        for k in range(72):
            a = 2 * math.pi * k / 72
            p = icon.getpixel((int(128 + r * math.cos(a)), int(128 + r * math.sin(a))))
            hits += p[3] > 200 and p[0] > 150 and p[0] > p[2] + 60
        profile.append((r, hits))
    rings = [r for r, hits in profile if hits > 60]
    inner = min(rings) if rings else 100
    out = icon.copy()
    d = ImageDraw.Draw(out)
    clear = inner - 3
    d.ellipse((128 - clear, 128 - clear, 128 + clear, 128 + clear), fill=disc[:3] + (255,))
    return out, disc[:3], inner


def drawn(kind, base, gold):
    """A glyph in the ability icons' manner, drawn four times larger and brought down for smooth edges."""
    icon, disc, inner = base
    big = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    g = gold + (255,)
    c = 512
    if kind == 'speech':
        d.rounded_rectangle((c - 250, c - 190, c + 250, c + 130), 90, fill=g)
        d.polygon([(c - 120, c + 110), (c - 180, c + 250), (c - 10, c + 120)], fill=g)
        for dx in (-130, 0, 130):
            d.ellipse((c + dx - 38, c - 68, c + dx + 38, c + 8), fill=disc + (255,))
    elif kind == 'speeches':
        d.rounded_rectangle((c - 40, c - 250, c + 290, c - 10), 70, outline=g, width=34)
        d.polygon([(c + 170, c - 30), (c + 230, c + 80), (c + 90, c - 20)], fill=g)
        d.rounded_rectangle((c - 300, c - 120, c + 90, c + 150), 80, fill=g)
        d.polygon([(c - 200, c + 130), (c - 250, c + 260), (c - 90, c + 140)], fill=g)
        for dx in (-195, -105, -15):
            d.ellipse((dx + c - 30, c - 20, dx + c + 30, c + 40), fill=disc + (255,))
    elif kind == 'cross':
        arm, half = 280, 88
        d.rounded_rectangle((c - half, c - arm, c + half, c + arm), 30, fill=g)
        d.rounded_rectangle((c - arm, c - half, c + arm, c + half), 30, fill=g)
    elif kind == 'seven':
        for k in range(7):
            a = -math.pi / 2 + 2 * math.pi * k / 7
            x, y = c + 230 * math.cos(a), c + 230 * math.sin(a)
            d.ellipse((x - 64, y - 64, x + 64, y + 64), fill=g)
        d.ellipse((c - 70, c - 70, c + 70, c + 70), outline=g, width=30)
    glyph = big.resize((256, 256), Image.LANCZOS)
    out = icon.copy()
    out.alpha_composite(glyph)
    return out


def medallion(api):
    kind = GLYPH[api]
    plain = Image.open(ABILITY / 'T_Ability_Dodge.png').convert('RGBA')
    gold = gold_of(plain)
    if kind == 'logo':
        logo = Image.open(ROOT / 'Art/UI/T_UI_LogoMark.png').convert('RGBA').resize((256, 256), Image.LANCZOS)
        icon, disc, inner = blank(plain)
        d = ImageDraw.Draw(icon)
        d.ellipse((128 - inner + 1, 128 - inner + 1, 128 + inner - 1, 128 + inner - 1), fill=disc + (255,))
        logo = logo.resize((2 * inner - 14, 2 * inner - 14), Image.LANCZOS)
        icon.alpha_composite(logo, (128 - logo.width // 2, 128 - logo.height // 2))
        return icon
    if kind.startswith('draw:'):
        return drawn(kind[5:], blank(plain), gold)
    return Image.open(ABILITY / ('T_Ability_%s.png' % kind)).convert('RGBA')


def vignette(im, strength):
    mask = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(mask)
    w, h = im.size
    for k in range(40):
        t = k / 40.0
        d.ellipse((-w * .25 + t * w * .2, -h * .25 + t * h * .2, w * 1.25 - t * w * .2, h * 1.25 - t * h * .2), fill=int(255 * t))
    mask = mask.filter(ImageFilter.GaussianBlur(w / 10))
    dark = ImageEnhance.Brightness(im).enhance(1 - strength)
    return Image.composite(im, dark, mask)


def frame(im, gold):
    d = ImageDraw.Draw(im)
    s = SIZE - 1
    d.rectangle((0, 0, s, s), outline=(6, 14, 22), width=2)
    d.rectangle((2, 2, s - 2, s - 2), outline=gold, width=3)
    d.rectangle((5, 5, s - 5, s - 5), outline=(10, 22, 32), width=1)
    return im


def icon(api, level, used, gold):
    pic, source = picture(api, level, used)
    pic = pic.resize((SIZE, SIZE), Image.LANCZOS)
    pic = ImageEnhance.Color(pic).enhance(1.12)
    pic = ImageEnhance.Contrast(pic).enhance(1.08)
    if api in GLYPH:
        pic = pic.filter(ImageFilter.GaussianBlur(2.2))
        pic = ImageEnhance.Brightness(vignette(pic, .5)).enhance(.62).convert('RGBA')
        med = medallion(api).resize((184, 184), Image.LANCZOS)
        shadow = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).ellipse((34, 40, 222, 228), fill=(0, 0, 0, 150))
        pic.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))
        pic.alpha_composite(med, ((SIZE - 184) // 2, (SIZE - 184) // 2))
        pic = pic.convert('RGB')
    else:
        pic = vignette(pic, .38)
    return frame(pic, gold), source


def locked(im):
    grey = ImageOps.grayscale(im).convert('RGB')
    grey = ImageEnhance.Contrast(grey).enhance(.85)
    return ImageEnhance.Brightness(grey).enhance(.55)


def how(cond):
    kind = cond[0]
    if kind == 'var':
        return 'BP_Physis.%s (set by PhysisFinish)' % cond[1]
    if kind == 'all':
        return 'token ' + ' '.join(cond[1])
    if kind == 'count':
        return 'at least %d of %d tokens (%s ...)' % (cond[2], len(cond[1]), ' '.join(cond[1][:2]))
    if kind == 'log':
        return 'Logbook entries: ' + ', '.join(cond[1])
    if kind == 'logcount':
        return 'at least %d Logbook entries' % cond[1]
    return str(cond)


def main():
    UPLOAD.mkdir(parents=True, exist_ok=True)
    for api, name, words, _hidden, _cond, _level in data.ACHIEVEMENTS:
        if not (api.isascii() and name.isascii() and words.isascii()):
            raise SystemExit('not plain text: %s' % api)     # the CSVs are written as plain UTF-8 without a BOM
    gold = gold_of(Image.open(ABILITY / 'T_Ability_Dodge.png').convert('RGBA'))
    used, rows = set(), []
    for api, name, words, hidden, cond, level in data.ACHIEVEMENTS:
        im, source = icon(api, level, used, gold)
        im.save(UPLOAD / (api + '_ACHIEVED.png'), optimize=True)
        locked(im).save(UPLOAD / (api + '_UNACHIEVED.png'), optimize=True)
        rows.append((api, name, words, hidden, cond, level, source))
        print('%-24s %s' % (api, source))
    # the preview: six to a row, achieved beside unachieved
    cell_w, cell_h, n = 252, 150, len(rows)
    cols = 6
    sheet = Image.new('RGB', (cols * cell_w, ((n + cols - 1) // cols) * cell_h), (10, 20, 28))
    d = ImageDraw.Draw(sheet)
    for k, row in enumerate(rows):
        x, y = (k % cols) * cell_w + 4, (k // cols) * cell_h + 4
        a = Image.open(UPLOAD / (row[0] + '_ACHIEVED.png')).resize((120, 120), Image.LANCZOS)
        b = Image.open(UPLOAD / (row[0] + '_UNACHIEVED.png')).resize((120, 120), Image.LANCZOS)
        sheet.paste(a, (x, y))
        sheet.paste(b, (x + 124, y))
        d.text((x, y + 124), row[1][:38], fill=(235, 205, 140))
    sheet.save(OUT / 'preview.png')
    # The two files the Bulk Import/Export tab exports, in its columns: the settings of each achievement, then its name
    # and description (they are not in the definitions file). Plain "\n" line ends: a parser that splits on them would
    # otherwise keep a stray "\r" on the last column (a blank progress_stat_max, the English text).
    with open(UPLOAD / ('%d-achievements-definitions.csv' % APP), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['api_name', 'setid', 'permission', 'spoiler', 'archived', 'progress_stat_name', 'progress_stat_min', 'progress_stat_max'])
        for api, name, words, hidden, cond, level, source in rows:
            w.writerow([api, '', 'Client', 'true' if hidden else 'false', 'false', '', '', ''])
    with open(UPLOAD / ('%d-achievements-localization.csv' % APP), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['api_name', 'field', 'english'])
        for api, name, words, hidden, cond, level, source in rows:
            w.writerow([api, 'name', name])
            w.writerow([api, 'description', words])
    lines = [
        '# Physis: Steam achievements',
        '',
        'Generated by `Tools/steam/achievements.py` from the game\'s own table, `Content/Python/physis_achievements.py`.',
        'The game unlocks each one by its **API name**, so enter the names exactly as written here.',
        '',
        '## Entering them in Steamworks',
        '',
        '1. Steamworks, app %d: **App Admin > Stats & Achievements > Achievements**, the **Bulk Import/Export** tab.' % APP,
        '2. Drop every file in `upload/` on the upload box (or **Select Files...** and pick them all): the two CSVs and',
        '   the %d icons. Leave **Automatically generate unachieved icons** unticked: the `_UNACHIEVED` icons are there.' % (2 * len(rows)),
        '3. The pending changes should list %d achievements **To Add**. Then **Save imported data**.' % len(rows),
        '4. **Publish** the changes (Publish tab). Until they are published the game\'s calls find no such achievement.',
        '',
        '- `%d-achievements-definitions.csv`: one row each; `permission` Client (the game unlocks them itself), `spoiler`' % APP,
        '  true for the three hidden ones (Steam calls hidden achievements "Spoiler" now), no set, no progress stat.',
        '- `%d-achievements-localization.csv`: the English name and description of each, two rows apiece.' % APP,
        '- `<API name>_ACHIEVED.png` and `<API name>_UNACHIEVED.png`: 256 x 256; Steamworks assigns them by the name.',
        '',
        'A build packaged after 2026-11-29 is needed: the builds on Steam before that do not unlock anything.',
        '',
        '## The %d achievements' % len(rows),
        '',
        '| # | API Name | Display Name | Description | Spoiler (hidden) |',
        '|---|---|---|---|---|',
    ]
    for k, (api, name, words, hidden, cond, level, source) in enumerate(rows, 1):
        lines.append('| %d | `%s` | %s | %s | %s |' % (k, api, name, words, 'Yes' if hidden else 'No'))
    lines += ['', '## How each one unlocks in the game', '',
              'Read once a second off her flags and Logbook (`BP_Physis.PhysisAchieveCheck`). The first check in each level is',
              'quiet: it gives Steam whatever an older save had already earned. Steam remembers, so nothing new is saved.', '',
              '| API Name | Condition | Picture |', '|---|---|---|']
    for api, name, words, hidden, cond, level, source in rows:
        lines.append('| `%s` | %s | %s |' % (api, how(cond), source))
    (OUT / 'achievements.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('wrote', OUT.relative_to(ROOT))


if __name__ == '__main__':
    main()
