# Spitfire ModelCar — body separation strategy (Claude, 2026-12-14)

Status: **strategy + feasibility prototype done; stance + wheel mount DECIDED (2026-12-14, below)**; final numbers wait on Qwen Q-series (bounds, defects) and Codex C1 (wheel OD, stance). Production build = Codex **C2**.
Frame: mm, Z up, ground 0, x=0 centreline, FRONT=−Y, +X = car left.

## Evidence
- Source topology (`Scripts/b0_topology.py` → `Data/b0_topology.json`, MESH): **1 closed shell, 0 open, 0 non-manifold, 0 degenerate**, 652 cm³, outward normals. Self-intersections: UNVERIFIED (Qwen Q3).
- Profiles (`Data/profiles.json`): sill-bottom edge z ≈ 15.0–15.9 at |x|=40 along the whole length; underbody pan to z ≈ 9.7 at the centre; beltline z 49–53; cowl ≈56 (y −35…−15); windshield y −30→−5, top 77.6; cockpit opening x ±34, y −5…+33; seat-back tops z 62.5 (y 35–40); roof hump y 55–62, z ≈58; steering wheel +X side, y ≈0.
- Prototype (`Scripts/b1_body_proto.py`, rough box/cylinder cutters, Blender Manifold boolean on the **full-res** mesh): each cut 2–4 s; all results watertight (0 open / 0 non-manifold). Body 485 cm³, 240×95×57; underbody 33 cm³; interior 65 cm³. File `Blender/Spitfire_BodyProto_v001.blend`; renders `Renders/2026-12-14_body-plan/proto_*.png`. **Not production geometry.**

## Strategy (proposed; user/Claude approval before C2 runs)
1. **Solid body, not a thin shell.** The source is a valid solid → body = source minus cutters, printed with walls + sparse infill. No offset/hollowing of a 2.5 M-tri AI mesh, no global remesh; exterior stays verbatim except at cuts. Lowest-risk path for the deadline.
2. **Underbody split at z = 15.0 (flat).** The seam runs along the natural sill-bottom edge, seen only from below. Body bottom = flat print face. Black underbody/chassis = source ∩ (z < 15): keeps the original floor/exhaust shape, 5 mm thick, glued with 3 loose square keys.
3. **Wheel wells (main risk: tires fused to wells).** Remove the source wheels with *profiled* cutters, not plain cylinders:
   - **Cutter radius R_new + 0.5 = 20.5 is authoritative** (R + 1.0 would shave the tight arch edges at r ≈ 20.6). Inboard part (|x| 30.03 → tire outer face): disc r 20.5 about the new centre ∪ disc (old R + 0.3) about the old centre, plus a box y ±20.5 down to z < 15, so the well is open at the bottom.
   - outboard part (tire face → |x| 49): side-view profile = disc(old R − 0.2) **minus the fender silhouette**, so hubcap/tire leftovers go but the visible arch lip is never cut. The prototype's plain cylinder left hubcap slivers outside x 45.6.
   - front fender lip overlaps the tire top by ~3 mm (tucked, from outboard) → keep it; it does not block the vertical wheel insertion below.
4. **Wheel mount = body U-slot (AUTHORITATIVE, D13; supersedes the chassis blind sockets in `wheel_params.json` "interface").** Numbers in the *Wheel mount spec* below.
5. **Cockpit / interior:** interior = source ∩ cockpit prism (x ±33.5, y −3…+44, z 18 → top). This gives an interior tub with the **original seats, steering wheel, shifter, tunnel**, printed black, dropped in **from above** (open roadster cockpit, vertical path), glued on the z = 18 floor. **No keys:** the body floor is only 3.0 mm (z 15–18), so no pockets; the prism walls (0.25 mm/side) locate the tub = self-aligning flat glue joint. Chassis keys sit outside the cockpit footprint (y ≈ −90, −35, +88). Steering wheel: split off as IN4 if it is too thin/fragile to print in the tub.
   - Dash (y ≈ −25…−8, under the cowl) stays in the body → recess its face 1.5 mm and glue on a black dash panel (IN3) from the cockpit side before the tub goes in.
6. **Windshield:** cut the source windshield above the cowl (y −33…−3, z > 56.5, |x| < 40, minus mirror/wiper detail as needed) → flat glue land on the cowl with 2 pin holes; the new red frame G1 + 0.5 mm PET (slot = sheet + 0.15/side) sits there. The windshield box must be cut **before** the cockpit prism so no glass lands in the interior part.
7. **Roof bundle:** cut flat at deck level (y 44…66, z > ~53.5) → IN6 black part, 2 pins.
8. **Bumpers / lights / handles:** the next cut pass after Qwen Q6 bounds: bumper = source ∩ local box → silver part, body gets a flat pocket + 2 pin holes; lights as recessed inserts; the extra door handle is ground flush locally (small local exterior repair, gate G5d).

## Stance — DECIDED: A (keep source body, axles at z = 20) (D14)
Evidence `Scripts/b2_stance.py` → `Data/b2_stance.json` (OD 40, Codex's c1_arch metric):
| OD 40 | A: body as source, axles z=20 | B: pitch −0.80° + lowered, concentric with source wheels |
|---|---|---|
| min radial gap (lip / well) | 0.81–1.28 / 0.64–0.89, all positive | front lip 0.0, **well −0.5 (interference)** |
| arch gap above tire (median 45–135°) front / rear | 4.1–4.3 / 3.9–4.2 (even) | 1.6–2.0 / 3.1–3.3 (uneven) |
| ground clearance / height | 9.73 / 77.58 (spec) | 7.34 / 75.69 (off spec) |
The apparent 0.84° pitch is the AI's oversized front tires, not body pitch. Pitch correction rejected; my earlier recommendation withdrawn.

## Wheel mount spec (D13) — body frame = MASTER frame
Wheel (C1, fixed): OD 40, width 14, centre (±38.2305, −68.96 | +60.96, 20.0); wheel back plane |x| = 30.0305; W3 pin Ø4.0 × 9.4, wheel socket Ø4.4 × 5.0 (pin 4.7 in wheel, 4.7 protruding).
- **Hub pad:** union a cylinder Ø27, axis X, from |x| 30.0305 inward to |x| 26.0 into the body at each axle centre BEFORE the slot cut → a guaranteed flat, vertical glue land (lateral positive stop). The well cutter's inboard face is the plane |x| = 30.0305.
- **U-slot** in the pad + body: width w = 4.0 + 2c (c = K1 winner; default 0.20 → 4.40), depth in x 5.0 (|x| 25.03…30.03; 0.3 end gap), walls vertical from the body bottom z = 15.0 up to a semicircular top of radius w/2 centred at z = 20.0 − c. Under load the pin seats in the apex → **pin centre at exactly z = 20.0**, self-centring in y (± c play only below the apex). Load path: body weight → slot apex → pin → wheel → ground.
- **Retention (no vertical shift):** a loose **filler block** (w − 0.3 × 4.7 × 2.9) glued into each slot under the pin (z 15.0 → 17.9; pin bottom 18.0 → 0.1 gap). Pin trapped apex↔filler; CA on pin + land makes it permanent. No chassis tabs, so the chassis top stays flat and prints top-face-down. The chassis wheel cutouts keep ≥ 0.3 mm to the wheel back plane (inner face |x| ≤ 29.7).
- **Insertion path:** body upside-down; wheel assembly (tire + wheel + pin glued) moves straight along Z into the open slot while the wheel back land slides on the flat pad. The well is open at the bottom (cutter box ±21 in y around the axle); the tire's widest point (y ±20 at axle height) passes the tightest arch-edge spots (r ≈ 20.6 at ~5° above horizontal) with ≈0.5 mm. C2 must verify with sampled poses (G5b).
- **Coupon K1 (warranted, ~15 min print):** the slot prints as a vertical channel with a bridged arched top, unlike K0's round sockets, and its apex sets ride height → 3 slots c = 0.15 / 0.20 / 0.25 in one upright block (printed like the body), pin centre 5.0 above the block bottom (= production z 20 − 15) + 3 filler blocks, reusing K0 pins. Check: pin seats in the apex without forcing, filler slides in under the pin, measured pin-centre height = 5.0 ± 0.1.

## Assembly sequence (each step has a straight, accessible path)
1. W1 tire glued onto W2 wheel (axial stop), axle pin glued into the wheel back. ×4
2. Black dash panel glued into the dash recess (from the cockpit, before the tub).
3. Interior tub down into the cockpit from above; keys + CA on the z 18 ledge.
4. Body upside down: wheel assemblies up into the U-slots (from the open bottom), glue.
5. Filler blocks glued into the 4 slots under the pins; chassis plate onto the body bottom (3 keys, outside the cockpit), validated with all wheels installed.
6. Windshield frame + PET (clear-safe adhesive), roof bundle, bumpers, lights, mirror.
Check in C2: the body is cut with the prism at x ±33.5 and the tub's side walls are trimmed 0.25 mm/side (tub ±33.25), so the tub drops in with 0.25 mm/side glue clearance; wheel tops clear the well while moving up (well r = R+1).

## Print plan (estimates; Bambu numbers later)
| Part | Orientation | Supports | Est. |
|---|---|---|---|
| Body (red) | upright on flat z=15 bottom, 240×95 fits plate | tree, build-plate only: well ceilings + nose/tail undersides (hidden) | 10–13 h, 3 walls, ~12 % infill |
| Underbody/chassis (black) | flat top face down | none | ~1.5–2 h |
| Interior tub (black) | upright on z 18 floor | some under steering wheel/seat lips | ~3–4 h |

## Open for C2 / decisions needed
- Stance A vs B (after the C1 arch study).
- Steering wheel in the tub vs separate.
- Exact cockpit prism outline from the Qwen Q5 sections (door inner walls ≥ 1.6 mm; doors are solid ~13 mm here).
- Bumper/light cut boxes from Qwen Q6.
