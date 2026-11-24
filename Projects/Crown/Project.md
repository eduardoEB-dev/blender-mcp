# Crown — Penelope (EPIC the Musical)

## Context
- Blend: `Projects/Crown/Blender/Crown.blend`
- Current part: TBD
- Next: TBD


Ref: [Images/Penelope’s 3D Printable Crown Design.png](Images/Penelope’s%203D%20Printable%20Crown%20Design.png)
Blend: [Blender/Crown.blend](Blender/Crown.blend) (mm)
Scripts: `Scripts/` — fully scripted build (Cat In Hat style); fallback = hand-sculpted leaf if scripted leaves look bad

## Design (from ref)
- Greek laurel diadem, open back
- Center band: thin top rim, scroll/swirl motif at center front (copy ref), row of beads (large/small alternating) between 2 raised rails
- Laurel leaf clusters sweep up from each side, tallest toward sides/back, tips point back
- Leaves **sharp** like render
- Ends: curled loops = bobby pin anchors (functional) + small berries
- Interior: smooth band

## Decisions
- Placement: forehead/hairline (like photos)
- Fit: **rigid**, held by bobby pins thru end loops — not clamping pressure
- Back opening ~2", adjustable later
- Post: light cleanup only
- Fit test first: plain band print before detail (15 mm tall)
- **One piece**, silk finish only (no prime/paint) → no split, no connectors

## Print
- **Bambu project: [STL/Crown_optimized.3mf](STL/Crown_optimized.3mf)** (from user's Crown.3mf; X2D 0.4, Cool Plate SuperTack)
  - all: support Z top/bottom 0.275 (user default for 0.4)
  - plate 1 gold band: **flipped** (flat top on bed: 2444 vs 728 mm² contact, overhang 420 vs 2028 mm²), 0.12 layer,
    arachne, no support generated (only bead undersides) — 1.7 h, 36 g
  - plate 2 leaves (0.12, arachne, 3 walls, tree organic, build-plate-only, iface 3 @0.3, xy 0.5, keep small overhangs):
    - Lower + Middle **face-up** (glue face down): supports only on hidden glue face, h 9.5 / 11.8
    - Top **upright** (face-up = 50 mm support tower, 8 h/61 g plate); outer brim 4, threshold 40
    - hybrid plate 5.0 h / 38 g (all upright 3.6 h/30 g but supports on visible leaf edges; all face-up 8.0 h/61 g)
    - orig layout had Top L/R crossing (X) mid-plate — separated
  - plate 3 base band: 0.2, 4 walls, no support — 0.7 h
  - compare plots: Renders/print_leaves_*.png
- Printer: **Bambu X2D only** (~256×256 bed), 0.4 nozzle — ignore A1/X1C refs in image
- Filament: gold silk PLA
- Ref suggests: 0.16 layer, 3-4 walls, 15-20% gyroid

## Dimensions (draft)
| Item | Value | Notes |
|---|---|---|
| Head circumference | 508 mm (20") | confirmed |
| Back opening | 51 mm (2") | gap between end loops |
| Band arc length | ~443 mm | band only, loops add rest |
| Inner shape | oval 142 W × 180 D | HEAD_A/B 71/90, tune after fit test |
| Front width | ~145 mm | ref |
| Height at sides | 38–51 mm | incl. leaves |
| Height at center | ~15–20 mm | band only, est |
| Band thickness (radial) | ~3 mm | rigid |
| Bobby pin loop | ID ~4 mm, wall ≥1.6 mm | |

## Min feature sizes (0.4 nozzle)
- Leaf body ≥ 1.2 mm thick, edges/tips taper to ~0.6–0.8 mm (sharp but printable)
- Beads ≥ 2 mm dia, relief depth ≥ 0.6 mm
- Gaps between leaves ≥ 0.5 mm

## Build plan
1. `band.py` — oval band path, 2" opening, end loops → **export test band STL, print, fit**
2. Adjust oval/opening from fit test
3. `band_detail.py` — top rim, 2 rails, bead row, center scroll
4. `leaf.py` — single scripted laurel leaf (midrib, curl, sharp tip)
5. `laurel.py` — leaf clusters along curve each side (mirrored), berries at ends
6. (no split — one piece)
7. `export_stl.py` — manifold check, 3MF/STL

## How to run
- Blender w/ Crown.blend open, BlenderMCP socket 127.0.0.1:9876, `execute_code`: `exec(open(r"...\Scripts\band.py").read())`
- `crown_lib.py` = shared constants (HEAD_A/B, OPEN, BAND_T/H, loop sizes) + helpers
- `preview.py` (set `PREVIEW_NAME`) → Renders/<name>_<view>.png

## Build status
- [x] 1 base band (was test band) — `band.py` → [STL/base_band.stl](STL/base_band.stl), object `BaseBand`
  - inner oval 142 × 180 (perimeter 507.6), arc 443 mm, overall 148 × 185 × 15, 3 mm thick, manifold
  - pin loops: vertical hole Ø4.5, OD 10, full height, inner face flush w/ band
  - print upright, bottom edge on bed, no supports
- [x] 2 fit test passed — test band kept as **base**; gold parts = separate STLs glued on (Kraftprotz CA), shown in place in Blender
- [x] 3 gold band (v2, matches ref side view) — `gold_band.py` → [STL/gold_band.stl](STL/gold_band.stl)
  - wraps base outer face (0.1 gap), 2 mm wall; lip caps base top, wall continues up to z 22
  - bottom → top: bottom rail, 141 beads (Ø4.2 + tiny Ø1.6), middle rail, frieze, quarter-round top rail
  - frieze (v6, per [Images/traced.png](Images/traced.png) + side close-up): acanthus running scroll, full length
    - center (v8): user SVG [Images/CrownCenter_v3.svg](Images/CrownCenter_v3.svg) (copy of D:\gimp-mcp\Projects\SVG\SVGs Drafts)
      → raster height map w/ exact outline distance; strokes grown 0.2/side (~1.4 wide, gaps ~0.6), profile = rod w/ flat
        back (straight sides 0.5×half-width + round top, ~1 mm proud); ~26.6 × 8.6 mm, wrapped onto frieze;
        running scroll starts at its ends
      - v19 "bean + vines" (user sketch): ORN_PULL 0.53 → center vines (S1 arcs) separate (~0.5 gap, V notch);
        bean = channel between bottom bar/outer arcs and lower curves filled (BEAN_*), hook tips = small end curls;
        raster pipeline: even-odd fill → bean fill → grow (exact EDT, own impl, no scipy in Blender) → opening
        (round corners) → round-top profile, wide areas blurred (no crease); ornament ~25.4 wide
      - gold_band patches tiny boolean holes after unions (holes_fill)
      - v21: user: bean version "looks worse, should look like the gold ref" → CENTER_STYLE "ref" (default):
        tapered round rods per ref front-view zoom — heavy U bowl, tips rise + curl inward into volutes,
        small flanking curls; vine scroll grows out of bowl; ~21 wide incl. curls. v22: center stem removed (flat).
        v25: volutes stay full width (no taper), end in round knob = stroke width. v26: volute gap 2.0 -> 1.0 mm (centers x 3.4 -> 2.9).
        v29: volutes lowered/shrunk (center y 0.3, R 1.8; gap kept 1.0); 2 vines sprout from center gap, arch over
        volutes, come down to flanking curls (x ±10); running leaf scroll continues from vine ends (was: from bowl).
        Left vine thicker (VINE_W 0.7 / 0.55). Round caps blend vine/scroll joints. Leaf TIP_U 12.5.
        v33: vines branch off volute curl (Y junction, VINE_TH 165°, tangent to curl) instead of sprouting from gap;
        vine + first running stem = one continuous stroke (no joint); flanking curl peels off stem thin (no knob).
        v34: user: merge too high → vines blend into curl lower (VINE_TH 225°, below curl center), rise side by
        side up the center opening (VINE_X 0.35), split at top over the curls.
        v35: still too high → vine runs down the opening beside the curl to the curl bottom, blends there
        (VINE_TH 250°, VINE_X 0.3).
        v36: left vine thinner (VINE_W 0.6/0.55), VINE_X 0.55 → ~0.16–0.21 gap between vines in opening;
        rounder turn from opening into arch (no squared corner).
        v37: vine top = true circular arc over curl (VINE_R 2.4, ~parallel to curl outer edge, to 30°), then eases
        down outside into scroll.
        SVG relief kept behind CENTER_STYLE "svg". Leaf TIP_U 11.0
      (Blender curve bevel/offset on this SVG explodes — use height map)
    - each repeat (24 mm): S-stem rises, rolls into big curl; small spiral in lower bay; 3 pointed leaf blades
    - strokes = flattened swelling ribbons (~1.6–2.7 wide), not round lines
  - ends 4 mm short of pin loops; manifold, no overlap w/ base; print upside down (flat top on bed)
  - v1 raised scroll plaque was wrong (not in ref) — removed
- [x] 4 leaves v4 — `leaves.py` (run after gold_band.py) → [STL/leaves_R.stl](STL/leaves_R.stl), [STL/leaves_L.stl](STL/leaves_L.stl)
  - per side branch, separate gold part glued on gold band face; stem low at back (berries by pin loops), climbs
    forward, peak ~48 mm at front corners, flattens toward center at band-top height
  - leaf pairs ±38° off stem every 10 mm, pointing forward; length 14 (back) → 30 (corners) → 21 (tip); L/W ~2.5,
    1.4 thick center / 0.5 min edges, midrib groove, tip curl; front tips stop at u 14.5 (center ornament visible)
  - undersides clear gold band relief by glue gap (beads/rails/scroll), lean out above band; no overlap w/ band
  - leaves = overlapping shells (not booleaned) — slicer merges
  - v7 (user: leaves bend up, subtler, come over the middle): leaf bow flipped upward + subtler (BOW 0.35,
    CURL 0.8); stem front levels off at top rail (STEM_C2 (62,30), tip (22,21)); TIP_U 3.5 → front leaves
    sweep over center motif top (curls/vine arches peek through); front lower leaves (u<70) stay above
    middle rail so beads stay visible; peak height ~42
  - v8 (user: frieze design must not show under leaves): gold band FRIEZE_SCROLL = False (running vine/leaf
    scroll + flanking curls removed; only center bowl/curls/vines kept, vines taper out under leaves);
    front lower leaves reach down to middle rail (FRONT_U 80, LOW_Z 8.5) + extra lower leaf per front station
    (LOW3) → frieze fully covered, beads visible; stem rod ends 4 mm before tip (no bare stub)
  - v9: stem visible full length like ref photo — stem rides on top of leaf bases (STEM_LIFT 1.9)
  - v11: leaves grow out of stem (petiole narrow 18%, base rises to stem axis over 32%); individual leaves
    not bundled (user): SP 13, PAIR_ANG 42, lengths 12→19→24→19, front filler leaf off; peak ~39
  - v12 (user, per ref front view): no stem (STEM_ON False, path only places leaves); dense overlapping
    plump leaves (SP 8, PAIR_ANG 36, L 15→22→27→22, W = L/2.2), front filler leaf on; bases stay at leaf level
  - v13 (user sketch on ref front view): **3 stacked layers**, each separate STL, glued over the one below
    → `STL/leaves_<n>_<Layer>_<R|L>.stl`; objects `GoldLeaf1LowerR` etc.; old `leaves_R/L.stl` removed
    - 1 Lower (light green): small leaves (13–15) low on frieze beside center ornament, u 11–52, z ~10–24
    - 2 Middle (dark green): big leaves (20–25) from front corner rising toward center; front stations (u<36)
      keep tips above z 21 (`floor`) so lower layer shows; z 6–46
    - 3 Top (turquoise): full branch back (berries) → tall corner fan, z 1.5–46
    - each layer's underside drapes over band + lower layers: radial height map (0.4 mm cells, dilated 2),
      +0.15 glue gap, smoothed upper envelope; BVH check: no overlaps band/layers
    - `preview.py` `PREVIEW_LAYER_COLORS=True` → sketch colors (renders `layers_v2_*`)
  - v14 (user: way too dense): sp Lower 6→11, Middle 8→13 (low3 off), Top 8→15 → leaves/side 7 / 9 / 25
    (was 13/22/45); sparse layers fell apart → thin twig ribbon (TWIG_W/D 1.3/0.7) along each layer path
    under leaf bases, runs 3 mm into terminal leaf; berries clustered on twig → each layer = 1 connected piece
  - v15 (user: bottom leaves too small, gap to center design): Lower leaves full size (20–21, was 13–15),
    path moved forward, tip_u 7 → front tips reach scroll tails (~0 gap, leaf outward of relief, no collision);
    MIN_FRAC 0.8: leaves clipped by tip_u below 80% length are dropped, not shrunk (all layers)
  - v16 (user: gap still above-left of center motif): Lower `extra` hand-placed leaf, base on twig tip (27,16.3)
    → tip (4,20.3) over center vine top arch; Lower = 8 leaves/side
  - v17 (user: gaps under, ref has none): 2 more Lower extras along frieze bottom: (29,15.2)→(7,11.8),
    (41,14.3)→(19,10.8); Lower = 10 leaves/side
  - v18 (user: close gap more): Lower tip_u 7→5; bottom extras tips (4,12.3), (16,10.9)
  - v19–21 (user: middle-height leaves by motif +10% x3): Lower term 20→22→24.2→26.6; own limit term_tip_u 0.3
    (stations keep tip_u 5) → L/R tips nearly meet over swirls (~0.8 apart), no L/R overlap
  - TODO: print orientation/supports per layer
- shared helpers moved to crown_lib: ZTOP, TOP_R, END_GAP, umap/uphi/surf, svg_polys, tube (ribbon), sweep (per-frame prof)
