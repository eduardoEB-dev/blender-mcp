# Teddy Candle Ear.L benchmark

**Final status — PARTIAL.** The +X ear was separated along the archived mesh's natural junction and built into two concealed joint candidates. The revised candidate removed a series of collisions caused by detached source fragments, but the ear cap still intersects the original ear skin near the seam and the last 0.04 mm of insertion has detected contacts. Both parts are diagnostic geometry. There is no print-ready pair.

## Sources and scale

Blender 5.1.2 ran headless for all 12 launches. Both inputs came from `G:/Blender/blender-mcp/Projects/Teddy Candle`. Production files and the live session were outside the benchmark.

| File | SHA-256 |
| --- | --- |
| `Archive/2026-11-21_preFillParts/TeddyFull_orig.stl` | `3ed3b721aadc4810922debf7f38a124d694bae71e00a8d73838e9409185274fe` |
| `GLB/teddy bear 3d model.glb` | `f7abdf8892eb8a92aba561894f3ecab4673aa0c41cb825c5fafc6b37fc4ea9ff` |

The STL measures 1.000000 coordinate unit vertically, with raw Z bounds [0, 1]. A 100 mm target height gives exactly 100 mm per source unit. The Blender prototypes use 1 mm per scene coordinate and the diagnostic STL coordinates are in millimeters. The bear faces −Y. Blender's imported world coordinates aligned the Tripo exterior directly to the STL, with identical scale and no additional fitted transform. Part 8 is the +X ear.

## Separation

Sampled 180 radial sections of the original in a local frame derived from the Tripo junction. A rise in radial slope near the Tripo boundary located candidate crease points. A distance-weighted path along original edges linked the candidates. Blocking that loop in the face graph separated the ear and main skin without smoothing, remeshing, moving, or replacing their exterior triangles. The 363-edge loop measures 57.19 mm. Its 95th-percentile distance to the radial targets was 0.227 mm and its maximum was 0.342 mm. The review renders show localized steps at rib crossings. The assembled preview uses the original pose with zero translation.

The exact original face partition was verified on the first capped prototype. The second retains all primary exterior triangles at their original coordinates and drops 12 triangles in six disconnected two-face source fragments. Those fragments were 0.085–0.171 mm across on their largest axis. The separate ear includes 12,663 original skin triangles. Surface deviation on retained triangles is zero by construction. The revised candidate's six removed patches are an explicit exception to full source-face preservation.

## Joint design

The ear carries a solid keyed D-profile plug facing into the head. The unit insertion vector in model XYZ is **(−0.931968, −0.189111, −0.309311)**. The common crease rim seats at zero nominal gap. The two cap surfaces follow the nonplanar rim, step into a relieved shoulder, and meet the plug and socket at the center. The keyed flat resists rotation and the plug tip is chamfered.

| Dimension | Nominal value |
| --- | ---: |
| Plug / socket circular-envelope diameters | 4.70 / 5.10 mm |
| Plug / socket D-flat offsets from center | 1.65 / 1.85 mm |
| Side clearance | 0.20 mm per side |
| Plug depth / socket depth from respective mouths | 3.50 / 3.65 mm |
| Straight engagement when seated | 2.85 mm from relieved socket mouth to plug chamfer |
| Floor clearance when seated | 0.30 mm |
| Axial shoulder relief at central ring | 0.15 mm |

The outer shoulder is an intentional zero-clearance seat. The measured collisions below mean the current design cannot rely on that seat for repeatable assembly.

## Validation

| Mesh | Vertices | Triangles | Vertex-connected components | Open edges | Edges with >2 faces | Inconsistent two-face winding |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Archived STL | 486,273 | 972,537 | 2 | 326 | 325 | 12 |
| Revised ear | 7,169 | 14,334 | 1 | 0 | 0 | 0 |
| Revised remainder | 480,768 | 961,527 | 2 | 314 | 313 | 12 |

All meshes in the table had zero zero-area triangles. The asset QA tool counts winding at overfull edges as well and reports 325 inconsistent-winding edges on the revised remainder. The 12 source junction edges with three incident faces explain the original partition's excess boundary count. They left a pair of faces on the ear and single-face borders on the remainder's six loose fragments. Removing those fragments removed 24 open edges from the first capped remainder. The cap check found no new boundary edge keys beyond those present as problematic source edges. Source defects remain on the head side, including near the benchmark region. Whole-model and receiver-region watertightness are not established.

The ear is closed by edge incidence, but validation found **seven cap-to-ear-skin triangle pairs without shared vertices** in both prototypes. Neither cap produced a nonadjacent cap-to-cap self-intersection within itself. The receiver cap had zero nonadjacent intersections with its own skin in the local check.

In the first prototype, the original fragments accounted for nine collision-pair detections across the sampled positions from 2.5 to 3.0 mm away from seating. Removing all six fragments in the revised prototype cleared those poses. The revised joint returned zero hits at all sampled positions from 0.05 to 17 mm away, and reported **16–40 pairs** at the seven nonzero samples from 0.001 to 0.040 mm away. The fully seated pose also includes intentional rim and seat contact, so its raw overlap count does not measure penetration. The sweep sampled fixed poses. Continuous clearance, interferences between sample locations, and true penetration depth were not established.

Minimum sampled distances from hidden cap faces to the corresponding exterior are in millimeters. Bands are based on distance to the nearest seam vertex. Near the seam these distances can approach zero. Values are sampled nearest-surface distances, rather than a certified global thickness lower bound.

| Distance from seam | Ear | Remainder |
| --- | ---: | ---: |
| 0–0.5 mm | <0.001 | 0.001 |
| 0.5–1.0 mm | 0.429 | 0.398 |
| 1.0–1.5 mm | 0.985 | 0.909 |
| 1.5–2.0 mm | 1.499 | 1.438 |
| Beyond 2.0 mm | 1.980 | 1.937 |
| Core near plug/socket axis, within radius 2.56 mm | 1.683 | 1.932 |

The sampled structural region beyond 1 mm clears the 0.8 mm target. Near-rim corner angles, minimum continuous wall, concealing overhang, print orientation, supports, retention strength, and physical PETG fit remain unverified. The nominal 4.7 mm plug and 0.20 mm per-side clearance are prototype dimensions for a 0.4 mm nozzle. The unresolved geometry prevents a printability finding. The use case is LED candles only. Direct flame exposure and thermal isolation were not evaluated.

## Tripo comparison

The 8,784-vertex / 17,564-triangle Tripo ear shares much of its visible skin with the original. The median distance from extracted STL-ear vertices to the Tripo surface is 0.00044 mm, the 95th percentile is 0.00443 mm, and the maximum is 0.527 mm. The opposite direction includes the Tripo filled back. Of the Tripo vertices, 1,399 are more than 0.10 mm from the archived exterior, with a maximum distance of 5.130 mm. Those samples are concentrated in the root region, within −0.829 to +0.954 mm axially of the frame origin. Same-angle renders show that Tripo closes the root with a filled surface and the prototype uses a crease seat and keyed plug. [Tripo filled ear](tripo_reference.png) · [Original-skin ear with plug](trial2_original_skin_joint_side.png) · [Measurements](../logs/tripo_comparison.json)

## Deliverables

- Seam overlay from four angles. [Front oblique](seam_1.png) · [Rear oblique](seam_2.png) · [Top](seam_3.png) · [Bottom oblique](seam_4.png)
- Revised assembled preview and exploded views. [Assembled](trial2_assembled_1.png) · [Reverse](trial2_assembled_2.png) · [Exploded](trial2_exploded_1.png) · [Reverse exploded](trial2_exploded_2.png)
- Sections cut from the prototype triangle meshes. [Cross-section](trial2_cross_section.png)
- Reproducible method and diagnostic evidence. [Method](method.md) · [Checkpoints](../logs/checkpoints.md) · [Revised geometry checks](../logs/stage_D_trial2.json) · [Print-profile QA](../logs/asset_qa_trial2.json)
- Diagnostic Blender file and binary STL exports in millimeters, kept in scratch due to the failed print gate. The STL coordinate data and triangle counts were round-trip checked. [Blender candidate](../scratch/engineering_trial2.blend) · [Ear STL](../scratch/EarL_unvalidated_mm.stl) · [Remainder STL](../scratch/Teddy_socket_unvalidated_mm.stl) · [STL verification](../logs/diagnostic_stl_roundtrip.json)

## Attempt log

| Blender launch | Outcome |
| --- | --- |
| 01 | Imported, hashed, measured and diagnosed both sources. |
| 02–03 | Seed script initially failed to find its sibling module. Corrected the Python path and extracted the aligned reference seeds. |
| Between 03 and 04 | Axial clipping, component restriction and a radial guard left multiple rings across the head. Switched to an original-edge geodesic seam. Its first run hit 32-bit integer overflow in orientation lookup. Fixed the indexing and separated the ear. |
| 04–05 | Review setup initially found no World in the empty factory scene. Added a World, rendered and checked four seam views. |
| 06–07 | Joint first failed the topology gate because three cap diagonals reused existing skin edge IDs. Split those diagonals with cap-only vertices, rebuilt the prototype and rendered it. |
| 08–09 | Ran print QA, thickness sampling, insertion sweeps and collision classification. Traced mid-stroke hits to detached two-face source fragments. |
| 10–11 | Rebuilt the seat as a recessed collar and excluded the six detached source fragments. Revalidation cleared the mid-stroke hits. Local cap crossings and near-seat hits persisted. |
| 12 | Measured surface differences against the Tripo reference. |

Three Blender processes returned a failure status, and two additional joint candidates failed geometric validation. The run reached the 12-launch budget. Separation used three variations of axial clipping before switching to the geodesic route, one more axial-clipping attempt than the stated per-approach limit. A Blender thumbnail cache write failed during each prototype save. The actual blend files and renders were written, and their presence was verified.

## Next engineering step

Use the saved intersection coordinates to reconstruct the local cap collar from signed sections of the original ear and head, constraining each cap face to stay inside its own skin. Recheck the final 0.05 mm at finer offsets and verify clean cap/skin separation before attempting a PETG fit coupon. The remainder's source defects need their own local repair and validation before full-model printing.


