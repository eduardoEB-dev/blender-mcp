# Teddy Candle Ear.L PETG fit coupons

**All three variants passed computational geometry validation and were exported for physical testing.** The plug, tip chamfer, keyed flat, and mating collar come directly from the validated Phase 2 Blender prototype. The socket cavity was widened for B and C. The production files and earlier phases were preserved.

## Geometry and files

Each set has an engraved letter and insertion-direction arrow on the outer wall. The footprint is 22.00 × 16.50 mm per object. Plug coupons are 8.25 mm high and socket coupons are 7.21 mm high. Both have flat 363 mm² bed faces. The outer backing gives a thumb grip and is recessed away from the mating collar, so the original seat controls insertion depth.

| Variant | Target side gap | Measured minimum | Plug STL | Socket STL |
|---|---:|---:|---|---|
| A | 0.179 mm | 0.178649 mm | [A plug](EarL_A_Plug_mm.stl) | [A socket](EarL_A_Socket_mm.stl) |
| B | 0.230 mm | 0.230000 mm | [B plug](EarL_B_Plug_mm.stl) | [B socket](EarL_B_Socket_mm.stl) |
| C | 0.280 mm | 0.280000 mm | [C plug](EarL_C_Plug_mm.stl) | [C socket](EarL_C_Socket_mm.stl) |

The A cavity is the unmodified benchmark clearance. B and C scale the actual polygon rings at the mouth, straight walls and floor in the transverse plane. The scale factors were solved against minimum polygon-boundary distance. The original socket depth of 3.65 mm and plug depth of 3.50 mm were preserved. The final assembled meshes measure 2.850 mm of straight engagement and 0.300 mm of floor clearance for all variants. The D-flat indexes rotation. There is no snap or detent. Axial retention depends on the printed fit and can be weak in a loose pair.

[Six-object 3MF](EarL_PETG_Coupons_A_B_C.3mf) · [Blender source](EarL_PETG_Coupons.blend) · [Dimensioned diagram](coupon_dimensions.png) · [Side-by-side render](coupons_side_by_side.png)

## Validation

- All six exported meshes have one connected, watertight shell, consistent winding, positive volume, and zero nonadjacent self-intersections. Blender's print QA passed each object individually. The initial combined QA reported the deliberate separation of print-bed objects as detached geometry.
- Each pair passed a continuous 10 mm rigid axial sweep at fixed keyed alignment, with zero positive-offset interference intervals above a 0.000004 mm threshold. Separate checks at fixed offsets from 0.0001 to 10 mm also found zero intersections before seating. The retained collar and rim touch at the seated pose.
- The socket floor has 2.00 mm stock. The cavity has at least 4.95 mm of lateral stock to the marked exterior wall or another perimeter face. The plug has at least 3.34 mm of axial backing under the retained rim. These load-bearing sections exceed 0.80 mm. The matching rim includes thin transition geometry inherited from the Phase 2 collar.
- The six STLs contain millimeter coordinates and the 3MF declares millimeters. The 3MF has six named build objects with bed placements and no slicer-specific settings. Reopening the archive and rereading the STLs verified vertices, topology, and placements where applicable. Bambu Studio import and slicing were not run in this phase.

[Geometry and insertion checks](../logs/validation.json) · [Per-object Blender QA](../logs/asset_qa_individual.json) · [Export verification](../logs/export_verification.json)

## Print orientation and physical test

Use the supplied orientation for PETG and a 0.4 mm nozzle. The flat bases are at Z = 0, with the plug pointing up and the socket open upward. The mating surfaces have zero downward-facing area beyond the 45° overhang threshold in this orientation. The external engravings introduce short local bridges. Preview the slice for collar perimeter continuity and label bridges. Start without supports in the socket or on the mating surfaces. Keep the same filament, profile, compensation, and plate settings across the three sets.

1. Let the parts cool, then remove loose strings without modifying the mating surfaces. Record material, layer height, compensation, and any print defects.
2. Start with C, then B, then A. Match the letters, bring the mating faces together, and align the D-flats. Push straight along the marked insertion axis with finger pressure. Stop at hard binding. Record the peak force if you have a gauge, or record a consistent qualitative rating.
3. Check for full collar seating. View the seam against a light and record the largest visible gap and any rocking. Hold the pair over a tray and invert it to check whether the ear side stays attached under its own weight.
4. Pull straight apart by hand. Record removal force or rating, and check for whitening, distortion, abrasion, or sticking. Repeat three cycles with the same technique and note any change. These coupons evaluate dry fit and do not confirm adhesive performance.

| Variant | Insertion force or rating | Fully seats? | Largest visible gap | Retains under own weight? | Removal force or rating | Rocking, damage, or change after three cycles |
|---|---|---|---|---|---|---|
| C · 0.280 mm | | | | | | |
| B · 0.230 mm | | | | | | |
| A · 0.179 mm | | | | | | |

**Print setup**   
Filament and batch __________ · Layer height __________ · XY compensation __________ · First-layer compensation __________ · Printer and plate __________

## Execution checkpoints

1. Blender 5.1.2 opened the Phase 2 prototype. The first extraction check compared float32 Blender coordinates to a float64 reference and failed an exact comparison. The second cast the reference to the stored precision, verified coordinate and face arrays, and extracted the original mating patches.
2. Built the six objects with engraved marks in Blender, exported the working arrays, and solved and checked the actual polygon gaps and insertion paths.
3. Reopened the Blender project, verified mesh coordinates and triangle indices, ran per-object print QA, and reviewed the side-by-side and wire renders before packaging. Four headless Blender launches total.

Physical fit remains unverified. Use the results table to select a clearance after printing the coupons.

