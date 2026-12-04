# Mneme, the Moon of the Eleven (level 15, the last): build contract

Design: GAME_ROADMAP.md, section "Level 15". This file is the contract every script of the level follows: names,
sizes, pivots and the run order. Change it before changing an interface. The pipeline is Eschatia's (level 14), cloned:
read `Tools/eschatia/README.md` (and Fallow's) for anything not restated here. Numbers live in
`Content/Python/physis_mneme_plan.py` (already written; x north, y east, metres).

## The level in one paragraph

**Mneme** is a small ice moon in the outer spiral arm: the site of the war's first engagement. In 2301 eleven unarmed
human research ships were destroyed over it in four minutes (the First Ones struck first; Serith gave the word; Roth's
daughter Ifeoma was on the *Tern*). Their wrecks lie across its plain. After Fallow and Eschatia each holdout kept its
no inside a boundary Physis measured. Now the two have found each other: Roth's forty-one and Serith's nineteen came
here together, to the one place both of them own, and raised **the Stay** in the wreck of the *Tern*: the Cipher's drum
clasped in the Pale's lens. The Pale held Divinity out of one mountain; the Stay would hold its current still
everywhere, for everyone, so that nobody is carried and nothing is kept: every yes undone. Their machines, **the
Compact** (the Just's Order and the Vigil's Watch), guard each other's work. Cassian, Aeon and Kairos wait in the lee
of a wreck south of **the Rift**. Physis crosses the Rift on two half bridges (one built by each people), stills the
Stay's two **Roots** in either order (**the Hold** in the wreck of the *Petrel*, **the Ward** on the frozen Mirror),
enters the *Tern* by **the Breach**, and climbs **the Keel**: six locks, one for each ability, in the order she
learned them. On **the Engine Deck** she fights **the Surety** (a machine; no person is fought). In **the Heart** she
sits with Roth and Serith together, finds every loss real and every reason followable, and it does not change the
problem. Then **The Weight**: Roth and Serith one at a time, in person, slowly, then the other fifty-eight. Nothing is
awarded. Each says yes. **The epilogue** follows in the same level: years later the plain has air and grass, and
Cassian is building his memorial by hand (eleven stones); then the edge of the universe and the Cosmoforms; then the
space between universes, where she makes the first small universe (the last playable moment), and the credits.

## Author rules (2026-11-26)

1. Level 15 holds **the whole ending**: the holdouts' last attempt, The Weight, the playable epilogue (memorial,
   Cosmoforms, creation), the credits.
2. Place: **the first engagement's site**: the outer arm, the wrecks of the eleven, a small ice moon under the galaxy.
3. The Weight: **Roth and Serith, one at a time**, each a hold of about a minute while that person's memories pass and
   she lowers only the fear; letting go lets it rise back; the other fifty-eight in one last shorter hold. No reward,
   no fanfare, the music stops; refusing is not an option.
4. Climax: **their engine, and its machine**: all eight abilities, the Order and the Watch side by side, a last boss
   that is a machine. No person is fought.
5. Standing rules: realistic look, no post-process stylisation, no 3D text; dense (at least Eschatia's count); one
   editor at a time (never a windowless editor beside the GUI one); every enemy has the five telegraphed moves; each
   elite and boss asks for one fixed ability with its own Logbook entry: **Compact Thresher: Trace Reading (3); Compact
   Harrow: Resonance Link (2); Compact Reaver: Dissonance (4); Compact Siegeframe: Settle (1); The Surety: Sit With
   (5)**. Humans never fired the war's first shot. The book: she removed nothing that was true and nothing that had
   happened, adjusted only the weight of the fear, did not feel good about it, and is not certain she was right; the
   game does not resolve it and does not congratulate.

Everything else (the name Mneme, the Stay, the Compact, the ships' names, every line) is Proposed.

## Names

| What | Value |
| --- | --- |
| Level, assets | `/Game/Levels/L_Mneme`, `/Game/Mneme` (`Meshes`, `Materials`, `Textures`, `Audio`, `Audio/Voice`) |
| Art sources | `Art/Meshes/Mneme`, `Art/Audio/Mneme`, `Art/Textures/Mneme`, `Art/UI/T_UI_MapMneme.png` |
| Mesh prefixes | `SM_XT_` terrain; `SM_XN_` structures and props; `SM_XP_` figures; `SM_XE_` the Surety; `SM_XV_` ice growth; woven twins `SM_AW_Bridge` (Eschatia's, used as it is) |
| Materials, textures | `MI_MN_*`, `M_MN_*`, `T_MN_*` |
| Outliner folders | `Mneme` (level build), `MnemeScene` (scenario), `MnemeDressing` (dressing pass) |
| Tokens | `,mn_*,`; rooms 1501-1599; world 15; trip `,trip_n,` |
| Blueprints | `BP_MnemeDirector`, `BP_MnemeCurrent`, `BP_Weight` (new: the three acts) |
| Center current | bearing 180 (south), 16 m from the Heartbloom, Need `,pale,`; return 11 m out |
| Runner, tests | `Saved/Mneme/run/live.sh OP...`, `pie_mneme.py`, `voice.sh`, `fps.sh`, `shot.sh` |
| Health | `,aug_hp23,` (the Roll, in the Albatross's strongroom), `,aug_hp24,` (the Surety's Bond) |
| Module names | `physis_mneme_plan`, `_lore`, `_tools`, `_level`, `_scenario`; `Tools/mneme_meshes`; `Tools/build_physis_mneme*.py`; `Tools/blueprint_logic/mneme_logic.py`, `mneme_shared.py` |

Tags: `MnemeArrival` / `MnemeReturn` / `MnemeMemorialSpot` / `MnemeEdgeSpot` (TargetPoints); `MnemeScar` (hidden once
`,stay,`: the Stay's rose lights, the Compact's lamps, its hum); `MnemeBloom` (shown then); `MnemeVeil` (the Breach's
veil, hidden at `,mn_roots,`); `MnemeHeartVeil` (hidden at `,surety,`); `MnemeRoll` (the strongroom's door, hidden at
`,mn_record,`); `MnemeSurety` (the boss); `MnemeBefore` (hidden once `,after,`: frost growth, the camps, the Stay, the
before-sky); `MnemeAfter` (shown once `,after,`: grass and flowers, the memorial, the haze, the after-sky and light);
`MnemeWorld` (the whole moon, both sets: hidden while she is at the Edge); `MnemeEdge` (shown only there: its floor,
sky, the Cosmoforms); `MnemeCosmos1`..`5` (the small universes); `MnemeSun` (the key light); `MnemeHush`,
`MnemeClearSound`, `MnemeAfterSound`, `MnemeEdgeSound`.

## Places and locks (numbers in the plan)

| Place | Locks, in order | Tokens |
| --- | --- | --- |
| The Fall, the Lee | Cassian at the Lee | `,cassian_m,` |
| The Rift (the map's barrier) | **Trace Reading**: the humans' gantry from the south lip to the pier (`SM_XN_Gantry`); **Reweave**: the Vigil's span from the pier to the north lip (`SM_AW_Bridge`) | `,mn_rift1,`, `,mn_rift2,`; the director gives `,mn_over,` when she stands north of it |
| Root 1, the Hold (the *Petrel*) | **Trace Reading**: the gangway from the bank to the deck (`,mn_h_walk,`); **Light Step**: the Watch's lattice across the deck (`,mn_h_lat,`); **Settle**: the Order's barricade over the breaker (`,mn_h_wall,`); the dial | `,mn_root1,` |
| Root 2, the Ward (the Mirror) | **Reweave**: the walk from the east rim to the islet (`,mn_w_walk,`); **Dissonance**: the lens sealed in the Stay's light (`,mn_w_field,`); **Resonance Link**: the Ward's hold (source on the islet, Need `,mn_w_field,`) carried to the hung stone and into the Ringstone on the rim | `,mn_root2,` |
| Both | BP_Requirement | `,mn_roots,`: the Breach's veil lifts |
| The Keel | 1 **Settle** barricade (`,mn_k1,`); 2 **Light Step** lattice (`,mn_k2,`); 3 **Resonance Link** knot over the first Cleft; 4 **Trace Reading** gantry over the second (`,mn_k4,`); 5 **Dissonance** shell (`,mn_k5,`); 6 **Reweave** span over the third (`,mn_k6,`) | the director gives `,mn_deck,` when she stands on the Headland |
| The Engine Deck | The Surety (180, kind 1, guard Sit With), room 1571 | `,surety,`: the Heart's veil lifts; the Surety's Bond `,aug_hp24,` |
| The Heart | BP_Stilled stage `Heartseat` (shown at `,surety,`): **Sit With** Roth and Serith together; the last line gives `,mn_sat,`; the director then gives `,theweight,` (the ability) and fades the music out for good | `,mn_sat,` |
| The Weight | Three `BP_Weight`: Roth (`WeightRoth`, gives `,mn_roth,`) and Serith (`WeightSerith`, `,mn_serith,`) in either order, Need `,mn_sat,`; then the others at the Stay (`WeightOthers`, Need both, `,mn_all,`). The director then gives `,stay,` and takes `,theweight,` away | `,stay,`: the level's first change (the Stay dark, the Compact still, no sound of success) |
| After | Cassian, Aeon and Kairos come up to the Engine Deck; Kairos (`KairosWitness`) gives `,mneme_done,` | the director fades to white, sets her at `MnemeMemorialSpot`, gives `,after,` |
| The memorial (years later) | People by token; Cassian (`CassianMemorial`, gives `,mn_cassian_m,`); the last stone set by hand (BP_Switch, Need `,mn_cassian_m,`, `,mn_stone,`); a current in the ring's middle (Need `,mn_stone,`) | `,mn_edge,` when it carries her to `MnemeEdgeSpot` |
| The Edge | BP_Stilled stage `Edgeseat` before the Cosmoforms (narration), gives `,mn_shown,`; the way on opens | `,mn_shown,` |
| The Between | Five BP_Switch along the way, each Need the one before: she makes a small universe at each | `,mn_made1,`..`,mn_made5,`; at `,mn_made1,` the closing narration and the credits begin; when they end `,physis_done,`, a save, the main menu |

Side: Kairos's request `,kairos_m,` → three echoes `,mn_echo1,` `,mn_echo2,` `,mn_echo3,` (Trace Reading at the
Curlew, the Fulmar, the Godwit: the last four minutes, with no shot fired by the ships) → `,mn_record,` opens the
Albatross's strongroom (Health `,aug_hp23,`, the Roll: two hundred and twelve names). Cassian's request (part of
`CassianMneme`'s topics, token `,mn_ask_plate,`) → the Curlew's flag locker's lattice `,mn_locker,` → the Tern's
nameplate `,mn_plate,` (RelicTag) → `CassianThanksM`; years later it is on the Tern's stone. A Compact Siegeframe east
of the Hold (`,mn_siege,`, room 1581) and a Compact Harrow north of the Mirror (`,mn_harrow,`, room 1582), both
avoidable. Caches `,mn_cache1,`..`,mn_cache5,`; sealed vaults `,mn_seal1,` `,mn_seal2,` (`,mn_sealgift1,`
`,mn_sealgift2,`). Encounters: `,mn_g1,` (1501, the Rift's north side) `,mn_g2,` (1511, the Crossing's north)
`,mn_gh,` (1521, the Hold) `,mn_gw,` (1531, the Ward) `,mn_g3,` (1541, the Breach) `,mn_gk,` (1551, on the Keel, stage
4) `,surety,` (1571). Quest latches `,mn_q_*,`; `,mneme_seen,`; `,mn_currenthint,`; `,mn_warmth,` (Aeon, a warmth).

## Meshes (Blender, `Tools/mneme_meshes`; conventions are Eschatia's and Fallow's; slots are the Conclave's names)

Slots at Mneme: `CN_White` scorched off-white hull ceramic, `CN_Black` charred metal and dark rock, `CN_Glass` clear
blue ice, `CN_Blue` deep ice, `CN_Plaster` frost and packed snow, `CN_Metal` bare steel, `CN_Gold` bronze,
`CN_Lacquer` Home Command grey-green, `CN_Red` survey orange, `CN_Cloth` fabric, `CN_Bark` weathered wood, `CN_Glow`
light, `CN_Ground`, `CN_Water`.

Borrowed, not rebuilt: Eschatia's `SM_ZN_Bridge`/`SM_AW_Bridge` (the Vigil's spans), `SM_ZN_Islet`, `SM_ZN_StepStone`,
`SM_ZN_Hanging`, `SM_ZN_Bound`, `SM_ZN_Dial`, `SM_ZN_Veil`, `SM_ZN_Gate`, `SM_ZV_Float*`, `SM_ZV_Shard*`, `SM_ZP_Serith`;
Arche's kit (`SM_AN_*`), Fallow's kit (`SM_FN_*`: barricade, crates, tents, vehicles, whatever its kit holds),
Aithra's `SM_KN_Barricade`, `SM_KT_Sky`, `SM_KT_Disc`, the Threshold's ships and figures (`SM_TN_*`, `SM_TP_Cassian`),
`SM_AP_Aeon`, `SM_AP_Vigil`, the Conclave's Lightform figures, both enemy families' meshes, the Grove's plants and
scans for the after-set.

| Mesh | Notes |
| --- | --- |
| `SM_XT_Terrain_<i>_<j>` | Twelve tiles from `plan.floor_z` plus pads (apply PADS first, then the features), unevenness (none on the Keel, ramps, pads, the Rift's floor ramp, within 3 m of a lip), ice ridges beyond the rim. **Every lip is a grid line** (the Rift's lips and pier, the Keel's sides and Clefts, the Headland's south face, the bank, its ramp's sides). Vertex colour R the ground that becomes turf years later (the plain away from wrecks and roads), G packed road, B rubble and scree, A 1 − charged (`plan.CHARGED`); uv u the road's packing, v deck plating (the Engine Deck, the Heart). Sheer faces take blue ice by slope |
| `SM_XN_Gantry` | The humans' footbridge: 16 m along x, 2.4 m wide, steel truss under the deck, rails 1.0 m. **Pivot at the deck's top centre**; flat walkable deck end to end; collision (BP_Trace) |
| `SM_XN_PetrelDeck` | The Petrel's surviving hull as a deck: 16 m (x) by 40 m (y), **pivot at the deck's top centre**, the hull under it 9 m deep (sides too steep to climb), a broken superstructure beyond local y +14 (not blocking the deck's first 34 m). Complex collision, flat top |
| `SM_XN_Wreck0`..`2` | Hull sections of the research ships: 30, 55 and 90 m long, broken ribs, scorched plating, decks open to the sky, half sunk (2 m below the base pivot). Complex collision. Unarmed ships: dishes, booms, lab modules, no guns |
| `SM_XN_TernHull` | The Tern's stern at the Breach: a hull 70 m across (y) and 26 m tall standing across the Keel's foot, an opening 10 m wide and 9 m tall through it along x; **pivot at the opening's floor centre** |
| `SM_XN_Rib` | A pair of the Tern's ribs arching over the Keel: clear width 12 m, crown 14 m over the pivot, legs reaching 22 m below it; **pivot at the Keel's top centre**; no collision on the arch above 3 m, legs solid |
| `SM_XN_HullWall` | The interface of `SM_AN_Wall` (1.6 x 12 x 9, base pivot) in scorched hull plate and frames: faces the Keel's sides and Clefts |
| `SM_XN_Stay` | The Stay: 16 m tall, the Cipher's steel drum and masts clasped in a crystal lens and stone yoke: plainly two peoples' work in one thing; base pivot, glow slot. `SM_XN_Drum`: the Hold's root, the drum's twin on a sled, 5 m, glow slot |
| `SM_XN_CourtFloor` | The Engine Deck's floor: radius `COURT_R`, top at z 0.15, deck plating; the interface of `SM_ZN_CourtFloor` |
| `SM_XN_Locker`, `SM_XN_Plate` | The flag locker: the interface of `SM_ZN_Bower` (6 x 6 m, doorway +x 1.6 m wide, walled to 3 m) as a ship's deckhouse; the Tern's nameplate (bronze, 0.6 m, centre pivot) |
| `SM_XN_Rollroom`, `SM_XN_RollDoor`, `SM_XN_Roll`, `SM_XN_Bond` | The strongroom: the interfaces of `SM_ZN_Tally` and `SM_ZN_TallyDoor` as a ship's vault module; the Roll (Health; a spool of stamped steel tape, centre pivot, 0.7 m); the Surety's Bond (Health; centre pivot) |
| `SM_XN_Debris0`..`5` | Wreckage: a hull plate, a rib fragment, a spar, canisters, a cable coil, a crate; 0.5 to 6 m; simple collision on the large ones |
| `SM_XN_Beacon`, `SM_XN_Shelter`, `SM_XN_Crawler` | A survey beacon mast (6 m, glow lamp); the witnesses' pressure shelter (8 x 5 m); a survey crawler (6 m) |
| `SM_XN_Stone`, `SM_XN_Sledge`, `SM_XN_Tools` | A memorial stone: hand-cut, 3.2 m tall, 1.4 m wide, chisel marks, a bronze plate (`CN_Gold`) on its +x face; base pivot. A hand sledge with ropes (the last stone is drawn on it); a mason's tools on a block |
| `SM_XN_EdgeFloor` | The Edge's floor from `plan.edge_floor`: a disc `EDGE_R` in radius and the way on (10 m wide) to x `BETWEEN_END`; pivot at the disc's middle, top at z 0; flat; faint concentric rings; collision |
| `SM_XN_Cosmos` | A small universe: nested shells about 1 m in radius for a galaxy material; centre pivot; no collision |
| `SM_XV_Frost0`..`2` | Frost flowers, the plain's ground cover: clumps 0.2 to 0.5 m of ice feathers, very few triangles (tens of thousands) |
| `SM_XV_Penitent0`..`2` | Ice blades in fields: 1 to 3 m |
| `SM_XV_IceSpire0`..`2` | Seracs for the ridges, the Rift's lips and the Mirror's rim: 8, 14, 24 m; base pivot |
| `SM_XV_IceRock0`..`2` | Ice boulders 0.6 to 3 m |
| `SM_XP_Roth` | Marshal Adaeze Roth as a figure (stands in if her MetaHuman is not built): a woman in her sixties, Home Command greatcoat, bare head, hands at her sides; base pivot, faces +x |
| `SM_XP_KairosLight` | Kairos as a Lightform (the Conclave's Lightform convention): her figure in light; glow slot |
| `SM_XP_Cosmoform0`..`4` | The Cosmoforms: vast figures of light, 64 to 130 m (`plan.COSMOFORMS`), each unlike the others (nested rings in a column; a branching tree; a lattice sphere; a folded veil; a tall hooded figure of planes); base pivot, glow slots, no collision |
| `SM_XE_Surety` | The Surety, the boss (BP_TrainingDrone, 180, kind 1): the Adjutant's frame carrying the Warder's ring of plates: half grey-green steel, half bone white; centre pivot (it hovers 380 cm) |

`Art/Meshes/Mneme/height.bin`, `height.json`, `scatter.json`, `scatter_rules.json` as at Eschatia. **Scatter keys**: a
mesh name (always there), `<mesh>@before` (hidden once `,after,`), `<mesh>@after` (shown once `,after,`). The level
build puts the three sets on separate actors tagged `MnemeWorld` plus `MnemeBefore` / `MnemeAfter`. Before and always:
at least **170,000** instances (frost flowers 90,000 or more, penitent fields, ice rock, shards, seracs on the ridges
and along the Rift, each wreck from `plan.WRECKS` except the Petrel and the Tern with a debris field of 150 to 400
pieces round it, beacons along the road, the Compact's two camps north of the Rift (the Just's tents and crates east
of the road, the Vigil's hung stones and lanterns west), the witnesses' shelters and a crawler at the Lee; floating
stones only over the Vigil's camp and the Ward). After: at least **90,000** (the Grove's grass and flowers thick on
vertex-R ground, young birch in copses, moss on the wrecks' lee side: the wrecks stay). Nothing in `plan.KEEP_CLEAR`,
on paths, in the Rift, on the Keel or the Headland's top within `COURT_R` + 6 of the Court and 14 of the Heart, on the
bank or its ramp, in the Mirror, within 4 m of a sheer edge. Grass scale at most 1.2. Plants stay out of ray tracing.

## Lore (`Content/Python/physis_mneme_lore.py`; the shape of `physis_eschatia_lore.py` exactly)

`MNEME_SCANS`, `MNEME_GATES` (0 'Sealed Vault'), `MNEME_ENEMIES` (1-6 the Just's: Compact Wasp 5, Lancet 9, Burl 16,
Palisade 20, Thresher 26, Harrow 60, rows copied from `FALLOW_ENEMIES`; 7-12 the Vigil's: Compact Mite 5, Lancer 9,
Bulwark 16, Hunter 20, Reaver 26, Siegeframe 60, from `ESCHATIA_ENEMIES`; 13 The Surety 180 `SM_XE_Surety` kind 1),
`QUEST_ARRIVE` (find Cassian at the Lee), `QUEST_RIFT`, `QUEST_ROOTS`, `QUEST_KEEL`, `QUEST_SURETY`, `QUEST_SIT`,
`QUEST_WEIGHT` (plain: "Roth. Serith. Then the others."), `QUEST_AFTER` (speak to Kairos), `QUEST_MEMORIAL`,
`QUEST_STONE`, `QUEST_EDGE`, `QUEST_MAKE`, `QUEST_CURRENT`; spots `CASSIAN_SPOT`, `AEON_SPOT`, `KAIROS_SPOT`,
`MAREN_SPOT`, `VAELUN_SPOT` (near `plan.LEE`), `SEAT = plan.SEAT`; `PEOPLE` rows (Eschatia's tuple shape; keys unique
across all levels): `CassianMneme` (gives `,cassian_m,`; a topic asks for the nameplate and its answer row gives
nothing: `,mn_ask_plate,` is given by the director once `,cassian_m,`), `CassianWaitM`, `CassianThanksM` (shown at
`,mn_plate,`, hidden at `,stay,`, Divinity 80), `AeonMneme`, `KairosMneme` (gives `,kairos_m,`), `KairosRecordM`
(shown at `,mn_record,`, hidden at `,stay,`, Divinity 40), `MarenMneme`, `VaelunMneme` (all at the Lee, hidden at
`,stay,`); at `plan.COURT` shown at `,stay,` and hidden at `,after,`: `CassianQuietM`, `AeonQuietM`, `KairosWitness`
(gives `,mneme_done,`; Divinity 60 and a heal; she will write it as it was and not whether it was right; Cassian asks
nothing; Aeon does not tell her); at the Heart `RothYes`, `SerithYes` (shown at `,stay,`, hidden at `,after,`: each has
said yes, and is gentler, and the game lets the player hear that something is missing or is not: do not decide it);
shown at `,after,` round `plan.MEMORIAL`: `CassianMemorial` (gives `,mn_cassian_m,`; the stones are for the people
who did not live to be carried; he builds them by hand; he has not accepted the offer yet and does not say why),
`CassianStone` (shown at `,mn_stone,`), `KairosLight` (a Lightform; her topics tell where each healed place is now:
the Grove, Halcyon, Hesper, Morrow, Asteria, Ardent, Aithra, Fallow, Eschatia, one short answer each, and that the
Still Points will still carry her to see them), `RothAfter`, `SerithAfterM`, `MarenAfterM`, `VaelunAfterM`.
`SPEAKERS = {'Roth': ..., 'Serith': ...}` (Roth in her own voice now, not the radio kind; Serith as level 14);
`STAGE_KEY = 'Heartseat'`, `STAGE` (12 to 14 lines, both speak, narration rows with ''; the last is narration and
gives `,mn_sat,`), `STAGE_STEP`, `stage_pages()`; `EDGE_KEY = 'Edgeseat'`, `EDGE_STAGE` (8 to 10 narration lines from
the book's chapter XV: they came as colleagues; they showed her the shape of what came next), `edge_pages()`;
`WEIGHT = {'Roth': ('WeightRoth', [(who, line), ...]), 'Serith': ('WeightSerith', [...]), 'Others': ('WeightOthers',
[...])}`: Roth's and Serith's each 9 to 11 lines to fill 55 to 65 seconds (their memories in their own voices: what
happened stays; narration says what she does and does not touch; the last line of each is the person: "Yes."), the
others' 4 lines for about 20 seconds; `weight_pages(name)`; `YEARS` (key `Years`: 4 to 6 narration lines for the
passage of years, chapter XIV), `CLOSING` (key `Closing`: 8 to 10 narration lines for creation, chapter XVI, ending on
the book's last image; leaving her universe is the hardest decision and is said once, plainly), `CREDITS` (a list of
(heading, names) pairs: the game's title, "From the story Physis, in Fantasia", the author as "the author" unless a
name is found in the project, voices by Kokoro, built with Unreal Engine, thanks); `ECHOES` (keys `Before`, `Hail`,
`Boats`; spots `plan.ECHO_1-3`; tokens `,mn_echo1-3,`); `MNEME_TUTORIALS` (one: The Weight: "J / |LB|: hold. Nothing
is gained."); `ARRIVAL_LINE`; `MESSAGES` with keys `arrive rift1 rift2 over h_walk h_lat h_wall root1 w_walk w_field
root2 roots k1 k2 k4 k5 k6 deck surety bond sat weight_roth weight_serith weight_all weight_wait weight_others_wait
weight_rise stay roll echo record plate locker cache dial_wait dial_wall dial_field feed_first lattice stage_wait after
warmth stone stone_wait edge shown made1 made2 made3 made4 made5 done`; `person_key`, `conversation_pages`,
`voiced_lines` (stage, edge, weight, years and closing lines included, keys `Talk <Key> <n>`), `mneme_entries`.
Figures: Cassian `SM_TP_Cassian`, Aeon `SM_AP_Aeon`, Kairos the MetaHuman key `Kairos` before and `SM_XP_KairosLight`
after, Maren the MetaHuman key `Maren`, Vaelun as level 14, Serith `SM_ZP_Serith`, Roth the MetaHuman key `Roth`
(the scenario falls back to `SM_XP_Roth`). Guard sentences follow the earlier entries' wording exactly.

## BP_Weight (new; `mneme_logic.py weight`)

BP_Stilled's shape with the hold turned round: variables `Show`, `Hide`, `Need`, `Give`, `Denied`, `Key`, `Pages`,
`Times`, `Radius`, `Fall` (how fast the fear rises back when she lets go, seconds per second, default 2). While she
holds The Weight (`BP_Physis.Weighing`, key J or LB with it chosen) within `Radius` and `Need` is held, `Held` counts
up, the pages of `Pages` are said at `Times` (voices `Talk <Key> <n>`), and at the last time `Give` is given, without
a sound. Letting go lets `Held` fall back, and the page counter with it. The HUD shows one thin bar while she holds:
the fear's weight, 1 − Held / end.

## Run order

As Eschatia's, with mneme names; then `mneme_logic.py weight` and the pad row; Roth's MetaHuman last.

## As built: editor code (tools, level, run scripts)

- Operations (`Saved/Mneme/run/live.sh OP...`): `textures`, `materials` (runs `shade_materials` and `relink` too),
  `shade_materials`, `shade_materials:<master>`, `weave_materials` (nothing to do), `import`, `import:<prefix>` (reports
  `empty` meshes), `relink`, `audio` (loops `S_Music_`, `S_Amb_`, `S_Bed_`, `S_WeightHold`), `map_art`, `blueprints`,
  `leaves` (nothing), `level`, `level:look|scatter|terrain|water|start|dress_tags`, `scenario`, `portal`, `save`, `exec:PATH`.
- Time tags: an actor carries at most one of `MnemeBefore`, `MnemeAfter`, `MnemeEdge`; nothing is tagged `MnemeWorld`.
  The level build tags: the deep-space dome and the `@before` scatter `MnemeBefore`; the day dome, the haze (`After
  Haze`, an ExponentialHeightFog) and the `@after` scatter `MnemeAfter` (hidden in game at the start); the Edge's dome
  (24 km, inside the other two) and `Edge Light` `MnemeEdge` (hidden at the start); the sun `MnemeSun`; the twelve
  terrain tiles `MnemeTerrain`.
- The director drives: custom primitive data float 0 on each `MnemeTerrain` tile's StaticMeshComponent, 0 to 1 once
  `,after,` (frost to turf); `MnemeSun` intensity 5.0 lux, 6.5 once `,after,` (colour to (1, .95, .86) if wanted), 0 at
  the Edge; MPC_Grove `Heal` 0 to 1 at `,stay,` (the Stay's seams in the ground drain). Each dome's float 0 (`Open`)
  may be raised to 1 for a slightly brighter sky; nothing needs it.
- `M_MN_Cosmoform` reads its colour from floats 0-2; `M_MN_Cosmos` its colour from 0-2 and a seed from 3. `M_MN_Void`
  is plain unlit black. `MI_MN_Lightform` is the Cosmoform light at a person's size (Kairos).
- Light: the sun is 5 lux and exposure is held at EV 2.0 to 2.4, so the other levels' lamp and glow values carry over.
- Dressing: recipe `L_Mneme`; after `apply:L_Mneme` run `level:dress_tags` so the camps and roadside go once `,after,`.
- Level lists: `Config/DefaultGame.ini` MapsToCook, `Tools/package_physis.sh`, `Tools/package_physis_windows.bat`
  (which also lacked L_Fallow and L_Eschatia: added), `physis_dressing.LEVELS` and `LIBRARY`, `Tools/dressing/plan.py`
  FOLDERS, `physis_nanite.OWN`.

## As built: meshes (2026-11-26, the mesh fork)

Run: `python3 Tools/mneme_meshes/check.py land structures figures flora [--preview]`, `python3
Tools/mneme_meshes/walk_check.py`, `blender -b --factory-startup --python-exit-code 1 --python
Tools/build_physis_mneme.py -- [names] [--terrain] [--scatter] [--verify]`, `python3
Tools/build_physis_mneme_textures.py`, `python3 Saved/Mneme/run/scatter_preview.py`. Blender 5.3 starts without the
libplacebo path now. 63 FBX in `Art/Meshes/Mneme` (12 terrain tiles, 31 structures, 8 figures, 12 flora; 848,273 triangles built, 840,094 read back;
triangles), `height.bin/json`, `scatter.json`, `scatter_rules.json`; 8 textures in `Art/Textures/Mneme`.

- **Every face is triangulated before export** (bmesh, in the builder's `export`), and `--verify` reads each FBX back:
  all 63 hold triangles and only triangles.
- **The Heart.** `plan.HEAD` ends at x 476, so `plan.HEART` (474, 0) and `plan.OTHERS` (476, 0) lie on the Headland's
  rim by `plan.floor_z` (38.7 m and 34 m, not 52). The plan was not edited. `land.py` gives the Heart a true plane
  instead: `HEART_PAD` 16 m round `plan.HEART` at `HEAD_Z`, falling away over 6 m beyond; `height.bin` has 52.00 at
  the Heart and at OTHERS. `plan.floor_z` still disagrees there: read the ground from `height.bin`. If the plan's
  Headland is widened (HEAD semi-axis x from 96 to about 120), rerun `--terrain`; the pad then changes nothing.
- **Wrecks.** `plan.WRECKS` without the Petrel and the Tern is nine hulls, not ten. Seven of them, placed exactly,
  would lie across a path, a keep-clear disc (the echoes stand at the wrecks) or the strongroom; `land.wrecks()` moves
  each the least distance that frees its hull (2 m margin) and `height.json` lists the result (`wrecks`,
  `wrecks_moved`): Curlew to (-460.0, 102.7), Plover (-471.3, -101.2), Kittiwake (-363.7, 239.1), Fulmar (-166.2,
  163.2), Gannet (-123.9, -197.0), Godwit (121.9, -228.1), Albatross (64.8, 240.0); Skua and Shearwater stand where
  planned. Yaws and sizes are the plan's. The meshes' lowest point is 2 m under the pivot; the scatter sinks sizes 0,
  1, 2 a further 0.6, 1.6, 2.6 m.
- **Terrain.** PADS first (10 m blend), then the features exactly at every vertex. uv v (deck plating) also covers the
  Keel's floor, not only the Engine Deck and the Heart. The Keel's steepest ramp is 26.6 degrees (the plan's 4 m over
  8 m, x 236 to 244); its first stage stands only 2 m over the plain. The Rift's ramp out is 21.3 degrees.
- **Scatter keys** are plain, `@before`, `@after` as agreed. Besides Mneme's own meshes the before-set uses `SM_AN_Lantern`,
  `Bench`, `Urn`, `Obelisk`, `SM_AV_Crystal0/1`, `SM_ZV_Float0-2` (the Vigil's camp at about (-226, -62), floats also
  over the Ward); the always-set `SM_ZV_Shard0-2` (as broken ice); the after-set the Grove's and the Conclave's plants.
  The Just's camp is `SM_XN_Shelter`, `Crawler` and `Debris3-5` at about (-232, 58): no Fallow tents were used (Fallow's
  kit has none). Penitents lean toward local +x and are yawed to `plan.SUN_BEARING`. Nothing tall stands within 7 m of
  the Ward's two legs (islet to relay, relay to socket).
- **Interfaces.** `SM_XN_PetrelDeck`: superstructure only beyond local y +15.5 (the breaker at +14 is clear), a 12 cm
  kerb down each long side to y +15.5, none across the ends. `SM_XN_TernHull`: the opening's floor runs x ±13.3, its
  portals stand at x ±13.3; the hull's own lowest point is z -2. `SM_XN_Rib`: the two frames stand at x ±1.2.
  `SM_XN_Locker` has a roof (3.0 to 3.4 m) and a flagstaff to 5.2 m. `SM_XN_Rollroom` is 10.32 m square over its ribs,
  7.05 m tall. `SM_XN_Sledge` carries the last stone lying on it. `SM_XP_Roth` stands 1.73 m. The Stay's, the drum's
  and the Surety's lamps are the Stay's rose in the glow slot. No mesh carries lettering.
- Collision is the importer's to set (as at Eschatia): complex for the wrecks, the deck, the Tern's hull, the gantry,
  the Edge's floor; none for the Cosmoforms, the small universe, frost, small debris.
