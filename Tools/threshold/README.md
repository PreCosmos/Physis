# The Threshold, the Reckoning (level 10): build contract

Design: GAME_ROADMAP.md, section "Level 10 — The Threshold: the Reckoning". This file is the contract every script of
the level follows: names, sizes, pivots and the run order. Change it before changing an interface.

## The level in one paragraph

The Threshold is a small airless moon in the empty space between the two peoples, and the old observatory station on
it, where in 2187 the Great Ear first heard Divinity. Since the war's first year the Just's machines (the Picket) have
held its Earthward half and the Vigil's AL (the Cordon) its Archeward half. Aeon and Kairos have chosen it for the
Reckoning. Physis crosses the Cut along the cable car's pylons, lights the beacons of both docks and the Mast so the
delegations' ships come down, clears the Long Gallery and the Two Commands, and takes her place at the table under the
Great Ear: the record, Maren leaving and coming back, the room remembering 2187, the answer, and Cassian's question.
When the Reckoning ends both lines stand down, every station light comes on, the Ear turns to the zenith, and Physis
reaches fidelity stage 4.

## Author rules (2026-11-20)

1. The level is the Reckoning (Act 3) at the Threshold. The way in is contested (holdout machines of both sides); the
   table is quiet (no combat). **No new ability**: every lock is one learned elsewhere.
2. The gain is **fidelity stage 4**: view distance 200%; Graphics Quality offers **Ultra** (sg 4: shadows, effects,
   post-processing, textures) by choice only, never switched to by itself.
3. **Look: realistic, deep space.** Vacuum: no fog, a black sky with the galaxy and hard stars, a white sun 34 degrees up
   in the south-east (it must clear the crater's rim), long black shadows. Five lights: station lights warm white (dark until the Reckoning), the
   Picket's amber, the Cordon's red with violet works, Sit With's ember rose, Trace Reading's silver.
4. Standing rules: no 3D text; one editor at a time.

## Files

| File | Contents |
| --- | --- |
| `Content/Python/physis_threshold_plan.py` | The world plan: every place, height and path, the Cut, the pads, the Mast rock, the court and the table (metres, x north, y east) |
| `Tools/threshold_meshes/kit.py`, `check.py` | Mesh kit (Arche's slots and helpers over the Conclave toolkit, the Threshold's palette); validator and previewer (`--preview` to `Saved/Threshold/preview`) |
| `Tools/threshold_meshes/land.py` | Terrain (the crater floor and its small craters, the Cut and its ramp, the Mast rock, the pads), the sky dome, scatter (modules, dishes, solar arrays, trusses, lamps, boulders) |
| `Tools/threshold_meshes/structures.py` | The station: the Lodge, modules, the pad, the gantry, the cable car's pylon, the Mast, the Great Ear and its mount, the Listening Hall, the table, the Long Gallery's wall, the First Night Rooms, the gantry bridge, props |
| `Tools/threshold_meshes/figures.py` | Cassian |
| `Tools/build_physis_threshold.py` | Blender entry point: every module's meshes as FBX, height.bin, scatter.json (`Art/Meshes/Threshold`) |
| `Tools/build_physis_threshold_map.py` | The pause menu's map art (`Art/UI/T_UI_MapThreshold.png`) |
| `Content/Python/physis_threshold_lore.py` | All text: scans, people, the delegates, the table's stages, the echoes, quests, enemies, tutorials |
| `Content/Python/physis_threshold_tools.py` | `threshold:` operations: materials (the station graded for vacuum, `M_TH_Sky`, `M_TH_Ward`), import, audio, blueprints, map_art, level, scenario, portal |
| `Content/Python/physis_threshold_level.py` | The level build: terrain, the sky dome, the sun, fixed exposure, scatter, start |
| `Content/Python/physis_threshold_scenario.py` | Gameplay placement (on Asteria's scenario, on Arche's, on the Grove's), the table, and the Center's current |
| `Tools/blueprint_logic/threshold_logic.py`, `threshold_shared.py` | Blueprint logic: the director (ships, the Ear, the stand-down), the current, travel; the Threshold's branches in graphs other levels own (fidelity stage 4 and Ultra, music, load, save world 10, the map page, relics) |
| `Tools/build_physis_voice.py --threshold` | Divinity's lines, the people's pages and the table's spoken stages (Kokoro) into `Art/Audio/Threshold/Voice` (`Saved/Threshold/run/voice.sh`); THRESHOLD_SPOKEN builds on ASTERIA_SPOKEN, so Asteria's names sound as in level 9. It skips wavs that exist: move a changed line's wav aside first |
| `Tools/build_physis_threshold_audio.py` | The music, S_Music_Threshold (a Muse Sounds score), the beds S_Amb_Threshold, S_Amb_Lines (tag ThresholdHush), S_Amb_Ear |

## Run order

```
python3 Tools/threshold_meshes/check.py land structures figures
blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_threshold.py [-- names | --terrain | --scatter]
python3 Tools/build_physis_threshold_map.py
Saved/Threshold/run/voice.sh                                              # Kokoro, the voices
PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_threshold_audio.py
Saved/Threshold/run/live.sh materials import map_art blueprints level audio   # the open GUI editor (import needs it)
python3 Tools/blueprint_logic/threshold_logic.py                         # director current physis
python3 Tools/blueprint_logic/threshold_logic.py shared hud relic music quality
Saved/Threshold/run/live.sh scenario portal
```

## Meshes

Conventions are Arche's (`Tools/arche/README.md`). Prefixes: `SM_TT_` terrain and the sky, `SM_TN_` the station and
props, `SM_TP_` figures. Borrowed: the Conclave's station props (`SM_CN_Lattice`, `SM_CN_Crate`, `SM_CN_PipeRack`,
`SM_CN_VaultDoor`) and AL (`SM_CE_`), the Grove's Hedge machines (`SM_GE_`) and scans (`SM_GS_`), Halcyon's past stair
and shelf (`SM_HN_Flight`, `SM_HN_Shelf`) and echoes (`SM_HP_Echo0`..`2`), Kathodos's grand stair and First Ones
(`SM_AN_Stair`, `SM_AP_`), Hesper's Unison meshes (worn as the Vigil's ward-light, `M_TH_Ward`), Asteria's Caedra
(`SM_YP_Caedra`), and the opening's ships (`/Game/Cinematics/SM_Ship_Frigate`, `SM_Ship_Vigil`).

| Mesh | Size (x by y by z) | Notes |
| --- | --- | --- |
| `SM_TT_Terrain_<i>_<j>` | 320 x 320 | Twelve tiles, world metres |
| `SM_TT_Sky` | 1 m radius, faces inward | The sky dome, scaled to 30 km, `MI_TH_Sky`; tag ThresholdSky |
| `SM_TN_Lodge` | about 22 x 14 x 7 | The observers' lodge: two modules and a link; door on +x |
| `SM_TN_Module0`, `SM_TN_Module1` | 9 x 5, 6 x 6 | Habitat modules for the streets (scatter); fronts +x |
| `SM_TN_Dish`, `SM_TN_Solar`, `SM_TN_Truss`, `SM_TN_TrussFallen`, `SM_TN_Lamp` | | Scatter and dressing; `SM_TN_Lamp` gets a light at the Reckoning |
| `SM_TN_Pad` | 32 across, 0.6 high | A landing pad. Pivot: its top's middle |
| `SM_TN_Gantry` | 8 x 8 x 12.6 | A dock gantry: four legs, a deck at 12 m with a railing gap on -x. Base pivot |
| `SM_TN_Pylon` | 4 x 4 x 15 | The cable car's pylon, its wheel head at 14 m. Base pivot |
| `SM_TN_Mast` | 6 x 6 x 36 | The signal mast with its lamp room at the foot (door on -x). Base pivot |
| `SM_TN_EarMount` | 16 x 16 x 22 | The Great Ear's pedestal and yoke; the axle at z 20. Base pivot |
| `SM_TN_Ear` | 40 across | The dish and its feed; boresight +x. **Pivot: the elevation axle** (tag ThresholdEar) |
| `SM_TN_Hall` | 30 x 18 x 8 | The Listening Hall under the Ear. Base pivot |
| `SM_TN_Table` | 13 across | The round table and its ten chairs. Base pivot |
| `SM_TN_Wall` | 12 x 1 x 4.5 | A length of the Long Gallery's wall. Base pivot |
| `SM_TN_Barricade` | 1 x 8 x 3.6 | One of the Picket's barricades (amber, hazard chevrons; BP_SettleBarrier). Box collision. Base pivot |
| `SM_TN_Rooms` | about 20 x 12 x 6 | The First Night Rooms. Base pivot |
| `SM_TN_Bridge` | 34 x 3 | The observers' gantry bridge over the Cut. Pivot at the deck's top centre |
| `SM_TN_LogPlate`, `SM_TN_Drum`, `SM_TN_Core`, `SM_TN_Beacon`, `SM_TN_Cache` | | Props and items |
| `SM_TP_Cassian` | 2.05 m | Cassian, the Robot. Base pivot |

## Gameplay pieces

The Threshold adds no ability and no gameplay Blueprint besides its director and current. It places other levels'
pieces: `BP_LinkNode` (the Cut's pylons, both ways), `BP_SettleBarrier` (the Picket's barricades), `BP_Trace` (the
gantry's and the Mast's past stairs, the log-plate's shelf, the table's three echoes), `BP_Weave` (the Archeward
stair), `BP_Unison` (the Vigil's ward-light: the beacon's shell, the Long Gallery, a log-plate), `BP_AbilitySocket`
(the Mast's lattice; sealed vaults), `BP_Switch` (the beacons), `BP_Requirement` (the call, the table, the room, the
logs), `BP_Stilled` (the table's two spoken stages and Maren at the parapet) and `BP_SitWith`. Each stage's page lasts
its recording and half a second, or its reading at three words a second and one more, never less than STAGE_STEP:
`stage_times()` in the scenario writes them into BP_Stilled.Times from the voice files, so re-voice before placing.

**`BP_ThresholdDirector`**: arrival (`,threshold,` `,at_threshold,`, the first quest, Divinity's line once); every
0.25 s the tags (ThresholdScar hidden and ThresholdBloom shown once `,reckoning,` is held; ThresholdDock1, ThresholdDock2
and ThresholdMast with their tokens; ThresholdTable with `,th_open,`), the quests that follow a token, and while
`,reckoning,` is held every BP_TrainingDrone in the level stands down (is removed). Every 0.1 s the two ships (tags
ThresholdShip1, ThresholdShip2) come down 300 m to their berths over 20 s from the moment their beacon is lit, and the
Ear (tag ThresholdEar) turns from 14 degrees to 84 degrees over 30 s from `EarAt`; a load that finds them done starts
them there. `ThresholdHush` sounds fade once the Reckoning ends (`grove_logic.hush`).

**Travel**: `BP_ThresholdCurrent` (token `,trip_t,`, tags `ThresholdArrival` / `ThresholdReturn`), in the Center's
sanctum 16 m south-south-west of the Heartbloom (bearing 202.5 degrees, Need `,averted,`) and at the Landing. Saves on
the Threshold hold `,at_threshold,` and load `L_Threshold`; the save's exact spot is world 10.

**Fidelity stage 4** (`threshold_logic.py quality`): `PhysisFidelity` gives 4 with `,reckoning,`;
`PhysisFidelityApply` caps Quality at 3 (Ultra) on stage 4 and sets view distance 2.0; `PhysisSetting` stores 3 only
when Ultra is picked; the pause menu's Graphics row says Ultra.

**Tested in Play-in-Editor**: see GAME_ROADMAP.md, Level 10, "Status".
