# GingerbreadTrophy — "The Gingerbread Man" trophy (JRES 2026)

## Context
- Blend: `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Blender\GingerbreadTrophy.blend` (made by Qwen cards1 card 2)
- Current part: BOY v6 + BASE + PLAQUE ALL PRINT-READY (cards5 done 20:20, verified by Claude).
- Next (2026-12-16): White strips rebuilt + checked (`G:\Blender\blender-mcp\Projects\GingerbreadTrophy\HANDOFF.md`). User prints the 5 new White files; watch first layers on A1 / P1S, and the edge collars on girl A1 mini plate 2. Don't print the White files in `old\v1`.
- Before that: girl v6 print split DONE. User runs Qwen cards6 (`cards6\START.md`): seed -> plan (Qwen asks supports) -> optimize. Then verify FIXLOG + file times.
- Qwen: paste `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards1\START.md` into a NEW Qwen chat. Log `cards1\FIXLOG.md`.

## Goal (user 2026-12-14)
- Reuse the existing gingerbread (`STL\Pan_di_Zenzero_definitivo.3mf`, DAMA_Lab, MakerWorld) — no remodel.
- Black (eyes, mouth), red (bow, buttons), white (icing) = SEPARATE prints, glued onto the brown body.
- New base: squared like NPMixUp (`G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\build_base_v2.py` / `s55_base.py`: plinth + chamfer, tapered block, leaning front face with plaque pocket), foot indentations on top. Plaque printed separately.
- Look target: `Images\Trophy.jpg` (green base, cream plaque w/ red rim, green text "THE / GINGERBREAD MAN / JRES • 2026"). Gingerbread itself = `Images\STLImage.png` (bow + buttons red, eyes + mouth black, icing white).

## BOY BUILD (Claude 2026-12-14) — user: P1S, 0.4 nozzle, white = separate pieces in indents
- Joint (Concealed Assembly Joints): recessed inlay, glued (CA / PLA glue), no connector (small self-aligning pieces). Tier 1. Insertion straight back (+y). Clearance 0.15/side. Cutters = simple solids (prism & heightfield block), never the exterior; Manifold solver; all cutters joined, one boolean (Workflows notes).
- Black/red: smooth surface S under each slot (rays + Laplace re-fill of the old bump). Pocket = flat floor at deepest S + 0.8 (depth 1.0-1.4, bow 3.2 because the chest curves). Piece = flat back (prints back down, no supports), top follows the body 0.8 proud, bow knot +0.6.
- White icing: curved groove S + 0.8 deep along the traced wave (front half of each limb only; back ridge stays brown). Piece = shell 0.8 in + 0.6 proud, ~1.24 wide, prints standing on its cut ends -> supports, fragile: print 1 set first.
- Sizes (print): eyes 5.7 x 2.1, mouth 11.8 x 6.5 x 2.2, buttons 6.8 x 1.8-2.0, bow 17.4 x 9.0 x 4.2, icing arm 4.6 x 14.3, leg 16.2 x 8.1.
- Files: STL\Boy\ (assembled coords), STL\Boy\Seed\GB Boy {Bodies,Black,Red,White} x7.3mf (P1S bed, 12 mm gaps) -> optimize -> *_p1s_optimized.3mf. Renders `Renders\2026-12-14_review\boy_build_*.png`.
- DONE 2026-12-14: all 4 `STL\Boy\Seed\GB Boy * x7_p1s_optimized.3mf` RESULT: PASS (White re-run by Claude with support_top_z_distance 0.275). User: slices well; test-printing White first.
- BASE size render `Renders\2026-12-14_review\base_size_{front,oblique}.png`: 55 % = 82.9 x 28.1 x 14.7 (plaque 53 x 10.5), 70 % = 105.5 x 35.7 x 18.8 (plaque 67.5 x 13.3). Claude recommends 70 %. Waiting user pick + plaque text / colours / foot pockets / printer.
- v1 FLAWS found by user in Blender (2026-12-14): (1) bow: brown wedges of old bow left beside the slot at the knot (template pinched there; leftover 1.27 mm); (2) mouth: lip of old smile left above the slot centre (circular arc vs flatter smile; 0.53 mm) + flat vertical floor = tall top wall (face slopes 1.7 mm across mouth; bow slot 3.2 deep); (3) icing: white covers front half only, old brown ridge continues round the back + ragged side ends (leftover 1.1-1.2 mm).
- v2 FIX (scripts updated, tested in scratch, NOT yet run into the project): gb_svg traces each bump from a dense height-over-smooth-body map; bow = traced, mouth = traced only (level 0.25), eyes/buttons = circles grown to cover the trace (eyes r 3.67 -> 3.97 raw). gb_boy: floor = plane fitted to the face, >= 0.8 deep everywhere (depths now 0.8-1.0, bow 0.8-1.8), leftover check in CHECK line (<= 0.15). gb_seed lays the tilted backs flat. Result: CHECK parts 11 empty 0 bad_edges 0 clash_max 0.000 leftover_max 0.09 OK. Blend has collection Boy_v2 (v1 excluded).
- ALL 4 v1 print files are superseded (Black changed too: eyes + mouth). User: nothing printed yet, waits for all fixes.
- ICING v2 (user: option a, 2026-12-14): the old icing is 2 separate wavy strips per limb (front + back, short gaps at the sides) -> 8 white strips per boy, traced in each limb's own round coords (gb_ice_scan.py -> gb_ice_prep.py -> gb_boy.py). Groove 0.8 deep, strip 0.8 in + 0.6 proud (rounded edge), front strips go in along +y, back along -y (trap test: 0.03-0.08 mm3 when slid out 1 mm = slides straight in). White seed = 56 strips standing on their ends, supports.
- v2 chain result (scratch): CHECK parts 15 empty 0 bad_edges 0 clash_max 0.000 leftover_max 0.12 OK; BODY vol 26407.7 removed 1165.0. Blend: collection Boy_v2 (15 objects). Renders v2_*.png, ice_unwrapped.png.
- Joint record update: icing = curved inlay strips, glue, 0.15/side, insertion radial-ish along +-y per strip.
- v3 DOMES (user 2026-12-14: gum drops, all 4: bow, buttons, eyes, mouth): piece top = ORIGINAL bump surface, rim >= 0.4 (EDGE). Thick: eyes 2.82, mouth 2.16, buttons 4.06/4.16, bow 5.18. KNOT_UP dropped (original knot dome). Strips lightened (edges 0.6 mm, 2-3k tris; White plan 54 s). CHECK/BODY lines unchanged -> cards3 untouched.
- v4 (user: ledge round the domes looked like an outline): top = max(original bump, rounded skirt: local dome height rolled to 0.3 rim over 1.0 mm) -> dome to the edge. bow 5.19, buttons 4.07/4.20, eyes 2.92, mouth 2.18. Qwen cards3 card 5 ran 19:08 = v3 -> cards4 redoes Black + Red (Bodies + White from cards3 are final).
- v5 FINAL domes (user: v4 knot blobby): top = ORIGINAL bump grown out by DIL 0.36 (round grey dilation) to reach the outline, rim >= EDGE 0.3. Knot = round ball again. bow vol 438.513. Blend Boy_v2 = v5.
- cards3 DONE 19:11 (Bodies + White FINAL). Qwen misreport: Red optimized file stayed 17:50 (v1). cards4 (Black + Red redo, file-time check added) NOT yet run.

- USER 2026-12-14 ~19:40: channel round eyes/mouth + eye ledge again. Measured v5 STLs: gap = 0.15/side (eye 0.15, mouth 0.17 in section) = NPMixUp standard (tiles, globe 0.05+0.10, plaque). Flat shelf at rim (0.3-0.45 proud): eyes 0.44-0.76 wide, mouth 0.42, buttons 0.26-0.38, bow 0.14-0.26. Cause: eye/button circles grown past the bump > DIL 0.36.
- v6 FIX (user OK, gap stays 0.15): gb_boy.py adds a PARABOLIC dilation of the dome (peak kept, flank d^2/2R), R per piece = smallest that lifts every rim cell to >= EDGE (eye R 1.06/0.87, mouth 0.71, buttons 0.23/0.18, bow 0 = unchanged 438.513). Scratch: shelf <= 0.06, CHECK/BODY lines unchanged, clash 0. Renders `Renders\2026-12-14_ledge-fix\v5_*` vs `v6_*`. cards4 card 1 CHECK now also needs eye_L 58.132 + mouth 50.788. Blend Boy_v2 still = v5 (no Blender MCP this chat) -> re-import STL\Boy after cards4.

- cards4 DONE 19:30 (v6, verified by Claude from FIXLOG + files): Black 19:29, Red 19:30 optimized, PASS 0 WARN; volumes inside the 3MFs = v6 (eye 58.132/57.295, mouth 50.788, buttons 114.637/110.284, bow 438.513). Qwen chat summary misquoted numbers (body size, removed, object counts); FIXLOG correct. BOY PRINT-READY: 4 files `STL\Boy\Seed\GB Boy {Bodies,Black,Red,White} x7_p1s_optimized.3mf`.

## BASE + PLAQUE (user 2026-12-14 ~20:00): 55 % = NPMixUp55, 18 of each, no spares
- Base = NPMixUp55 base (build_base_v2 x 0.55), no backing slot, + 2 foot pockets 1.5 deep 0.15/side (outline = foot section union z 0..1.5 + 0.15), green. 82.9 x 28.05 x 14.74, nonmanifold 0. Boy sits 0.81 back (feet centred on top). Printer A1 0.4, 2 plates x 9, infill 6 % (NPMixUp55).
- Plaque = NPMixUp55 plate + frame as is (52.8 x 10.23, fits pocket, overlap 0) + text "THE GINGERBREAD MAN" / "JRES <snowflake> 2026" (user: 2 lines, same on all, no girl text), Arial Rounded Bold cap 2.80; snowflake = NPMixUp55 flake x0.664 (3.4 tall) +0.04/side (user OK in Blender). Cream / red frame / green text. A1 mini 0.2, 18 on 1 plate 2 x 9, ironing top.
- Chain: `python -I Scripts\gb_feet_2d.py` -> bx `Scripts\gb_base.py` (headless) -> `python -I Scripts\gb_plaque_flake.py` -> headless `Scripts\gb_plaque.py` -> live `python Projects\NPMixUp\Scripts\bx.py ...\gb_live.py` (loads v6 boy + base + plaque into the open blend, saves) -> Qwen cards5 (seed + optimize). Plans checked by Claude: base 0 questions, plaque 0 questions (10.0 mm WARNs = OK).

## GIRL BUILD v5 (Claude 2026-12-15, user: "torso up to the waist red + fluffy dress below the waist, not a shoe box")
- v4 slab REJECTED (backup `Work\gb_girl_v4_slab.py.bak`). v5 = body stays ONE original shape (no head/arm/leg split, no pegs).
- Red bodice = body inside a front-view outline through the whole depth: scoop neckline z 1.6 (x0) -> 3.6 (|x| 9.5), straps to the neck, curved armholes (|x| ~11.6-12.4) to the armpit, bottom z -17.5 (hidden in the skirt). Mesh-centred print coords.
- Skirt = ruffled bell, superellipse section centre y 0.75: waist z -14.8 half-axes 14.3 x 5.9 (inside the bodice = no ledge) -> hem z -23.3 (wave 0.45) 23.5 x 10.8, 13 folds amp 0.055, solid near the waist, shell 1.6 lower, rounded hem lip.
- White (2-colour): hem band t >= 0.76 (+0.3 proud), scalloped collar under the neckline, 2 buttons r 1.9 at z -4.2 / -9.6; TRIM_IN 0.4, proud 0.8.
- Parts touch, no overlap: Girl_Body (brown, 20633), Girl_Red_dress (7672), Girl_DressWhite_{hem,collar,button_1,button_2}, + eyes/mouth/bow/icing pieces as v4. CHECK parts 18 empty 0 bad_edges 0 clashes 0 OK.
- Fix: dress cleanup = fix_edges only (final_clean broke it: 10 bad edges); red - white hem (0.7 mm3 seam overlap).
- Renders `Renders\2026-12-14_girl-dress\girl5_{front,oblique,side,back,under}.png`. Faint streaks on the red chest = old bow/button erase (cosmetic, check in slicer/print).
- In blend (2026-12-15): collection Girl_v5 at x -95 (+ linked GB_Base/GB_Plaque copies), loaded by live `Scripts\gb_girl_live.py` (bx.py, re-run = refresh). Check render `Renders\2026-12-14_girl-dress\girl5_blend_boy_girl.png`.
- Jagged seam (user screenshot 2026-12-15) = SHADING artefact only (all-smooth across the 90 deg cut edges); flat render clean (`seam_L_flat.png` vs `seam_L_smooth.png`). Loader now smooth-by-angle 34 deg -> `seam_L_autosmooth.png` clean. No geometry change, Rebuild Jagged Surfaces not needed. Small real stepping on the collar side walls (0.12 grid) left.
- v5.1 (user: bow ghost under collar/buttons): chest erase (bow + 2 buttons) = biharmonic height-field fill (Rebuild Jagged Surfaces method, matrix-free CG in gb_girl.py `biharm_fill`, grid 0.2, outline +2.0 mm, slope continuous at the edge; 9989 cells, max 0.158 vs old fill). Eyes keep the old quadratic fill. CHECK OK, reloaded in blend. Renders `chest_v51_{front,low,side}.png`.
- v5.2 (user 2026-12-15): MOUTH thinner = new smile arc on the boy mouth centreline (R 4.95, +-67.8 deg, centre z 12.94), band 2.1 -> 1.3 (= eyes), synth dome 1.15, old mouth shaved (biharm fill). HEAD ICING (front only) = 1 white wavy strip (w 1.3, amp 0.45, wl 4.0) on an arc under the bow knot -> over the forehead -> right head edge (clipped to front-facing head - 1.2), groove follows the head + 0.8, strip 0.77 in + 0.6 proud; 17.9 x 9.1, eye clearance 2.1; stub left of the bow (3 mm2) dropped. CHECK parts 19 OK. Backups `Work\gb_girl_prep_v5.py.bak`, `Work\gb_girl_v51.py.bak`. Renders `head_v52_*.png`.
- v5.4 (user 2026-12-15): head icing LOWER + whole front: symmetric wavy arc (mid z 22.5, sag 3.5 over +-15, w 1.65 = half way to limb strips 2.0, amp 0.45, wl 4), lowest that keeps 1.0 from the eye slots (1.18), round ends inside the front head; 33.65 x 6.32, 1 piece. Icing computed BEFORE the bow; bow (same size 0.7) placed clear of it (pieces >= 0.35 apart, slots may meet: no 0.3 wall), BOW_MARGIN 1.2 -> 0.8 => bow centre (-8.0, 26.5) -> (-6.25, 27.75). (0.5 wall only fits with bow x0.65.) CHECK parts 19 OK. Renders `head_v54_*.png`.
- v5.5 FINAL LOOK (customer 2026-12-15): back to the v5.2 head icing (short strip bow knot -> right edge, square-clipped end, bow at (-8.0, 26.5), margin 1.2) but WIDER 1.3 -> 1.6 for the 0.4 nozzle (user pick 1 of: widen / test 1.3). gb_girl_prep.py switch ICE_MODE = "right" (v5.5) | "front" (v5.4). Strip 18.03 x 9.39, vol 42.8, eye clearance 1.96. CHECK parts 19 OK. Renders `head_v55_*.png`. Backup `Work\gb_girl_prep_v54.py.bak`. Not sliced yet: strip needs supports (curved back), print 1 test first.
- v6 PRINT SPLIT DONE (Claude 2026-12-15): gb_girl.py -> brown Head / Arm_L / Arm_R / Legs + red dress (core) + white hem ring + slotted white collar/2 buttons (prep parts, synth dome) + eyes/mouth/bow/icing. Pegs (assembled print orientation): dress -> UP into head (r 2.0 x 5), arms -> sideways into dress (r 1.75 x 4 at z -4.5, x 11.6), legs -> 2 UP into dress (r 2.0 x 4, x +-7.7, bodice bottom z -17.5); holes +0.15 radial +0.4 deep. CHECK parts 22 OK, peg_wall_out 0, slide_max 0 (straight assembly). Exploded renders `girl6_exploded_*.png`. Backup `Work\gb_girl_v55_2colour.py.bak`.
- Seed `Scripts\gb_seed_girl.py` -> `STL\Girl\Seed\GB Girl {Bodies 44, Dress 11, Hem 11, Black 33, Red 11, White 132 (2 plates)} x11.3mf`, P1S, no bbox overlaps. QWEN: paste `cards6\START.md` (card 1 seed, card 2 plan + ask user, card 3 run). Plans NOT run by Claude (stopped: credits).
- PRINT (user 2026-12-15: "same as the boy, each piece separate"): dress = own red print; body currently splits into 4 brown islands (head 67k verts, legs, arm_L, arm_R) -> NEXT: joints (pegs/glue faces as GIRL BUILD v2) for head/arms/legs onto the red dress core; white collar/buttons/hem as separate glued pieces (slots 0.15/side, >= 0.8 deep, not 2-colour); dress has a 4-vert speck island to drop. (a) body = one multi-colour P1S AMS print standing (brown/red/white, colour swaps per layer through the torso), or (b) split red dress from the body + glue (needs joint design).

## ▶▶ RESUME HERE NOW (2026-12-15, new chat) — newest, overrides the older resume block below
- Girl LOOK FINAL = v5.5 (customer): original torso red + ruffled skirt, thin mouth (1.3), head icing 1.6 wide bow knot -> right edge, bow at (-8.0, 26.5). In blend: collection Girl_v5 at x -95 (`Scripts\gb_girl_live.py` via bx.py reloads STL\Girl).
- PRINT = v6 split DONE + checked (see "v6 PRINT SPLIT" under GIRL BUILD v5): 22 parts, CHECK OK, peg walls 0, slide 0.
- Chain: `python -I Scripts\gb_girl_prep.py` -> blender -b -P `Scripts\gb_girl.py` -> `python -I Scripts\gb_seed_girl.py` -> optimize.
- QWEN cards6 RUNNING (user): card 1 DONE (6 seed files OK; FIXLOG pasted only 1 of 6 check lines - harmless, verified by Claude). Card 2 = plans (Bodies plan is slow, several min, background) -> Qwen asks supports -> card 3 runs optimize.
  Suggested answers: supports ON Bodies/Dress/Hem/White (White + support_top_z_distance 0.275), OFF Black/Red.
- NEXT for Claude: verify cards6\FIXLOG + `STL\Girl\Seed\*_p1s_optimized.3mf` times/RESULT lines (not Qwen's summary). Then user prints 1 girl set as test (pegs fit 0.15, thin white strips).

## ▶ RESUME HERE (new chat, 2026-12-15 ~00:10) [v4 below superseded by GIRL BUILD v5 above]
1. DONE + verified: Boy v6 (4 files `STL\Boy\Seed\GB Boy * x7_p1s_optimized.3mf`), Base `STL\Base\Seed\GB Base x18_a1_optimized.3mf`, Plaque `STL\Plaque\Seed\GB Plaque x18_a1mini_optimized.3mf` (all PASS).
2. GIRL = v4 IN PROGRESS (Claude). User rejected v1 apron, v2 block, v3 bell. v4 = dress art from the sanitizer-holder girl SVGs
   (`G:\gimp-mcp\Projects\SVG\GingerbreadGirl\Final\GingerbreadGirl`, ids in `Work\holder_svg\svg_ids.png`: R5 bodice, R6 skirt, R7 lower ruffle,
   W5 collar, W6/W7 buttons, W8 ruffle), LAYERED like the holder face, NO black lines (red + white, 2-colour P1S AMS).
   - Dress = separate torso; head, arms, legs (one piece) glue on with pegs (see GIRL BUILD v2 for cuts/pegs/leg cavity - unchanged).
   - v4 = flat cookie slab on the mapped art outline (bodice fills the neck/arm glue faces, skirt squashed to clear the leg icing, hem half-width 23.5),
     round edges 3.0 / joints 1.0 / hem square, art black lines -> grooves 0.4, lower ruffle recessed 0.6, white collar/buttons/ruffle +0.8 proud.
   - Chain: `python -I Scripts\gb_girl_prep.py` -> `blender -b --factory-startup -P Scripts\gb_girl.py [-- out_root]` (scratch test first, then project).
   - DONE ~00:40: v4 built INTO PROJECT, CHECK parts 21 empty 0 bad_edges 0 clashes 0 cavity_wall_out 0 joint_uncovered 0 OK. Dress 50.94 x 14.83 x 27.52.
     Fixes: body_rect at +-XA (arm faces), RECESS 0.4, hem band square to Z_HEM + 2.5, HEM_A 24.5. Renders `Renders\2026-12-14_girl-dress\girl_*.png`.
     NEXT: user reviews v4 renders -> if OK, write Qwen cards6 (below). Look ideas: bodice still a rectangle (arm glue faces); skirt top corners ledge under arms.
   - Known fixes in gb_girl.py: dress mesh -> no clean_mesh (merge breaks it), use triangulate + dissolve_degenerate 1e-4. `bsrc` / v3 skirt code removed.
   - Backups: `Work\gb_girl_v1_apron.py.bak`, `Work\gb_girl_v3_bell.py.bak`, `Work\gb_girl_prep_v2v3.py.bak`.
3. AFTER user OKs the girl: write Qwen cards6 (seed + optimize girl 3MFs, 11 each): Girl Head/Arms/Legs bodies (P1S, brown), Girl Black (2 happy eyes + mouth),
   Girl Red bow, Girl Dress (2-colour red + white, P1S AMS), White icing (= boy White strips). Then user runs Qwen.
- Renders this chat: `Renders\2026-12-14_girl-dress\`. No Blender MCP this chat; blend not updated with the girl yet.

## Piece nozzle (user 2026-12-14): wants 0.4 nozzle, not 0.2 (time). SVG sizes kept (current body size stays).
- Claude: 0.4 is fine for these shapes: thinnest = mouth band ~1.9 mm (~4 lines), no fine detail.
- TIME TEST 3MFs (flat 2.0 mm prisms, bow 2.6 at the knot, x7 sets, no gaps, plain 3MF, front-down): `STL\TimeTest\Boy pieces Black x7 TEST.3mf` (21: eyes + mouth), `...Red x7 TEST.3mf` (21: bow + 2 buttons). Layout checked: 0 overlaps, inside 180 plate. Script `Scripts\gb_pieces_test3mf.py` (headless). User slices 0.2 vs 0.4 -> times here.

## BOY PLAN (Claude 2026-12-14)
- No separate 'seal' step: mesh is already 1 closed shell. The slot boolean removes the old bump, because each SVG shape is grown 0.3 past the bump edge.
- Slot = SVG outline + 0.15/side (print scale), cut down to a floor that follows the surface at ~0.8 depth (cutter = prism of the outline minus the body offset inward by the depth). Smooth floor + walls straight from the SVG.
- Piece = same outline: FLAT FRONT (prints on the plate, no supports) + curved back = the slot floor. Stands ~0.8-1 proud. Chest curves ~3 mm across the bow -> a flat-back piece would rock; the curved back fixes it.
- ICING (superseded by BOY BUILD: user wants separate white pieces): wrists + ankles curve ~6 mm raw across the band (measured: arm front y -6.7 mid -> 0 at the ends; leg -7.2 -> -1.4). A flat white SVG piece can't sit there. Recommend: keep the icing ridges in the body and PAINT them white (X2D, 2nd nozzle, no purge). Alt: thin bent strips (fiddly, 72 pcs). ASK user.
- Order: SVGs (Qwen cards1) -> user OK -> gb_boy.py -> 3MF boy bodies (X2D) + piece plates (A1 mini 0.2) -> print 7 boys while the girl + dress gets fixed.

## DECISION (user 2026-12-14): details = SVG pieces
- Black (eyes, mouth), red (bow, buttons), white (icing) = drawn as SVG -> extruded into individual flat pieces, each printed separately.
- Gingerbread body prints WHOLE in brown. Pieces are placed on it in Blender only to cut glue slots (boolean: piece + 0.15/side gap pushed into the body) -> body gets a pocket per piece, piece glues in.
- SVG beats cutting the fused relief: clean outlines, flat tops + backs, easy to print. The old relief on the body is sanded off / removed where the slots go.
- SVG source: trace from the relief map / front render (`Renders\2026-12-14_review\relief_front_back.png`, `raw_front.png`), one path per piece, one file per colour.
- Icing as SVG = flat pieces, so FRONT only (the band in the mesh wraps round the limb). Flat front wave per wrist + ankle; the back of the band gets smoothed off or stays brown.

## GIRL VARIANT (user 2026-12-14) — 2 bodies: Boy + Girl
- Boy = as the STL: bow at the neck, 2 buttons.
- Girl = bow MOVED to the head, top-left of the head (VIEWER'S left = -X, user 2026-12-14). Head is curved there -> bow slot needs a flat seat (or tilt the bow to the head surface).
- Girl keeps the same 2 buttons, same x, moved up enough to fill the gap left by the neck bow (user).
- COUNT: 11 girls + 7 boys = 18 trophies.
- Girl body: neck bow relief removed (smooth chest), no slot there. Bow slot on the head, button slots at the new height.
- Same SVG pieces for both (same bow + buttons), only the slot positions change -> `gb_pieces.py` takes a layout per variant (boy / girl).
- DRESS OPTION (user asked 2026-12-14, ref `Images\GirlWithDress.gif`, not decided): red dress panel (bodice + flared skirt) + white trim (collar, hem wave, 2 buttons). Torso front is curved ~3-4 mm raw across +-15 -> flat panel won't sit. Plan: cut a FLAT seat into the girl's torso (plane ~y -3.5 raw) + pocket, panel ~3 raw thick, flat back, domed/bevel top, prints back-down no supports. Skirt flares past hips + bridges the leg gap (glued on torso only). Trim: 2nd colour in the same panel (X2D 2-colour) or separate white pieces. Replaces red buttons with white. Head icing / closed eyes from the ref = extra, ask.
- DRESS mockup (2026-12-14): `Renders\2026-12-14_review\mock_boy_girl_dress_front.png` + `_oblique.png` (boy | girl | girl+dress). Dress panel 3 raw thick on a flat seat y -4 raw, bevel 0.9; outline: neck z 1.8-3.5, bodice +-12.5 to waist z -11.5, skirt flares to +-25, scalloped hem z -33.5. White trim: wavy collar, hem wave z -31.3, 2 buttons r 2 at z -3.2 / -8.2. Red buttons dropped. Seen: flat panel reads like an apron from the side (2.3 mm edge); slight seat edge at shoulders. `Work\mockup_2026-12-14\rend4.py`.
- Plaque + base: same base for both (same feet); plaque text per variant if needed.

## Girl mockup (Claude 2026-12-14, cheap preview, NOT the build)
- Render `Renders\2026-12-14_review\mock_boy_girl_front.png` + `_oblique.png` (boy left, girl right). Flat SVG-style pieces (black/red/white) on the body; girl chest bumps smoothed (Blender Smooth modifier, weighted group).
- Girl layout used: bow = clean bow-tie (wings ±15.2 x ±6.4 raw, knot 3.4 x 3.0), scale 0.85, rot +35 deg, centre (-12, 36) raw (= viewer's left top of head). Buttons +8 mm raw up (centres z -14.1 / -3.9 instead of -22.3 / -11.8) -> top button sits where the bow was.
- Seen: bow left wing overhangs the head edge + flat wings float off the curved head (oblique) -> real build: smaller bow (~0.7) or move in, + flat seat in the slot. Icing waves in the mockup = drawn sine strips, not traced (front only).
- Files (temp, not the pipeline): `Work\mockup_2026-12-14\` (girl2/girl3 = outlines from relief, rend3.py = Blender render; need scratch npz -> rebuild from `Work\gb_mesh.npz`).

## Review — source mesh (Claude 2026-12-14)
- 3MF = 1 object, 1 part, 393,094 tris, 196,549 verts, ONE closed shell, no paint (extruder 1 only). Details are fused into the body (not separate shells) -> must be cut out by geometry.
- Raw size 71.15 W x 21.90 D x 90.55 H mm. Plate scale in the 3MF = 0.773 -> 55.0 x 16.9 x 70.0 (designer: "7 cm", 0.12 layers).
- Front = -Y. Relief map: `Renders\2026-12-14_review\relief_front_back.png`.
  - Front only: 2 eyes (round), mouth (arc), bow (2 wings + knot), 2 buttons. Raised ~1-2 mm (raw).
  - Icing: wavy band round each wrist (2) and each ankle (2), goes ALL the way round the limb (front + back). Thin (~1 mm wide raw). Hard as a separate print.
- Feet: flat bottom, 2 feet, footprint x ±22.8, y -5.5..+7.6 (raw), flat area 346 mm² raw (207 at 0.773). Good for pockets.
- NPMixUp55 base for scale: 82.9 x 28.05 x 14.7, plaque pocket 52.8 x 10.23 x 0.82. Feet at 70 mm tall = 35 x 10 -> fit on that top.

## Plan (draft, needs answers)
1. Setup (cards1, Qwen): raw STL + npz, blend `GB_Raw`, 4 renders. DONE when FIXLOG says so.
2. SVGs: 3 files (black / red / white), traced to match the body's front, in raw-mesh mm (front view, x = mesh x, y = mesh z).
3. Pieces + slots (Claude script, Qwen runs): extrude each SVG path -> flat piece (thickness TBD ~1.5-2), FLAT back, prints back-down, no supports. Body: remove old relief under each piece, place piece copy on the front surface, boolean out the slot (+0.15/side, depth ~0.8-1) -> body whole, brown, 1 print.
3b. Girl variant: same pieces, layout girl = bow top-left of head (flat seat), 2 buttons a bit higher, neck bow relief removed -> 2nd body `GB_Body_Girl`.
4. Base (Claude script, Qwen runs): NPMixUp55-style square base scaled to the figure; 2 foot pockets (foot section + 0.15/side, ~1.5 deep); plaque pocket in the leaning front face.
5. Plaque: separate (like NPMixUp name plates, A1 mini 0.2), 3 text lines.
6. 3MF plates via `3MF_Print_Optimize` workflow + checks, renders `Renders\<date>_<topic>\`.

## Open questions (user)
- Size: 70 mm tall (designer) or other? How many trophies?
- SVGs: who draws them (user / Claude traces from render)? Icing front-only OK?
- ANSWERED 2026-12-14: girl bow = VIEWER'S left (-X). Buttons up enough to fill the missing-bow gap. 18 trophies = 11 girls + 7 boys.
- Piece thickness + how far they stand out of the slot?
- Base colour green + plaque text exactly as Trophy.jpg ("THE / GINGERBREAD MAN / JRES • 2026")? Plaque cream w/ red rim, green letters?
- Printer: body X2D or A1 mini? Pieces on A1 mini 0.2?
- Cheeks (red, in Trophy.jpg) — add or skip (STL has none)?

## GIRL DECISIONS (user 2026-12-14 ~20:50)
- DRESS = YES, follows the body: curved red shell ~2 mm, back = torso surface, sits in a 0.8 pocket, prints curved side up (supports on hidden glue side only).
- Trim (collar wave, hem wave, 2 buttons) = 2-colour print on P1S + AMS (raised white, same object). No separate white trim pieces.
- Eyes = CLOSED HAPPY eyes (curved + lashes, ref `Images\GirlWithDress.gif`) -> new black pieces. No head icing.
- Bow = smaller ~0.7, moved in (no overhang), new red piece.
- Girl red buttons on body dropped (dress buttons are white).

## GIRL BUILD v1 (Claude 2026-12-14 ~21:30)
- Chain: `python -I Scripts\gb_girl_prep.py` -> headless `blender -b --factory-startup -P Scripts\gb_girl.py`. Out `STL\Girl\*.stl` (assembled coords), `Work\gb_girl_{shapes.json,parts.npz,report.json}`, renders `Renders\2026-12-14_girl-dress\girl_{front,oblique,side,exploded}.png`.
- Erase (old round eyes, neck bow, red buttons): front-sheet vertices moved onto S = quadratic fit on 2 mm ring + Laplace residual (keeps head curvature; also fills the 0.15 groove round the old eyes, eye erase = slot + 1.5). No boolean.
- Mouth = boy (vol 50.790). Happy eyes: arc R 3.4 raw, band 1.7 raw (1.31 print), 2 lashes 0.93 wide; synthetic round dome 0.3 rim -> 1.15; 7.5 x 3.13, depth 0.8-1.04.
- Bow = boy bow x0.7, rot 35, heights x0.8 (boy dome mapped), centre (-8.0, 26.5) print mesh-centred = furthest top-left inside front-facing head - 1.2; 11.72 x 10.53, thick 5.34, depth 0.8-1.59.
- Dress: back B = front surface (normal y < -0.5 hits, holes Laplace, 80 smooth passes) + 0.8; red T 2.2 (proud 1.4, edge 0.7 round R 0.7), 38.65 x 28.6, vol 1461.7. Pocket depth 0.41-1.29 (median 0.96), glue gap 0.15. White trim (collar wave, hem wave, 2 buttons) 0.4 into red + 0.6 proud, rounded; red = shell - white (0 overlap) -> 2-colour P1S AMS, prints back down, supports under the arch (glue side).
- Icing 8 strips = identical to boy (same geometry) -> White can print as boy White file.
- CHECK parts 18 empty 0 bad_edges 0 clash_max 0.000 trim_vs_red 0.000 OK. BODY vol 26007.6 removed 1565.1, nonmanifold 0.
- Print files TODO: Girl Bodies x11 (P1S), Girl Black x11 (2 happy eyes + mouth), Girl Red bow x11, Girl Dress x11 (2-colour red+white, P1S AMS), White icing x11 (= boy White).
- v1 REJECTED by user ("looks like an apron"). v1 script kept as `Work\gb_girl_v1_apron.py.bak`.

## GIRL BUILD v2 (user 2026-12-14 ~22:00: dress REPLACES the body torso, printed separately; head, arms, legs glue onto it)
- User picks: cookie-flat dress (same depth as body), legs = ONE piece (both legs), plain red back (trim front only).
- Cuts (raw): neck z 4.5, arm faces |x| 19 (arm box z -17.3..4.5), legs top z -26 (hem -29.9..-31.1, above the leg icing top -32.1). Torso of the body discarded.
- Dress = flat slab y -7.3..9.3 raw (+1.0 print each side) = 14.83 deep, outline bodice +-19 raw -> skirt +-27 raw, 3 scallops. Rounds: skirt sides R 3.0, neck/arm joint edges R 1.0 (joint faces still fully covered), shoulder corners r 1 raw, hem square (a round hem ate the leg cavity wall).
- Joints: flat glue faces + pegs into dress holes (+0.15 radial, +0.4 deep): head r 2.0 x 5, arms r 1.75 x 4, legs 2 pegs r 2.0 x 4 at x +-7.7. Legs top sits in a skirt cavity = hull of the legs between hem and z_t + 0.15 (34.96 x 12.33), walls >= 0.8 checked.
- Trim white 2-colour (collar wave, hem wave, 2 buttons) on the dress front, 0.4 in + 0.6 proud. Head keeps happy eyes + mouth + bow slots; icing slots on arms + legs (strips = boy White).
- Parts: Head 37.3x15.3x36.5, Arm_L/R 16.8x11.8x15.4, Legs 37.6x12.0x18.9, Dress 41.7x14.8x27.5 (vol 10862). CHECK parts 21 empty 0 bad_edges 0 clashes 0 cavity_wall_out 0 joint_uncovered 0 OK.
- Print (to decide in seed): dress on its back (supports in the leg cavity only), head back-down, arms flat, legs standing on feet.
- v2 REJECTED by user ("looks like a block"; wants body-shaped torso + skirt fanning out like the ref; fluffier 3D OK). User offered Tripo GLB / Qwen SVG: not used yet (fallback if v3 skirt shape still wrong).

## GIRL BUILD v3 (Claude 2026-12-14 ~23:30) - same cuts / pegs / legs cavity as v2, new dress shape
- Bodice = erased body offset +1.0 along normals, voxel remesh 0.15, smooth 20, cut to |x| < 19 raw (arms) and z -19..4.5 raw.
- Skirt = loft from the bodice waist section (z -19 raw, smoothed, +0.4 out = waist seam) to an oval hem (half-axes 24.5 x 12.5 print), ease t^0.7, 10 hem waves amp 0.9, hem z -30.3 raw. Union -> voxel remesh -> glue faces re-flattened.
- Dress 48.9 x 24.9 x 27.8, vol 11845. White trim raycast onto the curved front. Final dress clean = triangulate + dissolve_degenerate 1e-4 (clean_mesh merge broke it).
- CHECK parts 21 empty 0 bad_edges 0 clashes 0 cavity_wall_out 0 joint_uncovered 0 OK.
- v3 REJECTED by user ("still looks bad"); user: make the dress like the sanitizer-holder girl (`Projects\SanitizerHolder\GingerbreadGirl\v2`, SVGs `G:\gimp-mcp\Projects\SVG\GingerbreadGirl\Final\GingerbreadGirl`). User picks: LAYERED like the holder (flat, colour regions as raised layers), NO black lines (red + white only).
