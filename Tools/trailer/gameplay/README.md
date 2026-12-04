# The gameplay trailer

`Marketing/Trailer/Physis_Gameplay_Trailer_1080p60.mp4` (2026-11-29): real play, 1920x1080 at 60 frames a second, the
HUD on, the game's own sound under every clip, the game's combat music over it. Asked for by the author on the day of
release ("I need a gameplay trailer for the game now so it can be released"; "No more than 2 mins please").

Nothing in it is staged in Sequencer. Each clip is the game running in Play, with Physis driven through her own
functions (the ones her keys and buttons call) by a script that reads the fight as a player reads it: an enemy's
warning marks tell when to dodge, parry or step through. The earlier trailers (`Tools/trailer/README.md`) are
rendered by Movie Render Queue from cameras; this one could not be: MRQ does not draw the HUD (it is drawn on the
canvas), and its figures do not play.

## What is in it (62 s; `edit.py` is the list)

| Beats | Seconds | What plays | The words on screen |
| --- | --- | --- | --- |
| 0-8 | 0-6 | four worlds at a run: the Center, Fallow (Earth), Aithra, Eschatia | Explore interconnected worlds |
| 8-22 | 6-17 | the Gale Mantis parried twice (Perfect Parry, the counter), the katana on the Pyre Lion and the Rime Mammoth, Resonance Link and the gun on the Storm Drake | Fight with sword and gun |
| 22-48 | 17-37 | each creature's element and her Light Step through it: fire breath, frost stomp, thunder, rift, radiance; the Night Fiend, the Seraph and the lion brought down | Face the elemental creatures |
| 48-53 | 37-41 | Thessin, at Arche's Landing, and his first line | Every line is voiced |
| 53-64 | 41-49 | Reweave: the Span comes down out of the air and she crosses it; Settle: the thorns on an Echo Cache in the Center | Abilities are understood, not found |
| 64-73 | 49-56 | the Sunderer: Resonance Link opens its guard, the gun does the rest | Installations and their bosses |
| 73-81 | 56-62 | the title | Ending a war takes more than winning it. |

The captions are the store page's words, except "Face the elemental creatures" (the seven monsters came after the page
was written). Six of the seven are in it; the Gloom Toad is not. All of the fights are in Arche, where all seven live.

## How a clip is recorded

| Step | Command | What it does |
| --- | --- | --- |
| The recorder's editor | `sh Tools/trailer/gameplay/editor.sh [MAP]` | an editor with no window, on its own control port; `editor.sh quit` closes it |
| every later command | `export UE_MCP_PORT=8023` first | so the tools talk to that editor and not to a GUI one on port 8000 |
| A level | `python3 Tools/trailer/open_map.py /Game/Levels/L_Arche` | |
| Play | `sh Tools/trailer/gameplay/play.sh` (`play.sh stop`) | fixed 1/60 s frames set first, then Play, her input off, her health kept |
| Look at a place | `python3 Tools/trailer/gameplay/peek.py NAME "python"` (`--top=x,y,z,height` from above) | one picture with the HUD |
| What a level holds | `python3 Tools/trailer/gameplay/scout.py` | Still Points, people, groups of enemies, monsters, bosses |
| A quick look at a clip | `python3 Tools/trailer/gameplay/rec.py CLIP --draft --fresh` | every 6th picture at 960x540, a strip to look at |
| The clip | `python3 Tools/trailer/gameplay/rec.py CLIP --fresh` | `Saved/Trailer/gameplay/takes/CLIP/`: `NNNNN.png`, `audio.wav`, `done.json`, `strip.jpg` |
| The cut | edit `edit.py`, then `python3 Tools/trailer/gameplay/cut.py` (`--draft`, `--sheet`, `--audio`) | the trailer and its sound |

A clip is a file in `clips/`: `FRAMES`, `PRE` (frames played before the first picture), `setup()` and `act(f)`, called
once a game frame. `pie_lib.py` is what it may use: `stand`, `cam`, `move`, `call('PhysisSettle')`, `enemy`, `ready`,
and three drivers: `Fight` (one enemy, by its warnings: parry, dodge, Light Step through its element, the ability
that opens an elite's guard, light and heavy attacks), `Run` (along points, the camera coming round after her) and
`key()` for eased values. `ev('name')` notes an event; `done.json` keeps them with a row a frame (game time, where she
is, her health).

## How the pictures and the sound stay together

- **One picture a game frame.** The game is stepped at a fixed 1/60 s (`t.OverrideFPS 60`) and a `HighResShot` is
  asked for on every engine frame; it is taken inside the next frame, after the game has moved once. A frame takes
  about half a second to save, so a 10 s clip takes 5 minutes, and the pictures are 60 a second of play.
- **The game's sound by frame, not by the clock.** The editor runs with `-DeterministicAudio`: the audio device
  renders a fixed amount of sound on every engine frame, and the master mix is recorded (`AudioMixerLibrary.
  start_recording_output`; the engine only writes it under `Saved/BouncedWavFiles`). That amount is the frame time the
  device found **when Play started**, so the fixed step must be set before Play (`play.sh`); set after, the sound ran
  half as long again as the pictures. Measured with marker sounds (`clips/test_sync.py`, `check_sync.py`): 3 to 12 ms
  from their frames across a clip, through slow motion too.
- **The editor's own habits** that broke this, both switched off by `play.sh`: every saved shot raises a notice, and
  a notice fading in while frames are slow throttles the editor (`Slate.bAllowThrottling`): the game stood still for
  a second after each picture while the sound ran on. And the notices themselves (`Slate.bAllowNotifications`).
- **No window.** A GUI editor whose window is minimised cannot present and draws one frame a second (its log fills
  with "outdated swapchain"); `-RenderOffscreen` has no window to lose, puts nothing on the desktop and takes no stray
  input. Play runs at about 40 engine frames a second in it.
- **A fresh Play session a take** (`--fresh`): enemies a take killed stay dead, and `clear()` sends away the ones a
  clip is not about. A level speaks as she arrives; `play.sh` lets that pass and `ready()` ends it.
- **What is not in a take's sound:** the level's music (silenced: `quiet()`; the trailer has its own), and anything
  said while the game is paused. A conversation pauses the game, so its line is laid in the cut from the game's own
  voice file (`'voice'` in `edit.py`).

## The cut

`edit.py` counts in beats of the game's combat music (78 a minute; its loop is 48 beats and begins with 8 quieter
ones): `('clip', take, first frame, beats, {options})`. `cut.py` lays the takes' frames end to end, each with the
game sound of those same frames, the music under all of it, captions in the store page's words in the lower left
(where the HUD draws nothing), the title last. It refuses a cut over two minutes.

## Things that cost time

- **Stopping Play in a heavy level leaves the editor in a slow task for some seconds**, and it refuses every tool
  call meanwhile. `open_map.py` then printed the answer of the call before ("loaded") and a take was recorded in the
  wrong level; it now removes its result file first, and the level's name is worth reading back before a take.
- **An elite or a boss has a guard** (its ring names the ability): blows and shots do nothing until that ability is
  used on it. `Fight` uses it by itself. The Sunderer hangs out of the katana's reach: the gun, with lock-on.
- **The first pictures after `stand()`** showed the camera flying in from where she had been: the boom's lag is
  switched off for the placing and back on two frames later.
- A creature's forced move (`ForceMove`) starts within a few frames of her being in range: keep `PRE` short or the
  move is over before the first picture.
- Small enemies (Arche's Ward crawlers) do not read on screen; a fight with six of them was recorded and left out.
- The takes are PNG: about 3.8 MB a frame, 22 GB for this trailer (`Saved/Trailer/gameplay/takes`). They can go once
  the cut is final; `rec.py` makes them again.
