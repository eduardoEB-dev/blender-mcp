# Teddy Candle Ear.L — Engineering refinement phase 2

**Result — Local geometry and straight insertion passed.** The refined plug and socket are suitable for designing a local PETG fit coupon. The full teddy remains a diagnostic model because the remainder retains the benchmark's source defects. Physical fit, slicer toolpaths and printed strength remain unverified.

## Scope and correction

Opened the saved benchmark Blender prototype and verified both objects against its saved mesh arrays. Reused the original 57.19 mm geodesic separation and the benchmark's revised shell partition. The ear and head exterior triangle indices and source coordinates remained identical to that prototype, including the entire crease rim. No source files or benchmark artifacts were changed.

The fixed-rim cap triangulation ran chord edges across folded surface regions. At projected triangle intersections, the signed cap-minus-skin height changed sign, proving that the surfaces crossed rather than merely touching. The correction split 59 ear-side and 62 head-side hidden collar chords at cap-only midpoints, preserving both mating profiles. A linear solve repositioned 10 ear-side and 14 head-side midpoints by up to 0.082 mm. The fixed rim and plug/socket faces constrained the solution. A further 0.006 mm of recession on 16 targeted receiver-side midpoint vertices removed the remaining close contacts. [Correction solve](../logs/collar_solve_second.json) · [Relief vertices](../logs/shoulder_relief.json)

## Before and after intersections

| Check | Benchmark prototype | Refined saved Blender mesh |
| --- | ---: | ---: |
| Ear cap-to-skin BVH pairs with no shared vertex | 7 | 0 |
| Proper ear cap-to-skin crossings, including shared-vertex pairs | 17 | 0 |
| Proper receiver cap-to-skin crossings | 0 | 0 |
| Nonadjacent cap-to-cap intersections within either part | 0 | 0 |
| Ear/head triangle pairs with sustained positive-offset contact | 44 | 0 |
| Furthest interference from seated pose | 0.045 mm | No interference detected |

All seven pairs reported by the benchmark reproduce and classify as proper crossings. The supplementary 10 pairs share a vertex and were excluded by the previous BVH filter. Triangle indices, cap positions and signed height ranges are in the pair report. The ear check covers the whole ear. The head self-intersection check covers the collar and source skin intersecting a 14 mm vertex-radius neighborhood around the joint. [Pair classification and static checks](../logs/local_self.json) · [All 17 baseline crossings](../logs/exact_before.json)

## Continuous insertion and clearances

The insertion direction is the benchmark axis, unit XYZ **(−0.931968, −0.189111, −0.309311)**. The solver tested the complete linear translation from 17 mm out to seated, with fixed rotation. It used swept triangle separating axes and analytically intersected the allowable time intervals for each candidate pair. The result includes coplanar axes and uses the Blender file's saved float32 coordinates, read back in a second launch. For classification, an interference interval had to extend more than 0.000003 mm away from the seat and last more than 0.000003 mm of motion. Rigid axial motion was tested. Rocking, printed tolerances and elasticity were outside the test.

The baseline had 26 ear-skin/receiver-collar and 18 collar/collar intervals. The first collar solve cleared the skin collisions but left cap/cap contacts up to about 0.0000031 mm away from the seat. Local receiver relief cleared that residual. Independent checks at offsets of 0.0001, 0.001, 0.002, 0.005, 0.010, 0.020, 0.025, 0.030, 0.040, 0.045 and 0.050 mm found zero candidate contacts on the saved mesh. At zero offset the common rim and unrecessed seat retain intended surface contact. The collar's signed projected axial gap runs from 0.000 to 0.150 mm with no negative value beyond 0.000001 mm in the design arrays. [Baseline intervals](../logs/continuous_before.json) · [Saved mesh sweep](../logs/continuous_saved.json) · [Measured clearances](../logs/clearance.json)

| Measured interface dimension | mm |
| --- | ---: |
| Minimum transverse gap between actual polygonal plug and socket profiles | 0.17865 |
| Floor gap | 0.300 |
| Straight engagement | 2.850 |
| Collar axial relief | 0.000–0.150 |

The minimum transverse gap is lower than the nominal 0.20 mm parameter because of the transition between the polygonal D-flat and circular envelope. The design has zero assembly transforms. The two assembled views show a seated ear with no exposed mating faces. A printed glue line or gap still depends on process tolerance.

## Local mesh and wall checks

| Mesh | Triangles | Vertex-connected components | Open edges | Edges with >2 faces | Inconsistent winding on two-face edges |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ear.L | 14,452 | 1 | 0 | 0 | 0 |
| Remainder | 961,651 | 2 | 314 | 313 | 12 |

Both parts have zero zero-area triangles. All defective edge IDs and incidence counts exactly match the benchmark prototype. The receiver interface is stitched with no new open or overfull edges. The nearest inherited defective-edge midpoint is about 3.00 mm from the receiver cap. The full remainder does not pass print-profile QA. Its 325 winding reports in Blender's QA include 313 overfull edges. The QA tool skipped its scene-wide z-fighting and floating tests above its triangle limit. Independent intersection checks covered the cap and insertion region. [Geometry checks](../logs/mesh_validation.json) · [Blender print QA](../logs/asset_qa.json)

| Distances from hidden face to original skin | Ear (mm) | Receiver (mm) |
| --- | ---: | ---: |
| Sampled minimum at 0–0.5 mm from seam | <0.001 | 0.001 |
| Sampled minimum at 0.5–1.0 mm from seam | 0.439 | 0.359 |
| Sampled minimum at 1.0–1.5 mm from seam | 0.921 | 0.949 |
| Sampled minimum at 1.5–2.0 mm from seam | 1.494 | 1.424 |
| Sampled minimum beyond 2.0 mm from seam | 1.991 | 1.928 |
| Conservative lower bound over tested core triangle patches | 1.476 | 1.418 |

Thickness bands are assigned by distance to the nearest seam vertex. The conservative core bound applies to subtriangles wholly within a 2.56 mm radius of the plug axis and subtracts each subtriangle's covering radius from the measured nearest distance to local original skin. Distances beyond 1 mm from the seam meet the 0.8 mm target in the samples. The tapered seam edge is thinner. Its printed durability and continuous minimum thickness outside the tested core remain unverified.

## PETG and next step

For a 0.4 mm nozzle, orient the ear plug upward and the receiver coupon socket upward. The normal-based assessment found zero hidden-interface area more than 45° from vertical on downward faces in both orientations. The ear's organic underside has about 108 mm² of steep downward-facing exterior, so plan exterior support and keep supports off the seat and key. It may be preferable to adjust the ear orientation after reviewing slicer toolpaths. The proposed receiver orientation applies to a locally cropped coupon with a flat base. The complete teddy's print orientation and support strategy remain unresolved. [Orientation measurements](../logs/print_orientation.json)

The next phase is to crop a locally watertight receiver coupon, review first-layer and seat toolpaths, and use the measured 0.179 mm minimum side gap as the initial fit target. No coupon was created or printed. Whole-model printing remains blocked by the inherited remainder defects.

## Deliverables and checkpoints

- [Refined Blender prototype](EarL_refined_prototype.blend) · [Diagnostic ear STL](EarL_refined_diagnostic_mm.stl) · [Diagnostic remainder STL](Teddy_socket_refined_diagnostic_mm.stl). Coordinates are millimeters. The STL payloads were reread and checked against the mesh coordinates. [STL verification](../logs/diagnostic_stl_roundtrip.json)
- [Assembled front](refined_assembled_1.png) · [Assembled rear](refined_assembled_2.png) · [Exploded front](refined_exploded_1.png) · [Exploded rear](refined_exploded_2.png) · [Measured mesh sections](refined_cross_section.png)
- Two Blender 5.1.2 headless launches. The first opened the benchmark prototype, produced the refined preview and ran QA. The second read back the saved prototype and reproduced the seven baseline BVH pairs. Blender logged a denied extension-cache write on the first launch and saved the requested artifacts. [Delivery log](../logs/01_blender_delivery.log) · [Read-back log](../logs/02_saved_mesh.log)
- The first collar solve was numerically infeasible at its initial tolerance. The second solved at a 0.000003 mm tolerance. The first shoulder relief pass selected zero vertices, so the second used the residual contact pair IDs and relieved 16 vertices. Scripts and intermediate meshes remain in `scratch/`. [Checkpoints](../logs/checkpoints.md)

