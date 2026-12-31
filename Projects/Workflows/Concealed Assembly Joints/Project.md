# TryCatch Designs — Concealed Assembly Joints (design standard)

> **Rule (all agents):** when asking the user to open, check or look at any file (3MF, render, image, folder), give its FULL absolute path (e.g. `G:\...\Name X2D.3mf`), never a bare file name. One full path per file.

**Applies to every part separation in every 3D-print project**, with effort scaled by tier (below). **Default = permanent glued assembly.** Connectors align the parts, lock rotation and hold them while the glue cures. Removable, snap-fit or mechanically retained joints only when the user asks or the function needs it. A watertight cut with matching caps is **not** a finished joint. Reassembled parts must look like the original: no exposed cut faces, no artificial circular outlines, no glued-on edges, no visible gaps or ledges. Gates: **Validation rubric** at the end of this file.

First applied to: Teddy Candle tail (M4e, 2026-11-21). That project's report holds the worked numbers: `Projects/Teddy Candle/Renders/2026-11-21_m4e-tail-joint-design/`.

## Connector choice and tier (decide before modeling)
| Option | Use for | Tier |
|---|---|---|
| Integrated keyed plug/socket | organic crease joints (ear, tail, limb) | 2 |
| Loose square key / biscuit, pockets in both parts | flat or gently curved glue faces (head/body, collar, nose) | 1 |
| Loose dowel, round or keyed (rib/flat) | thick parts, large interfaces, load paths | 1 |
| Alignment pins / tabs | when justified | 1 |
| Flat glue, no connector | small, light, self-aligning faces; say why alignment still holds | 1 |

- Pick the **simplest** option that fits: crease vs flat face, available material and walls, part size, load and handling, alignment needed, glue gap and bond area, print orientation and supports, ease of assembly, seam concealment. Don't default to an integrated plug when loose keys or a dowel do the job.
- **Tier 2** = integrated plug, any organic or non-planar interface, any novel or tight-tolerance joint. Everything else is **Tier 1**.
- **Ask only when needed.** If the user/project hasn't fixed the method and 2+ materially different options fit: give 2–3 options, one line of pros/cons each, recommend one, **ASK**. Otherwise proceed and state the choice.
- **Record before modeling** (in the project's `Project.md`): joint, connector, tier, insertion axis, clearances, adhesive, print orientation.
- **Example, not a standard size** (SnoopyCandle Beagle, `SnoopyCandle/STL/Final -Etsy/Beagle Dog Bowl Candle Holder A1 mini - Final.3mf`): loose cube keys 5.7×5.7×5.8 mm (collar) and 5.7×5.7×6.2 mm (ears, nose), 2 per joint. Collar pockets measured in the 3MF are 6.0×6.0×3.0 mm in both faces (0.15 mm/side, 0.2 mm total axial). Keyed dowel Ø30×20 mm, 0.8 mm chamfers, one key rib, head→bowl; its 0.2 mm radial clearance and 10.5 mm socket depth come from the build scripts and were not measured. Size connectors to the part.

## Plan each separation as a joint, before any cut
1. **Inspect the original exterior** and the natural boundary between the components: crease, overlap or colour edge. Always work from the original complete model, not from AI-segmented or "filled" pieces.
2. **Decide whether it needs a cut at all.** Not every colour region needs a physical split. Consider keeping it attached and changing filament (MMU, paint, inlay).
3. **Fix the assembly direction**: one straight insertion axis per joint.
4. **Choose the visible seam line** where the eye already reads a junction:
   - the floor of a crease, under an overhang, or behind a silhouette;
   - measure the **overhang** of the covering part over the seam at every angle, and report the minimum;
   - a seam on a visible convex surface needs explicit approval.
5. **Choose the joint type** (connector per *Connector choice*): concealed inset, recessed socket or plug, contoured saddle, overlapping lip, keyed connection, flat glue face with loose keys or a dowel. Design **both mating parts together** as one shared interface.
6. **Edges:**
   - Where the interface meets the exterior, both pieces must keep an edge angle of **at least ~60°** (no knife edges below a 0.4 mm nozzle).
   - At a crease, start the interface along the **bisector of the fold**. It then becomes a self-centring lead-in cone.
   - Clamp the interface so it never undercuts the insertion axis.
   - A flat cap in a plane that runs tangent to the crease floor makes knife edges. Never do that.
7. **Exterior preservation:**
   - Outside intentional hidden regions, the exterior stays verbatim: no moved vertices, ribs and texture untouched.
   - Reconstruct surface only if some area would otherwise be exposed. Then use the Rebuild Jagged Surfaces method, locally; it must pass gate G5d.
8. **Printability and assembly:**
   - Minimum wall (≥ 0.8 mm) and depth of material behind the socket.
   - Clearances and glue: see *Seating, relief and glue*.
   - Print orientation of each part (overhangs in sockets: teardrop roofs).
   - Rotation keying where orientation matters.
9. **Alignment features** (keys, dowels, pins) come only **after** the exterior seam and the interface are approved. Rotation lock = a D-flat on an integrated plug **or** 2 loose keys / a keyed dowel, not both.
10. **Deliver before cutting:**
    - real **cross-sections** through the original showing exterior, material moved, insertion depth, the hidden interface, and what stays visible;
    - an **assembled exterior preview** under grazing light: original vs proposed vs any rejected option, with the seam drawn as a worst-case glue line.
11. **If no concealed, printable joint is feasible,** explain why and propose alternatives before cutting.

## Seam extraction (lessons from the Teddy tail)
- Take the seam **per slice** through the insertion axis (about every 2°):
  - chain the slice into an ordered outline;
  - take the sharpest concave turn (the crease corner);
  - replace outliers from their neighbours.
- **Do not smooth heavily.** 21° of smoothing pulled the Teddy seam 0.3–0.8 mm out onto the visible body. An organic, non-circular seam is preferred over an artificial round one.
- **Verify** with a true-geometry zoom of the section at the seam: the seam point must sit in the corner.
- Report the overhang per angle. Also report the local overhang within 1 mm above the seam, since that is what hides the line in close-ups.

## Seating, relief and glue
Starting values only (PLA/PETG, 0.4 mm nozzle, calibrated printer). Adjust for filament, nozzle, calibration, adhesive, part size, joint geometry and the accuracy needed. Prefer a fit coupon when the uncertainty matters.

| Joint | Seat / land | Walls (per side) | Floor / ends |
|---|---|---|---|
| Integrated plug (Tier 2) | one ~0.5 mm land at the seam, 0 mm; cone behind it 0.10 mm | 0.15 mm | 0.30 mm |
| Loose key / biscuit | — | 0.15 mm | 0.1 mm per end |
| Loose dowel | — | 0.2 mm radial | 0.5 mm |

- **Never make the whole lead-in zero-clearance.** Printed cones touch at their worst error point and hold the part proud. The land is the only designed contact and it closes the seam.
- **Rule:** floor gap > worst axial stand-off from land error, which is e / sin(angle between land and axis). Then the part always seats on the land.
- **Glue:** adhesive suited to the material; glue gap on walls and floor; a squeeze-out path or vent for blind holes deeper than ~2× their width; parts must fully seat with glue present. No interference fit unless requested.
- **Report** glue space (mm³) and bond area (mm²).
- **Report** wall thickness as a function of distance from the seam (for example "≥ 0.8 mm within X mm"). A single minimum near an obtuse corner is misleading.

## Structural thickness checks (Tier 2; Tier 1 uses the simple wall check in G5c)
1. **Definition:** structural thickness = the minimum material from a hidden joint face to that part's exterior, measured on the actual meshes. Do not use rays along normals: they leave through small hidden steps and read near 0.
2. **Report thickness by distance from the seam:** 0–0.5 / 0.5–1.0 / 1.0–1.5 / 1.5–2.0 / beyond 2 mm, for both parts.
3. **Separate the seam corner from the walls:**
   - **Corner zone** (first ~1 mm): thickness goes to 0 at any edge. Accept it only if the edge angle is ≥ ~110° on both parts, meaning an obtuse corner backed by solid material, not a flange or free ring.
   - **Structural zone** (beyond ~1 mm): target ≥ 0.8 mm by 1.0 mm from the seam, ≥ 1.2 mm by 1.5 mm, and ≥ 1.5–2 mm for the main walls.
4. **The corner angles are set by the exterior crease** (air opening + body angle + tail angle = 360°). They can only be rebalanced between the parts, by rotating the interface toward the weaker one, or improved by moving the seam. Moving the seam is an exterior change and needs approval.
5. **Test before changing the design.** Check whether a longer lead-in or a different cone actually raises thickness. On the Teddy tail it did not; it only reduced glue area.
6. **Printability per part in its print orientation:** the area of >45° overhang and where it is. Never put supports on lands or mating surfaces. Account for elephant-foot on any mating face that sits on the bed.

## Physical fit coupon (Tier 2, or any joint where fit uncertainty matters)
Strongly recommended before production cuts for these joints. Optional for standard loose keys and dowels at the table clearances.
1. **Build the joint on disposable copies only**, from the original model:
   - a **tail cutter** (the small part): the interface profile plus an air path around the part;
   - a **socket cutter**: the same profile, offset by the clearances.
   
   These are simple revolved or swept solids whose rim is the seam. Use Boolean ∩ / − with the Manifold solver. **Never** use the detailed exterior as the cutter.
2. **Coupon** = original ∩ a simple box around the joint, so the real crease, curvature, ribs and wall structure are kept. Put the box base **horizontal in the production print orientation**, so the socket prints at its real angle.
3. **Put all clearance in the socket.** One plug design then fits every coupon. Vary one parameter, usually the land: for example +0.00 / +0.05 / +0.10 mm.
   - Sign convention: + = socket larger than plug (gap).
4. **Engrave labels** on a hidden flat crop face. Keep labels off visible or mating surfaces.
5. **Validate every variant on the meshes:**
   - topology (open, non-manifold, winding, shells) and self-intersections;
   - exterior verbatim, no visible-ledge faces, seam gap = land clearance;
   - interference;
   - seating: insertion check per gate G5b; the land is hit before the floor;
   - removal: pull straight out with no collision;
   - key rotation play;
   - glue space (crop − coupon − plug) and bond area;
   - structural thickness, as above.
6. **Export binary STL in mm**, one file per part, named with the variant. The plug goes in a supportless print orientation; the coupons in production orientation. Recommend which variant to print first and what to observe: full seating without forcing, no daylight at the seam, rotation lock, room for glue, chipping. Retention force is not a pass criterion for glued joints.
7. **Only after the physical result** is the chosen clearance applied to the production part.

## Preview method
- Draw the seam with a **shader on the original surface**: a per-angle lookup of seam radius and height, with distance to the seam per pixel. No floating tubes, no extra geometry.
- Tint the separate part in its own colour.
- Render three columns with identical camera and sun: original uncut / proposed assembled (realistic 0.1 mm seam) / seam location only (highlight). Views: back, both sides, top, bottom, 3/4, plus a wide context view.
- **Sections:** true-scale sections through both parts showing plug, socket, clearances, overhang and insertion depth, with a ~10× seam-detail inset. Add plan sections at a couple of depths to show the key and the wall around the socket.

## Build rules
- **Local operations only:**
  - cut the mesh along the seam loop by inserting vertices on existing edges;
  - build the interface surface from that loop;
  - stitch it to both pieces;
  - offset only the socket for clearance.
- **Never use** the whole detailed exterior as a Boolean cutter. **Never** remesh or smooth globally.
- **Validate** per the *Validation rubric* below.

## Three-way and complex junctions
Plan the whole junction first: cut sequence, shared interfaces, and which piece owns each contact patch. Example: arm/leg/body, where the arm comes off first and its interface covers both the body and the leg contact. Then do one cut at a time, each approved.

## Deliverables per joint
Section views, exterior preview, the rubric gate table (status + evidence per gate), and a short design table: seam location, overhang, connector and tier, insertion depth, clearances, edge angles, print orientation, risks. Stop for approval.

## Validation rubric (shared by Seam Cut, Concealed Assembly Joints, Rebuild Jagged Surfaces, Smooth Surface)
Status per gate: **PASS / FAIL / UNVERIFIED / N/A**.
- FAIL → fix within the retry limits (`agent-context-efficiency` skill), then recheck.
- UNVERIFIED (no validator, not run, or couldn't finish) is **never** PASS. Say what is missing.
- Any required gate FAIL or UNVERIFIED → final status PARTIAL (or FAILED).
- Tools are in `C:\Users\eduar\.agents\skills\blender-asset-qa\scripts\`. Run them headless with `blender-core/scripts/run_in_blender.py`, or import them over MCP.

| Gate | Requirement | Applies | Method → evidence | Pass | On fail |
|---|---|---|---|---|---|
| G1 Source | right object, scale, defect baseline | always | counts, bounds, `qa_check.py --profile print` on the source → saved JSON | baseline recorded | wrong object/scale → ASK |
| G2 Seam | on a crease or hidden zone | splits | Seam Cut concave %, overhang per angle, renders | crease, or user approves a visible seam | re-pick / ASK |
| G3 Connector | chosen, tier set, recorded; asked if needed | every split | Project.md entry | recorded before modeling | ASK with a recommendation |
| G4 Exterior | unchanged off the seam | always | max vertex deviation vs original (KD-tree, one-off) | 0, or listed approved exceptions | revert to checkpoint |
| G5a Mesh | watertight, winding, no new crossings | always | `qa_check.py --profile print` + `self_intersect.py` (`--against` for mating parts; `--center/--radius` on huge meshes) → JSON | 0 new open/overfull edges, 0 new `crossing`/`overlap`; inherited ones listed separately | localized fix |
| G5b Insertion | clear straight path to the seat | T1: interference check at the seated pose (`self_intersect.py --against`, contact only) + pocket/hole clear of exterior. T2: whole path | T2: a continuous/swept check (project script, saved), e.g. `Teddy Candle/Tests/codex_earL_refinement_phase2/scratch/continuous.py` as a reference method | no crossing except designed seat contact | sampled poses only → report "sampled clear at N poses, spacing s"; continuous = **UNVERIFIED** |
| G5c Walls / glue | walls, glue gap, vent | T1: wall ≥ 0.8 mm around pockets/holes. T2: thickness bands + glue volume + bond area | measured / sampled numbers (say which) | thresholds met | adjust; ASK if the exterior must move |
| G5d Surface quality | visible surface smooth where intended; details, texture and hard edges kept; no spikes, steps, ridges, facets, halos | any changed **visible** surface (rebuild, smoothing, visible seam, exterior cap). N/A for hidden keys/pockets and when G4 = 0 with no new visible edge | `surface_review.py` before/after (flat + grazing + zebra, ≥ 3 views + close-up of the blend band) + numbers vs a clean reference band of the same mesh (see Rebuild Jagged Surfaces) | no visible defect at print size; numbers within the reference range; **user accepts** when appearance is subjective | rebuild locally; never smooth over protected detail to pass |
| G6 Readiness | level per part and whole model | always | `blender-asset-qa` levels | claim ≤ evidence | report the lower level |
| G7 Physical fit | printed coupon | T2 / uncertain fit: strongly recommended; T1: optional | user's results table | user OK | level stays below "physically verified" |
| G8 Report | status, gate table, inherited vs introduced, files | always | report | every gate has a status | — |

**Local vs whole model:** a joint, cut or repair may be reported **locally complete** when its own gates pass, even if unrelated inherited defects remain elsewhere (name them). The whole model is production-ready only when every part passes its global gates.

## Run log

After each run add a row (newest last) to `G:\Blender\blender-mcp\Projects\Logs\Concealed Assembly Joints\run_log.md`: editable, outside this folder.
