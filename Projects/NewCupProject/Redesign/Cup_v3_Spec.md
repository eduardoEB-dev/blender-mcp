# Cup_v3: Can-Holder Cup Body Spec Sheet

Rev 2026-10-29 (spigot pops on like v2: countersink + 0.8 snap lip + Ø11.6 counterbore; recess 32 wide, arch top z 25.5; BLU honeycomb 2.63 cells, one grid, fills each band to the rib crease; spigot hole low at z 10.5; recess flat inside an inner arch + hood band, like v2; Ø82; floor at z 4 like the old Cup.stl, spigot through-hole into the cavity) · Units: mm · Reference for the cap, handle, pins and spigot

**Files** (all in `Redesign\`):
- Model: `Cup_v3.blend` (object `Cup_v3`) and `Cup_v3.stl` (mm, 2,234,890 triangles, about 118 MB).
- Renders: `Renders\Cup_v3_{front,side,top,q_above,q_below,front_recess,close_recess,top_cavity,cavity_angle,close_lug,panel_straight}.png`.
- Jug comparisons (same scale): `Renders\Cup_v3_side_vs_jug.png` (vs NewCupSide.jpeg), `Renders\Cup_v3_front_vs_jug.png` (vs NewCupFront.png).
- Profile drawing: `Renders\Cup_v3_profile.png`.
- Section vs the old `PrevSTL\Cup.stl`: `Renders\Cup_v3_section_vs_old.png`.

**Rebuild:**
1. `python Scripts\grip_field.py Work\grip_v3_params.json Work\grip_v3.npz`
2. `python Scripts
ecess_field.py Work
ecess.npz`
3. `blender -b --python Scripts\cup_v3_build.py -- <Redesign dir>`
4. `python Scripts\compare_side.py ...` / `compare_front.py ...` (render vs photo)

## 1. Coordinate system
- The cup axis is **Z**. The bed is at **z = 0**, and the cup prints upright. The axis sits at X 0, Y 0.
- **Angles** are measured around Z from the **front (−Y, the spigot side) = 0°**. **+X = 90°**, the back (+Y) = 180°, and −X = 270°.
- **r** is the radial distance from the axis.

## 2. Overall
| Item | Value |
|---|---|
| Body outer dia | **Ø82.00** (R41.00), straight vertical wall |
| Height | **124.50** |
| Bounding box | 88.0 (X, across the lugs) × 82.0 (Y) × 124.5 |
| **Solid volume** | **212.5 cm³** before slicer infill (276.7 with the old z 22.5 floor) (the Ø96 rev was 437.6) |

## 3. Can cavity (US 12 oz can, Ø66.2 × 122.2)
| Item | Value |
|---|---|
| Cavity dia | **Ø67.50** (R33.75), 0.65 radial clearance |
| Cavity depth from rim | **120.50**; flat floor at **z 4.00** (old Cup.stl: 3.8) |
| Floor corner | R1.0 fillet |
| Can stick-out above rim | 122.2 − 120.5 = **1.7** (was 20.2 with the z 22.5 floor) |
| Wall | **7.25** (R33.75 to R41.00); 5.25 at the cap rebate |
| Solid base zone | **4.00** (z 0 – 4) |

## 4. Can detents (×4)
| Item | Value |
|---|---|
| Angles | **45°, 135°, 225°, 315°** |
| Shape | vertical rib, R2.0 section; ends rounded and stretched 1.5× in z, so the lower end meets the wall at ~34° (prints without support) |
| Height | **0.60** proud (innermost point r 33.15) |
| Width × length | 2.9 × **10.0**, z **104.5 – 114.5** (centre z 109.5, 15 mm below the rim) |
| Can clearance at the detents | **0.05** radial to a Ø66.2 can (friction hold when tipped; print tolerance decides the feel) |

## 5. Rim and cap rebate (for the over-cap)
| Item | Value |
|---|---|
| Rebate dia | **Ø78.00** (R39.00), **2.00** in from the OD |
| Rebate height | **6.00**, z **118.50 – 124.50**; the shoulder is a flat ring at z 118.50 |
| Rebate rounds | R0.8 on the shoulder (convex), the shoulder root (concave) and the rebate top edge |
| Rim top | flat ring, R34.75 – R38.2, at z 124.50 |
| Cavity mouth edge | R1.0 |
| Cap fit (designed later) | Cap ID ≈ Ø78.3–78.4 over the rebate; cap OD Ø82.0 sits flush on the shoulder at z 118.5. Inside, the cap must clear the can top at z 126.2 (4.0 + 122.2). |

## 6. Handle lugs (×2) and pin holes
| Item | Value |
|---|---|
| Positions | **90° (+X) and 270° (−X)**, 180° apart, coaxial along X |
| Axis height | **z 110.00** |
| Boss | **Ø12.0 round**, **3.00 proud**; flat face at **r 44.00** (X = ±44.00) |
| Boss edges | **R0.8** round on the face edge; **R1.5** fillet into the wall (leaves the wall at 10°) |
| Boss z extent | 104.0 – 116.0 (117.6 including the fillet); 0.9 below the shoulder round |
| Pin hole | **Ø5.00 round**, **8.00 deep blind**, **0.5 × 45°** mouth chamfer (Ø6.0 at the face) |
| Hole bottom | r **36.00** (X = ±36.00) → **2.25** material left to the cavity (2.0 required) ✓ |
| Lug face-to-face span | 88.00 |
| Overhang under the boss | 3.0 (accepted, ≤3 mm) |

## 7. Front spigot recess and socket (jug arch, shallow sloped back face)
Heightfield cut (`Scripts
ecess_field.py`), centred at **0° (−Y)**.

| Item | Value |
|---|---|
| Front shape | arch, **open at the bottom**: **32.0** wide (chord) at the bed, sides tapering **5.0°** (like v2) to **29.8** where they meet the corners (z 13.6); **R13** top corners |
| Arch top | **z 25.5** on the wall (user-picked) |
| Depth | like the v2 BLU recess: **flat 4.25** inside an **inner arch** (top **z 21**, circular, meets the sides at ±12 / **z 15.5**, the spigot hole sits inside it); between the inner arch and the outline a **sloped hood** runs out to the wall (bend rounded ~1.5) |
| Edges | **R1.5** soft round all round (leaves the wall at 10°); sides 72°, ceiling slope limited so nothing faces down more than 45° |
| Wall to cavity | **3.00** min (field, at the foot: the cavity now runs down behind the recess) ✓ |
| Down-facing slopes | ≤ 39.9° on the field; the Toolbox flags none in the recess |
| Grip panels | ≥ 28 mm clear |
| Spigot hole | **round through-hole** into the cavity, axis **z 10.5**, from the flat recess back face (r 36.75) through the 3.0 wall: **45° countersink** Ø12.0 at the face → Ø10.1 at 0.95 deep; **snap lip Ø10.00 × 0.8**; **counterbore Ø11.6** behind the lip, open to the cavity (bottom z 4.7, floor z 4). Like v2 (thin lip, solid plug pops past it), v3 sizes |
| Socket mouth | the countersink is the mouth; the Spigot_v3 collar sits in it (0.1 clearance) |
| Spigot plug | see §13: groove Ø9.84 round the lip, bead Ø10.3 clicks in behind it |

## 8. Base and foot
- The wall is vertical at Ø82.0 down to **z 3.66**. An **R4.0** round then runs down to the 45° tangent point.
- A **45° chamfer** finishes the foot at **Ø78.00 on the bed** (2.0 tuck).
- The bottom is solid and flat.
- The bed edge itself is the only unrounded edge, because rounding it would print as an overhang.

## 9. Colour change
- **Colour-change V-groove:** 90° V, **1.2 wide × 0.6 deep**, centred at **z 101.00** (spanning z 100.4–101.6). It has R0.3 rounds on its edges and root, so the measured root sits at r 40.52.
- **Filament change:** switch at about **z 101.0**. The top band (z 101–124.5) carries both lugs, the rebate and the rim.
- **Clearances:** 0.9 above the panel tops and 1.2 below the lug fillets.

## 10. Grip panels (×2), remodel of the user's design
| Item | Value |
|---|---|
| Panels | A centred at 99° (+X side); B mirrors A across X = 0, centred at 261° |
| Arc | same angles as the original: top 51.5° – 146.5° (B: 213.5° – 308.5°), tapering to about 63.8° – 139.1° at the bottom |
| Cut edge z | **20.0 – 99.5** |
| Corners | R15 at the bottom, R2 at the top |
| Recess | 1.0 deep |
| Edge slope width | sides 2.6 (front) → 1.5 (back); top and bottom edges **2.0** uniform |
| Edge rounds | **R1.0** where the recess meets the wall (10° exit) and where the slope meets the floor |
| Ribs | **5**, centres z **33.80, 46.88, 59.96, 73.04, 86.12**; **pitch 13.08** |
| Rib shape | 1.8 flat top 0.1 under the surface, 42° underside; edges rounded to about R0.5 |
| Bands | **6 equal floors**, each **9.38** tall: z 22.36–31.74, 35.44–44.82, 48.52–57.90, 61.60–70.98, 74.68–84.06, 87.76–97.15 |
| Hex cells | pointy-top, **2.63** flat-to-flat (as BLU); row pitch 2.28 |
| Hex grooves | V-grooves 0.7 wide × 0.2 deep |
| Hex layout | like BLU: **one continuous grid** under all bands (ribs cut through rows); fills each band floor **right up to the crease** under the rib above, **partial cells** at top, bottom and sides; grooves fade in over 0.5 below each crease (no overhang) |
| Cells per row (bottom → top band) | 17/21/23/24 (U-shaped bottom band), 26×4, 27×4, 28/29/28/29, 30/29/30/30, 31×4 |
| Max down-facing slope | 39.5° (heightfield) |
| Front and back areas | smooth and plain (front logo area about ±50° above the recess, z 41 – 99); no text |

**Original BLU honeycomb, for reference.** Your original used one continuous hex grid (2.63 mm cells, 2.25 mm row pitch) under all six bands, so the ribs cut through rows. Per band (bottom → top), the rows were 5 / 4 / 4 / 5 / 4 / 4 visible, of which 4 / 3 / 3 / 3 / 3 / 4 were complete.

## 11. Print
- Print **upright**, with no supports.
- Every designed surface is **≤ 45.0°**. The faces at exactly 45° are the body foot chamfer and the colour V-groove. The recess stays ≤ 45° (2 facets read 45.14°).
- **Accepted overhang exceptions** (flagged by the Toolbox, approved):
  - **Ø5 pin holes (×2)**, round. The hole tops bridge 5 mm.
  - **Ø10 spigot socket**, round, including its 0.3 mouth chamfer. The top bridges 10 mm.
  - **Lug-boss undersides (×2)**, a 3.0 mm overhang (≤ 3 mm OK).

## 12. 3D-Print Toolbox (Blender 5.1, "Check All"; min thickness 1.0 mm, overhang 45°)
| Check | Result |
|---|---|
| Solid: non-manifold edges | **0** |
| Solid: bad contiguous edges | **0** |
| Intersect faces | **0** |
| Shells | **1** (watertight) |
| Degenerate: zero faces / zero edges | **1** / 0: one boolean sliver (< 0.0001 mm²) at the recess, z 22.7; no printable size |
| Distorted (non-flat) faces | **0** |
| Thickness < 1.0 mm | **0** |
| Sharp edges | **0** |
| Overhang faces (> 45°) | 2,526 flagged, broken down below |

Overhang breakdown:
- **1,018** are the bed faces at z = 0.
- **1,218** are the lug bosses and Ø5 pin holes (accepted).
- **133** are the Ø10 through-hole + counterbore and its mouth chamfer (round hole top, accepted).
- **157** are other faces, all at exactly 45.0° (foot chamfer, colour groove). **None are steeper.**

## 13. Spigot_v3 (snap-on, separate part)
Files: `Spigot_v3.blend` (assembled position), `Spigot_v3.stl` (print orientation), script `Scripts\spigot_v3.py`, renders `Renders\Spigot_v3_*.png`, fit section `Renders\Spigot_v3_fit_section.png`.

| Item | Value |
|---|---|
| Concept | from the v2 BLU spigot + jug photo (not a copy): D housing, **macaroon front** (pillow dome) with a **button popping out 0.3**, round neck, outlet at **45° forward-down**; button apex **6.5 past the cup wall** (r 47.5; v2 BLU sticks out 6.63). **Pops on like v2**, no glue, no extra pin |
| Housing | D shape 16 wide (R8 top, flat bottom 5.5 below the axis, R1.5 corners); back tapers **45°** into the neck (u 5.75 → 8.35), full 1.2 rim, 0.4 chamfer, face edge u 9.55, pillow rises 0.9; button Ø7.6 (ring groove Ø7.2–8.4) 0.1 straight + 0.2 dome to u 10.75 |
| Neck / collar | neck **Ø10**, flaring to Ø10.8 into the housing; **45° collar** Ø11.8 sits in the cup countersink (0.1 clearance) |
| Outlet | **Ø4 cylinder off the underside of the main tube at 45°**, forward-down; end cut vertical on the face-edge plane (opening faces forward, jug photo); lowest point **z 1.0**; Ø1.8 bore along its axis |
| Snap plug | solid-walled plug, **groove Ø9.84** round the 0.8 lip (0.05 play), **bead Ø10.3 × 0.25** flat catch (0.15 past the lip, v2 ~0.14), 45° lead-in to Ø9.5, **flat back** at u −2.45; hollow core Ø6 from the back with a 45° roof (lets it flex) |
| Can clearance | plug back stays inside the wall, **0.55** from the can |
| Mesh | manifold, 1.28 cm³ |
| Print | **flat back on the bed, face up** (13.2 tall): no supports, everything ≤45° except ~4 mm² slivers at the housing/neck join; brim advised (Ø9.6 contact) |
