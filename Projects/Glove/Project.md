# Glove — Bush League Baseball (BLB) glove ornament

## Context
- Blend: `Projects/Glove/Blender/GloveV2.blend`
- Current part: TBD
- Next: TBD


Started 2026-11-04. **Status: build started 2026-11-04.**

## V2 approach (current, 2026-11-06)
Replaces Option C ribbons + SVG/detection lace work below. Old sections = history only.

File: `Blender/GloveV2.blend`. User picks points around each lace on the glove; each lace gets cut out along that outline as one separate piece, then pasted back in place, so the seam = clean line to paint in Bambu Studio. One lace at a time, user reviews each.

No SVG, no auto detection, no guessing lace edges: user's points decide the outline.

Setup done:
- `Glove_Low`: working mesh. Decimated copy, 47.5k verts / 95k tris, built in Blender
- `baseball glove 3d model (1)`: original 951k verts, mesh unchanged, hidden, object scale 101.6
- Drift Low vs original: mean 0.007, max 0.05 mm (40k sampled verts). Verts stay dense on lace edges
- Size = real print size, 1 unit = 1 mm: 91.9 W x 37.5 D x 101.6 H. No scale down needed later
- Viewport clip 0.01 to 10000. Was start 1.0 on 1-unit glove = zoom cut. Wireframe overlay on

## V2 emblem pocket (2026-11-06)
Old V2 pocket: sloped walls, right wedge 3 mm wide, rim 2.5-4.2 above floor. Emblem 33 x 38 did not sit in it.
- Old pocket filled, recut plumb from emblem outline + 0.15, same rule as original build. Emblem not resized: 33 x 38 x 2.6, 0.61 gold kept, `STL/EmblemBlack.stl` + `EmblemGold.stl` unchanged
- Floor 2.5 below best-fit rim plane, tilted 1.4 deg x, 0.7 deg z to follow rim. Center x 1.24, z 36.07
- Gold top about 0.1 proud of rim average; rim varies -0.65 to +0.61 around that
- Blender: `Glove_Pocket` (from painted 3MF mesh) + seated `EmblemBlack`, `EmblemGold`. `Glove_Low` kept, hidden
- `STL/GloveV2_Pocket.3mf`: new pocket + all paint, test sliced OK. `GloveV2Test.3mf` untouched. Thumbnail stale
- Scale glove + emblem by same % if resized; gap 0.15 and gold 0.61 shrink with it
- Scripts: `v2_pocket_hm/fit/plan.py`, `v2_pocket_blender.py`, `v2_pocket_render.py`, `v2_pocket_3mf.py`. Renders: `Images/V2/`

## P2S print file (2026-11-06)
`STL/GloveV2_P2S_Optimized.3mf`, built by `Scripts/p2s_build.py` + plan `GloveV2_P2S_plan.json`.
- Plate 1: glove, painted, upright, Supertack, 0.16: 22h25, 352 g, 567 swaps
- Plate 2: `Emblem` one object, black part + gold part, Textured PEI, 0.2: 8 min, 3.4 g, 1 swap
- Filaments: 1 tan Matte, 2 black Basic, 3 gold Silk
- Non-manifold fix (2026-11-06): 2-tri stray flap at x -26.6, z 78 (world) removed by `Scripts/v2_fix_nonmanifold.py` -> `STL/GloveV2_P2S_Fixed.3mf`, 98244 tris, paint kept, plate 1 sliced OK. Same fix on `Glove_Pocket` in GloveV2.blend. Use Fixed, not Optimized

Ref:
- [Images/Baseball Glove Ornament Design Board.png](Images/Baseball%20Glove%20Ornament%20Design%20Board.png) — AI-made board: views, sizes, print tips (concept, dims are suggestions)
- [Images/Baseball Glove BLB Ornament.png](Images/Baseball%20Glove%20BLB%20Ornament.png) — hero shot w/ emblem on glove
- [Images/image-1872906647201986.webp](Images/image-1872906647201986.webp) — BLB shield art (black field, gold border, BLB, star)
- FrontView / BackView / LeftSide / RightSide .png — clean views
- [STL/baseball glove 3d model.stl](STL/baseball%20glove%203d%20model.stl) — AI-generated source mesh

Folders: `Blender/Glove.blend`, `STL/`, `Scripts/` (empty), `Images/`

## Decisions so far
| Topic | Decision |
|---|---|
| Height | 4" (101.6 mm) max, loop included |
| Depth | 20 mm (board said 14) |
| Width | 91.9 mm (STL proportional) |
| Split | **Yes**: front + back halves, side by side, cut faces down, glued |
| Laces | **Option A again for now**: user repainting single-body STLs. B-lite rejected: black outline wrong, jagged edges. Next try: rebuild laces as smooth ribbons (option C, step 1) |
| Webbing | Try real see-through gaps; check Bambu supports; can revert to solid |
| Gold stitching | Dropped as a color. Raised detail only |
| Emblem | Separate part, 33 × 38 mm. Shown seated on glove in Blender view |
| Back | Simpler + flatter, it's an ornament |
| Printer | P1S + AMS |
| Nozzle | 0.4 first; 0.2 if details need it |
| Colors | 3 (tan, black, silk gold PLA); 4th AMS slot free. Swappable |
| Emblem color | Raised silk gold over black, face up |

## Design board summary (concept only)
- 4.00" H × 3.25" W × 0.55" D (101.6 × 82.6 × 14 mm)
- Emblem pocket 1.50" × 1.50" (38.1 mm), recessed w/ small chamfer
- One-piece glove + separate emblem insert
- Colors: tan, black, gold
- 0.12–0.16 mm layer height; laces thick enough for durability

## Source STL findings
- Normalized to 1 unit tall, no real scale. Needs about ×101.6 for 4"
- At 4": 91.9 W × 37.5 D × 101.6 H mm; body depth about 31 mm
- 1.9M tris, 951k verts, one fused shell
- Minor defects: 4 boundary edges, 5 non-manifold edges, 2 degenerate tris
- Solid volume 106 cm³ = about 132 g PLA at 100% infill
- Laces fused into body, blobby up close
- Webbing solid: no see-through gaps. Back wrist opening = blind recess
- Pocket about 33 × 38 mm (estimated from render, not measured)
- Leather grain + fine stitching won't survive 0.4 nozzle. Laces, finger grooves, welting, pocket should

## Split into two halves — approved
Front + back printed side by side, cut faces down, then glued.

Pros:
- Each half has a flat base, so body needs little or no support
- Web gaps become straight-through openings: likely no supports there
- Detail faces up, nothing scarred by supports
- Back can be simple and use fewer colors
- Hollow possible if weight matters

Cons:
- Glue seam around rim. Hide it in the lace edge
- Needs alignment pins/sockets
- Front detail dome still shows layer steps

Loop: printed flat, in plane w/ layers = strong. Should be one solid piece on one half, not cut through.

## Build status (2026-11-04, first pass)
Done:
- `Scripts/heightmap.py`: STL -> front/back height maps, 0.1 mm grid (`hm.npz`)
- `Scripts/build.py`: bas-relief compress, web gaps, pocket, frame, loop, sockets (`maps.npz`). Params at top
- `Scripts/mesh.py`: maps -> watertight solids (writes `STL/*_raw.stl`, imported to Blender, decimated, then removed)
- Blender: collection `Glove_Build`, `GloveFront`, `GloveBack`. Source mesh hidden, unchanged
- `STL/GloveFront.stl`, `STL/GloveBack.stl`: cut face down, about 275k tris each, 0 non-manifold

Measured:
- Assembled 91.6 W x 18.3 D x 101.4 H mm
- Front 14 mm, back 5.9 mm, cut plane y=0
- Solid volume 64.5 cm3 = 80 g at 100%, down from 106 cm3
- Loop: front half only, 13.6 OD, 6.4 hole, 6 thick
- 2 web gaps, through both halves
- Pocket from SVG outline + 0.15 clearance, 2.2 deep, raised frame around it
- Dowels: 3 sockets each half, dia 2.2, depth 2.6. Use 1.75 filament, about 5 mm long
- Sockets at x,z (15.8,70.6), (-14.5,6.1), (-30.4,51.2)

Known limits:
- Height-field build: undercuts filled, side laces less rounded than source
- Low flange at some rim areas, lower right most visible

Next:
1. User paints `STL/GloveFront.stl` + `GloveBack.stl` in Bambu, checks supports, test print 0.4 nozzle
   Then option C step 1: smooth ribbon laces on traced paths, close-up review before body rebuild
   Emblem in Bambu: load EmblemBlack + EmblemGold together as one object, assign filaments
2. 0.2 nozzle only if laces/grooves come out mushy

## Laces (B-lite)
- `Scripts/laces.py`: hand-traced strokes (FRONT, BACK), snapped to edges by watershed -> `laces.npz`. Add/remove a lace here
- `Scripts/mesh.py`: tan body recessed under lace + black cap filling it. Cap 1.2 front, 0.8 back
- Front: 20 black pieces. Back: 14
- STLs: `GloveFront_Tan`, `GloveFront_Black`, `GloveBack_Tan`, `GloveBack_Black`. Each pair shares coordinates
- Rejected 2026-11-04. Parts kept in `STL/BLite/`, hidden in Blender
- One front dowel socket partly under a lace; tan/black overlap there is hidden and harmless

## Emblem
- Source: `SVG/BLB_Black.svg`, `SVG/BLB_Gold.svg` (from gimp-mcp BetterResolution/Glove/SVG), 33 x 38 mm, polygons
- `EmblemBlack`: full shield outline, 2.0 thick. `EmblemGold`: border, inner line, BLB, star, 0.6 on top
- Seated: floor y -2.13, black face -4.13 (0.2 below surround), gold top -4.73 (0.4 proud)
- Inner gold line about 0.6 wide = thinnest feature
- STLs face up, centered, share coordinates
- Rebuild: `build.py`, `mesh.py`, `laces.py` before `mesh.py`, then `blender_import.py`, `blender_emblem.py`, `blender_export.py` via `blender_send.py`

## 3MF: emblem merged (plate 2)
- `Scripts/merge_emblem_3mf.py`: EmblemGold -> part of EmblemBlack, one object `Emblem` (same pattern as SnoopyCandle Head). Black = filament 2, gold = 3
- Reads `STL/GloveOrnament.3mf`, writes `STL/GloveOrnament_EmblemMerged.3mf`. Original untouched
- Test slice, plate 2: 15 min, 3.9 g, 1 color swap at gold start, no supports
- Plate 1: user paints by hand (black lace parts removed from plate 1 in 10:48 save). Optimize after painting

## Print + color notes
- 4 AMS slots: tan, black, gold, + 1 spare. Interchangeable = swap filament per painted region
- Emblem separate = its colors can change w/o reprinting glove
- Painting 1.9M tris in Bambu is too heavy: decimate first (target TBD)
- Raised details: must be wide enough for nozzle; verify on test print
- 0.2 nozzle = longer print, more AMS purge time

## Option C roadmap (one fresh chat per step)
Start each chat with:
> Read Projects/Glove/Project.md, Option C roadmap. Do step N only, stop for my review when its "Done when" is met.

Setup each chat:
- Open `Blender/Glove.blend`, N panel > BlenderMCP > Connect
- If no Blender MCP tools: send code to port 9876 with `Scripts/blender_send.py`
- Check `bpy.data.filepath` first; save .blend at end
- Judge from close-up angled renders, not just straight-on views. Keep renders few
- Update this file at end of each step

Keep across all steps: 91.9 W x 20 D max x 101.6 H, front + back halves printed cut face down, pocket from `SVG/BLB_Gold.svg` outline + 0.15, emblem parts, loop on front half, 3 dowel sockets, 2 web gaps, laces with no undercuts.

**Step 0: paint test (user).** Paint `STL/GloveFront.stl` + `GloveBack.stl` in Bambu, check supports, note what looked good or bad.

**Step 1: smooth ribbon laces.**
- Fill lace areas out of height maps using `Scripts/laces.py` strokes, smooth into a clean temporary body
- Rebuild each lace as a real swept ribbon, rounded top, seated on the surface
- Do front top laces first; show close-up from same angle as rejected B-lite shot before doing the rest
- Done when: black edge = true lace edge, no teeth, user OKs close-up

Step 1 status (2026-11-04): pass 3, whole front laced, **awaiting user OK**. Not done: back laces (`Laces_Back.svg`), side SVGs unused.
- Pass 2 rejected on right dash row (too high, thin, spread) + left/bottom missing
- SVGs: `G:\gimp-mcp\Projects\BetterResolution\Glove\SVG\Laces\Final`. Fused silhouettes, so not used as outlines. `lace_warp.py` + `lace_mask.npz` now only widen the fill area
- `Scripts/ref_warp.py`: warps FrontView photo to body (pocket corners, X's, slit ends, loop) -> `ref_warp.npy` + mm grids. Trace here. Never pin the warp to guessed lace positions
- `Scripts/lace_paths.py`: TOP, RIGHT, LOWER centerlines + CREASE valleys for dash rows. Side wraps = rhythm from photo, not exact
- `Scripts/clean_body.py`: strokes + mask filled, right flank low-passed, creases cut, overshoot rolled off above 10.5 -> `maps_clean.npz`, `STL/Glove*_Clean_raw.stl`
- `Scripts/ribbons.py`: control points pulled 1 mm inside outline, width from photo (1-1.15 x traced), height 0.36 x width (0.55-1.2), plumb walls, 0.5 embedded, over laces arch +0.55 -> `STL/Ribbons_Front_raw.stl`
- `Scripts/blender_ribbons.py`: imports, renders. Blender: `GloveFront_Clean`, `GloveBack_Clean`, `Ribbons_Front`; old parts hidden
- Top 13.6 on front + back 5.9 = under 19.6. Thinnest: Loop_tab 1.2, X3_rim 1.5, Index_arc 1.6
- Thumb hollow (user flagged, ~1.4 deep at x -33.5, z 45): `HOLLOW` ellipse + `fair()` in `clean_body.py`, one biharmonic block, top stops at z 53 to clear upper nub. Took out ridge at z 38 + lower nub too, thumb up to 1.9 lower there. Soft crease at block bottom sits under W1
- `Index_strip` (user 2026-11-06, set from FrontView + picked verts): straight at x -10.5, z 80.8 to 60.5, parallel to opening. Old ridge flattened by `STRIP` block, bump rebuilt clean by `BED` in `lace_paths.py` (1.2 high, half width 2), awaiting review
- `Index_arc` rerouted up rim into ring (user 2026-11-06), start hidden inside `Index_a`; `Index_strip` ends hidden inside `Index_b`. `over` in lace_paths is now an arch multiplier (`Index_a/b` = 2.5), `BED` runs to z 85 under both. `FILL` keeps old arc spot filled. 2-point paths give no crossing samples, use 3+ points
- Known: 1 small nub on thumb from fill (-33, 56); thumb detail flattened. `GloveFront.stl`, `GloveBack.stl`, 3MFs untouched. Renders: `Images/Step1/`

**Decision point:** if laces on smoothed body look right, skip to step 5 with that body.

**Step 2: body, palm + fingers (front).**
- Model clean surfaces for palm, 4 fingers, finger grooves; use height maps for layout only
- Done when: zebra check clean, reads as soft leather, not stiff

**Step 3: thumb, web, heel, rim (front).**
- Add thumb, web rails + 2 gaps, heel, welting; blend into step 2
- Add raised stitching where 0.4 nozzle can hold it
- Done when: full front OK from front + angled views

**Step 4: back half.**
- Low-relief finger seams, wrist opening, X laces; same outline as front
- Done when: outlines match, depth total <= 20

**Step 5: assemble.**
- Fit step 1 laces to final body, cut pocket, seat emblem, add loop, sockets, gaps
- Done when: all parts watertight, emblem fits, total size in limits

**Step 6: export + test print.**
- Export tan/black pairs cut face down; check supports and color swaps in Bambu; test emblem + pocket fit, then full print
- Done when: printed ornament OK. Decide 0.4 vs 0.2 nozzle

## Split + biscuits print file (2026-12-02)
User: upright glove scarred a lot → split in half, flat on bed, biscuits (not pins).
- Source `STL/GloveV2_P1S_Final.3mf` (unpainted tan, emblem plate 2), untouched
- Cut plane y=4.6 (min overhang; loop y -2.3..4.2 stays whole on front)
- `HalfA` front (pocket + loop) 91.9×101.4×23.3; `HalfB` back 88.8×89.4×14.1; both cut face down, watertight
- 3 biscuits 20×8×2 (separate, flat). Slots 20.4×2.4×4.25 per half (0.2/side, 0.5 glue gap), angles 0/60/120 at x,z (5,-37) (11,8) (-31,-13), ≥1.5 wall behind
- Overhang: upright 2230 mm² → A 1071, B 322 (incl. slot bridges)
- `STL/Split/GloveV2_P1S_Split.3mf`: P1S, 0.12, plate 1 halves + biscuits, plate 2 emblem ironed. Supports: A on (tree, build plate only), B + biscuits off. PASS
- Scripts: `Scripts/split/build2.py` (cut + slots + biscuits), `prev.py`, `slots.py`. Previews `Images/halves.png`, `Images/slots.png`
