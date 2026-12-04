# Ardent, the Burning Plain (level 11): build contract

Design: GAME_ROADMAP.md, section "Level 11 — Earth: Ardent, the Burning Plain". This file is the contract every script
of the level follows: names, sizes, pivots and the run order. Change it before changing an interface.

## The level in one paragraph

Ardent is a basin in Earth's south at noon: a dry lake (the White Pan), a company town, and at the north end the Kiln,
a solar furnace of the Just. A field of mirrors puts the sun on the top of a tower, the tower sends it down as a beam
into the Forge, and the Forge presses the ground's Divinity into cells. For fifty years three Draws have pulled that
Divinity up, and the lake went with it. The Kiln never stood down: its last order was to keep making cells, and the
only command that could countermand it left its chair empty at the table. Commodore Marr asks Physis to stop it. She
crosses the Rent, closes the three Draws (the Pan, the Quarry, the Rail Yard), passes the failed gate, climbs the tower
to stop the Crown's four drives, fights the Crucible in the Forge, and sits with Superintendent Calder at the master
lever until he lets go. The Kiln stops, every machine of the Kiln Guard stands down, water wells up through the salt,
and Physis gains **Still Point travel**.

## Author rules (2026-11-20)

1. The level opens **Act 4, the Dismantling**, on **Earth**: a Just installation that never stood down.
2. Its shape is a **Great Installation**: a full dungeon, about 45 to 60 minutes, with a boss that is fought (the
   Crucible).
3. The gain is **Still Point travel**: from the pause menu's map, travel to any Still Point she has reached, on any
   world.
4. **Look: realistic, harsh noon.** A high white sun, dust and heat haze, short hard shadows. Offered against storm and
   snowfall.
5. Standing rules: no 3D text; one editor at a time (the editor is shared with other sessions: ask before restarting it
   or switching its map).

Everything else (the name, the Kiln, Calder, Tally, the lake, every line, Calder's look) is Proposed.

## Files

| File | Contents |
| --- | --- |
| `Content/Python/physis_ardent_plan.py` | The world plan: every place, height and path (metres, x north, y east): the Pump House, the Salt Road, the town, the Rent, the Junction, the White Pan and its sinkhole, the Quarry, the Rail Yard, the Mirror Field (heliostat normals for the sun), the Kiln (gate, Forge, tower decks, stairs, lift, control room), the Boathouse and the old shore |
| `Tools/ardent_meshes/kit.py`, `check.py` | Mesh kit (Arche's slots and helpers over the Conclave toolkit, Ardent's palette) and validator |
| `Tools/ardent_meshes/land.py` | Terrain (12 tiles), the brine and the Pan's water, scatter |
| `Tools/ardent_meshes/structures.py`, `kiln.py` | The town, the station, the Draws, the shed and well, the pier; the Kiln: gate, walls, Forge, tower and decks, Crown and drives, lift, control room and console, the beam |
| `Tools/ardent_meshes/figures.py`, `flora.py` | Tally, the Crucible; scrub and tufts |
| `Tools/build_physis_ardent.py`, `build_physis_ardent_weave.py` | Blender entry points: every module's meshes as FBX, height.bin, scatter.json (`Art/Meshes/Ardent`); the block-cut woven meshes `SM_AW_RoadDeck`, `SM_AW_QuarryStair` |
| `Tools/build_physis_ardent_map.py`, `build_physis_ardent_textures.py` | The pause menu's map art (`Art/UI/T_UI_MapArdent.png`); the salt's textures (`Art/Textures/Ardent`) |
| `Content/Python/physis_ardent_lore.py` | All text: scans, people, Calder's loudspeaker rows, his stage (STAGE), the echoes, quests, enemies, tutorials, the travel page's words |
| `Content/Python/physis_ardent_tools.py` | `ardent:` operations: textures, materials (`M_AD_Beam`, `M_AD_Forced`), weave_materials, import, audio, blueprints, map_art, level, save, scenario, portal |
| `Content/Python/physis_ardent_level.py` | The level build: terrain, the noon look (sun, dusty atmosphere, haze, fixed exposure), water, scatter, start |
| `Content/Python/physis_ardent_scenario.py` | Gameplay placement (on the Threshold's scenario, loaded a second time under another name), Calder's stage and its Times, the Center's current |
| `Tools/blueprint_logic/ardent_logic.py`, `ardent_shared.py`, `ardent_travel.py` | Blueprint logic: the director, the current, travel; Ardent's branches in graphs other levels own (music, load, save world 11, the map page, relics, two Health tanks); Still Point travel |
| `Tools/build_physis_voice.py --ardent` | Divinity's lines, the people's pages and Calder's stage (Kokoro) into `Art/Audio/Ardent/Voice` (`Saved/Ardent/run/voice.sh`). It skips wavs that exist: move a changed line's wav aside first |
| `Tools/build_physis_ardent_audio.py` | The music, S_Music_Ardent (a Muse Sounds score), the beds S_Amb_Ardent, S_Amb_Kiln (tag ArdentHush), S_Amb_Water (tag ArdentWaterSound) |
| `Content/Python/physis_earth_people.py` | Calder's MetaHuman entry (with Marr, Edda, Corin and Maren): `/Game/Conclave/People/Calder/BP_Calder` |
| `Saved/Ardent/run/` | Runners: `live.sh` (ardent operations in the open editor), `pie_ardent.py` (Play-in-Editor tests), `voice.sh`, `dump_stills.py` (the travel table's source) |

## Run order

```
PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/ardent_meshes/check.py land structures kiln figures flora
blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_ardent.py [-- names | --terrain | --scatter]
blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_ardent_weave.py
python3 Tools/build_physis_ardent_map.py
python3 Tools/build_physis_ardent_textures.py
Saved/Ardent/run/voice.sh                                                # Kokoro, the voices
PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_ardent_audio.py
Saved/Ardent/run/live.sh textures materials shade_materials weave_materials import map_art blueprints level audio   # the open GUI editor
python3 Tools/blueprint_logic/ardent_logic.py                             # director current physis
python3 Tools/blueprint_logic/ardent_logic.py shared hud relic music tanks
Saved/Ardent/run/live.sh scenario portal
# then the travel table, from the placed Still Points: Saved/Ardent/run/dump_stills.py headless (its header gives the
# command), and
python3 Tools/blueprint_logic/ardent_logic.py travel
Saved/Earth/run/op.sh wear:L_Ardent                                       # Calder's look on his two rows (once he is built)
```

The travel table is baked from every level's Still Points. After one moves, run `Saved/Ardent/run/dump_stills.py`
headless (its header gives the command), then `ardent_logic.py travel`. A new level first adds itself to the tables that
name the worlds, by hand: `dump_stills.py`'s LEVELS, and `ardent_travel.py`'s WORLDS (number, level, name, visit token,
`,at_` token, map art), ARRIVALS, DIRECTORS and TRIPS (Aithra did, as world 12).

## Meshes

Conventions are Arche's (`Tools/arche/README.md`). Prefixes: `SM_DT_` terrain, the brine and the Pan's water, `SM_DN_`
the Works, the town and props, `SM_DP_` figures, `SM_DE_` the Crucible, `SM_AW_` woven meshes (block-cut for
BP_Weave). Borrowed: the Grove's Hedge machines (`SM_GE_`, the Kiln Guard) and scans (`SM_GS_` stumps, logs, barrels,
barriers, jerrycans, cars), the Conclave's lattice and vault door (`SM_CN_Lattice`, `SM_CN_VaultDoor`), Halcyon's echoes
(`SM_HP_Echo0`..`2`), Hesper's Unison meshes (worn as the forced field, `M_AD_Forced`), and the Threshold's lookup for
the rest.

| Mesh | Notes |
| --- | --- |
| `SM_DT_Terrain_<i>_<j>` | Twelve tiles, world metres; the Rent, the sinkhole, the quarry and the basin's rim are in them |
| `SM_DT_Brine`, `SM_DT_PanWater` | The sinkhole's brine (ArdentScar); the Pan's water, a hole at the sinkhole (ArdentWater: the director raises it 38 cm over 30 s) |
| `SM_DN_Tower`, `SM_DN_Deck`, `SM_DN_Crown`, `SM_DN_Drive`, `SM_DN_Lift` | The tower (decks at 12, 24, 36 and 48 m over the Forge floor), the Crown's mirror and its four drives (shot only), the lift |
| `SM_DN_Forge`, `SM_DN_Beam`, `SM_DN_Heart` | The Forge's pit, the beam (`M_AD_Beam`, additive; ArdentBeam), the Crucible's Heart |
| `SM_DN_Control`, `SM_DN_ControlDoor`, `SM_DN_Console` | The control room in the Works' north wall; its door (ArdentControl); the master console with its lever and Calder's worn chair (operator's side +x) |
| `SM_DN_HelioMirror`, `SM_DN_HelioPost` | A heliostat: mirror and post; the field's mirrors are aimed at the Crown (ArdentScar) or stowed flat (ArdentBloom) |
| `SM_DN_DrawHead`, `SM_DN_Valve`, `SM_DN_Barricade` | A Draw's head, its valve (BP_Switch), the Kiln Guard's barricade (BP_SettleBarrier) |
| `SM_DN_Pier`, `SM_DN_PierSpan` | The old pier; its last span, standing only in the past (BP_Trace; it has collision, so it bears her while read) |
| `SM_AW_RoadDeck`, `SM_AW_QuarryStair` | The Salt Road's deck across the Rent and the conveyor's stair, rewoven (BP_Weave) |
| `SM_DP_Tally` | Tally, the loader (mechanoid). Base pivot |
| `SM_DE_Crucible` | The Crucible, the boss (BP_TrainingDrone, 140, kind 1) |

## Gameplay pieces

Ardent adds no ability and no gameplay Blueprint besides its director and current: `BP_SettleBarrier` and
`BP_LinkNode` (the Grove's), `BP_Trace` (Halcyon's), `BP_Weave` (Kathodos's), `BP_Unison` (Hesper's, as the forced
field), `BP_AbilitySocket` (lattices and sealed vaults), `BP_Stilled` (Calder's stage), `BP_Platform` (the lift),
`BP_Hazard` (the beam's pit), `BP_Switch` (the valves), `BP_Requirement`. Every lock stands where it closes the way
and, where a sight line could go round it, the next piece needs its token as well: the tower's barricade and lattice
stand across lane B's flights below the first and third decks, the past flights above need `,ad_tbar,` and the knot
`,ad_tlat,`; the shed's lattices close its ends; the waybill lies on the signal box's veranda behind lattices on three
sides, beyond a relic's 1.7 m reach. Every tower flight (Halcyon's `SM_HN_Flight`, whose thin open treads the capsule
cannot climb) carries a hidden ramp along its treads' nosings, an engine cube 9.5 x 2.3 x 0.1 m pitched 36.87 degrees;
a past flight's ramp is attached to its BP_Trace (movable, tag ArdentTraceRamp) and the director makes it solid only
while the flight is. The deck landings (`SM_DN_Landing`) are railed on their outer side and north end; the mid
landings (`SM_DN_LandingMid`) on both sides and the south end, open only where the flights connect. The quarry's two stairs stand in slots land.py cuts on their bearing
(`plan.QUARRY_STAIR_*`), and the haul road's head stops `plan.HAUL_HEAD_DROP` under the rim. Carried flow (Resonance Link) reaches a node's
`Reach` (30 m by default; the Yard's source and relay are set to 50 and 55 m). Calder's stage has one page a line;
`stage_times()` in the scenario writes BP_Stilled.Times from the voice files (a voiced page lasts its recording and half
a second, a narration page its reading at three words a second and one more, never less than STAGE_STEP), so re-voice
before placing.

**`BP_ArdentDirector`**: arrival (`,ardent,` `,at_ardent,`, the first quest); every 0.25 s the tags (ArdentScar hidden
and ArdentBloom shown once `,kiln,` is held; ArdentGate with `,ad_gate,`; ArdentBeam with `,ad_crown,`; ArdentControl
with `,crucible,`; ArdentLake with `,ad_lake,`), the quests that follow a token, the Forge sighting (`,ad_forge,`), the
beam mending the Crucible to 140 until the Crown's drives stop, `,travel,` with `,kiln,`, and the stand-down (every
BP_TrainingDrone removed after the encounters' tokens are given); every 0.1 s the Pan's water; every frame the link's
and the weave's aim (the aimed knot or weave swells). `ArdentHush` sounds fade at `,kiln,`, `ArdentWaterSound` fades in.

**Travel to Ardent**: `BP_ArdentCurrent` (token `,trip_d,`, tags `ArdentArrival` / `ArdentReturn`), in the Center's
sanctum 16 m from the Heartbloom on bearing 157.5 degrees (Need `,reckoning,`), and at the Pump House. Saves at Ardent
hold `,at_ardent,` and load `L_Ardent`; the save's exact spot is world 11.

## Still Point travel (`ardent_travel.py`)

Held with `,travel,` (given when the Kiln stops). A Still Point's old token `,sp_<x>_<y>,` names no level, and the later
levels share one layout (84 Still Points, 56 tokens), so every checkpoint now also records `,spw<world>_<x>_<y>,`. For
older saves a Still Point counts as reached when its old token names no other level's, or when it is a level's arrival
and the level has been visited. The table (82 entries; the Morning and the Night Within are inner spaces and left out)
is baked into `PhysisStillTravel`'s graph. The pause menu's Map tab lists the reached Still Points of every world (ten
rows at a time, Up and Down choose, confirm twice within 4 s of real time), rings the chosen one on its own world's map,
and travels: on the same world she is moved at once; elsewhere every `,at_` and trip token is stripped, the
destination's `,at_` given, the checkpoint set there, the game saved and the level opened. Refused inside an inner
space or while dead.

## Tokens

`,ardent,` `,at_ardent,` `,marr_a,` `,ad_rent,` `,ad_panbar,` `,ad_draw1,` `,ad_qfield,` `,ad_draw2,` `,ad_qstair,`
`,ad_shed,` `,ad_draw3,` `,ad_gate,` `,ad_forge,` `,ad_tbar,` `,ad_tlat,` `,ad_tfield,` `,ad_crown,` `,crucible,`
`,kiln,` `,travel,` `,ardent_done,`; side requests `,petra_a,` `,ad_echo1-3,` `,ad_lake,` `,tally_a,` `,ad_signal,`
`,ad_waybill,`; caches `,ad_cache1-5,`; seals `,ad_seal1-2,` `,ad_sealgift1-2,`; augmentations `,aug_hp15,` (the
Regatta Bell) `,aug_hp16,` (the Crucible's Heart); world-qualified Still Points `,spw<world>_<x>_<y>,`. Encounter rooms
1101-1199.

## Tests

`Saved/Ardent/run/pie_ardent.py SECTION...` against a running Play-in-Editor (start it with `Saved/Grove/pie/start.sh`
at low settings, `Saved/Halcyon/run/lowfx2.py`; put them back with `restorefx2.py`). Back up
`Saved/SaveGames/Physis.sav` and `PhysisSettings.sav` first and restore them after: save, load and travel write them.
Sections in play order: arrive rent pan quarry yard gate forge tower crucible calder map here travelto save load
current, and aim. Real walking (`walk(dx, dy, seconds)` feeds movement input every frame; run the editor unthrottled,
`UE_ARGS=-ini:EditorSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False`):
climb (the tower from its foot, lock by lock), landings (the rails at the landings' ends), walkquarry, walkyard; run walkyard before yard, which opens the shed.
