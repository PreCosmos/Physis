#!/usr/bin/env python3
"""check_sync.py [take] : where the 'marker' events of a take (clips/test_sync.py) fall in its recorded sound."""
import json, pathlib, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]
take = ROOT / 'Saved/Trailer/gameplay/takes' / (sys.argv[1] if len(sys.argv) > 1 else 'test_sync')
def load(path):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'], capture_output=True).stdout, dtype=np.float32)
rec = load(take / 'audio.wav'); probe = load(ROOT / 'Art/Audio/Game/S_Explosion1.wav')[:14400]
done = json.loads((take / 'done.json').read_text())
print('sound %.4f s, pictures %.4f s' % (len(rec) / 48000, done['frames'] / done['fps']))
cc = np.correlate(rec, probe, mode='valid') / (np.sqrt(np.convolve(rec ** 2, np.ones(len(probe)), mode='valid') * (probe ** 2).sum()) + 1e-9)
for frame, name, _ in done['events']:
    if name != 'marker':
        continue
    want = frame / done['fps']; a = max(0, int((want - .25) * 48000)); b = min(len(cc), int((want + .25) * 48000))
    if b <= a:
        print('frame %d: past the end of the sound' % frame); continue
    i = a + int(np.argmax(cc[a:b]))
    print('marker on frame %3d (%.4f s): found at %.4f s, %+.1f ms, match %.2f' % (frame, want, i / 48000, (i / 48000 - want) * 1000, cc[i]))
