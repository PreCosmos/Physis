# The finale

Asked for on 2026-12-03: "a final scene with the credits in black background and after that various scenes from the
levels of the game with everyone being happy together", the scenes playing until the song the author gave
("Center of the Universe", `/mnt/Games/Music/General/Center of the Universe.mp3`, 4:09) ends.

## What the player sees

Mneme's closing narration ends; a beat later the picture and the music fade to black together, `,physis_done,` is
given and the game saved (as before), and the game opens **`L_Finale`** instead of the main menu. There the song plays
from its first note with one video:

- **0 to 49.6 s, the credits on black** (the song's intro, first verse and pre-chorus): the game's logo, then a card
  every two bars, then the last line held, and one bar of black.
- **From 49.6 s (the first chorus) to the end, the scenes**: eighteen shots from ten places, everyone together and
  happy, cut on the song's bars, the last shot (everyone in the Still Glade, where she woke alone) craning up and away
  as the song ends; the picture fades with the last note.

When the song has ended the game goes to the main menu. The song plays as the game's music does (BP_FinaleHUD reads
the Music Volume setting from the `PhysisSettings` slot: 0.145 x MusicVol, at most 1; the song is mastered about 3 dB
quieter than the levels' scores, which play at 0.1 x MusicVol).

## Pieces

| Piece | Where |
| --- | --- |
| The level | `/Game/Levels/L_Finale` (empty; World Settings use `BP_FinaleMode`), in `MapsToCook` and in both package scripts' `-map=` lists |
| The show | `BP_FinaleHUD` (Blueprint folder; `Tools/finale/finale_logic.py hud`): black, the video fitted to the screen, the song started the moment the video plays, the main menu 0.8 s after the song |
| Game mode | `BP_FinaleMode`: that HUD, no pawn |
| Video | `Content/Movies/Physis_Finale.webm` (VP9, 1920x1080, 30 fps, no sound), staged loose (`DirectoriesToAlwaysStageAsNonUFS=Movies`), read by `FMS_Finale` (`./Movies/Physis_Finale.webm`) into `MP_Finale` / `MT_Finale` (`/Game/Finale/Media`) |
| Player | the engine's Electra player with its VP9 decoder: plugins `ElectraPlayer` and `VPxDecoderElectra` enabled in `Physis.uproject` (both prebuilt for Linux and Windows; the decoder is libvpx inside the engine, so nothing is needed on the player's machine) |
| Song | `/Game/Finale/Audio/S_Song_CenterOfTheUniverse` from `Art/Audio/Finale/S_Song_CenterOfTheUniverse.wav` (the MP3 decoded, 48 kHz stereo) |
| Mneme's ending | `Tools/blueprint_logic/mneme_logic.py` (`director`): no credit lines any more; fade, `,physis_done,`, save, `OpenLevel L_Finale`; the live graph was patched with `Tools/finale/finale_logic.py mneme` (the director Blueprint was not rewritten) |

## How the scenes are made

The scenes are staged and rendered the way the trailers are (`Tools/trailer/README.md`), with the finale's own files:

| Step | Command | Writes |
| --- | --- | --- |
| Moves | `blender -b --python Tools/finale/build_finale_moves.py [-- NAME ...]` | `Art/Characters/Finale/A_Finale_<Name>.fbx` |
| Import | `Tools/finale/ue_anims.py` through `Saved/AuditTools/ue.py py` (steps in `Saved/Finale/anims_want.json`) | `/Game/Finale/Anims/Common/` and `/Grove/` (both body skeletons), face clips |
| Shots | edit `Tools/finale/finale_shots.py` | (pure Python: places, people, moves, faces, cameras, level states) |
| Sequences | open the level in the editor, `python3 Tools/finale/ft.py "t.build('Scene')"` (or `Saved/Finale/rebuild.sh Scene[:shot] ...`) | `/Game/Finale/Seq/SEQ_F_<Scene>` |
| Framing | `python3 Tools/finale/preview.py Scene [shot] --at 0.2,0.8` | `Saved/Finale/scout/pv_<Scene>.jpg` (editor captures: no hair on the first capture of a spawned person) |
| Scouting | `around.py SHEET X Y [DIST] [HEIGHT]`, `views.py SHEET "x y z pitch yaw fov" ...` | `Saved/Finale/scout/` |
| Render | close or park the editor, `sh Tools/finale/render_all.sh MRQ_Finale Scene ...` | `Saved/Finale/frames/SEQ_F_<Scene>/<shot>.NNNN.jpeg` (numbered across the sequence) |
| Cut | `python3 Tools/finale/cut.py [--check] [--draft]` | `Content/Movies/Physis_Finale.webm`, `Marketing/Finale/Physis_Finale_preview.mp4` (with the song) |

- **People.** `person(who, at, facing, move, face, offset)` stages any of the game's MetaHumans (Physis, Kairos, Marr,
  Edda, Corin, Maren, Calder, Voss, Rhea, Wen, Petra, Tamsin, Sefa, Teodor, Dov, Orsolya, Ama, Marek, Listener) by its
  actor Blueprint (`/Game/Conclave/People/<Key>/BP_<Key>`; the trailer tool's new cast kind `'person'`), `figure()`
  the rigged First Ones and robots (`/Game/Figures`: Idle and Walk only), `walking()` a straight walk. A height of
  `None` is set on the ground of the open level when the scene is built (`finale_ue.grounded`).
- **Moves** (`build_finale_moves.py`, layered on Physis's idle and solved per frame with the get-up's posing tools):
  Idle, TalkA, TalkB, Laugh, Wave, Clap (on the song's beat), Point, LookUp, Sway (a dance: weight once a bar, a dip
  each beat), SitBench, SitBenchTalk, SitGround, SitGroundUp. Gestures ease in from the idle's own arm (a gesture that
  switched on at once flipped the hand by 100 degrees in a frame), palms roll about the hand's axis.
- **Two skeletons.** Physis and twelve people use `/Game/MetaHumans/Common`'s body skeleton, Calder, Corin, Edda,
  Maren, Marr and Voss `CommonGrove`'s copy: every move is imported onto both (`Grove/A_Finale_Walk` is Physis's walk
  exported and imported back). `finale_shots.GROVE` picks the right one.
- **Faces** (`physis_finale.faces()`): CTRL_expressions curves (mouthCornerPull, eyeCheekRaise, eyeSquintInner, jaw,
  blinks) as Smile, Beam, Laugh (timed with the body's Laugh), Talk.
- **Level states** held by the sequence: Eschatia mended (`OpenAt -1000`, the motes), Aithra after the storm
  (`OpenAt -1000`, rain hidden); the level's own copies of the cast (Morrow, Halcyon, Ardent, the Threshold table), its
  court guards, the awakening's stand-in and a lamp post in the Glade are hidden for their shots.
- **Threshold's chairs** are part of the table's mesh: every 36 degrees from +X, about 4.92 m from its middle.

## The cut

138 beats a minute, a bar is 1.739 s, bar 0 starts at 0.894 s. `cut.py`'s `EDIT` lists the shots by bars (first
chorus 28-43, break 44-45, second verse 46-61, pre-chorus 62-71, second chorus 72-87, quiet bridge 88-95, bridge
96-115, final chorus 116-139, the end at bar 140). Shots are rendered 12 frames longer than their bars.

## Not done / not checked

- Arche and the Grove have no scene (Arche's peaceful places were cramped or a boss's court; the Grove's mended
  state is set by its director from her tokens).
- The packaged Windows game has not played the video. A packaged Linux game (Development, `Saved/Finale/package_test.sh`
  into `Saved/FinaleTest`) did: Electra opened the loose file and played it in real time.
- The first start of a packaged game shows its own LOADING screen while it compiles shaders (any level, not the finale).
