# Teddy Candle — M4g: full tail/body joint engineering prototype (2026-11-21)

**Status: PROTOTYPE.** These are disposable copies. The production teddy geometry is not replaced, and the clearance is provisional until physical testing (PLA/PETG). The original objects and the M4c–M4f scenes and tests are untouched.

## Build
- **Body:** the full original after the M4b repair (`teddy_R`, SHA 80d0988c), with the SideNub artifact shell excluded, minus the approved socket cutter at **L+0.05**:
  - land 0.05 mm;
  - cone 0.10 mm;
  - walls and D-flat 0.15 mm;
  - floor 0.30 mm.
- **Tail:** the M4f tail. Original ball exterior, crease-following seam, plug with D-flat.
- **Method:** one Manifold Boolean (body − socket cutter). Micro-sliver cleanup at ≤5 µm was limited to within 12 mm of the joint. One Boolean fold of 0.0007 mm² on the seam was removed.
- **Blender:** scene **M4g_TailJointPrototype**:
  - `M4g_Assembled`: `PG_Body_L005` and `PG_Tail` in their final positions.
  - `M4g_Separated`: linked copies, exploded.
  - `M4g_Work`: the source copy, hidden.
  - `M4g_Render`: lights and camera.

## Validation
| Check | Body | Tail |
|---|---|---|
| Open / non-manifold / winding / shells | 0 / 0 / 0 / 1 | 0 / 0 / 0 / 1 |
| Self-intersections | 4, all pre-existing in the source, 27–85 mm from the joint; 0 near the joint | 0 |
| Exterior | all vertices more than 15 mm from the joint are identical to the source; all 2,392 new faces lie inside the seam (0 visible-ledge faces) | max deviation 0.005 mm; no new face above the seam |
| Volume | 223.54 cm³ | 1.34 cm³ |

| Fit (body + tail) | Result |
|---|---|
| Penetration when assembled | 0 |
| Seating | lands on the land after 0.05 mm of travel; the floor never bottoms (0.30 mm gap) |
| Removal along the insertion axis | free, no collision |
| D-flat rotation play | ±0.75° |
| Seam gap at the exterior | 0.047–0.050 mm nominal (closes as the land seats) |
| Glue space / bond area | 35.4 mm³ / ≈200 mm² |

**Structural thickness** (minimum material from a hidden joint face to the exterior, by distance from the seam):

| Distance from seam | Body | Tail |
|---|---|---|
| 0.5–1.0 mm | 0.49 mm | 0.80 mm |
| 1.0–1.5 mm | 1.09 mm | 1.17 mm |
| 1.5–2.0 mm | 1.72 mm | 1.72 mm |
| beyond 2.0 mm | 2.00 mm | 2.02 mm |

The first ~1 mm is the obtuse seam corner (125–140°), backed by solid material.

**Seam appearance:** the renders show only a hairline in the existing crease, coinciding with the tail's colour boundary. There is no flat body cap, ring or ledge.

## Files
- **STLs (mm), in this folder:**
  - `PROTOTYPE_Teddy_Body_TailSocket_L+0.05mm.stl` (47 MB, full body).
  - `PROTOTYPE_Teddy_Tail_print-plug-down.stl`.
  - `PROTOTYPE_Teddy_Tail_assembly-position.stl`.
- **Renders:** `Renders/2026-11-21_m4g-tail-joint-prototype/`
  - `00_prototype_sheet.png`: assembled full view; back, side, top and bottom close-ups; separated view; socket; plug.
  - `10_sections_prototype.png`: actual-mesh sections with seam details.

## Open items before production
- **Physical fit test:** the M4f coupons (L+0.00 / +0.05 / +0.10) confirm or replace the L+0.05 baseline.
- **Material:** PETG usually needs about +0.05 mm more clearance than PLA, and it strings and sticks at tight lands. Re-confirm the clearance with a PETG coupon if the production prints will be PETG.
- **Weak point to watch:** the body rim in the 0.5–1.0 mm band (0.49 mm). If it chips, rotate the interface about 10° toward the tail. There is no exterior change.
