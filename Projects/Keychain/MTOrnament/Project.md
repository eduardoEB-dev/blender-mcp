# MTOrnament v2 — ornament from separate Tripo pieces

## Context
- Blend: `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\MTOrnament v2.blend` (headless, ~445 MB; Blender not needed open, scripts run via `v2\Scripts\hl.py`)
- Current part: Base + Bow DONE (2026-12-14). USER HAND-FIXED the paint in Bambu + saved over both 3MFs, slots = Bambu PLA Silk Gold + Silk Neon City -> these files are MASTER: never re-run seed/s55_run onto them (write new names if a rebuild is needed). Was: print files: `v2\Print\MTOrnament v2 Base X2D.3mf` (2h34, PASS) + `v2\Print\MTOrnament v2 Bow X2D.3mf` (0h56, PASS). Waiting: user OK on THIN WARNs (Base gold 20 %, Bow gold 38 % / navy 32 %; line pictures `v2\Print\Work\*_lines.png` look solid).
- Next (2026-12-14): pieces in Tripo file-date order: Base, Bow, School, NameRibbonBottom DONE -> RedRibbonSwag -> Nutcracker -> Ballerina. Open: School thin arms (user said ok, built as-is), School text 'Universe Dance School' + name text 'Athaliah' on NameRibbonBottom (fonts from user), then piece 3MFs (NEW names; master hand-paint 3MFs = paint source). Base 3MF only at the END (all pockets). 'Bow trimmed' 3MF needs re-export (old paint).

## Approach (user 2026-12-14)
- Like NPMixUp: user gives one Tripo GLB per piece -> each piece placed on the base ("coin"), printed separately, glued.
- Size: base disc 100 mm wide (113.5 tall incl. loop).
- Attach: shallow pocket in base per piece (outline + clearance), glue.
- Colours: back + ALL blue/navy parts = Bambu PLA Silk "Neon City". Gold = gold.
- Qwen: import / reduce / colour / 3MF runs (card format, scripts by Claude). Claude: geometry, pockets, placement.
- Ref image: `v1\Images\Ornament.jpg`. Piece images: `v2\Images\`. GLBs: `v2\TripoFiles\<Piece>\`.

## Pieces
| Piece | GLB | Object | Status |
|---|---|---|---|
| Base | `TripoFiles\OrnamentBase\OrnamentBase.glb` | `Base` -> `Base_Print` | 3MF PASS, 100 x 113.5 x 5.97, bow pocket |
| Bow | `TripoFiles\TopBow\TopBow.glb` | `Bow` -> `Bow_Print` | 3MF PASS, 61 x 27.6 x 6.0 |
| School emblem | `TripoFiles\SchoolRibbon\SchoolRibbon.glb` (= emblem, NOT blue Ribbon-Clean.png) | `School` -> `School_Print` | 3MF PASS 1h08, 64 x 20.1 x 4.5, no text yet |
| Bow trimmed | same as Bow | `Bow_Print` (trimmed 127 mm2 under School) | `v2\Print\MTOrnament v2 Bow trimmed X2D.3mf` 0h56 PASS |
| Name ribbon | `TripoFiles\NameRibbonBottom\NameRibbonBottom.glb` (= blue Ribbon-Clean.png) | `NameRibbonBottom` -> `NameRibbonBottom_Print` | `v2\Print\MTOrnament v2 Name Ribbon X2D.3mf` 0h51 PASS (THIN WARN gold 23 %, navy 5 %), USER fixed colours 2026-12-14 = MASTER, synced into Blender (paint_from_3mf); name text later -> re-export NEW name |
| Waiting | RedRibbonSwag, Nutcracker, Ballerina GLBs (order = file date) | - | - |

## Findings (2026-12-14)
- Base = bent shell: front navy domes ~2.5 mm forward at centre, back concave ~1.8 mm; rim front/back y -2.93/+2.93 (6.08 thick). Navy face has ripples + small "|||" artifact at centre.
- Bow = full 3D (back mirror of front), y -9..9 (18 deep). Cut at mid = 9 mm front half.
- Mock placement `v2\Scripts\place.json` (object transforms, meshes stay home): Bow loc (110, -4, 80.5) -> top centre, knot under the loop, from ref image.

## Scripts (`v2\Scripts\`, run `python -I hl.py "<blend>" <script> [args]`)
- `hl.py` headless runner (prints `@@` lines, exit 1 on error).
- `import_tripo.py <glb> <Obj> <width_mm> <x_off>` (new blend if missing; mm, front -y, bottom z0).
- `render_views.py <out_dir> <Obj1,Obj2> [front,side,oblique,back,top] [tag]` Workbench texture.
- `place_mock.py` (+ `mock_run.py`) apply place.json + render mock.
- Renders: `Renders\2026-12-14_v2-import\`.

## Print pieces (2026-12-14) — user decisions: flat back + flat field, base ~6 mm, bow front half squashed to 6 mm, mock placement OK
- Method = relief heightfield (`relief_hf.py <Piece>`, config `hf.json`): raycast Tripo front -> solid piece, flat back, outline snapped to the true silhouette, colours from the Tripo texture (gold if R-B > 0.1, 5 px majority). Tripo src objects kept hidden.
- Base: field flat at y -1.93 (rim top -2.93 = 1 mm proud), back flat y 2.95, rim inner r 46.78; back 0.8 mm band of side wall = NeonCity, rest of rim/loop gold. Pockets: per piece in `hf.json` Base.pockets (depth 1.0 below field, clearance 0.15); base build sets the piece's loc y so its back sits on the pocket floor (place.json).
- Bow: back plane = deepest front point, depth 13.97 -> 6.0, gamma 0.7 (tails were flat 1.2 mm stickers at gamma 1), min 1.2. Seats 1 mm in field / 2 mm in rim, 5 mm proud.
- ORDER: pieces first, Base LAST (needs `Work\<Piece>_hf.npz`). Every new piece: rebuild Base.
- Print chain: `hl.py <blend> print_dump.py Base_Print,Bow_Print` -> `python -I flat_reduce.py Base_Print Bow_Print` (lossless: flat areas re-triangulated from their outline; 3.19M -> 173k, 630k -> 319k, 0 nonmanifold) -> `seed_3mf.py <Obj> <seed.3mf>` -> NPMixUp `s55_run.py <seed> <final> X2D 0.4 -` with env `SILK1="@BBL X2D 0.4 nozzle"` (slot 1 = Silk Neon City, Textured PEI) + `S55TMP=<temp>`.
- Slots: 1 NeonCity (core, Silk), 2 Gold (PLA Basic). Prints face up, back on bed.
- DON'T: Blender Decimate DISSOLVE on these meshes (>10 min, killed). Don't kill blender.exe by name (user's Blender) — only own PID.
- Renders `Renders\2026-12-14_v2-import\` (hf_*, g07_* = current).
- PAINT FIX (user 2026-12-14 Bambu screenshots: comb / jagged gold on rim inner wall + bow loop insides): cause = steep wall slivers coloured by corner majority. Now steep tris (|ny| < 0.7) take the colour of their front-most corner (raised part owns its walls), Base flat field always NeonCity, Bow majority 9. Files rebuilt, PASS. Zoom renders `zoomL_*`, `zoomRim_*`. If still not clean: user SVG of the gold parts -> colour from SVG instead of texture.
- USER 2026-12-14: still saw jagged gold (rim top streaks near the bow pocket, blue lines where the pocket cuts the rim) after the steep-wall fix -> fixed paint by hand in Bambu, "we are good". Next pieces: expect the same -> consider SVG of gold parts for clean borders; pocket edges should be painted gold (not NeonCity) where they cut the rim.
- Filaments (user): BOTH silk: slot 1 Silk Neon City, slot 2 Silk Gold. s55_run SILK1 only makes slot 1 silk -> set slot 2 Silk Gold in Bambu (or fix the script) for new pieces.

## School emblem (2026-12-14) — user: use emblem GLB, no text now, trim bow tails, silk white/red/gold/neon city
- Placement: loc (200, -1.15, 74) (home x -200), 64 wide, arch top z 94, centre x 0. Depth src 2.98 -> 4.5. Seats in base pocket floor y -0.93.
- Colour: `palette` k-means (White, Gold, Red, NeonCity; slot 1 = White core). Rules in hf.json: `main_only` White (largest area only = panel), `box` NeonCity = dancer zone, Red = outer 30 % each side (red centre is orange-ish -> matched dark gold on the frame), `edge_px` 4 (outline band copies colour from inside), `smooth` White 1.5 mm (wrinkles, max 0.25 mm move; points standing > 0.25 above = frame highlight -> `raised_to` Gold).
- Bow: `trim` by School footprint + 0.15 -> order School, Bow, Base. Old relief_hf backup `Work\relief_hf_v1_backup.py`.
- File `v2\Print\MTOrnament v2 School X2D.3mf` slots 1 White, 2 Gold, 3 Red, 4 NeonCity (only slot 1 auto silk). THIN WARNs: red 55 %, gold 36 %, navy dancer 41 % (9 mm2). Renders `Renders\2026-12-14_school-ribbon\` (v3_*, asm_*).

## Paint sync + dancer erase (2026-12-14 eve)
- User hand paint copied INTO Blender: `paint_from_3mf.py <Obj> <3mf>` (decodes Bambu brush paint, places 3MF by exact vertex-match vote, nearest-surface per face, skips faces w/ attr keep_paint). Done: School_Print <- School 3MF, Bow_Print (trimmed) <- `Bow X2D.3mf`, Base_Print <- `Base X2D.3mf` (School pocket area keeps build paint).
- ORDER RULE: any relief_hf rebuild wipes the hand paint -> re-run paint_from_3mf for that piece after it.
- School: ballerina + stars removed (hf.json School.erase: box 0.35-0.65 x, 0.45-1 z; islands + all NeonCity in box -> White panel quadratic fit, keep_paint faces). Will come back as SVG parts.
- Renders `Renders\2026-12-14_paint-sync\` (asm_*, bow_*, erase3*).

## School SVG inlay (2026-12-14)
- SVGs `v2\Images\SVG\Final\Ornament\Ornament_Navy.svg` + `Ornament_Gold.svg` (16.22 mm canvas, approved v3).
- `hf.json` School.inlay: layers NeonCity/Gold, mm_per_unit 0.103974, cx null (= piece centre), z_mid 14.94 (0.5 below Tripo spot: hand hit the frame), height 0.6 mm raised after depth squash, keep_grow 1.0 (keep_paint margin: old 3MF hand paint had navy on frame nub above hand).
- relief_hf.py: inlay = even-odd raster on grid, edge verts snapped to SVG outline; PROBE=1 env prints erased island bboxes + exits.
- Build: relief_hf School -> paint_from_3mf School_Print `Print\MTOrnament v2 School X2D.3mf`. Mask/outline unchanged -> Bow/Base no rebuild.
- Thin (< 0.42 mm): navy 13 % (both arms, ankles), gold 10 % (star tips). Picture `Renders\2026-12-14_school-banner-svg\thin_lines.png`. Renders same folder (zoom3_* = current).
- Backups: `Work\hf_backup_pre_inlay.json`, `Work\pre_inlay_backup.blend`.

## Name ribbon (2026-12-14)
- Ref image scale: `v1\Images\Ornament.jpg` 0.1068 mm/px (disc px 11..947 = 100 mm, loop top py 6 = z 113.5): x = (px - 479) * 0.1068, z = 113.5 - (py - 6) * 0.1068.
- Import 81 wide at home x -300 (src 27 mm deep, centre band = closed loop -> front relief). hf.json: depth 5.0, gamma 0.7, min 1.2, maj 9, 2 colours (NeonCity/Gold by texture).
- place.json loc (300, -1.9061, 13.6). Base pocket added -> Base rebuilt + paint_from_3mf Base (pocket keeps build paint: too far).
- Not in any GLB: crown + laurels under the ribbon (ref image). Renders `Renders\2026-12-14_name-ribbon\` (hf1_*, asm_*).
