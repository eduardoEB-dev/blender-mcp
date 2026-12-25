# ChubbyBeagle V5 core: repair strategy (read-only inspection)

2026-11-22. Source SHA-256 `33B1A383…7C3E` (unchanged), validator `50F7CA4C…` (unchanged). Nothing was saved and no meshes were modified. Tongue seated with the documented offset (+220.08, -305.14, -1.32) from Project.md (2026-11-20 entry). Script `tongue_crease_inspect.py`, data `inspect.json`, renders `01`–`07`.

## 1. Tongue seated: does it hide the rim?
**Partly.** Of the 33,060 R0 defect faces:

| Role with the tongue seated | Faces |
|---|---|
| Inside the tongue volume | 8,200 |
| Mating surface (≤0.35 mm from the tongue) | 988 |
| **Still visible** around the tongue outline | 16,106 (0–5.9 mm from the tongue, median 2.2 mm) |
| Enclosed and hidden | 7,766 |

The visible remainder is a jagged fringe on the chin and under the chin crease (`02`, `04`). Gluing the tongue in does not hide it.

**Larger finding: the V5 core has no valid tongue pocket.**
- Core surface inside the seated tongue: median 0.92 mm deep, p90 2.6 mm, max 4.3 mm. Box X ±15, Y -52 to -36, Z 164–189.
- Only 1.8% of the tongue surface has a core wall within 0.15 mm, against a 0.1 mm design clearance. Only 22% is within 1 mm.
- Likely cause, per Project.md: the 2026-11-16 voxel head rebuild filled the part pockets ("eyes/nose/tongue/ears/arms recut by boolean LATER"). Only a partial recut followed, and its remnant is the rim ring.
- Consequence: the 2026-11-15 fit (0.1 mm clearance, 25° front/down withdrawal relief over 4 mm, 1.2 mm top trim) is not present in V5.

**Functional surfaces to preserve:**
- The tongue part itself, unchanged. It defines the socket.
- Its visible skin edge.
- The chin crease and the head-underside surface above the tongue.
- The cheeks around the socket.
- The hat and brim seats (not nearby).

## 2. Can the chin rim be repaired locally?
- **Rim-only cleanup is not enough.** Deleting slivers and duplicate sheets leaves the core still intersecting the tongue, so the tongue can't seat.
- **Smallest correct fix: recut the socket locally from the tongue itself.** The cutter is the tongue offset by 0.10 mm, plus a 4 mm sweep along the documented 25° front/down withdrawal. This is the same recipe as the 2026-11-15 fit.
- Order: delete the rim junk first (sliver/duplicate/back-to-back faces inside the rim band, about 3 mm), then one Manifold/Exact difference limited to the socket zone (about 32 × 22 × 28 mm box). Nothing outside the box moves.
- This recreates the socket shape from the existing tongue. It doesn't need a new design and doesn't touch the visible sculpt.
- Alternative (not recommended): a rim-only cleanup. It leaves the tongue interference in place.

## 3. Neck crease: resolve while preserving the crease
- **Evidence:**
  - 14 regions, 1,050 pairs, 739 faces.
  - Maximum penetration 0.42 mm (R3); every other region is 0.20 mm or less.
  - 223 faces are enclosed flaps, 516 lie on the exterior.
  - It is a thin strip at the bottom of the fold (`05`–`07`).
- **Recommended:** a local "nudge". Within ±2 mm of the crease, move only the vertices of the intersecting faces back outside the opposite sheet by ≤0.5 mm along the averaged normal. Then delete any remaining enclosed flap faces and re-close by merging the boundary vertices.
- **Effect:** the crease keeps its shape and depth. Moves stay ≤0.5 mm, below what shows at print scale. No smoothing or remeshing.
- **Seam placement:** after the nudge, retrace the Option A seam on the natural crease of the cleaned surface. **Do not** use the intersection line as the boundary.

## 4. What blocks separation
| Item | Blocks separation? | Why |
|---|---|---|
| Tongue socket (R0 rim + missing pocket) | **Yes** | The seam's chin peak (Z≈183.5) runs through the socket, and the tongue reaches Z 186, so the socket straddles the cut. It must be correct before both parts inherit it. |
| Neck crease chain | **Yes** | It lies on the seam (0–3 mm). Cut edges would inherit the intersections. |
| Near-crease specks (R16, 23, 27, 31; 28 pairs) | No; check in Stage 3 | 4–9 mm from the seam, head side |
| Arm-socket rims (111 pairs) | No; before full print | Body, ≥9 mm from the seam |
| Eye-socket slivers (R1, R4) | No; before full print | Ambiguous only, about 50 mm away. Same likely cause, so check the eyes, nose, ears and arms for interference too |
| Region outside the r73 sphere | No; before full print | Not scanned |

## 5. Before/after evidence
- `01`: tongue seated (before)
- `02`, `04`: defect roles with the tongue seated (orange = still visible, purple = inside tongue, blue = mating, green = hidden)
- `03`: tongue removed
- `05`–`07`: crease flaps (red = enclosed flap to remove, yellow = exterior faces to nudge)

## 6. Staged procedure (each stage needs its own approval)
| Stage | Action | Validation | Rollback |
|---|---|---|---|
| 0 | Back up `ChubbyBeagleCandle.blend` (hash-check the copy). Work on `_TMP_Head_V5_Repair`, a duplicate of `_UpperFace`; keep the original hidden. | Hash recorded | Delete the duplicate |
| 1 | Chin rim junk removal, rim band only | Face-count delta; manifold/boundary check; no vertex outside the band moves | Hidden checkpoint `_Repair_S0` |
| 2 | Socket recut: offset tongue + 25° relief cutter, socket box only | Tongue interference 0; clearance 0.08–0.15 mm over ≥90% of the glue face; withdrawal sweep 0–30 mm without collision; validator on the R0 box: 0 crossings, 0 overlaps, no ambiguous; manifold | `_Repair_S1` |
| 3 | Crease nudge ±2 mm, max 0.5 mm moves, then flap delete and merge | Max move ≤0.5 mm; validator on the crease band: 0 crossings, 0 overlaps; manifold; crease depth profile vs source within 0.3 mm at 2° samples | `_Repair_S2` |
| 4 | Full-sphere validator rescan | Groups A and B at 0; remaining groups C, D, E listed | `_Repair_S3` |
| 5 | G5d: flat, grazing and zebra views at 3+ angles plus chin/crease close-ups, before vs after; deviation map vs source outside the repair bands = 0 | User accepts the look | `_Repair_S3` |
| 6 | Save, then re-trace the Option A seam on the repaired mesh for approval (no cut yet) | Seam trace review | Restore the Stage 0 backup |

Attempt limit: 2 tries per stage; on failure stop and report.

## Gates
| Gate | Status |
|---|---|
| G1 Source | PASS |
| G2 Seam | FAIL as-is (socket and crease); re-evaluate after Stage 6 |
| G3 Keys | PASS for defect clearance (33.8 mm) |
| Tongue fit (existing joint) | **FAIL**: core intersects the seated tongue up to 4.3 mm |
| G5a Mesh | FAIL now; Stages 2–4 target PASS locally |
| G5d | UNVERIFIED (Stage 5) |
| G4, G5b, G5c, G7 | UNVERIFIED (after separation) |
