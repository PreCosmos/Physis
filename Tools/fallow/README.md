# Fallow, the City Given Back (level 13): build contract

Design: GAME_ROADMAP.md, section "Level 13 — Earth: Fallow, the City Given Back". This file is the contract every
script of the level follows: names, sizes, pivots and the run order. Change it before changing an interface. The
pipeline is Aithra's (level 12), cloned: read `Tools/aithra/README.md` for anything this file does not restate.

## The level in one paragraph

Fallow was the Just's capital on Earth. Eleven years ago, in the war's first spring, its high command went down into
the Redoubt under the Assembly and had the city cleared in a night, so that it could never be a target. Nobody was
let back. Eleven springs have grown over it. From the Redoubt the command still sends **the Cipher**, the standing
order every machine of the Just answers to, through the Mast and three Repeaters. At the Threshold Physis offered
both peoples eternity, and most said yes. The faction under the Assembly, which Cassian went down to and could not
bring across, said no. Cassian and Maren Holt wait in the returners' camp in Orchard Square. Physis crosses the Cut
on the old tramway's knots, then in any order silences the three Repeaters (on the Rock in the Lido, on the stage of
the Bowl, on the signal cabin at Central Station), which stops the Cipher mending its guard, and climbs the Mast to
stop its four horns, which lifts the Close's shutter. She fights **the Adjutant** in the Close and goes into the
Assembly. At the Redoubt's door she sits with **Marshal Adaeze Roth**, and for the first time sitting is not enough:
every loss is real, every reason can be understood, and the answer is still no. Physis does not force the door (the
Weight is not this level's). She settles the Cipher instead, with the first thing she ever learned. Every machine of
the Just on Earth stands down; the horns go quiet for the first time in eleven years; blossom comes down over the
whole city. The door stays shut.

## Author rules (2026-11-23)

1. Level 13 opens **Act 5, the Offer** (book ch. XII-XIII): **the first holdout**. The Offer itself was made at the
   Threshold, off-screen.
2. **Earth**; its shape is a **Great Installation** with a fought boss (the Adjutant).
3. **No new ability**: all eight in new arrangements. The Weight stays for the level where the holdouts are met.
4. **Look: an overgrown ruin, bright spring**: realistic, the densest greenery yet (flowering meadow, growth over
   concrete), clear late-morning light after rain.
5. Standing rules: no 3D text; one editor at a time; the level must feel full (dense plants in the level build and a
   dressing pass through `Tools/dressing`); every enemy has the five telegraphed moves (they come with
   `BP_TrainingDrone`); each elite and boss asks for one fixed ability of its own with its own Logbook entry
   (`ability_guards.py` PLAN): **Order Thresher: Resonance Link; Order Harrow: Dissonance; The Adjutant: Settle**.

Everything else (the name, the Clearance, the Cipher, Marshal Roth, Tiller, every line) is Proposed.

## Names

| What | Value |
| --- | --- |
| Level, assets | `/Game/Levels/L_Fallow`, `/Game/Fallow` (`Meshes`, `Materials`, `Textures`, `Audio`, `Audio/Voice`) |
| Art sources | `Art/Meshes/Fallow`, `Art/Audio/Fallow`, `Art/Textures/Fallow`, `Art/UI/T_UI_MapFallow.png` |
| Mesh prefixes | `SM_FT_` terrain, water, petals; `SM_FN_` structures and props; `SM_FP_` figures; `SM_FE_` the Adjutant; `SM_FV_` Fallow's own plants; `SM_AW_` woven (block-cut for BP_Weave: `SM_AW_SignalSpan`) |
| Materials, textures | `MI_FA_*`, `M_FA_*`, `T_FA_*` |
| Outliner folders | `Fallow` (level build), `FallowScene` (scenario), `FallowDressing` (dressing pass) |
| Tokens | `,fa_*,`; rooms 1301-1399; world 13; trip `,trip_f,` |
| Blueprints | `BP_FallowDirector`, `BP_FallowCurrent` |
| Center current | bearing 112.5 (east-south-east), 16 m from the Heartbloom, Need `,mantle,`; return 11 m out |
| Tags | `FallowArrival` / `FallowReturn` (TargetPoints); `FallowScar` (hidden once `,cipher,`: the Order's amber and the Cipher's red lights, the horn's hum); `FallowBloom` (shown then); `FallowGate` (the shutter, hidden at `,fa_horns,`); `FallowFeed` (the Cipher's light on the Adjutant, hidden at `,fa_quiet,`); `FallowHall` (the Assembly's door, hidden at `,adjutant,`); `FallowClock` (the Clockhouse's door, hidden at `,fa_record,`); `FallowAdjutant` (the boss); `FallowPetals` (the blossom's shells: kept on Physis, shown once `,cipher,`); `FallowTraceRamp`; `FallowHush` (sounds faded at `,cipher,`), `FallowClearSound` (faded in then); `FallowSun` |
| Runner, tests | `Saved/Fallow/run/live.sh OP...`, `pie_fallow.py`, `voice.sh`, `fps.sh`, `shot.sh` |

## Places (all in `Content/Python/physis_fallow_plan.py`; x north, y east, metres)

The Verge (arrival, south) → the Parkway → Orchard Square (camp; the depot, the orchard, the seed kiosk) → the Cut
(canal, x −150; the tramway's pier at y 24) → the Crossing → four places in any order: the Lido in Founders' Park
(west), the Bowl (east), Central Station's cutting and signal cabin (north-east), the Mast on Exchange Square
(west-north-west) → Capitol Avenue → the Close (ring, x 340) → the Assembly (hall in the ring's north wall). Optional:
the Clockhouse in the Old Quarter (south-west, south of the Cut).

## Locks (every one an ability learned elsewhere; none in the order Ardent or Aithra used)

| Place | Locks, in order | Tokens |
| --- | --- | --- |
| The Cut | **Resonance Link**: a knot over the tramway's surviving pier (she lands on its top), a second over the north bank. The map's barrier, never changed; steps out of the bed lead only south | `,fa_cut,` (the director gives it when she first stands north of it) |
| The Lido Repeater | **Trace Reading**: the footbridge from the east rim to the Rock stands only in the past (`,fa_walk,` on first reading); **Settle**: the Order's barricade across the Rock's breaker (`,fa_lwall,`); the breaker (BP_Switch, Need `,fa_lwall,`) | `,fa_rep1,` |
| The Bowl Repeater | **Light Step**: the Order's lattice across the stage's wing (`,fa_blat,`); **Resonance Link**: the Repeater's feed (source on the stage, Need `,fa_blat,`) carried to the lighting mast on the rim (relay) and down into the tram feeder's earthing post (socket) | `,fa_rep2,` |
| The Station Repeater | **Reweave**: the signal bridge's fallen span (`SM_AW_SignalSpan`, `,fa_span,`); **Dissonance**: the Repeater on the cabin's deck sealed in the Cipher's carrier (BP_Unison shell wide enough to hold the breaker, `,fa_sfield,`); the breaker (Need `,fa_sfield,`) | `,fa_rep3,` |
| All three | BP_Requirement | `,fa_quiet,`: the Cipher no longer mends the Adjutant |
| The Mast | Five sections up the west face: 0 the Order's barricade across lane B (**Settle**, `,fa_mbar,`); 1 both flights stand only in the past (**Trace Reading**, Need `,fa_mbar,`); 2 a lattice across lane B (**Light Step**, `,fa_mlat,`); on the third gallery's landing the Cipher's carrier (**Dissonance**, `,fa_mfield,`); 3 fallen: a knot outside the fourth gallery's landing (**Resonance Link**, Need `,fa_mfield,`); 4 stands. The Crown: four horns (BP_TrainingDrone targets, the sidearm only) and their guard (room 1351). Exchange Square's own guard is room 1381 (`,fa_xg,`) | `,fa_horns,`: the Close's shutter lifts; the lift runs |
| The Close | The Adjutant (140, kind 1, guard Settle). While `,fa_quiet,` is not held the director mends it to 140 and, the first time she comes within 28 m, says so (`,fa_seen,`) | `,adjutant,`: the Assembly's door opens |
| The Assembly | BP_Stilled stage at the Redoubt's door (shown at `,adjutant,`, hidden at `,cipher,`): Roth's lines; its last line gives `,fa_roth,`; its Key is `Redoubt` (voices `person_key('Redoubt', k)`). Then **Settle** on the Cipher (BP_SettleBarrier wearing `SM_FN_Cipher`, Need by the director: its collision and glow only once `,fa_roth,`) | `,fa_roth,`, `,cipher,` |
| End | Cassian at the Close's gate | `,fallow_done,` |

Side: Maren's request `,maren_f,` → three echoes `,fa_echo1,` `,fa_echo2,` `,fa_echo3,` (Trace Reading) → `,fa_record,`
opens the Clockhouse (Health `,aug_hp19,`, the Founders' Clock); an Order Harrow walks the Old Quarter (avoidable,
`,fa_harrow,`). Tiller's request `,tiller_f,` → the seed kiosk's lattice `,fa_kiosk,` → the seed tin `,fa_seed,` →
`,fa_planted,` (the director, once the Cipher is settled and TillerThanks met). Caches `,fa_cache1,`..`,fa_cache5,`;
sealed vaults `,fa_seal1,` `,fa_seal2,` (`,fa_sealgift1,` `,fa_sealgift2,`); Health `,aug_hp20,` (the Adjutant's
Seal). Encounter tokens: `,fa_bank,` (1301, the Cut's north bank) `,fa_lg,` (1311) `,fa_bg,` (1321) `,fa_sg,` (1331)
`,fa_gg,` (1341, the gate) `,fa_horns,` (1351) `,adjutant,` (1361) `,fa_harrow,` (1371). Quest latches
`,fa_q_*,`; `,fallow_seen,`; `,fa_currenthint,`.

## Meshes (Blender, `Tools/fallow_meshes`; conventions are Arche's)

Borrowed: the Grove's machines (`SM_GE_*`, the Order), plants (`SM_GV_*`) and scans (`SM_GS_*`); Halcyon's flight
(`SM_HN_Flight`), houses, office, clocktower, lamp, bollard, speaker; Ardent's houses, store, station, lorry, wagon,
pole, sign, tent, water tower; the Grove's overpass, ruins, labs, greenhouse; Morrow's school; the Conclave's lattice
and vault door, robot (`SM_CP_Robot`: Tiller); `SM_TP_Cassian`; Halcyon's echoes (`SM_HP_Echo0-2`); the Conclave's
flowers (`SM_CV_Flowers*`), fruit tree and vines.

| Mesh | Notes |
| --- | --- |
| `SM_FT_Terrain_<i>_<j>` | Twelve tiles, world metres. Vertex colour R meadow turf, G trodden earth, B gravel/ballast, A 1 − charged; uv u asphalt, v paving (the Lido's tiles, the cutting's ballast, the Close's flags) |
| `SM_FT_Canal`, `SM_FT_Disc` | The Cut's stream, world metres; a 1 m disc of water (puddles after the rain, the Lido's lily pool, fountains) |
| `SM_FT_Petals` | Five shells round the origin, as Aithra's rain (uv as there): the blossom, `MI_FA_Petals` |
| `SM_FN_Block0`..`3` | Ruined city blocks, base pivot at the footprint's middle, front +x; sizes are depth (x) × width (y) × height: 0 a five-storey brick-and-concrete frame 16 × 24 × 18 m (stair core to 20.6), its front −y corner collapsed; 1 a three-storey rendered terrace 12 × 20 × 11 with shop fronts; 2 an eight-storey tower 18 × 18 × 28.8 (core to 31.4), the top two storeys a bare frame; 3 a one-storey arcade of shops 10 × 28 × 5.3. Rubble and built-in ivy reach up to 3 m outside the footprint. Roof rectangles the scatter plants on: `kit.ROOFS` (z, x0, x1, y0, y1 in the mesh's frame); roof heights also in `structures.CONTRACT[...]['roof']`; footprints `land.BLOCKS` |
| `SM_FN_Tram`, `SM_FN_TramMast`, `SM_FN_Pier` | A tram car 14 × 2.6 × 3.6 m (base pivot, x along it); a catenary mast 8 m, pivot at the pole's foot, its bracket arm 3 m toward +y; the tramway's pier: 3 × 3 m top (3.4 with its cap), `CUT_DEPTH` + 0.3 tall, pivot at the foot's middle |
| `SM_FN_Repeater`, `SM_FN_Breaker`, `SM_FN_Barricade`, `SM_FN_Horn` | A Repeater: a relay mast 9 m on a footing, two dishes, a red lamp (glow slot); its breaker (BP_Switch wears it; flat faces +x; 1.5 m); the Order's barricade, 8 m along y, 1 m deep, 3.6 m tall (BP_SettleBarrier); a public-address horn on a 5 m pole (Roth speaks through it; base pivot) |
| `SM_FN_Footbridge` | The Lido's footbridge, 16 m along x, 2.4 m wide, pivot at the deck's top centre, pivot 'any' (BP_Trace: needs collision) |
| `SM_FN_Rock` | The Rock: a drum `ROCK_R` in radius, `LIDO_DEPTH` tall plus a 0.9 m parapet with a gap toward +y (the footbridge lands there). Base pivot |
| `SM_FN_BowlStair`, `SM_FN_StageShell` | The Bowl's grand stair: 20 m run (x), 10 m rise, 6 m wide (6.8 with its cheek walls), fifty solid steps of 0.2 on 0.4 m, foot at −x at z 0, top at +x; pivot the footprint's middle at the foot's height. The stage's band shell: a ribbed quarter-dome 16 m wide (y), 8.6 m tall on a 0.6 m stage plinth (x −6..3), open toward +x; pivot at the dome's centre on the ground |
| `SM_FN_Walk`, `SM_FN_SignalSpan`, `SM_FN_Cabin` | The signal bridge: 12 m sections (x along), deck top `WALK_UP` over its feet, 3 m wide, railed, base pivot under the deck's middle; its fallen span, 16 m, pivot at the deck's top centre (woven twin `SM_AW_SignalSpan`, 85 blocks, from `build_physis_fallow_weave.py`); the signal cabin: a brick drum `CABIN_R` in radius with its deck `WALK_UP` up, a 0.9 m parapet with a gap toward −y (the bridge), a small glazed cabin on the +y half (x −2..2, y 2.2..4.6), a signal post at (−3.6, 1.0). Pivot the drum's centre at its foot |
| `SM_FN_Shed` | Central Station's train shed: 60 m along x, 36 m wide, 16 m tall: eleven iron arches on brick piers 1.4 m square at y ±18 every 6 m, the glass mostly gone, open at both ends and below. Pivot the middle at the ground |
| `SM_FN_Mast`, `SM_FN_Deck`, `SM_FN_Landing`, `SM_FN_LandingMid`, `SM_FN_Crown`, `SM_FN_CrownHorn`, `SM_FN_Lift` | The Mast: Aithra's Spire rebuilt as a riveted steel lattice tower (legs at ±`LEG`, galleries at `DECKS`, the Crown at `CROWN`, an aerial to 96 m), rust and old paint, red obstruction lamps; exactly the interfaces of `SM_KN_Spire`, `Deck`, `Landing`, `LandingMid` (railed across its open end and inner side), `Crown`, `Vane` (the horn: shot only; base pivot, front +x), `Lift` |
| `SM_FN_CloseFloor`, `SM_FN_Wall`, `SM_FN_Gate`, `SM_FN_Shutter` | The Close's paved court (radius `COURT_R` 30 m, top at z 0.15, pivot its middle at z 0: as `SM_KN_EyeFloor` without the hearth); a length of precinct wall 12.6 m along y, 6 m tall (spikes to 6.6), 1.3 m deep (22 round the ring; base pivot, faces +x; ivy on both faces); the gate: two piers at y ±4 either side of a 6 m opening, an iron overthrow, the passage along x; its steel shutter 6 m (y) × 6.4, base pivot (`FallowGate`) |
| `SM_FN_Assembly`, `SM_FN_AssemblyDoor`, `SM_FN_RedoubtDoor`, `SM_FN_Cipher` | The Assembly's hall, the interfaces of `SM_KN_Keep` (room x 0..10, y ±8, 8 m tall, doorway at the front's −y end y −6.8..−5.0, pivot at the back wall's foot) with a portico of six columns out to x 14 and a broken dome above (to 14.6 m); its door (1.8 × 2.8, base pivot); the Redoubt's blast door, a 3.2 × 3 m frame with a round vault door, the intercom grille at (0.19, 1.35, 1.5) and its red lamp (base pivot, faces +x: a prop, it never opens); the Cipher: a drum of nine brass code wheels in a grey-green frame on a plinth, 2.7 m tall with its red lamp (glow), 1.8 × 2.2 m, its face +x. Base pivot |
| `SM_FN_Clock`, `SM_FN_ClockDoor`, `SM_FN_Seal`, `SM_FN_SeedTin`, `SM_FN_Cache` | The Founders' Clock (Health; centre pivot, about 0.7 m); the Clockhouse's door (1.5 × 3.1 m, faces +x); the Adjutant's Seal (Health; centre pivot); the seed tin (centre pivot, 0.4 m); an Order cache (as `SM_DN_Cache`) |
| `SM_FN_Kiosk` | The seed kiosk: a small glazed pavilion 6 × 6 m, doorway +x 1.6 m wide (the lattice stands in it) |
| `SM_FN_Fountain`, `SM_FN_Bench`, `SM_FN_Bandstand`, `SM_FN_Statue`, `SM_FN_Planter`, `SM_FN_BusStop`, `SM_FN_Car0`..`2`, `SM_FN_Lamp` | City dressing, base pivots: a dry fountain 6 m across; a park bench; an octagonal bandstand 8 m; a founders' statue on a plinth, 5 m; a street planter 2 m; a tram shelter; three cars gone to rust (sedan, van, hatchback; about 4.4 × 1.8 m); a street lamp 7 m |
| `SM_FV_Blossom0`, `SM_FV_Blossom1`, `SM_FV_Ivy0`..`2`, `SM_FV_Meadow0`..`2`, `SM_FV_Wisteria` | Fallow's own plants, all solid leaf and petal clusters on `CN_Cloth` (wood on `CN_Bark`), no cards: two flowering cherries 7 m (pink) and 10 m (white); ivy: a hanging curtain 4 × 6 m (pivot at the middle of its top edge, hangs −z, faces +x), a creeping mat 5 m (base pivot), a column sleeve 1 m across and 8 m tall (base pivot, hollow middle); three meadow-flower clumps (poppy, cornflower, buttercup, about 0.5 m); a wisteria swag 6 m long (y) hanging up to 2 m (pivot the middle of the line between its ends) |
| `SM_FP_Echo0`..`2` | Not built: the echoes wear Halcyon's `SM_HP_Echo0-2` |
| `SM_FE_Adjutant` | The Adjutant, the boss (BP_TrainingDrone, 140, kind 1): the Just's command frame, a tall four-legged machine with a signal mast on its back, amber lamps, the Order's grey-green paint. Centre pivot (it hovers 380 cm) |

`Art/Meshes/Fallow/height.bin`, `height.json`, `scatter.json` as at Aithra, and `scatter_rules.json` ({mesh: [collides, cull cm, shadow]}, from land.py's RULES; the level build reads it); `height.json` carries `cutting_z` where Aithra's had `court_z`. As built 2026-11-23: 110,551 instances of 77 meshes (204 blocks, 58 houses, 7,650 trees, 62,900 grass, 16,600 flowers). The scatter (land.py `layout()`) is where the
level is made full; it must reach at least Aithra's density (93,900) and should aim for 110,000 to 130,000:
- City blocks along both sides of every road (Blocks 0-3 and borrowed houses, kept out of the park, the Bowl, the
  cutting, the Mast's and the Close's pads and every `KEEP_CLEAR`), denser toward the middle; trees growing in the
  gaps and through collapsed corners; plants on the roofs and ledges (shrubs, ferns, saplings, ivy mats at roof height).
- Cars, trams (on Tram Street and the Parkway), lamps, benches, bus stops, planters and hydrants along the roads.
- Trees: a real wood of the Grove's trees filling every block-less lot and thickening to the hills; flowering
  cherries along the Parkway, Capitol Avenue, in the orchard (rows) and the park.
- Meadow: the Grove's grass everywhere open, flowers (`SM_GV_Flowers`, `SM_CV_Flowers*`, the dandelion, periwinkle,
  sorrel, herb, nettle and weed scans, `SM_FV_Meadow*`) thick in the park, the square and along road edges; ferns under
  trees; reeds and lilies in the Cut's bed and the Lido's pool.
- Puddles (`SM_FT_Disc`) on the roads. Grass scale at most 1.2. Plants stay out of ray tracing.

## Lore (`Content/Python/physis_fallow_lore.py`; the shape of `physis_aithra_lore.py` with Ardent's stage)

`FALLOW_SCANS`, `FALLOW_GATES` (0 'Sealed Vault', 1 'Mast Horn'), `FALLOW_ENEMIES` (1 Order Wasp 5 `SM_GE_Wasp` kind
as the Kiln Guard's, 2 Order Lancet 9, 3 Order Burl 16, 4 Order Palisade 20, 5 Order Thresher 26, 6 Order Harrow 60,
7 The Adjutant 140 `SM_FE_Adjutant` kind 1; copy meshes, scales, hover heights and kinds from `ARDENT_ENEMIES`),
`QUEST_ARRIVE`, `QUEST_CUT`, `QUEST_FOUR` (the three Repeaters and the Mast), `QUEST_GATE`, `QUEST_FEED` (the Adjutant
seen mending: silence the Repeaters), `QUEST_ADJUTANT`, `QUEST_ROTH`, `QUEST_CIPHER`, `QUEST_CASSIAN`, `QUEST_DONE`,
`QUEST_CURRENT`; spots `CASSIAN_SPOT`, `MAREN_SPOT`, `TILLER_SPOT`, `CASSIAN_GATE`, `ROTH_SEAT` (where the stage's
figure stands: the Redoubt door's intercom, `(plan.ASSEMBLY[0] + 3.4, 2.0)` style, inside the hall), `CIPHER_SPOT`
(inside the hall's east half), `TILLER_DONE`; `HORN = 'SM_FN_Horn'`; `PEOPLE` rows with these keys (unique across all
levels): `CassianFallow`, `CassianWaitF`, `CassianQuiet` (not CassianDone: the Threshold has that key; gives `,fallow_done,`, Divinity 60 and a heal), `MarenFallow`
(gives `,maren_f,`), `MarenRecord` (shown at `,fa_record,`, Divinity 40), `MarenAfter` (shown at `,cipher,`),
`TillerA` (gives `,tiller_f,`), `TillerThanks` (shown at `,fa_seed,`, hidden at `,fa_planted,`, Divinity 80),
`TillerPlanted`, Roth on the horns `RothSquare` (hidden at `,fa_cut,`), `RothCrossing` (`,fa_cut,` to `,fa_horns,`),
`RothGate` (`,fa_horns,` to `,adjutant,`), `RothCourt` (kind 'radio', at `plan.HORN_COURT`, shown at `,adjutant,`, hidden at `,fa_roth,`: "Come in, then"),
`RothAfter` (the intercom, shown at `,cipher,`); `SPEAKERS = {'Roth': ('Marshal Roth', <voice>, 'human')}`, `STAGE`
(8 to 10 lines, narration rows with '' as Ardent's; the last line is narration and gives `,fa_roth,`), `STAGE_STEP`,
`stage_pages()`; `ECHOES` (keys `Market`, `TramStop`, `LastNight`; meshes `SM_HP_Echo0-2`; tokens `,fa_echo1-3,`);
`FALLOW_TUTORIALS`; `ARRIVAL_LINE`; `MESSAGES` with keys `arrive cut walk lwall rep1 rep2 rep3 span quiet horns seen
adjutant roth cipher seal clock echo record seed cache breaker_wall breaker_field feed_first lattice cipher_wait
planted`; `person_key`, `conversation_pages`, `voiced_lines`, `fallow_entries`. Maren's mesh field is `'Maren'`
(MetaHuman, `LOOKS`); Cassian's `SM_TP_Cassian`, voice `bm_daniel`, kind 'robot'; Tiller `SM_CP_Robot`, kind
'mechanoid'; Maren voice `af_aoede`, kind 'human'.

Guard sentences in the three elite and boss entries follow the others exactly ("It is guarded. The green ring beneath
it asks for Resonance Link: link it, then strike before the ring returns." / "The blue ring beneath it asks for
Dissonance: bring it inside your Dissonance, then strike before the ring returns." / "The pale ring beneath it asks
for Settle: Settle close to it, then strike before the ring returns.").

## Director (`BP_FallowDirector`, `Tools/blueprint_logic/fallow_logic.py`)

Arrival (`,fallow,` `,at_fallow,`, the first quest, the arrival line); every 0.25 s: the tags above by token;
`,fa_cut,` when her x is north of the Cut's north rim by 4 m and she is on the ground; the quests that follow a
token; the Adjutant mended to 140 while `,fa_quiet,` is not held (and `,fa_seen,` within 28 m of it once `,fa_horns,`
is held); the Cipher's barrier collision off and hidden until `,fa_roth,`; `,fa_planted,`; the stand-down at
`,cipher,` (every BP_Encounter Done, the encounter tokens given, the drones' scan tags then the drones destroyed);
the trace ramps; `FallowHush` faded and `FallowClearSound` faded in. Every 0.1 s: over 30 s from `,cipher,` the sun
warmed a little (16 to 18 lux) and MPC_Grove Heal 0 to 1 (the red seams drain). Every frame: the petals kept on
Physis (hidden until `,cipher,`), `PhysisLinkFind`, `PhysisWeaveFind`.

## Run order

As Aithra's, with fallow names:

```
PYTHONPATH=Saved/AudioTools/kokoro_venv/lib/python3.14/site-packages python3 Tools/build_physis_fallow.py --dry
blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_fallow.py [-- names | --terrain | --scatter]
blender -b --factory-startup --python-exit-code 1 --python Tools/build_physis_fallow_weave.py
python3 Tools/build_physis_fallow_map.py
python3 Tools/build_physis_fallow_textures.py
Saved/Fallow/run/voice.sh
PYTHONPATH=... python3 Tools/build_physis_fallow_audio.py
Saved/Fallow/run/live.sh textures materials weave_materials import audio map_art blueprints level
python3 Tools/blueprint_logic/fallow_logic.py            # director current physis
python3 Tools/blueprint_logic/fallow_logic.py shared hud relic
Saved/Fallow/run/live.sh scenario portal
# travel: ardent_travel.py WORLDS/ARRIVALS/DIRECTORS/TRIPS + Saved/Ardent/run/dump_stills.py, then ardent_logic.py travel
# enemies: ability_guards.py PLAN 'Fallow', then `ability_guards.py drone`
# dressing: Tools/dressing/recipes.py 'L_Fallow', survey, plan, apply
# after imports: physis_nanite.apply('/Game/Fallow')
```

## As built (2026-11-24)

- The stage's Key is `lore.STAGE_KEY` ('Redoubt'); its takes are `S_VO_TalkRedoubt<k>`.
- The Cut's knots have a 27 m range (the north bank's must not be reachable from the south bank).
- The Bowl's relay stands on the second tier beside the stair's landing, its knot 20 m up; test mark `Bowl relay`.
- The flowering trees are `SM_GV_Birch` / `SM_GV_Beech` in `MI_FA_Blossom` (`physis_fallow_level.SUBSTITUTE`); the
  `materials` operation rebuilds that material, so run `level:scatter` after it.
- The Cipher's seal (tag `FallowCipher`) is kept 600 m under the floor by the director until `,fa_roth,`.
- `,fa_maren_after,` (the director: the Cipher settled and MarenRecord met) and `,fa_planted,` gate the last rows.
- Dressing: recipe `L_Fallow`; survey, meshes and apply run in the open editor through `Saved/Fallow/run/dress_op.py`
  (write the operation into `dress_op.txt`), the planner offline. Never run a second, windowless editor (the Still
  Point dump) while the editor has L_Fallow open: the machine ran out of memory (2026-11-23).
- Frame rate and what is not yet checked: GAME_ROADMAP.md "Level 13", Status.
