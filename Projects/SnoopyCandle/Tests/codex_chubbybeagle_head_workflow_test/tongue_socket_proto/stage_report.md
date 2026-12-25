# ChubbyBeagle tongue-socket prototype: Stage 0–2 report

2026-11-22. **Result: PARTIAL. Stage 0 PASS, Stage 1 FAILED (2 approaches, 3 attempts), Stage 2 not applied** (only its read-only checks ran).
`ChubbyBeagleCandle.blend` SHA-256 is `33B1A383…` before and after. Shared skills and benchmarks are untouched. The prototype has been rolled back to S0 (`8B97414E…`).

## Stage 0: PASS
- `ChubbyBeagleTongueSocket_proto.blend` (43 MB) contains `REF_UpperFace_source` (hidden), the working copy `S0_Core_original`, the tongue at its documented seat (object transform only; geometry untouched; bbox verified), and the nose, ears, eyes and arms.
- Checkpoint `checkpoints/S0_original_duplicate.blend` matches by hash (`S0_hashes.txt`).

## Stage 1: FAILED
| Try | Method | Result |
|---|---|---|
| 1a | Exact INTERSECT with the socket box (self-intersection on) + Exact DIFFERENCE for the outside piece | Outside piece did not delete the in-box faces (199k faces kept, 0.9 s), so the stitch doubled geometry. Rejected. |
| 1b | Same, with the outside piece built by bmesh plane bisect + delete | Stitch closed (0 boundary edges), but the in-box area was unchanged (3,649 vs 3,652 mm²) with 90.6k overfull edges. The junk was not removed, only split 6×. Rejected. |
| 2 | Exact self-UNION resolve, keep only in-box faces | Identical to 1b (148,369 faces, 90.6k overfull edges). Rejected. |

- **Why:** the junk is mostly coincident back-to-back sheets. Blender's Exact solver merges coplanar faces into shared non-manifold edges instead of cancelling them, so winding-number booleans cannot remove it.
- In all attempts the shape was unchanged (max vertex deviation 3.5e-5 mm). The failure is topological only.
- An earlier per-face inside/outside test (9-ray vote) was also unreliable: 57% of faces came back unsure, including clean areas.
- Rejected files are kept for evidence: `checkpoints/REJECTED_S1_*.blend` and `stage1_*_REJECTED.json`. Scripts: `stage1_attempt2_intersect.py`, `stage1_approach2_union.py`.

## Stage 2 read-only findings (no cut made)
**Withdrawal direction** (`path_check.py/json`). Measured as core surface the tongue sweeps through when pulled 0–30 mm along the path, outside the seated envelope + 0.15 mm. Directions are angles below horizontal, toward the front.

| Path | Relief needed | Visible relief | Visible depth median / max |
|---|---|---|---|
| 0° | 149 mm² | 126 mm² | 0.37 / 12.8 mm |
| **15°** | **105 mm²** | **95 mm²** | **0.31 / 4.0 mm** |
| 25° (documented) | 158 mm² | 154 mm² | 0.32 / 6.3 mm |
| 35° | 254 mm² | 252 mm² | 0.33 / 10.4 mm |
| 45° | 337 mm² | 335 mm² | 0.34 / 12.2 mm |

- **The documented 25° is not verified as the best path on V5.** 15° needs the least relief.
- Every direction needs visible relief, mostly a lip about 0.3 mm deep around the rim. The large maxima probably come from the junk fins in the samples, which are still present, so the figures are upper bounds.
- With the chin as it is now, any socket cut would visibly change the rim edge by about 0.3 mm. Under your stop rule this needs your decision.

**Clearance recommendation: start at 0.15 mm normal clearance**, with 0.10 / 0.15 / 0.20 mm coupons.
- PETG on FDM typically runs ±0.1 mm on curved walls, and ooze/elephant foot tighten fits.
- A curved part inserted along a path at 0.10 mm risks binding before it seats.
- Gap-filling adhesives (gel CA, epoxy) bond best at roughly 0.05–0.2 mm.
- 0.20 mm widens the visible glue line at the rim and loosens location.
- None of these values is physically verified. Keep the clearance as a parameter.

## Other pockets (read-only, `../other_pockets/pockets.json`)
| Part | Core inside part: median / p90 | Note |
|---|---|---|
| Tongue | 0.92 / 2.59 mm | Pocket filled (confirmed) |
| Ear L / R | 0.09 / 0.36 and 0.09 / 0.91 mm | Possible shallow interference; 13 mm above the interface, so it doesn't affect the cut |
| Nose, eyes, arms | ≈0 / ≤0.4 mm | No obvious filled pocket |

Method: nearest-face sign, approximate; maxima near part edges are sampling noise. The arms sit on the body.

## Recommended next approach (needs approval)
Automatic booleans can't clean this rim. Recommend the project's proven **face-level band rebuild** (as in the 11-21 eye-rim pass):
1. Delete faces in a ≤3 mm band around the socket rim, plus everything inside the tongue envelope.
2. Fit the clean chin surface around the band (MLS, pinned outside the band).
3. Re-mesh the band with CDT at about 0.5 mm onto that fit.
4. Then cut the socket with the parametric cutter (0.15 mm clearance, 15° path, 4 mm relief).

Validation per stage as in the plan: validator on the box, manifold, insertion sweep, G5d.

Decisions needed:
- Accept about 0.3 mm of visible rim relief?
- Use 15° instead of the documented 25°?
- Or trim the tongue's upper edge instead (requires a separately approved tongue change)?

## Gates
| Gate | Status |
|---|---|
| Stage 0 isolation and rollback | PASS |
| Stage 1 defect removal | FAIL |
| Socket clearance / insertion / validator / G5d | UNVERIFIED (not built) |
| Production files unchanged | PASS (hashes) |
