# ChubbyBeagle head separation checkpoint

Status **PARTIAL**. Source inspection and connector recommendation only. No separation, connector construction, source repair, diagnostic blend, or STL export was performed. Blender 5.1.2 ran in background mode. SHA-256 matched before and after inspection.

## Source and seam

The scene contains the visible V5 working assembly and a separate full-model reference. The proposed workpiece is the visible V5 mesh `_TMP_Head_V5SmoothEyes_UpperFace`, as identified by the scene and project notes. Despite its name, it is one connected head-and-torso island, with bounds about 186.0 × 164.9 × 220.0 mm. The full reference `ChubbyBeagle_FULL_ORIGINAL_Scaled` measures about 212.6 × 189.5 × 340.8 mm and contains the complete exterior. It has four inconsistent-winding edges in the BMesh baseline. Scene scale is one Blender unit per millimeter. The archived full-size ChubbyBeagle print notes specify no scaling, PLA Basic and a 0.4 mm nozzle. The separated V5 print extents require measurement after cutting. The saved V5 tongue and cuff sit away from their assembled poses, which must be accounted for in previews.

The natural neck crease is the preferred boundary. Samples place the rear crease near Z 173 mm and the front chin transition near Z 186 mm. The outline also changes through the sides. A horizontal cut would run across the original exterior in some views. True vertical sections and 2° radial samples show the changing shape. Side arm-pocket relief and the front tongue/chin need close review before closing a seam loop. A continuous hidden loop and the minimum overhang, including within 1 mm above the seam, remain unverified. There were no user-drawn seam picks. The Seam Cut check requires a closed picks loop, and the workflow gives no approval path for substituting unreviewed automatic picks. A candidate picked from actual geometry can be reviewed before a cut.

Nine central vertical probes across a 24 × 24 mm grid recorded no intervening surface between Z 150 mm and the V5 head roof at Z 259.62–264.98 mm. This supports shallow central pockets. It is discrete evidence and does not certify the full pocket envelope or minimum wall thickness.

## Connector proposals

| Method | Advantages and trade-offs |
|---|---|
| Two loose square keys, recommended | Two shallow pockets per part and a spaced pair for rotational alignment. Keys can be printed separately and adjusted during a fit trial. Four pockets require positional accuracy. |
| One loose keyed dowel | A single matched pocket pair sets orientation and is easy to handle. It uses a larger/deeper central pocket and a key flat, reducing the available uninterrupted bonding area. |
| Integrated keyed plug and socket | Two assembly pieces and a broad self-centering lead-in. Requires the largest geometry change and tighter control of relief, seating and printed fit. Lower priority for a glued joint with ample central stock. |

Plain round dowel and glue-only contact do not independently locate head rotation. Concept for two square keys: approximately 8 × 8 × 10 mm each, spaced about 24 mm apart, with pocket allowance starting at 0.15 mm per side and 0.10 mm per end. Use an interior glue land and vertical insertion (head lowers along −Z). For the documented PLA baseline, a PLA-compatible gap-filling adhesive is a working assumption. Check glue relief, squeeze-out and full seating before final dimensions are selected. First orientation candidates are torso feet-face down, head seam-side down if it can be supported without touching the seam/land, and keys on a broad face. Orientation and clearance remain provisional.

The loose keys themselves are a Tier 1 connector type. The complete contoured neck interface is **Tier 2** under the non-planar rule. This calls for swept insertion verification, thickness bands, glue volume, bonding area, and a strongly recommended physical coupon. The workflow asks to log the design in the project's Project.md. This isolated report is the checkpoint record because the user directed all test records here and prohibited changes to shared workflows or production projects.

## Validation and open gates

| Gate | Status | Evidence |
|---|---|---|
| G1 Source | PASS for recording the V5 source baseline | Inventory, BMesh and shared print-profile QA. V5 has 214,118 triangles, one island, zero boundary/overfull/winding errors, 423 degenerate faces, 48 zero-length edges and 794 duplicate vertices as counted by QA. The full print-profile run reported 8,953 coplanar triangle pairs flagged as z-fighting and 8,565 back-to-back candidate pairs at eps = 1 mm. These broad QA signals are separate from the shared intersection validator classifications. The bounded run reproduced the topology counts and skipped UV, z-fighting and floating checks. |
| G2 Seam | UNVERIFIED | True sections and 2° radial samples saved. Closed seam trace, crease fraction, edge angles, per-angle minimum overhang and matched grazing-light glue-line preview remain open for pre-cut approval. |
| G3 Connector | UNVERIFIED | Tier and recommendation recorded here. User decision pending. |
| G4 Exterior | UNVERIFIED | Requires saved split geometry compared with source. |
| G5a Mesh | UNVERIFIED for the joint | V5 source fails print-profile QA. The default shared intersection scan raised IndexError in the shared-edge classification branch. The tighter-weld retry was stopped at the checkpoint time limit without a result. Intersection counts remain UNVERIFIED. Source defects remain inherited. |
| G5b Insertion | UNVERIFIED | Requires saved mating parts and a continuous swept check. |
| G5c Walls and glue | UNVERIFIED | Central depth probed. Actual wall bands, glue volume, bonding area and seating relief require joint geometry. |
| G5d Surface quality | UNVERIFIED | Requires matched flat, grazing and zebra renders and numerical reference-band comparison, then user acceptance. No localized surface rebuild has been justified at the neck yet. Whole-part smoothing would put existing detail at risk. |
| G6 Readiness | PASS for reporting the evidence limit | Local joint readiness undetermined. Whole model has not reached Geometry Valid on this evidence. Archived slicer work applies to a different version. |
| G7 Physical fit | UNVERIFIED | Tier 2 coupon recommended. |
| G8 Report | PASS for this checkpoint | Scripts, measurement files, SVG sections, QA logs and source hashes are in this directory. |

## Workflow ambiguities and limits

- The joint workflow says to start from the original complete model, while the source file also contains the newer V5 assembly with intentional fittings and checkpoints. The report recommends proceeding from the V5 head/torso with its current fittings and using the full original as the exterior reference. This source decision is surfaced at the checkpoint.
- The seam workflow expects user picks and can switch to live Blender or save into its input file. The requested test is headless and isolated. Any later preview must operate on an isolated copy with verified execution mode.
- The joint standard uses about 60° as a general edge minimum and about 110° to accept a near-zero-thickness Tier 2 corner. Both apply in their respective contexts. Neither has been measured on the proposed interface.
- The default intersection validator failure is recorded in `neck_intersections.log`. No shared instruction, skill or validator was edited.

Checkpoint log: source loaded headless, reference and V5 inventoried, profiles and true sections extracted, source QA defects recorded, source hash matched, connector approval pending. Attempt limits remain two attempts per approach and two approaches per stage.


