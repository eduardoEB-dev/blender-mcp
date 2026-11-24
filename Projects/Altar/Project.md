# Altar

## Context
- Blend: `Projects/Altar/Altar.blend`
- Current part: TBD
- Next: TBD


- Working file: `Altar.blend`
- Scripts: `Scripts/`
- Reference STLs: `ExampleSTL/`
- Reference images: `Images/AltarExample.png`, `Images/AltarExampleDimensions.png`

## Goal

Día de los Muertos altar (ofrenda). Holds candles + photos of lost loved ones.

Build **only the stepped base** (the steps) from the reference image. Not building the marigold arch or the skull figures.

## Reference (commercial example)

From `AltarExampleDimensions.png`:

| Dim | Value |
|---|---|
| Base width | 11.81 in (~300 mm) |
| Base depth | 11.81 in (~300 mm) |
| Base height (steps only) | 8.7 in (~221 mm) |
| Arch (not building) | 7.9 × 7.9 in |

- 3 steps (tiers), each riser has a row of 4 papel picado panels → 12 panels total
- Panel est. ~3 × 3 in (11.81 / 4 ≈ 2.95 in)
- Steps are open-front boxes: side walls + top shelf + riser w/ panel row

## Our Version

- Papel picado panels scaled up to **5 × 5 in (127 × 127 mm)** (vs ~3 × 3 in ref)
- User will supply papel picado designs (cut-paper images) → convert to panel STLs
- Too big for any one plate → modular, joined parts

### Milk Crate Concept (chosen)

Why: Skadis-only joinery likely not strong enough to self-support steps. Stackable crates carry load.

**Scope: we build pieces (panels, brackets, pegs), not a fixed layout.** Crate count / arrangement up to user.

- Unit = **crate, 5 × 5 × 5 in (127 mm cube)**
- **Collapsible**: crate = panels + L brackets → breaks down flat. Key requirement
- No crate has 6 sides (4 or 5 only)
- Two crate types:

| Crate | Faces | Open |
|---|---|---|
| **Design** | front (design), top, sides, back | bottom |
| **Plain** (filler, underneath) | top, sides, back | front, bottom |

- Steps built by stacking; design crate on top of each column

```
 side view (example 3-step)

            [D]      D = design crate
        [D] [P]      P = plain crate
    [D] [P] [P]
```

#### Stacking

- Like a milk crate: crates **nest/seat** on one another, **no locking**
- Exact feature TBD (user researching milk crate stacking)

### Printers

| Printer | Build volume (mm) | Notes |
|---|---|---|
| Bambu A1 mini | 180 × 180 × 180 | 127 mm panel fits |
| Bambu A1 | 256 × 256 × 256 | |
| Bambu X2D | 255 × 255 × ? | |

### Joinery

- **Design panel**: **female** T-peg openings at **top-left + top-right corners** → ref `ExampleSTL/T-pegFemale.stl`

#### Wall / Female Socket (measured)

Source: `T-pegFemale.stl` (Y levels −109.251 back / −108.251 pocket floor / −105.251 front; socket center z 10.2 = 12 below top) + basket ref (now deleted from blend). Earlier U pocket (r12, open to top) was wrong → replaced by twist pocket.

| Param | Value |
|---|---|
| Wall thickness | **4.0 mm** |
| Socket pitch (basket ref) | 40 mm |
| Socket center from top edge | 12 mm |
| Back pocket (twist lock) | 1 mm deep (wall → 3 mm). Cross: vertical arm 5.2 W, horizontal arm 4.9 W, both reach r 10.1 w/ round ends + 2 quarter-disc ramps r 10.1 in opposite quadrants (top-right + bottom-left seen from pocket side). Closed at top (1.9 mm below edge) |
| Through slot | vertical stadium 5.2 W × 14.1 L, end r 2.6 |
| Twist action | T-head enters vertical arm, turns 90° one way along ramps, stops in horizontal arm |

Socket geometry: `Scripts/panel_mesh.py` (`twist_outline()`, `sockets()`) → object `DesignPanel` (127 × 4 × 127), front face y=0, pocket on back. Socket center 16 mm from side edge.

#### Design (papel picado)

**Through-cut** (open holes), floating islands tied in w/ bridges (like stencil connectors).

Pipeline:
1. `Scripts/papel_profile.py` (system Python + shapely): SVG → 2D profile → `Images/PapelPicado/<name>.profile.json`
   - Even-odd XOR of SVG rings → solid; cut = design frame − solid
   - `FILL_SEEDS`: cut regions enclosing these points left solid (blank space for later design)
   - Floating islands bridged nearest-first to anchored solid: `BRIDGE_W` 1.2 mm (3 × 0.4 nozzle lines), 2nd bridge if island ≥ 12 mm²
   - Islands ≥ 500 mm² (skull band) → **4 identical, mirror-symmetric square corner ends** (`corner_bridges`):
     - Shared flush lines = mean of island top/bottom at bar inner end + mirror (now: top z 72.65 = straightened edge, bottom z 36.26)
     - Island tips beyond flush lines trimmed (only island, never outer solid) → no angled/pointy corners
     - Bars 1.2 mm tall, outer end 5.04 / 121.96 (mirror). Inner end = where island edge crosses flush line (nearest nominal 10.04 / 116.96, ±`CORNER_IN`) → no step; if edge already within `FLUSH_TOL` 0.05 → nominal
     - Current (MIRROR): all 4 bars 5.04→10.04 / 116.96→121.96
     - Source SVG band not square (sides lean ~1 mm, bottom teeth offset) → only corners standardized
   - **`REPLACE`** (seed, svg, mode, grow): swap an SVG element. Region enclosing seed (u, v fractions; largest < 400 mm²) filled solid → replaced by the HOLES of a cut-out SVG (filled = paper, holes = cuts), fit to old bbox, centered. Current: middle-cell left flower (→ mirror right) → `Images/PapelPicado/Flower_cutout.svg` (12 petals + center, 10.7 mm, no bridges; spokes between petals < 0.8 mm near center)
   - **Tulips** (`REPLACE` dict form): left-cell plants (→ mirror right cell) = `Images/PapelPicado/Tulip_v1.svg` (GIMP; 1 piece). Removed old plants: box = parts fully inside, clip = stem/leaves merged into side channel (z ≤ 48.2), scraps < 0.5 mm² swept. Placed explicitly 13.5 mm tall (7.8 W), bottom z 38.2, centres x 15.0 (flipped, head toward channel) / 35.6 (head toward divider) = mirror about skull centre 25.3. Clearance ≥ 0.75 mm. Removed ~20 bridged islands (now 1 island = band, 4 bridges)
     - `STRIP_COPY`: left channel scallops flattened by clip (z 37.6–48.65) rebuilt from strip 9.5 / 18.9 mm higher (pitch ~3.17)
   - Fern now removed by box (44.3–55.2 × 50.5–70.6): one old fern leaf was a separate part that hid under new fern (caused the stem nub)
   - SVG parser: absolute M/L/C/Q/A/Z, commas, translate, viewBox origin offset. `BEZ_SAMPLES` 8 / curve segment (smooth)
   - **`STRAIGHT_TOP`**: band top edge = one straight line at median edge z (72.652; SVG edge wobbled 72.54–72.66 w/ steps + dip at x 49.4). Fill/shave ±0.4 mm. Runs before bridging → corner bars flush (top z 72.65)
   - **`ARCH_COPY`**: bottom-strip arch under left divider (x 39.75–43.2, between teeth tips; old divider stub flattened it to z 35.92) ← neighbor arch 43.2–46.65 shifted −3.45 (tooth pitch), union only. Apex now 36.28 = neighbors
   - **`CLEAR_ISLANDS`**: remove small floating islands (< 20 mm²) at seeds → clean cut. Currently empty (fern blob gone w/ fern replace)
   - `LEAF_COPY` / `copy_leaf` (now off): leaf-by-leaf fern repair (copy good leaf, mirror/scale/rotate, neck + fillets). Superseded by whole-fern replace below
   - **Fern** (`REPLACE` mode "fill"): middle-cell left fern (→ mirror) = `Images/PapelPicado/Fern_v6.svg` (GIMP; 1 piece, 17 tapered leaves, pointed both ends). Fit to old bbox keeping aspect → 10.1 × 19.7 mm, widened 0.10 mm/side round joins (raw stem 0.31 → ~0.5 mm; leaves ~1.0–1.3 mid). 1.69 mm to nearest cut
     - `CUT_TRIM` fix: 3rd inner leaf's base nub poked ~0.3 mm through stem (x 49.48, z 64.5–64.8) → trimmed back to stem edge line
     - Rejected: Fern_v1 (grow 0.25 → blobby leaves in Blender), `fern_lens.py` → `Fern_lens.svg` draft (leaves too wide)
   - **`MIRROR`** (on): left half of cut (x ≤ 63.5) mirrored onto right; bridges built, left-half bars kept + mirrored → exactly symmetric (asymmetry 0.0 mm²). Edit left side only. Right cell = mirror of left cell (SVG's own right-cell flowers dropped)
   - **Dividers** (`DIVIDER_X` 42.5, mirror 84.5): SVG dividers replaced w/ scallops on both sides, in phase ("8" pairs). Shape + phase from band's right side channel, depth scaled to `DIVIDER_W` 1.0–2.4 mm (full size 4.7 mm hit left-cell leaf x 40.5 / middle ferns x 44.5). **Closed both ends** w/ equal 1.56 mm solid connectors (= band top edge − divider top): z 37.84 → 71.10; bottom measured from highest bottom-strip arch within ±3 mm (36.28). ≥ 0.8 mm solid to neighbors
   - `PINCH_FIX` 0.005 mm grow → no point-touch holes
2. `Scripts/panel_mesh.py` (system Python + shapely ≥ 2.1): profile + sockets → mesh, **no booleans** → `<name>.mesh.json`
   - Caps: front (face − slots), back (face − pockets), pocket floor (pockets − slots) via `shapely.constrained_delaunay_triangles` (no extra boundary pts)
   - Walls: design holes + outer 0→4, slot 0→3, pocket 3→4. Slot + pocket vertical arm share sides (both 5.2 W) → rings noded so edges match
3. `Scripts/build_design_panel.py` (Blender): load mesh.json → `DesignPanel`, recalc normals
   - Why no booleans: EXACT boolean on many-holed panel left lids / blind holes in random small holes (skull leaves + noses), even w/ triangulation

Current: `Papel2_rect_v1.svg` (3096 × 2433 viewBox, 1.27:1)
- Fit to width, keep aspect: 121 × 95.1 mm, **3 mm** side/bottom margin (halved from 6), z 3 → 98.1. Top limit 101 (socket pocket − 2 mm). Solid band above w/ sockets
- Original skulls filled solid (too complex: ~190 islands) → `FILL_SEEDS` (fractions of design frame)
- Skull spaces ≈ 23.7 × 29 mm; insert skull 21.6 × 27.1 mm, same size in all 3. Middle skull centred exactly on mirror axis x 63.5 (its space centre 63.8 → MIRROR halved the centre tooth to 0.65 mm); all tooth lines now 1.23 mm
- Remaining (non-skull): 33 islands, 34 bridges
- `Papel1.png` too low-res (146 × 119 px) → not used

#### Skull insert

- `Scripts/skull_simple.py` → `Images/PapelPicado/Skull_simple_v1.svg` (parametric, style of `Images/skull2.png`)
  - Open strokes (cranium arc, cheeks, jaw bracket, teeth lines) + solid blobs (spiky eyes, nose, 3 leaves) → **no islands, no bridges**
  - Stroke 5 units of ~109 tall → ~1.23 mm at insert size
  - Teeth: 3 lines, all same height (centre was taller → shortened to match)
- Rejected: `Skull_v1.svg` → too detailed at 27 mm (lines < 0.4 mm, ~40 islands/skull crowded w/ bridges)
- Design rule for inserts: cuts must never enclose solid (break outlines into strokes), min cut ≥ 0.8 mm, min solid ≥ 1 mm

#### L Brackets

Sketch: `Images/drawn out example.png`

- Sit **behind** panels; join front panel + top panel
- Concept: Skadis pegboard (`15_ColumnsSIngle.stl`) bent 90° into an L
- Two flat legs:
  - Vertical leg → front design panel
  - Horizontal leg → top panel
- Thickness: 5 mm (= pegboard / Skadis hole depth)
- Skadis holes on both legs, **not** full grid: line up w/ panel female sockets (corners)
- Mount **inside** crate → length ≤ 5 in minus wall thickness (likely < 5 in)
- Fits all printers incl. A1 mini
- _Superseded: earlier 6.5 / 7.5 in seam-bridging bracket (pre-crate idea)_

#### Corner Bracket

- 3-sided corner (¾ cube: e.g. front + top + side) → joins 3 faces at a crate corner
- Likely needed at crate corners now that every crate has sides
- Side face also has Skadis holes → side panel connects same way

#### Connection (twist lock)

1. Line up bracket behind panels; Skadis hole over panel's female opening
2. Push **male** T-peg in from behind, through Skadis hole, into female opening
3. Twist to lock → panel + bracket held together

```
 side view (one crate, front edge)

        top panel
  ════════════════════
        ┌─o──────o─   bracket horizontal leg
        │
        o  ← T-peg from behind → female opening in panel
  front │
  panel │  bracket vertical leg
```

#### Example STL bounds (mm)

| File | Size X × Y × Z | Notes |
|---|---|---|
| `T-pegMale.stl` | 17.65 × 20.0 × 4.7 | Origin at 0,0,0. Peg |
| `T-pegFemale.stl` | 126.84 × 4.06 × 22.21 | ~5 in (127 mm) long strip w/ female sockets. Offset origin (min 121.24, -109.31, 0) |
| `15_ColumnsSIngle.stl` | 320 × 80 × 5 | 5 mm plate (= Skadis thickness) |

## Skadis Hole

IKEA SKÅDIS pegboard-style slot. Connector feature, links parts of the design together. Generated by script.

Derived from sample vertex coords (units = Blender units, likely mm).

### Shape

Stadium (obround) slot through a plate, both edges rounded w/ R2 fillet (hourglass profile).

| Param | Value |
|---|---|
| Sample center (XY) | (40, 20) |
| Plate thickness (Z) | 5 (z = 0 → 5) |
| Orientation | Long axis along Y |
| Opening at faces (top + bottom) | 9 W × 19 L, end radius 4.5 |
| Throat (narrowest) | 5 W × 15 L, end radius 2.5 |
| Straight section length | 10 (end-arc centers at y = 15, 25) |
| Edge fillet radius | 2 (both faces) |
| Throat height | 1 (vertical wall z = 2 → 3) |
| Fillet inset per side | 2 (opening − throat = 4 per axis) |

Profile (Z section, per side, from wall at throat):
- z 0 → 2: R2 quarter arc, tangent to bottom face, center at (inset 0, z 2)
- z 2 → 3: vertical wall
- z 3 → 5: R2 quarter arc, tangent to top face, center at (inset 0, z 3)

### Resolution (sample)

- End arcs: 10° steps (18 segs / semicircle)
- Fillet arcs: 10° steps (9 segs / quarter)

### Relationships

- Thickness = 2·fillet + throat_h → 2·2 + 1 = 5
- Opening W = throat W + 2·fillet → 5 + 4 = 9
- Opening L = throat L + 2·fillet → 15 + 4 = 19
