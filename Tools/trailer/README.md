# Physis trailers

The gameplay trailer (2026-11-29: real play with the HUD and the game's own sound, 1080p60) is made another way,
by `Tools/trailer/gameplay/` (its `README.md`). What follows is the rendered trailers.

The final trailer (2026-11-27) is `Marketing/Trailer/Physis_Final_Trailer_1080p.mp4`: two minutes, 1920x1080, 30 fps,
a 2.39:1 picture inside 16:9, all fifteen levels. Beside it lie the same cut without captions (`_clean.mp4`), its sound
(`.wav` 16-bit, `_24bit.wav`, and the `_music`, `_voice`, `_effects` stems) and its captions (`.srt`).

Everything in it comes from the game: the picture is rendered from the levels by Movie Render Queue, the voices are
lines the game already speaks (cut from `Art/Audio/*/Voice`), the words on screen are the store page's, and the score
is the main theme in a trailer form, played by the same orchestration (`Tools/music`).

## How it is made

| Step | Command | Writes |
| --- | --- | --- |
| Shots | edit `shots.py` | (pure Python: every camera, every staged figure, every level state) |
| Sequences | `build.sh LEVEL ...` | `/Game/Trailer/V2/SEQ_T2_<Level>` (windowless editor, about 15 s a level) |
| Framing check | `preview.py LEVEL [shot ...] --crop` (level open in the GUI editor) | `Saved/Trailer/v2/scout/pv_<Level>.jpg` |
| Render | `render.sh LEVEL [MRQ_TrailerDraft]`, or `render_all.sh PRESET LEVEL ...` | `Saved/Trailer/v2/frames/SEQ_T2_<Level>/<shot>.NNNN.jpeg` |
| Score | `PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 build_trailer_music.py` | `Saved/Trailer/v2/music/Trailer{Body,Coda}_raw.wav` |
| Edit | edit `edit_final.py` (shots in order, voices, sounds, cards) | |
| Cut | `python3 cut_final.py` (`--draft`, `--audio`, `--sheet`, `--no-captions`) | the files above |
| One frame | `python3 stills.py FRAME ...` | `Saved/Trailer/v2/stills/NNNN.jpg` |
| Check | `python3 check_final.py [file.mp4]` (`--sheets`) | length, streams, cuts against the edit, sound; contact sheets decoded from the file in `Saved/Trailer/v2/check/` |

The score runs at 80 beats a minute, so a bar is 90 frames. `edit_final.py` is written in bars and carries `mark` rows:
`cut_final.py` refuses an edit whose cuts have drifted off the music, and one that asks a shot for more frames than
were rendered (it would hold the shot's last frame).

## What `shots.py` can ask for

- A camera move: `two(name, frames, from, to, look_at, focal)`; `behind(...)` for a view from behind a figure, framed
  for the letterbox (at 24 mm the picture shows 12 degrees above and below the aim).
- `cast`: figures a shot brings with it, spawned for that shot only and gone after it.
  - `physis(at, facing, clip)` / `walk(start, facing, frames)`: the player's own body (`BP_MH_Physis`: no logic), a clip
    of hers, `weapon='katana'|'gun'` on `hand_r` at BP_Physis's own offsets, `face=[...]` for a face clip. **A clip plays
    on the spot in a sequence** (the game moves her itself), so `walk` keys her travel at the clip's own stride.
  - `fx(name, at, frame)`: one of the game's effect actors (slash, spark, burst, Settle wave) on a frame.
  - `{'kind': 'light', ...}`: a small lamp for a close-up. Intensities are candelas: lux at her face = cd / m². The
    levels' suns are 10 to 20 lux, so a lamp under 5 cd does nothing.
- `bind`: the level's own actors, held in the state a shot needs with no player there (per level or per shot).
  - `'set': {...}` keys Blueprint variables: a director's `OpenAt` chooses a level's season (1e9: not yet mended;
    -1000: mended), `Static` stops an enemy's hover.
  - `'cpd'` keys a component's custom primitive data: a weave's `Shape` reads how far it is assembled from index 0
    (its Blueprint writes that from the player; with no player nothing does).
  - `'show'` hides or shows (`True`, `False` or `[(frame, bool)]`), `'follow': True` keeps an actor on the camera (rain),
    `'place': True` holds an actor where the level stands it.
  A sequence that binds level actors is built with its level loaded (`build.sh` does that).

## The creature shots (2026-11-28)

The two shots of the monsters (`mn_lion`, `mn_fiend`) were staged again after the monsters got their own clips and
logic: they are the sequence `SEQ_T2_Creatures` (`'Creatures'` in `shots.py`, Arche's map), rendered apart so that no
other frame of Arche changed, and `edit_final.py` takes those two rows from it. Three things were added for them:

- `bind` takes `'clips'`: a clip (as `cast` clips are written) played by the sequence on a level actor's own skinned
  part (`Body`), over whatever its Blueprint had playing; and `'facing'` beside `'place'`, to hold it turned a way.
- `fx(...)` takes `set={...}`: values for the effect's own variables, written on its spawn template (a three-number
  tuple is a vector). `puff()` uses it for `BP_ElementFX` (`Life`, `Element`, `Born`: its size), which dresses itself
  when a sequence spawned it.
- The export before the change is kept in `Saved/Trailer/v2/previous_final/`.
- Their sound came after, at the author's word: the lion's fire (`flame`, a roar made in `cut_final.py`, over the game's
  `S_PlasmaBurn`) and the fiend's wings and rift (`S_SwordSwing3` and `S_Explosion3`, played low with `'pitch'`). The mix
  differs from the one before only from 65.06 s to 67.58 s; the videos were given the new sound without encoding the
  picture again (`ffmpeg -c:v copy`).

## Things that cost time

- **The render process starts its own MCP server.** On the editor's port it takes half the calls meant for the GUI
  editor (they come back HTTP 404). `render.sh` and `build.sh` pass `-ModelContextProtocolPort=8017`.
- **Do not edit `render.sh` while it runs**: sh reads a script as it goes, and the line after the render then fails.
- **The editor view is not the running game.** Check staged shots with a draft render before the full one:
  - enemies hover and walk (until 2026-11-28 the rigged monsters also floated 1.5 m: fixed in the game by
    `Tools/blueprint_logic/standing.py`); `GROUNDED` in `shots.py` holds two of them still for their shots;
  - a director sets its level's look from the player's progress: with no player it is the level's first state;
  - the editor capture exposes by itself; the levels fix their exposure. A face turned from the sun needs a lamp.
- A level's first render after a change of engine or settings compiles shaders for about 8 minutes.
- A render that starts while another session saves the same map dies on load; `render_all.sh` tries twice.
- The editor preview only poses skeletons while its viewport is realtime (`preview.py` turns that on).
- The picture is cut at 2.39:1: compose for the middle three quarters (`preview.py --crop`).
- Falling petals (Fallow) read as sleet at this size; they are left off.

## Earlier trailers

`cut.py` (PLAN-driven, 2026-11-22: `Physis_Trailer_Two_Minutes_1080p.mp4`) and `build_trailer.py` with `mrq.py`,
`build_flyover.py`, `build_combat.py` and `combat/` (2026-11-05: `Saved/Trailer/Physis_Trailer.mp4`, rendered through
Movie Render Queue's PIE executor) are kept as they were. `shots.py` as it stood for the two-minute trailer is
`Saved/Trailer/v2/shots_before_final.py`.

Rendered JPEGs are full range; `cut_final.py` encodes limited-range BT.709 and tags it.
