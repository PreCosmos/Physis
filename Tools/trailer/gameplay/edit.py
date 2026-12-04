"""The gameplay trailer's edit: which takes, from which frame, for how many beats; the captions over them.

Counted in beats of the game's combat music (78 a minute: a beat is 46.15 frames at 60 a second, its loop 48 beats).
A clip row is ('clip', take, first frame, beats, {options}); the take is a folder of Saved/Trailer/gameplay/takes that
rec.py made from Tools/trailer/gameplay/clips/<take>.py. Options: caption (and sub, caption_beats), gain (dB on the
clip's own game sound), duck (dB the score steps back while it plays), fade_in / fade_out (frames), voice (a line the
game speaks there: its file under Art/Audio, the take's frame it starts on, the seconds of it kept).
The words are the store page's (Marketing/Steam/Store/about_this_game_final.md).
"""
FPS = 60
BPM = 78.0
MUSIC = 'Game/S_Music_Combat.wav'
MUSIC_DB = -6.0          # the score against its file
GAME_DB = -5.0           # the game's own sound against what it played
FADE_OUT = 3.2           # seconds the sound takes to go out at the end
VOICE_DB = -17.0         # a spoken line's level (the louder half of it, RMS)
TAGLINE = 'Ending a war takes more than winning it.'

ROWS = [
    # ---- beats 0-8, the music's quiet opening: four of the worlds
    ('clip', 'run_center', 36, 2, {'fade_in': 18, 'caption': 'Explore interconnected worlds', 'caption_beats': 6}),   # the Center of the Universe
    ('clip', 'run_fallow', 60, 2, {}),                                        # Earth: Fallow
    ('clip', 'run_aithra', 44, 2, {}),                                        # Arche: Aithra, under its storm
    ('clip', 'run_eschatia', 100, 2, {}),                                     # Arche: Eschatia, under the rings
    # ---- beat 8, the music at full: sword and gun
    ('clip', 'mantis', 0, 2, {'caption': 'Fight with sword and gun'}),          # its sweep, parried: Perfect Parry, the counter
    ('clip', 'lion', 222, 3, {}),                                             # the katana, close
    ('clip', 'mantis', 158, 3, {}),                                           # its lunge parried, the kill, what it drops
    ('clip', 'drake', 178, 3, {}),                                            # Resonance Link holds it; the gun
    ('clip', 'mammoth', 104, 3, {}),
    # ---- beat 22: the creatures and their elements
    ('clip', 'lion', 0, 3, {'caption': 'Face the elemental creatures'}),       # fire breath, and through it as light
    ('clip', 'mammoth', 0, 2, {}),                                            # frost stomp
    ('clip', 'drake', 30, 4, {}),                                             # thunder
    ('clip', 'fiend', 0, 2, {}),                                              # rift
    ('clip', 'seraph', 0, 2, {}),                                             # radiance
    ('clip', 'fiend', 200, 4, {}),
    ('clip', 'seraph', 215, 4, {}),
    ('clip', 'lion', 420, 5, {}),                                             # its pounce, the kill
    # ---- beat 48, the music's quiet bars again: people, and what she learns
    ('clip', 'talk', 0, 5, {'caption': 'Every line is voiced', 'voice': ('Arche/Voice/S_VO_TalkThessin0.wav', 24, 4.2), 'voice_over': 0.6, 'duck': 5.0}),
    ('clip', 'span', 20, 4, {'caption': 'Abilities are understood, not found'}),   # Reweave: the music is back as the Span stands
    ('clip', 'span', 215, 3, {}),
    ('clip', 'settle', 26, 4, {'gain': -3.0}),                                            # Settle, in the Center
    # ---- beat 64: the boss
    ('clip', 'sunderer', 0, 2, {'caption': 'Installations and their bosses'}),
    ('clip', 'sunderer', 130, 3, {}),
    ('clip', 'sunderer', 470, 4, {}),
    ('title', 8, {'tag_at': 80}),
]

# sounds that are not the game's own play: (file under Art/Audio or 'boom', beat, level dB)
EXTRA = [
    {'file': 'boom', 'beat': 73, 'level': -7.0},
]
