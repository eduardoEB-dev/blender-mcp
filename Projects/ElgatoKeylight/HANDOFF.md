# ElgatoKeylight — HANDOFF

## ▶ RESUME HERE (2026-12-22) — full ring v1 built, user to print TR+TL first
STATUS: user stepped away 2026-12-22, NOT printed yet. Print TR + TL first (= full top side, ~48 g), then BL + BR if OK. Nothing to do until print result. Re-run build: `"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b --factory-startup -P Scripts\ring_v1.py -- <STL\Ring_v1> <Blender\Ring_v1.blend> <Renders\2026-12-22_tooth-slope>` (abs paths). Previews render grey (materials not showing) — cosmetic only.
If slope wrong: change `SLOPE` (deg) / `K` (straight mm) in `Scripts\ring_v1.py`.
Built `Scripts\ring_v1.py` → `STL\Ring_v1\Ring_v1_{TR,TL,BL,BR}.stl`, `Blender\Ring_v1.blend`, renders `Renders\2026-12-22_tooth-slope\` (S1 section, R1-R3).
- Same as coupon v2 (R57, teeth/tabs/phases) mirrored to 4 quadrants, split at side mids (mount blocks).
- NEW sleeve: straight 9.5 (6/16") from front, then slopes inward 12° (all 4 sides; user confirmed via S1). 12° = guess between taper 9° and photo ~15°.
- Joints: in-plane dovetail in face plate (neck 5, head 8, len 6, clr 0.15), push together along z, glue. TR/BL = tongue top/bottom, TL/BR = tongue sides. Overlap check 0 mm3.
- Pieces 185x130 / 179x136 x16.5, manifold, 18.5 cm3 each. Print plate down, PETG, no supports.
- Boolean note: EXACT solver drops body on coplanar faces → script uses MANIFOLD.
- Grid = separate insert later (ring stays).
Ask user: dovetail fit? side slope hugs light? teeth click all round? one long side span OK?

## (prev) coupon v2 RESULT: R57 good
v2 result (photos `C:\Users\eduar\OneDrive\Pictures\Screenshots\Screenshot 2026-12-22 084924.png`, `085300.png`): corner "looks better / getting closer" → keep R57. Teeth: 90° face OK for first 2.5/16" (~4 mm), user wants profile to angle/drop after that (red line in 085300) → confirmed = sleeve slopes inward after 6/16", all 4 sides (done in ring v1).
Plan proposed: full ring v1 as 4 corner pieces; print 2 pieces (one long side + dovetail) first.

### (prev) coupon v2 printing
Status: user printing `STL\RingCoupon_v2\CornerCoupon_v2.stl` (R57, else identical to v1: same teeth IDs/positions, PETG, plate down, no supports). Built by `Scripts\corner_coupon_v2.py` → `Blender\CornerCoupon_v2.blend`, render `Renders\2026-12-22_coupon-measure\R1_corner_coupon_v2.png`. 168x118x16.5, manifold.
Ask user: black strip under plate gone/even on both legs? Corner curve matches? Teeth still click?
Then → full ring v1 (R from v2 result, teeth as coupon, 4 corners + dovetails, grid stack seat).

### Coupon v1 RESULT (2026-12-22)
- Teeth: all worked perfectly → keep tab/tooth design + phases.
- Wobble: little/none.
- Corner: coupon rides "too far upwards" (photos `C:\Users\eduar\OneDrive\Pictures\Screenshots\Screenshot 2026-12-21 235945.png`, `...2026-12-22 000022/000051/000225.png`): top leg end sits ~2 mm+ high, black bezel strip visible under plate. Read: R68 too big → arc pushes coupon out. Fix rule: one leg flush, gap g on other leg → new R = 68 − g. Both legs off g each → R = 68 − 3.4·g.
- User strip (diagram `Renders\2026-12-22_coupon-measure\M1_gap_to_measure.png`): 3/16" widest → 1/16" narrowest (~4.8→1.6), varies along leg.
- User's ref brackets `STL\bracket1.stl` / `bracket2.stl` (C-halves, corner R "perfect", spans too small): bracket1 arc R inner 32.3 / outer 39.6 (z0) / 35.4 (ztop); bracket2 inner 34.6 / outer 41.4. Outer span ~221 vs light 252.4 → outer contour sits ~15.6 inside light outline (= bezel 15.9) → concentric light outer R ≈ 39.6-41.4 + 15.6 ≈ **55-57**. Coupon math (both legs off, avg 3.2) → 68 − 3.4·3.2 ≈ 57. Agree → use **R57**.
- NEXT: user picks coupon v2 @ R57 or straight to full ring v1.

## Clips FAILED, new direction (2026-12-21 late)
Clip result: none 16-23 fit (even 15 bad). Hook tip left big gap at back edge; front band around light NOT flat (curved) → single clips can't seat/stay. Concept clips dead.
User measured (inches → mm):
- Front (lit side) outline: 13 13/16 x 9 15/16 = **351.0 x 252.4**
- Back outline (near bump): 13.5 x 9.5 = **342.9 x 241.3** → sides taper ~4 mm/side W, ~5.5 mm/side H toward back.
- Notch (fin gap) radial depth: **6.35 (1/4") at front**, ~3.2-4 (2/16-3/16") at back → back of notches = no grip.
User proposal: full perimeter ring over the whole front edge (like the other mod), pieces joined by drawer-style dovetails, inward teeth snap into the 1/4" deep front part of notches. User NOT a fan of full wrap to back (image of green wrapping behind).
User answers 2: no smooth band on side; face rim then notches start right behind it. Notch length front-back 7/16" = 11.1. Corner R = like ChrisP but ChrisP frame sits INSIDE the face's recessed bezel step (gray sloped band, screenshot 224049) → outer light R ≈ ChrisP R (47-51, measured from 3mf) + ~8.6 offset ≈ 60 (verify w/ coupon). Grid part of ring, stackable layers like ChrisP. Lip 4 mm over face OK.
User: housing must cover the whole bezel like Air grid → front face plate spans outer edge → diffuser edge; grid opening = diffuser edge.
Design: ring lip on face rim, sleeve, teeth on circumferential flex tabs (L~30, t2, tooth ~4.5 deep, flat front face hooks behind face rim, bevel back). OPEN: tooth must land in a fin gap → need fin phase (block/gap positions); face rim thickness to first notch.
Answers 3: bezel 5/8" (15.9) all round; face rim → notch start 1/8" (3.2); MID of all 4 sides = solid 1/4"-thread mount block; other blocks ~3.5" from corners (unsure). Official dims 350x250x35 (Amazon/Elgato; site also 30 deep) — kept measured 351x252.4 (bigger = safe).
BUILT corner coupon v1: `Scripts\corner_coupon_v1.py` → `STL\RingCoupon_v1\CornerCoupon_v1.stl` (168x118x16.5, manifold), `Blender\CornerCoupon_v1.blend`, renders `Renders\2026-12-21_ring-coupon\` (R2 outside, R4 inside teeth). R68 outer (user tape perimeter 42 13/16-42 7/8" = 1087-1089 → R 65-69; was 60), face plate covers bezel to diffuser, sleeve 14.5, 4 flex tabs (24 long, t2.2), teeth 1.6 wide x 4 deep, flat face at 3.4 behind bezel face. IDs 1-2 top (x 40, 68.4), 3-4 side (y 52, 23.7); 2nd of pair +P/2 phase.
**Waiting on user:** print coupon (PETG, face plate down, no supports) → report: corner R match? which IDs click into notch / land on fin / hit block? side play?
Next: full ring v1 (teeth positions from result, 4 corner pieces + dovetails, grid stack seat).

## (older) RESUME 2026-12-21
Goal: Air-style pop-on grid for the regular Key Light (no screws). User picked **clamp-on (concept A)**. Magnets (C) maybe later; user has none now.

**Waiting on user:** printing `STL\FitTest_v2\FitClips_v2_all8.stl` (PETG, lip down, no supports). 8 clips, each with its edge depth in mm raised on the finger (16–23). User reports which number snaps on snug, no wobble, and still comes off with the tab.

**Next after result:**
1. Winning number = rim depth D (front face → flat back face at the edge).
2. Build full ring v2 = sleeve over smooth front band + ~8 flex fingers hooking the back edge (same profile as winning clip) + full-face grid (like the other mod in `Images\Screenshot 2026-12-21 201457.png` / `201556.png`) + optional 1 anti-slide key into a fin gap (≤4 wide, ≤5 deep).
3. Split into plate-sized pieces (4 corners, join once, looks seamless like `ExampleSTL\P2S_Drawer_...3mf`), optional accent band.
4. Render for approval → then Qwen cards (1 task/card, state in this file).

## Light measurements (reg Key Light)
- Fin pitch ~6.3 mm (1/4"), fin ~1.5, gap width ~3/16" (~4.8 mm), gap goes 1/4" (6.35 mm) into body (scissor test).
- Fin runs between solid blocks: 2 15/16" (74.6 mm). Solid blocks have 1/4" threaded holes → keep fingers clear.
- Edge depth est ~20 mm from photos (front smooth band ~5.5, fins ~12, back plate ~2.5) → clip test settles it.
- Back surface flat. Overall WxH not measured; concepts assume 350x250, corner R45 (est from ChrisP frame: grid 320x215.4).
- Light runs warm → PETG/ASA, not PLA.

## Files
- Concepts A/B/C: `Scripts\concepts_v1.py` → `Blender\Concepts_v1.blend`, renders `Renders\2026-12-21_snap-on-concepts\` (A1-A3, B1, C1).
- Fit clips v1 (obsolete: nub in fin gap → ~12 mm play): `STL\FitTest_v1\`.
- Fit clips v2 (current): `Scripts\fit_clips_v2.py` → `STL\FitTest_v2\`, `Blender\FitClips_v2.blend`, preview `Renders\...\F2_fit_clips_v2.png`.
- Run headless (Blender MCP was not connected): `"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b --factory-startup -P <script> -- <args>`.
- Grid mesh used in renders: ChrisP 30mm half, extracted to scratchpad. Re-extract from `STL\ChrisP_...3mf` object id 10 if needed.

## Open questions
- Overall width × height + corner radius of the light (only needed for full ring).
- Does back plate overhang fins? (user unsure; flat back is enough for hook)
