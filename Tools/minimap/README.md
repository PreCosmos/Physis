# The minimap

Asked for on 2026-12-03: "We need a mini map at the lower left side of the screen that is zoomed in where Physis is and
follows her."

## What the player sees

In the lower left corner, under the main quest and level with the weapon panel on the right, a square map 300u across
(u = screen height / 1080: 300 pixels at 1080p), 24u from the left edge and 40u from the bottom:

- the level's map, north up and east right like the pause menu's map, zoomed to **147 m across** (8% of the map's
  1840 m) and centred on Physis; near the map's edges the view stops and she moves off the middle instead;
- her arrow (white with a dark edge), turned to where she faces;
- the pause map's marks inside the view: Still Points (white once used), Divinity Rays by kind (puzzle gold, sealed
  vault violet, cache light blue; red and cyan in the Conclave, as on its pause map), grey once solved;
- the **green story rays** that are lit, on the minimap's edge in their direction when they are further than the view
  (several at once when a step can be done in any order);
- a dark border, a thin gold frame and an "N" above it.

It is not drawn during cinematics, while the pause menu is open, during a conversation (the conversation panel covers
that corner on narrower screens), or in the Battle Station, which has no map art (its pause map says "There is no map
of this place yet").

## Pieces

| Piece | Where |
| --- | --- |
| Art | `Art/UI/Minimap/T_UI_MiniMap<Level>.png`, 4096 pixels: each level's pause-map script (`Tools/build_physis_<level>_map.py`) run again at 4096 by `Tools/minimap/build_minimap_art.py` (the pause maps in `Art/UI/T_UI_Map<Level>.png` are left as they are); her arrow `T_UI_MiniArrow.png` (256 pixels, `--arrow`) |
| Textures | `/Game/UI/Minimap/` by `Tools/minimap/minimap_ue.py` (editor Python, `Saved/AuditTools/ue.py py`): the maps BC7, UI group, no mipmaps, never streamed (16 MB each in memory, one at a time); the arrow uncompressed. `/Game/UI` is in `DirectoriesToAlwaysCook`, so the maps are cooked although only a path refers to them |
| Drawing | `BP_PhysisHUD.DrawMinimap(SizeX, SizeY)` by `Tools/minimap/minimap_hud.py fn`; variables `MiniArt` (the loaded map), `MiniTried`, `MiniConclave` |
| Hooks | `ReceiveBeginPlay` calls `DrawMinimap 0 0`, which only loads the open level's map (`minimap_hud.py preload`); `ReceiveDrawHUD` calls `DrawMinimap` after `DrawCombat`, in the branch that is not the cinema (`minimap_hud.py hook`) |

The level's map is found by name: `GetCurrentLevelName` without the `L_` (`L_CenterOfTheUniverse` is `Center`), if
it is one of the 14 in `minimap_hud.LEVELS`, loaded once with `LoadAsset_Blocking` while the level starts. Positions
use the pause map's frame (`center_overrides.MAP_HALF`, 92000 cm from the middle to each edge): u = (Y + 92000) /
184000, v = (92000 - X) / 184000.

## Changing it

- **Zoom, size, place:** `WINDOW`, `SIDE`, `LEFT`, `BOTTOM` at the top of `minimap_hud.py`, then `minimap_hud.py fn`.
- **BP_PhysisHUD takes one DSL write per editor launch:** launch the editor (`Saved/AuditTools/relaunch.sh MAP`), run
  one part, relaunch before the next. Each part compiles and saves; `hook` and `preload` do nothing when their call
  is already in the event graph. `minimap_hud.py fn --dry` prints the graph instead.
- **A level's map redrawn:** `build_minimap_art.py <Level>`, then `minimap_ue.py` (it re-imports all of them).
- **A new level:** its pause-map script first; its name in `LEVELS` of all three scripts; then
  `build_minimap_art.py <Level>`, `minimap_ue.py` and `minimap_hud.py fn`.
- **A new kind of mark:** add a loop like the Still Points' in `draw_minimap()`; marks are drawn only inside the view
  (8u in from the frame) except the story rays.

## Tested (2026-12-03, editor Play)

Hesper, the Conclave, the Center, the Threshold and Mneme: the map, her arrow (turned east, it points right), the
marks where the level has them (a puzzle ray 25 m north-east and a cache 47 m north of her where they should be), lit
story rays on the edge in their direction, hidden with the pause menu open and in a conversation, the map already
loaded when play begins (`MiniTried`, `MiniArt` read on the HUD), no warnings in the log. The Battle Station starts
with its cinematic and has no minimap. The save slots were restored afterwards.

## Released

Packaged (Linux and Windows) and uploaded to Steam on 2026-12-04 as BuildID 27136613, with the green main-story rays.
Each depot changed only its game packages: Linux 252 MB, Windows 242 MB (the 14 maps are 16 MB each before the pak's
compression; BC1 would halve them, with some loss on the maps' fine edges).

## Not done

- The Battle Station has no map art, so no minimap there (and no pause map either).
- On 4:3 or 5:4 screens a long arrival or tutorial text in the bottom middle can cover the minimap's right side while
  it shows (it is drawn on top); at 16:9 and 16:10 they do not meet.
