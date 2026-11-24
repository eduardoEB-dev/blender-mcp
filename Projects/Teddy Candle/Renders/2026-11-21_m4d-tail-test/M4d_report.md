# Teddy Candle — M4d: tail separation test + arm/leg seam proposals (2026-11-21)

## 1. Cutting source verified
- **STL/TeddyFull.stl (359224ce…) is NOT the original.** It has 13 shells. Each one matches a filled GLB part vertex for vertex (≈99%): the 11 parts plus the 2 eye shells. It is the Fill Parts pieces merged into one file.
- **Archive/2026-11-21_preFillParts/TeddyFull_orig.stl (3ed3b721…, verified) is the original connected mesh.** It has 1 main shell plus the floating SideNub shell.
  - 99.23% of its area lies within 0.01 mm of the current GLB's visible surface, 99.83% within 0.05 mm and 100% within 0.05 mm. The max deviation is 0.24 mm, at seam creases only.
  - **Same model, so no Tripo re-download is needed.**
- **Units and transforms:**
  - The STL is in native units (1.0 = 100 mm, matching the 3MF in mm: 82.3 × 75.5 × 100.0).
  - In Blender it is scaled ×1000 to GLB units (1 unit = 0.1 mm).
  - Rotation is 0 and the origin is at the world origin.
- **Cut input:** M4b repair `teddy_R.stl` (80d0988c…).
  - The repair only removed 162 zero-volume flaps and 1 dangling triangle. No vertex was moved.
  - Result: watertight, 2 shells (body plus nub).
- **Engine:** staged M3 `plane_cut.py` 0.2-m3b (e32ea49d…) and harness `run_cut.py` (8b443b78…). Both were run unchanged, nudge 0.
- **Archived for safety:** the M3 engine, the M4b test folder and the old originals were all only in temp folders. I copied them to `Teddy Candle/Archive/`.
- All source GLB, STL and 3MF SHAs were re-checked after the work and are unchanged.

## 2. Plane choice (explicit, not silent)
- **Tripo tail-rim best-fit plane:** normal (−0.0022, 0.9288, −0.3705), point (−0.18, 27.44, 16.30) mm. The rim is within 0.12 mm RMS of that plane.
- **Offset scan along the normal** (section area / loops / surface-to-plane angle):
  - 0 mm: 115 mm², 1 loop. It runs **on the crease floor**: 18% of the outline is nearly tangent (min 3°), which means knife edges.
  - +0.2 to +1.0 mm: 1 loop, angle ≥58°.
  - −0.5 mm and lower: the plane starts hitting the body.
- **Chosen: +0.4 mm toward the tail.** Point (−0.18, 27.81, 16.15) mm. Still in the crease, 1 loop, angle ≥61° all round.

## 3. Validation (TailTest_Tail / TailTest_Body)
| Check | Tail | Body |
|---|---|---|
| Watertight / non-manifold / winding errors | 0 / 0 / 0 | 0 / 0 / 0 |
| Shells | 1 | 1 (SideNub shell split off as `TailTest_ExcludedNub`, hidden) |
| Self-intersections | 0 | 6, all pre-existing in the original on the back body, 0 near the cut |
| Cap | 7,585 tris, area 120.3 mm², flat to 7e-6 mm, normals 100% outward | identical (same triangles) |
| Cap min angle | 0.54° (2 tris < 1°, 17 < 5°); p5 45° | same |
| Exterior deviation from original | 0.000 mm; 0 of 4,959 off-plane verts not in original | 0.000 mm; 0 of 479,972 |
| Volume | 1,041.2 mm³ (Tripo Tail 1,108.5) | sum error 2.5e-13 relative |
| Fit | caps identical, 0 wrong-side faces, no gap or interference | — |
| Rim smoothness | 38.9 mm loop, path/smoothed 1.02, max lateral 0.35 mm (Tripo: 1.115, 0.59 mm); curvature sign changes 0% | same loop |
| Interior rim angle | 111–116° | 61–64° |
| Thin geometry | none: min wall 5.7 mm near the rim | none: 0.4 mm collar on solid body (ray "0.02 mm" readings are outline vertices, artefact) |

Compared with Tripo's rim on this joint: interior angles were tail 39–125° and body 28–61°, with 212 cap slivers.

- **Ribs and quilting:** preserved verbatim. The cut only adds vertices on existing edges.
- **Tripo regions:** kept as the face attribute `tripo_region` on both test pieces. The names are in the object property `tripo_region_names`, and the cap is tagged −1. The body piece has 743 faces of the Tail region: a ≤0.4 mm ring at the crease.

## 4. Visuals
- `00_before_after_sheet.png`: grazing-light EEVEE, identical cameras.
  - 01: assembled rim.
  - 02: assembled 3/4. On the right of the "after" image, the dark area is the arm, which is part of the body test piece; the "before" image shows only the Tripo Body part.
  - 03: tail rim.
  - 04: tail mating surface.
  - 05: body mating surface.
  - 06: exploded.
- `TAIL_A_*.png`: the harness's own before/after/cap renders.

## 5. Arm/leg seam proposals (Seam Cut NOT run)
- Files: `proposed_seam_ArmL.md`, `proposed_seam_ArmR.md`, `proposed_seam_LegL.md`, `proposed_seam_LegR.md`.
- Each file is an ordered closed loop in mm for the original imported ×100.
- Method: Tripo rim, smoothed over about 5 mm, resampled at 0.7 mm, snapped ≤0.6 mm to the most concave nearby vertex.

| Loop | Picks | Length | Concave fraction | Max gap |
|---|---|---|---|---|
| Arm.L | 157 | 132 mm | 1.00 | 2.07 mm (1 gap > 2 mm) |
| Arm.R | 154 | 132 mm | 1.00 | 1.95 mm |
| Leg.L | 106 | 90 mm | 0.95 | 2.18 mm (2 gaps) |
| Leg.R | 108 | 89 mm | 0.98 | 2.02 mm (1 gap) |

**Triple junctions** (red spheres in renders 10–13): two per side, at about (±25, −2, 24.5) mm and (±25, 2.5, 5) mm. Between them, 35 mm of the arm rim runs on the leg and the rest (113–124 mm) on the body.

**Proposed order:**
1. Cut each **arm first** from the whole model. Its loop already encloses both the body and the leg contact, so the arm gets one smooth cut face.
2. Then cut each **leg**. Its loop follows the hip crease and, between the two triple points, the edge of the arm cut face. That stretch has no crease, so Seam Cut's concave check will dip there. Expect to approve it by eye.

**Detail preservation:** every loop runs in a crease (≥95% concave). The arm seam follows the inner arm groove, so the body's horizontal ribs end where the arm already covers them. The leg seam follows the hip crease, and the leg ribs end at the hip. Seam Cut moves no exterior vertex outside the seam band.

## 6. Recommendation
Use the same M3 planar method, with a crease-offset scan and an explicit offset, for these joints:
- Ears ×2 (Tripo rim off-plane 0.47–0.51 mm RMS; check that the offset clears tangency).
- Head ↔ body (M4b plane; re-check with the offset scan).
- Eyes and nose, later, if separate colours are wanted.

Arms and legs stay on Seam Cut after you approve the paths.
