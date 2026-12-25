# ChubbyBeagle V5 core: defect diagnosis before separation (read-only)

2026-11-22. Object `_TMP_Head_V5SmoothEyes_UpperFace`, sphere C (462.9, -8.35, 176) r 73, shared validator `50F7CA4C…6E50`, default weld. Source SHA-256 `33B1A383…7C3E`, the same before and after. Nothing was saved to the .blend.

## Method
- One justified rescan (the earlier JSON listed only 20 pairs) with the full pair list. Counts are identical to `validator_repair/chubbybeagle.log`: 22,347 crossings, 7,706 overlaps, 73,596 ambiguous, 101 degenerate. Scan 160 s.
- Per-triangle visibility: 48-direction ray escape from just off each face. A face counts as visible if any ray escapes.
- Clustering: triangles linked by a flagged pair or lying within 2 mm. This gives 33 regions.
- Seam = the Option A definition copied from `hybrid_feasibility/measure.py`: natural crease outside r 39, Z 174 land inside r 24, blended between. Keys = 8.3 × 8.3 × 10.2 mm pocket envelopes at local (±12, 0), Z 168.9–179.1.

## Defect regions
| Group | Regions | Pairs (crossing / overlap / ambiguous) | Location | Seam distance | Visible | Type |
|---|---|---|---|---|---|---|
| **A: chin tongue-socket rim** | R0 | 101,403 (21,572 / 7,307 / 72,524) | front, local Y -34 to -58, Z 163–188 (Z range matches the tongue's 162–186) | **0 mm: the seam peak crosses the upper rim** | yes, in a recess (max ray escape 0.35) | Boolean cut remnant. About 24k micro-slivers (median edge 0.17 mm), 74% of overlaps back-to-back (zero-thickness sheets), 560 exact duplicate faces, 33 of the 101 degenerate faces |
| **B: neck crease chain** | R2, 3, 5–9, 11, 13, 17, 20, 24, 26, 29 | 1,050 (648 / 374 / 28) | both sides and front-sides, angles about 160–250° and 290–20°, Z 169–176 | 0–3 mm, **on the crease line** | yes, inside the crease | The head underside surface dips into the neck surface. The crease is partly a real intersection line. Largest: R2 at -X side (640 pairs, 13 mm) |
| C: near-crease specks | R16, 23, 27, 31 | 28 | head side, Z 173–175 | 4–9 mm | partly | Small local crossings |
| D: arm-pocket rims and below | R10, 12, 14, 15, 18, 19, 21, 22, 25, 28, 30, 32 | 111 | body, arm-socket rim edges, Z 147–162 (R22 head side) | ≥9 mm (mostly 11–25 mm) | yes | Crossings at socket rim folds |
| E: eye-socket floors | R1, R4 | 1,057 (0 / 13 / 1,044) | head, Z 230–232 | about 50 mm | yes, in sockets | Sliver remnants of the eye-fit cuts. Ambiguous, not proven defects |

Key pockets: **no triangle inside ±10 mm of either key center between Z 150 and 200.** The nearest defect is 33.8 mm away (R0). Earlier probes found the central stock solid and at least 27.4 mm from the exterior.

## Effect on the operation
- **A (seam boundary):** affected. The cut at the chin peak passes through R0's rim. A cut there would inherit slivers, back-to-back sheets and crossings into both parts' seam edges.
- **B (hidden glue land):** the central land (r < 24) is clean. The blend zone and outer land edge reach the crease chain (group B).
- **C (key pockets):** clean, with ample stock (evidence, not a wall-thickness certificate).
- **D (visible exterior):** R0 is visible inside the mouth/tongue recess; the tongue may hide it after assembly (unverified). Group B is visible as a crease line. D and E are visible but small. No defects were found on the open cheeks.
- **E (valid separated parts):** not achievable as-is. Groups A and B sit on the cut, so the seam faces would not be intersection-free.

## Recommendations
**Group 1: repair before separation (localized, no smoothing)**
1. **R0 tongue-socket rim.** Rebuild only the rim band (about 3 mm either side of the ring) on the working duplicate. Delete the sliver/duplicate sheet faces, then re-bridge or re-run the tongue-socket cut once with Manifold/Exact on a clean surface. The rest of the socket and the sculpted chin stay untouched. Rescan the R0 box: the target is 0 crossings, 0 overlaps and no ambiguous pairs at the rim.
2. **Group B crease chain.** Resolve the intersection in a ±3 mm band around the crease only (self-intersect/knife-resolve, then remove the inner fragment), or let the separation cut sit exactly on the resolved intersection line. Rescan that band.

**Group 2: before whole-model printing.** Groups C and D (139 pairs, small, local resolve), plus a whole-object rescan outside the sphere (not covered here).

**Group 3: investigate.** Group E eye-socket slivers (ambiguous only; confirm via the weld 1e-6 run whether they persist). Whether R0 is hidden once the tongue is glued in. Seam trace at the chin peak, which could move off the rim, but the rim is still at the exterior.

## Verdict
**Separation should not proceed yet.** It needs a preliminary localized cleanup of R0 and the crease chain (Group 1). The key pockets need no cleanup.

## Gates
| Gate | Status |
|---|---|
| G1 Source | PASS: hash unchanged, defects inherited and mapped |
| G2 Seam | FAIL as-is at the chin peak and crease chain; UNVERIFIED after Group 1 |
| G3 Connector locations | PASS for defect clearance; walls/glue still UNVERIFIED |
| G4 Exterior | UNVERIFIED (no split) |
| G5a Mesh / self-intersection | FAIL for the region; local joint UNVERIFIED until Group 1 is repaired and rescanned |
| G5b, G5c, G5d, G7 | UNVERIFIED (need saved parts) |
| G8 Report | PASS |

## Files
`extract.py`, `analyze.py`, `r0.py`, `render_closeups.py`, `scan_counts.json`, `scan_data.npz`, `clusters.json`, `01_defect_map.png`, `02_seam_overlay_unrolled.png`, `03_chin_side_closeups.png`, `04`–`08` renders, `extract.log`, `render.log`.

Limits: the scan covers only the sphere. The 2 mm clustering chains the whole rim into one region. Visibility comes from a ray proxy. The tongue's seated pose was not loaded.
