#!/usr/bin/env python3
"""peek.py NAME ["python"] [--wait=1.5] [--also="python"] [--top=x,y,z,height] : one picture of the running Play session, to look at a place.

  --top   the picture is taken from straight above the point, from that height (north up), not through her camera:
          a map of what stands round a spot (5000 high shows about 100 m by 56 m)

The python (pie_lib.py's helpers at hand: stand, cam, enemy, call, ...) runs first, the game goes on for --wait
seconds, then a 1920x1080 shot with the HUD is taken: Saved/Trailer/gameplay/peek/NAME.png and NAME.jpg (960 wide).
What the python stores in R is printed."""
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'Saved/Trailer/gameplay/peek'
PIE = ROOT / 'Saved/Grove/pie/pie.py'


def pie(code):
    return subprocess.run(['python3', str(PIE)], input=(HERE / 'pie_lib.py').read_text() + '\n' + code, capture_output=True, text=True).stdout.strip()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / (args[0] + '.png')
    if png.exists():
        png.unlink()
    if len(args) > 1:
        print(pie(args[1]))
    time.sleep(float(opts.get('wait', 1.5)))
    top = ''
    if 'top' in opts:
        x, y, z, high = [float(n) for n in opts['top'].split(',')]
        top = ("unreal._peek_cam = W.spawn_actor(unreal.CameraActor, unreal.Vector(%f, %f, %f), unreal.Rotator(0.0, -90.0, 0.0)) if hasattr(W, 'spawn_actor') else "
               "unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(%f, %f, %f), unreal.Rotator(0.0, -90.0, 0.0))\n"
               "PC.set_view_target_with_blend(unreal._peek_cam, 0.0)\n") % (x, y, z + high, x, y, z + high)
    print(pie(opts.get('also', '') + '\n' + top))
    if top:
        time.sleep(1.2)
    print(pie('SL.execute_console_command(W, \'HighResShot 1920x1080 filename="%s"\')' % png))
    for _ in range(60):
        if png.exists() and time.time() - png.stat().st_mtime > 0.4:
            break
        time.sleep(0.25)
    if 'top' in opts:
        time.sleep(0.6)
        pie('PC.set_view_target_with_blend(P, 0.0)\nunreal._peek_cam.destroy_actor()')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(png), '-vf', 'scale=%s:-1' % opts.get('width', '960'), '-q:v', '3', str(png.with_suffix('.jpg'))], check=True)
    print(png.with_suffix('.jpg'))


if __name__ == '__main__':
    main()
