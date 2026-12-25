# Blender shared self-intersection validator repair

## Root cause

The default regional ChubbyBeagle command reproduced the original IndexError at the shared-edge lookup in _classify. The instrumented rerun in [trigger.log](trigger.log) captured triangles with distinct geometric coordinates and nonzero areas (4.82e-6 and 2.47e-6 mm²). Their two weld signatures were [44389, 44525, 44526] and [44389, 44526, 44526]. Two corners of B only 1.53e-5 mm apart fell into one weld cell at a tolerance of 3.319e-5 mm. The signatures have two shared IDs, but all three B corners carry one of those IDs. The coplanar shared-edge branch treated the two labels as a one-to-one shared edge and indexed the empty list of unshared B corners. The weld collision, rather than a zero-area input, caused this crash.

The preserved finer-weld log eventually emitted JSON. It covered 88,962 triangles and 4,436,185 broad-phase candidates with weld 1e-6 mm. The earlier checkpoint was recorded before the result appeared. Its 22,353 crossing, 7,700 overlap and 130,983 contact counts are historical validator classifications. The narrower weld does not tighten the plane tolerance, which remains 3.319e-5 mm.

## Repair

- The CLI flags, importable run entry point and JSON envelope are preserved. The shared self_intersect.py tests repeated IDs before using adjacency shortcuts. For those pairs it evaluates the original coordinates without welded adjacency, retains established crossings or overlaps, and records unresolved results as ambiguous. It counts exact geometric degenerates and collapsed weld signatures separately even if the broad phase yields no pair for a face. Triply shared signatures receive a geometric coplanarity and overlap check.
- A tolerance-expanded bounding-box filter rejects spatially separated pairs before classification. The JSON retains the original broad-phase candidate count and adds the number actually classified. Per-object status is FAIL for counted crossings or overlaps and UNVERIFIED for unresolved ambiguity or degeneracy in the absence of definite defects. A clean result keeps the existing Boolean pass field.
- The shared test_self_intersect.py adds eight cases covering the exact ChubbyBeagle pair in both orders, coincident triangles, a coarse weld of separate parallel faces, shared-vertex coplanar overlap and contact controls, isolated degeneracy, a degenerate pair and a non-manifold edge.

## Regression evidence

| Test | Expected | Actual | Verdict | Runtime |
|---|---|---|---|---|
| Original ChubbyBeagle reproduction | IndexError with preserved parameters | Reproduced and exact pair captured | PASS | Original traceback saved |
| Installed synthetic suite | All 14 originals and all 8 new cases | 22/22 | PASS | 3.80 s process time |
| Teddy Phase 1 | 17 crossings, 7 nonshared and 10 shared | 17 with the exact 7/10 split; 0 overlaps | PASS | 7.61 s scan |
| Teddy Phase 2 | 0 proper crossings | 0 crossings, 0 overlaps, 0 ambiguous | PASS | 7.63 s scan |
| Teddy Phase 3 | 0 proper crossings on six coupon objects | All 6: 0 crossings, overlaps or ambiguous pairs | PASS | 10.73 s total scan |
CHUBBYBEAGLE_ROWS

## ChubbyBeagle findings

CHUBBYBEAGLE_DETAILS

The crossing and overlap totals count triangle pairs, not distinct repair regions. Exact-zero-area triangulated faces and repeated weld signatures are separate metrics and can overlap. This localized scan selected triangles with at least one vertex within the requested sphere. It does not characterize areas outside the selection or every triangle that spans the region with all vertices outside it. Source print QA previously reported 423 degenerate faces, 48 zero-length edges and 794 duplicate vertices on the whole workpiece using its own thresholds. Those QA counts and this scan have different definitions and coverage.

## Tolerance and coverage limits

The detector uses float64 arithmetic on Blender's evaluated triangles and a default tolerance of max(1e-6, 1e-7 × object bounding-box diagonal), in world units. Weld IDs are floor-quantized cells. Close positions across a cell boundary can have different IDs. Near-tolerance distinctions can change with the weld setting. Exact degeneracy is counted separately; near-degeneracy is covered only to the extent identified by weld collapse or the pair classifier. Coincident surfaces can create many overlaps. Non-manifold topology, face winding, mesh solidity and print readiness still require mesh QA. The validator identifies surface intersections and does not establish that one closed shell is outside another when their surfaces never cross.

## Installation and rollback

The authoritative files are in C:/Users/eduar/.agents/skills/blender-asset-qa/scripts. Original and installed SHA-256 hashes are recorded in [original_hashes.json](original_hashes.json) and [installed_hashes.json](installed_hashes.json). Byte-for-byte originals are in the [timestamped shared backup](C:/Users/eduar/.agents/blender-library/backups/2026-11-22/blender-asset-qa/validator-2026-11-22_113344). To roll back, copy self_intersect.py.bak over self_intersect.py and test_self_intersect.py.bak over test_self_intersect.py in the authoritative scripts folder and verify both hashes against original_hashes.json.

The installed Blender 5.1.2 CLI and Python run interface were exercised. Claude Code's junction was verified to target the authoritative skill. The Codex and OpenCode shared skill path is unchanged. End-to-end invocation through each of Claude Code, Codex and OpenCode/Qwen was not tested. There were no changes to skill instructions, workflows, agent configuration or production meshes. ChubbyBeagle's source SHA-256 matched the first checkpoint. Teddy fixtures and earlier results were read-only. ChubbyBeagle's separation remains paused.
