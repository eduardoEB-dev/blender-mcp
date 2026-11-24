# Cup Holder Add-On — Popcorn Bucket (Cat In Hat)

Status: **v3 BUILT** (2026-11-12): holder only changed (top lip + ring raised all around), STLs re-exported. v2 (2026-11-11) bands unchanged. v1 test: top band slid down (seam 1 crease too shallow, 200° wrap barely past half).

## Goal
- Removable cup holder that clips onto existing popcorn bucket. **Bucket unchanged.**
- 2 C-bands (brim crease + **Ring4/Ring3 crease = crease 3**, v2) + 1 cup holder. **No plate under bucket.**
- Holder foot sits on table → drink weight goes to table, not bucket.
- All 3 parts break down + **store inside the bucket**.
- Refs: user images = concept only, not dims.

## Final decisions
| # | Decision |
|---|---|
| Buckets | **Both**: A1 mini bucket + X2D bucket versions. Cup ring identical on both. |
| Cup | Thing 3 cup (tape in **inches**, bag on): base 10 in around (Ø80.9), 11 in around @1.5 in up (Ø88.9), head 12 in around (Ø97) from 1.75 in up (44.5), 7 in tall (178). |
| Side | **Right (+X)**; bucket leans 2° away. C-band opening faces -X. Picks = height ref only. |
| Bands | **C-snap**, **270° wrap** (v2, ¾ around, both bands; v1 200°), **snug 0.2** to bucket. Same heights (9 / 14). |
| Cup floor | On table level (holder foot 3 thick), **drain hole Ø6**. |
| Joint | **Tapered T-slot slide** (user ref `examplestl/AMS_Wall_Mount.stl`, I-beam channel). Replaces biscuits/glue. |
| Base plate | ~~under bucket~~ → **dropped** (user: must break down + fit in bucket). |

## Bucket facts (bucket-local mm)
| Crease | A1 z / r | X2D z / r |
|---|---|---|
| Seam 0 brim / Ring5 (bottom band) | 13.47 / 53.68 | 16.30 / 64.94 |
| Seam 1 Ring5 / Ring4 (top band) | 44.18 / 58.92 | 50.38 / 71.29 |
| Brim r | 79.3 | 95.94 |
- **Printed bucket mesh ≠ bucket.py math by up to 0.4** near seams → bands cut from the real mesh (inflated 0.2), not the formula.
- X2D bucket moved in scene to x=800 (was 650, clashed w/ A1 holder). Location only; bucket.py/render.py offsets updated.

## As built (v1)
Scripts (`Pop Corn Bucket/Scripts/`): `cup_holder.py` → `render_holder.py` → `export_holder.py`. Set `PB_TAG = ""` (A1) or `"_X2D"` first.
Collections `CupHolder` / `CupHolder_X2D`; objects `CH[_X2D]_BandBot`, `_BandTop`, `_Holder`, `_CupRef` (cup stand-in, reference only).

| | A1 bucket | X2D bucket |
|---|---|---|
| Cup center from bucket axis (D) | 141.0 (v1 136.5) | 158.0 |
| Bottom band z | 12.47–21.47 (9 tall) | 15.30–24.30 |
| Top band z (seam 2 −11 / +3) | 63.89–77.89 (14 tall) | 73.45–87.45 |
| Spine top | 77.9 (steps back above ring to clear cup head) | 87.5 (same) |
| BandBot print size | 132.9 × 127.9 × 9 | 158.0 × 151.7 × 9 |
| BandTop print size | 139.1 × 146.5 × 14 | 165.5 × 174.4 × 14 |
| Holder print size | 109.8 × 96.9 × 77.9 | 110.1 × 96.9 × 87.5 |
→ every part fits A1 mini bed (180), both versions.

- **Ring**: tapered bore ID 82.5 → 90.9 (0.8/side), wall 3, 40 tall above 3 mm floor; foot = hull of ring + spine, 0.4 elephant-foot chamfer.
- **T-key / T-slot**: neck 8 wide × 4 deep, head 16 × 4 (widths at spine top), taper **1.5°/side, wider at bottom**, 0.2/side clearance. Slot open at top **and bottom** (through foot) and toward bucket.
- **Install**: snap both bands on bucket, keys lined up at +X → slide holder **down** over keys until foot hits table (narrow key tops enter wide slot bottom, fit tightens as it seats). Remove: lift holder up, unsnap bands.
- **Print**: BandBottom flipped (flat top on bed), BandTop + Holder upright. No supports.
- **Checks** (both versions, v2 re-run): 0 overlap band↔bucket, holder↔bucket, band↔holder, cup↔everything; all non-manifold 0.
- Storage (estimate): holder fits bucket inside above z ~24, bands above z ~88 (inside Ø ≥ 128).

## STL (`Pop Corn Bucket/STL/CupHolder/<A1 mini | X2D>/`)
- `CupHolder_0_FitTest` — holder bottom 23 mm (floor + ring base + bottom-key slot). **Print first**: check cup base fit + bottom band key slide.
- `CupHolder_1_BandBottom`, `CupHolder_2_BandTop`, `CupHolder_3_Holder`.
- ~~Top band color split~~ (v1 only; **v2: no split**, user). `_Red`/`_White` STLs in folders = stale v1: cut at bucket seam 1 (Ring5 red / Ring4 white), exactly **11.0 mm above bed** (both versions).
  - `CupHolder_2_BandTop_Red` (11 tall) + `CupHolder_2_BandTop_White` (3 tall): shared origin → load both together as **one object w/ parts**, set filament per part.
  - `CupHolder_2_BandTop` = whole band w/ edge loop at the seam (for paint/fill).

## Renders (`Pop Corn Bucket/Renders/`)
`ch_v2_*`, `ch_x2d_v2_*` (v2); `ch_v1_*` (A1), `ch_v1_joint_*` (joint close-up), `ch_x2d_v1_back34`.

## Risks / to verify on print
- C-snap at 270°: tips spread ~0.29 r/side to snap on (~18 mm A1 top band). User to test for cracking; if it breaks → lower WRAP or thin tips.
- Band can rotate on bucket → line keys up by eye before sliding holder on.
- Cup measured w/ bag; ring may be loose bare → adjust RING_CLR.
- Bottom band bottom face is ~0.2 above brim arc near tips while snapping — minor.

## v3 (2026-11-12) — holder only
- Problem: holder slid down off band keys (slot open top+bottom, nothing to stop it).
- **Lip**: slot closed at top, spine raised to SLOT_TOP + 2.5 (A1 80.4, X2D 90.0). Lip underside = top-band key top + 0.5 (A1 77.89, X2D 87.45) → foot still on table, holder hangs on key if bucket lifted (drops max 0.5).
- **Ring wall raised all around** (v3b, user: cup area same height all the way around) to spine top (A1 77.89 / X2D 87.45). From rim z43: outer flares ~38° to head start (z47.45, 2.5 thick), then 8° out to top; inner face 1.0 clear of cup head. `WALL_FULL=False` = back-wall-only (v3a).
- **v3c** (user: "looks like a flower pot"): outer = ONE straight cone foot (r 44.25) → top (A1 r 57.0), through wall OD at head start; no rim kink. 
- **v3d**: inside parallel to outside, constant 3.0 radial wall (`SHELL_T`), replaces bore + head step. Cup clearance/side: base 1.3 (was 0.8), head start 0.5, looser above. Volume A1 106.5 / X2D 117.5 cm³.
- **v3e** (slicer showed 2 triangles near spine): upper spine front face (D−50) poked out of outer cone at z43–44.5 → added `_spine_in` (spine into ring up to SPINE_TOP, inner cut trims flush). Also inner cone broke through slot back at z72–77.9 (window cup→slot) → inner cut keeps flat wall SLOT_BACK+1.5 behind slot. Volume A1 106.9 / X2D 118.2.
- Holder now A1 118.3 × 114.0 × 80.4, X2D 120.2 × 117.1 × 90.0 (fits A1 bed). Storage-in-bucket estimate not re-checked.
- Bands: **no geometry change** (STLs re-exported, identical). Checks: 0 overlap holder↔bands/bucket/cup, non-manifold 0.
- Print: lip = ~16 mm bridge over slot top (no supports). User's older .3mf in A1 folder still hold v2 holder → re-import `CupHolder_3_Holder`.
- Renders `ch_v3d_*`, `ch_x2d_v3d_*` (final); `ch_v3c_*` = thick wall; `ch_v3b_*` = flower-pot step; `ch_v3_*`, `ch_v3_wall_*`, `ch_v3_zoom_*` = v3a back wall only.

## Build status
- [x] Plan + decisions
- [x] Bands, holder (spine + T-slot + ring + foot)
- [x] Checks + renders
- [x] STL export (both versions)
- [x] v1 fit test: top band slid → v2 (crease 3, 270° wrap, taller holder)
- [x] v3: lip stop + back wall on holder
- [ ] v2/v3 print: snap-on survives? band holds? lip holds holder?
- [ ] Full print + storage-in-bucket check

## 3MF (2026-11-22)
- `CatInHatCH_X2D_optimized.3mf` built from X2D STLs (BandBottom, BandTop, Holder).
- Per-object overrides: layer 0.12, gyroid infill, 4 walls, `wall_sequence=inner-outer-inner wall`, `seam_position=back`. Holder also: `top_surface_pattern=concentric`.
- Plates/colors intentionally empty — user assigns in Bambu Studio.
- Source: `STL/CupHolder/X2D/CatInHatCH_X2D_optimized.3mf`.
