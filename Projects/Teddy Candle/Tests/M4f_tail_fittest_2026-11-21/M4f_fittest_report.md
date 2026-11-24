# Teddy Candle — M4f: concealed tail joint fit test (2026-11-21)

Disposable prototypes only. The production teddy, the original Tripo objects, the earlier scenes (M4c/M4d/M4e) and the staged prototypes are untouched. Built in Teddy.blend, scene **M4f_FitTest**:
- `M4f_FitTest_Parts`: the tail and 3 coupons.
- `M4f_Work`: source, cutters, crop box (hidden).
- `M4f_Review`: render setup.

## Source and method
- **Source:** the original model after the M4b repair, `teddy_R.stl` (SHA 80d0988c, derived from 3ed3b721, no vertex moved), imported at 1 unit = 0.1 mm.
- **Seam:** the approved crease-corner loop from M4e v2 (every 2°, ball overhang 0.69–1.14 mm).
- **Cutters:** simple revolved solids built from the per-angle joint profile:
  - land 0.5 mm along the fold bisector;
  - cone to 1.5 mm radial;
  - wall with 2° draft;
  - flat floor 4.0 mm below Tripo's seam plane;
  - D-flat chord 1.0 mm inside the wall on the up-the-back side.
  
  Above the seam, the cutter leaves through the air along the crease bisector; checked on 180 slices, with 0 crossings of the original surface.
- **Booleans (Manifold solver), local only:**
  - Tail = crop ∩ tail cutter.
  - Coupon = crop − socket cutter, where crop = original ∩ box (26 × 31 × 26 mm).
- **Coupon base:** a flat face, horizontal in the **production print orientation** (body upright), so the socket prints at the same angle as on the real body.
- **Cleanup:** micro-slivers at the seam were merged at ≤5 µm tolerance.
- **Labels:** engraved 0.6 mm deep on the hidden flat front crop face of each coupon (`L+0.00`, `L+0.05`, `L+0.10`).

## Clearance sign convention
Clearance = gap measured normal to the surface, from the tail plug surface to the body socket surface. **+ = socket larger than plug (gap). 0 = line-to-line (nominal contact).** All clearance is placed in the socket, so **one tail design fits every coupon**.

| Zone | L+0.00 | L+0.05 | L+0.10 |
|---|---|---|---|
| Land (first 0.5 mm from the seam) | 0.00 | 0.05 | 0.10 |
| Cone relief | 0.10 | 0.10 | 0.10 |
| Straight walls and D-flat | 0.15 | 0.15 | 0.15 |
| Floor | 0.30 | 0.30 | 0.30 |

## Validation (measured on the actual meshes)
| Check | Tail | L+0.00 | L+0.05 | L+0.10 |
|---|---|---|---|---|
| Open / non-manifold / winding errors / shells | 0/0/0/1 | 0/0/0/1 | 0/0/0/1 | 0/0/0/1 |
| Self-intersections | 0 | 0 | 0 | 0 |
| Near-zero faces (<1e-6 mm²) | 1 | 0 | 1 | 3 |
| Exterior = original (outside the joint) | max dev 0.005 mm; no new face above the seam (+0.01 mm max) | verbatim | verbatim | verbatim |
| Visible ledge faces (socket faces outside the seam) | — | 0 | 0 | 0 |
| Seam gap at the exterior (nominal) | — | 0.000 | 0.050 | 0.100 |
| Penetration when assembled | — | 0.005 mm (coincident land, numeric) | 0 | 0 |
| Extra travel before the land seats | — | 0 | 0.05 mm | 0.10 mm |
| Bottoms on the floor before the land? | — | no (0.30 floor gap) | no | no |
| Removal straight along the axis | — | free | free | free |
| Rotation play each way (D-flat) | — | 0° (the organic seam also locks it) | 0.75° | 1.75° |
| Glue space | — | 34.5 mm³ | 35.4 mm³ | 36.4 mm³ |
| Bond area (tail interface) | 200 mm² | | | |
| Volume | 1.34 cm³ | 7.40 cm³ | 7.40 cm³ | 7.40 cm³ |

### Structural thickness (minimum material from a hidden joint face to the part's exterior)
| Distance from seam | Tail | Coupon L+0.00 / +0.05 | Coupon L+0.10 |
|---|---|---|---|
| 0–0.5 mm | corner (→ 0 at the edge) | corner | corner |
| 0.5–1.0 mm | 0.80 | 0.48 | 0.80 |
| 1.0–1.5 mm | 1.17 | 1.09 | 1.10 |
| 1.5–2.0 mm | 1.72 | 1.71 | 1.77 |
| beyond 2.0 mm | 2.02 | 1.99 | 2.03 |

- **Edges:** at the seam the edge angles are 125–140° on both parts. These are obtuse corners backed by solid material, not a free ring or flange.
- **Why the corner is thin:** the first ~1 mm from the seam is that corner. Its thickness is set by the exterior crease, which opens 80–107° and leaves 125–140° of material for each part. It can't be thickened without moving the seam, which would change the approved exterior.
- **A longer lead-in cone does not help:** tested at 1.5 / 2.0 / 2.5 mm, the thickness profile was identical and only glue space and plug size shrank. So the 1.5 mm cone is kept.
- **Option if the body rim chips in the test:** rotate the interface about 10° toward the tail. That balances the corners (body about +0.15 mm, tail about −0.15 mm at 0.5–1 mm from the seam) with no exterior change.
- **Zero-clearance land:** it is not a fragile edge, because it is the obtuse corner described above. Seating is reliable: the floor gap (0.30) is larger than the worst stand-off from a 0.1 mm oversize land (0.12).

## Printing (Bambu, 0.4 nozzle)
- **Files** (mm, binary STL):
  - `Teddy_BodyCoupon_FitTest_L+0.00mm.stl`, `…_L+0.05mm.stl`, `…_L+0.10mm.stl`: flat base down, production orientation.
  - `Teddy_Tail_FitTest_print-plug-down.stl`: stands on its flat plug floor. Print **3 copies**, one per coupon.
  - `Teddy_Tail_FitTest_assembly-position.stl`: for checking alignment in the slicer only.
- **Suggested settings:**
  - 0.12 mm layers.
  - X-Y hole and contour compensation 0 (the coupons are the compensation).
  - Detect thin walls on.
  - Elephant-foot compensation on (≥0.15 mm). The tail's plug floor sits on the bed, and a flared first layer would bind in the 0.15 mm wall gap.
  - Tail: no supports. The 1.5 mm hidden cone ring overhangs at a shallow angle (58 mm² of >45° faces, all hidden). Supports would scar the land, so any droop there is part of what the test measures.
- **Test procedure, for each coupon:**
  1. Push the tail in by hand along its axis.
  2. Check that it seats fully, with no daylight at the seam under raking light, and that it needs no excessive force.
  3. Check that rotation is locked and that it pulls out cleanly.
  4. Note any rim chipping.

## Recommendation
Print all three coupons and three tails on one plate (about 10 g each, roughly 30 min). If you print only one, use **L+0.05**:
- **L+0.00** may not seat fully, because FDM holes usually print 0.05–0.1 mm undersize.
- **L+0.10** shows a visible dark line in the renders.
- **L+0.05** gives a hairline seam and 0.75° of rotation play.

Pick the variant that seats fully with the least visible line, and use it for the production body.

## Files
- STLs + this report: `Tests/M4f_tail_fittest_2026-11-21/`
- Renders: `Renders/2026-11-21_m4f-tail-fittest/`
  - `00_fittest_sheet.png`: assembled, seam close-up and socket per variant, plus exploded, plug/D-flat and label views.
  - `10_section_sagittal_actual_meshes.png`, `10_section_transverse_actual_meshes.png`: sections of the real meshes with seam zooms per variant.
- Scripts: `Scripts/m4f_fittest/`
