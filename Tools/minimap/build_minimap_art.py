"""The minimap's art (Tools/minimap/README.md): each level's own map script (Tools/build_physis_<level>_map.py, the
pause menu's map) run again at 4096 pixels, so the minimap can show 200 m or so around Physis sharply. Same frame as
the pause menu's maps (north up, east right, 920 m from the middle to each edge), so one formula places her on both.

    python3 Tools/minimap/build_minimap_art.py [LEVEL ...] [--size 4096]
    python3 Tools/minimap/build_minimap_art.py --arrow

Writes Art/UI/Minimap/T_UI_MiniMap<Level>.png and her marker, T_UI_MiniArrow.png (a navigation arrow pointing up, white
with a dark edge, the HUD turns it to her heading); the pause menu's Art/UI/T_UI_Map<Level>.png are left as they are (the
scripts that always write there have that save redirected). The levels' scripts read their own data (height fields,
scatter.json), so this runs offline, no editor.
"""
import pathlib
import runpy
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'Art/UI/Minimap'
LEVELS = ('Center', 'Conclave', 'Grove', 'Arche', 'Halcyon', 'Hesper', 'Morrow', 'Asteria', 'Threshold', 'Ardent', 'Aithra',
          'Fallow', 'Eschatia', 'Mneme')
VENV = ROOT / 'Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages'


def one(level, size):
    """Runs one level's map script in this process, its save sent to the minimap's folder."""
    from PIL import Image
    script = ROOT / ('Tools/build_physis_%s_map.py' % level.lower())
    target = OUT / ('T_UI_MiniMap%s.png' % level)
    original = Image.Image.save

    def save(self, fp, *args, **kwargs):
        name = str(fp)
        if name.endswith('T_UI_Map%s.png' % level):
            fp = target
        return original(self, fp, *args, **kwargs)
    Image.Image.save = save
    sys.argv = [str(script), '--size', str(size), '--out', str(target)] if level in ('Center', 'Conclave') else [str(script), '--size', str(size)]
    runpy.run_path(str(script), run_name='__main__')
    print('wrote', target.relative_to(ROOT), flush=True)


def arrow(size=256):
    """Her marker: a navigation arrow pointing up (north), white with a dark edge, drawn four times larger and reduced."""
    from PIL import Image, ImageDraw
    big = size * 4
    img = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    k = big / 1024.0
    points = [(512 * k, 96 * k), (838 * k, 904 * k), (512 * k, 716 * k), (186 * k, 904 * k)]
    edge = (14, 16, 20, 255)
    draw.polygon(points, fill=edge)
    draw.line(points + points[:1], fill=edge, width=int(84 * k), joint='curve')
    for x, y in points:                       # round the corners of the edge
        r = 42 * k
        draw.ellipse((x - r, y - r, x + r, y + r), fill=edge)
    draw.polygon(points, fill=(255, 255, 255, 255))
    img = img.resize((size, size), Image.LANCZOS)
    target = OUT / 'T_UI_MiniArrow.png'
    img.save(target)
    print('wrote', target.relative_to(ROOT), flush=True)


def main():
    args = [a for a in sys.argv[1:]]
    if args == ['--arrow']:
        OUT.mkdir(parents=True, exist_ok=True)
        arrow()
        return
    size = 4096
    if '--size' in args:
        i = args.index('--size')
        size = int(args[i + 1])
        del args[i:i + 2]
    if args[:1] == ['--one']:
        one(args[1], size)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    arrow()
    env = dict(__import__('os').environ, PYTHONPATH=str(VENV))
    procs = [(level, subprocess.Popen([sys.executable, __file__, '--one', level, '--size', str(size)], env=env,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for level in (args or LEVELS)]
    failed = []
    for level, proc in procs:
        out, _ = proc.communicate()
        ok = proc.returncode == 0 and (OUT / ('T_UI_MiniMap%s.png' % level)).exists()
        print(level, 'ok' if ok else 'FAILED\n' + out[-1500:], flush=True)
        if not ok:
            failed.append(level)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
