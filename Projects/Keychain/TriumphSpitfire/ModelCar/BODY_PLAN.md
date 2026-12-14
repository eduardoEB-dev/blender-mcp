# Spitfire ModelCar — body separation strategy (Claude, 2026-12-14)

Status: **strategy + feasibility prototype done**; final numbers wait on Qwen Q-series (bounds, defects) and Codex C1 (wheel OD, stance). Production build = Codex **C2**.
Frame: mm, Z up, ground 0, x=0 centreline, FRONT=−Y, +X = car left.

## Evidence
- Source topology (`Scripts/b0_topology.py` → `Data/b0_topology.json`, MESH): **1 closed shell, 0 open, 0 non-manifold, 0 degenerate**, 652 cm³, outward normals. Self-intersections: UNVERIFIED (Qwen Q3).
- Profiles (`Data/profiles.json`): sill-bottom edge z ≈ 15.0–15.9 at |x|=40 along the whole length; underbody pan to z ≈ 9.7 at the centre; beltline z 49–53; cowl ≈56 (y −35…−15); windshield y −30→−5, top 77.6; cockpit opening x ±34, y −5…+33; seat-back tops z 62.5 (y 35–40); roof hump y 55–62, z ≈58; steering wheel +X side, y ≈0.
- Prototype (`Scripts/b1_body_proto.py`, rough box/cylinder cutters, Blender Manifold boolean on the **full-res** mesh): each cut 2–4 s; all results watertight (0 open / 0 non-manifold). Body 485 cm³, 240×95×57; underbody 33 cm³; interior 65 cm³. File `Blender/Spitfire_BodyProto_v001.blend`; renders `Renders/2026-12-14_body-plan/proto_*.png`. **Not production geometry.**

## Strategy (proposed; user/Claude approval before C2 runs)
1. **Solid body, not a thin shell.** The source is a valid solid → body = source minus cutters, printed with walls + sparse infill. No offset/hollowing of a 2.5 M-tri AI mesh, no global remesh; exterior stays verbatim except at cuts. Lowest-risk path for the deadline.
2. **Underbody split at z = 15.0 (flat).** The seam runs along the natural sill-bottom edge, seen only from below. Body bottom = flat print face. Black underbody/chassis = source ∩ (z < 15): keeps the original floor/exhaust shape, 5 mm thick, glued with 3 loose square keys.
3. **Wheel wells (main risk: tires fused to wells).** Remove the source wheels with *profiled* cutters, not plain cylinders:
   - inboard part (|x| ≈ 29 → tire outer face): disc of r = R_new + 1.0, extruded, plus a box down to z < 15, so the well is open at the bottom.
   - outboard part (tire face → |x| 49): side-view profile = disc(R_new + 1.0) **minus the fender silhouette**, so hubcap/tire leftovers go but the visible arch lip is never cut. The prototype's plain cylinder left hubcap slivers outside x 45.6.
   - front fender lip overlaps the tire top by ~3 mm (tucked, from outboard) → keep it; it does not block the vertical wheel insertion below.
4. **Wheel mount on the body (not the chassis):** the body is solid between the wells (engine bay, trunk), so each inner well wall gets a **vertical U-slot** (pin Ø + 0.4) open to the body bottom, slot top centred at axle z = R_new. Wheel + glued Ø4 pin goes **up from below**. Slot top = positive stop, so all 4 axles are at exactly the same height → common ground plane by geometry. The chassis tab then closes each slot. Glue: CA on pin + wheel back land.
5. **Cockpit / interior:** interior = source ∩ cockpit prism (x ±33.5, y −3…+44, z 18 → top). This gives an interior tub with the **original seats, steering wheel, shifter, tunnel**, printed black, dropped in **from above** (open roadster cockpit, vertical path), glued on a z = 18 floor ledge with 2 keys. Steering wheel: split off as IN4 if it is too thin/fragile to print in the tub.
   - Dash (y ≈ −25…−8, under the cowl) stays in the body → recess its face 1.5 mm and glue on a black dash panel (IN3) from the cockpit side before the tub goes in.
6. **Windshield:** cut the source windshield above the cowl (y −33…−3, z > 56.5, |x| < 40, minus mirror/wiper detail as needed) → flat glue land on the cowl with 2 pin holes; the new red frame G1 + 0.5 mm PET (slot = sheet + 0.15/side) sits there. The windshield box must be cut **before** the cockpit prism so no glass lands in the interior part.
7. **Roof bundle:** cut flat at deck level (y 44…66, z > ~53.5) → IN6 black part, 2 pins.
8. **Bumpers / lights / handles:** the next cut pass after Qwen Q6 bounds: bumper = source ∩ local box → silver part, body gets a flat pocket + 2 pin holes; lights as recessed inserts; the extra door handle is ground flush locally (small local exterior repair, gate G5d).

## Stance (decide after C1)
Source axle heights: front 22.8, rear 20.9 → the body is pitched **nose-up 0.84°** relative to equal wheels. Equal Ø42 wheels on one ground plane:
- **A (recommended):** rotate the body nose-down 0.84° about the rear axle (documented correction). Front arch gap then matches the source look; the z = 15 cut is applied after the rotation.
- **B:** keep the body as is; the front tire sits ~2.7 mm lower in its arch (bigger front gap, nose-high stance).

## Assembly sequence (each step has a straight, accessible path)
1. W1 tire glued onto W2 wheel (axial stop), axle pin glued into the wheel back. ×4
2. Black dash panel glued into the dash recess (from the cockpit, before the tub).
3. Interior tub down into the cockpit from above; keys + CA on the z 18 ledge.
4. Body upside down: wheel assemblies up into the U-slots (from the open bottom), glue.
5. Chassis plate onto the body bottom (3 keys), tabs close the slots.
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
