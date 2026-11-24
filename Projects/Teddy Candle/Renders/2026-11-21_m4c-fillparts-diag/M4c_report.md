# Teddy Candle — M4c diagnostics on the Fill Parts export (2026-11-21)

Everything here was read-only. The only edits were display settings: TeddyFull_Ref got a ×1000 object scale, TeddyOrig_Ref was added, the review scene was added, and Active.md's project-file pointer was fixed.
Scale: the 3MF is 100 mm tall and the GLB is 1000 units tall, so **1 GLB unit = 0.1 mm**. All values below are in mm at the 100 mm print size.

## Inputs
| File | SHA | Note |
|---|---|---|
| GLB/teddy bear 3d model.glb | f7abdf88… | Fill Parts export, 12 closed parts |
| STL/TeddyFull.stl | 359224ce… | **Not an original full model.** It equals the 12 filled parts merged (13 shells, 1,149,597 faces ≈ sum of the parts) |
| STL/teddy bear 3d model.3mf | ab525d6c… | mm units, 12 objects, 82.3 × 75.5 × 100.0 |
| Archive/2026-11-21_preFillParts/TeddyFull_orig.stl | 3ed3b721… | True original. I copied it from a temp scratch folder, which was its only surviving copy. Used as `TeddyOrig_Ref` |

TeddyFull_Ref and TeddyOrig_Ref both use object scale 1000, rotation 0 and origin 0. Their bounding boxes match the GLB within 0.003 mm.

## Findings
1. **Exterior untouched.** Exterior faces sit within 0.01 mm of the original surface: 93% on the head and 77–89% on the other parts. Everything else is a new cap. No surface is pushed outward (max 0.035 mm). Ribs, quilting and limb detail are unchanged away from the seams.
2. **Caps are curved, internal fill surfaces.** Tripo added them 1.8–15 mm inside the original volume.
   - Near-planar (RMS distance from the best-fit plane): Tail 0.15, Nose 0.17, Head/Body 0.27, Ears 0.35–0.38, Eyes 0.07–0.10.
   - Strongly curved: Arms 1.6 and Legs 2.0–2.1 (max 6–7 mm). The body's arm and leg sockets form one **L-shaped cap**.
3. **Neighbours share each cap exactly.** The two cap surfaces coincide to under 0.05 mm, with no volumetric interference. Ray-parity checks found 0 vertices of one part truly inside another. The BVH "overlaps" are face-to-face contact plus micro-crossings along the rim, typically ≤ 0.1 mm (max 0.67 mm).
   - Arm↔Body and Leg↔Body also have unmatched cap areas (gaps up to ~1 mm). These come from the three-part arm/leg/body junction.
4. **The rims are the main defect:**
   - The rim path is 12–23% longer than its smoothed path (37% for the eyes).
   - The zigzag swings up to 0.6–1.1 mm sideways, cutting diagonally across the ribs.
   - The fold angle from exterior to cap varies a lot (mean 66–77°, SD about 40°, up to 150° pinch).
   - At the rims, 15–25% of cap triangles are slivers (angle < 5°), and there are a few folded or degenerate faces.
5. **Self-intersections are small:** Head 35, Body 77, limbs 8–17, Ears 1–3. About half are on caps.
6. **Knife edges.** Where the cap meets the exterior at an acute angle, wall thickness drops to 0.05–0.6 mm (1st–5th percentile on ears, nose and arm). That is below a 0.4 mm nozzle width, so these edges will not print cleanly.
7. **Small-part sizes are fine for FDM:**
   - Eyes: two domes about 4.6 × 3.2 × 4.7 mm, median thickness 2.1 mm.
   - Nose: 8.3 × 4.8 × 5.5 mm.
   - Ears: 14 × 13 × 18 mm.
   - Tail: 13.5 mm.
8. **SideNub.L is a Tripo artifact.** The *original* full model has it as a separate floating shell too (2354 faces, same spot). It is 5.4 × 3.2 × 4.6 mm and floats 1.7 mm from Leg.L, 3.6 mm from Arm.L and 5.0 mm from Body. It has no counterpart on the right side.
9. **No loose fragments** other than SideNub. Every part is one shell (Eyes is two, by design). The original itself had 2 shells: the body plus the nub.

## Repair zones (shown in the renders)
- **Protected exterior** (grey): everything more than 2 mm from a rim.
- **Transition band** (orange): exterior within 2 mm of the Tripo rim. This is where the new seam line runs.
- **Cap / interface** (red): discard and regenerate.

## Connection table
Planar cut = M3 planar cutter on the original. Seam Cut = the existing Seam Cut workflow.

| Connection | Current condition | Printable alone? | Preferred method | Expected geometry change | Difficulty | Risk to visible detail | Extra cutting? |
|---|---|---|---|---|---|---|---|
| Tail ↔ Body | Near-flat cap (0.15 RMS), jagged rim (1.12) | Yes, rim edge thin | Planar cut (rim fits a plane within 0.28 mm) | New flat disc about 12 mm across; seam moves ≤ 0.3 mm | Low | Low, mostly hidden at the back | Yes, re-cut from the original |
| Ear.L/R ↔ Head | Bean cap (0.35 RMS), zigzag across head ribs, knife edge on the ear rim | Ear yes; head socket shows torn ribs | Planar cut (rim fits a plane within 1.1 mm), plane set in the ear-base crease | Flat bean pad about 18 × 12 mm on both parts; ribs end at a clean straight edge | Low–med | Med: rib ends at the socket edge, hidden by the ear when assembled | Yes |
| Head ↔ Body | Near-flat neck cap (0.27 RMS, 32 mm across), jagged rim (1.17) | Yes | Planar cut (already prototyped in M4b; rim fits a plane within 0.76 mm) | Flat neck disc; seam follows the neck crease | Low | Low: the neck crease hides the line | Yes |
| Nose ↔ Head | Flat cap (0.17), rim 1.16 | Yes | **Merge back into the head** if single colour. Otherwise planar cut | Merge: none (original surface) | Low | None if merged | No if merged |
| Eyes ↔ Head | Dome sockets, most jagged (1.35–1.50) | Yes, 2 domes | **Merge back into the head** if single colour. Otherwise planar cut, one per eye | Same as nose | Low | Low | No if merged |
| Arm.L/R ↔ Body (+ Leg contact) | Curved caps (1.6 RMS, 6 mm max), L-shaped body socket, three-part junction, knife edges | Arm yes; body socket is a deep curved trough | Seam Cut along the arm–body crease. Seed picks from the smoothed Tripo rim (132 mm loop, raw rim within 1.2 mm of it) | Smooth hidden curved cut face; ribs end along the natural crease | High | Med: arm–body crease and rib ends | Yes |
| Leg.L/R ↔ Body | Curved caps (2.0 RMS, 7 mm max), sharp wedge on the leg | Yes, wedge risky | Seam Cut along the hip crease (90 mm loop) | Same as arms | Med–high | Med: hip crease | Yes |
| Arm ↔ Leg contact | Shared contact patch about 153 mm², part of the three-part junction | n/a | Handle inside the arm Seam Cut loop. Cut the arm off the body while the leg is still attached, then the leg | Arm cut face covers both body and leg contact | High | Low: the contact is hidden | Yes |
| SideNub.L | Floating shell, not attached | Not by itself (floats) | Delete (pending approval) | Removes a 5 mm blob | Trivial | None | n/a |

## Approaches compared
- **A. Keep the Tripo caps, repair locally.** Rejected as the main route. The defects are in the rim *line* itself (zigzag across the ribs). Fixing it means moving the seam, which amounts to a new cut. Rebuilding the caps alone leaves the torn perimeter.
- **B. Boolean or shared-interface reconstruction.** Not needed. The interfaces already match exactly, so there is no interference to resolve. A boolean would keep Tripo's jagged rim line.
- **C. Planar cut on the original.** Best for the tail, ears, head/body, and nose/eyes if they stay separate. Every rim there is within 0.3–1.1 mm of a plane. The new seam lands where the eye already reads a seam, gives flat glue faces, and avoids knife edges (choose plane angle at least 45° to the surface).
- **D. Seam Cut on the original.** Required for the arms and legs. Their interfaces are curved (6–7 mm off-plane) and run along long creases. A plane would slice through visible rib detail.

**Base mesh for C and D:** the original (TeddyOrig, 3ed3b721) after the M4b local repair. That repair removes the 162 flaps and the dangling triangle, with no vertex moved, and makes it watertight. The Fill Parts objects stay as a **position and fit reference only**.
**Rebuild Jagged Surfaces** applies only if a new seam line crosses original surface that is itself damaged (for example the M4b flap zones near the neck). Each one is checked per cut in its preview.

## Recommended repair order
1. Tail (planar). Pilot to approve rim quality on ribs: grazing before/after.
2. Ears ×2 (planar). Same method; tests rib termination on the head.
3. Head ↔ Body (planar). Re-run the approved M4b plane, compared against the Tripo neck plane.
4. Nose and eyes: merge back into the head, or planar cut if separate colour.
5. Arms (Seam Cut, including the leg contact), then legs (Seam Cut).
6. Delete SideNub.L (after approval).
7. Connectors (pegs) after all cuts are approved.

Each step: preview on a duplicate, grazing renders with identical camera and shading, mesh checks (manifold, winding, slivers, self-intersection, minimum wall 0.8 mm at rims), assembled fit check. Stop for approval.

## Blender scene
In Teddy.blend, scene **M4c_Review** (switch from `Scene`) holds the review collections. All copies are linked; no source mesh was edited.
- `R_Assembled`: the parts, linked from `Teddy_TripoSegments`.
- `R_Assembled_Highlights`: rim lines (yellow) and rim micro-crossings (magenta).
- `R_Exploded`: linked-mesh copies. SideNub is blue.
- `R_Exploded_Highlights`: caps red, transition band orange, rim yellow.
- `R_ProposedPlan`: proposed planes (blue) and smoothed seam loops (cyan, inside the creases).

## Renders (this folder)
- 01–03: assembled
- 04–05: exploded
- 06–16: interface close-ups
- 20–23: raw grazing rims (the defects you marked)
- 24/24b: SideNub
- 25: arm/leg/body junction
- 30–32: proposed plan
