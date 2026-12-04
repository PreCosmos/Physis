# Aithra, the City Under the Storm (level 12): build contract

Design: GAME_ROADMAP.md, section "Level 12 — Arche: Aithra, the City Under the Storm". This file is the contract every
script of the level follows: names, sizes, pivots and the run order. Change it before changing an interface.

## The level in one paragraph

Aithra is a First Ones' hill city on Arche; its name is their word for a clear sky. Eleven years ago, when the first
human ships came, the one who leads the Vigil had a storm raised over it, the Mantle, so that no ship could find the
city from above. It was to stand for a season. The order to lower it never came, and its Storm Ward (the Vigil's AL)
answers to nobody who came to the table. Vaelun asks Physis to take it down. She crosses the Spate on a bridge that
stands only in the past, looses the Mantle's three Anchors (in the Cistern of the Mirror Court, on the stage of the
Theatre of Winds, under the Chime Hall), passes the gate when its veil fails, climbs the Spire to stop the Crown's four
vanes, fights the Thunderhead in the Eye, and finds Sarel, the keeper, who has not refused to lower the Mantle for
eleven years: she cannot. Its keystone was unwoven the night it rose. Physis reweaves it, and the sky opens.

## Author rules (2026-11-22)

1. Level 12 continues **Act 4, the Dismantling**, on **Arche**: a Vigil installation that never stood down.
2. Its shape is a **Great Installation**: a full dungeon, about 45 to 60 minutes, with a boss that is fought (the
   Thunderhead).
3. **No new ability**: all eight combined in new arrangements. The Weight stays for the holdouts in Act 5.
4. **Look: realistic, storm and rain.** Offered against a clear morning after rain and a polar twilight.
5. Standing rules: no 3D text; one editor at a time.

Everything else (the name, the Mantle, Sarel, Neris, Tirren, the keystone, every line) is Proposed.

## Files

| File | Contents |
| --- | --- |
| `Content/Python/physis_aithra_plan.py` | The world plan: every place, height and path (metres, x north, y east): the Lee, the Rain Road, Lower Aithra, the Spate, the Parting, the Mirror Court and its Cistern, the Theatre of Winds, the Chime Court, the Field of Rods, the Eye (gate, ring, Spire galleries, stairs, lift-stone, Keeper's Room), the Gnomon House and the old steps |
| `Tools/aithra_meshes/kit.py`, `check.py` | Mesh kit (Arche's slots and helpers over the Conclave toolkit, Aithra's wet palette) and validator |
| `Tools/aithra_meshes/land.py` | Terrain (12 tiles), the court's water, the Spate's torrent, the water disc, the sky dome, the rain shells, scatter |
| `Tools/aithra_meshes/structures.py`, `spire.py` | The Cistern Walk, its span and the island, the Anchor and its tine, the ward-wall, the rod and its spark, the Gnomon House's door, the Gnomon, the Core, the keystone; the Spire, its galleries, landings, Crown and vanes, the Bolt, the Eye's floor, the Keeper's Room and door, the lift-stone |
| `Tools/aithra_meshes/figures.py`, `flora.py` | Sarel, the Thunderhead; fern, heather and wet grass |
| `Tools/build_physis_aithra.py`, `build_physis_aithra_weave.py` | Blender entry points: every module's meshes as FBX, height.bin, scatter.json (`Art/Meshes/Aithra`); the block-cut woven meshes `SM_AW_WalkSpan`, `SM_AW_Keystone` |
| `Tools/build_physis_aithra_map.py`, `build_physis_aithra_textures.py` | The pause menu's map art (`Art/UI/T_UI_MapAithra.png`); the flagstone paving's textures (`Art/Textures/Aithra`) |
| `Content/Python/physis_aithra_lore.py` | All text: scans, people, Sarel's voice-stone rows and her rows in the Keeper's Room, the echoes, quests, enemies, tutorials |
| `Content/Python/physis_aithra_tools.py` | `aithra:` operations: textures, materials (the wet looks, `M_AI_Bolt`, `M_AI_Charged`, `M_AI_Storm`, `M_AI_Rain`), weave_materials, import, audio, blueprints, map_art, level, save, scenario, portal; `regrade()` (Kathodos's meshes in their wet twins) |
| `Content/Python/physis_aithra_level.py` | The level build: terrain, water, the storm look (the sky dome, the overcast light, the low sun, lightning, the haze, the rain), scatter, start |
| `Content/Python/physis_aithra_scenario.py` | Gameplay placement (on the Threshold's scenario, loaded a second time under another name), and the Center's current |
| `Tools/blueprint_logic/aithra_logic.py`, `aithra_shared.py` | Blueprint logic: the director (the storm, the sky's opening), the current, travel; Aithra's branches in graphs other levels own (music, load, save world 12, the map page, relics, two Health tanks) |
| `Tools/blueprint_logic/ardent_travel.py` | Still Point travel's table: Aithra is world 12 in WORLDS, ARRIVALS, DIRECTORS and TRIPS |
| `Tools/build_physis_voice.py --aithra` | Divinity's lines and the people's pages (Kokoro) into `Art/Audio/Aithra/Voice` (`Saved/Aithra/run/voice.sh`). It skips wavs that exist: move a changed line's wav aside first |
| `Tools/build_physis_aithra_audio.py` | The music, S_Music_Aithra (a Muse Sounds score), the beds S_Amb_Aithra and S_Amb_Mantle (tag AithraHush), S_Amb_Clear (tag AithraClearSound), and S_Thunder |
| `Saved/Aithra/run/` | Runners: `live.sh` (aithra operations in the open editor), `pie_aithra.py` (Play-in-Editor tests), `voice.sh` |

## Run order

```
PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_aithra.py --dry    # the offline check
blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_aithra.py [-- names | --terrain | --scatter]
blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_aithra_weave.py
python3 Tools/build_physis_aithra_map.py
python3 Tools/build_physis_aithra_textures.py
Saved/Aithra/run/voice.sh                                                # Kokoro, the voices
PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_aithra_audio.py
Saved/Aithra/run/live.sh textures materials weave_materials import audio map_art blueprints level   # the open GUI editor
python3 Tools/blueprint_logic/aithra_logic.py                             # director current physis
python3 Tools/blueprint_logic/aithra_logic.py shared hud relic
Saved/Aithra/run/live.sh scenario portal
# then the travel table: Saved/Ardent/run/dump_stills.py headless (its header gives the command), and
python3 Tools/blueprint_logic/ardent_logic.py travel
```

After a re-import run `import physis_nanite; physis_nanite.apply('/Game/Aithra')` (the builders import with Nanite off).

## Meshes

Conventions are Arche's (`Tools/arche/README.md`). Prefixes: `SM_KT_` terrain, water, the sky and the rain, `SM_KN_`
structures and props, `SM_KP_` figures, `SM_KE_` the Thunderhead, `SM_AW_` woven meshes (block-cut for BP_Weave).
Borrowed, and the bulk of the city: Kathodos's houses, halls, columns, arches, walls, the gate frame and its veil, the
span, the stair, lanterns, benches, urns, basins, obelisks (the voice-stones), crystals, the chime and the cache
(`SM_AN_`, `SM_AV_`), in their wet twins; the Conclave's AL (`SM_CE_`, the Storm Ward), its lattice and vault door;
Hesper's bell (`SM_SN_Bell`) and Unison meshes (worn as the charge, `M_AI_Charged`); Halcyon's stair flight
(`SM_HN_Flight`); the Grove's scanned boulders; the First Ones' figures (`SM_AP_Vigil`, `SM_AP_Serene0`..`2`).

| Mesh | Notes |
| --- | --- |
| `SM_KT_Terrain_<i>_<j>` | Twelve tiles, world metres; the Spate, the Cistern, the theatre and the crags are in them |
| `SM_KT_CourtWater`, `SM_KT_Spate`, `SM_KT_Disc` | The rain standing on the Mirror Court (holes at the Cistern and the Spate); the torrent, world metres (`MI_AI_Torrent`); a 1 m disc of water (puddles, pools, basins) |
| `SM_KT_Sky`, `SM_KT_Rain` | The sky's dome, 1 m (scaled to 30 km; `MI_AI_Storm`; tag AithraSky); the rain's five shells round Physis (`MI_AI_Rain`; tag AithraRain) |
| `SM_KN_Spire`, `SM_KN_Deck`, `SM_KN_Landing`, `SM_KN_LandingMid` (a rail across the open end), `SM_KN_Crown`, `SM_KN_Vane`, `SM_KN_Lift` | The Spire (galleries at 12, 24, 36 and 48 m over the Eye's floor, the needle to 96 m), the Crown's ring and its four vanes (shot only), the lift-stone |
| `SM_KN_EyeFloor`, `SM_KN_Bolt`, `SM_KN_Core` | The Eye's floor and hearth, the Standing Bolt (`M_AI_Bolt`, additive; AithraBolt), the Thunderhead's Core |
| `SM_KN_Keep`, `SM_KN_KeepDoor`, `SM_KN_Keystone` | The Keeper's Room in the ring's north wall; its door (AithraKeep); the Mantle's keystone (woven: `SM_AW_Keystone`) |
| `SM_KN_Anchor`, `SM_KN_Tine`, `SM_KN_Barricade` | An Anchor, its tine (BP_Switch), the Storm Ward's ward-wall (BP_SettleBarrier) |
| `SM_KN_Walk`, `SM_KN_WalkSpan`, `SM_KN_Island` | The Cistern Walk (12 m sections, deck top 3 m up), its last span (woven: `SM_AW_WalkSpan`), the island |
| `SM_KN_Rod`, `SM_KN_RodSpark` | A rod of the field, and the spark at its point (AithraScar) |
| `SM_KN_GnomonDoor`, `SM_KN_Gnomon` | The Gnomon House's door (AithraGnomon); the Gnomon |
| `SM_KP_Sarel` | Sarel (the Vigil's build of Kathodos's `first_one()`, a lamp in her hand). Base pivot |
| `SM_KE_Thunderhead` | The Thunderhead, the boss (BP_TrainingDrone, 140, kind 1) |

## Gameplay pieces

Aithra adds no ability and no gameplay Blueprint besides its director and current: `BP_SettleBarrier` and `BP_LinkNode`
(the Grove's), `BP_Trace` (Halcyon's), `BP_Weave` (Kathodos's), `BP_Unison` (Hesper's, as the charge),
`BP_AbilitySocket` (lattices and sealed vaults), `BP_Platform` (the lift-stone), `BP_Hazard` (the Bolt's hearth),
`BP_Switch` (the tines), `BP_Requirement`. The Chime Anchor's source node needs `,ai_line,` (the ground line read);
the keystone's weave needs `,ai_sarel,` (Sarel has spoken) and gives `,mantle,`.

**`BP_AithraDirector`**: arrival (`,aithra,` `,at_aithra,`, the first quest); every 0.25 s the tags (AithraScar hidden
and AithraBloom shown once `,mantle,` is held; AithraGate with `,ai_gate,`; AithraBolt with `,ai_crown,`; AithraKeep
with `,thunderhead,`; AithraGnomon with `,ai_sky,`), the quests that follow a token, the Eye sighting (`,ai_eye,`), the
Bolt mending the Thunderhead to 140 until the Crown's vanes stop, and the stand-down (every BP_TrainingDrone removed
after the encounters' tokens are given); every 0.1 s the sky's opening over 40 s from the keystone's closing (the
dome's custom primitive data 0, the overcast light from 1.6 to 0.35 lux, the low sun from 0 to 9, MPC_Grove Heal);
lightning every 7 to 19 s until then (the AithraFlash light shown for 0.08 to 0.2 s, the dome's data 1, S_Thunder
0.6 to 2.8 s after); every frame the rain kept on Physis (hidden within the ward ring and once the Mantle opens) and the
link's and the weave's aim. `AithraHush` sounds fade at `,mantle,`, `AithraClearSound` fades in.

**Travel to Aithra**: `BP_AithraCurrent` (token `,trip_i,`, tags `AithraArrival` / `AithraReturn`), in the Center's
sanctum 16 m from the Heartbloom on bearing 247.5 degrees (Need `,kiln,`), and at the Lee. Saves at Aithra hold
`,at_aithra,` and load `L_Aithra`; the save's exact spot is world 12.

## Tokens

`,aithra,` `,at_aithra,` `,vaelun_a,` `,ai_spate,` `,ai_span,` `,ai_clat,` `,ai_anchor1,` `,ai_tfield,` `,ai_tbar,`
`,ai_anchor2,` `,ai_line,` `,ai_anchor3,` `,ai_gate,` `,ai_eye,` `,ai_slat,` `,ai_sfield,` `,ai_sbar,` `,ai_crown,`
`,thunderhead,` `,ai_sarel,` `,mantle,` `,aithra_done,`; side requests `,neris_a,` `,ai_echo1-3,` `,ai_sky,`
`,tirren_a,` `,ai_bell,` `,ai_chime,`; caches `,ai_cache1-5,`; seals `,ai_seal1-2,` `,ai_sealgift1-2,`; augmentations
`,aug_hp17,` (the Gnomon) `,aug_hp18,` (the Thunderhead's Core). Encounter rooms 1201-1299.

## Tests

`Saved/Aithra/run/pie_aithra.py SECTION...` against a running Play-in-Editor (start it with `Saved/Grove/pie/start.sh`).
Back up `Saved/SaveGames/Physis.sav` and `PhysisSettings.sav` first and restore them after: save, load and travel write
them. Sections in play order: arrive spate cistern theatre chimes gate eye spire thunderhead sarel storm here travelto
save load current, aim, and climb (the Spire walked with movement input: start a fresh Play, and run the editor
unthrottled, `-ini:EditorSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False`).

The Spire's flights (`SM_HN_Flight`) are walked on hidden ramps (engine cubes, tag `AithraTraceRamp` on the past flights'
ones, which the director makes solid with their BP_Trace); its lattice and ward-wall stand across lane B's flights.
