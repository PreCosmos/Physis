# Eschatia, the Far Terraces (level 14): build contract

Design: GAME_ROADMAP.md, section "Level 14 — Arche: Eschatia, the Far Terraces". This file is the contract every script
of the level follows: names, sizes, pivots and the run order. Change it before changing an interface. The pipeline is
Fallow's (level 13), cloned: read `Tools/fallow/README.md` and `Tools/aithra/README.md` for anything not restated here.
Numbers live in `Content/Python/physis_eschatia_plan.py` (already written; x north, y east, metres).

## The level in one paragraph

Eschatia ("the far edge") is the Vigil's oldest ground on Arche: a mountain cut into five terraces under Arche's rings.
At the Threshold Physis offered both peoples eternity: a consciousness carried by Divinity does not end. Most said yes.
Nineteen of the Vigil said no and went up to Eschatia under **Serith**, the one who leads the Vigil (the empty chair at
the Threshold). Serith gave the word for the strike of 2301. Her reasons can be followed: someone who did what she did
has no right to be kept for ever, and an eternity given by Physis is an eternity in Physis's keeping, so someone must
stand outside it, or nobody is left who could tell her no. So that they cannot be carried, the remnant raised **the
Pale**: an engine that holds Divinity's current out of the mountain. Under it everything that grew on the terraces has
gone to crystal, and it is taking the gardens of the Serene who live at the mountain's foot (they said yes). Vaelun
went up before Physis and was walked back down. Unlike Roth, Serith hides behind nothing: she meets Physis at the head
of the First Rise and on every terrace, in person, and treats her as a guest. She will not open the mountain's unmade
ways for her and will not stand **the Watch** (the Vigil's AL) down: that would be saying yes in small pieces. Physis
climbs the four Rises of the Long Stair. At the summit, **the Watch**, Serith sits with her, and the sitting is turned
round: Serith asks the questions (who watches you?), and Physis has no answer. Serith gives no leave and promises no
hindrance. Physis fights **the Warder** in the Keystone Court and turns the Keystone; then she comes down the mountain
and, in any order, draws in the Pale's three **Bounds** (the Stack, the Tarn, the Hanging Bound). At the Closing Stone
on the Watch she weaves the Pale small: it now holds the summit and nothing else. The terraces come back to life from
crystal; the Serene's gardens are theirs again; the nineteen keep their no inside a boundary she measured. Serith:
"You have left us room to say no in. Remember that it was you who measured it." The Weight is not this level's.

## Author rules (2026-11-25)

1. Level 14 is **Arche: the Vigil's holdout**, the book's second, mirroring Fallow. A Great Installation with a fought
   boss. **No new ability**; The Weight stays for level 15, where both holdouts are met.
2. The Vigil's leader is named **Serith** (roadmap decision 6).
3. **Look: under a ringed sky at twilight**: realistic but plainly not Earth; Arche's rings and a moon across a violet
   twilight, crystal terraces catching the last light.
4. **As dense as Fallow or denser** (Fallow: 164,000 instances), accepting a frame rate in the 20s for now.
5. Standing rules: no 3D text; one editor at a time (never a windowless editor beside the GUI one); every enemy has the
   five telegraphed moves (they come with `BP_TrainingDrone`); each elite and boss asks for one fixed ability with its
   own Logbook entry (`ability_guards.py` PLAN): **Watch Reaver: Resonance Link; Watch Siegeframe: Dissonance; The
   Warder: Trace Reading**. On Arche unwoven stone never lies as rubble; tablets, seedstones, pedestals, steles and
   step slabs are gameplay, not dressing. Humans never fired the war's first shot (the First Ones struck in 2301).

Everything else (the name Eschatia, the Pale, Serith's reasons, Ione, every line) is Proposed.

## Names

| What | Value |
| --- | --- |
| Level, assets | `/Game/Levels/L_Eschatia`, `/Game/Eschatia` (`Meshes`, `Materials`, `Textures`, `Audio`, `Audio/Voice`) |
| Art sources | `Art/Meshes/Eschatia`, `Art/Audio/Eschatia`, `Art/Textures/Eschatia`, `Art/UI/T_UI_MapEschatia.png` |
| Mesh prefixes | `SM_ZT_` terrain; `SM_ZN_` structures and props; `SM_ZP_` figures; `SM_ZE_` the Warder; `SM_ZV_` Eschatia's own plants, crystals and floating stones; `SM_AW_` woven (block-cut for BP_Weave: `SM_AW_Bridge`, `SM_AW_Closestone`, in `/Game/Eschatia/Meshes`) |
| Materials, textures | `MI_ES_*`, `M_ES_*`, `T_ES_*` |
| Outliner folders | `Eschatia` (level build), `EschatiaScene` (scenario), `EschatiaDressing` (dressing pass) |
| Tokens | `,es_*,`; rooms 1401-1499; world 14; trip `,trip_e,` |
| Blueprints | `BP_EschatiaDirector`, `BP_EschatiaCurrent` |
| Center current | bearing 292.5 (west-north-west), 16 m from the Heartbloom, Need `,cipher,`; return 11 m out |
| Tags | `EschatiaArrival` / `EschatiaReturn` (TargetPoints); `EschatiaScar` (hidden once `,pale,`: the Watch's violet and the Pale's bone-white lights, its tone); `EschatiaBloom` (shown then: the small Pale, the living lights); `EschatiaPale` (the great dome, hidden then); `EschatiaVeil` (the Keystone Court's veil, hidden at `,es_asked,`); `EschatiaTally` (the Tally House's door, hidden at `,es_record,`); `EschatiaWarder` (the boss); `EschatiaMotes` (the seed-lights' shells: kept on Physis, shown once `,pale,`); `EschatiaHush` (sounds faded at `,pale,`), `EschatiaClearSound` (faded in then); `EschatiaGlow` (the after-glow's key light), `EschatiaRing` (the rings' light) |
| Runner, tests | `Saved/Eschatia/run/live.sh OP...`, `pie_eschatia.py`, `voice.sh`, `fps.sh`, `shot.sh` |
| Health | `,aug_hp21,` (the Count, in the Tally House), `,aug_hp22,` (the Warder's Sigil) |

## Places and locks

Five terraces (`plan.TERRACE_Z` 22, 38, 54, 70, 86 m), 16 m apart on cliffs no one can walk (`plan.RISE_X`). The Long
Stair's ramp climbs each Rise at `plan.RAMP_Y[k]`: an embankment up to the Shelf (6 m up, level for 16 m), then a
cutting through the cliff (8 m floor, walls to 8 m). A lock stands in the cutting or is a Cleft in the Shelf, so it
cannot be walked round. `plan.floor_z(x, y)` is the designed ground.

| Place | Locks, in order | Tokens |
| --- | --- | --- |
| Rise 1, the Pale's Edge (the map's barrier) | **Dissonance**: the Pale stands across the cutting (BP_Unison shell wide enough to fill it) | `,es_edge,`; the director gives `,es_t1,` when she first stands on terrace 1 |
| Rise 2 | **Trace Reading**: the Cleft; the bridge stands only in the past (`SM_ZN_Bridge`, `,es_walk,` on first reading) | `,es_t2,` (director) |
| Rise 3 | **Resonance Link**: the Cleft; a knot over the cutting's mouth (she lands on its lip) | `,es_t3,` (director) |
| Rise 4, the Watch's gate | **Settle**: the Watch's ward-wall across the cutting (`,es_gbar,`); then **Light Step**: a lattice (`,es_glat,`) | `,es_t4,` (director) |
| The Watch | BP_Stilled stage at Serith's seat (shown at `,es_t4,`): **Sit With**; Serith's questions; the last line gives `,es_asked,`. Key `lore.STAGE_KEY` ('Watchseat') | `,es_asked,`: the Keystone Court's veil lifts |
| The Keystone Court | The Warder (140, kind 1, guard Trace Reading); then the Keystone's dial (BP_Switch, Need `,warder,`) | `,warder,`, `,es_key,`: the Bounds answer; the four lifts run |
| Bound 3, the Stack (terrace 3, reached from the Watch's rim) | **Trace Reading**: the bridge from the rim to the Stack stands only in the past (Need `,es_key,`, `,es_b3walk,`); **Light Step**: a lattice across the Stack's top (`,es_b3lat,`); **Resonance Link**: the Bound's hold (source, Need `,es_b3lat,`) carried to the hanging stone (relay) and into the Ringstone (socket) | `,es_bound3,` |
| Bound 2, the Tarn (terrace 2) | **Reweave**: the walk from the east rim to the islet (`SM_AW_Bridge`, Need `,es_key,`, `,es_cause,`); **Settle**: the Watch's ward-wall on the islet (`,es_b2wall,`); the dial (Need `,es_b2wall,`) | `,es_bound2,` |
| Bound 1, the Hanging Bound (terrace 1) | **Resonance Link**: a knot over the stepping stone, a second over the hanging stone (Need `,es_key,`), and a knot on the ground to come back down; **Dissonance**: the Bound sealed in the Pale (shell, `,es_b1field,`); the dial (Need `,es_b1field,`) | `,es_bound1,` |
| All three | BP_Requirement | `,es_drawn,` |
| The Closing Stone (the Watch) | **Reweave** (`SM_AW_Closestone`, Need `,es_drawn,`) | `,pale,`: the level's one change |
| End | Aeon at the Landing | `,eschatia_done,` |

Serith in person: `SerithEdge` (terrace 1, shown at `,es_edge,`, hidden at `,es_t2,`), `SerithTarn` (terrace 2,
`,es_t2,` to `,es_t3,`), `SerithHigh` (terrace 3, `,es_t3,` to `,es_t4,`), the stage, `SerithLeave` (at her seat,
`,es_asked,` to `,pale,`: "I will not give you leave, and I will not raise the Watch against you"), `SerithAfter`
(shown at `,pale,`).

Side: Vaelun's request `,vaelun_e,` → three echoes `,es_echo1,` `,es_echo2,` `,es_echo3,` (Trace Reading: the Vigil's
council in 2301, Serith giving the word, eleven lights going out) → `,es_record,` opens the Tally House (Health
`,aug_hp21,`, the Count); a Watch Siegeframe walks the Old Steps (avoidable, `,es_siege,`). Ione's request `,ione_e,`
→ the bower's lattice `,es_bower,` → the song bowl `,es_bowl,` → `,es_sung,` (the director, once `,pale,` and
IoneThanks met). Caches `,es_cache1,`..`,es_cache5,`; sealed vaults `,es_seal1,` `,es_seal2,` (`,es_sealgift1,`
`,es_sealgift2,`); Health `,aug_hp22,` (the Warder's Sigil). Encounters: `,es_g1,` (1401, the First Rise's head)
`,es_g2,` (1411) `,es_g3,` (1421) `,es_g4,` (1431, the Watch's gate) `,es_gb1,` (1441) `,es_gb2,` (1451) `,es_gb3,`
(1461) `,warder,` (1471) `,es_siege,` (1481). Quest latches `,es_q_*,`; `,eschatia_seen,`; `,es_currenthint,`.

## Meshes (Blender, `Tools/eschatia_meshes`; conventions are Arche's and Fallow's)

Borrowed, not rebuilt: Arche's kit (`SM_AN_*`: Wall 1.6 x 12 x 9, Arch, GateFrame, Column, ColumnBroken, Hall, House0/1,
Lantern, Basin, Bench, Obelisk, Urn, Causeway 9 x 3.4 x 1 as the lift heads, Cache, VaultDoor), Arche's crystals
(`SM_AV_Crystal0-2`, `SM_AV_CrystalGreat`), Hesper's (`SM_SN_Pylon`, `Parapet`, `Spire`, `Bell`, `Shell`), Asteria's
(`SM_YN_Gallery0/1`, `Study`, `Island`, `StarStone`, `SM_YP_Veiled0-3`, `SM_YP_Caedra`), Aithra's (`SM_KN_Barricade`: the
ward-wall; `SM_KN_Lift`; `SM_KN_Island`; `SM_KT_Sky`: the sky dome; `SM_KT_Disc`: water), Fallow's `SM_FT_Petals` (the
seed-lights' shells), the figures `SM_AP_Aeon`, `SM_AP_Vigil`, `SM_AP_Serene0-2`, the Conclave's AL (`SM_CE_*`, the
Watch), lattice and flowers, the Grove's plants (`SM_GV_*`) and scans (`SM_GS_*`).

| Mesh | Notes |
| --- | --- |
| `SM_ZT_Terrain_<i>_<j>` | Twelve tiles, world metres, from `plan.floor_z` plus pads, a little unevenness (none on ramps, shelves, bays, pads, within 3 m of a lip) and the crags beyond the rim. **Every lip is a grid line**: the vertex on a Shelf's end, a Cleft's lips, a bay's back wall and the cutting's sides stands at the upper height, its neighbour at the lower. Vertex colour R living turf, G trodden earth, B scree, A 1 − charged (`plan.CHARGED`); uv u the Long Stair's flags, v court paving (the Watch, the Keystone Court, the Tarn's rim). Cliffs and crags take the rock layer by slope |
| `SM_ZN_Bridge` | The First Ones' footbridge: 16 m along x, 2.4 m wide, low parapets (0.9 m), pale stone with a crystal keel beneath. **Pivot at the deck's top centre**, 'any' (BP_Trace and BP_Weave: needs collision; a flat walkable deck from end to end). Woven twin `SM_AW_Bridge` |
| `SM_ZN_Closestone` | The Closing Stone: a standing ring of stone 6 m across in a yoke, on a plinth 4 m square, 7 m tall, the ring's opening along x; base pivot. It stands unwoven until the end. Woven twin `SM_AW_Closestone` (about 90 blocks) |
| `SM_ZN_Hanging`, `SM_ZN_StepStone` | Stones the Vigil hung in the air: a flat top (radius 6 m; 3 m), 7 m (4 m) deep tapering to a point, crystals grown from the underside. **Pivot at the top's centre**. Complex collision; the top must be flat and walkable to its edge, no parapet |
| `SM_ZN_Islet` | The Tarn's islet: a drum `ISLET_R` in radius, `TARN_DEPTH` tall, plus a 0.9 m parapet with a gap toward +y (the walk lands there). Base pivot (as `SM_FN_Rock`) |
| `SM_ZN_Stack` | The Stack: a column of rock 16 m tall, its flat top `STACK_R` in radius, wider and rougher toward the foot, sides too steep to climb. Base pivot; the top is the plane z = 16 |
| `SM_ZN_Bound`, `SM_ZN_Dial`, `SM_ZN_Keystone` | A Bound: a crystal lens in a stone yoke on a footing, 7 m, bone-white light at its core (glow slot); base pivot. Its dial (BP_Switch wears it: flat face +x, 1.5 m tall, base pivot). The Keystone: the same made great, 11 m, on three round steps 7 m across; base pivot |
| `SM_ZN_Gate`, `SM_ZN_Veil`, `SM_ZN_CourtFloor` | The Keystone Court's gate (two piers at y ±4 either side of a 6 m opening, a lintel, the passage along x), its veil (a hanging of woven light, 6 m (y) x 6.4, base pivot, glow slot; `EschatiaVeil`), the court's paved floor (radius `COURT_R` 30 m, top at z 0.15, pivot its middle at z 0): the interfaces of `SM_FN_Gate`, `SM_FN_Shutter`, `SM_FN_CloseFloor` |
| `SM_ZN_Bower`, `SM_ZN_Bowl` | The song bower: a small open pavilion 6 x 6 m, doorway +x 1.6 m wide (the lattice stands in it), otherwise walled to 3 m (the interface of `SM_FN_Kiosk`); the song bowl (centre pivot, 0.4 m) |
| `SM_ZN_Tally`, `SM_ZN_TallyDoor`, `SM_ZN_Count`, `SM_ZN_Sigil` | The Tally House: a windowless stone house 10 x 10 m, 7 m tall, a doorway in its +x face (1.5 m wide, 3.1 m tall) with a niche 3 m deep behind it; base pivot at the footprint's middle. Its door (1.5 x 3.1, faces +x, base pivot). The Count (Health; a rod of eleven dark beads, centre pivot, about 0.7 m); the Warder's Sigil (Health; centre pivot) |
| `SM_ZV_Spire0`..`2` | Great crystal spires for the crags and the terrace rims: 8, 14 and 24 m; faceted prisms, base pivot, a rock foot |
| `SM_ZV_Shard0`..`2` | Ground crystal: low clumps 0.3 to 1 m, very few triangles (this is the Pale's ground cover, tens of thousands) |
| `SM_ZV_Glow0`..`2` | Arche's twilight flowers: clumps about 0.4 m, thin stalks with small lit bells or lanterns (glow slot), leaves on `CN_Cloth` |
| `SM_ZV_Float0`..`2` | Small stones adrift in the air, 1 to 3 m, crystal on the underside; centre pivot; no collision |
| `SM_ZP_Serith` | Serith: a First One of the Vigil (the conventions of `SM_KP_Sarel` / `SM_AP_Vigil`): tall, a plain grey mantle over violet, no mask or veil (she hides behind nothing), hands open. Base pivot, faces +x |
| `SM_ZE_Warder` | The Warder, the boss (BP_TrainingDrone, 140, kind 1): the Pale's own AL, a ring of bone-white plates turning about a dark lens, the Vigil's violet deep in it. Centre pivot (it hovers 380 cm) |

Slots are the Conclave's names (`CN_Lacquer`, `CN_Metal`, `CN_Gold`, `CN_White`, `CN_Black`, `CN_Blue`, `CN_Cloth`,
`CN_Bark`, `CN_Plaster`, `CN_Red`, `CN_Glow`, `CN_Glass`, `CN_Water`, `CN_Ground`); at Eschatia: White pale dressed
stone, Black the mountain's dark rock, Glass crystal, Blue deep crystal (violet), Glow light, Metal silver alloy, Gold
electrum, Lacquer the Vigil's enamel, Cloth leaf or woven cloth, Bark wood, Plaster lime render, Red verdigris bronze.

`Art/Meshes/Eschatia/height.bin`, `height.json`, `scatter.json`, `scatter_rules.json` as at Fallow. **Scatter keys**: a
mesh name, or `<mesh>@pale` for instances inside the Pale (`plan.in_pale`): the level build gives those the
crystallised look (they come alive at the end). The scatter (land.py `layout()`) is where the level is made full: at
least **170,000** instances, aiming for 180,000 to 200,000:
- Outside the Pale (the Sill): the living Arche: the Grove's trees, grass and flowers thick, `SM_ZV_Glow*` through the
  grass, terrace gardens in rows round the Sill and the Garden.
- Inside the Pale: the same trees, grass and undergrowth (as `@pale`), `SM_ZV_Shard*` as ground cover everywhere,
  `SM_AV_Crystal*` clusters, `SM_ZV_Spire*` along the cliff feet, the terrace rims and thick on the crags, old orchards
  in rows on terrace 1, a real wood on every terrace away from the paths.
- The terraces were lived on: `SM_AN_House0/1`, `Hall`, `Column`, `ColumnBroken` (standing ones only), `Arch`, `Obelisk`,
  `Lantern`, `Basin`, `Bench`, `Urn`, `SM_SN_Parapet` runs along terrace rims, `SM_SN_Spire`, `SM_YN_Gallery*`, more
  toward the Watch; `SM_AN_Wall` panels facing the cliffs beside each ramp's cutting.
- In the air over every terrace: `SM_ZV_Float*`, `SM_YN_Island`, `SM_KN_Island` at 15 to 60 m (more toward the summit).
- Nothing in `plan.KEEP_CLEAR`, on paths, ramps (pad 3 m), bays, the Tarn, within 4 m of a cliff's lip above or its
  foot below except spires and wall panels. Grass scale at most 1.2. Plants stay out of ray tracing.

## Lore (`Content/Python/physis_eschatia_lore.py`; the shape of `physis_fallow_lore.py` exactly)

`ESCHATIA_SCANS`, `ESCHATIA_GATES` (0 'Sealed Vault'), `ESCHATIA_ENEMIES` (1 Watch Mite 5 `SM_CE_ALMite`, 2 Watch
Lancer 9, 3 Watch Bulwark 16, 4 Watch Hunter 20, 5 Watch Reaver 26, 6 Watch Siegeframe 60, 7 The Warder 140
`SM_ZE_Warder` kind 1; copy meshes, scales, hover heights and kinds from `AITHRA_ENEMIES`), `QUEST_ARRIVE` (find Aeon
at the Sill), `QUEST_CLIMB` (climb the Long Stair to the Watch), `QUEST_SIT` (sit with Serith), `QUEST_WARDER`,
`QUEST_KEY` (turn the Keystone), `QUEST_BOUNDS` (draw in the three Bounds), `QUEST_CLOSE` (the Closing Stone),
`QUEST_AEON`, `QUEST_DONE`, `QUEST_CURRENT`; spots `AEON_SPOT`, `VAELUN_SPOT`, `IONE_SPOT` (near `plan.SILL`,
`plan.GARDEN`), `SERITH_SEAT = plan.SERITH_SEAT`; `PEOPLE` rows (the tuple shape of Fallow's) with these keys (unique
across all levels): `AeonEschatia` (gives `,aeon_e,`), `AeonWaitE`, `AeonAfterE` (shown at `,pale,`, gives
`,eschatia_done,`, Divinity 60 and a heal), `VaelunEschatia` (gives `,vaelun_e,`), `VaelunRecord` (shown at
`,es_record,`, Divinity 40), `VaelunAfter` (shown at `,es_vaelun_after,`), `IoneA` (gives `,ione_e,`), `IoneThanks`
(shown at `,es_bowl,`, hidden at `,es_sung,`, Divinity 80), `IoneSung`, `SerithEdge`, `SerithTarn`, `SerithHigh`,
`SerithLeave`, `SerithAfter` (shows and hides as above), three of the remnant at the Watch (`plan.WATCH` ± 20 m; keys
of your choosing ending in `E`, new names checked against every `physis_*_lore.py`); `SPEAKERS = {'Serith': ('Serith',
<voice>, 'elder')}` (use the kind the other First Ones' rows use), `STAGE_KEY = 'Watchseat'`, `STAGE` (10 to 12
lines: Serith asks, the narration gives Physis's silence; rows with '' are narration; the last line is narration and
gives `,es_asked,`), `STAGE_STEP`, `stage_pages()`; `ECHOES` (keys `Council`, `Word`, `Eleven`; meshes `SM_AP_Vigil`,
`SM_ZP_Serith`, `SM_YP_Veiled0`; spots `plan.ECHO_1-3`; tokens `,es_echo1-3,`); `ESCHATIA_TUTORIALS`; `ARRIVAL_LINE`;
`MESSAGES` with keys `arrive edge walk span gbar glat asked warder key bound1 bound2 bound3 b1field b2wall b3lat b3walk
cause drawn pale sigil count echo record bowl cache dial_wait dial_field dial_wall bound_wait feed_first lattice close_wait
sung stage_wait`; `person_key`, `conversation_pages`, `voiced_lines`, `eschatia_entries`. Figures: Aeon `SM_AP_Aeon`,
Vaelun and the remnant `SM_AP_Vigil` / `SM_YP_Veiled*`, Ione `SM_AP_Serene1`, Serith `SM_ZP_Serith`; voices as the
earlier levels gave Aeon and Vaelun (read `physis_hesper_lore.py`, `physis_asteria_lore.py`).

Guard sentences in the two elite entries and the boss's follow the others exactly ("It is guarded. The green ring
beneath it asks for Resonance Link: link it, then strike before the ring returns." / "The blue ring beneath it asks for
Dissonance: bring it inside your Dissonance, then strike before the ring returns." / "The silver ring beneath it asks
for Trace Reading: read it, then strike while your reading lasts.": copy the Trace wording from an earlier entry).

## Director (`BP_EschatiaDirector`, `Tools/blueprint_logic/eschatia_logic.py`)

Arrival (`,eschatia,` `,at_eschatia,`, the first quest, the arrival line); every 0.25 s: the tags above by token;
`,es_t1,`..`,es_t4,` when she stands on the ground of that terrace (x past the Rise's ramp top, z within 2 m of the
terrace); the quests that follow a token; `,es_sung,`, `,es_vaelun_after,`; the stand-down at `,pale,` (every
BP_Encounter Done, the encounter tokens given, the drones' scan tags then the drones destroyed); `EschatiaHush` faded
and `EschatiaClearSound` faded in. Every 0.1 s: over 40 s from `,pale,` MPC_Grove Heal 0 to 1 (crystal back to leaf,
the white seams drain) and the rings' light up a little. Every frame: the seed-lights kept on Physis (hidden until
`,pale,`), `PhysisLinkFind`, `PhysisWeaveFind`.

## Run order

As Fallow's, with eschatia names (`Tools/build_physis_eschatia.py`, `_weave.py`, `_map.py`, `_textures.py`,
`_audio.py`, `Saved/Eschatia/run/voice.sh`, `live.sh textures materials weave_materials import audio map_art
blueprints level`, `eschatia_logic.py`, `eschatia_logic.py shared hud relic`, `live.sh scenario portal`, travel
(`ardent_travel.py` + `Saved/Ardent/run/dump_stills.py`), `ability_guards.py` PLAN 'L_Eschatia' then `drone`,
dressing recipe `L_Eschatia`, `physis_nanite.apply('/Game/Eschatia')`).

## As built (2026-11-25)

- The lifts' cars are `SM_ZN_StepStone` (a hung stone, pivot at its top), not `SM_KN_Lift`: Aithra's caged lift opens on
  one side only, and here she steps on from the south and off to the north.
- `SM_ZN_Hanging.fbx` as the builder writes it gives Unreal a "Bad MeshDescription" (an empty asset, no collision,
  nothing drawn). The file in `Art/Meshes/Eschatia` was triangulated and re-exported through Blender by hand; do the
  same (or triangulate in `structures._hung`) after a rebuild, and check every mesh has triangles after an import.
- The Stack's Bound stands east of its hold, clear of the line to the relay stone; `physis_eschatia_level.scatter`
  drops tall scatter (trees, spires, floats) under the Stack's thread and within 14 m of the Ringstone (`SIGHT_LINES`).
- Plants: an `M_GRLeaf` slot gets `MI_ES_<name>_Live` or `_Pale` (`physis_eschatia_tools.leaf_looks`; the `leaves`
  operation deletes them so the next `level:scatter` remakes them from `LIVE_TINT` and `PALE_COLOUR`). The scanned
  undergrowth (`M_GRScanPlant`) and the Conclave's foliage have no crystal look: one twilight copy inside and outside.
- The Pale's dome wears its own master (`M_ES_Dome`, a fresnel veil): Hesper's banded tone master aliases at 680 m.
- Still Points are added to `Saved/Ardent/run/stills.json` by `Saved/Eschatia/run/stills_add.py` in the open editor
  (the full headless dump must not run beside the editor); then `eschatia_logic.py travel`.
- The woven twins' crystal and glow slots have no weaving copy (no weave master for `M_CNGlass` or `M_GRGlow`).
- `plan.floor_z` on a ramp returns the ramp's profile over its whole footprint, and the Tarn's way out is a straight
  ramp 8 m wide (changed by the mesh build; the first forms left a pit at each cutting's mouth and a 37 degree step).
- Dressing (2026-11-25, at the author's word): recipe `L_Eschatia` in `Tools/dressing/recipes.py` (Arche's courts,
  colonnades, yards, path edges and lanterns, crystal thick along the cliff feet and in groves through the Pale, rocks;
  no grass or plants, which would not take the twilight and crystal looks, and no rubble). Survey, meshes and apply run
  in the open editor through `Saved/Eschatia/run/dress_op.py` (write the operation into `dress_op.txt`), the planner
  offline. 6,185 pieces in the folder `EschatiaDressing`; with the level's scatter (191,039) about 197,000.
- Each cutting's sides are faced by the scenario with `SM_AN_Wall` panels (three a side, their tops a kerb 0.55 m over
  the upper terrace), and a whole Shelf's sides too; the scatter's own eight panels are skipped (`SKIP` in the level).
- Tests: `Saved/Eschatia/run/pie_eschatia.py` (sections by name; `restore` after stopping Play).
