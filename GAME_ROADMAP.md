# Physis — game design and development roadmap

Draft 3 · 30 October 2026 · Rebuilt as a Zelda/Metroid action-adventure; first map revised by the author

## The game we are making

A single-player third-person **action-adventure** based on **Physis**, the story in
*Fantasia*. The player is Physis: a person condensed from the living substance of
the universe, who fights her way through a war she was born to end and learns to
heal its wounds and understand the beings who caused them.

| Taken from | What we use |
| --- | --- |
| **Zelda** | Lock-on melee, a sword and a ranged tool that also solve puzzles, dungeons built around one new ability, memorable bosses, a settlement full of people worth talking to, secrets everywhere |
| **Metroid** | One interconnected map, ability gates remembered from hours earlier, shortcuts that loop back, isolation, environmental storytelling through scanning, health and resource expansions hidden off the main path |

Three things make the game its own: **Physis perceives more as she develops**
(graphics improve with abilities and levels), **people respond to spoken
conversation**, and **worlds remember her actions**.

The two main AI features are English voice conversations with NPCs and adaptive
environmental puzzles within defined terrains.

Status labels: **Author** means established by the author. **Proposed** means a
design direction for review. Nothing here changes book canon unless it says so.

## Confirmed requirements and current starting point

| Requirement (Author) | Planned result |
| --- | --- |
| Genre | Action/adventure mixing Zelda and Metroid |
| Three main destinations | Earth, the First Ones' Planet, and the Center of the Universe |
| First map | A battle station humanity uses to defend itself against the First Ones |
| First-map content | Basic movement and Divinity Sense; **no other abilities** |
| Physis fights | She wields a **sword** or a **gun**; both ways of fighting are introduced on the first map |
| Center art direction | Realistic cel shading |
| Different shading per destination | Each has its own material, lighting, color, and visual treatment |
| Graphics improve with abilities and levels | A persistent progression in visual richness and perception |
| Spoken AI NPC dialogue | Microphone input and spoken English responses; no typing required |
| Living terrains | Defined terrain identities with puzzles that react to player actions |
| MetaHuman characters | Use MetaHuman where appropriate for human characters, with animation support |

Current project: Unreal Engine 5.8, Blueprint-only (no `Source` folder), still
booting the template level `Lvl_IntroRoom`. The editor MCP connection works. Physis
exists as a MetaHuman (`MH_Physis`) with an outfit and a preview studio level. She
has no gameplay character, locomotion set, weapons, or combat animation. No game
systems or playable level exist yet.

The editor needed a temporary NVIDIA rendering workaround during setup. Stable
rendering is an early prerequisite for judging art direction. See
[the connection notes](Tools/UNREAL_CONNECTION.md).

## Story adaptation

Source: *Fantasia*, “Physis,” printed pages 87–120. The document is story reference;
the author's requests define the game requirements.

| Book foundation | Game adaptation |
| --- | --- |
| Divinity is the living substance permeating the universe | It connects perception, abilities, dialogue context, and world reactions |
| Physis is condensed at the absolute center; “learning herself as she moved” | Short birth opening, then straight to the first map; her power is real but unlearned |
| Her first act is at the Meridian Front, year 2312, eleven years into the war | The first map is set there: **Meridian Station** |
| Control “absolute in the technical sense,” yet uncertain “about almost everything specific” | Mastery means understanding, not raw power: see [Why Physis has limits](#why-physis-has-limits) |
| Humans: the Wise and the Just. First Ones: the Serene and the Vigil | Encounters show different fears rather than good against evil |
| Kairos, Cassian, and Aeon are central figures | Preserve their roles and motives. Book forms: Kairos is a human historian, Cassian a Robot, Aeon a First One |
| The dismantling: seventeen human installations, fewer and older First One ones | The dungeon structure of the game |
| Hardened facilities force her to enter the minds of those inside | The defining dungeon twist: Inner Installations |
| “She sat with it” — grief beneath ideology, not removed | Boss resolution mixes combat with a spoken final stage |
| The offer, the holdouts, integration, the Cosmoforms, creation | Late game and epilogue, including her uncertainty over the holdouts |

Canon notes:

- **Weapons.** In the book she never fights this way. Sword and gun are an author
  decision for the game. Proposed reconciliation: both are *ordinary* human weapons
  at first, and Physis fights to protect people until she learns a better way. The
  book's refusal to destroy then becomes something she grows into rather than
  something the action contradicts.
- **Dates.** The book says the war began “in the three hundred and first year after
  Divinity's discovery,” but also dates discovery to 2187 and the first engagement to
  2301. The game uses the calendar year 2301 and avoids the other phrase.
- **“Second hardest decision.”** The book calls the holdouts her second hardest
  decision and never names the hardest. Proposed: leave it unspoken until the ending,
  when she leaves her universe. The author should confirm.
- **How the war began (Author, 2026-11-21; book ch. III-IV).** Humanity found Divinity, saw that someone else was
  already working it, called that someone "God", and tried to reach it for fifty-two years. The First Ones did not
  answer, afraid of being blamed for everything they had done to human history; humanity blamed "God" anyway. In
  2301 the First Ones struck first, without warning: a human research fleet in the outer spiral arm, eleven vessels
  gone in minutes. Humanity mobilised. So no level may have humans fire the war's first shot: human ships over the
  First Ones' worlds (Asteria's, eleven years ago) came in answer. The book is `Fantasia.pdf`, beside the project folder.
- **Elder homeworld.** The First Ones' Planet is an adaptation; the book uses
  “sovereign space.” Earth and that planet concentrate events that span stations,
  fronts, and several star systems. The Center is a cosmic place, not a planet.

## Opening

Order, as proposed: **brief birth at the Center → Meridian Station (first map) →
Center hub → wider exploration.**

The author placed the station first and put Physis on it with Divinity Sense. She
has to exist by then, so this draft keeps her birth as a short non-interactive
opening, which also matches the book's order. It replaces the earlier order where
the station came first and birth followed it. Draft 2's rule of no abilities on the
station, and the framing of the station as a war impression, are withdrawn.

### Birth (about one minute, not playable)

Darkness, then the Center in full realistic cel shading. She opens her eyes “as a
convenience,” sees the universe, and feels everyone's wounds at once. One wound
burns brightest: the Meridian Front. She rises and moves. Cut to the station.

### Why she starts weak

She arrives condensed into a body for the first time, in a corridor, in a fight.
She knows what she is and almost nothing about how to do it. Reaching for Divinity
here feels like shouting in a room of people screaming. Perception is the one thing
that works, because perception is what she is. Everything else she does on this map,
she does with her hands.

## First map — Meridian Station

**Goal:** in 25–35 minutes, teach movement, scanning, sword, and gun, and prove the
Zelda/Metroid structure in miniature. Physis has **no abilities except Divinity
Sense**. Dodge, jump, and mantle are basic movement, not abilities.

The station is a defensive fortress of the human fleet: mixed crew of humans, Robots,
and Mechanoids, boarded by First One warriors and their AL forces, with Mechas among
the attackers. Art direction: grounded, heavy, worn after eleven years of war, with
the First Ones' ships filling every viewport. It is authored as a compact map that
loops back on itself, not a corridor.

| # | Space | Teaches | Beat |
| --- | --- | --- | --- |
| 1 | Breach Deck | Look, run, jump, mantle, crouch through wreckage | She arrives in the hull breach. Crew shout at a stranger in pale clothes and keep moving |
| 2 | Damage Control | **Divinity Sense** | A sealed door and a sparking panel. Scanning shows which conduit is live and which route is safe. Scan narration is spoken |
| 3 | Crew Ring | Dodge; scanning people | Injured crew; first brief voice exchange when the pipeline is ready. Scanning an enemy shows its weak point |
| 4 | Armory | **Gun** | She takes a fallen marine's sidearm. AL drones at range. A jammed door release across a gap can only be shot, so the gun is also a tool |
| 5 | Boarding Spine | **Sword** | A First One warrior's guard shrugs off gunfire. Station boarding blade on the wall. Melee, lock-on, block, and timed deflection |
| 6 | Reactor Gallery | Sword and gun together | Mixed fight: shielded warriors close in while drones hold the far side. Neither weapon alone is efficient |
| 7 | Service Loop | Shortcut | A hatch only openable from this side drops back to Damage Control. Past it: a Divinity-sealed door she cannot open yet, plainly marked on the map |
| 8 | Fleet Bridge Approach | Exam | **Mecha Breacher** boss. Scan finds the seam, gun opens it, sword exploits it |
| 9 | Observation Deck | Story climax | Canon scene: Divinity between the fleets settles without her meaning to. Weapons lose coherence. “I am not your enemy, and I am not your ally, and I need you to listen” |

**Divinity vault (Author, 2026-11-03).** The sealed door in Damage Control, whose
scan tells the player to remember it, is the map's payoff for paying attention.
Spending Divinity at the Reactor Gallery node raises the platforms, opens the Fleet
Bridge door and, with a line that the Service Loop and a sealed door far behind have
answered, unseals both: the empty Service Loop corridor and the vault door it leads to.
Behind that door is a small lit vault with the **Life Augmentation**: walking over it
permanently gives Physis a Health Tank (maximum health 10 → 20) and fully heals her.
It is optional, saved as the `,lifeaug,` progress flag, kept across respawns and
save/load, and shown on the HUD as a reserve tank icon under the health bar (see
Health Tanks).
It has its own Logbook entry, picture and narration like every item.

The involuntary settling at the end is not an unlock. She cannot repeat it, which
gives her a concrete goal: learn deliberately what just happened by accident. Then a
Divinity current pulls her back to the Center. It takes her as soon as the line has
been read (Author, 2026-11-07): the message stays 8 s, then the Center loads, with no
wait after it (it was 13 s).

**Station fights (Author, 2026-11-07).** A drone fights only while Physis is inside
its own room. From the next room, or through an open door, it stays where it is and
does not shoot, so drones no longer wreck themselves on the walls trying to reach her.
The moment she steps in, the room's drones warn and attack. Station drones fly level
and go around obstacles such as the reactor core, so only combat destroys them, or a
drone truly stuck inside the floor or a wall. The Mecha Breacher shows no
on-screen marker: the scan and its hit lines ("The front armor turns your attack...")
are how the player learns its weak point.

A fight room's door opens only when every drone of that room is destroyed, so no drone
may start inside a solid part (author's playtest, 2026-11-07: the Drone Hangar's door
never opened). One hangar drone was placed inside a pillar, rose out of it through the
ceiling and followed her out of sight and reach. It now starts between the pillars,
and the room generator keeps drones clear of them.

Acceptance criteria: a new player can finish the map using only movement, scan, sword,
and gun; each weapon is required at least once and useful in every later fight; no
ability beyond Divinity Sense is reachable; the player has seen one shortcut and one
unopenable door; the map works with both gamepad and keyboard; and progress survives
save and reload.

## Divinity Sense

Divinity Sense expresses Physis perceiving Divinity. The concept art deliberately has
no helmet or device, so it is presented as innate perception, not an object. It was
renamed from the working name “Scan Visor” (Author, 2026-11-07), a term strongly
associated with *Metroid Prime*. Internal names keep the old one (IA_ScanVisor,
ScanVisorOn, T_Ability_ScanVisor); players never see them. Saves made before the
rename have their Logbook text updated when they load.

- Hold to enter scan mode: over-the-shoulder view, color drops back, targets glow.
- Aim, hold on a target, and get progress and completion feedback.
- Every result is spoken; optional text remains available. Reading is not required.
- Works on environment, people, and enemies: identity, condition, disturbance, and
  weak points. Enemy scans give a real combat advantage, so it is never just lore.
- Scanning is usable during combat at a cost: time moves on and she is exposed.
- Discoveries persist and fill a Codex. Repeat scans skip the introduction.
- Essential facts come from authored data; AI may only rephrase them. Decorative
  objects are never required. Upgrades add what it can see, not new buttons.

## Fighting

Combat is third-person, lock-on, and readable: Zelda's clarity with a rhythm built
on switching between two weapons. Both are always available. The player chooses
freely, and encounters reward using both.

| | Sword | Gun |
| --- | --- | --- |
| Role | Close pressure, guard break | Range, weak points, crowd control |
| Risk | Close to danger | Heat builds; overheating locks it briefly |
| Defense | Timed deflection returns energy shots | None; relies on dodge and spacing |
| Exploration use | Cut cables and growths, strike switches | Hit distant switches, trigger mechanisms |
| Later growth | New techniques, and each ability adds a sword application | New firing modes, as Metroid's beam upgrades |

Rules:

- Basic attacks stay fun for the whole game; abilities extend them, not replace them.
- Every enemy has a health bar and a **Coherence** bar. Damage wears down health;
  scanned weak points, deflections, and well-chosen weapon swaps break Coherence for
  a big opening. On the first map this is plain stagger. Once she has learned to
  settle, breaking Coherence becomes the route to the non-destructive ending below.
- Sword and gun are also keys, so combat and exploration share a vocabulary.

**Lethality (Proposed, needs author decision).** AL are tools and can be destroyed.
Against living enemies she begins by fighting to stop them; after the first map,
defeated warriors are disarmed and withdraw rather than die on screen. This keeps
the action hard-hitting and stays true to “Destruction was not the right word.”

Enemy roster from the book's living ones: **AL** (drones and soldiers, no will,
first encounters), **First One warriors** (“native form” humans never captured, so an
art challenge rather than a monster), **Mechas** (ancient, proud, heavy elites),
**Robots and Mechanoids of the Just** (later human opposition), **Lightforms**
(shimmering, near instant, late hunters). AL that survive to the end face the book's
offer of choice, which gives every earlier fight a retroactive sting.

## Why Physis has limits

Her power is absolute; her understanding is not. The book supports this directly: she
is “uncertain about almost everything specific.” What she forces, she wounds, and
forcing Divinity is exactly what she came to stop. So:

- **Abilities are understood, not found.** Each one comes from a person, people, or
  event that taught her something, never from a chest. The map still treats it like a
  Metroid item, as a door that finally opens.
- **Levels are Understanding.** Earned through exploration, healing, and listening,
  with enemies as a minor source. They raise visual perception and small stats; they
  never replace ability gates, so grinding cannot skip anything.
- **Failure is diegetic.** Health is **Composure**: she feels everyone's wounds, and
  too much overwhelms her. At zero she scatters and re-condenses at the last **Still
  Point**, a pocket of peaceful Divinity that serves as save room. Composure Tanks
  (healed wounds) and Focus expansions are hidden off the main path.

## World structure

**The Center is the hub**, and the worlds interlock. Draft 2's line of Earth → First
Ones' Planet → returns made the Center a bookend; a Metroid needs the map to fold back
on itself. Divinity currents connect the Center to every destination, and each world
holds doors that only the other world's abilities open.

| Place | Terrain vocabulary | Shading identity | Role |
| --- | --- | --- | --- |
| Center of the Universe | Divinity currents, condensed-matter islands, memory spaces | **Author:** realistic cel shading with believable scale, deliberate light and shadow bands, restrained volumetrics | Hub, Still Point network, grows with each return, finale |
| Earth | Reclaimed cities, forests, flooded research sites, damaged infrastructure | Warm, painterly, soft shading, rich organic detail | Water, roots, energy; Just installations and their people |
| First Ones' Planet | Ancient terraces, crystal, suspended architecture, immense ruins | Cool palettes, sharp value bands, luminous edges | Resonance, light, alignment, shifting architecture; Vigil and Serene |

Smaller locations reachable from the hub:

- **Meridian Station:** first map, and revisited. New abilities open the sealed door
  from the first hour and change what the survivors say.
- **The Conclave:** the Wise's station. This is the game's Kakariko: the mixed
  community, Kairos, the silent old Mecha in the corner. It concentrates voiced NPCs
  in one bounded space, which is also the cheapest way to make voice AI feel rich.
- **The Threshold:** neutral space for the Reckoning and the Offer. Its Observatory is
  where Divinity was first detected.

All terrain and shading above except the Center remain proposals until the author's
terrain definitions refine them. Regions are bounded and connected; full planets and
spaceflight are out of scope.

### Installations are the dungeons

| Type | Count (Proposed) | Size | Purpose |
| --- | --- | --- | --- |
| Great Installation | 6: 3 Earth, 3 First Ones' Planet | 45–90 min dungeon | One new ability, one boss, one map-opening shortcut |
| Hardened Installation | 2 of the above | Adds an Inner Installation | See below |
| Minor node | Remaining human and First One sites | 5–10 min room, like a shrine | Optional-feeling puzzle, Composure or Focus reward; a threshold is required for the ending |

Together they keep the book's count: seventeen human sites, fewer First One sites,
all placed on the two worlds. The four star systems become four regions. This is a
deliberate adaptation choice for the author to approve.

**Inner Installations.** At a hardened facility, Physis cannot undo it from outside
and must enter the mind of someone inside. The mind-space is a dungeon built from that
person's memory, with its rooms made of what they lost. Its boss is the grief itself:
fight until it stops attacking, then **sit with it** through a spoken final stage.
Sword and gun will not finish it. The book's honesty stays: it “was not enough to
change all of them,” so some people are not reached, and the game says so.

## Abilities and progression

One ability each, taught alone, then combined. Each must work in **traversal,
combat, and puzzles**, which is what makes Metroid gates and Zelda dungeon items feel
earned.

| Order | Ability (working names) | Learned from | Traversal or gate | Combat | Puzzle | Visual stage |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | None; sword, gun | Meridian Station | Physical only | Base kit | Shoot, cut | Grounded station |
| 1 | **Divinity Sense** (Author) | Innate, first map | Reveals clues and routes | Weak points | Read the room | First perception layer |
| 2 | **Settle** | Learning what happened at Meridian | Dissolves weaponized barriers | Breaks Coherence; disarms without destroying | Calms hazards | Center fully realized |
| 3 | **Light Step** | Lightforms at the Conclave | Dash through gaps and grates | Dodge through attacks | Timed light routes | Depth and color |
| 4 | **Resonance Link** | The Wounded Grove, Earth | Pull along connected nodes | Tether enemies together | Redirect flows | Motion, responsive surfaces |
| 5 | **Trace Reading** (scan upgrade) | Kairos and the Wise | See the past of a room; hidden paths | Predict attack patterns | Past and present overlay, Zelda's dual worlds | Memory layers |
| 6 | **Dissonance** | Aeon; preparing the Reckoning | Hold open hostile zones | Field where enemy weapons falter | Sustained zones | Lighting depth |
| 7 | **Reweave** | First Ones' ruins | Restore bridges and structures | Rebuild cover, repair allies | Structural puzzles | Complete geometry, ecology |
| 8 | **Sit With** | First hardened facility | Opens Inner Installations | Ends grief bosses | Mind spaces | Interior worlds |
| 9 | **The Weight** | The holdouts | None. Story only, then never used again | None | One intimate act | Full expression |

Order after Settle can branch: the player chooses which world to pursue first, as in
Metroid's better non-linear entries, and the progression graph must keep every order
solvable. Sequence breaks are welcome where they do not skip story.

The Weight is the game's moral peak. The player must perform the book's “most intimate
violation” personally, slowly, with no reward and no fanfare, and the game does not
congratulate them. Refusing is not canon, so it is not an option; Physis's doubt
afterwards is not resolved.

### Improving graphics

Visual growth is an expression of perception. Major stages follow abilities; smaller
steps follow levels. It has two independent inputs: **Physis's mastery** and **local
world condition**, so returning with more mastery reveals more even in an unhealed
area, and healing an area changes it too. Hardware quality settings stay separate
from story progression. Essential clues and combat tells stay readable at every
stage. Budget the richest stage first, and prefer authored reveals over regenerating
assets per level.

#### Fidelity ladder (Author, 2026-11-03)

Physis starts the game at **LOD 2**. The next three upgrades each raise everything on
screen together, ending at **max graphics**:

| Stage | Name | Reached | Mesh detail | Texture detail | Detail and view distance |
| --- | --- | --- | --- | --- | --- |
| 0 | LOD 2 | New game, Meridian Station | Mesh LOD 2 (static and skeletal) | Mips biased down 2 | Low detail, 60% view distance |
| 1 | LOD 1 | Defeating the Mecha Breacher | Mesh LOD 1 | Mips biased down 1 | Medium detail, 80% view distance |
| 2 | Full detail | Learning Settle (Center of the Universe) | Full LODs | Full textures | Epic detail, full view distance |
| 3 | Max graphics | Learning Light Step (the Conclave) | Full LODs | Full textures | Epic detail, 140% view distance |
| 4 | Beyond max | The Reckoning (the Threshold, Author 2026-11-20) | Full LODs | Full textures | Epic detail, 200% view distance; Graphics Quality offers Ultra (Cinematic), by choice |

Meridian Station plays at stage 0 from the opening cinematic onward, and the boss
kill moves the rest of the level, including the Observation Deck ending, to stage 1.
The stage is derived from progress flags, so loading a save restores it. Leaving play
restores full detail, so the editor and menus are never left degraded: full detail
uses Epic detail mode, the editor's own level (Author, 2026-11-04). The Center of the
Universe is always at least stage 1, and learning Settle there reaches stage 2.
Learning Light Step in the Conclave reaches stage 3, and the Reckoning at the Threshold stage 4 (level 10).

**Graphics Quality unlocks with the stages (Author, 2026-11-04).** The pause menu's
Graphics Quality offers only the levels the story has reached:

| Stage | Quality levels the player can choose |
| --- | --- |
| 0 | Low |
| 1 | Low, Medium |
| 2 and 3 | Low, Medium, High |

Trying to go above the unlocked levels shows "Higher quality unlocks as the story goes
on." When a new level unlocks, Quality switches up to it by itself, unless the player
chose a lower level, which is kept. The game always uses the lower of the player's
choice and the unlocked level, so loading an earlier save or a new game lowers it
again. Low, Medium and High are the engine's Medium, High and Epic scalability for
shadows, effects, post-processing and textures. Low and Medium also lower detail mode
the way the engine does (objects marked high or Epic detail are hidden), never above the stage's own
detail. Leaving play puts back the quality settings from before play, recorded when
the level started (in the editor, its own launch settings), so a test never leaves the
editor degraded or raised above them.

**High from Settle on (Author, 2026-11-06).** Once Physis learns Settle, the game plays
at High by default for the rest of the game: in the Center from that moment, and in
every later level. Each new level keeps the stage at 2 or above while `,settle,` is in
the flags, and its own level flag counts as at least stage 2 (the way `,center,` gives
the Center at least stage 1). The default choice stays High (`QualityWanted` 2), so
only the player's own lower pick in the menu lowers it.

Implementation: `PhysisFidelity` (the stage, in `center_overrides.py`) calls
`PhysisFidelityApply` on `BP_Physis` whenever the stage changes. That sets
`r.ForceLOD`, `r.SkeletalMeshLODBias`, `r.MipMapLODBias`, `r.ViewDistanceScale`, the
Quality cap, the `sg.*` quality groups and `r.DetailMode`. `PhysisFidelityReset` runs at
End Play. The player's choice is `QualityWanted`, saved in the settings slot; `Quality`
is the level in use, shown by the menu. These functions and the settings functions
(`PhysisSetting`, `PhysisSettingsApply`, `PhysisSettingsLoad`, `PhysisSettingsSave`)
are written by `Tools/blueprint_logic/quality.py`. The HUD checks the stage every frame
and applies it only when it changes.

### Loading screen (Author, 2026-11-07)

Every level load shows a loading screen: New Game, Continue and Load Game from the
menus, the Divinity currents between levels, and the reload after a death. The author
asked for "some form of loading bar ... until everything is loaded". It is deep navy
with the destination's name in gold (Meridian Station, Center of the Universe, The
Conclave; none for the main menu), a thin gold bar with a soft light running along it,
and LOADING under the bar.

The bar has two parts. While the map loads (about 80% of the bar) it is timed from how
long that map took to load last time on this machine, so it reaches the end about when
the load does. After the load the screen stays until the new level has settled: no
packages loading, no shaders compiling, no texture or mesh detail still streaming in.
That last part of the bar follows the work left. Then the screen fades out over half
a second. Meanwhile the world is paused and the player's input is held, so the opening
cinematic, timers and enemies start only once the player can see them, and a loaded
save has already put Physis in place. Typical times in the uncooked test build:
Meridian Station 4.4 s to load and 1.1 s to settle, the Center 4.5 s and 1.1 s.

Implementation: C++, `Source/Physis` `UPhysisLoadingScreenSubsystem` (a game instance
subsystem). The engine's MoviePlayer draws the screen during the blocking load, and
the same screen is a viewport overlay afterwards. Learned load times are kept in
GameUserSettings.ini, `[Physis.LoadingScreen]`. The console variable
`physis.LoadingScreen` is 1 by default (on in the game, off in Play-In-Editor, which
does not load maps the same way), 2 also shows it in Play-In-Editor after an
OpenLevel, and 0 turns it off. The Windows package must compile it with MSVC, like the
Steam Input code.

### Combat controls and defence (Author, 2026-11-03)

- Controller: **RB** light attack, **RT** heavy attack, **B** parry or dodge. B parries
  when an attack is about to land (a drone bolt within 650 units or a drone within 330)
  and dodges otherwise. Keyboard keeps Left Mouse, Middle Mouse or F, Right Mouse and
  Left Alt.
- **Abilities on a pad (Author, 2026-11-20):** **LB** uses the selected ability; **D-pad left and right** choose
  it among those she has learned, in the order she learns them: Settle, Mend, Light Step, Resonance Link, Reweave,
  Trace Reading, Dissonance, Sit With. A newly learned ability is selected at once, and after a level loads the last
  one learned is. A strip above the weapon panel shows the selection: LB, its name, its keyboard key, and the D-pad's
  left and right once there are two to choose from. The keyboard keeps its own key per ability (V Settle, Z Mend,
  X Light Step, G Resonance Link, B Reweave, T Trace Reading, C Dissonance, H Sit With). The abilities' old pad
  inputs are gone (LB Light Step, D-pad left Mend and the Sit With hold, D-pad right Settle, L3 Resonance Link, R3
  Reweave, the D-pad down and up holds for Trace Reading and Dissonance), so L3 and R3 are free (L3 is the run
  toggle since 2026-12-06) and the D-pad's up and down are taps again: switch weapon, reload. Prompts write an
  ability's input as `<key> / |LB|` (Settle's
  learned line adds how a pad chooses). The cycle is `ABILITIES` in `Tools/blueprint_logic/pad_abilities.py`
  (BP_Physis `AbilityPick`, `PhysisAbilityCheck`, `PhysisAbilityStep`, `PhysisAbilityUse`; HUD `DrawAbility`); a
  later ability joins it with a row there and a rerun of its `physis hud` parts.
- **Divine Parry (an assist, Off by default):** when a hit lands that Physis did not
  parry herself, she parries it automatically if she has 5 Divinity, spending it. A
  manual parry costs nothing. It was on for everyone, which made fights far too easy,
  since drones drop Divinity and every parry ends in the cyclone counter (Author,
  2026-11-09). It is now the last option in Settings, "Assist: Divine Parry", and it
  starts Off, settings saved before included.
- Every parry is a dramatic beat: slow motion, a strong camera shake, sparks and a
  layered impact sound, then a fast cyclone counter that deals heavy damage.
- **Death:** when her health runs out she falls, and she rises at her last checkpoint
  as soon as she has landed (1.8 s, Author 2026-11-04), with full health and her
  progress kept. On the station that is the Breach Deck; in the Center it is the last
  Still Point she reached.
- In-game text names actions, not keys or buttons, because the player may be on a
  controller. Only tutorial prompts and the pause menu's controls list show inputs,
  and their controller glyphs come from Steam Input, so they match the pad in use
  (Xbox, PlayStation, Switch, Steam Deck). Without Steam, the Xbox glyphs are used.
  Every pad input has a glyph: face buttons, shoulders, triggers, both sticks and stick
  click, all four D-pad directions, Start (Menu) and Select (View). Prompts write them as
  tokens such as `|A|`, `|DR|`, `|Menu|` or `|View|` (HUD `DrawPadGlyph`).

### Enemy moves and their warnings (Author, 2026-11-22)

Author: "All enemies have 1 move. I need 5 distinct moves by every enemy in the game and they should show that
they're about to hit some moments before they do so the player can dodge if they're fast enough." Every enemy is a
`BP_TrainingDrone`, so the moves live there (`DroneMove`, called by `DroneThink` where it used to warn and attack).

| Move | Warning | What shows, then what happens |
| --- | --- | --- |
| Strike | 0.6 s | A red beam along its line while it draws back; then it darts 3.8 m along it |
| Sweep | 0.85 s | A disc round the enemy; everything inside is hit |
| Bolt | 0.6 s | A thin beam on her; then one bolt (three from a boss) |
| Volley | 0.9 s | Three beams in a fan; then three bolts 0.22 s apart |
| Slam | 1.0 s | It rises and a disc marks where she stood; then it lands there |
| Rush | 0.8 s | A broad beam; then a rush along it of up to 11 m |
| Roar | 1.2 s | A wide disc round the animal |

- Machines and spitting animals have Strike, Sweep, Bolt, Volley and Slam; other animals have Strike, Sweep, Slam,
  Rush and Roar. Up close the turn goes Strike, Sweep, Slam; at range Bolt, Volley, Slam (or Rush, Roar).
- The mark is `BP_EnemyTell` (a glowing cylinder that harms nothing): it goes from amber to red over the warning and
  out as the blow lands. The quick kind winds up 20 % faster. A stun ends a move.
- Damage, the pause between attacks, elements and the parry rules are as before. Her dodge is safe for 0.6 s.
- Script: `Tools/blueprint_logic/enemy_moves.py` (`tell`, `drone`). The Blueprint as it was:
  `Saved/Moves/backup/`.
- Play checks (2026-11-22): on Halcyon a Burl cycled Volley, Slam, Strike, Sweep and hit a standing player each
  time; dodging 0.3 s into each warning avoided Slam and Strike and took one bolt of a Volley (a straight back-step
  stays in the fan). On Arche an animal opened with Rush, then Slam, Strike, Sweep. No Blueprint runtime errors.
  Not checked: Roar, the single Bolt, bosses, how the ground discs read on screen, and a fight by hand.
- A level open in the editor while `BP_TrainingDrone` compiles loses its placed enemies in memory: reload it.

### The elemental monsters on the ground (Author, 2026-11-28)

Author: "We need to make the creatures have proper attack animations that stay on the ground at ALL times unless
they jump. Create these animations and completely rewrite their logic." And, the same day: "add some elemental
attacks as well to the 7 creatures only. Like the Lion can breath fire, the dragon can cast Thunder etc."

The seven monsters (Pyre Lion, Storm Drake, Gale Mantis, Rime Mammoth, Gloom Toad, Seraph, Night Fiend) no longer run
the air-swimmers' logic. `BP_TrainingDrone`'s Tick sends an enemy that stands (`Footing` 2) to `CreatureThink`
(`Tools/blueprint_logic/creatures.py`, whose docstring is the reference); machines and animals are untouched.

- **On the ground.** Three rays (middle, fore, hind) find the ground; a four-legged body takes the slope's pitch; it
  is never pitched to look at her, never lifted or shrunk by code. It turns at its own rate, walks up to its reach,
  backs off inside half of it, stands, and walks home when it has lost her. Each goes at its own pace, slower than
  the 300 cm/s the swimmers' logic gave it, because a walk has to show it without sliding: lion 190, drake 200,
  mantis 250, mammoth 100, toad 80, fiend 170 cm/s; the Seraph glides at 300. The Walk clip runs at that speed.
- **The five moves** keep their warnings, marks, reach and damage (table above), each on its own clip: Strike is a
  lunge of 3.8 m along the ground; Sweep, Bolt and Volley are done standing; **Slam is a pounce, the only time its
  feet leave the ground**: a real arc from where it crouched to half its length short of where she stood.
- **A sixth move, of its element**, every fourth move when she is in range: one second of warning on the ground, at
  most one hit, and the element does to her what it always does.

| Creature | Move | Warning (1.0 s) | What happens |
| --- | --- | --- | --- |
| Pyre Lion | Fire breath | A fan of three lanes, 9 m | Flame along it for a second; its head follows her slowly |
| Storm Drake | Thunder | A disc where she stands, three times, half a second apart | A bolt falls on each disc a second after it appears |
| Gale Mantis | Gale | One broad lane, 12 m | A gust runs down it in 0.8 s |
| Rime Mammoth | Frost stomp | A wide disc round it, 8 m | Frost takes all of it at once |
| Gloom Toad | Gloom | A disc where she stands | The glob lands there and lies 4.5 s; it takes Divinity each second she stays in it |
| Seraph | Radiance | Five discs: where she stands and four round it | Light bursts on all five |
| Night Fiend | Rift | A lane, 10 m | Five bursts run down it |

- **Clips** (made in Blender by `Tools/build_physis_monster_moves.py`, imported by
  `physis_monster_moves.import_all()`): Idle, Walk, Stun, Lunge, Sweep, Bolt, Volley, Pounce, Cast, with the feet
  held to the ground by inverse kinematics. The rigs themselves were rebuilt: the first ones had every joint a
  hundredth of its place (a unit setting), so limbs never bent.
- The effect of an elemental move is `BP_ElementFX`: the cloud mesh the creatures wear, in the element's material.
- The Logbook entries of the seven do not yet tell of the sixth move (their text and voices are as they were).
- Checked in Play, 2026-11-28 (Arche, the Grove, the Center, the station): every move of every creature on its new
  clip, feet within 10 cm of the ground in every frame between moves, off it only in the pounce (about 1.2 m up),
  no Blueprint runtime errors. A dead monster no longer leaves one of its clouds behind (`TakeHit`).

### Ability guards on elites and bosses (Author, 2026-11-23)

Author: "Make bosses and elites require the new moves and other enemies be beaten more easily with the proper
abilities." (`Tools/blueprint_logic/ability_guards.py`: `DroneWard`, `DroneGuardHit`, a ring from `BP_EnemyTell`.)

- **Rank** comes from the health an enemy starts with: elite at 26 or more (Threshers, Reavers, Stalkers, Harrows,
  Siegeframes, Leviathans), boss at 90 or more. The station's Mecha Breacher keeps its own fight.
- **Guard:** an elite or boss takes no damage until the newest ability she has learned opens it. A coloured ring
  under it shows the guard; a turned blow sparks and a note names the ability. Before she has Settle there is no guard.

| Guard | Ring | What opens it |
| --- | --- | --- |
| Settle | pale cyan | 6 s after she Settles within 15 m |
| Resonance Link | green | 6 s after she links it |
| Trace Reading | silver | while her reading lasts |
| Dissonance | blue-white | 6 s once it is inside her field |
| Sit With (bosses only) | rose | 6 s once she has sat within 8 m of it for 0.4 s (1.5 s could not be held under attack) |

- **Ease:** any enemy that can be hurt takes double damage while one of her learned abilities is acting on it.
- **Logbook (2026-11-23):** the 43 elite and boss entries in the eleven levels' lore files end with a sentence on the
  guard ("Once you have learned to Settle, it is guarded. The ring beneath it shows which of your abilities opens
  it: use that one, then strike."), re-recorded in Divinity's voice and re-imported. The placed tags took the new
  text in place (109 tags, still attached to their enemies), with no scenario rerun. Old takes:
  `Saved/Moves/voice_before/`; levels before: `Saved/Moves/levels_before/`; tools `Saved/Moves/revoice.sh`,
  `logs.sh`. Not yet read or heard in play.
- **Fixed guards in the later levels (Author, 2026-11-23: "make the later levels vary and with their own specific log
  entries"):** after Morrow she learns no new guard ability, so Asteria, Threshold, Ardent and Aithra would all have
  asked for Dissonance (elites) and Sit With (bosses). Each elite and boss there now asks for one ability of its own
  (`PLAN` in `ability_guards.py`, keyed by level and by the title on the scan tag attached to the enemy; drone
  variable `Want`). If she lacks that ability, the newest-ability rule applies.

| Level | Settle | Resonance Link | Trace Reading | Dissonance | Sit With |
| --- | --- | --- | --- | --- | --- |
| Asteria | Night Stalker | Night Siegeframe | Night Leviathan | Night Reaver | The Averted |
| Threshold | Picket Thresher | Cordon Siegeframe, The Marshal | Cordon Reaver, Picket Harrow | The Precept | |
| Ardent | Kiln Harrow | | The Crucible | Kiln Thresher | |
| Aithra | Ward Reaver | Ward Siegeframe | | The Thunderhead | |
| Fallow | The Adjutant | Order Thresher | | Order Harrow | |

  - Their 17 Logbook entries (20 with Fallow's three, written with the level 2026-11-23) name the ring's colour and the ability ("It is guarded. The green ring beneath it asks
    for Resonance Link: link it, then strike before the ring returns."), written by `Saved/Moves/guard_lines.py`,
    re-recorded and patched onto the placed tags. Takes and levels before: `Saved/Moves/voice_before2/`,
    `levels_before2/`, `lore_before2/`.
  - Play check (Threshold and Asteria, all abilities given by script): every elite and boss took its planned guard;
    Trace Reading, Settle, Dissonance, a link and Sit With each opened only their own enemies. Not checked: Ardent
    and Aithra in play, the fights by hand, the new lines read or heard in play.
  - Aithra's "Ward Reaver" and "Ward Siegeframe" share their titles with Arche's, and the Logbook keys an entry by
    title: whoever scanned them on Arche keeps Arche's general line in the Logbook (the scan read-out shows Aithra's).
- A blow of 99 or more passes every guard (scripted kills). Test scripts that hit a boss with less now meet the guard.
- Play check (2026-11-23, Halcyon, a Harrow): unguarded before Settle is learned; with Settle learned a blow of 5
  did nothing; after Settling the same blow took 10; seven seconds later it was turned again. Not checked: the
  Link, Trace, Dissonance and Sit With guards, bosses and their scripted fights, and balance by hand.

### Health Tanks

Health is shown in tanks of 10. The main bar shows the current tank. Each reserve
tank is a small icon under it, lit while full and dark once spent. The Life
Augmentation in the Damage Control vault adds one tank. Further augmentations in
later levels add more. The HUD shows up to sixteen reserve tanks: it showed nine until 2026-11-19, when Hesper's
brought the total to eleven and two were held but never drawn (`Tools/blueprint_logic/augment_fix.py`).

### Augmentations and ability vaults (Author, 2026-11-04)

Augmentations are permanent upgrades, kept as progress flags so saves keep them:

| Kind | Effect per augmentation (tuning values) | In the Center |
| --- | --- | --- |
| Health | One more Health Tank (+10 health), fully heals | 4 |
| Katana damage | Sword hits +25% | 3 |
| Pistol damage | Gun hits +30%, the Divinity Shot too | 2 |
| Defense | 15% less damage from every hit, each on what the others leave (×0.85 each: eight leave 27%) | 3 |
| Agility | Perfect-parry window +0.1 s (base 0.3 s), parry reach grows with it | 3 |

Defense stacked by subtraction (1 − 0.15 per augmentation) until 2026-11-19. That reached zero at the seventh
(Halcyon's), and the hit code reads zero or less as "not set" and charges full damage, so the seventh brought full
damage back. It now multiplies (`Tools/blueprint_logic/augment_fix.py`). Each level since the Grove adds one of every
kind; levels after Hesper should not keep that pattern unchanged (parry window 1.1 s and about ×3 damage after Hesper).

Each one sits in an **ability vault**, a puzzle harder than the open-world puzzles
that needs abilities from every phase of the game: sword or gun, Divinity Sense
(the vault's stele explains it in full), Settle, and at least one ability from a
later level. So each vault is seen, and remembered, long before it opens, in the
Metroid way. Every ability reports its use to the vault locks:
`BP_Physis.PhysisUsedAbility` with its flag token (`,settle,` now; later
`,lightstep,`, `,resonance,`, `,trace,`, `,dissonance,`, `,reweave,`, `,sitwith,`).
Implementation: `Content/Python/physis_center_vaults.py` and
`Tools/blueprint_logic/center_overrides.py` (`AUGMENTS`).

### Finding things in the Center: drops, Still Points, Divinity Rays and the map (Author, 2026-11-05)

The author could not find health or any puzzles in the Center. Four changes:

- **Enemy drops.** A defeated enemy drops loot on the ground under it (they used to
  be buried under the terrain). Whether it drops anything at all is random (author,
  2026-11-09): 50% at level 1, 60% at level 2, 70% at level 3, 85% at level 4,
  always at level 5. A drop is a Divinity crystal and often health (50% at level 1,
  70% at level 2, always from level 3) and sometimes ammo (40%); the strongest drop
  up to three crystals and two health pickups. Drops last 3 minutes. A Static lock
  or prism always drops a crystal at Physis's feet. Station drones drop 60% of the
  time and the boss always. Every enemy drops while Physis has under 25 Divinity or
  under 30% health, so she can always pay a required node or a Mend. (Since 2026-12-06 each of these items appears
  half as often, rolled on its own; a Static lock or prism still always gives its crystal. See that date's section.)
- **Still Points heal.** Standing in a Still Point restores her health to full
  ("The Still Point restores you"), but only while no enemy is within 25 m, so a
  fight cannot be won by standing in one.
- **Divinity Rays.** A shaft of light rises from every open-world puzzle, Echo Cache
  and ability vault, 36 in all, and goes out once its puzzle is solved. Colours:
  gold for an open-world puzzle (three are sealed by thorns that need Settle), cyan
  for an Echo Cache (needs Settle), violet for an ability vault (needs abilities
  from later levels). Rays are 3 km tall, so each can be seen from anywhere in
  the Center; a ray fades when she is close to it.
- **Map.** The pause menu has a fifth tab, Map, which opens with **M** or **View**
  (the pad's Select). Pressing it again closes the menu, and opening the menu over a
  scan result closes the result first. It shows the Center from above, Physis and
  her facing, the Still Points (lit once reached), and every ray's site in its
  colour, greyed once solved. The Logbook moved to **L** on the
  keyboard; on a pad it is a pause-menu tab. Elsewhere the tab says there is no
  map yet; each later level needs its own map art (`Tools/build_physis_center_map.py`
  is the pattern).

Implementation: `physis_center_scenario.divinity_rays`, `physis_center_tools.material_ray`,
and the `drones`, `saves` (`still_points`) and `map` parts of `Tools/blueprint_logic/center_overrides.py`.

## Level 3 — The Conclave (Author, 2026-11-06)

Author decisions: the level after the Center is **the Conclave**; it is **large, about an hour**
like the Center; Physis reaches it through a **Divinity current that opens in the Temple of the
First Light once she has taken the Heartbloom (Mend)**, and the Center stays open to return to;
NPC conversations are **authored and voiced** (Kokoro), with microphone conversation left for later.
Everything below that is not one of those four decisions is Proposed.

### Premise

The Conclave is the Wise's station: a habitat drum 1.6 km long and 700 m in radius, turning slowly
in the lee of a ringed gas giant, far from both fleets. About two thousand people live in it:
humans who refused the war, Robots and Mechanoids who left the Just, a few First One listeners,
and the Lightforms, beings of light who came to study with the Wise. Kairos, a human historian,
keeps its Archive. In a corner of the Commons sits an old Mecha the people call **Patience**, who
has not spoken since the war began.

Nine days before Physis arrives, an **AL swarm** drifted in. It lost its fleet when the fleets fell
silent at Meridian, and AL have no will: they keep their last order, which was to hold what they
take. They took the north half of the drum and are draining the three **Spine Pylons** that feed the
**Spine**, the light that runs along the drum's axis, so the Conclave is going dark. Physis's first
act left something behind, and the current has brought her to it.

The drum is the level's image. The floor is one of three land strips; the land rises gently to
either side, gives way to long windows onto space and the gas giant, and continues overhead, where
fields and roofs hang upside down around the Spine. Physis only walks the floor strip (Unreal's
gravity stays straight down; buildings near the middle of the strip stand upright, and the steep
outer slopes end at the window parapets).

**Look (Author, 2026-11-06): realistic, in six colours.** The Conclave is not cel shaded. It is
rendered realistically (physically based materials, real light, fog, ambient occlusion and
reflections), and only six colours exist in it: **gold, light blue, red, green, black and white**
(the author added green on 2026-11-08), with greys as mixes of black and white. White stone and plaster, black stone, iron and soil, gold metal, gold grass
and wheat, red roofs, banners and AL light, light-blue water, glass, tiles and Lightform light. Plants,
the sky, effects and shared actors follow the same rule. The people are the UE5 Mannequins in
porcelain-white or black, dressed in garments in those colours; the robots, Mechanoids, Patience and
the Lightforms are their own figures. The Center and Meridian Station keep their own looks.

### Layout (x north along the drum, metres from its middle)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Wellspring | South end, x −760 | She steps out of the current into a garden the Wise built around a spring of Divinity. Still Point; the current home to the Center stays here |
| 2 | The Commons | x −620 to −300 | The settlement and hub: plaza, Orrery, market, terraced homes, canals, the Archive (Kairos), the Mendery (Robots), the listeners' shrine, Patience. No enemies. Most of the people to talk to |
| 3 | The Terraces | West slope, x −250 to +150 | Hydroponic terraces under AL control. Sluice puzzle (scan the irrigation board for the order), AL barricades (Settle), the **Terrace Pylon** |
| 4 | The Reservoir | Middle, x −150 to +250 | The drum's lake (swimming). Three AL anchors on buoys hold a lock over the island: shoot them, Settle the barricade, wake the **Reservoir Pylon** |
| 5 | The Foundry | East slope, x −200 to +250 | Mechanoid workshops: pulsing furnace floors (walk them dark or Settle them), cable locks (blade) that drop a crane bridge, the **Foundry Pylon** |
| 6 | The Lightform Spire | x +300 to +420 | A spire of hardened light, sealed until the three pylons are lit. **The Trial of Light**: Iriel, a Lightform, teaches **Light Step**, then a climb through lattices, timed light routes and fast Echo Hunters to the crown |
| 7 | The Old Quarter | North-east, x +350 to +600 | The first district the AL took: dark, overgrown, optional puzzles, Light Caches behind lattices, lore, a lost Lightform child |
| 8 | The Orchard Rim | North-west, x +150 to +600 | Orchards and the Serene listeners' terrace; optional puzzles and sealed vaults for later abilities |
| 9 | The Spindle Docks | North end, x +620 to +780 | The AL nest, behind a lattice wall (Light Step) and barricades (Settle). Boss: **the AL Shepherd** |

Critical path, about 35–45 minutes: Wellspring → Commons (talk to Kairos) → the three pylons in any
order → the Spire (learn Light Step, reach the crown) → the Spindle Docks (the Shepherd) → back to
Kairos. Everything else is optional, which with the side requests, puzzles and caches brings the
level to about an hour, more for completionists.

Progress tokens: `,conclave,` (arrived once), `,at_conclave,` (she is in the Conclave: saves load
here), `,kairos,`, `,pylon1,` `,pylon2,` `,pylon3,`, `,spire,`, `,lightstep,`, `,crown,`,
`,docksgate,`, `,shepherd,`, `,conclave_done,`.

When the Shepherd falls the swarm stops: without its orders the AL are only tools again. The Spine
burns white, people come back out, and their lines change. Patience speaks one sentence. Kairos
tells her the Wise can teach her to read what a room remembers when she comes back (Trace Reading
is a later ability; nothing here grants it).

### Light Step

| | |
| --- | --- |
| Input | **X** on the keyboard; on a pad, **LB** with it selected (D-pad left and right choose; Author, 2026-11-20) |
| Cost | None; 0.9 s between steps, so traversal can never be locked behind Divinity |
| Movement | She becomes light for a moment and crosses about 7 m in a fraction of a second, in the direction she is moving (or facing) |
| Combat | She cannot be hit while she steps, so it passes through volleys and through enemies |
| Traversal | **Light Lattices** (`BP_AbilitySocket`, ability `,lightstep,`) open as she steps; some open for good, timed ones only for a few seconds |
| Locks | It reports `,lightstep,` to `PhysisUsedAbility`, so the Center's vault lattices answer it now |
| Visual stage | Learning it reaches **stage 3, Max graphics** (140% view distance): "depth and color" |

The Center's "learned at the Conclave" lattices in its vaults can be passed from now on; those vaults
still need abilities from later levels to finish.

### People and conversations

Interact (E / X on a pad) near a person starts a conversation, which pauses play. The panel shows
the speaker's name and line; every line is voiced. After the greeting the player picks a topic with
up and down and confirms with Interact; a topic answers in one or more lines and returns to the
list, and Leave ends it. People face Physis while they speak, and what they say depends on progress
(before and after the pylons, after the Shepherd). Microphone conversation can be added later on the
same people, with this as the non-microphone path the GDD requires.

| Person | Kind | Role |
| --- | --- | --- |
| Kairos | Human historian | Quest giver; the Archive; the war's history; later, Trace Reading |
| Petra Lune | Human archivist | Side request: three lost ledger pages |
| Orsolya Fenn | Human gardener | Meets Physis at the Wellspring; side request: a seed pod from the Reservoir island |
| Tamsin | Human child | Side request: a kite caught on the upper Terraces |
| Halden-7 | Robot | The Mendery; side request: its lost memory core in the Foundry |
| Forge-Mother Ilex | Mechanoid | Trapped in the Foundry; tells her how the cable locks work |
| Iriel | Lightform | Teaches Light Step in the Spire |
| Patience | Mecha | Silent until the Shepherd falls |
| Commons folk (about ten) | Humans, Robots, Mechanoids, a First One listener | Rumours, hints, and the station's life |

### Enemies (AL: tools, so they are destroyed)

| Level | Enemy | Health | Notes |
| --- | --- | --- | --- |
| 1 | AL Mite | 5 | Small, quick, in swarms |
| 2 | AL Lancer | 9 | Longer volleys |
| 3 | AL Bulwark | 16 | Heavy; Settle stuns it |
| 4 | Echo Hunter | 20 | Lightform-fast hunters in the Spire; step through their volleys |
| 4 | AL Reaver | 26 | Guards the pylons and the docks |
| 5 | AL Siegeframe | 60 | End-game wanderers in the Old Quarter; avoidable |
| Boss | AL Shepherd | 90 | Scan finds its relay; parry, Settle and Light Step through its sweeps |

### Rewards

Six augmentations, from the side requests and the Spire crown: two Health (`,aug_hp5,`,
`,aug_hp6,`), one each of Katana (`,aug_katana4,`), Pistol (`,aug_pistol3,`), Defense
(`,aug_defense4,`) and Agility (`,aug_agility4,`). Plus Divinity crystals, capsules, Light
Caches, and Divinity Rays over every optional puzzle (gold), Light Cache (cyan) and vault (violet).
The Conclave has its own page on the pause-menu map.

### Implementation

`Tools/build_physis_conclave.py` (Blender: drum, terrain, buildings, people, AL, scatter),
`Content/Python/physis_conclave_lore.py` (all text and dialogue), `physis_conclave_tools.py`
(`conclave:` operations), `physis_conclave_scenario.py` (placement),
`Tools/blueprint_logic/conclave_logic.py` (Light Step, people, the current, the director), and
Conclave branches in `center_overrides.py` (music, saves, the Continue row, fidelity, map).
The level is `/Game/Levels/L_Conclave`, assets `/Game/Conclave`. It holds a `BP_Awakening`, which
is how the shared logic recognises an open-world level (Still Points, drops on the ground, enemy
hover, restoring a save), and a `BP_ConclaveDirector` for what is its own.

## Level 4 — Earth: the Wounded Grove (2026-11-10)

Author decisions: the author asked for "the next whole level" after the Conclave from this document, which makes it
the Earth slice, **the Wounded Grove**, where Physis learns **Resonance Link** (ability 4); its assets must be **AAA
quality and as realistic as possible** (so the "warm, painterly" Earth look proposed above is withdrawn: Earth is
rendered realistically, in natural colours); free **CC0 photo-scanned assets** (Poly Haven, ambientCG) may be
downloaded for it; and **one person appears as a MetaHuman**, the Array's director. Everything below that is not one
of those decisions is Proposed.

### Premise

Earth, a few days after Meridian. A wooded valley the Just call Site Verdance. Its trees are one organism: ten
thousand trunks on a single root system, older than any city. Forty years ago the Just built the **Deeproot Array**
into its oldest tree, the **Heartwood**, to drive Divinity through those roots: a ground-to-orbit defence that could
push a fleet out of the sky. It worked twice. It also wounded the grove. Where Divinity was forced through, the roots
came up as **thornroot**, black and barbed, and the ground split around the Heartwood (the **Rift**).

When the fleets fell silent at Meridian, no order to stand down ever reached Verdance. The Array's automatic defence,
the **Hedge** (machines without will, like the AL: the Just did not trust a mind with this job), sealed the site with
its last staff inside and went on forcing the roots. The grove is dying of it. Physis's first act left this behind
too, and a Divinity current brings her to it. Verdance is one of the book's seventeen human installations, and the
first she undoes.

It is a Great Installation in the sense of "Installations are the dungeons": one new ability, one boss, one
map-opening shortcut, 45 to 90 minutes. It is not hardened: nobody's mind has to be entered here.

**Look (Author, 2026-11-10): realistic.** Physically based materials built on photo-scanned surfaces, scanned plants
and rocks, late-afternoon sun through a real atmosphere, volumetric light in the canopy, Lumen global illumination
and reflections. Natural colours. Three lights tell three things apart: the Just's machines glow **amber**, thornroot
(forced Divinity) a sick **magenta**, and resonance, the grove's own linkage, **green-gold turquoise**. No
post-process stylisation, no 3D text.

### Layout (x north, y east, metres; the valley is about 1.1 km by 0.8 km, walled by cliffs)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Hollow | South end, x −500 | She steps out of the current into a mossy clearing. Still Point; the current home to the Center stays here |
| 2 | The Reclaimed Road | x −490 to −260 | An old highway under forty years of forest. First Hedge patrols, a thornroot wall (Settle). **Burr**, a Mechanoid loader, has been holding up a fallen overpass slab for nine years |
| 3 | Old Town | South-east, x −320, y +270 | Optional: overgrown ruins, a Harrow that can be avoided, a flow puzzle (after the link) for the Katana Augmentation, a sealed vault |
| 4 | The Field Camp | x −250 | The level's safe place: **Thessaly-4**, the Array's Robot botanist, shut out when the Hedge sealed the gates; **Wick**, the camp's courier; the first intercom post, where **Director Maren Voss** speaks from inside the Array |
| 5 | The Graft | x −160 | Thessaly's oldest graft, two trunks grown into one. Physis listens to it and understands **Resonance Link** |
| 6 | The Gully | x −112, across the whole valley | A dry gorge 16 m wide, its bridge long gone: crossed only by the link. The barrier she will remember |
| 7 | The Understory | Mid valley | Still Point where the trails part: west to the water, east to the power, north to the Rift |
| 8 | The Drowned Campus | West, around the lake | The Array's flooded research blocks. Swim, and link from roof to roof. Ends at **the Weir**: carry the river's flow to the sluice (`,water,`) |
| 9 | The High Canopy | East | Platforms in three great trees, linked upward to **the Relay** on its mesa: carry the charge to the mast (`,power,`) |
| 10 | The Rift and the Heartwood | North, x +330 | A ring gorge 16 m wide around the oldest tree. Water grows a root bridge across its west side; power wakes the link chain on the east side. The Array's gate opens only when both lifelines are back |
| 11 | The Deeproot Array | Inside the ring wall | The Root Court around the trunk: forced vents (Settle), the **core coupling** (redirect the surge into the Heartwood: `,stabilized,`), then **the Warden** |
| 12 | The Falls | North-west | Optional: a link course up the cliff beside the waterfall to a cache |

Critical path, about 40 to 50 minutes: Hollow → Road → Camp (Thessaly) → the Graft (Resonance Link) → across the
Gully → the Weir and the Relay in either order → the Rift → the Array's gate → the core coupling → the Warden →
Director Voss, in person → back to Thessaly. With the side requests, Old Town, the Falls, the caches and the sealed
vaults the level runs about an hour.

Progress tokens: `,grove,` (arrived once), `,at_grove,` (she is on Earth: saves load here), `,tess,`, `,resonance,`,
`,water,`, `,power,`, `,gr_first_w,` or `,gr_first_e,` (which lifeline came first), `,arraygate,`, `,stabilized,`,
`,warden,`, `,voss,`, `,grove_done,`; side requests `,burr,` `,pin,` `,wick,` `,can1,` `,can2,` `,can3,` `,cans,`;
puzzles and caches `,gr_*`.

**The living-terrain rule, for the first time (see "Living terrain and adaptive puzzles").** Whichever lifeline she
restores first chooses one of two authored arrangements of the core coupling's relays (`,gr_first_w,`: the relays stand
along the court's west side, among the water roots; `,gr_first_e,`: along the east side, among the cable runs). Both
have the same source, the same socket, the same exit and the same objective, both are solvable with the abilities
she must have by then, and the choice is a saved token, so a load restores the same arrangement. The map's skeleton
never changes.

When the Warden falls the Hedge stops. The Array stands open and Director Voss comes out of the control bunker.
The grove answers at once: the thornroot withdraws, the blight leaves the ground, the crown of the Heartwood
greens (the world remembers her actions). Root bridges grow across the Rift's south side and across the Gully, a
walking shortcut from the Heartwood to the camp. Thessaly tells her Verdance is one of seventeen.

### Resonance Link

| | |
| --- | --- |
| Input | **G** on the keyboard; on a pad, **LB** with it selected (D-pad left and right choose; Author, 2026-11-20) |
| Cost | None; 0.6 s between uses, so traversal can never be locked behind Divinity |
| Aim | The link goes to what she looks at: the node nearest the centre of the view, within its range and in line of sight; with no node, the enemy nearest the centre of the view |
| Traversal | **Link anchors** (`BP_LinkNode`): she is pulled along the link to the anchor's perch, across gaps, up into the canopy, from the water to a roof. Chains of anchors are routes |
| Combat | **Tether**: the enemy she aims at is linked to its nearest neighbour for 8 s. What one suffers, the other suffers, whatever its armour: strike the soft one to hurt the shielded one. A lone enemy is held still for 2 s instead |
| Puzzle | **Flows**: link a source (water, power, surge) and she carries its flow on a beam of light, as far as the link reaches; link a relay to pass it on from there; link the matching socket to deliver it. Redirecting a flow is the level's key |
| Locks | It reports `,resonance,` to `PhysisUsedAbility`, so the Center's and the Conclave's resonance nodes answer it from now on |
| Visual stage | Motion: once she feels the grove's linkage the world answers her. Wind moves through leaves and grass, grass parts around her, water answers her steps. Before it, the valley holds its breath |

### People

| Person | Kind | Role |
| --- | --- | --- |
| Thessaly-4 | Robot, the Just's field botanist | Quest giver; forty years of measuring the roots; shows her the Graft; closes the level |
| Burr | Mechanoid loader | Holds the overpass slab up; side request: his coupling pin, in the wrecked hauler in the lake |
| Wick | Courier unit | The camp's scout and gossip; side request: three seed canisters (Old Town, a campus roof, the canopy) |
| Director Maren Voss | Human, the Array's director (MetaHuman) | A voice on the intercom posts, afraid of an open sky; in person once the Warden falls |

Voss carries the Just's fear rather than a villain's part: if the Array stops, nothing stands between Earth and the
First Ones' fleets. She is not argued out of it. She sees the grove answer, and says what the Array cost.
Conversations work as in the Conclave (authored, voiced, topics; microphone conversation later on the same people).

### Enemies: the Hedge (machines without will, so they are destroyed)

| Level | Enemy | Health | Notes |
| --- | --- | --- | --- |
| 1 | Hedge Wasp | 5 | Small, quick, in swarms; the best thing to tether a shielded machine to |
| 2 | Hedge Lancet | 9 | Long volleys from range |
| 3 | Hedge Burl | 16 | A shell of plates that turns light blows (tether it, strike heavy, or Settle it) |
| 4 | Hedge Palisade | 20 | Its face turns every blow: strike its back, or tether it |
| 4 | Hedge Thresher | 26 | Guards the Weir, the Relay and the Rift |
| 5 | Hedge Harrow | 60 | End-game wanderer in Old Town; avoidable |
| Boss | The Warden | 110 | Its face turns every blow, and its shield emitters on the wall answer only to the sidearm. Scan says how: tether it to its own Wasps, or get behind it |

Thornroot is not an enemy: walls of it dissolve to Settle, knots of it break to the blade.

### Rewards

Five augmentations: Health (`,aug_hp7,`, the Heartwood's gift once the Warden falls), Katana (`,aug_katana5,`, Old
Town's vault), Pistol (`,aug_pistol4,`, Voss), Defense (`,aug_defense5,`, Burr) and Agility (`,aug_agility5,`,
Wick). Plus Divinity crystals, capsules, seed caches, and Divinity Rays over every optional puzzle (gold), seed
cache (cyan) and sealed vault (violet). The grove has its own page on the pause-menu map.

### Implementation

`Tools/grove/README.md` is the build contract. `Content/Python/physis_grove_plan.py` (the world plan),
`Tools/grove_meshes/*.py` and `Tools/build_physis_grove.py` (terrain, the level's own meshes, scatter),
`Art/Scans/Grove` (the downloaded scans and their manifest), `Content/Python/physis_grove_lore.py` (all text),
`physis_grove_tools.py` (`grove:` operations), `physis_grove_scenario.py` (placement),
`Tools/blueprint_logic/grove_logic.py` (Resonance Link, link nodes, beams, tethers, the director, travel, and, as its
parts `shared`, `hud` and `relic`, the Grove branches in the graphs other levels own: music, saves, the Continue row,
fidelity, augmentations, the map page, the relics' scan tags). The level is
`/Game/Levels/L_Grove`, assets `/Game/Grove`. Like the Conclave it holds a `BP_Awakening` (an open-world level for
the shared logic) and its own `BP_GroveDirector`. A Divinity current in the Center's temple opens once the Shepherd
has fallen (`,shepherd,`) and carries her to the Hollow.

**Status (2026-11-15).** The level's land, look and gameplay are built and the critical path was tested in
Play-in-Editor (the link, the three flows, the gate, the core coupling, the tether, the people, travel, save and load).
What differs from this section is listed in `Tools/grove/DESIGN_NOTES.md`, "As built". Still open: Director Voss's
own MetaHuman (a Conclave person stands in), the Falls' link course and the sealed vaults for later abilities, and a
played balance pass of the fights.

## Level 5 — Arche: the City of the Descent (2026-11-16)

Author decisions: the level after the Wounded Grove is **the First Ones' Planet** (2026-11-15); Physis learns
**Reweave** there (ability 7; the table's order may branch after Settle); its look is **realistic, in a cool palette**;
**Aeon appears in person**, in a designed native First One form, with Serene keepers; it is **about an hour**, a Great
Installation; and the planet is to have a **name**. Everything below that is not one of those decisions is Proposed,
the name included.

### Premise

**Arche**, "the Beginning": the First Ones' homeworld (the book's "sovereign space", concentrated into one place as
Earth concentrates the human side). **Kathodos**, the city of the Descent, climbs a canyon basin in three tiers. It
is one of the First Ones' installations, fewer and older than humanity's seventeen: ages ago the Vigil raised the
**Sundering Lens** at its head, a defence that does not break what it strikes but makes it forget its shape. When
human engines first crossed Arche's sky the Vigil fed the Lens their own city. Every bridge and stair of Kathodos
was unwoven, so that no invader could ever walk it. The stones still hang in the air where they were unmade.

The Lens's keepers are AL, tools without will, the same the Vigil sent against Meridian; nothing ever told them to
stop. The **Serene**, who would neither leave nor fight, have lived cut off on the Lower Tier ever since. **Aeon**, the
eldest of them, has spent the time counting the stones. Physis's first act left this behind too, and a Divinity
current brings her to it.

It mirrors the Grove without repeating it: there a living thing was forced; here a made thing was unmade. The
Just's fear (Voss) was an open sky; the Vigil's (**Maruth**, the Lens-keeper) is a young species with a weapon. Neither
is argued out of it. Both watch what they kept apart come back together.

**Look (Author, 2026-11-16): realistic, cool.** Physically based materials on scanned surfaces graded to pale stone
and blue-black rock, silver alloy, deep blue glaze, ice-blue and violet crystal with luminous edges, a small cold
sun low in a deep sky, pale haze with mist in the Chasm. The First Ones built in large calm forms: battered walls,
tall pointed openings, long courses of pale stone with one thin line of electrum. Three lights tell three things
apart: the Serene's is **ice blue**, the Vigil's works glow a cold **violet**, and Reweave glows a warm **pearl gold**.
The AL keep their red. No post-process stylisation, no 3D text.

**The First Ones' native form (Proposed design).** Tall and slender, about 2.3 m: a body of pale layered mineral plates
over a dark core that shows at the joints; a long smooth head with no face in the human sense, only one vertical
seam of light; a crown of thin slivers floating a hand's width off the head; long four-fingered hands; a mantle and
a long skirt of heavy cloth. They stand very still. The Serene wear pearl and indigo; the Vigil violet over
night-blue enamel. Built figures, not MetaHumans.

### Layout (x north, y east, metres; the basin is about 1.1 km by 0.8 km, walled by cliffs; tiers of 12 m)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Landing | South end, x −500 | She steps out of the current. Still Point; the current home stays here |
| 2 | The Processional | x −490 to −300 | The road every First One walked once, between columns. First Ward patrols |
| 3 | The Hearthold | x −290 | The safe place: **Aeon**; the keepers **Ilun**, **Oreth** and **Sael** |
| 4 | The First Arch | x −215 | The one thing the unweaving did not take. Aeon shows her how stone remembers: **Reweave** |
| 5 | The Great Chasm | x −150, wall to wall | 26 m across; its bridge, **the Sundered Span**, hangs above it in pieces. Rewoven for good: the barrier she remembers, and the shortcut |
| 6 | The Concourse | x −70 | Still Point where the Lower Tier's ways part; bulwarks to reweave under fire |
| 7 | The Cisterns | West, on the Lower Tier | The city's water. A pier, then restless causeway (it holds nine seconds) to the island and the **western Mirror** |
| 8 | The First Stair | x +93 | Lower to Middle Tier: rewoven for good |
| 9 | The Crystal Garden | East, on the Middle Tier | Ten thousand years of grown crystal. A maker's **loom** holds two shapes of three: the stair and the causeway to the pinnacle and the **eastern Mirror** |
| 10 | The Second Stair | x +276 | Middle to Upper Tier: rewoven for good |
| 11 | The Galleries | North-east, on the Upper Tier | A mesa whose stair climbs two thirds of it; a knot of the grove's kind draws her the rest (Resonance Link) to the **northern Mirror** |
| 12 | The Lens Court | North, x +400 | A ring wall and, in its gate, **the Veil**: it falls only when all three Mirrors are turned on it. Inside: the Lens, and **the Sunderer** |
| 13 | The Ossuary of Names | South-east | Optional: three name-steles to reweave open a vault (Katana Augmentation); a Siegeframe that can be avoided |

Critical path, about 40 to 50 minutes: Landing → Processional → Hearthold (Aeon) → the First Arch (Reweave) → the Span
→ Concourse → the three Mirrors in any order (the Cisterns need only the Lower Tier; the Garden the First Stair; the
Galleries both Stairs) → the Veil → the Sunderer → Maruth, in person → back to Aeon. With the side requests, the
Ossuary, the caches and the sealed vaults the level runs about an hour.

Progress tokens: `,arche,` `,at_arche,` (saves load here), `,aeon,`, `,reweave,`, `,ar_span,`, `,ar_stair1,` `,ar_stair2,`,
`,ar_mirror_w,` `,ar_mirror_e,` `,ar_mirror_n,`, `,ar_veil,`, `,sunderer,`, `,maruth,`, `,arche_done,`; side requests
`,ilun,` `,chime,` `,oreth,` `,tab1,` `,tab2,` `,tab3,` `,tablets,` `,sael,` `,seedstone,`; the Ossuary `,ar_name1-3,`
`,ar_vault,`; guards, caches and seals `,ar_*`.

When the Sunderer falls the Lens goes dark and the world remembers: the stones that hang over Kathodos come down
(everything tagged for the unweaving goes), the Cisterns' causeway stands for good, and Sael's seedstone, if it was
brought, is growing at the Hearthold. Aeon tells her there are others, on both worlds.

**The Metroid rule.** The Span and the two Stairs are the map's skeleton: authored, rewoven once, saved by token,
never changed. Restless stone and looms act only inside a room. Two **sealed vaults** (Trace Reading, Dissonance)
are seen here and opened later; a few of the Grove's link knots stand in Kathodos, so Resonance Link opens doors on
this world as Reweave will on the others.

### Reweave

| | |
| --- | --- |
| Input | **B** on the keyboard; on a pad, **LB** with it selected (D-pad left and right choose; Author, 2026-11-20) |
| Cost | None; 0.8 s between uses |
| Aim | What she looks at: the sundered thing whose mark (a ring of slivers turning round a pearl of light) is nearest the centre of the view, within its range and in plain sight; the mark swells when it would be taken |
| Traversal | **The city's bones** (the Span, the Stairs, the Mirrors' frames) knit together and stay, by token. **Restless stone** (near the Lens, or over water) holds a few seconds and lets go; reweaving it again holds it longer |
| Combat | **Bulwarks**: a broken wall rewoven stands 14 s between her and the Ward's fire |
| Puzzle | **Looms**: the weaves of one loom cannot all stand; one more, and the oldest lets go |
| Locks | It reports `,reweave,` to `PhysisUsedAbility`, so reweave sockets on the other worlds answer it |
| Visual stage | Complete geometry: what she reweaves is whole, and when the Lens goes dark the whole city is |

### People

| Person | Kind | Role |
| --- | --- | --- |
| Aeon | First One, eldest of the Serene | Quest giver; counts the stones; shows her the First Arch; closes the level |
| Ilun | Serene, keeper of the Cisterns | Side request: a wind chime, on the Garden's pinnacle (Defense Augmentation) |
| Oreth | Serene, of the record | Side request: three record tablets (the Ossuary, the Middle Tier, the Galleries) (Agility Augmentation) |
| Sael | Serene, the youngest | Side request: the last seedstone, on the Cisterns' island (Pistol Augmentation) |
| Maruth | First One, Lens-keeper of the Vigil | A voice in the speaking stone before the Veil; in person once the Sunderer falls |

The book's Aeon is a First One and a central figure; the game keeps that and adds nothing the book contradicts as
far as this document records it. Aeon's lines here are new writing for the author to review. The Vigil's leader is
still unnamed (decision 6 below): Maruth keeps one Lens and leads no one.

### Enemies: the Ward (AL: tools, so they are destroyed)

The Conclave's AL, at home: Ward Mite 5, Ward Lancer 9, Ward Bulwark 16 (turns light blows), Ward Hunter 20 (fast),
Ward Reaver 26 (guards the Mirrors and the Stairs), Ward Siegeframe 60 (the Ossuary road; avoidable), and the boss,
**the Sunderer**, 120: its face turns every blow, and she fights it among four bulwarks that she must keep reweaving.

### Reweave, seen

A sundered thing is not gone: it hangs where it stood as a slowly turning field of its own stone blocks. When she
reweaves it the blocks fly home in the order they were laid, so the Span builds outward across the Chasm, a stair
climbs, a wall closes. A restless thing lets go the same way. This holds for everything Reweave touches.

### The keepers

Besides Aeon and the Hearthold's four, nine Serene keepers stayed at their posts across the city, from the Landing
to the Upper Tier. Each says who they are, what they keep, and answers one question that helps with what lies ahead.


Whoever falls into the Great Chasm walks out: a ramp of hung causeway slabs rises against the south wall from the
floor to the south rim beside the Span. It leads only to the south side, so the Span is still the way across.

### Enemies: the air-swimmers (living, so they scatter and gather again)

Arche has animals older than the city, and the Lens has maddened them. They hold the open ground between the places
the Ward guards: **Drift Mote** 4 (shoals, a darting bite), **Bell Medusa** 9 (turns and lashes with its tendrils),
**Shellback** 18 (its shell turns light blows; it rams shell first), **Sky Ray** 20 (fast; a tail whip), **Crest
Stalker** 28 (keeps a territory: three of the caches; rears and bites), and the **Leviathan**, 70, circling the
Ossuary (avoidable; a body slam). They fight only with their bodies, never with fire: each closes, calls and draws
back before it strikes, and the blow lands only if she is still in reach. Each is rigged: fins, tendrils, necks, jaws
and tails swim on their own and take part in the strike. None of them is destroyed: struck enough, one scatters like breath
on glass and gathers again somewhere quieter. They are the game's first organic enemies; the same kind of animal is
wanted on the earlier worlds too (Proposed: grove and basin fauna for levels 1 and 4).

**The other worlds' animals (author, 2026-11-17: "organic enemies in all levels with physical attacks"; species, names
and text Proposed).** Each earlier world has three species of its own on the body plans of Arche's air-swimmers
(`Tools/arche_meshes/fauna.py`, `Content/Python/physis_fauna_lore.py`), added beside the machines, none replacing one
(`Content/Python/physis_fauna.py`): the station's **Breach Mite** 3, **Coolant Bell** 7 and **Hull Limpet** 12 (things
of the dark between ships, in through the breach after the reactor's Divinity; they joined the fight rooms until the
author had them all removed on 2026-11-18, so the station keeps only its machines and the Pyre Lion); the Center's
**Lantern Angel** 4, **Glass Ray** 16 and **Marsh Stalker** 22 (its own crystal life, strayed too near the wounds); the
Conclave's **Goldgrass Mote** 4, **Reservoir Bell** 9 and **Terrace Ray** 18 (the Wise's garden and reservoir stock,
driven wild by the swarm's signal); the Grove's **Blightfly** 4, **Burlback** 18 and **Canopy Stalker** 26 (the
valley's animals after forty years of the Array's discharges). They fight as Arche's do, with their bodies.

**Elements (author, 2026-11-17: "give elemental types and attacks to the already existing enemies"; the assignment is
Proposed).** Every enemy has an element: fire (a hit burns for three seconds), ice (slows her walk for 3.5 s), thunder
(a fast bolt; she cannot act for 0.6 s), wind (throws her back), dark (takes 15 Divinity) or light (a bolt no guard
stops). A blocked or parried hit carries none. Machines fire bolts of their element; living animals carry it on their
blow, and all but the small swarm animals now also spit a bolt of it from range (so "never with fire" above no longer
holds for them). Rules: `Tools/blueprint_logic/elements.py` (`BP_TrainingDrone.Element` and `Spits`, `BP_EnemyBolt`,
`BP_Physis.PhysisElement`). Who has which: `Content/Python/physis_elements.py`, whose `apply(world)` must be run again
after a level's scenario is re-placed. Seven new elemental monsters are designed but not made:
`Art/Monsters/DESIGN_BRIEFS.md`.

### Rewards

Five augmentations: Health (`,aug_hp8,`, the Lens's Heart), Katana (`,aug_katana6,`, the Ossuary), Pistol
(`,aug_pistol5,`, Sael), Defense (`,aug_defense6,`, Ilun), Agility (`,aug_agility6,`, Oreth). Geode caches (blue rays),
the Ossuary's puzzle (gold), the sealed vaults (violet). Arche has its own page on the pause-menu map.

### Implementation

`Tools/arche/README.md` is the build contract. `Content/Python/physis_arche_plan.py` (the world plan),
`Tools/arche_meshes/*.py` and `Tools/build_physis_arche.py` (terrain, architecture, figures, scatter),
`Content/Python/physis_arche_lore.py` (all text), `physis_arche_tools.py` (`arche:` operations: materials on the
Grove's masters and scans, import), `physis_arche_level.py`, `physis_arche_scenario.py`, and
`Tools/blueprint_logic/arche_logic.py` with `arche_shared.py` (Reweave, `BP_Weave`, the director, travel, and the
Arche branches in the shared graphs). The level is `/Game/Levels/L_Arche`, assets `/Game/Arche`. A Divinity current
in the Center's temple opens once the Warden has fallen (`,warden,`) and carries her to the Landing.

**Status (2026-11-16).** Built: the land and look, the architecture and the First Ones as generated meshes, Reweave and
its Blueprints, the placement of the whole level, the map page, travel, saves. The critical path was tested by script
in Play-in-Editor (`Tools/arche/README.md`, "Gameplay pieces"). Nobody has played it by hand, and Aeon's and Maruth's
lines and the First Ones' design are new writing for the author to review.

## Level 6 — Earth: Halcyon, the Drowned Harbour (2026-11-18)

Author decisions (2026-11-18): the level after Arche is **the second Earth Great Installation**, in which Physis
learns **Trace Reading** from **Kairos and the Wise** (ability 5 in the table; the Reckoning, Act 3, comes later); its
look is **realistic, in a neutral palette**. Everything below that is not one of those decisions is Proposed, the
name included.

### Premise

**Port Halcyon**, on Earth's coast, a few weeks after Meridian. In the war's first year a First One strike broke its
sea wall and the lower town drowned in one morning. It was the first blow to fall on Earth. The Just answered by
building their coastal command in the harbour mouth, **Bastion Halcyon**, and around it **the Undertow**, an engine
that forces Divinity through the sea so that the water stands back from the Bastion in walls: **the Held Sea**. The
Just swore their oath there, the **Halcyon Litany**, and the Bastion's Sea Gate still opens only to its three lines.

When the fleets fell silent at Meridian no order to stand down reached Halcyon. Its machines, the **Tide Guard**,
sealed the Bastion with its commander inside and went on holding the sea. One of the book's seventeen human
installations, the second she undoes.

**Kairos** and a small party of the Wise are camped above the town. They came for the record: the morning of the
strike is still written in the Divinity here, and Kairos means to read it before the Just and the First Ones ever
sit at one table. He teaches Physis **Trace Reading**, which is what the Wise have spent years learning to do and she
can do at once: to see what a place remembers.

It mirrors the Grove without repeating it: there the Just forced a living thing; here they forced the sea, and the
past is what she walks on. The Just's fear here is **Commodore Hollis Marr**'s: the sea came once without warning.
She is not argued out of it. She watches it lie down.

**Look (Author, 2026-11-18): realistic, neutral.** As realistic as the Grove and Arche (scanned surfaces, physically
based materials, real light) in a palette that belongs to neither: an overcast marine sky, a low pale sun, grey-white
limestone and render, slate roofs, weathered steel, grey-green sea, kelp and wrack on everything the tide reached.
Three lights tell three things apart: the Just's machines keep **amber**, forced Divinity (the Held Sea, the Undertow)
glows the Grove's sick **magenta**, and Trace Reading shows the past in pale **silver**. No post-process stylisation,
no 3D text.

### Layout (x north, y east, metres; the bay is about 1.1 km by 0.8 km, the town on a slope down to the sea)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Cliff Garden | South end, x −500, 40 m above the sea | She steps out of the current. Still Point; the current home stays here |
| 2 | The High Street | x −480 to −300 | The dry upper town, forty-year ruins and eleven-year ones. First Tide Guard patrols |
| 3 | The Signal House | x −290 | The safe place: **Kairos**, **Petra Lune** (the Conclave's archivist) and **Ledger**, the Wise's Robot scribe |
| 4 | The Clocktower | x −215 | Its clock stopped at the moment of the strike. Kairos shows her how a room remembers: **Trace Reading** |
| 5 | The Breach | x −150, wall to wall | Where the sea came through: a flooded cut 26 m wide. The **Harbour Bridge** stands only in the past. The barrier she remembers |
| 6 | The Market Steps | x −70 | Still Point where the town's ways part, down to the waterline |
| 7 | The Drowned Quarter | West, at sea level | Flooded streets around the old harbour. Past catwalks and rooftops; the **harbourmaster's echo** keeps the Litany's first line |
| 8 | The Cannery Yards | East | Sheds and cranes on the quays. A crane that moved only in the past; the **foreman's echo**, the second line |
| 9 | Lighthouse Point | North-east headland | The old lighthouse; its stair stands only in the past. The **keeper's echo** at the lamp, the third line |
| 10 | The Mole | x +250 to +380 | The breakwater out to the Bastion between the standing walls of the Held Sea. The **Sea Gate** opens to the three lines |
| 11 | Bastion Halcyon | North, x +420, in the sea | The Undertow's chamber and **the Keel**, the Tide Guard's command frame. Then Commodore Marr, in person |
| 12 | The Drowned Library | South-east | Optional: Petra's request; three shelves to read open a reading room (Katana Augmentation); a Harrow that can be avoided |

Critical path, about 40 to 50 minutes: Cliff Garden → High Street → Signal House (Kairos) → the Clocktower (Trace
Reading) → across the Breach → Market Steps → the three echoes in any order → the Mole and the Sea Gate → the Keel →
Commodore Marr → back to Kairos. With the side requests, the Library, the caches and the sealed vaults the level runs
about an hour.

Progress tokens: `,halcyon,` `,at_halcyon,` (saves load here), `,kairos_h,`, `,trace,`, `,ha_line1,` `,ha_line2,`
`,ha_line3,`, `,ha_gate,`, `,keel,`, `,marr,`, `,halcyon_done,`; side requests `,petra_h,` `,shelf1-3,` `,shelves,`
`,ledger,` `,logbook,`; guards, caches and seals `,ha_*`.

When the Keel falls the Undertow stops and the Held Sea lies down into the bay (everything tagged `HalcyonScar`
goes, `HalcyonBloom` shows): the walls of water and the magenta light go, the stained ground heals, and the town lays a
plank footbridge over the Breach (the shortcut home). Kairos
tells her what the record says, and that it will be needed when both peoples sit down together.

**The Metroid rule.** The Breach is the map's barrier: authored, crossed only by reading, never changed (the
footbridge after the Keel is a second way, not a change to it). Whoever falls in walks out up a slipway on its south
side, which leads only back south. Traces stand only while she reads; they never save. Two
**sealed vaults** (Reweave, Dissonance) are seen here: Reweave, from Arche, opens one already.

### Trace Reading

| | |
| --- | --- |
| Input | **T** on the keyboard; on a pad, **LB** with it selected (D-pad left and right choose; Author, 2026-11-20) |
| Cost | None; a reading lasts 10 s, 1 s between readings; reading again while one lasts renews it |
| Range | Every trace within 40 m of her when she reads, and any she comes within 40 m of while it lasts |
| Traversal | **Traces**: what stood here once (a bridge, a stair, a catwalk, a roof) shows in pale silver and bears her weight while she reads. They fade over the last 2 s |
| Echoes | People the place remembers stand where they stood and say one thing, once: the Litany's lines, the town's record |
| Combat | Not in the first build (Proposed: the next blow of the machine she locks on to shows a beat early) |
| Locks | It reports `,trace,` to `PhysisUsedAbility`, so the trace sockets on Arche and elsewhere answer it |
| Visual stage | Memory layers: the past shows over the present |

### People

| Person | Kind | Role |
| --- | --- | --- |
| Kairos | Human historian, the Wise | Quest giver; teaches Trace Reading; reads the record; closes the level |
| Petra Lune | Human archivist | Side request: three shelves in the Drowned Library (Pistol Augmentation) |
| Ledger | Robot scribe of the Wise | Side request: its field logbook, left on Lighthouse Point (Defense Augmentation) |
| Commodore Hollis Marr | Human, the Bastion's commander (MetaHuman) | A voice on the Sea Gate's speaker; in person once the Keel falls |

### Enemies: the Tide Guard (machines without will, so they are destroyed)

The Hedge's machines in the Just's coastal service (the Grove's meshes): Tide Wasp 5, Tide Lancet 9, Tide Burl 16,
Tide Palisade 20, Tide Thresher 26 (guards the echoes and the Mole), Tide Harrow 60 (the Library; avoidable), and the
boss, **the Keel**, 130: a command frame fed by the Undertow. Its shield answers to four pumps round the chamber:
break them with the sidearm, then fight it. Living animals: the Grove's three
species stand in for the coast's own until those are made.

### Rewards

Five augmentations: Health (`,aug_hp9,`, the Undertow's Heart), Katana (`,aug_katana7,`, the Library's reading room),
Pistol (`,aug_pistol6,`, Petra), Defense (`,aug_defense7,`, Ledger), Agility (`,aug_agility7,`, Kairos, once the
record is read). Tide caches (cyan rays), sealed vaults (violet). Halcyon has its own page on the pause-menu map.

### Implementation

`Tools/halcyon/README.md` is the build contract; the pipeline is Arche's, cloned (`Tools/halcyon_meshes`,
`Tools/build_physis_halcyon.py`, `Content/Python/physis_halcyon_*.py`, `Tools/blueprint_logic/halcyon_logic.py`). The
level is `/Game/Levels/L_Halcyon`, assets `/Game/Halcyon`. A Divinity current in the Center's temple opens once the
Sunderer has fallen (`,sunderer,`) and carries her to the Cliff Garden.

**Status (2026-11-18).** Built in one pass: the land and look, the town and its landmarks as generated meshes (no
downloads; the Grove's scans and Hedge machines are reused), Trace Reading and its Blueprints (`BP_Trace`, the director,
the current, BP_Physis), the whole level's placement (449 actors, 78 machines, 35 traces), the map page, travel both
ways, saves (world 6), the cook lists. Tested by script in Play-in-Editor: arrival; the Clocktower refusing without
Kairos and teaching Trace Reading with him; reading the Harbour Bridge and standing on it, and falling into the
Breach when the reading ends; standing on every past stair (the office, the crane, the lighthouse) and the roofs
they reach; the three echoes' lines; the Sea Gate opening; the Keel's room ending the level (the Held Sea gone, the
footbridge and Commodore Marr shown); save and load on Halcyon; the current home and back. Not done or not played by
hand: any fight, walking the routes with the controls, the slipway, the side requests' rewards, the Library; Trace
Reading's combat use; Halcyon's own sound effects (Trace Reading, the echoes and the current borrow Arche's and the
Grove's; its music, *the Litany*, and its three ambience beds are its own, `Tools/build_physis_halcyon_audio.py`); the
coast's own animals. Kairos's, Petra's, Ledger's and Marr's lines, the echoes and the town's story are new writing for
the author to review.

**People (2026-11-19).** Kairos and Petra are the Conclave's MetaHumans of them; Ledger is the Conclave's robot
figure. Commodore Marr, who wore Rhea Sato's MetaHuman until then, has her own (`Content/Python/physis_earth_people.py`,
Proposed look: about fifty-seven, deep brown skin, cropped greying hair, the Just's black officer's coat with brass
buttons and a white collar). Checked in L_Halcyon where she stands after the Keel.

## Level 7 — Arche: Hesper, the City of One Voice (2026-11-18)

Author decisions (2026-11-18): the level after Halcyon is **the second First Ones' Great Installation, on Arche**, in
which Physis learns **Dissonance** from **Aeon**, as preparation for the Reckoning (ability 6 in the table); its look
is **realistic, a warm dusk**. Everything below that is not one of those decisions is Proposed, the name included.

### Premise

**Hesper**, "the Evening", is the Vigil's seat on Arche: a city on a high plateau on the line between Arche's day and
its night, where the sun has stood on the horizon for as long as there have been First Ones to watch it. Its people
argued under that sun for ten thousand years. When the war came the Vigil decided they could not afford to: they
raised **the Concord**, an engine that sounds one tone through every thread of Divinity in the city, so that inside
Hesper every voice agrees with the Vigil's. Where the tone is strongest it stands in the air as **Unison**: walls and
veils of trembling amber light that nothing out of tune can pass. The Concord's AL, **the Choir**, keep it sounding;
nothing ever told them to stop.

The **Serene** of Hesper did not leave. They stopped speaking, because in the Concord's field every word they said came
out as the Vigil's. **Aeon** has come from Kathodos to them, and brings Physis, because of what comes next: the Reckoning
needs both peoples at one table, and the Vigil cannot sit at it while an engine speaks for them. Aeon teaches her
**Dissonance**: to hold a note of her own inside someone else's, so that for a while the field around her is free to
disagree.

It mirrors Kathodos without repeating it: there the Vigil unmade their own city so no stranger could walk it; here they
unmade their own disagreement so no doubt could weaken them. The Vigil's fear here is **Vaelun**'s, the Precentor who
keeps the Concord: a divided people loses. She is not argued out of it. She hears the city argue again, and stays.

**Look (Author, 2026-11-18): realistic, warm dusk.** As realistic as Arche and Halcyon (scanned surfaces, physically
based materials, real light), under a sun that sits on the horizon: long raking light, long violet shadows, an
amber-rose sky going to deep blue overhead, warm haze in the low ground. The First Ones' pale stone takes the light as
honey and rose; the rock is red-brown and violet. Four lights tell four things apart: **Unison** (the Concord's tone)
glows **amber gold**, the Serene's lamps keep **ice blue**, the Vigil's works their cold **violet**, and **Dissonance**
shows as a clear **blue-white** ring. The Choir keep the AL's red. No post-process stylisation, no 3D text.

### Layout (x north, y east, metres; the plateau is about 1.1 km by 0.8 km, ringed by cliffs; the ground climbs north to the Concord)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Sunward Stair | South end, x −500 | She steps out of the current. Still Point; the current home stays here |
| 2 | The Long Terrace | x −480 to −300 | The road into the city along the cliff edge, the sun on the left. First Choir patrols |
| 3 | The House of Listeners | x −290 | The safe place: **Aeon**, and the Serene of Hesper: **Liss**, **Tavor**, **Anwe** |
| 4 | The Tuning Court | x −215 | A small Unison veil round a fallen bell. Aeon shows her how to hold a note of her own: **Dissonance** |
| 5 | **The Choir Wall** | x −150, cliff to cliff | A standing wall of Unison 6 m thick across the whole plateau. The barrier she remembers: crossed only inside Dissonance |
| 6 | The Bell Market | x −70 | Still Point where the ways part |
| 7 | The Reed Terraces | West | Stepped pools and reed beds; Unison veils across the causeways. **The Low Bell**, silenced in a shell of Unison |
| 8 | The Amber Galleries | East | Long colonnades; Unison closes the cross-walks into a maze. **The Middle Bell** |
| 9 | The Watch Spire | North-east | A tower on a rock terrace, its ramp barred by Unison gates one after another. **The High Bell** at its foot |
| 10 | The Nave | x +250 to +380 | The processional way to the Concord under arches, Unison across it again and again; break each with a fresh note |
| 11 | The Concord | North, x +420 | **The Choir Gate** opens when the three bells ring. Inside: the Concord's horn, its four tuning pylons, and **the Cantor**. Then Vaelun, in person |
| 12 | The Hall of Withheld Votes | South-east | Optional: Liss's request; three speaking stones sealed in Unison open the hall (Katana Augmentation); a Siegeframe that can be avoided |

Critical path, about 40 to 50 minutes: Sunward Stair → Long Terrace → House of Listeners (Aeon) → the Tuning Court
(Dissonance) → through the Choir Wall → Bell Market → the three bells in any order → the Nave → the Choir Gate → the
Cantor → Vaelun → back to Aeon. With the side requests, the Hall, the caches and the sealed vaults the level runs about
an hour.

Progress tokens: `,hesper,` `,at_hesper,` (saves load here), `,aeon_h,`, `,dissonance,`, `,hs_bell1,` `,hs_bell2,`
`,hs_bell3,`, `,hs_gate,`, `,cantor,`, `,vaelun,`, `,hesper_done,`; side requests `,liss,` `,hs_stone1-3,` `,hs_stones,`
`,tavor,` `,tuningfork,` `,anwe,` `,reedflute,`; guards, caches and seals `,hs_*`.

When the Cantor falls the Concord stops. Every Unison in the city (tag `HesperScar`) goes, the amber in the air goes
with it, and the city's own bells, rung by nobody, ring once each (`HesperBloom`). Vaelun hears the Serene speak for the
first time in eleven years. Aeon tells Physis that both peoples can now be asked to the table, and that asking is the
hard part.

**The Metroid rule.** The Choir Wall is the map's barrier: authored, crossed only inside Dissonance, never changed until
the Concord stops, and the Concord stopping is the level's end, so it never strands a player. Unison walls only open and
close around her; nothing moves. Two **sealed vaults** (Trace Reading, Reweave) are seen here, and both open already.
The Center's and the Conclave's Dissonance vaults (`physis_center_vaults.py`, the Conclave's Vault of Discord) now open
too.

### Dissonance

| | |
| --- | --- |
| Input | **C** on the keyboard; on a pad, **LB** with it selected (D-pad left and right choose; Author, 2026-11-20) |
| Cost | None; a note lasts 8 s; another can be held 2 s after it ends |
| Reach | A ring 9 m round her, which moves with her |
| Traversal | **Unison** (walls, veils, gates, steps) inside the ring thins and lets her through. It never closes on her: a panel she stands in waits until she is out |
| Locks | **Shells** of Unison round a thing (the bells, the speaking stones, the Cantor's pylons) break for good once she holds the ring on them for 3 s |
| Combat | The Choir's bolts falter inside the ring and go out (`BP_EnemyBolt`) |
| Sockets | It reports `,dissonance,` to `PhysisUsedAbility`, so every Dissonance vault on the other worlds answers it |
| Visual stage | Lighting depth: the ring shows the dusk without the Concord's amber in it |

### People

| Person | Kind | Role |
| --- | --- | --- |
| Aeon | First One, eldest of the Serene | Quest giver; teaches Dissonance; closes the level |
| Liss | Serene, a singer who stopped singing | Side request: three speaking stones in the Hall of Withheld Votes (Agility Augmentation) |
| Tavor | Serene, the bell-wright | Side request: his tuning fork, left at the foot of the Watch Spire (Defense Augmentation) |
| Anwe | Serene, the youngest | Side request: a reed flute from the Reed Terraces' far pool (Pistol Augmentation) |
| Vaelun | First One, Precentor of the Vigil | A voice in the Concord's speaking stone at the Choir Gate; in person once the Cantor falls |

The book names none of these but Aeon; their lines are new writing for the author to review. Vaelun keeps one engine
and leads no one: the Vigil's leader is still unnamed (decision 6 below).

### Enemies: the Choir (AL: tools, so they are destroyed), and Hesper's animals

The Conclave's AL, in the Concord's service (the Ward's meshes): Choir Mite 5, Choir Lancer 9, Choir Bulwark 16,
Choir Hunter 20, Choir Reaver 26 (guards the bells and the Nave), Choir Siegeframe 60 (the Hall; avoidable), and the
boss, **the Cantor**, 140: a floating ring of pipes round a masked core, the Concord's own voice. Its shield answers to
four tuning pylons round the court, each sealed in a Unison shell: break a shell with Dissonance, then stop the pylon
with the sidearm. Arche's own animals, maddened by the tone, hold the open ground between (the air-swimmers of
Kathodos, as there: they scatter and gather again).

### Rewards

Five augmentations: Health (`,aug_hp10,`, the Concord's Heart), Katana (`,aug_katana8,`, the Hall of Withheld Votes),
Pistol (`,aug_pistol7,`, Anwe), Defense (`,aug_defense8,`, Tavor), Agility (`,aug_agility8,`, Liss). Dusk caches
(gold rays), sealed vaults (violet). Hesper has its own page on the pause-menu map.

### Implementation

`Tools/hesper/README.md` is the build contract; the pipeline is Halcyon's and Arche's, cloned (`Tools/hesper_meshes`,
`Tools/build_physis_hesper.py`, `Content/Python/physis_hesper_*.py`, `Tools/blueprint_logic/hesper_logic.py`). Hesper is
on Arche, so it reuses Kathodos's architecture, its First Ones, its animals and the Ward's AL, regraded for the dusk.
The level is `/Game/Levels/L_Hesper`, assets `/Game/Hesper`. A Divinity current in the Center's sanctum, north-east of
the Heartbloom, opens once the Keel has fallen (`,keel,`) and carries her to the Sunward Stair.

**Status (2026-11-19).** Built in one pass: the plateau, its western drop and the dusk look; Hesper's own meshes
(Unison panel and shell, the bells, the Concord, its pylons, the Watch Spire, the parapet, the Cantor) as generated
meshes, with Kathodos's architecture, First Ones, animals and the Ward's AL regraded warm; Dissonance and its
Blueprints (`BP_Unison`, `BP_Dissonance`, the director, the current, BP_Physis, `BP_EnemyBolt`'s faltering bolts);
the whole level's placement (646 actors, 78 enemies, 92 pieces of Unison of which 64 are the Choir Wall); 88 voiced
pages and scans (Kokoro); the map page; travel both ways; saves (world 7); the cook lists; the music, *One Voice*
(A Aeolian: a chant in unison that breaks into harmony), and three ambience beds (wind, the Concord, the reeds), all
imported and placed (`Tools/build_physis_hesper_audio.py`). Tested in Play-in-Editor by script
(`Saved/Hesper/run/pie_hesper.py`, at low quality): arrival (tokens, quest, Hesper's own music and beds); the Tuning
Court refusing without Aeon and teaching Dissonance with him; the Fallen Bell Shell thinning under the note and
breaking after 2 s; the Choir Wall stopping her without the note, letting her through with it and closing behind her
once she is clear; the three bell shells breaking after 3 s each and the Choir Gate sinking (she walks through);
a drone's bolt hitting her without the note and bursting into sparks inside it; a pylon shell breaking, and an intact
one stopping a shot at its pylon; the Cantor's ending (`,cantor,` given: all 27 scarred pieces hidden, the bloom
shown, every piece of Unison gone, the wall open); save and load on Hesper (world 7, the exact spot); the current to
the Center and back. The Choir Gate opens the moment the third bell rings, wherever she is; the director keeps the
objective "Follow the Nave north to the Choir Gate" until she is 25 m short of the gate (or past it), then gives
"Silence the Cantor", never after the Cantor (tested).
Not done or not played by hand: any fight (the Cantor's shield and its pylons, the Choir), walking the routes with the
controls and the pad's D-pad hold, the Hall of Withheld Votes, the side requests' rewards, the music and beds by ear,
Play-in-Editor at Epic quality (8 GB is tight with the desktop's 3 GB). Aeon's, the Serene's and Vaelun's lines, the
bells and the city's story are new writing for the author to review.

## Level 8 — Earth: Morrow, the Valley Before Morning (2026-11-19)

Author decisions (2026-11-19): the level after Hesper is **the third Earth Great Installation**, and the **first
hardened** one: Physis cannot undo it from outside and must enter the mind of someone inside (an Inner Installation).
She learns **Sit With** there (ability 8 in the table). Its look is **realistic, a cold dawn**. Everything below that
is not one of those decisions is Proposed, the name included.

### Premise

**Morrow** is a reservoir town of the Just high in Earth's northern mountains. Its dam powered the Meridian Front, and
the Front's mountain depot, **the Hold**, is built into the dam. Its Warden is **Maren Holt**. Her son **Tam**, a
pilot, fell at Meridian in the last week of the fighting, days before Physis came. The news reached Morrow at dawn,
over the telegraph, and was carried up to the dam in a letter. Maren read it on the crest as the sun came over the
eastern ridge. Then she turned the Hold's cold engine, **the Lull**, on her own valley.

The Lull forces Divinity through every drop of water in Morrow so that nothing goes on from that hour. The reservoir
froze. Frost stands on everything, mist lies in the low ground, and for forty days the sun has stood just under the
eastern ridge. Where it is strongest the forcing stands up as **Rime**: walls and crusts of hoarfrost with the forced
magenta deep in them. Whoever in the town was grieving that morning was caught in it: **the Stilled**, frosted where
they stood when they heard, alive, not moving. The Hold's machines, **the Frost Guard**, keep the dam. The Hold is
**hardened**: the Lull is bound to Maren's own mind, and Settle cannot touch it. It is the first time Physis's power
is refused.

**Edda Holt**, Maren's mother and Tam's grandmother, is not Stilled. She lost her husband twenty years ago and learned
then what she teaches Physis: **Sit With**. Not mending, not settling. Staying, while someone cannot bear it, until
they can.

It mirrors the Grove and Halcyon without repeating them: there the Just forced a living thing and the sea; here a
grieving mother has forced time, and kept one morning from ending. The Just's fear here is Maren's: if the morning
ends, he is gone. She is not argued out of it, and Physis does not fight her. She is sat with, and the sun comes up.

**Look (Author, 2026-11-19): realistic, cold dawn.** As realistic as Halcyon and Hesper (scanned surfaces, physically
based materials, real light) in the blue hour before sunrise: the sun 2 degrees under the eastern ridge, the sky
pale gold low in the east going to steel blue overhead, the western peaks' snow catching the first pink, the valley
in cold blue shadow, mist in the low ground and on the ice, frost on every roof and branch, long soft shadows. Three
lights tell three things apart: the Just's machines keep **amber**; the Rime (forced Divinity) shows **magenta** deep
in white frost; **Sit With** is a small warm **ember rose**, the one warm light in the valley. When the Lull stops
the sun clears the ridge: the level's one change of light, from cold dawn to morning. No post-process stylisation,
no 3D text.

### Layout (x north, y east, metres; the valley is about 1.1 km by 0.8 km, walled by peaks; it climbs north to the dam)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Pass Chapel | South end, x −500 | She steps out of the current. Still Point; the current home stays here |
| 2 | The Orchard Road | x −480 to −300 | Frozen orchards in the mist. First Frost Guard |
| 3 | The Mill House | x −290 | The safe place: **Edda Holt**, **Corin Vell** (the dam engineer who walked out of the Hold the first night), and **Pilgrim**, the Hold's courier Mechanoid, which carried the letter |
| 4 | Edda's Bench | By the Mill House | On the frozen millpond's bank. The miller is Stilled at his wheel. Edda shows Physis how to sit: **Sit With** |
| 5 | **The Gorge** | x −150, wall to wall | The river's gorge, 26 m across, frozen. The **Ferry Bridge** is buried in a mound of Rime, its keeper Stilled at its head. The barrier she remembers: opened only by sitting with him |
| 6 | Chapel Square | x −70 | Still Point where the ways part |
| 7 | The Schoolhouse | West | Rime walls ring the school yard. Tam's teacher, **Ada Lowe**, Stilled at its door |
| 8 | The Glider Field | East, on a bench above the town | Where Tam learned to fly. His friend **Jory Pike**, Stilled by the hangar with the glider they built |
| 9 | The Telegraph House | North-east rock | Up a frosted path. **Ines Okon**, the operator who took the message down, Stilled at her key |
| 10 | The Dam Stair | x +250 to +380 | The long stair up the dam's face beside the frozen spillway; the Frost Guard's heaviest |
| 11 | The Crest and the Hold | North, x +420, on the dam | Maren, Stilled herself on the crest with the letter in her hand. Settle is refused. With the three memories, Physis sits with her and goes in |
| 12 | **Inner Installation: The Morning** | In Maren's mind | Rooms made of what she lost: the Kitchen (the letter on the table), the Long Hall (his door at every age), the Field (the glider in the mist), and the Crest as she remembers it, where **the Unrisen** waits |
| 13 | The Ice House | South-east | Optional: Corin's request; his night shift, three Stilled in the Hold's old ice house (Katana Augmentation); a Frost Harrow that can be avoided |

Critical path, about 45 to 55 minutes: Pass Chapel → Orchard Road → Mill House (Edda) → Edda's Bench (Sit With) → the
Ferry Bridge → Chapel Square → the three Stilled in any order → the Dam Stair → the Crest → the Morning (four rooms
and the Unrisen) → Maren → back to Edda. With the side requests, the Ice House, the caches and the sealed vaults the
level runs about an hour.

Progress tokens: `,morrow,` `,at_morrow,` (saves load here), `,edda,`, `,sitwith,`, `,mw_bridge,`, `,mw_mem1,`
`,mw_mem2,` `,mw_mem3,` (the three memories), `,mw_inner,` (inside), `,mw_room1-3,`, `,mw_still,` (the Unrisen stops),
`,unrisen,`, `,maren,`, `,morrow_done,`; side requests `,corin,` `,mw_crew1-3,` `,mw_crew,` `,pilgrim,` `,satchel,`;
guards, caches and seals `,mw_*`.

The three Stilled each wake with something of Tam that Maren has stopped letting herself know (what he was like at
eight, what he said before his first flight alone, the last line he sent): the three memories. Without them Maren
does not let her in.

When the Unrisen is sat with, the Lull stops. Every Rime in the valley (tag `MorrowScar`) goes, the Stilled all wake,
the reservoir's ice breaks, and **the sun clears the eastern ridge** (`MorrowBloom`, and the director raises the sun
over 40 s). Maren comes down from the crest with Edda. Edda tells Physis that the morning was always going to end, and
that it was never her job to end it, only not to leave.

**The Metroid rule.** The Gorge is the map's barrier: authored, opened once by Sit With, never changed after. Whoever
falls in walks out up a ramp on its south side, which leads only back south. Rime walls only thaw while she sits by
the person they hold; nothing moves. The Inner Installation is entered only from the crest and left only at its end
or by its Still Point's way back to the crest; dying inside respawns at its Still Point. Two **sealed vaults** (Trace
Reading, Dissonance) are seen here, and both open already.

### Sit With

| | |
| --- | --- |
| Input | **H** on the keyboard; on a pad, **LB** with it selected (D-pad left and right choose; Author, 2026-11-20) |
| Cost | None. She kneels where she is; she stays until she presses again, moves, or is struck |
| Reach | Whoever is within 3 m of her |
| Traversal and locks | **The Stilled**: sitting with one for 4 s wakes them. They say what they were holding, give their token, and whatever their Rime held opens (the bridge, a yard wall, a door) |
| Inner Installations | Sitting with someone at a hardened place, once she understands enough of them (here the three memories), takes her into their mind |
| Combat | Grief bosses: fight until it stops attacking, then sit with it. The spoken final stage plays while she sits and pauses if she stands; it cannot fail. While she sits her Composure comes back slowly (Proposed) |
| Sockets | It reports `,sitwith,` to `PhysisUsedAbility`, so later Inner Installations and vaults answer it |
| Visual stage | Interior worlds: the mind-spaces, and the one warm light in a cold place |

### People

| Person | Kind | Role |
| --- | --- | --- |
| Edda Holt | Human, Maren's mother (MetaHuman) | Quest giver; teaches Sit With; closes the level |
| Corin Vell | Human, the dam's engineer, the Just (MetaHuman) | Side request: his three Stilled crew in the Ice House (Katana, then Pistol Augmentation) |
| Pilgrim | Mechanoid courier of the Just | Side request: its satchel, left at the Telegraph House (Defense Augmentation) |
| Warden Maren Holt | Human, the Hold's commander, the Just (MetaHuman) | Stilled on the crest; met in her mind; in person once the Unrisen is sat with |
| The Stilled | Humans of Morrow | The miller, the bridge keeper, Ada Lowe, Jory Pike, Ines Okon, Corin's crew |

The book names none of these. Their lines, Tam, and the town's story are new writing for the author to review.

### Enemies: the Frost Guard (machines without will, so they are destroyed), and the Rime-shapes

The Hedge's machines in the Hold's service (the Grove's meshes, frosted): Frost Wasp 5, Frost Lancet 9, Frost Burl
16, Frost Palisade 20, Frost Thresher 26 (guards the Stilled and the Dam Stair), Frost Harrow 60 (the Ice House;
avoidable). In the Morning, **Rime-shapes**: Maren's grief, frost given form. They are not machines and not destroyed:
struck enough, one scatters and gathers again (the rule for the living). The boss, **the Unrisen**, 150: a kneeling
figure of Rime as tall as the house, holding the morning down in its arms. Fight it until it stops attacking; then
sit with it.

### Rewards

Five augmentations: Health (`,aug_hp11,`, the Lull's Heart), Katana (`,aug_katana9,`, the Ice House), Pistol
(`,aug_pistol8,`, Corin), Defense (`,aug_defense9,`, Pilgrim), Agility (`,aug_agility9,`, Edda, afterwards). Frost
caches (cyan rays), sealed vaults (violet). Morrow has its own page on the pause-menu map.

### Implementation

`Tools/morrow/README.md` is the build contract; the pipeline is Halcyon's, cloned (`Tools/morrow_meshes`,
`Tools/build_physis_morrow.py`, `Content/Python/physis_morrow_*.py`, `Tools/blueprint_logic/morrow_logic.py`). Morrow is
on Earth, so it reuses the Grove's ground, scans and Hedge machines and Halcyon's houses, frosted. The level is
`/Game/Levels/L_Morrow`, assets `/Game/Morrow`; the Morning is built in the same level, an island in the mist 1.6 km
north of the dam. A Divinity current in the Center's sanctum, south-east of the Heartbloom, opens once the Cantor has
fallen (`,cantor,`) and carries her to the Pass Chapel.

**Status (2026-11-19).** Built in one pass: the valley, the dam and its reservoir, the cold-dawn look (frost on every
upward face through Morrow's copies of the Grove's masters, `M_MW_*`; snow on the peaks; the sun under the eastern
ridge), Morrow's own meshes (52: the Rime, chapel, mill and wheel, Edda's bench, the Ferry Bridge, school, hangar and
glider, telegraph, the dam's crest and stair, the Hold, the ice house, the eight Stilled, the Rime-shapes, the Unrisen
fighting and kneeling, and the Morning's kitchen, hall, islands and walks) with Halcyon's houses and the Grove's trees,
scans and Hedge machines frosted; Sit With and its Blueprints (`BP_Stilled`, `BP_SitWith`, the director, the current,
BP_Physis); the whole level's placement (502 actors, 79 enemies, 13 Stilled and memories); 89 voiced lines (Kokoro:
Divinity, the people, the Stilled's words and Maren's stage lines); the map page; travel both ways; saves (world 8);
the cook lists; the music, *The Valley Before Morning* (D minor, the lullaby, turning to D major in its morning
section), three beds (the valley, the Lull, the Morning) and three effects (Sit With, the waking, the way in). Tested
in Play-in-Editor by script (`Saved/Morrow/run/pie_morrow.py`, at low quality): arrival (tokens, objective, Morrow's own
music); Edda's bench refusing without Edda and teaching Sit With with her; kneeling (the get-up clip held at its
half-kneel, weapons hidden), the glow, standing by pressing again and by moving; the miller, the bridge keeper (the
Ferry Bridge blocked by its Rime, then crossed), Ada, Jory and Ines waking after 4 s each and the three memories
giving `,mw_mems,`; Maren taking her into the Morning; the chair, his door and the glider opening the Rime doors and
the way; falling out of the Morning and coming back in the kitchen; the Unrisen hit to nothing and the encounter
giving `,mw_still,` and the kneeling Unrisen; the spoken stage (13 lines at 6.5 s, paused while she stands, resumed)
ending in `,unrisen,`, her return to the crest, the Rime gone, the reservoir thawed, Maren in person; the sunrise
(pitch -5 to -26 and 5.5 to 15 lux over 40 s); save and load on Morrow (world 8, the exact spot, the sun already up);
the current to the Center and back.
Not done or not played by hand: any fight (the Frost Guard, the Rime-shapes, the Unrisen with the sword and gun), the
routes walked with the controls and the pad's D-pad hold (Mend fires as the hold begins, as Reload and the weapon
switch do for the other holds), the Ice House and Corin's crew, Pilgrim's satchel, the side requests' rewards, the
music and beds by ear, Play-in-Editor at Epic quality. The Unrisen bursts as a machine does when it stops (the living
"scatter and gather again" is still only words); the kneeling Unrisen then takes its place. The story, Tam, the Stilled's and Maren's lines are new
writing for the author to review.

**People (2026-11-19).** Edda, Corin and Maren, who wore the Conclave's MetaHumans until then (Wen, Marek, Ama), are
their own (`Content/Python/physis_earth_people.py`; looks Proposed): Edda, seventy-four, white hair braided up, a deep
red knitted shawl over a cream blouse and a slate skirt; Corin, about forty-four, a short dark beard and an ochre
oilskin; Maren, in her forties, her mother's face drawn leaner, in the Just's olive field greatcoat and an officer's
peaked cap as her Stilled figure wears them (`SM_OP_Stilled7`). Play-tested: Edda and Corin show in the valley and
Edda's conversation opens and closes; Maren checked on the crest in the editor. Pilgrim is the Conclave's robot figure.

## Level 9 — Arche: Asteria, the City of Hidden Stars (2026-11-19)

Author decisions (2026-11-19): the level after Morrow is **the third First Ones' Great Installation, on Arche**, and the
**second hardened** one (an Inner Installation in a Vigil mind). Physis learns **no new ability**: the level combines
the ones she has (Reweave, Dissonance, Sit With). Its look is **realistic, night**. Everything below that is not one of
those decisions is Proposed, the name included.

### Premise

**Asteria** is a First Ones' city in an old crater on Arche's night side, where the sun has never risen. It was built
round **the Orrery**, the First Ones' great observatory; for ten thousand years the Serene of Asteria kept their lamps
low and read the sky. Eleven years ago **Ysel**, a Serene star-reader and the bond of **Caedra**, the Vigil's
Star-warden, was on the Orrery's roof reading the lights of the first human ships to cross Arche's sky. One of them took
the Orrery for a weapon and fired once. The next night Caedra raised **the Shroud**: the Vigil's engine on the Orrery,
which draws the dark down over Asteria so that nothing from the sky can find it. The stars went out. Where the Shroud is
strongest it stands up as **Umbra**: walls and veils of dark with the Vigil's violet deep in them. Whoever was looking
up that night was caught: **the Veiled**, wrapped in the dark where they stood, alive. The Orrery is **hardened**: the
Shroud is bound to Caedra's own mind.

**Aeon** brings Physis, because of what she did at Morrow, and because the Reckoning needs a Vigil chair that someone can
sit in. The Vigil's fear here is Caedra's: if the sky comes back, it will only be beautiful, and Ysel will not be under
it. She is not argued out of it. She is sat with, and she looks up.

**Look (Author, 2026-11-19): realistic, night.** As realistic as Hesper and Morrow: moonlight from high in the
north-west, cold and silver-blue; a deep blue-black sky with the moon and, under the Shroud, no stars, only a slow
violet veil over the zenith; the city's own lights carry the scene. Four lights tell four things apart: the Serene's
lamps **ice blue** (only the House of Lamps' burn until the end), the Umbra **violet in black**, the AL's **red**, and
**Sit With**'s small **ember rose**. When the Averted is sat with the stars come out (and the galaxy's band), the
moonlight brightens and every lamp in the city lights: the level's one change of light. Exposure is fixed (EV100 0.5),
so the eye never adapts the night into day. No post-process stylisation, no 3D text.

### Layout (x north, y east, metres; the crater is about 1.1 km by 0.8 km, ringed by its rim; the floor climbs north to the Orrery)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Moon Gate | South end, x −500 | She steps out of the current. Still Point; the current home stays here |
| 2 | The Lamplit Way | x −480 to −300 | Unlit lamps on every column. First Night Ward patrols |
| 3 | The House of Lamps | x −290 | The safe place, the only lamps lit: **Aeon**, **Ithril** (Ysel's sister) and **Wend** (the lens-grinder) |
| 4 | **The Rift** | x −150, wall to wall | A crack 26 m across and 22 m deep. **The Moonbridge** (Kathodos's Span) was unwoven: **Reweave** it; the dark stands across its far end: hold **Dissonance** through it. The barrier she remembers. A ramp leads out of the Rift, south only |
| 5 | The Star Market | x −70 | Still Point where the ways part |
| 6 | The Moon Pools | West | Stepped pools; the far one deep, **Ithe** (Ysel's student) Veiled on its island. Three slabs of restless causeway (Reweave, 12 s each) |
| 7 | The Lantern Galleries | East | Colonnades round the lamp-makers' court; the dark closes every way in (Dissonance). **Corrah**, the lamp-maker, Veiled at her bench |
| 8 | The Watch Rock | North-east | A rock 12 m high with sheer sides; **the Sky Stair** unwoven (Reweave). **Hollin**, the old star-reader, Veiled on the top; Wend's lens |
| 9 | The Night Road | x +250 to +370 | Walls on both sides, the dark across it four times; the Ward's heaviest |
| 10 | The Orrery | North, x +440 | The court, the Orrery and the Shroud's vanes; **Caedra** Veiled before its door with her staff. With the three memories, Physis sits with her and goes in |
| 11 | **Inner Installation: The Night Within** | In Caedra's mind | The reading room (Ysel's chart), the Stair of Lamps (the small lamp, still lit), the roof (her telescope), and where the night fell, where **the Averted** waits |
| 12 | The Hall of Charts | South-east | Optional: Ithril's request; three star-stones sealed in the dark (Dissonance) open the Hall (Katana Augmentation); a Siegeframe that can be avoided |

Critical path, about 40 to 50 minutes: Moon Gate → Lamplit Way → House of Lamps (Aeon) → the Moonbridge → Star Market →
the three Veiled in any order → the Night Road → the Orrery → the Night Within (three rooms and the Averted) → Caedra →
back to Aeon.

Progress tokens: `,asteria,` `,at_asteria,` (saves load here), `,aeon_a,`, `,as_bridge,`, `,as_mem1,` `,as_mem2,`
`,as_mem3,` `,as_mems,`, `,as_stair,`, `,as_inner,` (inside), `,as_room1-3,`, `,as_still,` (the Averted stops),
`,averted,`, `,caedra,`, `,asteria_done,`; side requests `,ithril,` `,as_stone1-3,` `,as_stones,` `,wend,` `,lens,`;
guards, caches and seals `,as_*`.

The three Veiled each wake with something of Ysel that Caedra has stopped letting herself know (the stars counted aloud
to Ithe until she slept, the lamp Corrah made that lit only the page, what Ysel said from the roof: *Come up. Come and
look. They are beautiful.*). Without them Caedra does not let her in.

**The Metroid rule.** The Rift is the map's barrier: authored, opened once by Reweave (for good), its dark crossed only
inside a note, and the dark going is the level's end, so it never strands a player. Whoever falls into the Rift walks
out up the ramp on its south side. The Night Within is entered only from the Orrery's court and left only at its end;
falling inside brings her back to its Still Point. Two **sealed vaults** (Sit With, Resonance Link) are seen here, and
both open already.

### People

| Person | Kind | Role |
| --- | --- | --- |
| Aeon | First One, eldest of the Serene | Quest giver; closes the level (Agility Augmentation) |
| Ithril | Serene, Ysel's sister, keeper of the Hall of Charts | Side request: the three star-stones (Pistol Augmentation; the Hall's Katana) |
| Wend | Serene, the lens-grinder | Side request: his lens, left on the Watch Rock (Defense Augmentation) |
| Caedra | First One, Star-warden of the Vigil | Veiled before the Orrery; met in her mind; in person once the Averted is sat with |
| The Veiled | Serene of Asteria | Ithe, Corrah, Hollin |

The book names none of these but Aeon; their lines, Ysel, and the city's story are new writing for the author to
review. Caedra keeps one engine and leads no one: the Vigil's leader is still unnamed (decision 6 below).

### Enemies: the Night Ward (AL: tools, so they are destroyed), Arche's animals, and the Umbra-shapes

The Conclave's AL in the Shroud's service: Night Mite 5, Lancer 9, Bulwark 16, Hunter 20, Reaver 26, Siegeframe 60 (the
Hall; avoidable); Arche's air-swimmers in the open ground. In the Night Within, **Umbra-shapes**: Caedra's grief, the
dark given a First One's form, always with its long hands over its face (Unseeing 6, Veiled Mourner 18; they scatter
and gather again). The boss, **the Averted**, 160: a First One of the dark as tall as a house, its hands over its face so
it will never have to look up. Fight it until it stops attacking; then sit with it.

### Rewards

Five augmentations: Health (`,aug_hp12,`, the Shroud's Heart), Katana (`,aug_katana10,`, the Hall of Charts), Pistol
(`,aug_pistol9,`, Ithril), Defense (`,aug_defense10,`, Wend), Agility (`,aug_agility10,`, Aeon, afterwards). Night caches
(cyan rays), sealed vaults (violet). Asteria has its own page on the pause-menu map.

### Implementation

`Tools/asteria/README.md` is the build contract; the pipeline is Hesper's and Morrow's, cloned (`Tools/asteria_meshes`,
`Tools/build_physis_asteria.py`, `Content/Python/physis_asteria_*.py`, `Tools/blueprint_logic/asteria_logic.py`). The
level adds no gameplay Blueprint besides its director and current: it places Kathodos's `BP_Weave`, Hesper's `BP_Unison`
(worn as the dark, `M_AS_Umbra`) and Morrow's `BP_Stilled` and `BP_SitWith` (the Veiled in `M_AS_Veiled`). The level is
`/Game/Levels/L_Asteria`, assets `/Game/Asteria`; the Night Within is built in the same level, islands in the dark 1.6
km north of the Orrery. A Divinity current in the Center's sanctum, south-west of the Heartbloom, opens once the Unrisen
has been sat with (`,unrisen,`) and carries her to the Moon Gate.

**Rewrite (Author, 2026-11-21).** After a review of the writing (72 findings, in
`Saved/Asteria/review/2026-11-20_story_review.json`) the author decided: the final stage is rewritten whole, with
nothing shared with Morrow's; twelve more Veiled stand in the streets and wake when the Shroud lifts; the Shroud was
woken the same night the ships came (one night, not two), and it is an old engine, as old as the Orrery's dome, that
Caedra woke; the human ships came in answer to the First Ones' first strike (canon note above); Asteria gives one
augmentation, Health (the Shroud's Heart), and the other four gifts are keepsakes with Divinity (the First Chart in the
Hall, Ysel's sight, Wend's first lens, Ysel's ring); Ithe and the Veiled Mourner keep their names; Caedra speaks in her
own voice (bf_emma, also at the Threshold); a "bond" is the one a First One has chosen and who chose them; Aeon's nine
thousand years stay; the level was built to match the text (the Stair of Lamps climbs 7.7 m, the Shroud's vanes and the
Orrery's door leaf are their own pieces and change when it lifts, arches stand over the Night Road, the city's lamps
are dark until the stars come out (`M_AS_LampGlow` on MPC_Grove's Heal), the Hall of Charts is barred by the dark until
its stones break); the five animals have night names so their entries log. Where this section's older paragraphs
differ, this paragraph and the lore file are right. Scripted Play-in-Editor passes after the rewrite
(`Saved/Asteria/run/pie_2026-11-21c.log`). Not done: Kathodos's lines that the date contradicts (Sael's "only nine
hundred... never seen the Garden"), Halcyon's KairosDone key clash, the Night Ward standing down after the stars, and
anything played by hand.

**Status (2026-11-19).** Built in one pass: the crater, the Rift, the Moon Pools and the Watch Rock; the night look (the
sky dome `M_AS_Sky` with the moon, the hidden stars and the Shroud's veil; moonlight; fixed exposure, tuned from editor
captures); Asteria's own meshes (34: the Orrery and the Shroud, the Night Within's rooms, the Veiled, Caedra, the
Umbra-shapes and the Averted, props) with Kathodos's architecture, crystals and animals and the Ward's AL regraded for
night; the whole level's placement (643 actors, 87 enemies, 16 pieces of the dark, 31 lamps that light at the end, 8
Veiled and memories); 87 voiced lines (Kokoro); the map page; travel both ways; saves (world 9); the cook list; the
music, *The City of Hidden Stars* (E minor, the counting, turning to E major when the stars come out), four beds and
the way-in effect. Tested in Play-in-Editor by script (`Saved/Asteria/run/pie_asteria.py`, at low quality): arrival
(tokens, objective, Asteria's own music, the stars hidden); the Moonbridge rewoven and its token; the dark at its far
end stopping her without a note and letting her through with one; the three causeway slabs rewoven to the island and
letting go after 12 s; Ithe, Corrah and Hollin waking (the Galleries' dark tested the same way; the Sky Stair rewoven and
checked continuous from its foot to the rock's top) and `,as_mems,`; Caedra taking her into the Night Within; the chart,
the lamp and the telescope opening the dark doors and the way; a fall inside bringing her back to the reading room; the
Averted struck down and `,as_still,`; the spoken stage (13 lines at 6.5 s, paused while she stands, resumed) ending in
`,averted,`, her return to the court, every piece of the dark gone, the lamps lit, Caedra in person, the stars coming out
over 30 s and the moon to 1.6 lux; save and load on Asteria (world 9, the exact spot, the stars already out); the
current to the Center and back. No Blueprint runtime errors in the log.
Not done or not played by hand: any fight (the Ward, the animals, the Umbra-shapes, the Averted with sword and gun:
the tests cleared enemies near each Veiled, since a struck Physis correctly stands up), the routes walked with the
controls (the crossings were tested by swept moves), the Hall of Charts and the side requests' rewards, the music and
beds by ear, Play-in-Editor at Epic quality. The elements pass (`physis_elements.py`) was not run, as for Halcyon,
Hesper and Morrow. The Shroud's violet vanes are part of the Orrery's mesh and still glow after it lifts. Ithril and
Wend wear Kathodos's Serene figures. The story, Ysel, the Veiled's and Caedra's lines are new writing for the author to
review.

## Level 10 — The Threshold: the Reckoning (2026-11-20)

Author decisions (2026-11-20): the level after Asteria is **the Reckoning** (Act 3, book ch. X) at **the Threshold**:
Physis gathers both peoples at one table. The way in is **contested**: holdout machines of both sides that never stood
down hold the Threshold, and she fights and solves her way in with every ability she has. **The table is quiet**: a
spoken set piece with no combat. She learns **no new ability**; when the table sits she reaches a **new fidelity stage
above max** (stage 4: 200% view distance, and Graphics Quality offers **Ultra**, the engine's Cinematic shadows,
effects, post-processing and textures, by choice only). Its look is **realistic, deep space**. Everything below that is
not one of those decisions is Proposed, the name included.

### Premise

**The Threshold** is a small airless moon in the empty space between the two peoples' sovereign space, and the old
observatory station built across it. Human observers built it in the 2180s, and in 2187 its great dish, **the Great
Ear**, heard Divinity for the first time. In the century after, the Serene came to listen with them: the Threshold was
the one place the two peoples ever shared. The observers' field, **the Envelope**, still holds a skin of air a few
hundred metres deep over the crater: enough to breathe, too thin to hide a single star.

In the war's first year both sides claimed it and its people left. The Just's machines, **the Picket**, took the
Earthward half; the Vigil's AL, **the Cordon**, took the Archeward half; and their lines have faced each other across
the station for eleven years. Nobody relieved them. Their orders came from the two commands that will not come to any
table: the one who leads the Vigil, and the Just's high command.

**Aeon** and **Kairos** chose the Threshold for the Reckoning because it is the only ground that was ever both peoples'.
**Cassian**, a Robot, has come with Kairos. The ones Physis reached wait off the station in their ships: for the Just,
**Commodore Hollis Marr** (Halcyon) and **Warden Maren Holt** (Morrow); for the Vigil, **Precentor Vaelun** (Hesper) and
**Star-warden Caedra** (Asteria). No ship can dock while the machines hold the docks, and by the Threshold's old rule
nobody comes to its table until the Mast's light calls them.

The fear here is everyone's: that sitting down with the other side forgives what cannot be forgiven. Nobody is argued
out of it. Physis opens both docks and lights the Mast; the delegations come in; the table is laid under the Great Ear.
She sits with them, keeps Maren from leaving, and reads the room until it shows them the night both peoples first
listened here together. The Reckoning is not peace. It is a record both sides agree to carry, both peoples' machines on
the Threshold stood down, two empty chairs, and a promise to come back to the table. Cassian asks *Did it work?*
Physis does not know. *Some of it*, she says.

**Look (Author, 2026-11-20): realistic, deep space.** As realistic as Hesper, Morrow and Asteria (scanned surfaces,
physically based materials, real light) in vacuum: a black sky with the galaxy's band across it, hard dense stars, and
the Threshold's white sun in the south-east, 34 degrees up (just clear of the crater's rim from anywhere on the floor),
so every rock, truss and dish throws a long black shadow. Two stars burn brighter than the rest, low in the north on
either side of the Great Ear: the Sun (Earth's) and Arche's. No haze, no fog, no sky light worth the name. Grey regolith pitted with small craters, the station's white panels, steel and gold foil,
dark solar glass. Five lights tell five things apart: the observers' station lights **warm white** (dark until the
table sits), the Picket's **amber**, the Cordon's AL **red** with the Vigil's **violet** works, **Sit With**'s ember
rose, and **Trace Reading**'s pale silver. When the Reckoning ends every light on the station comes on, both lines go
dark, and the Great Ear turns from the horizon to the zenith to listen again: the level's one change of light. Exposure
is fixed. No post-process stylisation, no 3D text.

### Layout (x north, y east, metres; the crater is about 1.1 km by 0.8 km, ringed by its rim; the floor climbs north to the Observatory)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Landing | South end, x −500 | She steps out of the current onto the old landing pad. Still Point; the current home stays here |
| 2 | The Antenna Field | x −480 to −300 | Old antennas and fallen trusses along the road. First pockets of both lines |
| 3 | The Observers' Lodge | x −290 | The safe place: **Aeon**, **Kairos** and **Cassian**; **Petra Lune** and **Ledger** of the Wise |
| 4 | **The Cut** | x −150, rim to rim | A trench 26 m across and 22 m deep, burned across the crater in the war's first battle. The cable car's pylons stand on both rims: pull across along them (**Resonance Link**); the Picket's barricade holds the far rim (**Settle**). The barrier she remembers. A ramp leads out of the Cut, south only |
| 5 | The Concourse | x −70 | Still Point where the ways part |
| 6 | The Earthward Dock | West | The Just's pad, held by the Picket: barricades round it (**Settle**), its gantry's stair standing only in the past (**Trace Reading**). Light the beacon on the gantry and the Just's ship comes down |
| 7 | The Archeward Dock | East | The Vigil's pad, held by the Cordon: the gangway to its beacon unwoven (**Reweave**), the beacon sealed in the Vigil's ward-light (**Dissonance**). Light it and the Vigil's ship comes down |
| 8 | The Mast | North-east | The signal mast on a rock 12 m high: its stair burned away (**Trace Reading**), its lamp room behind the Cordon's lattice (**Light Step**). Light the Mast and the call goes out |
| 9 | The Long Gallery | x +250 to +370 | The covered way to the Observatory, where the two lines meet: barricades and ward-light across it in turn, the heaviest of both |
| 10 | The Observatory | North, x +440 | The Great Ear's court. **The Two Commands**, the frames that relay both lines' orders, hold it. With the call out and the Commands down, the table is laid on the Ear's terrace |
| 11 | **The Table** | Under the Great Ear | The Reckoning. No combat: sit with them, keep them at it, read the room |
| 12 | The First Night Rooms | South-east | Optional: Petra's request: the three log-plates of the night the Ear first heard Divinity, held by the Picket (**Settle**), the Cordon (**Dissonance**) and the past (**Trace Reading**); they open the observers' rooms (Health Augmentation). A Harrow and a Siegeframe that can be avoided |

Critical path, about 40 to 50 minutes: Landing → Antenna Field → the Lodge (Aeon and Kairos) → across the Cut → the
Concourse → the two docks and the Mast in any order → the Long Gallery → the Two Commands → the table (the record,
Maren, the room, the answer) → Aeon and Kairos. With the side requests, the First Night Rooms, the caches and the sealed
vaults the level runs about an hour.

Progress tokens: `,threshold,` `,at_threshold,` (saves load here), `,aeon_t,`, `,th_cut,`, `,th_dock1,` `,th_dock2,`
`,th_mast,` `,th_called,`, `,th_commands,`, `,th_open,` (the table laid), `,th_rk1,` (the record), `,th_rk2,` (Maren),
`,th_echo1-3,` `,th_rk3,` (the room read), `,reckoning,`, `,threshold_done,`; side requests `,petra_t,` `,th_log1-3,`
`,th_logs,` `,ledger_t,` `,th_drum,`; guards, caches and seals `,th_*`.

**The table.** Ten chairs round a round table on the Ear's terrace: Physis's at the south, the Just's three on the west
(Marr, Maren, and one empty: the high command's), the Vigil's three on the east (Vaelun, Caedra, and one empty: the one
who leads the Vigil), Kairos and Aeon at the north, Cassian between them. It plays in four movements, each with an
ability she already has and none with a weapon:
1. *The record* (Sit With at her place: a spoken stage, each line as long as its recording or its reading, paused while
   she stands). Kairos reads what
   the Wise wrote down: Halcyon's morning, the shot at the Orrery, Meridian. Marr, Vaelun, Caedra and Maren answer it.
   Maren asks what her son died for, and nobody answers, and she gets up from the table.
2. *Maren* (Sit With by the parapet where she stands, 4 s). She comes back.
3. *The room* (Trace Reading at the table). The Threshold remembers 2187: the observer who heard it first, the director
   who said to keep listening, and the first of the Serene to come and listen with them. Everyone at the table sees
   them.
4. *The answer* (Sit With at her place again). What each of them can promise and what they cannot; the two empty
   chairs written into the record; both lines on the station stood down; Cassian's question.

**The Metroid rule.** The Cut is the map's barrier: authored, crossed only along the pylons (both ways), never changed.
Whoever falls in walks out up the ramp on its south side, which leads only back south. When the Reckoning ends the
observers run their gantry bridge out across it: a second way home, not a change to it. Two **sealed vaults** (Light
Step, Dissonance) are seen here, and both open already.

### People

| Person | Kind | Role |
| --- | --- | --- |
| Aeon | First One, eldest of the Serene | Host of the Reckoning with Kairos; closes the level |
| Kairos | Human historian, the Wise (MetaHuman) | Host; keeps and reads the record |
| Cassian | Robot | Came with Kairos; asks *Did it work?* |
| Petra Lune | Human archivist (MetaHuman) | Side request: the three log-plates of 2187 (Health Augmentation in the First Night Rooms) |
| Ledger | Robot scribe of the Wise | Side request: the Ear's first recording drum, left at the Mast's foot (Divinity, and the recording in the Logbook) |
| Commodore Hollis Marr | Human, the Just (MetaHuman) | Delegate; at the Earthward Dock once its beacon is lit, then at the table |
| Warden Maren Holt | Human, the Just (MetaHuman) | Delegate; leaves the table once, and comes back |
| Precentor Vaelun | First One, the Vigil | Delegate; at the Archeward Dock, then at the table |
| Star-warden Caedra | First One, the Vigil | Delegate; at the Archeward Dock, then at the table |

The book names Aeon, Kairos and Cassian; the roadmap keeps Cassian's *Did it work?* in this chapter. Everything else
said here, Cassian's few lines included, is new writing for the author to review: Cassian says little about himself
(his grief is the book's to give). The Vigil's leader stays unnamed and absent (decision 6 below): the empty chair, and
the orders that kept the Cordon on the station, set up the holdouts of Act 5.

### Enemies: the Picket (machines without will) and the Cordon (AL: tools); both are destroyed

The Picket, the Hedge's machines in the Just's service (the Grove's meshes, amber): Picket Wasp 5, Lancet 9, Burl 16,
Palisade 20, Thresher 26, Harrow 60 (the First Night Rooms; avoidable). The Cordon, the Conclave's AL in the Vigil's
service (red): Cordon Mite 5, Lancer 9, Bulwark 16, Hunter 20, Reaver 26, Siegeframe 60 (the First Night Rooms;
avoidable). **The Two Commands**, 90 each, fought together in the Observatory's court: the Picket's **Marshal** (a
command frame of the Keel's pattern) and the Cordon's **Precept** (an AL command of the Shepherd's). No animals live on
the Threshold. When the Reckoning ends Marr and Vaelun send the word, and every machine still standing on the station
powers down.

### Rewards

Fewer than in earlier levels, following the balance note under Augmentations (parry window and damage were already
high after Hesper): two Health (`,aug_hp13,`, the Commands' Core; `,aug_hp14,`, the First Night Rooms), no Katana,
Pistol, Defense or Agility. Ledger gives Divinity and the recording. The level's own reward is **fidelity stage 4**.
Station caches (cyan rays), sealed vaults (violet). The Threshold has its own page on the pause-menu map.

### Fidelity stage 4 and Ultra

| | |
| --- | --- |
| Reached | `,reckoning,` (the table sits); kept by saves, like every stage |
| View distance | 200% (stage 3 is 140%) |
| Graphics Quality | A fourth level, **Ultra**: the engine's Cinematic (4) for shadows, effects, post-processing and textures. Offered in the menu; never switched to by itself (picking the top level stores High for stages 0 to 3 as before, but Ultra only when chosen), since an 8 GB card may not hold it |
| Message | Once, when it unlocks: Ultra can now be chosen in Settings |

### Implementation

`Tools/threshold/README.md` is the build contract; the pipeline is Asteria's, cloned (`Tools/threshold_meshes`,
`Tools/build_physis_threshold.py`, `Content/Python/physis_threshold_*.py`, `Tools/blueprint_logic/threshold_logic.py`).
The level adds no gameplay Blueprint besides its director and current: it places the Grove's `BP_LinkNode` (the Cut's
pylons) and `BP_SettleBarrier` (the Picket's barricades), Halcyon's `BP_Trace` (the past stairs, the echoes), Kathodos's
`BP_Weave`, Hesper's `BP_Unison` (the Vigil's ward-light), the Conclave's lattices (`BP_AbilitySocket`) and Morrow's
`BP_Stilled` and `BP_SitWith` (the table). The level is `/Game/Levels/L_Threshold`, assets `/Game/Threshold`. A
Divinity current in the Center's sanctum, south-south-west of the Heartbloom, opens once the Averted has been sat with
(`,averted,`) and carries her to the Landing.

**Status (2026-11-20).** Built in one pass: the crater (150 small craters and six large, the Cut and its ramp, the
Mast's rock, the docks' level pads); the deep-space look (the sky dome `M_TH_Sky` with the galaxy, hard stars, the sun's
disc and the two named stars; a vacuum sun 34 degrees up in the south-east, raised from 22 when captures showed the
crater's rim shading most of the floor; a sky light barely there; fixed exposure, EV100 2.6, tuned from editor
captures); the Threshold's own meshes (28: the Lodge, modules, dishes, solar arrays, trusses, lamps, the pads,
gantries, the cable car's pylons, the gantry bridge, the Mast, the Great Ear and its mount, the Listening Hall, the
table, the gallery's walls, the Picket's barricades, the First Night Rooms, props, Cassian) and borrowed ones (the
opening's ships, the Hedge's machines, the Conclave's AL, Halcyon's past flights and echoes, Kathodos's stair, Hesper's
Unison worn as the ward-light `M_TH_Ward`); the whole placement (664 actors, 80 machines, 28 people rows, 9 traces, 4
wards, 62 station lights that come on at the end); 127 voiced lines (Kokoro); the map page; travel both ways (the
current on bearing 202.5 in the Center's sanctum, Need `,averted,`); saves (world 10); the cook lists (L_Threshold,
and L_Asteria, which both package scripts' map lists lacked); the music, *The Table Between* (Halcyon's Litany and
Hesper's chant, apart, in canon, then together at the table, ending on an open D) and three beds; fidelity stage 4 and
Ultra in the shared graphs. Tested in Play-in-Editor by script (`Saved/Threshold/run/pie_threshold.py`, at low quality
with virtual shadows off and a 500 MB texture pool): arrival (tokens, objective, the Threshold's music, the lines'
lights on and the station's off, the ships waiting 300 m up, the Ear at 14 degrees, the Lodge's five people); the
Cut's knots dark until the Picket's barricade over the power is settled, then across and back along the pylons; the
Earthward stair falling through unread and bearing her read, the beacon lit, the Just's ship down over 20 s, Marr and
Maren at the pad; the Vigil's stair rewoven and continuous to the deck (traced), the ward round the beacon refusing
the switch and breaking under a held note, the Vigil's ship, Vaelun and Caedra; the Mast's past stair, the lattice
opened by a Light Step, the lamp and `,th_called,`; the gallery's four lines (each barricade stops her until settled,
each ward until a note); the Two Commands and their guard, and the table laid with all seven at it; the record (11
lines at 6.5 s, paused while she stands, resumed), Maren at the wall, the three echoes read, the answer (12 lines) and
`,reckoning,`; every machine stood down, the lines' lights out and the station's on, the gantry bridge, the Ear turned
to 84 degrees over 30 s, the lines' hum faded; fidelity stage 4 (Quality cap Ultra, Quality left at High, view distance
2.0); Ultra chosen in Settings (sg 4) and put back to High within the same call; save and load on the Threshold (world
10, the exact spot, the ships down, the Ear up, no machines); the current to the Center and back. No Blueprint compile
errors.
Not done or not played by hand: any fight with the controls (the tests struck the machines down by script), the routes
walked with the controls (crossings were tested by teleports and swept moves), the First Night Rooms and Petra's and
Ledger's rewards, the music and beds by ear, Play-in-Editor at Epic quality (the 8 GB card held 6.3 to 7.7 GB with the
desktop's 2 GB), Ultra rendered for more than a frame. The delegates stand behind their chairs (no seated poses); the
ships and the Ear move without sounds of their own. The loading screen's title "The Threshold" is in
`PhysisLoadingScreenSubsystem.cpp` and needs the next build (Halcyon, Hesper, Morrow and Asteria still show none). The
rock scan stretches on the Cut's walls. Kairos and Aeon, and Marr and Caedra, keep the Kokoro voices they had in earlier
levels, so they share one base voice each (their kinds' chains differ). The story, Cassian, and every line are new
writing for the author to review.

**Fixes, 2026-11-21** (from the Asteria session's review). The record and the answer cut 15 of their 19 voiced lines
short: with one fixed 6.5 s step, each new page stopped the voice still playing. Each page now lasts its recording and
half a second, or its reading at three words a second and one more (BP_Stilled.Times, set by `stage_times()` in the
scenario), never less than 6.5 s: the record runs 111 s instead of 71.5 s, the answer 134 s instead of 78 s. The seven
lines that name Asteria, Caedra or Ysel are re-voiced with Asteria's own spellings (the hyphenated respellings had
stressed every part and read Asteria's last letter as "ay"). The Sealed Vault entry no longer says its lock cannot be
opened yet (both vaults open already), and its voice is redone. In the editor and tested in Play-in-Editor the same
day: every page of both stages started on its mark and every voice was heard to its end. Open: each page's text is
shown through PhysisSay, which hides it after 8 s, so on pages longer than that the text goes before the voice or the
reading time ends (shared BP_Stilled or HUD fix, raised with the Asteria session). A Logbook that already holds an
earlier level's Sealed Vault entry keeps its old text (PhysisAddLog skips known titles), as in Hesper.

## Level 11 — Earth: Ardent, the Burning Plain (2026-11-20)

Author decisions (2026-11-20): level 11 opens **Act 4, the Dismantling** (book ch. XI) on **Earth**, at a Just
installation that never stood down. Its shape is a **Great Installation**: a full dungeon of 45 to 60 minutes with a
boss that is fought. Physis gains **Still Point travel**: from the pause menu's map she can travel to any Still Point
she has reached, on any world ("the map opens fully"). Its look is **realistic, harsh noon**. Everything below that is
not one of those decisions is Proposed, the name included.

### Premise

**Ardent** is a basin in Earth's south: a dry lake bed of white salt (the White Pan), a company town, and at the north
end the **Kiln Works**, a solar furnace of the Just. A field of mirrors puts the noon sun on the top of a tower, the tower
sends it down as a beam into the **Forge**, and the Forge presses the ground's Divinity into the cells every machine of
the Just runs on. For fifty years three **Draws** have pulled that Divinity up out of the ground, and the lake went
with it: the first thing the Kiln used up.

The Kiln never stood down. Its last order was to keep making cells, and the only command that could countermand it,
the Just's high command, left its chair empty at the table. Its guard, **the Kiln Guard**, answers to that command's
cipher and nothing else. **Superintendent Calder** runs the Works. His father built it; he has held its master lever since the fleets went silent at Meridian, and he sleeps in his chair at the console. He talks to Physis only
through the Works' loudspeakers. He is not a villain: he is afraid that if the Kiln stops, every machine of the Just
on Earth runs down within a year, and that the ones who did not come to the table will come for them.

**Commodore Hollis Marr** came after the table to stand the Kiln down, as she stood down the Picket, and it would not
hear her. Physis crosses the Rent, closes the three Draws so the Works' gate fails, climbs the tower to stop the
Crown's four drives so the beam goes out, fights the **Crucible** in the dark Forge, and sits with Calder at the lever until he lets go. It is a dead man's lever that holds the Kiln's deep bores open under
the Draws she shut; the bores close one after another, like doors. The Kiln Guard stands down. Water wells up through the
salt, a hand deep from the old shore to the cliffs, and the sky comes out on it. The machines will run down: a year,
Calder says. "We had better use the year."

**Look (Author, 2026-11-20): realistic, harsh noon.** As realistic as Hesper, Morrow and Asteria (scanned surfaces,
physically based materials, real light): a high white sun 76 degrees up in the south-south-east, so every shadow is short
and hard; dust in the air (aerosol scattering about seven times Epic's clear-sky default) and a warm haze that pales the sky toward the horizon and
fades the red cliffs a kilometre off; the Pan's white salt, the town's sun-bleached plaster, the Works' steel and the
mirrors throwing the sky back. Four lights tell four things apart: the Kiln Guard's **amber**, the Draws' forced field
**rose-red**, the beam's **white**, and Trace Reading's pale **silver**. When the Kiln stops the beam is already out, the
aimed mirrors stow flat, the amber and the rose go dark, the brine drains, and the water's light is the level's one
change. Exposure is fixed (EV100 2.1). No post-process stylisation, no 3D text.

### Layout (x north, y east, metres; the basin is about 1.3 km by 1 km, ringed by red cliffs; the ground climbs north to the Kiln)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Pump House | South end, x −500 | She steps out of the current at the lake's old pumping station. Still Point; the current home stays here |
| 2 | The Salt Road | x −430 to −330 | The road down into the basin, the Kiln's lorries stopped where they stood. First Kiln Guard |
| 3 | Ardent | x −300 | The company town. **Marr** and **Tally** at the station; **Petra Lune** at the Wise's camp; Calder on the loudspeakers. The safe place |
| 4 | The Boathouse | South-west, by the old shore | Optional: Petra's request. Three echoes of the lake on the old shore (**Trace Reading**): the swimmers, the boat-builder, the race. They open the boathouse (Health Augmentation: the Regatta Bell) |
| 5 | **The Rent** | x −150, cliff to cliff | A fissure 22 m across and 14 m deep, torn across the basin as the ground sank under the Draws. The Salt Road's pieces lie on its bed and remember being a road: reweave its deck (**Reweave**), and it holds 30 s before the draw pulls it apart. The barrier she remembers. A ramp leads out of the bed up the south wall, south only |
| 6 | The Junction | x −80 | Still Point where the ways part |
| 7 | The White Pan | West, x −40 | The lake bed. **The Pan Draw** in the sinkhole at its deepest point: the pier's last span stands only in the past (**Trace Reading**), the Guard's barricade (**Settle**), and the valve |
| 8 | The Quarry | East, x +70 | **The Quarry Draw** in the pit, sealed in the forced field (**Dissonance**); its valve; the way out is the conveyor's stair, rewoven (**Reweave**) |
| 9 | The Rail Yard | North-east, x +160 | **The Yard Draw**: the cell shed behind the Guard's lattice (**Light Step**); its flow carried from the Draw's head to the water tower and down the old well (**Resonance Link**). Tally's waybill in the signal box |
| 10 | The Mirror Field | x +100 to +300 | The heliostats, aimed at the tower's Crown. Kiln Guard among the posts |
| 11 | The Works' gate | x +288 | Fails when all three Draws are closed |
| 12 | **The Forge** | The Kiln, x +330 | The beam comes down into the pit, and **the Crucible** stands in it: the beam mends it as fast as it is hurt |
| 13 | The tower | Over the Forge | The climb: the Guard's barricade (**Settle**), a burned flight standing in the past (**Trace Reading**), a lattice (**Light Step**), a knot on the fourth deck (**Resonance Link**), the forced field round the top (**Dissonance**). **The Crown's four drives**: only the sidearm stops them. The beam goes out. The lift comes back down |
| 14 | The control room | The Works' north wall | Open once the Crucible falls. **Calder** at the console: **Sit With** until he lets go |

Critical path, about 45 to 60 minutes: the Pump House → the Salt Road → Ardent (Marr) → across the Rent → the
Junction → the three Draws in any order → the gate → the Forge (the Crucible seen mending) → the tower and the Crown's
drives → the Crucible → the control room (Calder) → Marr at the gate. With Petra's and Tally's requests, five Works
caches and two sealed vaults it runs about 75 minutes.

Progress tokens: `,ardent,` `,at_ardent,` (saves load here), `,marr_a,`, `,ad_rent,`, `,ad_panbar,` `,ad_draw1,`,
`,ad_qfield,` `,ad_draw2,` `,ad_qstair,`, `,ad_shed,` `,ad_draw3,`, `,ad_gate,`, `,ad_forge,`, `,ad_tbar,` `,ad_tlat,`
`,ad_tfield,`, `,ad_crown,`, `,crucible,`, `,kiln,`, `,travel,`, `,ardent_done,`; side requests `,petra_a,`
`,ad_echo1-3,` `,ad_lake,` `,tally_a,` `,ad_signal,` `,ad_waybill,`; caches `,ad_cache1-5,`; seals `,ad_seal1-2,`.

**Calder at the console.** A spoken stage (Sit With, as at the Threshold's table): nine pages, his six lines voiced,
each page as long as its recording (BP_Stilled's Times), paused while she stands. The dead man's lever; his father
bringing him up at noon to watch the beam come down; holding it since Meridian; believing something a little; the lake, the pier and
the bell; "I am so tired." His hand opens, and the lever goes back on its spring.

**The Metroid rule.** The Rent is the map's barrier: authored, crossed only on the rewoven deck while it holds, never
changed until the end. Whoever falls in walks out up the ramp on its south wall, which leads only back south. When the
Kiln stops the draw lets go and the road across the Rent stays whole: a second way home, not a change to the barrier.
Two **sealed vaults** (Trace Reading, Reweave) are seen here, and both open already.

### Still Point travel

Held from `,kiln,` (`,travel,`), the level's gain and the "map opens fully" of Act 4. The pause menu's Map tab lists
every Still Point she has reached, on every world (ten rows at a time; up and down choose; the chosen one is ringed on
its own world's map, drawn over this one's), and confirming twice within 4 s travels there: on the same world she is
moved at once, elsewhere the game saves and opens that level at that Still Point. Refused inside an inner space (the
Morning, the Night Within) and while dead. A Still Point's old token names no level and the later levels share one
layout (84 Still Points gave 56 tokens), so every checkpoint now also records a world-qualified token; older saves count
a Still Point as reached when its old token names no other level's, or when it is a level's arrival and the level has
been visited.

### People

| Person | Kind | Role |
| --- | --- | --- |
| Commodore Hollis Marr | Human, the Just (MetaHuman) | Asks Physis to stop the Kiln; at the gate when it is over (Divinity and rest) |
| Superintendent Calder | Human, the Just (MetaHuman, new) | Runs the Kiln; on the Works' loudspeakers until the Crucible falls, then at the console |
| Petra Lune | Human archivist, the Wise (MetaHuman) | Side request: the lake for the record (the three echoes; the Regatta Bell in the boathouse) |
| Tally | Robot, a loader of the cell yard | Side request: the last waybill, so it knows where the noon train was going (Divinity) |

Calder's look (Proposed, `physis_earth_people.py`): about sixty-one, heavy and stooped, sun-darkened olive skin, heavy
lids, grey stubble, grey hair thinning and uncombed; the Works' grey, a long dust-grey wool coat with a gold watch
chain, an ivory shirt collar, charcoal trousers, black boots. He stands at the console beside his worn chair (no seated
pose). Everything said here is new writing for the author to review.

### Enemies: the Kiln Guard (machines without will), destroyed

The Grove's Hedge machines in the Just's service: Kiln Wasp 5, Lancet 9, Burl 16, Palisade 20, Thresher 26, and a
Harrow 60 on the old shore by the boathouse (avoidable). **The Crucible**, 140, in the Forge: it turns light blows, and while the beam stands it is mended as fast as
it is hurt; with the Crown's drives stopped it can be brought down. When the Kiln stops every machine of the Guard
still standing powers down. No animals live at Ardent.

### Rewards

Two Health (`,aug_hp15,`, the Regatta Bell in the boathouse; `,aug_hp16,`, the Crucible's Heart), following the balance
note under Augmentations; no Katana, Pistol, Defense or Agility. Tally gives Divinity (80), Petra Divinity (40), Marr
Divinity (60) and a full heal. Five Works caches (cyan rays), two sealed vaults (violet). Ardent has its own page on
the pause-menu map. The level's own reward is **Still Point travel**.

### Implementation

`Tools/ardent/README.md` is the build contract; the pipeline is the Threshold's, cloned (`Tools/ardent_meshes`,
`Tools/build_physis_ardent.py`, `Content/Python/physis_ardent_*.py`, `Tools/blueprint_logic/ardent_logic.py`,
`ardent_shared.py`, `ardent_travel.py`). The level adds no gameplay Blueprint besides its director and current: it places
the Grove's `BP_SettleBarrier` and `BP_LinkNode`, Halcyon's `BP_Trace`, Kathodos's `BP_Weave` (with Ardent's own
block-cut road deck and conveyor stair), Hesper's `BP_Unison` (worn as the forced field), the Conclave's lattices and
vaults (`BP_AbilitySocket`), Morrow's `BP_Stilled` (Calder's stage), `BP_Platform` (the lift), `BP_Hazard` (the beam's
pit) and `BP_Switch` (the valves). The level is `/Game/Levels/L_Ardent`, assets `/Game/Ardent`. A Divinity current in
the Center's sanctum, south-south-east of the Heartbloom (bearing 157.5), opens once the table has sat (`,reckoning,`)
and carries her to the Pump House.

**Status (2026-11-21).** Built in one pass: the basin (12 terrain tiles with the Rent, the sinkhole, the quarry pit and
the rim; the brine and the Pan's water); the noon look (a sun of 18 lux 76 degrees up, a dusty atmosphere with its sky
light tripled and aerial perspective six times as deep, a warm height haze, fixed exposure EV100 2.1, all tuned from
editor captures; at first the sky read navy under the fixed exposure); Ardent's own meshes (72 with the 12 terrain tiles: the town, the station,
the Draws, the shed and well, the pier and its span, the Works' walls and gate, the Forge, the tower, its decks, Crown,
drives and lift, the control room and console, the beam, the heliostats, Tally, the Crucible, the woven deck and stair)
and borrowed ones (the Hedge machines, the Grove's scans, the Conclave's lattice and vault, Halcyon's echoes, Hesper's
Unison); the salt's textures and the beam's and forced field's materials; the whole placement; 85 voiced lines (Kokoro);
the map page; the music, a Muse Sounds score (Halcyon's Litany in A over a grinding Phrygian ostinato for the Kiln, the
lake remembered in F major, the Litany against everything at once, a bell on A, and A major as the Kiln stops) and three
beds; travel both ways (the current on bearing 157.5 in the Center's sanctum, Need `,reckoning,`); saves (world 11);
the cook lists (L_Ardent); **Still Point travel** (the world-qualified tokens in `PhysisCheckpoint`, the 82-entry table
baked from every level's Still Points, `PhysisStillTravel`, the Map tab's list); Calder's MetaHuman (built through
Earth's people pipeline: identity, studio portraits, guides, his costume in Blender, the cloud rig, 2K textures,
assembly, import, post-pass, verified, worn on his two rows). Tested in Play-in-Editor by script
(`Saved/Ardent/run/pie_ardent.py`, at low settings): arrival; the Rent (the deck holds 30 s, `,ad_rent,`); the Pan (the
span falls through unread and bears her read, the barricade settled, the valve); the Quarry (the field refuses the valve
and breaks under a held note, the valve, the stair rewoven); the Yard (the lattice, the source to the relay to the well,
`,ad_draw3,`); the gate; the Forge (the Crucible mended from 80 to 140); the tower (barricade, trace, lattice, the knot
to the fourth deck, the field, the four drives, `,ad_crown,`, the beam hidden, the lift moving); the Crucible (`,crucible,`,
the control room's door); Calder (shown at the console in his own look, the stage's nine pages, `,kiln,`, `,travel,`,
the stand-down to no machines, the scar's lights out and the bloom's on, the water up 38 cm in 30 s, the road across the
Rent whole, the Kiln's sound gone and the water's in, Calder shown on the Forge floor, beside Marr at the gate since the review below); the Map tab (the list, another
world's map, the ring); travel on the same world (to the Junction) and to another (the Threshold's Landing, world 10,
the tokens right); save and load at Ardent (world 11); the current to the Center and back; the aimed knot and weave
found every frame. No Blueprint compile errors.
Not done or not played by hand: any fight with the controls (the tests struck machines down by script), the routes
walked with the controls (crossings were tested by teleports and swept moves), Petra's and Tally's requests and the
caches end to end, the Map tab's travel driven by the pad and keys rather than by script, the music and beds by ear,
Play-in-Editor at Epic quality on the 8 GB card. Calder has no seated pose and no turn of the head. The loading screen's
title "Ardent" is in `PhysisLoadingScreenSubsystem.cpp`, built into the editor on 2026-11-22 (a packaged game needs
the next package). The story, Calder, Tally, the lake and
every line are new writing for the author to review.

**Review (2026-11-22).** A read-only review of the whole level (seven areas, each finding checked by independent
refuters) confirmed 31 findings. All are fixed, and the level is placed again and play-tested; the fixes:
- **People.** Marr's and Petra's last rows shared keys with earlier levels (`MarrDone`, `PetraThanks`). BP_NPC's
  `,met_<Key>,` is global, so Marr never gave `,ardent_done,`. They are `MarrKiln` and `PetraLake` now, with their
  recordings renamed and roam radii of their own.
- **Quests.** The arrival quest now replaces the Center's objective. Marr's first row is retired once the Rent is
  crossed (no second Marr, no late 'Cross the Rent'). The director's quests are wrapped as the Still Points wrap them,
  and the gate's chime plays once.
- **The stand-down.** Every encounter is marked done before the machines go, so no fight announces itself won over the
  Kiln's message, and the machines' scan tags go with them.
- **Still Point travel.** A trip to another world records the destination world's token, not the one she leaves. A
  confirm counts only after the row has been armed.
- **The HUD.** The reserve-tank row holds 24 icons and closes up to fit the bar (Ardent makes 17 reserves, Aithra 19).
- **The quarry.** Slots are cut under both stairs, so the rewoven flight is the way out. The haul road's head stops 4 m
  under the rim instead of meeting it beside the rockfall.
- **The yard and the tower.** The shed's lattices close its ends. The waybill lies on the signal box's veranda, behind
  lattices on three sides (it was inside the solid box). The tower's barricade and lattice stand across the flights
  below the first and third decks, and the past flights and the knot need their tokens.
- **Smaller fixes.** The Rent's restless deck goes once the road is whole. The lift stands at the rails. The valve's
  scan sits on the caisson. The company store moved off the Station Lane.
- **Text.** Calder's lever holds the bores (the Draws were already shut), dates from Meridian, not eleven years. He
  stands beside Marr at the gate at the end and beside his chair at the console. Four spoken lines were re-voiced.
- **The tower's stairs (found by the re-test).** Halcyon's flight mesh, `SM_HN_Flight` (thin open treads, complex
  collision), cannot be climbed by walking: the capsule catches on the next tread. Each tower flight now carries a
  hidden ramp along its treads' nosings; the past flights' ramps follow their BP_Trace's Solid. The landings were open at
  their far ends (found by the Aithra session; walking on past one, she fell to her death). The deck landings now have
  a rail across the north end, and the mid landings (`SM_DN_LandingMid`) on both sides and the south end. Walked: she
  stays up at each.

The re-test (2026-11-22) used real walking: a per-frame callback feeds movement input (`walk()` in
`Saved/Ardent/run/pie_ardent.py`). The teleport tests had passed with the stairs buried and the locks open.
- **The tower** was climbed from its foot to the Crown's landing. Lane B stops at the barricade until Settle and at the
  lattice until Light Step, the past flights bear her only while read, and the top flight stops at the Crown's field.
- **The quarry** was walked from its floor up both stairs onto the rim. The slot's wall stops her before the reweave,
  and the haul road's head keeps her below the rim.
- **The yard.** The shed's end stops her until Light Step, and the waybill stays out of reach until its lattices open.
- **The other sections** of the teleport tests pass again on the placed level: the arrival quest, the Rent, the Draws,
  the Forge, the knot, the drives, the Crucible, Calder's 92 s stage, travel (here and to the Threshold), save and
  load, and the current both ways. The first arrival from the Center (forced) sets the arrival quest. At the
  stand-down the Kiln's message stays, the objective stays "Speak to Commodore Marr", and all 63 scan tags go.
- **Not part of this level:** the same mesh makes Halcyon's past stairs unclimbable. The Office Stair and Crane
  Flight 1 were walked in Play, read: she stalls at the foot. The Threshold's Earthward and Mast stairs use it too.

## Level 12 — Arche: Aithra, the City Under the Storm (2026-11-22)

Author decisions (2026-11-22): level 12 continues **Act 4, the Dismantling** (book ch. XI) on **Arche**, at a Vigil
installation that never stood down. Its shape is a **Great Installation**: a full dungeon of 45 to 60 minutes with a
boss that is fought. Physis gains **no new ability**: all eight are combined in new arrangements, and The Weight stays
for the holdouts of Act 5. Its look is **realistic, storm and rain**. Everything below that is not one of those
decisions is Proposed, the name included.

### Premise

**Aithra** is a First Ones' hill city in Arche's high country. Its name is their word for a clear sky. Eleven years
ago, when the first human ships came (the night Ysel died at Asteria), the one who leads the Vigil had a storm raised
over it, **the Mantle**, so that no ship could find the city from above. It was to stand for a season. The **Spire** in
the city's old citadel gathers it, three **Anchors** in the city's oldest places hold it to the ground, and a field of
five hundred **rods** pegs its edges. The order to lower it never came. It has rained on Aithra for four thousand and
fifteen days; children born there have never seen a star, or their own shadow at noon.

The Mantle's guard, **the Storm Ward**, is the Vigil's AL: tools, which answer only to the one who leads the Vigil,
whose chair stood empty at the table. **Vaelun** came after the Kiln stopped to take the Mantle down, as the Cordon
stood down for her, and it would not hear her. Its keeper is **Sarel, Sky-warden of the Vigil**, who trained with
Vaelun, speaks to Physis only through the Mantle's voice-stones, and will not come out. Everyone believes she will not
lower it.

Physis crosses the Spate, looses the three Anchors so the veil on the Eye's gate fails, climbs the Spire to stop the
Crown's four vanes so the Standing Bolt goes out, fights the **Thunderhead** in the Eye, and goes in to Sarel. Sarel
has not refused to lower the Mantle: she cannot. Its **keystone** was unwoven the night it rose, on the order of the
one who leads the Vigil, so that no keeper could ever be made to open the sky; Sarel has let Aithra hate her for eleven
years rather than know that its storm has no door. Physis reweaves the keystone. The rain stops, the cloud tears from
the Spire outward, and a low sun comes in under it. There is one ship up there. It is carrying grain.

**Look (Author, 2026-11-22): realistic, storm and rain.** As realistic as Hesper, Morrow, Asteria and Ardent (scanned
surfaces, physically based materials, real light), and wet: every surface dark and smooth with rain, water standing on
the roads and a hand deep on the Mirror Court, a torrent in the Spate. A low overcast moves with the wind and lights
the valley by itself; rain falls round Physis; a wet haze hides the crags; lightning lights the cloud from inside and
throws one hard shadow. Four lights tell four things apart: the Mantle's charge **violet**, the Storm Ward's **red**,
the Serene's lamps **ice blue** (lit at noon), and Trace Reading's pale **silver**. When the Mantle opens the rain and
the lightning stop, the violet and the red go dark, the cloud tears open from the zenith over forty seconds and a warm
low sun comes in from the west-south-west: the level's one change. No post-process stylisation, no 3D text.

### Layout (x north, y east, metres; the valley is about 1.3 km by 1 km, ringed by black crags; the ground climbs north to the Eye)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Lee | South end, x −500 | She steps out of the current in the one dry court. Still Point; the current home stays here |
| 2 | The Rain Road | x −430 to −330 | The road down into the valley. First Storm Ward |
| 3 | Lower Aithra | x −300 | The lower city. **Vaelun** and **Tirren** at the Hearth Hall; **Neris** at the sky-readers' porch; Sarel through the voice-stone. The storm bell and the bell house. The safe place |
| 4 | The Gnomon House | South-west, on the old steps | Optional: Neris's request. Three echoes of the clear sky (**Trace Reading**): the kites, the weather-singer, the night of first light. They open the Gnomon House (Health Augmentation: the Gnomon) |
| 5 | **The Spate** | x −150, crag to crag | A gorge 22 m across and 14 m deep, cut by eleven years of runoff, a torrent in its bed. The Rain Road's bridge is gone, and stands only in the past: read it (**Trace Reading**), and it bears her while she reads. The barrier she remembers. Steps lead out of the bed up the south wall, south only |
| 6 | The Parting | x −80 | Still Point where the ways part |
| 7 | The Mirror Court | West, x −40 | The old forum, a hand deep in rain. **The Cistern Anchor** on the island in the great cistern: the walk's last span unwoven (**Reweave**), the Storm Ward's lattice across the island's gap (**Light Step**), and the tine |
| 8 | The Theatre of Winds | East, x +70 | Four tiers down to the stage, by the grand stair or the players' ramp. **The Theatre Anchor** sealed in its own charge (**Dissonance**), a ward-wall over its tine (**Settle**), and the tine |
| 9 | The Chime Court | North-east, x +160 | **The Chime Anchor** under the Chime Hall: its ground line was cut, so its charge sleeps until she reads where the line ran (**Trace Reading**), then carries it from the hall to the Listening Column and down into the Earthing Basin (**Resonance Link**) |
| 10 | The Field of Rods | x +100 to +300 | The rods, each with a spark of the storm at its point. Storm Ward among them |
| 11 | The Eye's gate | x +288 | Its veil fails when all three Anchors have let go |
| 12 | **The Eye** | x +330 | The storm's still centre: no rain falls inside the ward ring. The Standing Bolt comes down the Spire into the hearth, and **the Thunderhead** stands in it: the Bolt mends it as fast as it is hurt |
| 13 | The Spire | Over the Eye | The climb: a lattice (**Light Step**), a fallen flight and a knot (**Resonance Link**), the Mantle's charge on a landing (**Dissonance**), two flights standing only in the past (**Trace Reading**), a ward-wall on the Crown's landing (**Settle**). **The Crown's four vanes**: only the sidearm stops them. The Bolt goes out. The lift-stone comes back down |
| 14 | The Keeper's Room | The ring's north wall | Open once the Thunderhead falls. **Sarel**, her lamp, and the unwoven keystone: once she has spoken, **Reweave** it |

Critical path, about 45 to 60 minutes: the Lee → the Rain Road → Lower Aithra (Vaelun) → across the Spate → the
Parting → the three Anchors in any order → the gate → the Eye (the Thunderhead seen mending) → the Spire and the
Crown's vanes → the Thunderhead → the Keeper's Room (Sarel, the keystone) → Vaelun at the gate. With Neris's and
Tirren's requests, five Ward caches and two sealed vaults it runs about 75 minutes.

Progress tokens: `,aithra,` `,at_aithra,` (saves load here), `,vaelun_a,`, `,ai_spate,`, `,ai_span,` `,ai_clat,`
`,ai_anchor1,`, `,ai_tfield,` `,ai_tbar,` `,ai_anchor2,`, `,ai_line,` `,ai_anchor3,`, `,ai_gate,`, `,ai_eye,`,
`,ai_slat,` `,ai_sfield,` `,ai_sbar,`, `,ai_crown,`, `,thunderhead,`, `,ai_sarel,`, `,mantle,`, `,aithra_done,`; side
requests `,neris_a,` `,ai_echo1-3,` `,ai_sky,` `,tirren_a,` `,ai_bell,` `,ai_chime,`; caches `,ai_cache1-5,`; seals
`,ai_seal1-2,`.

**How it differs from Ardent.** The two Great Installations of Act 4 share a shape (three holds in any order, a gate, a
tower, a boss the installation mends, a keeper) because they are the two halves of one act: the Just's and the Vigil's.
Every lock is arranged differently: the map's barrier is read, not rewoven; each Anchor asks for two abilities in
sequence; the Spire's five sections are in another order; and the end is an act, not a sitting. Calder would not let
go; Sarel cannot, and the game's last Reweave is the one that opens a sky.

**The Metroid rule.** The Spate is the map's barrier: authored, crossed only on the bridge while she reads it, never
changed. Whoever falls in wades out up the steps on its south wall, which lead only back south. Two **sealed vaults**
(Resonance Link, Dissonance) are seen here, and both open already.

### People

| Person | Kind | Role |
| --- | --- | --- |
| Vaelun | First One, the Vigil | Asks Physis to take the Mantle down; at the gate when it is over (Divinity and rest) |
| Sarel | First One, Sky-warden of the Vigil (new: `SM_KP_Sarel`) | Keeps the Mantle; through the voice-stones until the Thunderhead falls, then in the Keeper's Room, then outside |
| Neris | First One, a Serene sky-reader | Side request: the sky for the children (the three echoes; the Gnomon in the Gnomon House) |
| Tirren | First One, a Serene child of eleven, the bell-keeper | Side request: the fair-weather chime from the latticed bell house (Divinity); rings it at the end |

Sarel is Kathodos's First One in the Vigil's build (violet over night-blue enamel, an alloy collar, one sliver of her
crown missing) with a lamp held low: she has kept one light in the Keeper's Room that the storm did not choose.
Everything said here is new writing for the author to review. The one who leads the Vigil is still unnamed (the
author's to supply): the level adds one fact about her, that she unwove the door behind her own keeper.

### Enemies: the Storm Ward (AL: tools, so they are destroyed)

The Conclave's AL in the Vigil's service: Ward Mite 5, Lancer 9, Bulwark 16, Hunter 20, Reaver 26, and a Siegeframe 60
on the old steps by the Gnomon House (avoidable). **The Thunderhead**, 140, in the Eye: it turns light blows, and while
the Standing Bolt comes down it is mended as fast as it is hurt; with the Crown's vanes stopped it can be brought
down. When the Mantle opens every AL of the Ward still standing powers down. The storm drove Arche's animals out of
the valley.

### Rewards

Two Health (`,aug_hp17,`, the Gnomon in the Gnomon House; `,aug_hp18,`, the Thunderhead's Core), following the balance
note under Augmentations; no Katana, Pistol, Defense or Agility. Tirren gives Divinity (80), Neris Divinity (40),
Vaelun Divinity (60) and a full heal. Five Ward caches (cyan rays), two sealed vaults (violet). Aithra has its own page
on the pause-menu map and its Still Points are in Still Point travel's list. The level's own reward is the sky.

### Implementation

`Tools/aithra/README.md` is the build contract; the pipeline is Ardent's, cloned (`Tools/aithra_meshes`,
`Tools/build_physis_aithra.py`, `Content/Python/physis_aithra_*.py`, `Tools/blueprint_logic/aithra_logic.py`,
`aithra_shared.py`). The level adds no gameplay Blueprint besides its director and current: it places the Grove's
`BP_SettleBarrier` and `BP_LinkNode`, Halcyon's `BP_Trace`, Kathodos's `BP_Weave` (with Aithra's own block-cut span and
keystone), Hesper's `BP_Unison` (worn as the charge), the Conclave's lattices and vaults (`BP_AbilitySocket`),
`BP_Platform` (the lift-stone), `BP_Hazard` (the Bolt's hearth) and `BP_Switch` (the tines). The city is built of
Kathodos's meshes in wet twins of Arche's materials. The level is `/Game/Levels/L_Aithra`, assets `/Game/Aithra`. A
Divinity current in the Center's sanctum, west-south-west of the Heartbloom (bearing 247.5), opens once the Kiln has
stopped (`,kiln,`) and carries her to the Lee.

**The storm.** There is no atmosphere actor: the sky is a dome in `M_AI_Storm` (an overcast deck drawn from the view
direction, driven by the wind, lit from inside by lightning, torn open from the zenith by custom primitive data), and
the sky light captures it. The rain is five shells of falling streaks that the director keeps on Physis (`M_AI_Rain`),
hidden inside the Eye's ring. Lightning is a directional light the director shows for a tenth of a second every 7 to
19 s, with its thunder 0.6 to 2.8 s after. Every material's roughness is scaled down for the wet; puddles are instanced
discs of water on every levelled piece of ground.

**Vegetation (Author, 2026-11-22, during the build: "as much grass and trees as you can without obliterating
performance").** The Grove's scanned plants, laid out by `land.py`: about 3,000 trees in woods that thicken toward the
crags (pine, birch, beech, oak, lightning-struck snags, and a belt of pines up the crags' feet), 54,000 clumps of grass,
5,800 ferns, 2,700 bushes and saplings, besides Aithra's own heather, fern and tufts: 93,900 instances in all. Trees
stand 12 m off every path and clear of every set piece and sight line; grass and ferns draw only near her and throw no
shadow; none of the plants is in the ray-traced scene. Measured in editor Play with ray tracing, hardware Lumen and
Nanite on (16 GB card): 33 to 41 frames a second (the Lee 33, the Parting 36, thick woods 36, the gate 41), 8.2 GB of
video memory. By the same measure the Grove runs 21 and Morrow 31, so this is the density the level carries; a first
pass at two thirds of it ran 41 to 47.

**Status (2026-11-22).** Built in one pass: the valley (12 terrain tiles with the Spate, the Cistern, the theatre's tiers
and the crags; the court's standing water, the torrent, 240 puddles); the storm look (the sky dome and its material, the
overcast light, lightning, the rain's shells, two hazes, all tuned from Play captures); Aithra's own meshes (46: the
Spire, its galleries, Crown, vanes and lift-stone, the Bolt, the Eye's floor, the Keeper's Room, the keystone, the
Anchor and tine, the ward-wall, the walk, span and island, the rods, the Gnomon and its door, the Core, Sarel, the
Thunderhead, the flora, the sky and the rain) and borrowed ones (Kathodos's city in wet twins, the Conclave's AL,
Hesper's bell, Halcyon's flights, the Grove's plants and boulders); the flagstone texture and 21 materials; the whole
placement (553 actors, 59 enemies, 14 people's rows); 86 voiced lines (Kokoro); the map page; the music, a Muse Sounds
score in D minor that opens to D major (the Vigil's Watch over a storm ostinato, the keeper's lament, the sky
remembered in B flat), three beds and the thunder; travel both ways (the current on bearing 247.5 in the Center's
sanctum, Need `,kiln,`); saves (world 12); the cook lists; Still Point travel's table (90 Still Points, Aithra's eight
among them); Nanite on its 32 opaque meshes. Tested in Play-in-Editor by script (`Saved/Aithra/run/pie_aithra.py`):
arrival (tokens, quest, music, world 12); the storm (the flash shown, the rain on her, none inside the ring); the Spate
(she falls through the bridge unread and stands on it read, `,ai_spate,`); the Cistern (the span rewoven and bearing
her, the tine refused, the lattice stepped through, `,ai_anchor1,`); the Theatre (the stair's three levels stood on,
the tine refused, the charge broken by a held note, the ward-wall settled, `,ai_anchor2,`); the Chime Court (no knot
to aim at until the line is read, then source, column and basin, `,ai_anchor3,`); the gate; the Eye (the Thunderhead
mended from 80 to 140); the Spire (lattice, knot to the second gallery, charge, the past flights, the ward-wall, the
four vanes, the Bolt hidden, the lift-stone moving); the Thunderhead (`,thunderhead,`, the door, Sarel shown); the
keystone (it does not answer before `,ai_sarel,`, then gives `,mantle,`; no machines left, the storm's lights out, the
overcast light down to 0.35 and the sun up to 9 over 40 s, the rain hidden, the storm's sounds stopped and the clear
valley's playing); the knot and the weave found every frame; travel on the same level and to Ardent; the Map tab's
list; save and load (world 12); the current to the Center and back. No Blueprint compile errors.
Faults found by the tests and fixed: the Theatre's ward-wall and tine stood outside the charge, so Dissonance could be
skipped (the charge now encloses them); the Chime Anchor's source knot stood inside the hall and could not be aimed at
(it now stands where the line left the hall); Tirren's first and last rows could both show (the last now waits for
`,ai_rung,`, given once the Mantle is open and the chime delivered).
From the Ardent session's review of the director both levels share a shape with (2026-11-22): fixed here, the gate's
sound played twice, long messages wrapped across their own breaks, and the arrival quest lost when a current carried the
Center's objective over; and the stand-down now marks every encounter done before it removes the machines (an
unfinished fight used to announce itself won and replace the ending's quest: re-tested with the Crown's fight left
open), and removes the scan tags of the machines it removes (59 to 0).
**The Spire, walked (2026-11-22, after the Ardent session walked its tower).** The first tests teleported; walked with
movement input, Halcyon's open-tread flights cannot be climbed, and the lattice and ward-wall on the landings could be
walked round. Now every flight has a hidden ramp along its treads (a past flight's ramp is solid only while the flight
is); the lattice and the ward-wall stand across the second flight of their sections, 4 m below the gallery and the
Crown; the knot needs `,ai_slat,` and the past flights need `,ai_sfield,`; the landings have a rail across their open
end. Walked in Play floor to Crown (`pie_aithra.py climb`): each flight climbed, both locks stopping her until opened,
the past flights unreadable before the charge breaks and bearing her once read, the end rails holding. Afterwards the
mid-landings were also railed on their inner side (a 6 m drop; mesh re-imported, not walked again).
The HUD's reserve Health tanks: the Ardent session widened the row to 24 icons, so Aithra's tanks 17 and 18 are drawn
(not looked at from this session).
Not done or not played by hand: any fight with the controls (the tests struck machines down by script), the routes
walked with the controls (crossings were tested by teleports), Neris's and Tirren's requests and the caches end to end,
the conversations read through in play, the music and beds by ear, the opened sky's dome value read back (seen in
captures only). Sarel does not roam and has no walking rig; Aithra's row is in `smooth_logic.py`'s roaming table but
that part was not re-run. Faint facet seams show in the overcast near the zenith. The loading screen's title "Aithra"
is in `PhysisLoadingScreenSubsystem.cpp` and was built on 2026-11-22 (the same build brought in the Threshold's and
Ardent's titles); the loading screen itself was not watched during a level change. Whether trees of Earth's kinds belong on Arche is
the author's call (the Grove's are the only trees the project has). The story, Sarel, Neris, Tirren, the keystone and
every line are new writing for the author to review.

## Level 13 — Earth: Fallow, the City Given Back (2026-11-23)

Author decisions (2026-11-23): level 13 opens **Act 5, the Offer** (book ch. XII-XIII) with **the first holdout**; the
Offer itself was made at the Threshold, off-screen. It is on **Earth**, a **Great Installation** with a boss that is
fought. Physis gains **no new ability**: all eight are combined in new arrangements, and The Weight stays for the level
where the holdouts are finally met. Its look is **an overgrown ruin in bright spring**. Standing rules from the past
week apply: the level must feel full, every enemy has the five telegraphed moves, and each elite and boss asks for one
fixed ability of its own with its own Logbook entry. Everything below that is not one of those decisions is Proposed,
the name included.

### Premise

**Fallow** was the Just's capital on Earth. In the war's first spring its high command went down into **the Redoubt**
under the Assembly and had the city emptied in one night, **the Clearance**, so that it could never be a target: two
million people by lorry and tram, told it was for a season. The Just blew the canal's nine bridges behind them. Nobody
was let back, and eleven springs have grown over the city.

From the Redoubt the command still sends **the Cipher**, the standing order every machine of the Just that never
stood down has been listening for (the Picket's, the Kiln Guard's): one word, *Hold*. **The Mast** on Exchange Square
sends it out, three **Repeaters** carry it across the city, and the machines it holds here are **the Order**.

At the Threshold Physis offered both peoples eternity: a consciousness carried by Divinity does not end. Most said
yes. The book gives two small groups who said no; the one among the Just is "a faction that Cassian had failed to
bring across". They are the forty-one people in the Redoubt, under **Marshal Adaeze Roth** of Home Command. Her
daughter Ifeoma, a hydrographer, was on the *Tern*, one of the eleven unarmed research vessels the First Ones
destroyed in four minutes in 2301. Roth is not a villain and is not written as one: she cleared a city without losing
a life, she is fair and tired and certain, and she can say why. If she says yes, the war is over, and her daughter
was lost in a thing that is over; while she holds, it is still being answered.

**Cassian** went down to the Redoubt's door before Physis came, stood there two days, and was gently asked to leave.
He and **Maren Holt**, who served under Roth and grew up in Fallow, wait with the people who have come back, in the
old tram depot on Orchard Square. Physis crosses the Cut, silences the three Repeaters and stops the Mast's horns in
any order, fights **the Adjutant** in the Close, and goes into the Assembly. At the Redoubt's door she sits with
Roth, as she sat with Calder and with the grief at Morrow, and for the first time it is not enough: every loss is
real, every step of the reasoning can be followed, and the answer is still no (the book: "It did not change the
problem"). She does not force the door. She settles the Cipher instead, with the first thing she ever learned. Every
machine of the Just on Earth stands down where it is; the horns go quiet; blossom comes down over the whole city. The
door stays shut, and Roth says through the grille that it will be no tomorrow. Cassian does not ask whether it worked.

**Look (Author, 2026-11-23): an overgrown ruin, bright spring.** As realistic as the levels since Hesper (scanned
surfaces, physically based materials, real light), and the greenest level in the game: late morning after a night's
rain, a clear sun 56 degrees up in the south-south-east, fair-weather cloud, wet leaves and puddles on cracked
asphalt. Concrete frames with trees growing through them, ivy over every wall, roofs gone to scrub, flowering cherries
down the avenues, the park gone to meadow (poppy, cornflower, buttercup), a real wood wherever a block has fallen.
Four lights tell four things apart: the Order's **amber**, the Cipher's **signal red** (the Repeaters' lamps, the
Mast's, the seams in the ground), the camp's lanterns **warm white**, and Trace Reading's pale **silver**. When the
Cipher is settled the amber and the red go dark, the hum stops, the full chorus of birds comes in, the sun warms a
little and blossom falls round Physis everywhere: the level's one change. No post-process stylisation, no 3D text.

### Layout (x north, y east, metres; the basin is about 1.3 km by 1 km, ringed by wooded hills; the ground climbs north to the Close)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Verge | South end, x −500 | She steps out of the current on a slip road with a hedge grown through it. Still Point; the current home stays here |
| 2 | The Parkway | x −440 to −330 | Six lanes under cherry trees, the cars still on it. First of the Order |
| 3 | Orchard Square | x −300 | The returners' camp. **Cassian** and **Maren Holt** at the tram depot; **Tiller** in the orchard; the seed kiosk, latticed; Roth on the first horn. The safe place |
| 4 | The Old Quarter and the Clockhouse | South-west, south of the Cut | Optional: Maren's request. Three echoes of the city (**Trace Reading**): the market, the school tram, the night of the Clearance. They open the Clockhouse (Health Augmentation: the Founders' Clock). An Order Harrow walks the quarter |
| 5 | **The Cut** | x −150, hill to hill | The canal, a concrete channel 22 m across and 9 m deep, its bridges blown. The tramway's middle pier and its wire masts still stand: a knot over the pier, a knot over the north bank (**Resonance Link**). Steps lead out of the bed up the south wall, south only |
| 6 | The Crossing | x −80 | Still Point where the ways part |
| 7 | The Lido, in Founders' Park | West, x −30 | The drained open-air pool, the park round it gone to meadow. **The Lido Repeater** on the Rock in its middle: the footbridge stands only in the past (**Trace Reading**), the Order's barricade over the breaker (**Settle**), the breaker |
| 8 | The Bowl | East, x +60 | The concert bowl: four tiers down to a stage, by the grand stair or the stagehands' ramp. **The Bowl Repeater** under the band shell: the Order's lattice across the stage's wing (**Light Step**), then its feed carried from the stage to the lighting mast on the rim and down into the old tram feeder's earthing post (**Resonance Link**) |
| 9 | Central Station | North-east, x +190 | Six platforms in a cutting, an iron shed over them. **The Station Repeater** on the signal cabin: the signal bridge's fallen span (**Reweave**), the Repeater sealed in the Cipher's carrier (**Dissonance**), the breaker |
| 10 | **The Mast**, Exchange Square | West-north-west, x +150 | The Cipher's aerial. The climb: a barricade (**Settle**), two flights standing only in the past (**Trace Reading**), a lattice (**Light Step**), a fallen flight and a knot (**Resonance Link**), the carrier on a landing (**Dissonance**). **The Crown's four horns**: only the sidearm stops them. The lift comes back down |
| 11 | Capitol Avenue and the Close's gate | x +236 to +296 | Still Point. The gate's shutter lifts when the Mast's horns stop |
| 12 | **The Close** | x +340 | The Assembly's walled court, and **the Adjutant** in it: while any Repeater carries the Cipher it is mended as fast as it is hurt |
| 13 | The Assembly | The Close's north wall | Open once the Adjutant falls. The Redoubt's door: **Sit With** Marshal Roth, who does not open it. Then the Cipher Drum: **Settle** |

Critical path, about 45 to 60 minutes: the Verge → the Parkway → Orchard Square (Cassian) → across the Cut → the
Crossing → the three Repeaters and the Mast in any order → the gate → the Adjutant → the Redoubt's door (Roth) → the
Cipher Drum → Cassian at the gate. With Maren's and Tiller's requests, five Order caches and two sealed vaults it runs
about 75 minutes.

Progress tokens: `,fallow,` `,at_fallow,` (saves load here), `,cassian_f,`, `,fa_cut,`, `,fa_walk,` `,fa_lwall,`
`,fa_rep1,`, `,fa_blat,` `,fa_rep2,`, `,fa_span,` `,fa_sfield,` `,fa_rep3,`, `,fa_quiet,`, `,fa_mbar,` `,fa_mlat,`
`,fa_mfield,`, `,fa_horns,`, `,fa_seen,`, `,adjutant,`, `,fa_roth,`, `,cipher,`, `,fallow_done,`; side requests
`,maren_f,` `,fa_echo1-3,` `,fa_record,` `,fa_maren_after,` `,tiller_f,` `,fa_kiosk,` `,fa_seed,` `,fa_planted,`;
caches `,fa_cache1-5,`; seals `,fa_seal1-2,`.

**How it differs from Ardent and Aithra.** Act 4's two Great Installations shared a shape: three holds, a gate, a
tower, a boss the installation mends, a keeper who lets go. Fallow breaks it in four places. The tower is not behind
the gate: the Mast stands out in the city, one of **four** tasks in any order, and it is what opens the gate. The
three holds are not the gate's lock but the boss's: she can reach the Adjutant with a Repeater still carrying, and
learn there that it cannot be brought down yet. No lock is opened the way the same kind of lock was before (the map's
barrier is linked across, not rewoven or read; each Repeater's pair of abilities and the Mast's five sections are in
new orders). And the keeper does not let go. Calder would not and then did; Sarel could not and was helped; Roth will
not, and the level ends with that still true. What ends the installation is not the sitting but the smallest thing
Physis knows, used on a machine that was never guarded against being asked.

**The Metroid rule.** The Cut is the map's barrier: authored, crossed only on the tramway's knots, never changed.
Whoever falls in wades out up the steps on its south wall, which lead only back south. Two **sealed vaults**
(Resonance Link, Dissonance) are seen here, and both open already. The Redoubt's door is the first door in the game
that no ability opens; The Weight, in a later level, is what the game has been keeping for it.

### People

| Person | Kind | Role |
| --- | --- | --- |
| Cassian | Robot | Went to the Redoubt first and failed; asks Physis to cross the Cut; at the Close's gate when it is over (Divinity and rest). He does not ask whether it worked |
| Maren Holt | Human, the Just (MetaHuman) | Served under Roth, grew up in Fallow. Side request: the city for the record (the three echoes; the Founders' Clock in the Clockhouse) |
| Tiller | Robot, Parks and Gardens unit nine | Has kept the square's orchard alone for eleven years. Side request: the seed tin from the latticed kiosk (Divinity); plants the pear at the end |
| Marshal Adaeze Roth | Human, the Just's Home Command (new; a voice only) | On the Assembly's public-address horns until the Adjutant falls, then behind the Redoubt's door: the spoken stage, and a last word through the intercom |

Roth is never seen: she is a voice on the horns and behind a grille, so she needs no MetaHuman in this level. Cassian
says little about himself here too (his grief is the book's to give): only that he knows what it is to be made for a
war. The Vigil's remnant, the book's other holdout, is not in this level. Everything said here is new writing for
the author to review, Roth's loss (her daughter Ifeoma, the *Tern*) and the number in the Redoubt included.

### Enemies: the Order (machines without will), stood down at the end

The Grove's Hedge machines under the Cipher, in Home Command's grey-green: Order Wasp 5, Lancet 9, Burl 16, Palisade
20, Thresher 26, and a Harrow 60 in the Old Quarter (avoidable). **The Adjutant**, 140, in the Close: the high
command's frame, which has passed the Redoubt's orders up to the Mast for eleven years. It turns light blows, and
while any Repeater carries the Cipher it is mended as fast as it is hurt. Every enemy has the five telegraphed moves.
Fixed guards, each with its own Logbook entry: **Order Thresher: Resonance Link** (green ring), **Order Harrow:
Dissonance** (blue), **The Adjutant: Settle** (pale), none of them a pairing an earlier level used. When the Cipher is
settled every machine of the Order still standing sits down where it is. No animals are placed; the birds are heard.

### Rewards

Two Health (`,aug_hp19,`, the Founders' Clock in the Clockhouse; `,aug_hp20,`, the Adjutant's Seal), following the
balance note under Augmentations; no Katana, Pistol, Defense or Agility. Tiller gives Divinity (80), Maren Divinity
(40), Cassian Divinity (60) and a full heal. Five Order caches (cyan rays), two sealed vaults (violet). Fallow has its
own page on the pause-menu map and its Still Points are in Still Point travel's list. The level gives no ability and
no victory: its reward is a city people can walk back into.

### Implementation

`Tools/fallow/README.md` is the build contract; the pipeline is Aithra's, cloned (`Tools/fallow_meshes`,
`Tools/build_physis_fallow.py`, `Content/Python/physis_fallow_*.py`, `Tools/blueprint_logic/fallow_logic.py`,
`fallow_shared.py`). The level adds no gameplay Blueprint besides `BP_FallowDirector` and `BP_FallowCurrent`: it places
the Grove's `BP_SettleBarrier` (the Order's barricades, and the Cipher Drum) and `BP_LinkNode`, Halcyon's `BP_Trace`,
Kathodos's `BP_Weave` (with Fallow's block-cut signal span), Hesper's `BP_Unison` (worn as the Cipher's carrier),
the Conclave's lattices and vaults (`BP_AbilitySocket`), `BP_Platform` (the Mast's lift), `BP_Switch` (the breakers),
Morrow's `BP_Stilled` (Roth's stage) and `BP_Requirement`. The level is `/Game/Levels/L_Fallow`, assets
`/Game/Fallow`, tokens `,fa_*,`, rooms 1301-1399, world 13. A Divinity current in the Center's sanctum,
east-south-east of the Heartbloom (bearing 112.5), opens once the Mantle is open (`,mantle,`) and carries her to the
Verge.

**Fullness.** The level build scatters city blocks along every road, cars, trams, lamps and benches, a wood in every
empty lot, plants on roofs and ledges, cherries down the avenues and meadow flowers through the grass (the contract
asks for at least Aithra's 93,900 instances and aims for 110,000 to 130,000); a dressing pass (`Tools/dressing`,
folder `FallowDressing`) follows.

**Writing, voices and sound (2026-11-23).** `physis_fallow_lore.py`: 30 scans, 2 lock kinds, 7 enemies, 14 people's
rows (53 pages), an 11-line stage (7 of them Roth's), 3 echoes, 10 tutorial strips. Voices (Kokoro, `--fallow` in
`Tools/build_physis_voice.py`, `Saved/Fallow/run/voice.sh`): Divinity's 40 lines, the people's pages and Roth's stage
lines in her own voice (`af_heart`, the 'radio' kind: she is always heard through a horn or a grille). Sound
(`Tools/build_physis_fallow_audio.py`): `S_Music_Fallow`, a Muse Sounds score of 48 bars in G with the seventh flat (the
same notes as the Just's D Dorian), so Halcyon's Litany lies under a spring tune untouched; the cor anglais's line for
Roth ends on the second degree and the last bar is a suspended D, so nothing closes; beds `S_Amb_Fallow` (wind in new
leaves, a few birds), `S_Amb_Cipher` (the carrier's hum and the tannoy's two-tone call; `FallowHush`) and `S_Amb_Clear`
(the full chorus; `FallowClearSound`). None of it heard by ear yet; the files were checked by numbers only.

**Status (2026-11-24).** Built in one pass: the basin (12 terrain tiles with the Cut, the Lido, the Bowl's tiers, the
station's cutting and the wooded hills); 76 meshes of Fallow's own (four ruined blocks, the tram, the Mast and its
galleries, the Close, the Assembly and the Redoubt's door, the Repeaters, the signal bridge and cabin, the Adjutant,
street furniture, ivy and meadow flowers) and the block-cut `SM_AW_SignalSpan`; 17 materials and the paving texture; the
level's scatter (110,551 instances: 204 buildings, about 7,700 trees, 62,900 grass, 16,600 flowers) and the dressing pass
on top of it (53,615 more: yard props, undergrowth, ferns, flower cover; recipe `L_Fallow`), 164,000 in all, the densest
level so far; the placement (600 actors, 75 enemies, 14 people's rows, Roth's stage of 11 pages); 100 voiced lines; the
music (192 s) and three beds; the map page; travel both ways (the current on bearing 112.5, Need `,mantle,`), saves
(world 13), the cook lists, Still Point travel's table (13 worlds), the loading screen's title (built), the fixed guards
baked into `BP_TrainingDrone`, Nanite on its opaque meshes.
The flowering trees are the Grove's scanned birch and beech in a blossom material (`MI_FA_Blossom`): Fallow's own solid
blossom trees read as lumps and are not placed.
Tested in Play-in-Editor by script (`Saved/Fallow/run/pie_fallow.py`, every check passing at the end): arrival (tokens,
quest, music, world 13); the Cut (walked off the bank she drops into the bed and is not counted across; the pier's knot,
then the north bank's; `,fa_cut,`); the Lido (the footbridge bears her only while read, the breaker refused until the
barricade is settled, `,fa_rep1,`); the Bowl (the stair walked to the stage, no feed before the lattice, the feed carried
to the relay and the earthing post, `,fa_rep2,`); the Station (the span rewoven and bearing her, the breaker refused in
the carrier, a held note, `,fa_rep3,`, then `,fa_quiet,`); the Mast by teleport and walked on foot from the ground to
the Crown (both locks stopping her until opened, the past flights, the knot, the four horns, `,fa_horns,`, the lift);
the gate walked through; the Adjutant mended from 80 to 140 while a Repeater sounds and not after, turned by its Settle
guard, `,adjutant,`, the Seal; Roth's stage sat through to `,fa_roth,` with the Cipher's seal out of reach until then;
the Cipher settled (`,cipher,`: no machine or scan tag left, every encounter done, the lights out, the blossom on her,
the sun up to 18 lux, the hum faded and the chorus playing); the Map tab, travel on the level, to Ardent and back, save
and load, the current to the Center and back. No Blueprint compile errors.
Faults found by the tests and fixed: the north bank's knot could be reached from the south bank past the pier (the
knots' range is now 27 m); the Bowl's feed knot hung behind and above where she stands (now in front of her, toward the
Repeater); the feed's thread broke on the way to a relay on the rim, because the rim hid the stage (the relay now stands
on the second tier, 20 m up its mast); `,fa_cut,` was not given at the knot's landing (threshold moved 2.5 m south).
**Frame rate (editor Play, ray tracing, hardware Lumen and Nanite on): 23 to 29 a second** (the Verge 23, the square 26,
the Crossing 29, the park 23, Capitol Avenue 29), 8.6 GB of video memory. Aithra measured the same hour ran 34 to 37.
The GPU was 40 % busy, so the cost is on the CPU side; hiding the dressing, the grass, the trees, the enemies or Maren's
MetaHuman, and switching off the clouds, the volumetric haze, virtual shadows or ray tracing each moved it by 1 to 4
frames, and none closes the gap. Not yet found. The sun's shadow distance (160 m), the cloud's sampling and the haze's
range were cut; they made no clear difference.
Not done or not checked: any fight or route by hand; Maren's and Tiller's requests, the caches and the sealed vaults end
to end; the conversations and Roth's stage read and heard in play; the music and beds by ear; the petals, the clouds and
the red seams seen in play (the petals' numbers were read, not looked at; the last editor captures show no cloud); the
Adjutant's own guard ring and the two elites' guards seen in play; the loading screen watched; `smooth_logic.py npc`
for Maren's roaming rows; the Logbook's revoice tools (the guard sentences were written into the lore from the start).
The square's paving is still bare of growth where people stand and walk. Fallow's own meshes are procedural and plain
beside the scans (the blocks, the tram and the cars most of all). The dressing's street layer placed little (102 kerb
items, one wreck). Marshal Roth and her daughter, the Clearance, the Cipher, Tiller and every line are new writing for
the author to review.

## Level 14 — Arche: Eschatia, the Far Terraces (2026-11-25)

Author decisions (2026-11-25): level 14 is **Arche: the Vigil's holdout**, the book's second, mirroring Fallow. It is a
**Great Installation** with a boss that is fought. Physis gains **no new ability**; The Weight stays for level 15,
where both holdouts are met. The Vigil's leader is named **Serith** (decision 6 below, now settled). Its look is
**under a ringed sky at twilight**. It is to be **as dense as Fallow or denser**, accepting a frame rate in the 20s for
now. Standing rules apply: the level must feel full, every enemy has the five telegraphed moves, and each elite and
boss asks for one fixed ability of its own with its own Logbook entry. Everything below that is not one of those
decisions is Proposed, the name included.

### Premise

**Eschatia** ("the far edge") is the Vigil's oldest ground on Arche: a mountain cut into five terraces under Arche's
rings. The watchers kept their glass on its high terrace, trained on the outer arm; in 2301 they saw eleven human
research ships come into it. Humanity had called to the First Ones for fifty-two years and had not been answered. The
Vigil met in council on the mountain. The count was even. **Serith**, who led the Vigil, gave the word, and the eleven
were gone in four minutes. (The author's canon: the First Ones struck first, without warning. That Serith gave the
word, and that the vote was even, are new.)

At the Threshold Physis offered both peoples eternity. Most said yes. The book gives two small groups who said no. One
is under Fallow. The other is here: **nineteen of the Vigil**, under Serith, whose chair at the Threshold's table stood
empty. So that they cannot be carried, they raised **the Pale**: an engine that holds Divinity's current out of the
mountain. Three **Bounds** hold it out (on the Stack, in the Tarn, on the Hanging stone) and a **Keystone** on the
summit holds the Bounds. Under the Pale everything that grew on the terraces has gone to crystal: not dead, stopped.
Its hem crosses the lowest terrace, **the Sill**, where the Serene have gardened since before the Vigil had a name;
they said yes, and they are losing their garden a row at a time to people who said no.

Serith is not a villain and is not written as one. She is courteous, exact and unafraid, and she hides behind nothing:
where Roth was a voice on a horn and behind a grille, Serith meets Physis in person at the head of the First Rise and
on every terrace after it, and treats her as a guest. She will not open the mountain's unmade ways and will not stand
**the Watch** (the Vigil's AL) down: "If I cleared your road I would be saying yes in small pieces." Her reasons are
two, and each can be followed. Someone who gave that word has no right to be kept for ever: she would rather it ended
with her than learn that it does not end. And an eternity given by Physis is an eternity in Physis's keeping, so
someone must stand outside it, or nobody is left who could see her be wrong. She knows the number eleven and nothing
else about the ships. She never asked whether they were armed, and afterward did not think she had earned the answer.

**Aeon** brings Physis, and says little. **Vaelun**, who voted for the strike and said yes to the Offer, went up
before Physis, got as far as Serith's seat, and was walked back down by the arm. Physis parts the Pale's Edge, climbs
the four Rises of the Long Stair, and at the summit, **the Watch**, sits with Serith. The sitting is turned round:
Serith says at once what is under her refusal, and then asks three questions. What would she have to do, in all that
time, for it to be finished? If Physis were wrong one day, who would be standing where they could see? Who watches
her? Physis has no answer to any of them. Serith gives no leave and promises no hindrance. Physis fights **the
Warder**, the Pale's own AL, in the Keystone Court, turns the Keystone, and comes down the mountain drawing in the
three Bounds in any order. At **the Closing Stone**, which its maker left unwoven so that nobody would be tempted,
she weaves the Pale small: it holds the summit and nothing else. The terraces come back from crystal; the gardens are
the Serene's again; nineteen people keep their no inside a boundary she measured, without having been asked. Serith:
"You have left us room to say no in. Remember that it was you who measured it." Aeon does not tell her she was right.

It is one step past Fallow, on purpose. There she touched only a machine, and the door stayed shut. Here she alters
the holdouts' own engine against their wishes, and leaves their will alone. The Weight, in level 15, is the step after.

**Look (Author, 2026-11-25): under a ringed sky at twilight.** Realistic, and plainly not Earth. Arche's sun has just
set in the south-west; its rings stand across the southern sky from east to west, still sunlit, with the planet's
shadow cutting them; one moon hangs in the south-east; the zenith is deep violet with the first stars. The mountain
under the Pale is pale as frost: crystal orchards, crystal grass, spires along the cliff feet, stones the Vigil hung
in the air, all catching the after-glow and the rings' cold light. The Sill, outside the Pale, is alive: dark teal
leaves and small lit flowers. Four lights tell four things apart: the Pale's **bone white** (the Edge, the Bounds, the
Keystone, the seams in the ground), the Watch's **violet**, the Serene's lamps **ice blue**, Reweave's **pearl gold**
and Trace Reading's **silver**. When the Pale is drawn in, the great dome over the mountain is gone and a small one
stands round the summit; crystal takes colour from the Sill upward over forty seconds; the white and the violet go
dark; seed-lights rise round Physis; night insects are heard. The level's one change. No post-process stylisation, no
3D text.

### Layout (x north, y east, metres; the mountain is about 1.1 km from foot to summit and 0.8 km across; five terraces 16 m apart)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Landing | Terrace 0, x −500 | She steps out of the current among the Serene's gardens, outside the Pale. Still Point; the current home stays here |
| 2 | The Sill | Terrace 0, west | The Serene's hamlet. **Aeon** and **Vaelun**; **Ione** in her garden east of the road. The safe place |
| 3 | **Rise 1: the Pale's Edge** | x −380 | The Pale stands across the Long Stair's cutting (**Dissonance**). The map's barrier |
| 4 | The Orchard Terrace | Terrace 1 | **Serith**, in person, at the head of the Rise. Crystal orchards in rows. East, the Hanging Bound, seen and out of reach; west, the song bower, latticed (Ione's request); the first echo |
| 5 | Rise 2 | x −190 | The Shelf is broken: a Cleft. The bridge stands only in the past (**Trace Reading**) |
| 6 | The Tarn Terrace | Terrace 2 | Serith again. West, the Tarn in its sink, the Bound on its islet, the walk unwoven; east, the Tally House (Vaelun's request); the second echo |
| 7 | Rise 3 | x 0 | Another Cleft, never bridged: a knot over the cutting's mouth (**Resonance Link**) |
| 8 | The High Terrace | Terrace 3 | Serith again. East, the Stack standing off the Watch's cliff; the third echo; west, the Old Steps and a Siegeframe (avoidable) |
| 9 | Rise 4: the Watch's gate | x 190 | The Watch's ward-wall (**Settle**), then its lattice (**Light Step**) |
| 10 | **The Watch** | Terrace 4, the summit | The nineteen, in the first Vigil's houses. Serith's seat at the south edge: **Sit With**, turned round. The Closing Stone beside the head of the stair, unwoven |
| 11 | **The Keystone Court** | North of the Watch | Veiled until Serith has asked her questions. **The Warder**; then the Keystone's dial. The lifts beside every Rise begin to run |
| 12 | Bound 3: the Stack | Off the Watch's east rim | The bridge from the rim stands only in the past (**Trace Reading**); a lattice across the Stack's top (**Light Step**); the Bound's hold carried out to the hanging stone and back into the Ringstone on the rim (**Resonance Link**) |
| 13 | Bound 2: the Tarn | Terrace 2, west | The walk rewoven (**Reweave**); the ward-wall on the islet (**Settle**); the dial |
| 14 | Bound 1: the Hanging Bound | Terrace 1, east | Knots up by the stepping stone (**Resonance Link**); the Bound sealed in the Pale's own light (**Dissonance**); the dial |
| 15 | The Closing Stone | The Watch | **Reweave**: the Pale drawn small. Serith's last word, in person. Then down by the lifts to Aeon at the Landing |

Critical path, about 50 to 65 minutes: the Landing → the Sill (Aeon) → the Pale's Edge → Rises 2, 3 and 4, with Serith
on each terrace → the Watch (Serith's seat) → the Warder → the Keystone → the three Bounds in any order → the Closing
Stone → Aeon at the Landing. With Vaelun's and Ione's requests, five Watch caches and two sealed vaults it runs about
80 minutes.

Progress tokens: `,eschatia,` `,at_eschatia,` (saves load here), `,aeon_e,`, `,es_edge,`, `,es_t1,` `,es_walk,`
`,es_t2,` `,es_t3,` `,es_gbar,` `,es_glat,` `,es_t4,`, `,es_asked,`, `,warder,`, `,es_key,`, `,es_b3walk,` `,es_b3lat,`
`,es_bound3,`, `,es_cause,` `,es_b2wall,` `,es_bound2,`, `,es_b1field,` `,es_bound1,`, `,es_drawn,`, `,pale,`,
`,eschatia_done,`; side requests `,vaelun_e,` `,es_echo1-3,` `,es_record,` `,es_vaelun_after,` `,ione_e,` `,es_bower,`
`,es_bowl,` `,es_sung,`; caches `,es_cache1-5,`; seals `,es_seal1-2,`.

**How it differs from Fallow, Ardent and Aithra.** Fallow broke Act 4's shape in four places; Eschatia does not go
back to it and does not repeat Fallow either. The level is a spine, not a plain: one stair, climbed once and come down
once, and the tasks that could be done in any order (the Bounds) are all on the way down, seen and out of reach on
the way up. The keeper is not at the end: Serith is met first, in person, five times, and the sitting comes before
the boss, not after. The sitting is turned round: she asks, and Physis is the one with no answer. The boss guards
nothing the keeper could have opened; Serith made the Warder so that she could not call it off. Nothing mends the
boss. And where Fallow ended on the smallest ability used on a machine while the people's door stayed shut, Eschatia
ends on Reweave used on the holdouts' own engine, against their wishes: a larger thing, done with less right, and the
game does not say whether it should have been done.

**The Metroid rule.** The Pale's Edge is the map's barrier: authored, parted only by Dissonance. The three Bounds are
each seen from the Long Stair on the way up and cannot be touched until the Keystone is turned; the lifts stand in
their bays from the start and do not move until then. Two **sealed vaults** (Resonance Link, Dissonance) open already.
The summit, inside the small Pale, is the second place in the game (after the Redoubt's door) that Physis leaves
closed to Divinity; The Weight is what the game has been keeping for both.

### People

| Person | Kind | Role |
| --- | --- | --- |
| Aeon | First One, the Serene | Brings her; on the Sill, then at the Landing when it is over (Divinity and rest). He does not say whether she was right |
| Vaelun | First One, the Vigil (said yes) | Voted for the strike of 2301 and says so; went up first and was walked down. Side request: the night of 2301 for the record (three echoes; the Count in the Tally House) |
| Ione | First One, the Serene (new) | Gardener of the Sill. Side request: her bond Thale's song bowl from the latticed bower (Divinity); they sing the first row awake at the end |
| Serith | First One, who leads the Vigil (new figure; the author's name) | In person on terraces 1, 2 and 3; the spoken stage at her seat; "no leave, and no hindrance"; her last word after the Pale is drawn in |
| Othen, Mirel, Kessun | First Ones, three of the nineteen (new) | On the Watch: the watcher who said wait and lost the vote; one born the year of the strike, who has never before been asked anything she could refuse; the wright who set the Bounds and left the Closing Stone unwoven |

Serith needs her own figure (`SM_ZP_Serith`): no mask, no veil. Aeon's lines here are new writing; so are Vaelun's,
and that she voted for the strike is new. The Just's holdout is not in this level, but Physis carries a name out of it
that Serith does not have (Ifeoma Roth, the *Tern*), and does not give it: Serith has not asked. Everything said here
is new writing for the author to review.

### Enemies: the Watch (AL: tools, so they are destroyed), stood down at the end

The Conclave's AL in the Pale's bone white: Watch Mite 5, Lancer 9, Bulwark 16, Hunter 20, Reaver 26, and a Siegeframe
60 on the Old Steps (avoidable). **The Warder**, 140, in the Keystone Court: a ring of bone-white plates turning about
a dark lens, made so that not even Serith could call it off. It turns light blows. Nothing mends it. Every enemy has
the five telegraphed moves. Fixed guards, each with its own Logbook entry: **Watch Reaver: Resonance Link** (green
ring), **Watch Siegeframe: Dissonance** (blue), **The Warder: Trace Reading** (silver), none of them a pairing an
earlier level used. When the Pale is drawn in every AL of the Watch still standing goes dark where it is. No animals
are placed inside the Pale; after it, insects are heard.

### Rewards

Two Health (`,aug_hp21,`, the Count in the Tally House; `,aug_hp22,`, the Warder's Sigil), following the balance note
under Augmentations; no Katana, Pistol, Defense or Agility. Ione gives Divinity (80), Vaelun Divinity (40), Aeon
Divinity (60) and a full heal. Five Watch caches (cyan rays), two sealed vaults (violet). Eschatia has its own page on
the pause-menu map and its Still Points are in Still Point travel's list. The level gives no ability and no victory:
its reward is an orchard that moves in the wind, and a question she could not answer.

### Implementation

`Tools/eschatia/README.md` is the build contract; the pipeline is Fallow's, cloned (`Tools/eschatia_meshes`,
`Tools/build_physis_eschatia.py`, `Content/Python/physis_eschatia_*.py`, `Tools/blueprint_logic/eschatia_logic.py`,
`eschatia_shared.py`). The level adds no gameplay Blueprint besides `BP_EschatiaDirector` and `BP_EschatiaCurrent`: it
places `BP_Unison` (the Pale's Edge and the Hanging Bound's shell), `BP_Trace` (the two past bridges, the echoes),
`BP_LinkNode` (the knots, the Stack's hold), `BP_SettleBarrier` (the Watch's ward-walls), the Conclave's lattices and
vaults (`BP_AbilitySocket`), `BP_Weave` (the Tarn's walk and the Closing Stone, block-cut), `BP_Platform` (four lifts),
`BP_Switch` (the dials), `BP_Stilled` (Serith's stage) and `BP_Requirement`. The level is `/Game/Levels/L_Eschatia`,
assets `/Game/Eschatia`, tokens `,es_*,`, rooms 1401-1499, world 14. A Divinity current in the Center's sanctum,
west-north-west of the Heartbloom (bearing 292.5), opens once Fallow's Cipher is settled (`,cipher,`) and carries her
to the Landing.

**The look.** No atmosphere actor: the sky is a dome in `M_ES_Sky`, drawn from the view direction (the after-glow in
the south-west, stars, Arche's rings as a plane through the planet with the planet's own shadow lying across their
eastern end, one moon lit by the set sun), gathered by a real-time sky light. The key light is the rings' (pale, soft,
from the south); the after-glow is a low rose light without shadows. The Pale is a faint dome over the mountain
(`M_ES_Dome`) and, after the end, a small one over the Watch. Inside the Pale every tree, bush and blade of grass wears
the crystal copy of its own leaf material (the leaf master's Sick look in frost white), which `MPC_Grove` Heal takes
away over 40 seconds when the Pale is drawn in; the ground crystal (`M_ES_Shard`) draws down into the ground by world
position offset on the same value; the white seams in the ground drain; seed-lights rise round Physis.

**Status (2026-11-25).** Built in one pass: the mountain (12 terrain tiles: five terraces, four Rises with their
ramps, Shelves, Clefts and lift bays, the Tarn, the crags); 32 meshes of Eschatia's own (the bridge, the Closing Stone,
the hung stones, the islet, the Stack, the Bounds, dials and Keystone, the court's gate, veil and floor, the bower,
the Tally House, Serith, the Warder, spires, ground crystal, twilight flowers, floating stones) and two block-cut
twins; 20 materials and five masters; the scatter (191,047 instances of 101 kinds: 92,000 grass, 38,000 ground
crystal, 6,700 trees, 4,600 spires and crystal clusters, 1,400 stones in the air, 545 buildings and props), the
densest level so far; the placement (576 actors, 64 enemies, 17 people's rows, Serith's stage of 12 pages); 122 voiced
lines; the music and three beds; the map page; travel both ways, saves (world 14), the cook lists, Still Point
travel's table (14 worlds), the loading screen's title (built), the fixed guards baked into `BP_TrainingDrone`, Nanite
on its opaque meshes, the roaming table.
Tested in Play-in-Editor by script (`Saved/Eschatia/run/pie_eschatia.py`, every check passing at the end except the
two noted below): arrival (tokens, quest, music, world 14); Rise 1 (the Edge stops her in the cutting, a held note
breaks it, walked from the foot to the terrace, `,es_t1,` only there, Serith at its head); Rise 2 (off the Shelf she
drops into the Cleft; the bridge bears her only while read); Rise 3 (the knot and the knot back); Rise 4 (the
ward-wall, then the lattice, walked through); the Watch (no stage before `,es_t4,`, the veil blocking, the stage sat
through for 193 s to `,es_asked,`, the veil gone and walked through); the Warder (its Trace Reading guard turning a
blow until she reads, `,warder,`, the Sigil, the dial); the four lifts (still before `,es_key,`, each running terrace
to terrace, two ridden and stepped off on foot); the Stack (the past bridge, the lattice, the hold carried to the
relay stone and into the Ringstone); the Tarn (the walk rewoven and bearing her, the ward-wall, the dial, the way out
of the sink walked); the Hanging Bound (two hops up and not one, the shell, the dial, back down by the knots);
`,es_drawn,`; the Closing Stone (refused before, then `,pale,`: no machine or scan tag left, every encounter done, the
great dome gone and the small one shown, Heal at 1 after 33 s, the rings' light at 1.9 lux); the echoes, the Tally
House and the Count, the bower and the bowl, caches, vaults; every person's row by its tokens; the Map tab, travel on
the level, to Fallow and back, save and load, the current to the Center and back. No Blueprint compile errors.
Faults found by the tests and fixed: the hanging stone imported as an empty mesh (re-exported triangulated); the
lifts' cars were Aithra's cage, which cannot be left on the far side (now hung stones); the Stack's Bound stood in the
line from its hold to the relay stone, and an oak on the rim stood in the line from the Ringstone to it.
**Frame rate (editor Play, ray tracing, hardware Lumen and Nanite on): 21 to 26 a second** (the Landing 26, the
Orchard Terrace 22, the Tarn Terrace 23, the High Terrace 22, the Watch 21), 8.2 GB of video memory: Fallow's range,
as the author accepted for this density.
Not done or not checked: any fight or route by hand; the Watch Reaver's and Siegeframe's guards under a blow (their
guard values are right, 2 and 4, but the script's own blows did not prove them: the Siegeframe took a blow of 40 with
her note possibly still sounding from the vault before it); the conversations and Serith's stage read and heard in
play; the music and beds by ear; the ending watched (crystal to leaf, the ground crystal drawing down, the
seed-lights: their numbers were read, not looked at); the sky and the two domes judged only from a few captures; the
loading screen watched; the scanned undergrowth has no
crystal look, so ferns and herbs inside the Pale are only cooler in colour; the cliffs away from the ramps are bare
stretched rock behind their crystal; the Tally House and the court's gate are plain beside the crystal pieces; five
arches stand over the Long Stair unchecked for clearance on foot beyond the tested ramps. **Dressing and walls (2026-11-25, the author: "Yes, dress it").** Each ramp's cutting is faced with Arche's wall panels
(three a side, a low kerb on the terrace above; the whole Shelves too), and a dressing pass (recipe `L_Eschatia`,
folder `EschatiaDressing`) added 6,185 pieces: yards of urns and benches at the houses, courts round basins,
colonnades, urns, benches and lanterns along the Long Stair and the walks, crystal thick along every cliff's foot and
in groves through the Pale, rocks toward the crags. It adds no grass or plants (they would not take the level's
twilight and crystal looks) and no rubble. About 197,000 instances in all. With it in place the climb, the Watch, the lifts and the three Bounds were walked again by script (no check failing), and editor Play measured 19 to 25 frames a second (the Landing 19, the Orchard Terrace 25, the High Terrace 25, the Watch 21). The name Eschatia, the Pale,
Serith's reasons and that she gave the word in 2301, Ione, the nineteen and every line are new writing for the author
to review.

## Level 15 — the Outer Arm: Mneme, the Moon of the Eleven (2026-11-26)

Author decisions (2026-11-26): level 15 is the last, and holds **the whole ending**: the holdouts' last attempt, The
Weight, a playable epilogue (the memorial, the Cosmoforms, creation as the last playable moment) and the credits. It is
set at **the first engagement's site**: the outer spiral arm, the wrecks of the eleven research ships, a small ice moon
under the galaxy. The Weight is performed on **Roth and Serith, one at a time**, in person: for each a hold of about a
minute while that person's memories pass and she lowers only the fear (letting go lets it rise back), then the other
fifty-eight in one shorter hold; nothing is awarded, the music stops, and refusing is not an option. The climax is
**their engine, and its machine**: all eight abilities, the Order and the Watch side by side, and a last boss that is a
machine. No person is fought. Standing rules apply: the level must feel full, every enemy has the five telegraphed
moves, and each elite and boss asks for one fixed ability of its own with its own Logbook entry. Everything below that
is not one of those decisions is Proposed, the name included.

### Premise

**Mneme** ("memory") is a small moon of ice in the outer arm, with no air, and no name until a survey crew gave it
one four minutes before they died. In 2301 eleven unarmed human research ships were destroyed over it (the author's
canon: the First Ones struck first, without warning; level 14: Serith gave the word). Their wrecks lie across its
plain: the *Curlew*, *Plover*, *Kittiwake*, *Skua*, *Fulmar*, *Gannet*, *Shearwater*, *Godwit*, *Albatross*, *Petrel*
and the *Tern*, on which Roth's daughter Ifeoma was a hydrographer. Two hundred and twelve people.

After Fallow and Eschatia each holdout kept its no inside a boundary Physis had measured. Neither stayed in it.
Serith walked out of her summit ("a no that stands where you allow it is not a no; it is a room in your house") and
went, alone and unguarded, to the Redoubt's door, and said what nobody had ever said to Adaeze Roth: *I gave the
word.* Roth, who would not open to Cassian, opened to her, and gave her the one thing Serith had never thought she had
earned: a name. Serith learned the other two hundred and eleven in four nights. Then Roth's forty-one and Serith's
nineteen came here together, to the one place in the universe that belongs to both of them, and raised **the Stay** in
the wreck of the *Tern*: the Cipher's drum clasped in a lens of the Pale. The Pale held Divinity out of one mountain.
The Stay would hold its current still everywhere, for everyone: nobody carried, nothing kept, everyone who said yes
stopped where they stand, as the orchard was (not dead, stopped; Divinity does not think they would start again).
Roth's reason is the one she gave at her door, grown: if everyone goes on for ever at peace, the war becomes a short
thing that happened once, and her daughter is made small; while the Stay holds, it is still being answered. Serith's
is her third question, grown: nobody watches the one who keeps everyone, so there must be no keeping. Their machines,
**the Compact** (the Just's Order and the Vigil's Watch), have each been set to guard what the other people built: the
first thing the two peoples ever made together without Physis.

**Cassian**, **Aeon** and **Kairos** wait in the lee of the *Plover*, south of **the Rift**, with **Maren Holt** and
**Vaelun**, each of whom served under one of the two. Physis crosses the Rift on two half bridges, one built by each
people, that meet on a pier; stills the Stay's two **Roots** in either order (**the Hold**, on the *Petrel*'s deck;
**the Ward**, on the frozen **Mirror**); enters the *Tern* by **the Breach**; and climbs **the Keel**: six locks, one
for each ability that opens things, in the order she learned them. On **the Engine Deck** she fights **the Surety**,
which the two peoples built together and pledged to each other so that neither could call it off alone. In **the
Heart**, the *Tern*'s survey deck, Roth and Serith are standing either side of the Stay, unarmed. She sits with them
both. Every loss is real and every reason can be followed (the book: "found every loss genuine and found every reason
for refusal comprehensible"), and "it did not change the problem".

Then **The Weight**. Nobody teaches it to her. Roth first or Serith first, to their faces: their memories pass in
their own voices, unchanged (the bath filled to the brim, the berth list, the desk; the chart on the grass, the word,
the two hundred and twelve names), and she removes nothing that is true and nothing that happened, only the weight of the
fear. Each says "Yes." Then the other fifty-eight, through the Stay. The Stay stops turning. There is no sound of
success and no reward. Roth afterward can say the whole of her daughter's story "without the room going white" and
does not know which of those two women was her; Serith remembers that her third question mattered more than anything
on the mountain, and finds she can no longer ask it properly. The game does not say whether what answers Physis
afterward is peace or the absence of the person who could have objected. Cassian asks nothing. Aeon does not tell her.
Kairos, who watched from the gate, will write it as it was and will not write whether it was right. Serith's question,
*who watches you?*, is never answered, here or later.

**The epilogue** follows in the same level (book ch. XIV-XVI). Years pass. Mneme has air, and grass, and wind in it;
the wrecks are where they fell, with moss on their lee sides. Beside the road Cassian, still in his original form, has
cut a stone for each ship and drawn it from the ridge on a sledge: ten are up. Physis helps him set the eleventh, the
*Tern*'s, by hand. Kairos is a Lightform and tells her where every healed place is now; Aeon is a warmth, standing
nowhere in particular; Roth comes on the day each year, and Serith comes with her. Something is waiting in the middle
of the ring. It carries her to **the Edge** of the universe, where she sits before the five **Cosmoforms** (she asks
them the third question; one grows a little brighter; it is not an answer), and they show her the way on. In **the
Between** she makes a small universe with her hands, and then four more, while the book's last pages are read: leaving
the universe she was made of is the hardest decision she ever makes (the roadmap's reading of "second hardest"), said
once, plainly. The credits. Afterward the save loads at the memorial and the Still Points still carry her anywhere.

**Look (Author, 2026-11-26): the first engagement's site, a wreck field and a small ice moon under the galaxy's
arm.** Realistic deep space. A small far sun low in the south-south-east, hard and cold, with long blue shadows; no
air, so a black sky to the horizon; the galaxy's disc, seen from its outer arm, standing across the northern sky over
the *Tern*, its core low in the north-west. Blue-white ice, frost flowers for ground cover, fields of ice blades,
seracs on the ridges and along the Rift, and eleven scorched off-white hulls with their debris. Lights tell things
apart: the Stay's **rose** (the Roots, the veils, the seams in the ice), the Order's **amber** and the Watch's
**violet** side by side for the first time, the witnesses' shelters **warm white**, Reweave's **pearl gold** and
Trace Reading's **silver**. The level changes three times, each by one thing: when the Stay stops, the rose, the amber
and the violet go dark and nothing replaces them; when the years pass, the sky is a deep day blue with the galaxy
faint in it, the frost is grass and flowers, there is haze and wind; at the Edge the moon is gone and there is only a
dark floor, five figures of light, and beyond them less and less. No post-process stylisation, no 3D text.

### Layout (x north, y east, metres; the plain is about 1.3 km by 1 km, ringed by ice ridges; it climbs 14 m to the north, and the Headland stands 18 m over that)

| # | Space | Where | What happens |
| --- | --- | --- | --- |
| 1 | The Fall | South end, x −520 | She steps out of the current onto the ice. Still Point; the current home stays here |
| 2 | The Lee | x −440, west of the road | The witnesses' shelters in the lee of the *Plover*. **Cassian**, **Aeon**, **Kairos**, **Maren Holt**, **Vaelun**. The safe place: nothing of the Compact crosses the Rift |
| 3 | The Curlew and her locker | South-east | The first echo. The flag locker, latticed (Cassian's request: the *Tern*'s nameplate) |
| 4 | **The Rift** | x −314 to −284, ridge to ridge | A crevasse 30 m across and 14 m deep, a pier of ice in its middle. The survey's gantry to the pier stands only in the past (**Trace Reading**); the Vigil's span beyond it lies unwoven (**Reweave**). A ramp along the south wall leads out, south only. The map's barrier |
| 5 | The Wreck Field | x −250 | Still Point where the ways part. North of it the Compact's two camps either side of the road, a trodden path between them |
| 6 | The Field | x −60, beside the road | Bare ice in a ring of small wreckage. Nothing is here yet |
| 7 | **The Hold**, the *Petrel* | East, y +250 to +326 | The Cipher's drum on the *Petrel*'s deck, 8 m up. From the ice bank: the gangway stands only in the past (**Trace Reading**), the Watch's lattice across the deck (**Light Step**), the Order's barricade over the breaker (**Settle**), the dial. A Compact Siegeframe walks the ice east of it (avoidable) |
| 8 | **The Ward**, the Mirror | West, y −290 | A frozen sink, the lens on its islet. The walk from the east rim rewoven (**Reweave**), the lens sealed in the Stay's own light (**Dissonance**), the Ward's hold carried to the hung stone and into the Ringstone on the rim (**Resonance Link**). A Compact Harrow walks the ice north of it (avoidable) |
| 9 | The Fulmar, the Godwit, the Albatross's strongroom | The field | The second and third echoes; the strongroom opens when all three are read (Health: the Roll) |
| 10 | **The Breach** | x +196 | The *Tern*'s stern across the plain, an opening through it, veiled until both Roots are still. Still Point |
| 11 | **The Keel** | x +200 to +380 | The *Tern*'s spine under her ribs, climbing in four level stages: 1 a barricade (**Settle**), 2 a lattice (**Light Step**), 3 a Cleft and a knot (**Resonance Link**), 4 a Cleft and a gantry that stands only in the past (**Trace Reading**), 5 the Stay's light across the way (**Dissonance**), 6 a Cleft and an unwoven span (**Reweave**). The order she learned them |
| 12 | **The Engine Deck** | The Headland, x +422 | Still Point. **The Surety** |
| 13 | **The Heart** | x +456 to +476 | Veiled until the Surety falls. Roth and Serith at the Stay's foot: **Sit With** them both. Then **The Weight**: Roth, Serith, then the others at the Stay |
| 14 | The memorial (years later) | The Field | Cassian's eleven stones; the last set by hand; Kairos, Roth, Serith, Maren, Vaelun; Aeon, a warmth. A current in the ring's middle |
| 15 | **The Edge** | 2 km over the plain; the moon is hidden | A dark floor 110 m in radius. The five Cosmoforms. The last spoken stage |
| 16 | **The Between** | North from the Edge | A way on into the dark: five places where she makes a small universe. The closing narration, the credits |

Critical path, about 55 to 70 minutes to the Weight, and 15 more for the epilogue: the Fall → the Lee (Cassian) → the
Rift → the two Roots in either order → the Breach → the Keel → the Surety → the Heart (the sitting) → The Weight →
Kairos on the Engine Deck → the memorial (Cassian, the stone) → the Edge → the Between → the credits. With Kairos's and
Cassian's requests, five Compact caches and two sealed vaults it runs about 100 minutes.

Progress tokens: `,mneme,` `,at_mneme,` (saves load here), `,cassian_m,`, `,mn_rift1,` `,mn_rift2,` `,mn_over,`,
`,mn_h_walk,` `,mn_h_lat,` `,mn_h_wall,` `,mn_root1,`, `,mn_w_walk,` `,mn_w_field,` `,mn_root2,`, `,mn_roots,`,
`,mn_k1,` `,mn_k2,` `,mn_k4,` `,mn_k5,` `,mn_k6,` `,mn_deck,`, `,surety,`, `,mn_sat,`, `,theweight,` (the ability,
given and taken away again), `,mn_roth,` `,mn_serith,` `,mn_all,`, `,stay,`, `,mneme_done,`, `,after,`,
`,mn_cassian_m,` `,mn_stone,`, `,mn_edge,` `,mn_shown,`, `,mn_made1,`..`,mn_made5,`, `,physis_done,`; side requests
`,kairos_m,` `,mn_echo1-3,` `,mn_record,` `,mn_ask_plate,` `,mn_locker,` `,mn_plate,`; `,mn_siege,` `,mn_harrow,`;
caches `,mn_cache1-5,`; seals `,mn_seal1-2,`; `,mn_warmth,`.

**How it differs from Fallow and Eschatia, and from everything before.** There are two things to still and not
three, and they belong one to each people. The map's barrier takes two abilities, half each. Every guard is posted
over the other people's work. The climb is not a new arrangement of the abilities but the old one: the order she
learned them, which is the length of the game seen at once. The boss guards nobody's will: it was built so that
neither maker could withdraw it, and it asks for the gentlest thing she knows (it is opened by sitting beside it). The
keepers are two, met together and only at the end, and they do not refuse to see her, hide from her or ask her
questions: they tell her what they are doing and wait. The sitting fails as it failed at the door and on the summit,
and this time something follows it. The level then does what no level has done: it takes its reward away. The Weight
is learned from no one, is used three times, and is removed; the music stops and does not come back until years have
passed; the stand-down has no sound. And the level does not end there: it goes on to a place with no enemy, no lock
and no ability, where the only verb left is the hand.

**The Metroid rule.** The Rift is the map's barrier: authored, crossed only by reading one half and weaving the
other; whoever falls in walks out south. The Breach's veil and the Heart's are the two doors: the first opens to
work, the second to a fight. Two **sealed vaults** (Resonance Link, Dissonance) open already. The game has kept two
places closed to every ability since level 13, the Redoubt's door and the summit inside the small Pale; both are empty
now, and what was behind them is standing in the Heart. The Weight is what the game was keeping for them. It opens
nothing on the map.

### People

| Person | Kind | Role |
| --- | --- | --- |
| Cassian | Robot | At the Lee: says where this is, and that he is the last one who should say how it ends. Side request: the *Tern*'s nameplate from the Curlew's locker (Divinity). After: asks nothing. Years later: building the memorial by hand; has not accepted the offer and does not say why; the last stone is set with him |
| Aeon | First One, the Serene | At the Lee: will not name what she will have to do, and will not say afterward whether it was right. Years later: a warmth (no figure) |
| Kairos | Human historian, the Wise; later a Lightform | Side request: the fleet's last four minutes for the record (three echoes; the Roll in the Albatross's strongroom). Witnesses the Weight from the gate; "as it was", and not whether it was right. Years later: tells where each healed place is now |
| Maren Holt | Human, the Just (MetaHuman) | Served under Roth nine years; came because someone who saluted her should be on the same moon |
| Vaelun | First One, the Vigil (said yes) | Voted for the strike; did not know there was a hail |
| Marshal Adaeze Roth | Human, the Just's Home Command (seen for the first time: a MetaHuman, or the figure `SM_XP_Roth`) | In the Heart: the sitting, The Weight, "Yes."; afterward; years later at the memorial, where she cut the ninth name herself |
| Serith | First One, who led the Vigil | In the Heart: the sitting, The Weight, "Yes."; afterward ("I can no longer ask it properly"); years later, with Roth |

Kairos is "he" in the game's earlier levels and "she" in the book; no line in this level uses a pronoun for Kairos.
That Serith went to Roth's door and that Roth gave her the name are new; so are the ships' names, the Roll's number,
the hail, and every line. The book gives no words for The Weight beyond its narration; the memories that pass are new
writing built from levels 13 and 14.

### Enemies: the Compact (the Just's machines and the Vigil's AL together), stood down at the end

The Order's frames in Home Command's grey-green and the Watch's in bone white, in mixed packs: Compact Wasp 5, Lancet
9, Burl 16, Palisade 20, Thresher 26, Harrow 60 (avoidable); Compact Mite 5, Lancer 9, Bulwark 16, Hunter 20, Reaver
26, Siegeframe 60 (avoidable). **The Surety**, 180, on the Engine Deck: the Adjutant's frame carrying the Warder's
ring, half grey-green steel and half bone white. It turns light blows. Nobody is inside it. Every enemy has the five
telegraphed moves. Fixed guards, each with its own Logbook entry: **Compact Thresher: Trace Reading** (silver ring),
**Compact Harrow: Resonance Link** (green), **Compact Reaver: Dissonance** (blue), **Compact Siegeframe: Settle**
(pale), **The Surety: Sit With** (rose), none of them a pairing an earlier level used for that frame. When the Stay
stops every machine of the Compact still standing goes dark where it is. Nothing lives on Mneme before; years later
there are birds and insects, heard.

### Rewards

Two Health (`,aug_hp23,`, the Roll in the Albatross's strongroom; `,aug_hp24,`, the Surety's Bond); no Katana, Pistol,
Defense or Agility. Cassian gives Divinity (80), Kairos Divinity (40), and after the Weight Divinity (60) and a full
heal. Five Compact caches (cyan rays), two sealed vaults (violet). Mneme has its own page on the pause-menu map and its
Still Points are in Still Point travel's list. **The Weight** is the ninth ability and the only one that is taken
back: it has no use in traversal, combat or puzzles, gives nothing, and is never offered again. The game's last reward
is none: a small universe, and not knowing what will grow in it.

### Implementation

`Tools/mneme/README.md` is the build contract; the pipeline is Eschatia's, cloned (`Tools/mneme_meshes`,
`Tools/build_physis_mneme.py`, `Content/Python/physis_mneme_*.py`, `Tools/blueprint_logic/mneme_logic.py`,
`mneme_shared.py`). The level adds three Blueprints: `BP_MnemeDirector`, `BP_MnemeCurrent` and `BP_Weight` (BP_Stilled's
shape with the hold turned round: while she holds The Weight within reach the act's pages are said at their times, and
letting go lets the count fall back and unsays them; one thin bar on the HUD shows the fear's weight). Everything else
is another level's Blueprint used as it is: `BP_Trace` (the two gantries, the gangway, the echoes), `BP_Weave` (the
Vigil's spans and the Mirror's walk, Eschatia's block-cut bridge), `BP_Unison` (the Stay's light), `BP_LinkNode` (the
Keel's knot, the Ward's hold), `BP_SettleBarrier`, the Conclave's lattices and vaults (`BP_AbilitySocket`),
`BP_Stilled` (the Heart, the Edge), `BP_Switch` (the dials, the last stone, the five makings), `BP_Requirement`. The
level is `/Game/Levels/L_Mneme`, assets `/Game/Mneme`, tokens `,mn_*,`, rooms 1501-1599, world 15. A Divinity current
in the Center's sanctum, south of the Heartbloom (bearing 180), opens once the Pale is drawn in (`,pale,`) and carries
her to the Fall.

**The look.** No atmosphere actor before the end: the sky is a dome drawn from the view direction (the galaxy's disc
with its dust lanes and core, stars to the horizon, the small sun), with a second dome for the years after (a deep day
blue, the galaxy faint) and a third for the Edge (stars thinning to nothing). The scatter is in three sets on
separate actors: what is always there (the wrecks, their debris, ice rock, seracs), what is there before (frost
flowers, ice blades, the two camps, the shelters, the Stay) and what is there after (grass, flowers, young birch,
moss, the memorial). The whole moon is hidden while she is at the Edge, which hangs 2 km over the plain.

**Sound.** `S_Music_Mneme` (40 bars at 50, D minor: the main theme in the minor on one clarinet; Halcyon's litany and
Hesper's chant heard together for the first time, and fitting; the theme up the Keel; then phrases begun and left,
so that the director's fade at the sitting ends it in the middle of nothing) plays until she has sat with them and is
then faded out for good. From there to the years there is no music at all: `S_Bed_MnemeIce` (the moon's
near-silence, heard through the ice), and while she holds The Weight `S_WeightHold` (two low notes a semitone apart,
beating; nothing plays when an act completes). `S_Bed_MnemeStay` is the Stay's hum and stops with it.
`S_Music_MnemeAfter` (40 bars at 66, D major: the main theme come home; the litany and the chant under it in the
major, one people in each hand; a close for Cassian that stops on the fifth) and `S_Bed_MnemeAfter` (wind in grass,
birds, insects) begin with the memorial; `S_Bed_MnemeEdge` (a wordless tone) is the Edge's. Narration in the Heart,
The Weight, the years, the Edge and the closing is voiced in Divinity's own voice; Roth is heard as a person in a
room for the first time.

**Status (2026-11-29).** Built on 2026-11-26 (63 meshes, about 319,000 scatter instances in the before and after sets, a
dressing pass of 24,223 more, the game's meshes Nanite, 200 voiced lines, two scores), its play-test cut off by a usage
limit and finished in the final sweep. `Saved/Mneme/run/pie_mneme.py` passes in full by script: 353 of 354 checks in one
run, and the one left (a Link guard the test could not open by calling the function) passes since the test presses the
key, with the four fixed guards (Settle, Resonance Link, Trace Reading, Dissonance) each opening and a blow then
marking. The ending was watched by script at its own pace: all ten closing lines one after another, all ten credit
pages, `,physis_done,`, the save at the memorial, the main menu. Mended in the sweep: a game loaded after the years
played the level's first theme over the after-music. Not done: Roth's MetaHuman (she still wears the stand-in
`SM_XP_Roth`); the fights, The Weight's two holds and the epilogue played by hand; the music by ear; the look faults
listed above (faceted ice rock, frost-white roads in the epilogue, the Engine Deck's floor). The review of its text
is in `Saved/Sweep/text/mneme_notes.md`: messages no script shows, the Edge without a quest, the AL's choice told
nowhere.

## Core play loop

1. Explore, fight, and hit a door you cannot open. It goes on the map.
2. Read the environment and speak with the people around it.
3. Enter an installation and learn an ability or new application.
4. Beat the dungeon and its boss using it, then see the world react.
5. Check the map, remember the door, and take the shortcut home.
6. Find the secrets the new ability exposes on the way.

**Camera (decided, Proposed):** third person with lock-on, over-the-shoulder for scan
and aiming. It shows Physis's transformation, suits sword play, and uses the existing
character. The first-person template gets replaced.

Target platforms, input devices, and minimum hardware remain to be chosen.

## Animation blending and roaming people (2026-11-21)

**Physis.** She has one animation Blueprint, `Physis_ABP_Unarmed`, in every level; nothing swaps the Blueprint or the
animation mode any more, because each swap moved the whole pose in one frame.
- Drawing or stowing the sidearm blends the idle and the walk and run to the pistol clips over 0.3 s (`Armed`). The
  walk and run of both sets share a sync group, so the feet keep their phase. `Physis_ABP_Pistol` is no longer used.
- Sit With blends into the held pose over 0.6 s and out over 0.55 s (`Sitting`).
- Swimming blends in and out over 0.35 s (`Swimming`, `SwimBlend`, set by `BP_SwimDirector`).
- `BP_Physis.PhysisFeelTick` hands `GunEquipped` and `Sitting` to the animation Blueprint every frame.
- Her 51 montages use an eased blend curve and blend times by kind (attacks 0.18 s in and 0.35 s out, dodge and block
  0.16 s in, hit reactions 0.10 s in, the pistol's shots 0.06 s in). All had the stock linear 0.25 s.
- A lock-on turns her toward the target instead of snapping her to it.
- Measured with `Saved/Smooth/rec_start.py` (a scripted run recording seven bones each frame): the largest one-frame
  change of a bone's speed fell from about 6,000 cm/s to under 400 on the weapon switch, and from 11,000 to 14,000
  cm/s to about 50 on sitting and standing. The poses themselves are unchanged.
- Scripts: `Tools/blueprint_logic/smooth_abp.py`, `Tools/blueprint_logic/smooth_logic.py physis swim`,
  `Tools/smooth/montage_blends.py`.

**People who walk.** A `BP_NPC` with `Roam` above 0 strolls near where it was placed: it picks a spot within that
radius, turns, walks there at a stroll, waits 3 to 9 seconds and picks another. It stops and turns to Physis when she
comes within talking range, and stands still through a conversation.
- Each step is checked: ground under the next step, no step higher than 24 cm, no more than 140 cm above or below
  where the person was placed, and nothing in the way at chest height. A blocked walk ends and another spot is tried.
- People more than 90 m from Physis stand still.
- A person's variants (before and after a quest) share one position: the variant that appears takes the place of the
  one that was showing.
- MetaHuman people take `ABP_NPC_Walk` (their idle and Physis's forward walk at half rate, blended over 0.45 s).
  The two Lightforms have no legs and drift at 55 cm/s.
- Who roams is the `ROAMERS` table in `Tools/blueprint_logic/smooth_logic.py` (written to `BP_NPC`'s `RoamPlan`, keyed
  by level and Key, so rebuilding a level keeps it). A placed person's own `Roam` wins when above 0.
- Roaming people: Orsolya, Kairos, Petra, Tamsin, Marek, Ama, Iriel and the Wisp (Conclave); Voss (Grove); Kairos,
  Petra and Marr (Halcyon); Corin and Maren (Morrow); Kairos, Petra, Marr and Maren before the table (Threshold); Marr,
  Petra and Calder after the Kiln (Ardent).
- Staying: people at a post (Sefa at her stall, Teodor at the gate, Rhea in hiding, Dov at the water, Old Wen, the
  Listener, Edda by her fire, Calder at the console, everyone at the quiet table), the intercoms and stones, Patience
  (seated), Burr (holding his slab), and Quill and Wick (their docks are part of their meshes).

**Sculpted figures that walk (same day).** The robots, Cassian, Tally and the First Ones were single posed meshes. Each
now has a skinned twin in `/Game/Figures` (`SK_<name>`, `A_<name>_Walk`, `A_<name>_Idle`, `ABP_<name>`), made from the
same builder as its static mesh, so the look is the same. A roaming `BP_NPC` whose Shape shows one of them wears the
twin on its Body instead (its Shape is hidden and keeps the collision) and takes the Shape's materials, so a level's
regraded looks carry over. A figure that stays keeps its static mesh.
- A figure is separate shells (plates, joints, garments). A hard shell rides one bone whole, so no plate bends; cloth
  is blended (Thessaly's apron follows both thighs, a First One's skirt is two halves that swing in turn like steps
  under a robe, a mantle hangs from the shoulders).
- The bipeds (the Robot, the Mechanoid, Thessaly, Cassian) walk by two-bone leg IK from a foot path, with the pelvis
  lowered just enough for the standing foot to reach the ground. Tally rolls on his tracks with his body rocking. The
  First Ones (Aeon, the three keepers, the Vigil, Caedra) glide at 48 to 62 cm/s.
- While a figure speeds up or slows down, its animation plays at the same fraction of full rate, so the feet keep
  pace with the ground. Measured on Ledger in steady walk: a planted foot moves about 4 cm/s against the ground.
- Roaming figures: Halden and Ilex (Conclave); Thessaly (Grove); Aeon, the keepers and Maruth (Arche); Ledger
  (Halcyon); Aeon, Liss, Tavor, Anwe and Vaelun (Hesper); Pilgrim (Morrow); Aeon, Ithril, Wend and Caedra (Asteria);
  Aeon, Cassian, Ledger, and Vaelun and Caedra at the docks (Threshold). Tally has a skinned twin too but stays: he
  is parked inside the station's platform in Ardent, where every step is blocked (move him clear and add him to
  `ROAMERS` to let him roll).
- Pipeline: `Tools/smooth/figure_rigs.py` (skeleton, weights and cycles per figure; run it with a name for a picture of
  the bone assignment), `Tools/build_physis_figure_rigs.py` (Blender, one figure per run, to
  `Art/Meshes/Figures/Rigged`), `physis_figure_rigs.import_all()` in the editor, `Tools/smooth/figure_abps.py`, then
  `Tools/blueprint_logic/smooth_logic.py npc`. A new figure is one entry in `FIGURES` in each of the first and last.

## Spoken NPC conversations

The player approaches an NPC, speaks English through a microphone, and hears a spoken
reply. Start with push-to-talk and clear listening, thinking, and speaking indicators,
with interruption support. Natural turn detection can follow.

The pipeline needs audio capture, speech understanding, an NPC dialogue model, voice
output, and synchronized animation. Evaluate providers with the same sample scenes.
Keep service credentials out of the shipped client, and measure response time and
cost per conversation minute.

Each NPC has an authored identity, voice, faction, knowledge limits, current goals,
and a small persistent memory. Supply only facts available at that moment. The game
validates any proposed quest or world action before applying it. Spoken claims cannot
grant powers, invent objectives, or rewrite canon.

Critical exchanges use dependable authored beats inside flexible conversation.
Different phrasings work; progress never needs a hidden sentence. NPCs may refuse or
disagree in character. Preserve Cassian's grief, Aeon's perspective, and Kairos's
historical role.

Voice supplies depth, not pacing: action sequences never wait on an AI reply. In a
spoken boss stage, the fight is already won and the conversation has authored beats
that cannot fail. Every voiced step needs a non-microphone path defined in
preproduction. On service failure, use spoken recovery lines, preserve state, and keep
physical routes usable. Decide on offline dialogue after measuring the prototype.

MetaHumans suit human figures such as Kairos and Physis. Robots, Mechanoids, Mechas,
Lightforms, and the First Ones need their own designs, including Cassian. Test
assembly, expression, lip sync, and runtime performance separately.

### What is built (2026-11-25)

Author decisions: the AI runs **on the player's own machine** (no service, no keys, no running cost), and the first
version is **microphone in, spoken answer out**. The authored conversation is unchanged and is the path without a
microphone.

In any conversation the player **holds T (Y on a pad)** and speaks. On release the words are recognised, the person
answers in one to three sentences, and the answer is spoken in that person's own Kokoro voice, sentence by sentence,
about two seconds after the question on the development machine. Speaking again cuts the person off. The talk panel
shows "Listening", what was heard, and the answer; E / A returns to the topics. A person remembers the last six
exchanges while the game runs (not saved). Patience, who does not speak, has no voice path.

- **Parts.** Speech recognition: NVIDIA Parakeet 110M. Language model: Gemma 4 E4B (4-bit, 5 GB; Qwen 3.5 4B was
  compared and invented more). Voice: Kokoro v1.0, the model the authored lines were made with, so voices match. The
  recogniser and Kokoro run inside the game through sherpa-onnx; the language model runs in `llama-server`, a child
  process on 127.0.0.1. Engines and models are loose files under `Content/Dialogue` (5.3 GB), staged with the game.
- **What a person knows.** `Tools/dialogue/build_people.py` writes `Content/Dialogue/people.json` from every level's
  `PEOPLE` table: for each BP_NPC Key, a prompt holding the shared world facts, the place (the level's first Premise
  paragraph above), this stage's authored lines and the same person's earlier stages in that level, and the rules of
  answering (`RULES`). A later stage's lines are never included, so nobody knows what they have not yet said. The
  model returns speech and nothing else: it cannot give items, set objectives or change state. **Run the script again
  after any change to a level's people.**
- **Pronunciation.** Kokoro runs without espeak at play time: words come from its lexicons, and
  `Tools/dialogue/build_lexicon.py` (Kokoro venv) adds the game's own names, said as the voice scripts respell them.
- **Voice kinds.** Robot, Mechanoid, Mecha, Lightform, First One, speaking stone and radio are approximated at play
  time with plain filters (`Kinds` in `PhysisDialogueSubsystem.cpp`), not the authored lines' ffmpeg chains and rooms.
- **Code.** `Source/Physis/.../PhysisDialogueSubsystem` (the subsystem and `UPhysisDialogueLibrary` for Blueprints),
  `Tools/blueprint_logic/dialogue_logic.py` (BP_NPC `TalkStart`/`TalkEnd`/`RoamBegin`, the HUD's `TalkVoicePoll`,
  `DrawTalkVoice`, `DrawTalkVoiceHint`, `DrawTalk`). Settings: `[/Script/Physis.PhysisDialogueSubsystem]` in
  `DefaultGame.ini` (off switch, model file, graphics-card layers, answer length).
- **Tests.** `Tools/dialogue/try_model.py MODEL.gguf all` (a model against real prompts, no editor);
  `Saved/Dialogue/say.sh KEY "question"` and `hear.sh KEY file.wav` in a Play session; console `physis.Dialogue`.
- **Needs.** About 5.5 GB of graphics memory beside the game's own; on the processor alone the model is too slow to
  talk with. With the files missing, or `bEnabled=False`, only the authored conversation shows.
- **Not done.** A person speaking into a real microphone (the path was tested with recorded questions); the packaged
  Linux build; the Windows build (its engines are in `Content/Dialogue/bin/Win64` since 2026-11-25, never run:
  check there that Unreal's own ONNX runtime does not get in sherpa-onnx's way); a settings-menu switch; saving a person's memory;
  music ducking under the generated voice; lip movement.

## Living terrain and adaptive puzzles

Keep each world's terrain identity and major landmarks authored. Build a limited
vocabulary of changes: roots form a bridge, water changes course, crystals rotate, a
current shifts, a structure stabilizes. Player actions alter persistent regional
state: ecological health, Divinity disturbance, local trust, resolved events, unlocked
abilities. Reactions have a legible cause; avoid a single hidden morality score.

**The Metroid rule:** the map's skeleton is sacred. Ability gates, shortcuts, door
positions, Still Points, and room connections are authored and never change, because
players navigate by memory. Adaptive changes apply only inside a room or module, and
to optional routes. A player's remembered door is always where they remember it.

The adaptive director selects a configuration from authored modules. Begin with
explicit rules, then test whether a model choosing among valid options adds variety.
Model-generated geometry or executable logic is out of scope.

Every proposed change must pass game-owned checks:

- The objective is reachable with currently available abilities.
- Entrances, exits, checkpoints, and necessary clues remain accessible.
- New geometry does not trap, intersect, or displace the player unsafely.
- The current puzzle does not change while it is being solved.
- Completed objectives and permanent unlocks remain respected.
- The same saved world state restores the same accepted configuration.

If a proposal fails, use a known valid configuration. Apply major changes at clear
moments with visible or audible feedback. Save the configuration ID rather than asking
a model to recreate it on load.

Example: restoring water flow in an Earth grove opens a root bridge on return, and a
water-routing puzzle uses a different valid arrangement. Restoring a power conduit
first gives another arrangement of the same ability. Both keep the same exit and
objective.

## Campaign outline

| Act | Book chapters | Play |
| --- | --- | --- |
| Opening | V–VII | Birth, Meridian Station, the settling |
| 1. Learning herself | VI, VIII | Center hub, learn Settle, reach the Conclave, meet Kairos |
| 2. The two peoples | IX | Earth and First Ones' Planet open in either order; first Great Installations; Vigil, Serene, Aeon |
| 3. The Reckoning | X | Physis gathers both sides; a major story set piece at the Threshold, with no combat. Cassian's “Did it work?” |
| 4. The Dismantling | XI | Remaining installations, hardened facilities, Inner Installations; the map opens fully |
| 5. The Offer | XII–XIII | Eternity offered; holdouts refuse; The Weight |
| Finale and epilogue | XIV–XVI | Integration seen across all healed places, Cassian's memorial, Cosmoforms, creation as the last playable moment |

The book offers no final villain, and the game should not invent one to fight at the
Center. Proposed climax: the holdouts' last desperate attempt, a Vigil and Just remnant
acting together, as the final action sequence, followed by The Weight. The Vigil needs
a named leader for this; the book gives none, so the author should supply one.

Target length (Proposed): 10–14 hours, or 18–20 with everything found. Cutting order if
needed: fewer minor nodes first, then one Great Installation per world.

## Development milestones

These are completion gates, not calendar promises. Confirm team capacity, budget,
assets, platforms, and hardware before assigning dates. Build one complete region
before multiplying content.

| Milestone | Deliverable | Completion gate |
| --- | --- | --- |
| 0. Foundation | Stable rendering, source-control habits, packaged blank build, decisions below | Editor stable without workarounds or a known accepted alternative; full-quality rendering can be evaluated |
| 1. Action core | Third-person Physis, camera, movement, lock-on, sword, gun, one AL drone, one warrior, Divinity Sense, Composure, Still Point save, in a graybox room | Fighting feels good for ten minutes in gray boxes. **Do not advance until it does** |
| 2. Meridian Station graybox | All nine spaces, boss, shortcut loop, map screen, spoken scan lines | A new player finishes without help and can describe the sealed door later |
| 3. Visual and character proofs | Realistically cel-shaded Center; station art; Earth and First Ones' shading tests; Physis with weapons, expression, speech | Each destination is distinct; scan and combat tells stay readable; richest stage meets budget |
| 4. Voice and terrain proofs | One bounded voiced NPC; one region with two action-dependent configurations | Natural paraphrases work; speech failures recover; both variants solvable and persistent |
| 5. First playable | Birth, polished Meridian Station, voiced crew, the settling, arrival at the Center hub | Works in a packaged build; save and reload hold; voice latency and cost are measured |
| 6. Production systems, Earth slice | Ability gates, progression graph, map, Settle and Resonance Link, NPC authoring, adaptive modules, The Wounded Grove | Backtracking through the slice works with Station and Center connected; NPC memory and terrain state persist |
| 7. Three-world campaign | Conclave, regions, installations, Inner Installations, faction arc, finale, epilogue | Playable start to finish with placeholders; every mandatory path covered in every allowed order |
| 8. Alpha and beta | Final art and audio, balance, optimization, external playtests | Required features present; performance, accessibility, AI recovery, and cost hit targets |
| 9. Release preparation | Final builds, packaging, service deployment, support plan | Fresh-install playthrough passes on supported hardware; builds and backend are reproducible |

Milestones 3 and 4 can overlap. Do not scale campaign content until the Earth slice
demonstrates the intended experience.

## Later Earth slice: The Wounded Grove

An invented game location for review. A small grove around a damaged research site.
Explore two connected routes and meet a barrier that is easy to remember. Speak to one
new local NPC. Learn Resonance Link and gain a visual stage. Redirect a flow to
stabilize the site; earlier actions choose one of two authored arrangements. Beat a
defensive-system boss using sword, gun, and the link. See the grove respond, return by
shortcut, then save, reload, and verify the change and the NPC's memory persist.

## Architecture and production responsibilities

| System | Owns | Boundary |
| --- | --- | --- |
| Player character | Movement, camera, lock-on, input | Reads ability state; does not own it |
| Combat | Sword, gun, heat, Coherence, Composure, hit reactions, enemy data | Data-driven, so abilities add behavior without rewriting attacks |
| Progression | Abilities, Understanding levels, expansions, permanent unlocks | AI cannot award upgrades; first map allows only Divinity Sense |
| World map and gates | Region graph, gate requirements, map state, shortcuts, Still Points | Skeleton is authored and never touched by the adaptive director |
| Scan system | Targets, facts, Codex, feedback | Reveals authored information |
| Planet profiles | Shading identity, lighting, terrain modules | Identity stays recognizable across stages |
| Regional simulation | Persistent events, condition, puzzle layouts | Changes validated and applied at controlled times |
| Dialogue service | NPC context, memory, speech | Requests game actions through a narrow validated interface |
| Character presentation | Animation, expressions, lip sync, visual progression | Receives approved events; does not decide quest state |
| Save system | Progression, map, regions, approved memories, configuration IDs | Restores outcomes without a fresh AI response |
| Developer tooling | Event history, active gates, reachability checks, AI timing and cost | Makes failures reproducible |

Use Blueprints and data assets for authoring. Add C++ for the combat core and
anything performance-sensitive, which means converting this Blueprint-only project
early. Keep editor MCP tooling separate from shipped AI. Commit before changing binary
levels and character assets. Record asset sources and usage rights as content enters
production.

## Main uncertainties and how we resolve them

| Uncertainty | Earliest practical check | Decision it enables |
| --- | --- | --- |
| Combat may not feel good | Milestone 1 graybox | Whether the sword and gun model needs rework before any content |
| Weapons could clash with the book's nonviolence | Playtest and author review of the lethality rule | Final rule on living enemies |
| Interlocked worlds could soft-lock | Progression graph tested in every order | Allowed sequence breaks and branching |
| “Better graphics” could become noise or cost | Same scene at every stage on target hardware | Art rules and final budgets |
| Spoken dialogue may feel slow or mishear players | Repeat conversations across accents and microphones | Pipeline, turn-taking, recovery |
| Adaptive puzzles could feel arbitrary | Both layouts, varied order, interruption, reload | Director's vocabulary and rules |
| MetaHuman detail could overwhelm budgets | Physis in the shading proof with combat running | Character limits |
| Online AI has recurring costs | Measure real usage in the first playable | Session limits, budget, offline stance |
| Scope is large for the team size | Time actual effort on Meridian Station | Final count of installations and nodes |

## Decisions for the next review

1. Confirm the short birth opening before Meridian Station, or move birth elsewhere.
2. Decide the lethality rule against living enemies.
3. Decide where sword and gun come from long term: ordinary weapons, or condensed from
   Divinity. Update the concept art either way, since it shows her unarmed.
4. Approve the Center hub, the Conclave as settlement, and the installation counts.
5. Approve the ability list, especially Sit With and The Weight.
6. The Vigil's leader is **Serith** (Author, 2026-11-25); confirm the “hardest decision” reading.
7. Supply terrain and station references; refine non-Center shading.
8. Set platforms, minimum hardware, team size, and budget.
9. Decide online requirements, voice style, and accessibility expectations.

After this review, start Milestones 0 and 1. This roadmap does not authorize full
campaign production before the author's next direction.

## Ray tracing, hardware Lumen and Nanite on the 16 GB card (2026-11-22)

The author moved the project to a laptop with an RTX 3080 Laptop GPU (16 GB) and asked for ray tracing, Lumen and
Nanite to be switched on, then for the game's own meshes to be converted to Nanite.

- `Config/DefaultEngine.ini`: `r.RayTracing=True`, `r.Lumen.HardwareRayTracing=True`, `r.Nanite=1`. The file as it was
  for 8 GB cards (all three off, since 2026-11-15) is `Saved/RTTest/DefaultEngine.ini.before`. A Steam package built
  now carries the new settings to every player.
- Lumen: nine levels ask for it in their post-process volume and now trace in hardware. The Center (project default,
  screen space) and the Battle Station (set to screen space) are unchanged.
- Nanite: 1,023 static meshes in the game's own folders are Nanite. Left as they were: meshes with a see-through or
  cut-out material slot (glass, water, leaf and grass cards: 287), eight effect meshes only ever drawn see-through
  (lakes, the Unison shells, Halcyon's echoes), MetaHumans, the katanas and the template folders. The fallback mesh
  keeps 100 % of the triangles, so ray tracing, collision and the see-through copies of a mesh (Trace Reading ghosts)
  look as before. 59 opaque materials got the "used with Nanite" flag, which a packaged game needs.
- The level builders still import with Nanite off. After a re-import run `import physis_nanite; physis_nanite.apply('/Game/<Folder>')`
  (`Content/Python/physis_nanite.py`; `revert()` undoes it). The meshes as they were are in `Saved/RTTest/nanite_backup/`.
- Test: `Saved/RTTest/levels.sh [LEVEL...]` loads each level, plays it and records video memory and a picture.

## Set dressing of levels 5 to 11 (2026-11-22)

Author, 2026-11-22: "Most levels are too barren. Please fill them up with assets that are fitting for each level."
Levels 5 to 11 held 2,000 to 17,000 placed meshes each, against 80,000 in the Center and 96,000 in the Grove. Each now
has a dressing layer of its own. The Center, the Battle Station, the Conclave and the Grove were left as they are, and
Aithra (level 12) was filled by its own session.

| Level | Added | What |
| --- | --- | --- |
| Arche | 81,351 | Courts (a basin ringed by benches and urns), rows of whole and broken columns, urns and benches by the houses and streets, lanterns, the Crystal Garden, rubble, crystals, rocks, frost grass |
| Halcyon | 72,712 | Quay bollards, moored and sunken boats, waterfront crates and lifebuoys, cannery clutter and chain-link fence runs, checkpoint crates and road barriers at the Mole, household clutter by the houses, street furniture, poles, street trees, covered cars, groves, shore drift, Cliff Garden flowers, grass and weeds |
| Hesper | 93,827 | Courts, colonnades, urns and benches, lanterns, the Bell Market's vessels (in Hesper's glaze and bronze), reeds on the Reed Terraces, the Amber Galleries' crystals, rubble, rocks, dusk grass |
| Morrow | 77,606 | The Orchard Road's orchard rows, farmyard clutter and woodpiles, benches, telegraph poles, street trees, pine and birch woods, deadwood, rocks, frosted grass |
| Asteria | 87,195 | Courts, colonnades, urns and benches, the Star Market's vessels (glaze and silver), rubble, crystals, rocks, night grass. No new lanterns (the city's lamps stay unlit until the end) |
| Threshold | 44,566 | Five solar arrays, station clutter by the modules, the Antenna Field's dishes, cargo at both docks (the Just's crates, the First Ones' urns and crystals), roadside beacons, wreckage, boulders and regolith stones |
| Ardent | 38,882 | Yard clutter, poles, roadside junk, a few covered cars, rail-yard clutter and fence runs, quarry blocks, boats and drift on the old shore, junk piles, dead wood, rocks, dry scrub. To be planned again after the level's own fix pass |

- **Only meshes already in the project:** the Grove's Poly Haven scans, the Grove's plants, each level's own kit, and
  the treasure pack's pots. Rocks and grass take the level's own materials; Morrow, Hesper and Asteria regrade the
  rest as their scatter does.
- **Left out on purpose:** on Arche the record tablets, seedstones, pedestals, steles and step slabs (relics, switches
  and Reweave pieces), and stone rubble made of shards (unwoven stone hangs in the air).
- **Kept clear:** streets, water, chasms, Still Points, currents, people and how far they roam, enemies, relics, scan
  targets, doors, and the plans' keep-clear circles. Low cover may grow in circles of 45 m or less.
- **Collision:** the scanned props have no collision shapes, so the dressing's meshes never collide. Solid pieces get
  hidden boxes ("Dress Blockers") that stop Physis and the camera and let Visibility traces through.
- **Where it lives:** folder `<Level>Dressing`, labels "Dress ...", tag `PhysisDressing`. A level rebuild or a
  scenario run leaves it alone.
- **Pipeline:** `Content/Python/physis_dressing.py` (survey, apply, remove, audit), `Tools/dressing/plan.py` and
  `recipes.py` (offline planner; writes `Art/Meshes/<Level>/dressing.json` and a picture from above), runner
  `Saved/Dressing/run/ue.sh`. After a scenario change: survey, plan, apply.
- **Play test (editor, 2026-11-22):** with the dressing shown against hidden, at the arrival and on a street: Halcyon
  47.7/49.5 and 44.7/47.9 fps, Morrow 36.5/38.3 and 41.3/43.6, Threshold 52.1/48.8 and 46.2/47.9, Arche 33.4/33.2 and
  33.6/34.5, Hesper 27.3/21.4 at the arrival. Hesper's street view and Asteria read 3 fps both ways (the editor window
  was in the background), so they are not measured. Video memory in Play 7.7 to 8.4 GB. In Morrow, Threshold, Arche,
  Hesper and Asteria she was stopped by four blockers each while a Visibility trace reached the ground.
- **Not done:** no walk-through by hand; Halcyon's blocker check; Ardent after its fix pass.
- **Material flags found on the way:** `M_CNGlass`, `M_CNWater` and the Center's `M_Creature` lacked "used with
  instanced static meshes" on disk (a packaged game would have drawn instanced windows, crystals and lanterns with the
  default material). All three are saved with it; `physis_dressing.audit(level, True)` is clean on eleven levels.

## Final sweep (2026-11-28 and 29)

Author: "go through all the levels in the game and improve EVERYTHING you can. This is a final sweep. From graphics, to
animations to moves, to attacks, to Physis herself, to the story, dialogues, lines, EVERYTHING." Tools and records of
the sweep are in `Saved/Sweep/` (text work in `Saved/Sweep/text/`); what each tool does is in its own first lines.

**Play-tests.** Every level with a scripted test (7 to 15) was played through before the changes and the three with
PASS/FAIL scripts again after them: Fallow 96 of 96, Eschatia 213 of 214 and then its side section 24 of 24, Mneme
353 of 354 and then its side section 31 of 31, Mneme's ending at its own pace 7 of 7 (ten closing lines, ten credit
pages, the main menu). Every failure met on the way was the tests' own and is mended in the scripts: a guard tested
while her Dissonance from the step before was still up; a token missing from a list the test read; `PhysisLink`
called directly links a knot but never an enemy (the tests now press the key); an elite that falls to the opened,
doubled blow counted as "not marked". The older levels' scripts (7 to 12) print values without a verdict, and their
save, load and travel sections only make sense in a fresh Play each: nothing in their output differed in substance.
Levels 1 to 6 have no scripted test.

**Faults found and mended.**
- *Mneme, music after a load.* A game loaded after the years played the level's first theme over the after-music
  (`PhysisMusicPick` starts after the director's first tick). The director keeps its own music component and puts it
  back (`mneme_logic.py` director: `AfterComp`, `OffComp`); the silent stretch before the years is kept the same way.
- *Conversations that share a key.* `BP_NPC` remembers a greeting as heard by `,met_<Key>,`, flags travel between
  levels, and four keys are used in more than one level (KairosDone, AeonDone, PetraThanks, LedgerThanks). On a real
  playthrough Kairos's closing talk on Halcyon was skipped, with its Agility Augmentation, 60 Divinity and healing;
  the same for Aeon on Hesper and at the Threshold, and for Petra's and Ledger's thanks there. No level's own test
  could see it: each starts from that level's tokens alone. `BP_NPC.MetKey` (`Tools/blueprint_logic/met_keys.py`)
  gives the later rows their own token; checked in Play on Halcyon with `,met_KairosDone,` already held.
- *Titles that repeat.* The Logbook keys an entry by its title, so a place named like an earlier level's place was
  never narrated or logged. Ten are renamed: Arche "The Lower Concourse"; the Threshold "The Station Concourse",
  "The Observers' Landing"; Aithra "The Storm Crown"; Fallow "The Mast's Crown", "The Fallow Cut", "The Cipher
  Mast", "Fallow's Old Quarter"; Eschatia "The Count of Eleven"; and Hesper's Story scan, which shared "The Concord"
  with the Rooms scan so that the Vigil's inscription was never shown, is "The Vigil's Inscription" (the Concord
  itself has its scan now). Species and generic items that repeat on purpose are left. `audit_scans.py` finds a
  Logbook row with no scan in its level: none but the items that are logged when picked up.
- *The Conclave's objective* moves on to the Spire when the third pylon is relit (`sweep_fixes.py spire`:
  `QUEST_SPIRE` was written and never set; checked in Play).
- *The Grove's third seed canister* said "The last seed canister" in whatever order the three were found.
- *Morrow's scans "Edda's Bench" and "Sit With"* stood 58 m from the bench; they stand at it.
- *The pause menu's Side Quests page* stopped at Arche; the twenty-one requests of levels 6 to 15 are in
  `physis_side_quests.py`, and a finished quest takes one line so that thirty fit. The Completed list was seen in
  Play; the active list was not (a simulated key moves the selection two rows, so a script cannot stop on it).
- *The project's name* in `DefaultGame.ini` was still "First Person BP Game Template".

**Bosses.** `boss_check.py` (all levels, `boss_all.sh`): every boss turns a blow while its guard is shut, opens to
the ability its ring asks for, and is then hurt (the bosses whose face turns blows, only from behind). The Crucible,
the Thunderhead and the Adjutant mend the blow at once, which is their fights' own rule until the beam, the vanes or
the feed is stopped. The Marshal's guard did not open to the check's link call (the same limit as the tests'); it
opened to the key on 2026-11-23.

**Text (Proposed, for the author's review).** Eight reviews read every line against the book (brief:
`Saved/Sweep/text/BRIEF.md`; each review's proposals and notes beside it). The 164 accepted changes are in the lore
files and listed with their reasons in `Saved/Sweep/text/changes.md` (the files as they were:
`Saved/Sweep/lore_before/`). They are corrections first: keys named in scan texts (two of them no longer true),
wrong compass directions in objectives and requests, dates and counts that disagreed (Meridian is twelve days back
at the Conclave, two weeks in the Grove, three weeks at Halcyon, forty days at Morrow; the strike on Halcyon eleven
years ago, at fourteen minutes past seven everywhere), slips against the book (the Mecha Breacher fights for the
First Ones, it is not theirs; the public named Divinity; Cassian's maker died at Mneme, he was not "made for this
war"; the closing narration has the book's own sentences back), the seven creatures' entries after their rewrite of
2026-11-28 (their marks, their elemental move, the guard the four big ones carry), and lines one level had word for
word from the level before. Commodore Marr no longer says she was nine at the strike: she is a commodore of about
fifty-seven.
- Changed text was put into the placed levels in place, without a scenario rerun (`patch_all.py`, `patch_level.py`:
  actors' text through HUD line breaks, titles, voice actors, own keys, stage times); the levels as they were:
  `Saved/Sweep/levels_before/`. Messages that live in a director's graph: `mneme_logic.py director` and
  `fallow_logic.py director` were run again. The Threshold's table, Calder's console and Serith's seat are re-timed
  to their new takes.
- Voices: `revoice.py` records again whatever take no longer matches its words (Chatterbox for Divinity in the first
  five levels and the creatures, Kokoro for everyone else; the takes replaced are in `Saved/Sweep/voice_before/`):
  184 lines have a new take (187 recordings: some lines were recorded twice), and all 1,546 voiced lines have a
  current take and its imported sound (`voice_check.py`).
  `say_audit.py` lists how the engine will say every word that is spelt one way and said two: the verb "use" was
  spoken as the noun in every guarded enemy's entry, and "Concord", "close", "live", "read" and "wound" were misread
  in about thirty-five more lines. `build_physis_voice.py` respells them for the engine (`SAID`, `said()`).
- `Content/Dialogue/people.json` was built again from the changed conversations.

**Graphics, animation, combat.** A picture survey stood her at every Still Point of every level (`survey.py`,
`Saved/Sweep/shots/`): nothing broken was found and no art was changed. One render setting was added,
`r.Tonemapper.Sharpen=0.5` (compared side by side on Halcyon). A landed blow already has its slash, spark, sound,
shake and a short slow-down, so nothing was added to combat. Frame rates read at each level's start, in editor Play
(some while a recording ran on the processor, so low): station 35, Center 34, Conclave 31, Grove 20, Arche 20,
Halcyon 36, Hesper 37, Morrow 23, Asteria 33, Threshold 42, Ardent 32, Aithra 26, Fallow 11, Eschatia 15, Mneme 25.

**Not done.** The packaged Steam builds carry none of this until the game is packaged again. Nothing was played by
hand or heard by ear. Enemy moves still untested since 2026-11-22: Roar and the single Bolt. Roth still wears her
stand-in. The older tests' Link checks on the Marshal.

**For the author to decide** (the reviews' "Larger issues", not changed; each review's notes give the lines):
1. Kairos is "he" in the game and "she" in the book.
2. Earth's dates before the war: the Grove's Array and the Just forty years old, Ardent's Kiln fifty, the Wise and
   the Conclave decades old, humans who already know the First Ones and their factions, a century of the Serene
   listening beside humans at the Threshold; the book has the First Ones silent until 2301 and both human factions
   forming during the war.
3. Thessaly-4, a Robot botanist built forty years ago, shares her name with the book's Mechanoid who found Divinity.
4. The Threshold's table does not carry the book's exchange ("You did this because you thought you knew better than
   us." ... "Not in the way we intended."), and its record is the war only, not the management of human history.
5. Serith's refusal is not the book's: nobody on Eschatia speaks against humanity, so The Weight falls on someone
   without the fear the book adjusts.
6. Aeon and Maruth address Physis as a human ("your kind", "your ships").
7. Two Marens (Voss in the Grove, Holt at Morrow), and Maren Holt's six years under Roth (kept; Mneme said nine).
8. The Keel of the Tern locks in an order that is not the order she learned her abilities (the scan no longer
   claims it); the AL's choice (book ch. XII) is told in no level; "second hardest decision" is said nowhere.
9. Messages written and shown by nothing, level by level; and a few places where a person is somewhere the level
   gives them no way to reach (Vaelun at the Eye's gate, Cassian at the Redoubt's door).

## Steam achievements and surround sound (2026-11-29)

Author: "I need you to add Steam achievements in the game in all levels where it's appropriate. Also give me the list
of achievements so I can put them in Steam." and "Also make sure we have surround sound support."

**Achievements (26).** One for each level's story from Meridian Station to Eschatia (14), Swift as Light (the station
in under ten minutes, kept from before), three hidden ones in Mneme (Necessary, The Hard Way, She Began) and eight
across the game (Turned Aside: a parry; The Right Question: a guarded enemy beaten through its opened guard; Someone
Asked and Worth Understanding: 1 and 15 of the 30 side requests; Composure: 12 of 24 Health Augmentations; Seven
Elements: the seven elemental creatures scanned; Divinity Sense and The Universe Noticing Itself: 100 and 300 Logbook
entries). None can be missed for good: the counts stop at half of what the game holds.
- Table: `Content/Python/physis_achievements.py`. The conditions read what the game already keeps (tokens, the
  Logbook, the station's AchStation/AchSwift), so nothing new is saved: Steam remembers.
- Unlocking: `UPhysisSteamStatsLibrary::UnlockAchievement` (C++, Steamworks directly; 0 in the editor or without
  Steam). `Tools/blueprint_logic/achievements.py`: her tick checks once a second; the first check of a level is quiet
  and gives Steam what an older save had already earned. A new one shows the game's own "Achievement unlocked" line.
  Mneme's ending gives ,physis_done, and opens the main menu in the same frame, so it runs the check itself there.
- Pause menu: the Quests page has a fourth section, Achievements, with all 26 (earned in gold, the hidden ones masked).
- For Steamworks: `Marketing/Steam/Achievements/upload/` holds what the achievement editor's Bulk Import/Export tab
  takes in one drop: `4673680-achievements-definitions.csv` (permission Client; Steam calls hidden ones "Spoiler"),
  `4673680-achievements-localization.csv` (English names and descriptions) and 52 icons named `<API>_ACHIEVED.png` /
  `<API>_UNACHIEVED.png` (256 x 256, cut from the trailer's frames), all written by `Tools/steam/achievements.py`;
  `achievements.md` beside it is the readable list and the steps. The author imports and publishes them.
- Tested in editor Play (Port Halcyon): the quiet first check; a story token; 1 and 15 requests; 12 augmentations; the
  seventh creature; 99 entries (nothing) and 100, then 300; a block and a hit from ahead; an elite opened by Settle
  and struck (an ordinary enemy and a script's 999 kill do not count). Mneme's ending at its real pace: 7 of 7, and
  the achievement's write at the moment of the ending's save.
- Not tested: Steam itself (needs the published entries and a newly packaged build; the Windows C++ is built in the VM
  when packaging). Packaging waits for the author.

**Surround sound.** The engine renders it: on Windows the WASAPI mixer opens the device in its own layout (up to 7.1);
on Linux the SDL3 mixer renders 5.1 and SDL folds it to the device (stereo gets a downmix); Proton goes through the
same sink. A sound moves between speakers only if it carries a spatialized attenuation. The first map's world sounds
had SA_World; the 88 effect sounds added with the levels had none, so those played at a place (the Current,
splashes, barriers, animal cries and blows, weaving, linking, thunder) came from the front pair wherever they were.
`Content/Python/physis_surround.py` gives them SA_Direction: spatialized with no fall-off, so each comes from where it
happens at the loudness it had (within 3 m of the listener it blends back to unplaced). Checked first: all 75 sound
actors placed in the 16 maps are beds or carry their own attenuation, so none changes; 2D sounds (HUD, her own blows,
music, voices) stay in the front pair. Not done: nothing heard on a surround system; no speaker option in Settings
(the system's output decides); voices are not routed to the centre speaker (the engine has no such route for 2D).

## Steam Input action manifest (2026-12-01)

Author: "create a manifest file for all controllers Steam supports (XBox, Dual Sense, Nintendo and Generic controller)",
from Valve's page partner.steamgames.com/doc/features/steam_controller/action_manifest_file.

Physis reads a controller as an Xbox pad and does not call the Steam Input API; Unreal on Windows reads XInput alone, so
PlayStation, Nintendo and generic pads reach the game there only through Steam Input's emulated Xbox pad.
`Content/SteamInput/` holds `steam_input_manifest.vdf` ("Action Manifest") and a configuration for each of the
manifest's 16 controller types (Xbox 360, One, Elite; PS3, PS4, DualSense, DualSense Edge; Switch Pro, Switch 2 Pro,
both Joy-Cons and the pair; Steam Deck; Steam Controller; Remote Play touch; generic). `Tools/steam/steam_input.py`
writes them from Valve's own "Gamepad" template for each type (the Steam client's controller_base/templates), checks
them, and keeps each template's bindings: every control to its Xbox counterpart, the PlayStation touchpad's left half
the map and right half pause. For Physis: the title and a description of the controls, the "Default" set with
legacy_set 1 that the client writes for games without the API, and the Steam Deck's back grips repeating the face
buttons (R4 parry or dodge, R5 jump, L4 interact, L5 Divinity Sense), as Valve's Elite template does with the paddles.
`Config/DefaultGame.ini` stages the folder loose, so both depots carry it at `Physis/Content/SteamInput/`; the two
current builds in `Build/` were given the folder too.

In Steamworks (the author): Steam Input settings, "Custom Configuration (Bundled with game)" with the path
`Physis/Content/SteamInput/steam_input_manifest.vdf`; Steam Input switched on for PlayStation, Switch and generic
controllers (Valve's advice for a game with its own Xbox support: all but Xbox); publish, and upload a build with the
folder. Not verified: Valve's page does not say how a game without the API uses a bundled manifest (the files follow
what the client saves for such a game), nor what the path is relative to (taken as the install folder); nothing has
been tried in the Steam client. The Elite, Edge, Switch 2 Pro and Joy-Con pair files are their family's template
under their own type.

Uploaded 2026-12-03 as BuildID 27102039 (the author asked): BuildID 27012379 plus the folder, no repackage. Each depot
gained the 18 entries (17 files and the folder) and nothing else; the Windows depot also dropped
`vkd3d-proton.cache.write`, a Proton test leftover that 27012379 had shipped and its depot script now excludes. Not
set live by the upload: the author sets it live, then publishes the Steam Input setting (it covers every branch, so
publish it only once the build with the folder is live).

2026-12-03, the author's Steam Controller did nothing in Physis. Steam's `logs/controller.txt` showed why: the path
published in Steamworks was `Physis/Physis/Content/SteamInput/steam_input_manifest.vdf`, and Steam reads it from the
install folder (`steamapps/common/Physis/` + the path), so it looked in `.../Physis/Physis/Physis/Content/...` and found
nothing (Steam's `appcache/appinfo.vdf` holds the published value). The field must be
`Physis/Content/SteamInput/steam_input_manifest.vdf`. And the author's controller is the new Steam Controller (2026,
"Puck" dongle), which Steam calls `controller_triton`, a type Valve's manifest page did not list: it has the Steam
Deck's controls source for source and no template of its own, so `physis_steamcontroller2.vdf` is the Deck's
configuration (grips included) under that type; 17 configurations now. Copied into both builds (no repackage) and
uploaded as BuildID 27125677 (each depot: the new file and the manifest, nothing else); not live by the upload.
The same day Steam could not start the game at all: Physis's launch options in the author's Steam client ran
`~/.local/bin/dgpu %command%`, a wrapper for the Nova/NVK driver written for another machine's RTX 5070, which exits
when Nova is not loaded; the author cleared it (another game, 870780, still uses it).
After those two fixes the controller still did nothing in the Windows build under Proton on the author's PC, though
Steam's virtual Xbox pad carried every button: Physis's Proton prefix had been left unfinished on 2026-11-15 (no Wine
services, so no controller bus). With the prefix recreated (the old one kept as `compatdata/4673680.broken-2026-12-03`)
the author confirmed the Steam Controller works in Physis (2026-12-03). That was this PC, not the game: players get
their own prefix.

## The finale: the credits, then everyone together (2026-12-03)

Author: "create a final scene with the credits in black backgorund and after that various scenes from the levels of the
game with everyone being happy together. Finally scenes must play until the attached song, which should be playing,
ends." The song: "Center of the Universe" (shevatdisciple, made with Suno), 4:09. `Tools/finale/README.md` is the
reference.

Mneme's ending no longer says the credits as lines: a beat after the closing narration the picture and the music fade
to black together, `,physis_done,` is given and the game saved as before, and the game opens the new level
**`L_Finale`** instead of the main menu. There the song plays from its first note with one video
(`Content/Movies/Physis_Finale.webm`, VP9 1080p30, no sound, 231 MB): the credits on black over the intro, first verse
and pre-chorus (the game's logo, a card every two bars, the song credited after the score, the last line held), then
from the first chorus (49.6 s) eighteen shots rendered from ten levels, cut on the song's bars: the Hesper festival,
Edda, Corin and Maren laughing in Morrow, Halcyon's welcome, the Conclave's walk home, the picnic at Fallow's lido,
Aithra after the storm, Ardent celebrating, everyone seated at Threshold's table, stargazing in Asteria, the rings of
Eschatia, and at the last chorus everyone in the Still Glade where she woke alone, the camera rising away as the song
ends. Then the main menu. Humans, First Ones and Physis are together in every place; they talk, laugh, wave, clap,
dance, sit and point at the sky (thirteen new moves for the MetaHumans, and smiling, laughing and talking faces).

- The song follows the Music Volume setting (BP_FinaleHUD reads the settings slot). Video playback is the engine's
  Electra player with its VP9 decoder (plugins `ElectraPlayer`, `VPxDecoderElectra`); `Movies` is staged loose and
  `L_Finale` is cooked (`DefaultGame.ini`, both package scripts' map lists).
- Tested: `pie_mneme.py ending` at the real pace (REAL=1) passes 9 of 9: every closing line, no credit lines, the
  finale opens and plays the song and the video, the main menu after the song, the save holds `,physis_done,` at the
  memorial. A Linux test package (Development, `Saved/FinaleTest`, not `Build/`) loads `L_Finale`, opens the loose
  `Content/Movies/Physis_Finale.webm` with Electra and plays it in real time (158.8 s played in 162 s, then stopped by
  the test's time limit).
- Released to Steam the same day (the author asked): both builds packaged (Windows in WinBoat at 24 GB, Linux after,
  from the same project state) and uploaded as BuildID 27115295: each depot gained `Physis/Content/Movies` with the
  video (220.6 MB) and 8 changed files (the game binary and its packages, about 200 MB). The upload does not set
  it live: the author sets it live in SteamPipe > Builds (it also carries the Steam Input folder of 27102039).
- Not done: the Windows game has not played the video (its binary carries libvpx's VP9 decoder, as Linux's does);
  Arche and the Grove have no scene; the finale cannot be skipped (as asked: it plays until the song ends).
- Steam: the song is made with Suno, so the store page's AI content disclosure should mention pre-generated AI music.

## Main story rays (2026-12-03)

The author: "The Settle location is not made clear. Please make main story objectives have a bigger light ray than
the rest of the rays and with a distinct green color." The Center's Settle Shrine had no ray at all, and its
Stillstones and temple wore the same gold as the optional puzzles; no later level marked its main path.

- **What the player sees.** A green Divinity Ray, twice as wide as a puzzle's (20 m in the Center, 18 m elsewhere)
  and half again as tall outside the Center, over the place the story sends her next. Rays light one step at a time
  as the quest changes: the HUD's objective says what to do, the green ray where. Steps "in any order" (the
  Stillstones, pylons, Mirrors, Draws, Repeaters, Bounds) light together. Each goes out when its step is done; the
  pause-menu map marks the lit ones in green, larger than the others, with a legend row "Main story (green ray)".
  Story rays are hidden during cinematics.
- **The Center.** The Settle Shrine and Stillstone One from the start; Stillstone Two once she has Settle (thorns);
  Stillstone Three once she holds the first two; the temple once she holds all three, until she takes the
  Heartbloom; then each later level's current in the sanctum, from the fight that opens it until she arrives there.
  The four gold rays over the main path (Stillstone Isle, Heart of Thornveil, Glass Highlands Spire, the temple) are
  gone. The lantern stele keeps its gold puzzle ray.
- **Every later level.** Its quest chain, from the first person she meets to the way home (its own current, lit once
  the level is done and out when she arrives in the next one). The last level has no way home; at its Edge, 2 km up,
  the stage and the five Makes have rays rising from just under them. A crossing with no token of its own (the
  Grove's Gully, Hesper's Choir Wall) has its own ray since 2026-12-04, out at the Still Point beyond it or any goal
  beyond it; places within a few metres of each other share one ray (the Threshold's court, Ardent's Kiln, Aithra's
  Eye).
- **Implementation.** `BP_DivinityRay` has `NeedToken` (one or more tokens, ",a,b,": all needed) and `Lit`
  (`Tools/blueprint_logic/story_rays_logic.py`, parts `ray` and `map`); Kind 3 is the story. Looks:
  `MI_DivinityRay_Story` (Center) and `MI_CNRay_Story` (the rest). The steps of all 14 levels are one table in
  `Content/Python/physis_story_rays.py` (title, anchor label, need, done); each scenario places them after its own
  rays, and `Saved/StoryRays/apply.sh` places them in the saved levels without a scenario run. A new level, or a
  changed quest chain, needs its rows there.
- **Audit (2026-12-04).** The author: "make sure that all the proper objectives to advance the main story are lit up
  by a Green Light Ray that also shows up on the map and mini-map."
  - **Checked against the quests.** Every level's main quests (the `QUEST_*` texts in its lore) were checked
    against the rays, with the token that sets each quest (director, Still Point, fight or conversation).
  - **Added.** The Grove's "Cross the Gully" ray (over the gully between its knots) and Hesper's "Hold your note and
    pass through the Choir Wall" ray (where the road meets the wall). Both go out at the Still Point beyond or the
    first goal beyond, through a `DoneToken` that names several tokens (",a,|,b,": out at the first held;
    `BP_DivinityRay.Done`). Mneme's Edge stage and its five Makes ("Go on") are also new: `place()` starts a ray just
    under an anchor that no ray from the ground can reach.
  - **Hesper's gate.** The Choir Gate's lock opens with the third bell, but the quest says "Follow the Nave north to
    the Choir Gate" until she is at it. The gate's ray now stays lit until the director's `,hs_q_cantor,`, and the
    Cantor's lights from then (tested by walking to the gate in Play).
  - **The other self-opening locks** (the Grove's Array Gate, Arche's Veil, Halcyon's Sea Gate) move the HUD to the
    next quest at once, so the next goal's ray, 53 to 88 m beyond the gate, is the right one.
  - **Map and minimap.** The pause map and the minimap draw a story ray exactly when it is lit (`Lit`), the minimap
    on its frame's edge when the ray is off-screen. Shots of both in the Grove and Hesper are in
    `Saved/StoryRays/shots2`.
  - **Verified in Play.** All 14 levels were walked step by step (`Saved/StoryRays/pie/sweep.py`). Before each step,
    the lit rays are exactly those the table expects, except at those three locks: there the next goal's ray lights
    at once, as the HUD's quest moves on. Their gate rows stay in the table but never light.
  - **Not covered.** The Battle Station has no rays: it is indoors, with no map or minimap.

## Minimap (2026-12-03)

The author: "We need a mini map at the lower left side of the screen that is zoomed in where Physis is and follows
her." `Tools/minimap/README.md` is the reference.

- **What the player sees.** In the lower left corner (under the main quest, level with the weapon panel) a square map
  300u across: the level's map, north up like the pause menu's, zoomed to 147 m across and centred on her, with her
  arrow turned to where she faces, the pause map's marks inside the view (Still Points, puzzle, vault and cache rays,
  grey once solved) and the lit green story rays, kept on the minimap's edge in their direction when further away. A
  gold frame and an "N" above it. Not drawn during cinematics, with the pause menu open, in a conversation, or in the
  Battle Station (no map art there).
- **Pieces.** Art: each level's pause-map script run again at 4096 pixels (`Tools/minimap/build_minimap_art.py` ->
  `Art/UI/Minimap`), imported as BC7 UI textures without mipmaps into `/Game/UI/Minimap` (`minimap_ue.py`); only the
  open level's map is loaded, by path, when the level starts. Drawing: `BP_PhysisHUD.DrawMinimap`
  (`minimap_hud.py`), called from `ReceiveBeginPlay` (load only) and `ReceiveDrawHUD` (after `DrawCombat`).
- **Tested** in editor Play in Hesper, the Conclave, the Center, the Threshold and Mneme (marks, arrow turning, story
  rays on the edge, hidden in the pause menu and in a conversation, no log warnings).
- **Released** to Steam on 2026-12-04 (the author asked), with the green main-story rays, as BuildID 27136613: both
  builds packaged from the same project state (Windows in WinBoat at 24 GB, then Linux), each depot changed only its
  game packages (Linux 252 MB, Windows 242 MB). The upload does not set it live; the author does.
- **Not done.** The Battle Station has no map; on 4:3 or
  5:4 screens a long arrival text in the bottom middle can cover its right side while it shows.

## Still Point rings in the Center (2026-12-04)

The author asked whether the game had Still Points besides the one in the Center. It has 116 in the 14 levels, eight
of them in the Center, but the Center's could not be seen: `BP_Checkpoint` has no mesh, and only the Conclave's and
the Grove-derived scenarios stand the Conclave's ring (`SM_CN_StillPoint`) and a light-blue glow at each. The author
asked for the same in the Center.

- **What changed.** Each of the Center's eight Still Points has the ring of nine standing stones and its glow
  (2400, 9 m, 3 m up), placed by `still_rings()` in `Content/Python/physis_center_scenario.py`. `place()` calls it
  after the last Still Point, and it also runs on the saved level without a scenario run (`Saved/StillRings/survey.py`
  with `MODE = 'place'` in the open editor). It takes the level's scattered grass off each ring's floor.
- **Slopes.** Four of the eight stand on slopes (Marsh 5.5, Thornveil 9.5, Highlands 11.7 degrees, the Choir about 21),
  where a level ring floats over the downhill side and sinks into the hill. These use sheared copies,
  `SM_CN_StillPointSlope05/10/15/20` (`Tools/conclave_meshes/districts.py` `still_point_slope`; the original ring
  is built exactly as before). Their floors follow the slope, their stones stay upright, and an 80 cm kerb under the
  rim lets the floor clear every bump (a low terrace on the downhill side). Each ring takes the copy nearest its slope
  and is tilted by the rest (under 2 degrees).
- **The Choir.** Its Still Point is on the canyon road down into the Hollow (about 20 degrees, 81 cm of bumps), and
  the Choir Arch's foot, a block hanging a metre over the slope, covers the even ground north of it. Its ring stands
  3.9 m north-west of the checkpoint: Physis heals anywhere on it (Radius 9 m), but she reappears after a fall half a
  metre past its paving. No checkpoint moved: a Still Point's place names it in her flags and in the Still Point
  travel table (`Tools/blueprint_logic/ardent_travel.py`), so moving one would lose it from saves and from travel.
- **The awakening.** The Glade's ring is centred where she wakes, so in the opening she lies on its paving inside the
  gold inlay (7 to 10 s), and a stone stands at the right edge of the low shot of her rising (about 12 s).
  `Saved/StillRings/shots/sheet_cine_a.png` and `sheet_cine_b.png` compare the frames before and after. The author
  chose to keep it there ("Keep it", 2026-12-04).
- **Checked.** Editor views of every ring; the awakening played in editor Play with and without the Glade's ring; the
  saved level read back headless (eight rings and glows where placed, no grass on them, `TestArrival` off,
  checkpoints unchanged). Not played on foot; not in the Steam build until it is packaged again. Backups:
  `Saved/StillRings/backup`.

## Thornveil's thorns explained (2026-12-04)

The author: "How does the Thornveil item to progress the story gets unlocked? I see no scan, no info in general and I
defeated all the golden enemies and the item remains locked."

- **How it works (unchanged).** Stillstone Two needs nothing but Settle. The ten crystal thorns round its dais give way
  within 17 m of a Settle (10 Divinity); then she walks onto the dais and into the stone. The gold guardians' fight
  opens nothing. Checked in Play with the author's progress: three thorns gave way, and the stone was taken.
- **Why nobody could tell.** The thorns at the heart had no scan entry. The only words were the Thornveil Still
  Point's objective, 225 m away (the author never reached that Still Point). The quest after the Choir fight, "Step
  into the Settle Shrine and use Interact.", stayed after Settle was learned.
- **Added.**
  - **Scan.** The Thorn Barrier entry ("Stand close and use Settle…") on four sides of the ring.
  - **Hint strip.** Over the ring and 8 m round it, worded to stay true on every visit: "Thornveil's heart: a ring of
    crystal thorns closes it, and only Settle opens it. Stand beside the thorns and use Settle (V / |LB|); the shrine
    in Choir Hollow teaches it."
  - **Fight's end.** The Thornveil fight now ends with "…The thorns at the heart give way only to Settle: stand beside
    them and use it."
  - **Next goal.** The Choir fight's next goal now reads "…then follow the green rays to the Stillstones. Settle opens
    the thorns that guard them."
  - **Code.** `thornveil_hints()` and `thornveil_patch()` in `Content/Python/physis_center_scenario.py`; the Center
    was patched and saved without a scenario run.
- **Checked** in Play: the strip shows as she nears the thorns, and the visor marks them. A save that already holds the
  old next goal keeps it until another objective replaces it. Not in the Steam build until it is packaged again.

## Quest hints (2026-12-04)

The author: "Please check all levels that all hints for side quests and quests are properly and completely given."
After Thornveil (the section above), the question is the same everywhere: can a quest bring her to something she must
open, or a place she must find, with nothing there to say how or where?

- **How it was checked** (`Saved/QuestHints`): `dump_all.sh` read every quest and hint actor of all 15 levels
  (headless, read-only); `analyze.py` wrote a fact sheet per level (`sheets/`: the QUEST texts and whether anything
  sets them, NPC, Still Point, fight and lock texts, story rays, every gate with the hints near it, and each side quest:
  giver, thanks, item or places, distance and direction from the giver, the nearest map name); `gates.py` listed every
  ability gate (barricades, thorns, lattices, sockets, the tone, weaves, traces, the Stilled, link knots) with no hint
  that names its ability within 40 m (`gates.txt`). Each flagged gate was then read against its level: the levels'
  convention is a hint strip where the level first asks for an ability, and the area's Still Point objective.
- **Found and fixed: gates with nothing at them** (`Content/Python/physis_quest_hints.py`, applied to the saved levels
  by `Saved/QuestHints/apply.sh`; every scenario calls it after its story rays):
  - *Mneme* had no ability strips at all (only The Weight). Now: the Rift (the survey's gantry: Trace Reading; the
    Vigil's span: Reweave), the Hold (gangway, the Watch's lattice, the Order's barricade), the Ward (the walk; the
    Stay's light and the hold carried to the Ringstone), the Edge (Sit With: the quest there still says "step into
    it"), and the Fulmar (the side quest names it; the map does not).
  - *The Conclave:* the AL barricades ringing the Reservoir Pylon and the seed pod had no hint; the only AL Barricade
    scan was on the Terraces, and the pylons go in any order. A strip and four AL Barricade tags at the island, four
    tags round Ilex's workshop.
  - *Ardent:* the Kiln Guard's barricade strip stood at the Kiln tower, the end of the level; the Pan Draw's barricade
    (the first Draw named) had none. A strip at the Pan Draw.
  - *Fallow:* the Mast can be done before any Repeater (whose strips teach each ability): a strip at its foot naming
    the five.
  - *The Threshold:* the Mast can come before the docks: a strip at its burned stair (Trace Reading, then the Cordon's
    lattice). The First Night's log-plates (Settle, Dissonance, Trace Reading in one room): a strip.
  - *Asteria:* the only Sit With strip was at the Moon Pools; Corrah (Galleries) and Hollin (Watch Rock) can be
    first. The same strip by each.
  - *The Center:* two Thorn Barrier tags at the Temple stair's thorns, as Thornveil's.
  - New strips are text only in the levels' own form; new tags copy a scan the level already has, so their voice and
    Logbook entry exist (every scan in the game is voiced: do not add new scan titles without a voice).
- **Found and fixed: directions that were wrong.** The Side Quests page (`physis_side_quests.py`, rebuilt into
  BP_PhysisHUD by `Tools/blueprint_logic/side_quests.py`): *The Crew in the Ice House* said south-east (the ice house
  is due east of the Mill House, 99 degrees), and Corin said so aloud: his line is now "east", re-voiced (Kokoro) and
  patched into Morrow (`Saved/Sweep/text`: changes.json row 165, changes.md); *The City Before* said south-west of the
  square (the three places are due west, as Maren says); *The First Four Minutes* now says where the Fulmar is
  (south-east of the Field).
- **Checked and left as they are.** Every main QUEST text is set by something (Conclave QUEST_SPIRE by
  `sweep_fixes.py`; Arche QUEST_VEIL never shows, because the Veil opens the moment the third Mirror is turned and
  the HUD goes straight to the Sunderer). All 31 side quests have a giver, a thanks and their items or places where
  the page says (the Threshold's thanks are found by MetKey); every read place has a silver light. The remaining flags
  in `gates.txt` are gates whose ability the same level teaches with a strip earlier on the same quest (Mneme's Keel
  after both Roots, Aithra's Spire and Ardent's tower after their three anchors or draws, Eschatia's Bounds after the
  climb), or whose area objective says it (Halcyon's reads, the Grove's links, Hesper's bells, Morrow's Stilled).
- **Tested** in editor Play: all 26 new strips and tags in place; the strips show where she reaches each obstacle
  (Mneme's nine on screen, the others by overlap and the HUD's text); the Side Quests page shows the three new
  texts. The save slots were restored.
- **Released** to Steam the same day (the author asked) as BuildID 27147760: both builds packaged from the same
  project state (Windows in WinBoat at 24 GB, then Linux); each depot changed only its game packages (Linux 109 MB,
  Windows 114 MB). The upload does not set it live; the author does.

## Preview 2 on Windows, harder enemies, run mode, the water rule, the main quest by the rays (2026-12-06)

The author: "This is a game I'm making that won't open in Unreal Engine 5.9 preview 2. Please read what the project
is all about and fix that first. Then, make ALL enemies do 1.5 times more damage and reduce their chances to drop
something by 50% for each item they drop. Also, make sure the current objective shown as the main quest follows the
Green Ray indicators. Finally, add a run mode toggle to Physis that doubles her running speed with a key of your
choosing on keyboard and L3 on controller. Make sure Physis cannot do ANYTHING else while in water apart from swim
and jump."

- **Opening in preview 2.** The editor (5.9.0-60738873, on Windows) refused the project because its C++ module
  (`Source/Physis`) had no Windows build for that engine, and the rebuild it offers stopped before compiling
  anything: UnrealBuildTool reads `SwarmInterface.Build.cs`, which wants the .NET Framework SDK ("Could not find
  NetFxSDK install dir"), and this PC's Visual Studio Build Tools 2022 hold only the C++ workload.
  `Tools/winboat/setup_vm.ps1` lists the Windows toolchain; the two components missing here are
  `Microsoft.Net.Component.4.8.SDK` and `Microsoft.Net.Component.4.8.TargetingPack`.
  - *At first.* The module was built once without them: `Engine\Build\BatchFiles\Build.bat PhysisEditor Win64
    Development -Project=<Physis.uproject> -WaitMutex -NoHotReloadFromIDE`, with `UE_SDKS_ROOT` set for that one
    process to a folder holding an empty `HostWin64\Win64\Windows Kits\NETFXSDK\4.6.2\Include\um\mscoree.h`. The file
    is all the rule looks for, and the Physis module uses nothing of Swarm. The editor opened with that build.
  - *The fix.* The same day the author allowed the install. The Visual Studio Installer added the two components
    (`setup.exe modify --installPath <BuildTools 2022> --add Microsoft.Net.Component.4.8.SDK --add
    Microsoft.Net.Component.4.8.TargetingPack --passive --norestart`; three packages, about 117 MB; the .NET 4.8
    runtime is part of Windows already). UnrealBuildTool now finds `NETFXSDK\4.8` in the registry (it takes the
    newest version there when 4.6.x is absent). The module was then built again without `UE_SDKS_ROOT` and without
    UnrealBuildTool's cached makefile, so every module's rules were read again: its six sources and two generated
    files compiled, `UnrealEditor-Physis.dll` linked (BuildId 60738873). The editor, run headless
    (`UnrealEditor-Cmd` with `-run=PythonScript`), loaded that DLL, the module's six classes, `BP_Physis` and
    `BP_PhysisHUD`, with no errors. No workaround is needed any more: a change under `Source/`, or a newer engine
    build, builds as usual (with the editor closed, or by Live Coding).
  - *With it.* `Config/DefaultEditorPerProjectUserSettings.ini`: preview 2 names the tool server's section
    `[/Script/ModelContextProtocol.ModelContextProtocolSettings]` (it was `ModelContextProtocolEngine`), so the
    server starts with the editor again. Its `describe_toolset` became `describe_toolsets` and `describe_tools`
    (`Tools/UNREAL_CONNECTION.md` now shows those). `.mcp.json` still starts `python3`, which this Windows has not;
    the engine's own Python runs the project's scripts (`Engine\Binaries\ThirdParty\Python3\Win64\python.exe`).
  - *To know.* What was saved today (six Blueprints, `IA_Run`, `IMC_Default`) is in preview 2's format. If the Linux
    engine is still preview 1, check that it opens them before building there; the files as they were are in the
    backup below.
- **Enemies hit harder.** Every hit of an enemy lands in `BP_Physis.PhysisHurt` (a melee, area or creature move
  through `BP_TrainingDrone.DroneHit`, a bolt through `BP_EnemyBolt`). An unblocked one now takes 1.5 times
  `HurtTaken`: 1.5 of her 10 health, less 15% for each defence augmentation as before. A burning hit's three ticks
  (`PhysisBurn`) take 0.75 each instead of 0.5, and still never kill. Parry, block, dodge and the moment of safety
  after a hit are as they were. The levels' own vents and plasma (`PhysisHazard`) are not enemies and are unchanged;
  chill, shock, the throw, the drain and the light do no damage of their own.
- **Drops.** Each item an enemy would have dropped now appears half as often, rolled on its own
  (`BP_TrainingDrone.DroneDropOne`; the Battle Station's two pickups in `TakeHit`). With the numbers of 2026-11-09
  (above, "Finding things in the Center"): a level 1 enemy leaves a crystal one time in four (it was one in two), a
  level 5 leaves 2.7 pickups on average (5.4). The halving also covers a boss's drops and the drops every enemy gave
  while she was under 25 Divinity or 30% health: that net is now a crystal from every second kill on average. A
  Static lock or prism is a puzzle's object, not an enemy, and still always gives its crystal.
- **Run mode.** Left Ctrl, or a click of the left stick (L3), turns run mode on or off ("Run mode on", "Run mode
  off"). On, she moves at 1500 cm/s on the ground instead of 750 (390 while locked on, as before; swimming keeps its
  own speed), and her body's animation runs up to 1.6 times faster, so the feet keep up. The choice is kept with the
  settings (`PhysisSettings.sav`): it survives a death, a level change and a session.
  - *Pieces.* `/Game/Input/Actions/IA_Run` (new) in `IMC_Default`; `BP_Physis.PhysisRunToggle`, `RunMode`,
    `PhysisPaceTick` (the animation's rate); `PhysisLockTick` sets the speed; `BP_PhysisSave` keeps it. The pause
    menu's controls list has "Run on or off: Left Ctrl / L3". The 17 Steam Input configurations' description says
    "Left stick: move (click: run on or off)" (`Tools/steam/steam_input.py`, `CONTROLS`); their bindings did not need
    to change, since every template passes the stick's click on as the Xbox pad's.
- **In the water.** While she swims, and in the air after a jump out of the water (`BP_Physis.Afloat`), she can move,
  look, jump, choose on the ability wheel, pause, and read the map and the Logbook. Every other press (attacks, the
  sidearm and its reload, block, parry and dodge, Interact, Divinity Sense and the visor, every ability, the run
  toggle) does nothing but a note, "In the water she can only swim and jump", at most every four seconds. Entering
  the water ends a block, a held shot's charge and the visor. Twenty input events of `BP_Physis` begin with the check
  (`PhysisWetNote`).
  - *What it means in the levels.* Six levels have water to swim in. In five of them Play was asked, for everything
    used with a button near the water, whether she can stand within its reach without swimming (`tests/t_shore.py`:
    yes for all) and where the water can be left on foot (`t_beach.py`); Morrow's reservoir is ice until its story
    ends and holds nothing to use. Nothing on a main or side quest has to be done from the water:
    - *The Center:* the three marsh lanterns, the Causeway Stone and the Settle Shrine are used from ground where she
      wades (the deepest spot within reach of a lantern is 72 cm; all three were lit there with Interact, in order).
    - *The Conclave:* the buoys' anchors are shot from the shore (each 10 to 13 m from one); the lake has ways out
      all round, the island's included.
    - *The Grove:* the roofs are linked from the quay (41 m to the Tank's anchor: linked in Play). Burr's pin, like
      every relic, is taken by touch.
    - *Arche:* both Cistern spans are rewoven from the pier and from the first span (standing ground within reach
      of both; Reweave itself was not pressed there).
    - *Halcyon:* the Quarter's catwalks are read from the shore, then from the catwalks themselves (all 18 walked to
      the office stair, reading again on every fourth).
  - *What is lost* is the way straight back up after a fall: no link from the Grove's lake to a roof, no reading or
    reweaving from the water under a catwalk or a span. She swims to the shore and starts again (the Grove's nearest
    way out is 21 m from the quay, the Cisterns' 3 m from the pier's end, the Quarter's beside the first catwalk).
- **The main quest follows the green rays.** The HUD's MAIN QUEST panel and the pause menu's Main Quest page show the
  line of every lit story ray (`BP_DivinityRay`, Kind 3, open and not done), in the story's order: what the panel
  asks for is always where a green ray stands. Before, the panel showed `BP_Physis.Objective`, which any Still
  Point, fight or conversation overwrites, so it could lag behind the rays or run ahead of them (the mismatches
  noted under "Main story rays").
  - *Lines.* `QUESTS` in `Content/Python/physis_story_rays.py` gives each of the 152 steps of `STEPS` its line, in
    the game's own words (the lore's `QUEST_*` texts; in the Center its Still Points' and fights'). A step with
    stages shows the stage she is at (the temple: return the stones and settle the stair's thorns, then reach the
    Heartbloom, then take it). Steps "in any order" share a head line, the lore's sentence up to its colon, and
    each ray still lit adds its place under it ("Relight the three Spine Pylons:", "- on the Terraces", "- in the
    Foundry"). A ray the table does not know shows "Follow the green ray:" and its title.
  - *The place's own words.* `Objective` is written and saved exactly as before. While a ray is lit, what it says (a
    Still Point's hint, a fight's count, an encounter's next goal) is drawn under the main quest, smaller, unless it
    is itself a main-quest line, and only until the lit rays change: a place's hint is spent once the story moves
    on. With no story ray lit (the Battle Station, a level whose story is done) the panel shows `Objective` as it
    always did.
  - *Code.* `BP_Physis.PhysisStory` runs four times a second (a timer from `ReceiveBeginPlay`) and fills `StoryGoal`
    and `StoryNote` from three arrays the script writes out of `QUESTS` (`StoryKeys`, `StoryTokens`, `StoryTexts`). A
    row is found by the ray's `NeedToken` and `DoneToken`, so no level was touched. `BP_PhysisHUD.DrawObjective` draws
    the note; `ReceiveDrawHUD` and `DrawPauseMenu` choose the goal. After any change to `STEPS` or `QUESTS`, run the
    script's `quest` part again.
- **Script and backup.** `Tools/blueprint_logic/harder_run_swim_quest.py [balance] [run] [swim] [quest] [--dry]`
  makes all four changes in the open editor (not in Play) and skips what is already there.
  `Saved/Backup_2026-12-06_balance_run_water_quest/` holds the Blueprints, input assets, Steam Input files and
  scripts as they were, the Play tests (`tests/`, run with the engine's Python while the editor plays a level) and
  five screenshots (`shots/`).
- **Tested** in editor Play (no Blueprint errors in the log; the save slots and the settings file were restored).
  - *Damage:* unblocked hits take 1.5, also from the Center's enemies themselves; a blocked hit and a hit inside the
    moment of safety take nothing; a burning enemy's hit took 1.5 and then 0.75 three times, on three hits running.
  - *Drops:* 4,000 calls of `DroneDrop`, on an enemy of each of the five strengths with and without the
    low-Divinity net, left 5,599 pickups where the old rules give 11,322 (0.49; between 0.48 and 0.54 in each of
    the ten cases); all 283 mobile enemies of the Center, defeated one by one, left 200 (old rules: 402.6); a Static
    prism's roll gave its crystal 100 times in 100.
  - *Run:* both inputs toggle it; 750 and 1500 cm/s measured; still on after a level was loaded again.
  - *Water:* all 23 bindings of the 20 actions refused in the water and in the air after a water jump, with the
    note; jump, swimming, pause, map and Logbook work; the same keys act on land; in the levels, the lanterns, the
    Grove's link and Halcyon's reads were done with their real keys, on land and (refused) in the water.
  - *Main quest:* the panel's text equals the table's in every state tried in the Center (the start to the currents)
    and the Conclave (arrival to the way home, the pylons in any order); the table walked offline through all 14
    levels; each of the 152 story rays placed in the saved levels has its row.
- **Not tested or not done.** The main quest's panel was seen in Play in two of the 14 levels (the others by the
  table alone). Steam Input was not tried in the Steam client. Running doubles the reach of a running jump: no
  level was checked for a gap that should not be crossed that way. The weapon panel still shows the katana while
  she swims. Not in the Steam build until it is packaged again.
