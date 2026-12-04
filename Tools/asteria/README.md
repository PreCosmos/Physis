# Asteria, the City of Hidden Stars (level 9, Arche): build contract

Design: GAME_ROADMAP.md, section "Level 9 — Arche: Asteria, the City of Hidden Stars". This file is the contract every
script of the level follows: names, sizes, pivots and the run order. Change it before changing an interface.

## The level in one paragraph

Asteria is a First Ones' city in an old crater on Arche's night side, built round the Orrery, their great observatory.
Eleven years ago Ysel, a Serene star-reader and Caedra's bond, was on the Orrery's roof reading the first human ships'
lights when one of them fired. That same night Caedra, Star-warden of the Vigil, woke the Shroud (an engine as old as the dome): the stars over
Asteria went out, and whoever was looking up was Veiled where they stood. Aeon brings Physis. She reweaves the
Moonbridge and holds a note through the dark at its far end, wakes the three who loved Ysel best (Ithe at the Moon
Pools, Corrah in the Lantern Galleries, Hollin on the Watch Rock), and carries what they remember up the Night Road to
Caedra. The Orrery is hardened: she goes into Caedra's mind, the Night Within (the reading room, the Stair of Lamps, the
roof), fights the Averted until it stops, sits with it through the spoken final stage, and the stars come out.

**2026-11-21: the writing and several set pieces were revised after the author's review; GAME_ROADMAP.md "Level 9", "Rewrite", lists what changed (new meshes `SM_YN_Shroud`, `SM_YN_OrreryDoor0/1`; `M_AS_LampGlow`; tags AsteriaHall; twelve `Veiled Crowd` figures).**

## Author rules (2026-11-19)

1. The level after Morrow is the third First Ones' Great Installation on Arche and the second hardened one (an Inner
   Installation in a Vigil mind). **No new ability**: every lock is one learned elsewhere (Reweave, Dissonance, Sit With).
2. **Look: realistic, night.** Moonlight and starlight; the level's own lights carry the scene. Four lights: the Serene's
   lamps ice blue, the Umbra (the Shroud's forced dark) violet in black, the AL's red, Sit With's ember rose. When the
   Averted is sat with the stars come out.
3. Standing rules: no 3D text; one editor at a time.

## Files

| File | Contents |
| --- | --- |
| `Content/Python/physis_asteria_plan.py` | The world plan: every place, height and path, the Rift, the pools, the rock and its stair, the Night Within's rooms (metres, x north, y east) |
| `Tools/asteria_meshes/kit.py`, `check.py` | Mesh kit (Arche's slots and palette, Asteria's night palette); validator and previewer (`--preview` to `Saved/Asteria/preview`) |
| `Tools/asteria_meshes/land.py` | Terrain (crater basin, the Rift and its ramp, the Moon Pools and the island, the Watch Rock and its stair band), the pool sheet, the sky dome, scatter (Kathodos's houses, columns, lanterns, crystals; boulders, grass) |
| `Tools/asteria_meshes/structures.py` | The Orrery (with the Shroud's vanes), the reading room, the Stair of Lamps (two lengths), the island, the walk, Ysel's telescope and chart, the dark door, Wend's lens, a star-stone |
| `Tools/asteria_meshes/figures.py` | The Veiled (four First Ones built with Kathodos's `first_one()`), Caedra in person, the Umbra-shapes (Unseeing, Mourner), the Averted (fighting) and the kneeling Averted |
| `Tools/build_physis_asteria.py` | Blender entry point: every module's meshes as FBX, height.bin, scatter.json (`Art/Meshes/Asteria`) |
| `Tools/build_physis_asteria_map.py` | The pause menu's map art (`Art/UI/T_UI_MapAsteria.png`) |
| `Content/Python/physis_asteria_lore.py` | All text: scans, people, the Veiled, the Night Within's memories, the spoken stage, quests, enemies, tutorials |
| `Content/Python/physis_asteria_tools.py` | `asteria:` operations: materials (Arche's graded for night, `M_AS_Umbra`, `M_AS_Veiled`, `M_AS_Sky`), import, audio, blueprints, map_art, level, scenario, portal |
| `Content/Python/physis_asteria_level.py` | The level build: terrain, pools, the sky dome and the moon, the night look (fixed exposure), scatter, start |
| `Content/Python/physis_asteria_scenario.py` | Gameplay placement (on Arche's scenario, on the Grove's), the Night Within, and the Center's current |
| `Tools/blueprint_logic/asteria_logic.py`, `asteria_shared.py` | Blueprint logic: the director (the way in and out, the stars), the current, travel; Asteria's branches in graphs other levels own (fidelity, music, load, save world 9, the map page, relics) |
| `Tools/build_physis_voice.py --asteria` | Divinity's lines, the people's pages, the Veiled's words and Caedra's stage lines (Kokoro) into `Art/Audio/Asteria/Voice` (`Saved/Asteria/run/voice.sh`) |
| `Tools/build_physis_asteria_audio.py` | The music, S_Music_Asteria (a Muse Sounds score in E minor turning to E major: the counting), the beds S_Amb_Asteria, S_Amb_Shroud (tag AsteriaHush), S_Amb_Pools, S_Amb_Within, and S_Inner |

## Run order

```
python3 Tools/asteria_meshes/check.py land structures figures
blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_asteria.py [-- names | --terrain | --scatter]
python3 Tools/build_physis_asteria_map.py
Saved/Asteria/run/voice.sh                                              # Kokoro, the voices
PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_asteria_audio.py
Saved/Asteria/run/live.sh materials import map_art blueprints level audio   # the open GUI editor (import needs it)
python3 Tools/blueprint_logic/asteria_logic.py                         # director current physis
python3 Tools/blueprint_logic/asteria_logic.py shared hud relic
Saved/Asteria/run/live.sh scenario portal
```

## Meshes

Conventions are Arche's (`Tools/arche/README.md`). Prefixes: `SM_YT_` terrain, pools and the sky, `SM_YN_` structures,
props and the Night Within's rooms, `SM_YE_` the Umbra-shapes and the Averted, `SM_YP_` the Veiled. Kathodos's meshes
(`SM_AN_`, `SM_AV_`, the animals, the Span and the grand stair the Moonbridge and the Sky Stair are rewoven from) and
Hesper's Unison meshes (`SM_SN_Unison`, `SM_SN_Shell`, worn here in `M_AS_Umbra`) are borrowed.

| Mesh | Size (x by y by z) | Notes |
| --- | --- | --- |
| `SM_YN_Orrery` | 22.8 x 22.8 x 46 | The observatory: drum, door on its front (+x; placed yaw 180), gallery, dome frame, armillary, the Shroud's eight vanes. Complex collision |
| `SM_YN_Study` | 14.8 x 12.8 x 3.9 | The reading room. **Pivot: the floor's middle**; doorway in the +x wall |
| `SM_YN_Gallery0`, `SM_YN_Gallery1` | 8 x 5.4 x 3.7 | A length of the Stair of Lamps (Gallery1 holds Ysel's lit lamp). Pivot: the floor's middle |
| `SM_YN_Island` | 20 across, 8 deep | Ground standing in the dark, scaled per room. Pivot: its top's middle |
| `SM_YN_Walk` | 10 x 2.4 | A walk of stone slabs. Pivot at the deck's top centre |
| `SM_YN_UmbraDoor` | 0.8 x 2.2 x 2.6 | The dark in a doorway of the Night Within; tags AsteriaRoom1, AsteriaRoom2. Box collision |
| `SM_YN_Scope`, `SM_YN_Chart` | 3.2 m tall; 1.4 x 1 | Ysel's telescope and star chart (memories) |
| `SM_YP_Veiled0`..`3` | 2.1 to 2.4 m | Ithe, Corrah, Hollin, Caedra; every slot but the light wears `M_AS_Veiled` (custom primitive data 0) |
| `SM_YP_Caedra` | 2.35 m | Caedra in person (the same build, Asteria's ordinary materials) |
| `SM_YP_Averted` | 6 m | The Averted kneeling; rests on z 0; `M_AS_Veiled` on its body |
| `SM_YE_Unseeing`, `SM_YE_Mourner`, `SM_YE_Averted` | 2.2, 3.6, 9 m tall | 'centre' pivot (they hover); `MI_AS_UmbraBody` |
| `SM_YT_Sky` | 1 m radius, faces inward | The night sky's dome, scaled to 30 km, `MI_AS_Sky`; tag AsteriaSky |

## Gameplay pieces

Asteria adds no ability and no gameplay Blueprint besides its director and current. It places other levels' pieces:
`BP_Weave` (the Moonbridge and the Sky Stair for good; the Moon Pools' three causeway slabs restless, 12 s each),
`BP_Unison` (the dark: across the Moonbridge's far end, the Galleries' eight ways, the Night Road four times; shells
round the Hall of Charts' star-stones; all hidden once `,averted,` is held), `BP_Stilled` (the Veiled, the memories,
the kneeling Averted's spoken stage, 13 pages, each as long as its recording or its reading: `BP_Stilled.Times`, about 116 s) and `BP_SitWith`.

**`BP_AsteriaDirector`**: arrival (`,asteria,` `,at_asteria,`, the first quest, Divinity's line once); every 0.25 s the
tags (AsteriaScar hidden and AsteriaBloom shown once `,averted,` is held; AsteriaRoom1-2 with `,as_room1-2,`; AsteriaWay
shown with `,as_room3,`), the quests that follow a token, and the way in and out: with `,as_inner,` she is taken to the
TargetPoint AsteriaInner (`,as_in,`), with `,averted,` back out to AsteriaCourt (`,as_out,`, and `StarsAt`); below
plan.INNER_KILL_Z, or west of x 1000 m, while inside she is put back in the reading room. Every 0.1 s the stars (the
dome tagged AsteriaSky, custom primitive data 0) and the moon (tag AsteriaMoon, 1.1 to 1.6 lux) over 30 s after
`StarsAt`; `AsteriaHush` sounds fade once the Averted is sat with (`grove_logic.hush`).

**Travel**: `BP_AsteriaCurrent` (token `,trip_y,`, tags `AsteriaArrival` / `AsteriaReturn`), in the Center's sanctum 16 m
south-west of the Heartbloom (Need `,unrisen,`) and at the Moon Gate. Saves on Asteria hold `,at_asteria,` and load
`L_Asteria`; the save's exact spot is world 9.

**Tested in Play-in-Editor**: see GAME_ROADMAP.md, Level 9, "Status".
