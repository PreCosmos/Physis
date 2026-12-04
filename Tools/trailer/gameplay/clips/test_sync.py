# A test of the recorder, not a trailer clip: do the picture and the game's sound stay together?
# The same loud marker on known frames, a strike, and a second of slow motion (150-209) with a marker inside it.
# check_sync.py finds the markers in audio.wav and prints how far each is from its frame.
FRAMES = 300
PRE = 30
MARKS = (30, 100, 170, 240, 285)


def setup():
    stand(-48400.0, 3600.0, 893.0, 90.0)


def act(f):
    cam(key(f, [(0, 90.0), (300, 140.0)]), -10.0)
    if f in MARKS:
        sound('/Game/Audio/S_Explosion1')
        ev('marker')
    if f == 60:
        call('PhysisAttack')
    if f == 150:
        slow(0.3)
    if f == 210:
        slow(1.0)
