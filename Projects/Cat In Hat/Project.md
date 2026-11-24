# Cat In Hat — Hot Air Balloon + Flying Couch

## Context
- Blend: `Projects/Cat In Hat/Blender Files/CanInHatCouch.blend`
- Current part: TBD
- Next: TBD
- Sub-project: cup holder → `Pop Corn Bucket/TextFiles/ProjectcupHolder.md`


Hat-shaped hot air balloon (Cat in the Hat movie) w/ red couch hanging below. All parts printed separately, assembled w/ connectors. Target printer: **Bambu A1 mini (180×180×180 mm)** — every part must fit.

## References
- `Images/Hot Air Balloon.png` — balloon silhouette: tall top hat, red/white stripes, white brim, couch hung by 4 sticks
- `Images/Couch.jpg` — couch front: red, rolled arms w/ round spiral face, 2 back cushions, seat cushion, steering wheel + brass levers in front
- `Images/Couch2.jpeg` — 3/4 view: couch depth, levers/wheel console
- `Images/Couch3.png` — underside: dark recessed bottom panel, square block feet @ 4 corners, levers come out of bottom (ignore other mechanisms + square holes)
- `STL/Hot Air Balloon.stl` — existing round balloon (size reference)
- `STL/Basket.stl` — existing basket (connector reference)
- `Images/pikaclouds.png`, `Videos/3521f5176b2bb323.mp4` — Pikachu parachute: cloud stand carries weight, strings cosmetic
- `Images/Whimsical Cat Hat Airship Toy.png`, `Images/Whimsical Striped Hat Cloud Gondola.png` — AI concept renders (single cloud stack = too obvious)
- `Images/Couds Idea.png` — chosen cloud layout sketch (3 stepped clouds)
- `Images/Whimsical Striped Hat Cloud Couch.png` — closer, but clouds still read as one continuous column
- `C:\Users\eduar\Downloads\拆2.3mf` plate 1 — Pikachu cloud split (base 125×104×27, head cloud 90×95×43, cloud1 51×52×27, cloud2 68×79×32): round cylinder nub (~10 mm est.) on one cloud → round socket tucked inside next cloud's puffs; seam hidden where puffs overlap → reads as separate clouds
- `STL/Cloud.stl` (52.7 × 90.7 × 90.6) + `STL/Character.stl` (67.1 × 56.1 × 95.9) — cloud plugs into hole in character back (support reference)

## Reference STL measurements
**Hot Air Balloon.stl** — 134.3 × 135.9 × 151.3 mm (W×D×H). Max dia ~136 @ z≈95. Bottom neck ~32 mm dia.
- Bottom connector: ~17.4 mm dia shallow recess (4 rope bumps @ 45°) + **7×7 mm square socket ~3 mm deep**.

**Basket.stl** — 29.7 × 24.5 × 54.2 mm tall (box ~22 mm + ropes to top).
- 4 corner ropes converge into ~17.4 mm dia ring @ z≈50
- Top: **7×7 mm square peg, ~2.2 mm tall** (z 52→54.2) → plugs into balloon socket
- Ratio basket/balloon width ≈ 0.22

## New design — decisions
### Balloon (hat)
- Max width **~136 mm** (match ref STL), overall height **~245 mm** (image ratio ≈1.8:1)
- Shape: widest at top, tapers toward bottom; domed red top; white brim at base
- **Stacked rings**, one part per stripe, single color each, **hollow shell ~2.4 mm**
- Joint: **keyed lip** (step overlap ~3 mm + key notch, no rotation), glue
- Parts (top→bottom), approx heights from image:

| # | Part | Color | H (mm) | Notes |
|---|------|-------|--------|-------|
| 1 | Top cap | red | ~57 | domed top, ~136 dia |
| 2 | Stripe | white | ~45 | |
| 3 | Stripe | red | ~45 | |
| 4 | Stripe | white | ~41 | |
| 5 | Stripe | red | ~41 | bottom ~88 dia |
| 6 | Brim | white | ~16 | flared disc ~117 dia; 4 stick sockets on underside |

(Widths approx from image: brim ≈0.86×top, bottom stripe ≈0.65×top — refine in Blender.)

### Couch
- **~50 mm wide** (bigger than basket for printable detail), depth/height TBD from images (~30 / ~32 mm est.)
- Details: rolled arms w/ round spiral face, 2 back cushions, seat cushion, recessed underside panel
- **No feet** — couch sits on base cloud (glued into shallow pocket)
- Bottom: rectangular socket for controls plate; skip other underside mechanisms + square holes
- I'll model it — no example STL needed
- 4 stick sockets (couch corners/arm+back tops)

### Sticks + bracket (couch → balloon)
Ref: `Images/Couch to ballon connection.png` (load-ring style, like real balloon)
- Sketch→image map (green lines): top lines = balloon brim; small rect = load ring/bracket; angled lines below = ropes→lower sticks; big rect = couch
- Bracket narrower than couch + brim: lower sticks splay out down to couch, upper sticks splay out up to brim
- **Bracket**: rectangular frame (open center) floating between couch + brim, ~ in line w/ image load ring
- **4 lower sticks**: couch top corners → bracket corners (angle inward)
- **6 upper sticks**: bracket → brim underside (3 per side, fan outward)
- All sticks separate; pin each end; sockets in couch, bracket, brim
- Sockets angled to match stick angle; **shoulder on stick** so load bears on shoulder, not pin tip
- Proposed: stick ~5 mm dia, pin 3 mm dia × 4 mm, socket 3.3 mm × 5 mm (0.15 mm/side clearance)
- Total visible gap brim→couch ~40–45 mm (image ≈0.3× balloon width)
- Stick types: lower ×4 identical; upper = 2 lengths (corner vs middle) on rectangle bracket → label/key ends

### Support — 3 clouds climbing behind (FINAL layout: `Images/Cloud Layout.png`, side view, right = back)
Sticks alone not recommended: compression OK, but hollow hat (~200–300 g) sits high on small couch → tips; side knocks snap pins. Clouds carry all weight; sticks + bracket cosmetic.
Look ref: `Images/Whimsical Striped Hat Cloud Gondola.png`. Supersedes center-under-brim layout. Red X in sketch = joint.
1. **Base cloud (big)**: under couch (couch glued in shallow pocket), curls up behind couch. Weight from base cloud + couch, **higher infill**, flat bottom
2. **Mid cloud**: behind brim at brim height. **X1** → base cloud (behind couch top). **Brim back edge glued into ~3.2 mm (1/8 in) curved groove** in mid cloud → main vertical support
3. **Top cloud (small)**: above mid cloud, behind hat. **X2** → mid cloud. **X3** → back of hat wall at **white stripe #4** (anti-tip)
- Joints cloud↔cloud (X1, X2): **nub + socket like 拆2.3mf** — ~10 mm round nub, socket hidden in puff; flat/key so no spin; glue
- X3 cloud↔hat: keyed peg into reinforced internal boss in ring #4; glue
- All support on back side → X3 + brim groove take some leverage; hat CoM still over couch/base → stable
- Nothing under brim center → bracket = plain frame
- Necks between clouds ≥10–12 mm thick
- Each cloud ≤180 mm; hat wall maybe 1.6–2 mm to save weight

### Controls (separate prints)
- **4 lever sticks** (one = steering wheel column) all attach to **one rectangle plate**
- Plate **glued**, sandwiched: small slot in couch bottom (upper half) + small matching indent in base cloud pocket (lower half); gluing couch onto base cloud clamps plate between them
- Lever sticks exit front of couch/cloud seam, rise in front of couch (per Couch3)
- Steering wheel + lever knobs = separate parts

## Build status
Blend: `Blender Files/CanInHatCouch.blend` (mm). Layout: couch centered at origin, front −Y, back +Y, bed z0. `Ref` collection = wire proxies (couch, plate, brim, stripes).
Scripts: `Scripts/base_cloud.py` (rebuild base cloud, constants at top), `Scripts/preview.py` (workbench renders → `Renders/`).
- **Base cloud v1** (2026-10-24): 97 × 95 × 70 mm, ~188 cm³ solid, manifold. Rear mound leans back 8° (MOUND_TILT) → mass behind, X1 under brim back edge. Sphere puffs → voxel remesh 0.5. Couch pocket 3 mm (floor z11, couch bottom z14), plate indent 1.5 mm, rear mound behind couch, X1 nub Ø10 D-flat (vertical), top z≈70 @ (4, 48)
  - Watch: front margin ~31 mm from couch center (tip check once hat built); some puff overhang near bed
  - X1 nub now on rear mound peak (auto-found) @ (13.8, 43.2), top z 71.5, sunk 8 mm; stored as BaseCloud["x1"]
- **Base cloud v2** (2026-10-24): widened to ~hat width, grows **front, sides + back** (back tried trimmed, user preferred it back): 138 × 116 × 71 mm, ~339 cm³. Big lobes on sides/corners w/ small-puff clumps, low front lobes keep couch + levers visible. X1 auto @ (15.3, 42.8), top z 71.1
- Mid cloud puff radii + X2 shift w/ brim radius (DR in mid_cloud.py); X2 now @ (−2, 74.5)
- **Mid cloud v1** (2026-10-24): `Scripts/mid_cloud.py`, 88 × 47 × 70 mm, ~77 cm³, manifold. Neck seats on base mound (conformed via boolean → hidden seam) w/ X1 socket (+0.2/side, +0.5 deep). Body arcs behind brim back edge (~58–125°). Brim groove = brim proxy +0.2 cut; top lip 3.2 mm inward, ledge under brim. X2 nub Ø10 D-flat @ (−2, 68), top z 129
  - Shared helpers/constants: `Scripts/cloud_lib.py`
  - Assembly: hat brim slides back (horizontal) into groove; mid cloud drops onto X1 (vertical)
  - Watch: side view reads a bit like a chain base→brim; print needs supports under body

- **Top cloud v1** (2026-10-24): `Scripts/top_cloud.py`, 83 × 39 × 62 mm (shortened via TOP_Z = white ring bottom + 26), ~84 cm³, manifold. Seat conformed to mid cloud + X2 socket (+0.2/side, +0.5 deep; X2 stored as MidCloud["x2"]). **X3 = glue pad** conformed to back of white ring #4 (z 145–174, ~36 mm wide, 0.15 mm glue gap); 1 mm clear of other rings + brim
  - Assembly: top cloud drops onto X2 (vertical); pad meets hat wall → glue
  - Watch: small texture puffs read a bit bubbly; full cloud chain reads as column from back (hidden from front)

- **Hat alignment nubs** (2026-10-24): tapered nub Ø5→3.6, 2 mm proud (+1 mm sunk), pointing +Y at x=0 — on **brim edge** (z 96) + **white ring #4** (z ~158). Dimples (+0.2/side, +0.3 deep) cut in mid cloud groove + top cloud pad. Proxies `BrimNubProxy` / `RingNubProxy` in Ref → union into brim / ring when hat modeled (`hat_nub()` in cloud_lib)
- **Hat v1** (2026-10-24): `Scripts/hat.py`, collection `Hat`. Revolved profiles (192 seg), all manifold, all ≤180:
  | Part | Size (mm) | Vol cm³ | Print |
  |---|---|---|---|
  | Brim_White | Ø130 × 13.9 | 25.2 (thin upside-down plate, open center) | upright + tree supports under plate (hidden underside) |
  | Ring5_Red | Ø98.9 × 45 | 16.4 | upright |
  | Ring4_White | Ø107.5 × 45 | 17.9 | upright (ring nub) |
  | Ring3_Red | Ø116.7 × 49 | 21.1 | upright |
  | Ring2_White | Ø126.1 × 49 | 22.9 | upright |
  | Ring1_TopCap_Red | Ø137.8 × 57 | 41.9 | **upside down** (flat top on bed) |
  - **Per-stripe bulge** (HAT_BULGE 3 mm, sine, 0 at seams; top cap swells into shoulder) — shared `hat_R()` in cloud_lib (hat + top cloud pad + ring nub)
  - **Wall 1.2** (3 lines @ 0.4 nozzle; ref balloon STL = ~0.4 vase-mode walls, too thin for joints). Joint: 4 mm spigot (1.2 mm thick) on lower part inside upper part (+0.2), 45° collar under spigot (no support); key rib 3 mm (upper) in notch (lower) at back +Y
  - Top cap: flat top + round shoulder 20 mm tall (arc vertical→60°, CAP_SH/CAP_ARC), inner arc offset 2.4, 2.4 ceiling → max 60° overhang upside down, no support
  - **Brim = thin upside-down dinner plate** (`brim_prof()` in cloud_lib): flat seat r≤44 @ z104, arc down 40° to rim **Ø130** (widened from 117, 2026-10-24), 3 mm thick; mid cloud groove re-cut from same profile (+0.2, incl. rim face). Stick pegs → add hidden bosses under plate when sticks built
  - **Lean** (HAT_LEAN_DEG 2°, `lean()` in cloud_lib): X-shear pivot at brim seat z104, top leans −X (left from front / right from back), cap center −7.3 mm. Shear = per-slice shift → joint clearances unchanged; mid groove + top pad + ring nub cut w/ same lean
  - Brim nub **removed** (rim too thin; brim is round so orientation free). Ring nub unioned; old Stripe/Brim proxies hidden
- Printability (2026-10-24): nubs/dimples kept as is (2 mm, prints fine). Cloud puff undersides overhang → supports where needed (teardrop-puff option offered, declined for now)
- **Assembly order**: 1) couch + controls plate glued onto base cloud 2) mid cloud onto X1 3) top cloud onto X2 (glue stack) 4) hat (rings glued) slides straight back (+Y): brim into groove + both nubs into dimples → glue

- **Balance check v2** (1.2 walls): total **~445 g**, hat ~171 g, COM z 109. Tips at: front 29°, back **23°**, left 30°, right 30°
- **Balance check v1** (2026-10-24, 2.4 walls, `Scripts/balance.py`; PLA 1.24, 0.8 mm skin, base 40% / rest 15% infill, couch 25 g est): total **~518 g**, COM (−2.2, 12.2, 126) mm. Hat ~244 g, base cloud ~193 g. Footprint 126 × 110. Tips at: front 25°, back **21°** (weakest), left 26°, right 27° → stable (>15° typical figurine rule)

- **Couch v1** (2026-10-24): `Scripts/couch.py`, `Couch_Red` 55 × 30.5 × 29.7 mm (50 wide at base, rolled arms 55), ~33 cm³, manifold. Rounded pieces → voxel remesh 0.25 (plush): base/skirt, one long seat cushion, back frame + 2 puffy back cushions, arms w/ rolled tops (R5) + raised spiral scrolls on fronts. No feet; bottom flat z11 drops 3 mm into cloud pocket. Bottom slot (plate top half + 0.2), open to front. Prints upright
  - Controls plate moved: centered on couch bottom z11 (half slot / half cloud dent), 24 × 16 × 3, sticks out 6 mm in front for levers
  - **couch.py also cuts base cloud** w/ couch shape (pre-spiral, +0.6, voxel-cleaned) so hugging puffs clear rolled arms → always run after base_cloud.py
  - Base cloud no longer makes hat stand-ins (real hat in `Hat`)
- **Couch v2** (2026-10-24): **scaled 1.3×** (COUCH_SCALE in cloud_lib; room for Cat + one kid figure — figures NOT modeled, user may add later): 71.5 × 39.6 × 38.7 mm, seat ~51 wide × 29 deep, ~74 cm³ (~25 g). Raise reverted (bottom z11, COUCH_Z 14) — lower clouds were enough; couch top z 49.7 → **51 mm gap** to brim underside (seat) for bracket + sticks. Pocket 65 × 39. Couch-hug puffs (front/sides) lowered to z 9–11
  - Base cloud lowered around couch: front lobes/perimeter/texture low, side lobes pushed out + low, couch-hug ring low except behind; back corners + rear mound unchanged → couch no longer hidden
  - Bottom trim + plate slot cut in ONE boolean (separate slot cut left holes); all fits verified 0 overlap (plate/couch, plate/cloud, couch/cloud)
  - Balance w/ real couch: ~416 g, tips back 22.5°, others ~30°
- **Rigging v1** (2026-10-24): `Scripts/rigging.py`, collection `Rigging` (brass color). Run LAST (modifies couch + brim)
  - `Bracket_Brass`: rect frame 35 × 23 × 6 (bar centerline ±14 × ±8, bar 7 wide), z 72–78, prints flat
  - 4 lower sticks: bracket front/back bars (x ±9) → couch: rolled-arm tops (front) + back-frame top corners. Body 36 / 28 mm
  - 6 upper sticks: bracket side bars (y −6/0/+6) → brim underside @ r34, 0°/±30° each side (clear of mid cloud neck). Body ~26–27 mm
  - Sticks Ø4, pins Ø2.5 × 4 (chamfered tips) — superseded by v2 (Ø3); body ends set back so square ends don't dig into angled surfaces (pins lengthened to match)
  - Sockets Ø2.9 (+0.2) × 4.5 deep drilled along stick axis in couch, bracket, brim. Brim gets 6 hidden bosses Ø8 × 4.5 under plate (leaned w/ hat)
  - Checks: no stick hits clouds/hat/couch body; only contacts = stick ends at sockets (<0.06 mm³)
- **Controls v2 = filament shafts** (2026-10-28): printed Ø2 rods/levers came out bumpy + broke (Sunlu silk gold PLA, upright, tiny layers) → all shafts = **Ø1.75 filament** (or 1/16" brass) cut by hand, glued into **Ø2.4 sockets** (same fit as strings). `Rod_*` = preview only (Ref, not exported; brass in preview.py). STLs 14/14b/14c/14d removed. Couch slits unchanged. **Base cloud holes all Ø2.4** (column hole was Ø3.0, too loose) → **reprint 01_BaseCloud**. Wheel: hub boss Ø4.4 (horn cap on front), blind Ø2.4 hole from flat side, column filament bent 60° at `BEND` (z 40.3) toward wheel axis. Pedals: vertical socket boss Ø4.4 under slanted pad (ceiling ∥ pad, 0.6 skin). Levers: line y −21.2 → −21.7, socket bosses Ø4 × 3.4 on linkage (backs flat at y −19.7, clear seat lip), hand brake straight (kink + collar dropped), R3 cap Ø4 × 3.4. All bed-side blind holes (knobs, wheel hub) end in 45° cone → no support inside. Ball knob flat 1.4 → 0.9 below center (bed ring 0.47 → 0.8 wide; 0.47 vanished to elephant-foot comp → needed supports that filled the hole), knobs 3.1 tall, hole 1.2 + cone. 0 overlaps
- **Flat brim v2** (2026-10-28): domed brim printed upright needed full supports (scarred underside) + shallow top slope (0–15°) = stair-step rings → `BRIM_FLAT` (cloud_lib): flat Ø130 × 3.4 disc at seat height (BRIM_TOP 126; rim 7.6 higher than dome), chamfers 0.4 top / 1.2 under, **prints upside down** (top on bed: no layer lines, no supports). Brim spigot dropped → Ring5 bottom **bead** 0.8 wide × 0.6 (0.2 overhang/side) into brim top **groove** 1.2 × 0.8 (bed-side channel, 1.2 bridge); solid **key block** at back (+Y) in groove, bead gap → rotation fixed. String holes stop 1.4 under top (`BRIM_SKIN`, clear of groove); upper strings −0.3. Mid cloud: groove from flat profile, upper-lip puffs kept at v1 dome-rim height (`BRIM_RIM_Z_V1`) → **X2 + top cloud unchanged** (identical to printed), 2.3–5.5 cloud over rim; lip cut uses MANIFOLD solver (exact wiped the cloud). Slide-in test: brim moves straight out of groove with 0 contacts (old dome collided). Reprint: 03 mid cloud, 05 brim, 06 Ring5. 0 overlaps
- **Brim press fit** (2026-10-28): old Ring5 can't seat on flat brim (wall lands on key block; old inner rib unused) → new Ring5 required. Bead → press fit, no glue: 1.5 tall, W − 2×0.08 wide (`PF`), groove 1.6 deep (1.8 floor left), key gap +0.08/side. No supports either part. Measured 0.08 gap, 0 overlaps. Reprint 05 + 06; mid cloud unaffected
- **Build order**: base_cloud → couch → mid_cloud → top_cloud → hat → rigging (→ balance)
- **Rigging v2** (2026-10-24): sticks sized to `STL/Basket.stl` ropes (measured Ø3.0): stick **Ø3**, pin **Ø2 × 4**, socket Ø2.4 × 4.5, brim bosses Ø6. Upper attach moved out r34 → **r52** (wider fan like sketch; tips no longer hidden deep under plate dome) → upper bodies ~41–42.5 mm. Socket cutter now starts 3 mm outside surface (steep ~62° sticks left 0.45 mm lip w/ 1 mm). Checks: 0 stick overlap w/ clouds/couch/brim/hat/bracket; balance ~401 g, back 21.6°
- **Cumulus clouds** (2026-10-24, ref = cumulus photo): puffs → `billow()` random ellipsoids (stretch 0.9–1.35 / 0.85–1.2 / flatter 0.72–1.0, Z-rotated, volume kept, own `BILLOW_RNG`). Hierarchy: base keeps layout draws but emits every 2nd cluster/perimeter billow (×1.15–1.2), texture every 4th; mid body rows → 4 dominant masses r 14–18 + 3 medium; top body grid → 2 masses/level (12 mm levels) r 13–17 + 6 medium, crown every 2nd ×1.3. `cumulus_finish()` after union remesh: opening `OPEN_D` 3.5 → closing `SOFT` 7 → gentle Perlin undulation (`UNDUL_SIZE` 16, `UNDUL_DEPTH` 0.6) → remesh → Laplacian smooth ×8; all before fit cuts (seats/sockets/pad/groove exact). Base 137 × 122 × 73, 263 cm³; Mid 94 × 48 × 75, 120 cm³; Top 81 × 41 × 77, 117 cm³. All manifold, 1 island, 0 overlaps; X1 (12.8, 51.2) top 72.8, X2 top 136.1. Balance ~431 g, **back 17.0°** (footprint back edge shrank), front 28°, sides ~27°
- **Hat stripe wobble** (2026-10-24): ref movie hat stripes swell more on one side, flatter on the other, alternating per stripe (was symmetric bulge + straight 2° lean). `HAT_WOBBLE` 2 mm + `wobble_dx(z)` in cloud_lib, applied **inside `lean()`** (per-slice X shift, sine 0 at seams → joints/clearances unchanged; everything leaned — rings, cap, brim spigot, top cloud pad cutter, ring nub/dimple, brim tabs — follows). Wide side (front view): Ring5 left, Ring4 right, Ring3 left, Ring2 right, cap left. Rigging r_edge + tab points include wobble. Checks: rings/brim 0 overlap, pad glue gap 0.13, sticks clear; balance unchanged (~430 g, back 19.0°)
- **Soft clouds** (2026-10-24): clouds read as pimply (tiny sphere bumps, hard creases) vs `STL/Cloud.stl` (soft blended lobes). Fix: (1) tiny puffs → sunk-in lobes: base cluster puffs 0.3–0.45r → 0.5–0.65r (offset 0.75–0.9r → 0.55–0.7r), base texture r 4–7.5 → 7–10 (sunk f 0.8–0.9); mid texture r 4–6 → 7–9; mid column lumps 0.45–0.6r → 0.6–0.72r; top texture r 4–6 → 7–9.5 (sunk). Same random call count → layout kept. (2) `soften()` in cloud_lib = morphological closing (grow SOFT, voxel remesh, shrink SOFT, remesh) right after cloud remesh, before cuts → creases filleted. **SOFT 4 mm** (2.5 too subtle). All clouds manifold, 1 island, 0 overlaps. Balance ~430 g, back 19.0°
- **Cloud column v2** (2026-10-24): column was straight + pinched (read as curving in under hat). Now **')' shape bowing away from couch**: base rear mound uses curved lean `MOUND_BACK` 18 (sin ease: sweeps back fast low, vertical near top; replaces straight 8° MOUND_TILT) + layers no longer taper (r 13→12.5, no waist) → X1 moved (12.8, 38.2) → **(12.8, 51.2)**, top z 74.2. Mid column: quadratic curve X1 neck → body behind brim, `COL_BOW` 6, puffs r ~12–14 + side/back lumps (own RNG(5)). BaseCloud 134 × 123 × 74, 252 cm³; MidCloud 99 cm³. All 1 island, 0 overlaps. Balance ~425 g, back **19.0°**, front 28.5°, sides 26–27°
- **Hat raised** (2026-10-24): `HAT_RAISE` 22 in cloud_lib (BRIM_Z 88 → 110) → brim rim sits at mid cloud top (was mid-cloud); couch top 47 → brim underside ~116–123 (~70–76 mm gap ≈ 2× couch height, like ref: room for kid standing on arm). Mid cloud body puffs fixed, ledge/lip/groove follow brim (ledge rose → neck split from body → added bridge neck→body) → MidCloud 94 × 58 × 76, 1 island; X2 top z 135.3. TopCloud 85 × 40 × 80, 113 cm³ (follows ring #4 up). Bracket BR_Z0 = 72 + 0.45·raise (z 81.9). Sticks: lower 46.7 / 38.8, upper ~45.5–46. Balance ~414 g, COM z 130, tips back **19.4°**, front 27.4°, sides 26–27°
- **Rigging v3** (2026-10-24): brim bosses → **6 flat tabs (peninsulas) off spigot inner edge, flush w/ spigot top z 108** (edge r 42.7), 3 mm thick (z 105–108). Round lug R3.5 centered r 38.2 (inset 1 mm extra so tilted hole exits inside tab), root 0.3 into slanted spigot wall (more pokes out into Ring5), leaned w/ hat. Angles 0°/±30° per side. Brim end: **pin 2.5 mm, socket = through-hole** (blind hole left ~0.1 skin); pin tip z 107.3, hole hidden inside Ring5. Upper bodies ~35.6–36.3 mm. 0 overlaps (brim/ring5 0.003 mm³ corner)
- **Couch lowered** (2026-10-24): couch size unchanged; seat drops 25% w/ clouds — COUCH_Z 14 → 11.25, couch bottom z 8.25 (top 47), pocket floor 7.7 (0.55 nestle gap). Puffs around couch (core, side/front lobes, perimeter, hug ring, texture) z ×0.75, r ×0.91 (LZ/LR in base_cloud.py, ~−25% vol); back corners + rear mound kept. Base cloud 134 × 116 × 71, 232 cm³ (was 339). X1 auto @ (12.8, 38.2), top z 71.2. Lower sticks now 38.1 / 30.1. Balance ~402 g, tips back 21.6°, others ~28–29°

- **Controls v1** (2026-10-24): `Scripts/controls.py` (run after rigging; drills couch slits), collection `Controls`. Layout per `Images/Couch.jpg` (image left = −X):
  - `Controls_Plate_Brass`: plate **30** × 16 × 3 (PLATE_W 24 → 30 for shifter; couch slot + cloud dent follow) + steering column Ø2.6 (top cap + Ø2 hub pin along wheel axis), shifter Ø2 far left (x −13.5), square pedal (x −5.5) + round pedal (x 4.5) facing front. Prints upright
  - `Wheel_Brass`: Ø14.8 ring + 3 spokes (none toward column) + hub, hole Ø2.4; faces Cat, plane 30° from vertical; flat side → prints flat
  - `Lever_R_Brass`: linkage rod (end balls) + 3 levers (x 5.8 / 9.6 / 13.4); `Lever_L_Brass`: 1 lever (x −9.5). Flat **tongue** 1.8 thick, 4 deep slides into **couch slit** at seat-cushion/base crease (z 22) → levers read as coming out between cushion + base. Flat bottom → upright print
  - **Knobs separate (own colors)**: Ø4.4 balls / 4 × 3.2 × 5 paddle, flat bottom + blind hole Ø2.4 slips over rod end: `Knob_Shifter_Silver`, `Knob_R1_Silver`, `Knob_R3_Silver` (paddle), `Knob_R2_Dark`, `Knob_L_Dark`
  - **Pedals separate** (`Pedal_Square_Brass` 5 × 5, `Pedal_Round_Brass` Ø6, 1.6 thick): plate pedal rods end in **40° slanted tops** (face up + toward Cat's feet, z 18.5); pad glues on slant, 0.6 pocket locates rod tip (0.15 glue gap). Print flat, top face down
  - Rods Ø2 = printable min (movie thinner). 0 overlaps w/ couch, cloud, sticks, each other
- **Leg room + padded backrest** (2026-10-24): couch size kept (71.5 × 39.6 × 38.7, supports width kept). Back cushions removed (ref has none) → **padded backrest** 9 thick (was frame 7 + cushions), 2 halves overlap 3 at center = soft dip; seat cushion runs to backrest. Rear lower sticks attach (17.5·S, 10.5·S) = backrest top. Plate-mounted controls moved forward: plate **30 × 26** (PLATE_Y: back edge 10 under couch), rods `CTRL_Y` −32 (~12.5 mm in front of seat edge), shifter y −33.5. Base cloud **controls valley**: puffs centered in `CTRL_ZONE` (plate ±9 sides, +6 front) clamped so tops ≈ plate top → plate ~flush (edges 1–2.5 mm). Crease levers unchanged. All 1 island, 0 overlaps; balance ~428 g, back 16.8°
- **Controls pinned into cloud** (2026-10-24): **plate removed** (no couch slot, no cloud dent/valley; PLATE_* constants gone). Front cloud kept whole; `Column_Brass` (Ø2.6 + cap + Ø2 wheel pin), `Shifter_Brass` (x −13.5, y −33.5), `PedalRod_S/R_Brass` (slanted tops) are separate rods at y −32, each bottom end **6 mm into a vertical hole** (rod + 0.2, 0.5 deeper) drilled from the local cloud surface (`cloud_rod()` ray-casts surface). Wheel, pedal pads, knobs, crease levers unchanged. 0 overlaps; balance ~431 g, back 17.0°
- **Tall lever = hand brake** (2026-10-24, ref close-up): paddle block → Ø2 rod leaning 1.2 forward to kink (z 33, `R3_BEND/R3_KINK`) + Ø3 × 1.2 clamp collar, then straight up; `Knob_R3_Silver` = small cap Ø3.2 × 2.4 (blind hole, 0.6 top skin). STL 20 renamed `20_KnobR3Cap_Silver`
- **Bracket split + sticks fused** (2026-10-25; loose sticks hard to print/glue): bracket split at mid-height (z `ZM`). `Bracket_Upper_Brass` = upper half + 6 upper sticks fused (2.5 mm pins → brim tabs), prints cut face down, sticks up (~31° lean). `Bracket_Lower_Brass` = lower half + 4 lower sticks fused (4 mm pins → couch sockets), exported flipped (cut face down). Fused ends run `FUSE` 2 mm into half; no bracket sockets. Alignment: **2 separate dowels** Ø2.4 × 3.6 (`Dowel1/2_Brass`, STL 12b, print 2 + spares) in blind holes Ø2.8 × 2 deep in BOTH cut faces (front/back bars, x 0) — pocket-hole style, both halves print flat on cut face (pegs used to need support). Halves glue at cut; cut edges chamfered 45° (`SEAM` 0.7) → intentional 1.4 × 0.7 V-groove at the glue line (+ glue squeeze-out room). 0 overlaps
- **Rigging v4 = decorative strings** (2026-10-25): printed sticks too brittle (and can't carry hat) → dropped. **Strings = Ø1.75 filament cut by hand + glued**; clouds carry all load (mid + top clouds required again). `Bracket_Brass` one piece again (no split/dowels/seam). Ø2.4 holes along each string line: couch 4 (unchanged), bracket 4 bottom + 6 top (4.5 deep), **brim tabs removed → 6 blind holes in plate underside at r 43.8** (moved in from r 50, 2026-10-25: flat seat just outside center opening, ~0.8 wall to inner edge) (0°/±30° per side, leaned/wobbled w/ hat), ~1.6 deep along string, 1 mm top skin. `String_Lower/Upper*` = preview objects (Ref, NOT exported). Visible string lengths: lower 46.7 / 38.0, upper ~45.3–46.1 (+ ~4 into bracket, ~4 into couch, ~1.3 into brim). 0 overlaps
- **X2 pedestal** (2026-10-26): X2 nub stood on edge of mid hump (cloud fell ~10 mm away behind/sides, nub only sunk 4 → back of nub base exposed, top cloud wobbly/pin breaking). Now like X1: one r12.5 puff centered under X2 @ z117 (added last → rest of cloud unchanged) + nub sunk 8 (`top_z` r5, same as X1). Collar around nub vs emergence: r6/8/10 = −1.6/−3.1/−5.5 mm (X1 −1.7/−3.1/−5.2). X2 top 136.08 → 136.59. MidCloud 122 cm³, TopCloud 116.8 cm³ (seat re-conformed), both manifold, 0 overlaps
- **Build order**: base_cloud → couch → mid_cloud → top_cloud → hat → rigging → controls (→ balance, export_stl). couch.py cuts base cloud → always rerun from base_cloud

## Print files (`STL/Print/`, `Scripts/export_stl.py`, run LAST) — 2026-10-24
Each part in print orientation, centered, z0 = bed, mm. **Slicer-safe cleanup** per part at export (Bambu flagged couch/clouds: boolean zero-area slivers → non-manifold + reversed faces): weld 0.01, dissolve degenerate, delete pinch faces + refill holes, recalc normals; verified all 35 STLs 0 degenerate / 0 non-manifold / 0 reversed at weld 1e-5…0.01.
| File | Orientation | Notes |
|---|---|---|
| 01_BaseCloud_White | upright | flat bottom; supports under puff overhangs |
| 02_Couch_Red | upright | flat bottom |
| 03_MidCloud / 04_TopCloud | upright | supports; **optional** (clouds-free test first) |
| 05_Brim_White_upsidedown | **upside down** (top on bed) | flat brim v2: no supports, no print brim; Ring5 bead press-fits top groove (1.6 deep, key block at back) |
| 06–09 Rings 5/4/3/2 | upright (Ring5: 1.5 press-fit bead on bottom, 0.08/side) | Ring4 has back nub (cloud dimple) — clouds-free variant TBD |
| 10_TopCap_Red | upside down | flat top on bed |
| 11_Bracket_Brass | flat | strings: Ø1.75 filament into Ø2.4 holes (couch, bracket, brim underside), glue |
| 15_Wheel_Brass | flat (flat side down, horn cap up) | blind hole onto bent column filament end |
| 16_LeverR / 17_LeverL_Brass | upright (tongue down, sockets up) | tongue into couch crease slit; filament shafts into sockets |
| 18–20 Knobs _Silver, 21–22 _Dark | upright (flat bottom) | **no supports** (cone-tip hole); over shaft ends: 18 shifter, 19 R1, 20 R3 cap, 21 R2, 22 L |
| 23_PedalSquare / 24_PedalRound_Brass | flat (top face down, socket up) | onto pedal filament tops |
- Clouds-free test plan: print all but 03/04, dry-fit, tap/twist test; if OK → clean base cloud (no X1 nub, reshaped mound) + Ring4 w/o nub

## Controls shaft cut list (Ø1.75 filament or 1/16" brass, controls v2)
Left/right = seen from the front (couch front, −Y). Sockets Ø2.4 (all base cloud holes Ø2.4, 6.5 deep). Glue.
Insert = how far the shaft goes into each part (0.2–0.5 short of the hole bottom, glue room). **Cut length = visible + both insert depths.** Cut ~0.5 long and trim if unsure.
| Shaft | From → to | Visible (mm) | Insert each end (mm) | Cut length (mm) |
|---|---|---|---|---|
| Column | base cloud center hole → steering wheel hub (15), **bent 60°** | 29.7 | cloud 6.0 + wheel 1.6 | **37.3** |
| Shifter | base cloud hole far left (viewed from front) → silver ball knob (18) | 23.7 | cloud 6.0 + knob 1.0 | **30.7** |
| Pedal square | base cloud hole left of column (viewed from front) → square pedal (23) | 3.0 | cloud 6.0 + pedal 2.6 | **11.6** |
| Pedal round | base cloud hole right of column (viewed from front) → round pedal (24) | 3.7 | cloud 6.0 + pedal 2.6 | **12.2** |
| R1 | Lever_R (16) socket left / inner (viewed from front) → silver ball knob (19) | 7.9 | lever 3.2 + knob 1.0 | **12.1** |
| R2 | Lever_R (16) socket middle → dark ball knob (21) | 10.9 | lever 3.2 + knob 1.0 | **15.1** |
| R3 hand brake | Lever_R (16) socket right / outer (viewed from front) → silver cap (20) | 14.0 | lever 3.2 + cap 1.0 | **18.2** |
| L | Lever_L (17) socket → dark ball knob (22) | 6.4 | lever 3.2 + knob 1.0 | **10.6** |
- **Column bend:** mark **33.3 from the bottom end** (= 6.0 in cloud + 27.3 above cloud), bend 60° toward the Cat (couch); ~4 mm left past the bend goes into the wheel hub (2.5 visible + 1.6 insert). Silk filament snaps if bent cold → warm the bend (hair dryer / heat gun low) or use brass for the column.
- Pedals: 2 short pieces (11.6 / 12.2) — 12.2 for both is fine if trimmed on dry fit.

## Filament string cut list (Ø1.75 filament, rigging v4)
Left/right = seen from the front (couch front, −Y). Holes Ø2.4: couch + bracket 4.5 deep, brim underside 1.6 deep.
Insert depth = hole depth − 0.5 (glue room). **Cut length = visible + both insert depths.** Cut ~0.5 long and trim if unsure.
| String | From → to | Visible (mm) | Insert each end (mm) | Cut length (mm) |
|---|---|---|---|---|
| L1 | left front (viewed from front): couch left arm roll top → bracket front bar (left) | 46.7 | couch 4.0 + bracket 4.0 | **54.7** |
| L2 | left back (viewed from front): couch backrest top (left) → bracket back bar (left) | 38.0 | couch 4.0 + bracket 4.0 | **46.0** |
| L3 | right front (viewed from front): couch right arm roll top → bracket front bar (right) | 46.7 | couch 4.0 + bracket 4.0 | **54.7** |
| L4 | right back (viewed from front): couch backrest top (right) → bracket back bar (right) | 38.0 | couch 4.0 + bracket 4.0 | **46.0** |
| U1 | left front (viewed from front): bracket left bar (front) → brim hole left-front | 45.0 | bracket 4.0 + brim 1.1 | **50.1** |
| U2 | left middle (viewed from front): bracket left bar (middle) → brim hole left | 45.7 | bracket 4.0 + brim 1.1 | **50.8** |
| U3 | left back (viewed from front): bracket left bar (back) → brim hole left-back | 45.0 | bracket 4.0 + brim 1.1 | **50.1** |
| U4 | right front (viewed from front): bracket right bar (front) → brim hole right-front | 45.1 | bracket 4.0 + brim 1.1 | **50.2** |
| U5 | right middle (viewed from front): bracket right bar (middle) → brim hole right | 45.8 | bracket 4.0 + brim 1.1 | **50.9** |
| U6 | right back (viewed from front): bracket right bar (back) → brim hole right-back | 45.1 | bracket 4.0 + brim 1.1 | **50.2** |
- Lower strings: 2 lengths (front **54.7**, back **46.0**) → cut 2 of each.
- Upper strings: ~50.1–50.9 (flat brim v2; was 50.4–51.2); middle ones (U2, U5) longest. Left/right differ ≤ 0.1–0.2 because of the hat lean, so simplest = cut all 6 at **50.9** and trim U1/U3/U4/U6 ~0.8 after dry fit.
- Order: glue lower strings (couch → bracket) first, then upper (bracket → brim) once hat sits on the clouds.

## Print / tolerance notes
- All parts ≤180 mm any axis
- Default fit clearance 0.15–0.2 mm/side (tune after test print)
- Print test coupon for pin/socket + keyed lip before full parts

## Open questions
- Stripe count/heights final OK?

## Popcorn bucket spin-off (2026-10-26)
Folder `Pop Corn Bucket/`. Same hat look (5 stripes, bulge, wobble, 2° lean) upright, open top, **brim = solid flared foot** (flat bottom, brim arc on top). One piece, no ring joints. Built in `CanInHatCouch.blend` collection `PopcornBucket` (object offset x 400).
- Scripts: `bucket.py` (geometry; XY 1.22× hat radii, H 170, wall 2.4, floor 2.4, 45° floor chamfer, rim 3.6 round top) → `render.py` → `export_stl.py`
- Size: top Ø~168 outer (6.6 in), brim Ø158.6, H 170 (6.7 in), footprint 171 × 168 → fits A1 mini. 7 in top won't fit 180 bed w/ lean+wobble
- ~302 cm³ solid model, capacity ~2.3 L. Max wall overhang 39.6° → no supports
- Stripe seams = horizontal planes → each layer 1 color → 5 filament swaps. `STL/Color_*` parts share offset → load together as one object w/ parts in Bambu; `PopcornBucket_OnePiece.stl` = single-color
- **X2D variant** (2026-10-26, bed ~256): `PB_TAG = "_X2D"` before exec (bucket/render/export). XY 1.476, H 190 → top Ø203 (8 in), brim Ø192, H 7.5 in, footprint 206 × 203, ~454 cm³, ~3.8 L, max overhang 41.9°. Collection `PopcornBucket_X2D` (x 650). STLs in `STL/X2D/`; A1 mini ones moved to `STL/A1 mini/`
- **Smooth interior** (2026-10-26, both sizes): inside = plain leaned cone (no stripe bulge/wobble; wobble fades outer→inner by radius in `build()`), wall 2.4 at seams up to ~6 at bulges; rim = round top across full rim width (bulge + W, no inner chamfer). A1 mini ~450 cm³ model / ~2.1 L; X2D ~697 cm³ / ~3.5 L. Overhangs unchanged (39.6° / 41.9°)
