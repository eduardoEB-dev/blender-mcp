# Hermes Caduceus Staff

## Context
- Blend: `Projects/Staff/Blender/Staff.blend`
- Current part: TBD
- Next: TBD


Ref: [Images/Hermes Caduceus Staff Assembly Guide.png](Images/Hermes%20Caduceus%20Staff%20Assembly%20Guide.png) (concept only — AI image, dims approximate/inconsistent)
Blender: [Blender/Staff.blend](Blender/Staff.blend) — all modeling here.

## Goal
3D-print **top assembly** (ball + connector + wings + snakes) and **bottom cap** for a wooden dowel shaft.
- **Deadline: Oct 31 2026 (Halloween)** — time crunch, today Oct 29
- Used by a kid → no sharp points/edges

## Shaft (bought, not printed)
- 5/8" (15.875 mm) round wooden dowel — use as real dia
- Painted purple (only painted part)
- Dowel length irrelevant; cut to suit 30" overall

## Overall
- Overall height: **30"** (top of ball → bottom cap tip)
- Wingspan: 7" (~178 mm) tip to tip
- Wing height: 3.5" (~89 mm)
- Center ball dia: **1.75"** (44.45 mm)
- Top ball: **round sphere** (not teardrop)
- Snake section height: **5"** (~127 mm)

## Material / finish
- **Sunlu PLA Silk Gold** — no paint, no sanding (keeps silk sheen)
- Print surface = final surface → detail must be in the model; hide seams/glue joints
- Silk PLA: weaker layer adhesion → orient load paths along layers where possible

## Printers
- Bambu **X2D** + **A1 mini** (A1 mini bed 180×180×180 mm)
- Split parts across both to print in parallel
- Snakes: X2D OK

## Parts
| Part | Qty | Printer | Notes |
|---|---|---|---|
| Top Ball | 1 | A1 mini | sphere + neck collar merged (extra ring from ref merged in); glued to connector top |
| Center Connector | 1 | A1 mini | blind dowel socket from bottom (dowel stops inside); wing slots on sides; lower collar/rings merged in; snake head mounts underneath |
| Wing halves | 4 | X2D (A1 mini OK) | R/L × Front/Back; flat inner face on bed; detailed outer faces; glued w/ pegs |
| Wing pegs | 8 | either | 3.9 sq × 3.6 cubes, align halves (not part of wings → no supports) |
| Left Snake | 1 | X2D | head glues to connector underside; body wraps around dowel, not attached to it |
| Right Snake | 1 | X2D | mirror |
| Bottom Cap | 1 | A1 mini | dowel socket; rounded tip |

Snakes: see Snakes section (SVG size 7.8" overrides 5").
Spacer Ring from ref → dropped (merged into connector/ball).

## Top assembly
Stack top→down: ball (+collar) → connector (+wings in side slots, +lower collar) → snakes hanging below.
- Dowel slides up into connector bottom socket, stops inside; glue
- Ball glues onto connector top
- Glue wing halves first (pegs in pockets), then push wings in **from the side** (peg into socket); glue
- Order vs top ball no longer matters
- Snake heads glue to connector underside; dowel passes between the two snakes

## Connector
- Dowel socket: 15.875 mm + clearance (~0.3–0.4 mm, tune), blind
- Slider slots (dovetail/T-slot) on each side, open at top, closed bottom stop
- Underside: 2 snake head mount pads/sockets
- Ref "two halves clamp" → not needed (dowel stops inside, one piece)

## Wings
- Stylized feathered Hermes wings, upswept, curled tips
- Each wing ~3.5" wide × 3.5" tall
- **Feathers detailed both sides**: each wing split in 2 halves at mid-plane (y 0), glued
- Each half: flat inner face on print plate, no supports
- Alignment: 4 square pockets per half face (4.3 sq × 2 deep) + separate printed pegs (3.9 sq × 3.6)
- Root = slider tab matching connector slot, split between halves
- Print flat

## Snakes
- 2 separate snakes, mirrored, form double helix around dowel (cross ~2–3×)
- 5" tall section
- Heads at top, **facing each other**, glue to **very bottom** of connector neck (wings need the space above)
- Body clears dowel (doesn't touch/attach); assembled by passing dowel between them
- Tails taper, rounded ends (kid-safe)

## Bottom Cap
- Socket for dowel end (15.875 mm + clearance)
- Profile: collar ring → bead → bulb → taper → **rounded tip** (not pointed)
- Height: 2–3" (start ~2.5")

## Print settings (ref, adjust)
- Layer 0.16–0.2 mm (finer on wings/snakes for detail)
- Walls 4–5, infill 15–20% gyroid/cubic
- Supports as needed (wing + snake overhangs)
- Assembly: gel superglue (CA) — sufficient, no special glue features needed

## Build (scripts → live Blender, BlenderMCP socket 127.0.0.1:9876)
- `Scripts/staff_lib.py` shared constants/helpers; layout z0 = cap tip, z = 762 = top ball top, front -Y, wings ±X
- `Scripts/preview.py` → `Renders/`
- Order: connector → top ball → bottom cap → wings → snakes (one part at a time, shown assembled)

### Connector (done v1, `connector.py`)
- Ball Ø44.45 center z 698.67, equator band Ø45.85
- Top (v3, matches ref): single ring Ø18 (face z +30, 45° underside) → pin Ø8 × 6 into top ball
- Neck under ring shortened 4 (v7): ring face +34 → +30, top ball 4 lower; connector center z unchanged
- Upper body (v3): no shaft — Bezier flare from Ø14 under ring, concave → convex, to full Ø44.45 at equator (urn/onion); lower half stays spherical
- Bottom (v4, matches ref): sphere to 45° pt → single ring Ø34 × 5 → concave neck curve (45° start → vertical) → straight neck Ø22 → bottom ring Ø23.6 (+0.8 radial, curved step) ~4.5 tall, bottom face z −45 (abs 653.67)
- Snakes attach at very bottom of neck (keep wing area clear)
- Dowel socket Ø16.225 (0.175/side), blind to z +4, 45° cone ceiling (no bridge)
- ~~Wing slots (top-down dovetail)~~ → replaced by side sockets Ø7.4 teardrop, z +9 (see Wings)

### Top ball (done v1, `top_ball.py`)
- Sphere Ø31.75 (1.25"), top z 758 (29.84"); top ball = highest point again (wing tips z 752.9)
- v2: no collar — sits directly on connector ring; foot Ø18 = ring top, 2 mm 45° cone to sphere (print-safe); foot z 728.67
- Pin hole Ø8.4 × 6.5, cone ceiling
- Prints upright, A1 mini

### Bottom cap (done v1, `bottom_cap.py`)
- 63.5 tall (2.5"), max Ø30 bulb; tip → bead → bulb → neck → bead → top collar Ø28
- Rounded tip, Ø9 flat (kid-safe, stands); prints upright tip-down, overhangs ≤45°, no supports, A1 mini
- Socket Ø16.225, 30 deep (floor z 33.5), open top

### Wings — arm + feathers from traced SVG (`wings.py`, `svg_wing.py`)
- Feathers: user-traced `G:\gimp-mcp\Projects\SVG\Staff\Final\Left_Wing.svg` (mm, ref_ball Ø44.45, arm, row1 a–d, row2 a–g, row3 a–h + spines)
- SVG wing span 119.4 from axis (≈9.4") → fit to 7": u' = 22 + (u−22)·0.687, v' = 5 + (v−5)·0.754 (SVG arm top 54.2 → our arm 42.1); our arm kept (SVG arm not used)
- Each feather: exact outline, near-flat face (dome 0.55), rounding only in 0.8 mm edge band (seam), spine ridge, light vane grooves (0.12 deep, 2.2 pitch); layered row3 (back) → row2 → row1 (front), within row a over b over c…
- Feather shapes unmodified; **row 3 shifted down 4.6** so top feather (row3_a) edge sits just under arm centerline; rows 1–2 unshifted (already under arm)
- **row3_h (bottom feather) removed**; row3_d–g replaced by outer feathers 4–8, gradual fan down under row3_c (ref): new #4 (36,8) −8° L46 w11.5; #5 (36,5) −26° L35.4 w11.5; #6 (32,2) −47° L27.8 w10.5; #7 (27.5,0)→(35.5,−19.6) w8.5 & #8 (23.5,0)→(24.9,−19.6) w7 unchanged; each layered just under the one above
- row3_a/b: tips sweep up (from 70%, +5) + pointed at top (row3_a softer 0.6, lower side ×1.8 wider (down to user line), then ×1.32 overall width; row3_b lower side ×0.8 narrower, moved down 2.5 next to row3_c); row3_c: softer point (0.5) + slight sweep (from 75%, +2.5) → rounded w/ nub; wing top now z 757.5
- Outer top 3 ends trimmed along one convex envelope curve (ref): u_max(v) through (93,13)→(99.5,25)→(105,40)→(107.5,58) [design]; row3_b ×1.05, row3_c ×1.12 longer to reach it → tips slant up and line up; soft-min trim (k 1.5) rounds corners
- row1_d: full visible feather (no curl), pointed tip like row2_a–d (lower edge curves up, tip raised)
- row2_e/f/g replaced by 3 hanging feathers (user sketch), roots under arm near ball, pointing down, ~30% shortened: (23.6,10)→(24.3,−5.7) chipped flat slanted bottom (ref), (29,11.5)→(30.8,−5.1) & (33.7,15)→(36,−4.2) tips pointed toward staff; 7.5 wide, shingled; #3 over row2_d
- Gap filler feather (user): (32,13.5)→(47.5,0.5), angled −40°, in gap below row2_d / right of hanging #3, 7.5 wide, pointed tip; layered under row2_d + hanging feathers, over row 3 (root hidden)
- row2_a–d tips curl up (from 60%, +3.5) under feather above + pointed at top (from 50%, smoothstep: only lower edge curves up, top edge untouched) + tip region raised 0.8 so it reads over feather above (row2_a under arm); row2_a raised 1.5 → top edge runs under arm (no gap near arm tip)
- Row 1 closed up: row1_a fixed; b/c/d raised 1.4/2.5/4.0 → all 4 touching out to ~2 from tips
- Global thickness taper: full near wing root (28,10), → 55% at outer ends (~82 mm out); outer tips ≈ 2 mm total (both halves)
- Rows lengthened along own spine from base (width kept): row 1 ×1.63 (user pick 37.2 → 39.9, then +10% of middle-row length ≈ 3.6 more coverage), row 2 ×1.64 (top tip reaches arm end |x| 71), row 3 ×1.33 (= arm length ~79, ≈2× middle)
- → span now ≈ 216 mm (8.5") tip-to-tip, wing 77.6 tall (z 674.3–751.9); half ≈ 96 × 78 (fits A1 mini)
- Thin backing strip under arm horizontal (h 1.6, below all feathers) fills pinholes
- **Interface v2 (side insert)**: connector slots removed → horizontal socket each side Ø7.4 teardrop top (no supports), axis z +9, blind to |x| 12
- Arm end follows ball surface +0.2 gap; round peg Ø7 (0.5 chamfer) from |x| 12.3 into arm, split between halves; push in from side + glue
- Overlap wing↔connector checked = 0

#### Last attempt (v2, `wings.py`) — shape traced from ref closeup
- Arm (ref red): out from ball → subtly back in toward staff while rising → up → curls outward → straight out horizontal; ends mid-wing (u 63); **horizontal run top surface = top ball center height z 742.1**; 2 lengthwise lines
- 3 feather rows on shared fan, roots hug arm inner edge: outer 15 (full, run past arm end to wingtip & fan up there), middle 14 (1/2), inner coverts 13 (0.3)
- No feathers over/above arm along its length; past arm end they fan up (ref green); top feathers emerge from under arm end, clip line sloped there
- Span tip-to-tip 177.8 (7"), height 79.2 (z 673.7–752.9), total thickness ~10 (front half 6.5 incl. tab head, back 5.0)
- Body clears connector r 23.4 → slides down past band, **except inside slot profile**: arm continues into socket, trimmed flush to connector surface (arm visibly plugs into ball)
- Arm cross-section **round** (half-tube per half → ~10 round when glued); tapers ~10 → ~5 thick along length
- Shoulder bulge (ref): upright part from z +24 to turn-horizontal (~+39) fattened +2 radius (smooth), path shifted ~1 toward staff → inner edge bulges ~3 toward staff
- Inside of bend (feather side, upright → horizontal): gradual curve via smooth-union of the 2 arm branches (k 5), **inside corner only** (outer side/top unchanged, top stays z 742.1)
- Arm tip: feather-like — last 15% thins to rounded nub r 1.2 (not sharp), end turns up slightly; tip at |x| ≈ 71
- Tab: in-slot part full height, top trimmed flush to connector surface; wing body in slot connects to it (no separate bridge)
- 4 peg pockets per half, all on arm (half thickness 5.0 there)
- Objects: Wing_R_Front/Back, Wing_L_Front/Back, WingPeg_R1–4 / L1–4 (red, shown in place)

### Snakes (v5, `snakes.py`)
- Source: user SVG `G:\gimp-mcp\Projects\SVG\Staff\Final\Left_Snake.svg` (front view, true scale via ref_ball): spine, outline, eye, mouth
- **Kept SVG size** (user): 198 tall (7.8", not 5"), body Ø12 → tapers to Ø3.2 rounded tail; z 463.2–665.7 (raised 8.4: mouths level w/ bottom ring)
- Smooth (no scales); eye bumps + open-mouth slit from SVG
- 3D path v4 (smooth, user: no ugly bends): above neck peak = SVG (planar y 0, pushed out); below = constant-rate helix (twist 517.5°, eased in over 35), neck-loop radius decays smoothly (45) to helix radius = dowel r + 0.3 + body r, steady z drop → **~1.4 turns/snake, 3 crossings**; body radius = SVG width, monotone taper + smoothed; v5: upper-neck push eases 1 → 0.7·DU with zero slope at neck peak (no handoff kink) + gaussian smoothing of ρ/z (cylindrical, no coil shrink); min bend radius 3.61× body r
- **Attach = glued to dowel** (body 0.3 off dowel along coils; glue mainly at tail — user OK); **not attached to connector** (user ref: heads beside bottom ring, small gap)
- Heads in side plane (y 0), facing each other across the connector bottom ring, snout ↔ ring gap 0.8; head + upper neck pushed out 11 (fades to 0 by 1st crossing)
- Right = left rotated 180° (helices never touch)
- Head: SVG silhouette pillow, half-width 3.5 snout → 5.5 back, round edges r7
- v1 flange/peg mount on connector → reverted (user: keep small bottom ring)
- Checks: manifold, L∩R = 0, ∩connector = 0
- ~~Prints upright, tail down~~ → failed (spaghetti on 2 mm tail tip, both plates)
- **Split v1 (`snake_split.py`, 2026-10-29):** level cut at a crossing where the snake is behind the other (+y): Left at 134 above tail (z 597.6), Right at 78 (z 541.6). Halves `Snake_<side>_Head` (prints as is) / `_Tail` (flipped 180° X), cut face on bed (108 mm²). 2 pin holes Ø2.0 × 6 along body direction, ±2.2 from spine (wall ≥1.66) → 10 mm pieces of 1.75 filament + CA. Originals hidden (source).

### Dowel cut length
- **669.2 mm = 26.35"** (cap socket floor z 33.5 → connector socket top z 702.67)

## STL export (`export_stl.py` → `STL/`, 2026-10-29)
- Print orientation, min z 0, mm; all manifold
- TopBall, Connector, BottomCap upright; Wing_* halves flat face down; Snake_Left/Right_Head + _Tail (split, cut face down; old Snake_Left/Right.stl obsolete); WingPeg_x8 (print 8 + spares)

## Open questions
