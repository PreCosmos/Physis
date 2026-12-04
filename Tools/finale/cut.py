"""Cuts the finale (Tools/finale/README.md): the credits on black over the song's intro, first verse and pre-chorus, then
the scenes rendered from the levels (Saved/Finale/frames, Tools/finale/render_all.sh), cut on the song's bars, to the
song's end. The song is 249.36 s at 138 beats a minute; its first bar starts 0.894 s in.

    python3 Tools/finale/cut.py [--check] [--draft]

Writes:
  Content/Movies/Physis_Finale.webm            the game's video (VP9 1920x1080 30 fps, no sound: the game plays the
                                               song itself, so the Music Volume setting applies)
  Marketing/Finale/Physis_Finale_preview.mp4   the same picture with the song (H.264/AAC), to watch outside the game
--check only checks that every frame the edit asks for was rendered. --draft writes the preview at 960x540 only.
"""
import math
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Content/Python'))
import physis_mneme_lore as lore  # noqa: E402
sys.path.insert(0, str(ROOT / 'Tools/finale'))
import finale_shots  # noqa: E402

SONG = ROOT / 'Art/Audio/Finale/S_Song_CenterOfTheUniverse.wav'
FRAMES = ROOT / 'Saved/Finale/frames'
GAME = ROOT / 'Content/Movies/Physis_Finale.webm'
PREVIEW = ROOT / 'Marketing/Finale/Physis_Finale_preview.mp4'
LOGO = ROOT / 'Marketing/Steam/Store/library_logo_transparent.png'
FONT = str(ROOT / 'Art/Fonts/P052-Roman.otf')
ITALIC = '/usr/share/fonts/gsfonts/P052-Italic.otf'
W, H, FPS = 1920, 1080, 30
LENGTH = 249.36
BAR0, BAR = 0.024 + 2 * 60.0 / 138.0, 4 * 60.0 / 138.0


def bar(k):
    """Seconds at the start of bar k."""
    return BAR0 + BAR * k


def frame(t):
    return int(round(t * FPS))


TOTAL = frame(LENGTH)

# The credits: the title over the intro (bars 0-3), a card every two bars (4-21), the last line held (22-26), black for
# the bar before the chorus, which the first scene lands on (bar 28).
SONG_CREDIT = ('Song', ('"Center of the Universe"', 'shevatdisciple, made with Suno'))
CARDS = list(lore.CREDITS)
CARDS.insert([c[0] for c in CARDS].index('Music') + 1, SONG_CREDIT)
assert CARDS[0][0] == 'PHYSIS' and len(CARDS) == 11
CARD_TIMES = [(bar(0), bar(4))] + [(bar(4 + 2 * i), bar(6 + 2 * i)) for i in range(9)] + [(bar(22), bar(27))]
FADE = .9

# The scenes: (scene, shot, first bar, bar after); the last runs to the end of the song.
EDIT = [
    ('Hesper', 'feast', 28, 36),          # first chorus
    ('Morrow', 'street', 36, 40),
    ('Halcyon', 'welcome', 40, 46),       # through the break
    ('Conclave', 'stroll', 46, 54),       # second verse
    ('Fallow', 'lido', 54, 62),
    ('Aithra', 'square', 62, 67),         # pre-chorus
    ('Ardent', 'town', 67, 72),
    ('Threshold', 'table_wide', 72, 76),  # second chorus
    ('Threshold', 'table_close', 76, 80),
    ('Hesper', 'feast_close', 80, 84),
    ('Halcyon', 'welcome_close', 84, 88),
    ('Asteria', 'stars', 88, 96),         # the quiet bridge
    ('Eschatia', 'rings', 96, 103),       # bridge
    ('Fallow', 'lido_close', 103, 109),
    ('Conclave', 'stroll_side', 109, 116),
    ('Center', 'fin_close', 116, 124),    # final chorus, in the Still Glade
    ('Center', 'fin_side', 124, 132),
    ('Center', 'fin_all', 132, None),     # to the end
]
END_FADE = (bar(140), bar(140) + 2.6)    # the picture goes to black with the song's last note


def shot_start(scene, shot):
    """Where a shot begins in its scene's sequence: Movie Render Queue numbers the frames across the sequence."""
    start = 0
    for s in finale_shots.LEVELS[scene]['shots']:
        if s['name'] == shot:
            return start
        start += s['frames']
    raise KeyError(scene + '/' + shot)


def shots():
    """[(first video frame, frame count, frame files)] for every row of the edit."""
    out, missing = [], []
    for scene, shot, b0, b1 in EDIT:
        f0 = frame(bar(b0))
        f1 = TOTAL if b1 is None else frame(bar(b1))
        first = shot_start(scene, shot)
        files = [FRAMES / ('SEQ_F_' + scene) / ('%s.%04d.jpeg' % (shot, first + i)) for i in range(f1 - f0)]
        gone = [f for f in files if not f.exists()]
        if gone:
            missing.append('%s/%s: %d of %d frames missing (first %s)' % (scene, shot, len(gone), len(files), gone[0].name))
        out.append((f0, f1 - f0, files))
    return out, missing


# ---------------------------------------------------------------- the credit cards

def curly(text):
    """Typographic quotes for the cards: "x" becomes “x”."""
    out, opening = [], True
    for ch in text:
        if ch == '"':
            out.append('\u201c' if opening else '\u201d')
            opening = not opening
        else:
            out.append(ch)
    return ''.join(out)


def card_image(heading, names):
    img = Image.new('RGB', (W, H), (0, 0, 0))
    names = [curly(n) for n in ([names] if isinstance(names, str) else names)]
    if heading == 'PHYSIS':
        logo = Image.open(LOGO).convert('RGBA')
        scale = (H * .56) / logo.height
        logo = logo.resize((int(logo.width * scale), int(logo.height * scale)), Image.LANCZOS)
        img.paste(logo, ((W - logo.width) // 2, (H - logo.height) // 2 - 20), logo)
        return img
    draw = ImageDraw.Draw(img)
    names = [names] if isinstance(names, str) else list(names)
    if not heading:
        font = ImageFont.truetype(ITALIC, 50)
        text = names[0]
        w = draw.textlength(text, font=font)
        draw.text(((W - w) / 2, H / 2 - 30), text, font=font, fill=(236, 230, 218))
        return img
    small = ImageFont.truetype(FONT, 30)
    big = ImageFont.truetype(FONT, 58)
    spaced = '   '.join(' '.join(word.upper()) for word in heading.split())
    w = draw.textlength(spaced, font=small)
    top = H / 2 - (40 + 76 * len(names)) / 2
    draw.text(((W - w) / 2, top), spaced, font=small, fill=(196, 168, 112))
    for i, name in enumerate(names):
        font = big if i == 0 else ImageFont.truetype(FONT, 40)
        w = draw.textlength(name, font=font)
        draw.text(((W - w) / 2, top + 62 + 76 * i), name, font=font, fill=(240, 236, 228))
    return img


def credits_frames(size):
    """The credits as frames 0 .. the first scene: each card faded in and out on its bars."""
    cards = [np.asarray(card_image(h, n).resize(size, Image.LANCZOS), dtype=np.float32) for h, n in CARDS]
    end = frame(bar(28))
    for f in range(end):
        t = f / FPS
        out = np.zeros(cards[0].shape, np.float32)
        for img, (a, b) in zip(cards, CARD_TIMES):
            if a <= t < b:
                fade = 1.5 if img is cards[0] else FADE
                k = min(1.0, (t - a) / fade, (b - t) / fade)
                out = img * max(0.0, k) ** 1.6
        yield out.astype(np.uint8)


# ---------------------------------------------------------------- assembling

def video_frames(size):
    yield from credits_frames(size)
    rows, _ = shots()
    for f0, n, files in rows:
        for i, path in enumerate(files):
            img = Image.open(path).convert('RGB')
            if img.size != size:
                img = img.resize(size, Image.LANCZOS)
            a = np.asarray(img, dtype=np.float32)
            t = (f0 + i) / FPS
            if t >= END_FADE[0]:
                k = max(0.0, 1.0 - (t - END_FADE[0]) / (END_FADE[1] - END_FADE[0]))
                a = a * k * k
            yield a.astype(np.uint8)


def encode(size, outputs):
    """Pipes the frames once into one ffmpeg that writes every output."""
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', str(FPS), '-i', '-',
           '-i', str(SONG)]
    for kind, path in outputs:
        path.parent.mkdir(parents=True, exist_ok=True)
        colour = ['-vf', 'scale=out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709',
                  '-color_primaries', 'bt709', '-color_trc', 'bt709']
        if kind == 'game':
            cmd += ['-map', '0:v'] + colour + ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '30', '-row-mt', '1', '-deadline', 'good', '-cpu-used', '2',
                                               '-g', '60', '-an', '-t', '%.3f' % LENGTH, str(path)]
        else:
            cmd += ['-map', '0:v', '-map', '1:a'] + colour + ['-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-c:a', 'aac', '-b:a', '256k',
                                                              '-movflags', '+faststart', '-t', '%.3f' % LENGTH, str(path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    count = 0
    for a in video_frames(size):
        proc.stdin.write(a.tobytes())
        count += 1
    # Hold black to the end if the edit came up short (it should not).
    while count < TOTAL:
        proc.stdin.write(np.zeros((size[1], size[0], 3), np.uint8).tobytes())
        count += 1
    proc.stdin.close()
    return proc.wait(), count


def main():
    rows, missing = shots()
    print('edit: %d scenes, credits %.2f s, scenes from %.2f s to %.2f s, %d frames' % (len(EDIT), bar(28), bar(28), LENGTH, TOTAL))
    if missing:
        print('MISSING FRAMES:\n  ' + '\n  '.join(missing))
        sys.exit(1)
    if '--check' in sys.argv:
        print('all frames present')
        return
    if '--draft' in sys.argv:
        code, n = encode((960, 540), [('preview', PREVIEW.with_name('Physis_Finale_draft.mp4'))])
    else:
        code, n = encode((W, H), [('game', GAME), ('preview', PREVIEW)])
    print('ffmpeg exit', code, 'frames', n)
    sys.exit(code)


if __name__ == '__main__':
    main()
