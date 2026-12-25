# TryCatch Designs — Rebuild Jagged Surfaces

Use this Blender workflow on Tripo AI meshes with spikes, ripples, ragged joins, or stretched triangles. Rebuild the affected surface from the surrounding shape, then join it back to the original mesh. Keep the silhouette, volumes, and print-part fit that were already approved.

## Start with one useful preview

Give the agent the Blender mesh name, one marked screenshot, and the parts that must still fit. Mark intentional details in the same area, such as a lip, crease, hard edge, or sculpted texture (fur, stitching, ribs) that must survive. An active Edit Mode selection or world coordinates can help the agent locate a defect. The screenshot shows how the surface should read in the assembled model.

Keep the approved source in place and build on a duplicate with its own mesh data. Capture one reference view with the neighboring parts fitted. Pick a representative patch that includes the defect and enough intact surface to establish the shape. When the entire cheek or panel is rough, plan around that continuous surface from the start so a repair does not end halfway through an equally rough area.

## Protect the fit before rebuilding

- Keep the transforms of the source and all mating parts. Evaluate geometry in world coordinates, including each object's transform.
- Identify and retain socket openings, the surface right at each visible rim, mating faces, keys, and glue planes. For a stepped seat, preserve both levels, the step, and the contact footprint. For an eye, compare how much of the eye is exposed around its rim as well as where the eye object sits.
- Use the neighboring parts and the mesh topology to identify those features. Allow a transition band in the surrounding exterior according to the actual geometry and available clearance. Retain a baseline of the protected geometry and the assembly contacts before editing.

## Rebuild the surface

1. **Choose a local viewing direction.** Fit in a plane aligned with the surface. Cast rays or project triangles onto that plane. Sample the clean surrounding surface and discard samples from the jagged defect, the back side, and protected features as appropriate. If the projection crosses a fold or sees multiple relevant layers, pick another direction or use separately oriented patches joined in 3D. This is particularly important between closely spaced sockets.
2. **Fit the underlying shape.** For a simple patch, use a low-order surface fit from the good samples. For a broader curved patch, use a constrained height field with a thin-plate or biharmonic fit. Anchor it to the sound mesh around the patch and hold the protected edges in place. Compare sections to the source so the cheek, brow, or other feature retains its volume. Use a falloff in the transition so the slope also blends at the join. In textured areas, fit only the underlying form and then put the original fine detail back (as an offset from the old fitted form), or keep the patch out of the texture. Never fill texture with a smooth fit.
3. **Replace the damaged topology.** Keep the existing boundary edges that will be stitched back. Remove the spiky or stretched triangles inside, lay down evenly spaced sample points, and use constrained triangulation to respect the boundary loops and any holes. Lift the triangulated points onto the fitted surface and stitch them to the existing edges. Clean up coincident points or slivers locally when they would prevent a clean stitch. Check that the boundary loops are simple before filling.
4. **Scale to the part.** Pick a triangle spacing fine enough for the smallest feature the patch needs to retain. The V5 head trial used roughly 1 mm spacing across the rebuilt cheek, with finer original geometry retained at the eye rim. Choose spacing and a blend width from the current part and print scale. If the preview leaves a halo, move the boundary to a cleaner stretch or carry the repair across the continuous surface to a natural seam, such as one covered by a fitted ear.

This technique changes both the surface and its triangles. Use the same shading in comparisons so Blender's smooth shading cannot hide a ridge that will still print. Flat shading is the default for every review render.

## Check the preview and finish

A watertight, manifold repair is **not** finished if the surface looks jagged, choppy, faceted or wavy. Surface quality is its own gate (G5d in `Workflows\Concealed Assembly Joints\Project.md`, *Validation rubric*), separate from the topology checks.

- **Renders:** `blender-asset-qa/scripts/surface_review.py --objects <original> --compare <repair> --center <patch centre> --radius <patch radius>` gives flat, grazing and zebra views with matched cameras: at least 3 angles plus a close-up of the full blend band. Install the mating parts for the fitted view (MCP `look`, same camera). The images are evidence only. The agent states what it sees, and the user accepts the final look.
- **Numbers**, measured against a **clean reference band of the same mesh** (no fixed thresholds): angle between neighbouring faces (p95/max; spikes and facets), residual from a local smooth fit (bumps and dents), normal jump across the blend boundary (halos and steps), displacement from the original (p95/max and where). Inside the patch they should fall within the reference band's range. Protected and textured areas: unchanged. These are one-off scripts; save them with their output. If they weren't run, report them as UNVERIFIED.
- **Print size:** judge at the real mm scale. Deviations or facets of ~1 layer height or ~½ nozzle and up are likely visible. Use a slicer preview of the area when available; otherwise report "slicer not checked".
- **Classify defects:** from the source / introduced by the repair / print process. Layer stepping on shallow slopes is fixed with orientation or layer height, not by editing the mesh.
- **Shape and fit:** check the silhouette, protected edges, planes and socket geometry against the original. Compare the gap and the *location* of any contacts with each mating part in world coordinates. An overlap count alone can change when the mesh is retriangulated.
- **Topology:** open or non-manifold edges, inconsistent winding, degenerate faces (`qa_check.py`), self-intersections (`self_intersect.py`). For an already flawed source, record the baseline and report new defects as well as removed ones.
- **Gate:** report surface quality as PASS / FAIL / UNVERIFIED next to the topology result. FAIL → move the boundary, widen the patch or change spacing, within the retry limits. Never smooth over intentional details, texture or hard edges to get a pass.
- Stop at the preview before saving or expanding to the rest of the model. Once the representative area is approved, carry the same method across related surfaces using the original fit references. For multipart prints, recheck the assembled fit before exporting.

## Runbook: run the tool (any agent, including a local model)

The tool `G:\Blender\blender-mcp\Reusable\resurface\rs_build.py` (with `rs_core.py` beside it) does the rebuild above without writing new scripts. It runs headless with one file load. It selects the patch, maps it to a disk, lays an evenly spaced mesh at `--spacing`, fairs it with the surrounding rings held so the slope stays continuous at the seam, then prints the gates. It works for any patch that is one disk with a single boundary loop: the dome of a closed part (nose, eye) or an area inside a larger surface. Tested on: the V5 nose dome (closed part). An open surface patch is not tested yet; check its preview with extra care.

Run it from the blend's folder. The short Blender path avoids quoting. Keep the `| findstr` part.

```
C:\PROGRA~1\BLENDE~1\BLENDE~1.1\blender.exe -b <blend> --python G:\Blender\blender-mcp\Reusable\resurface\rs_build.py -- --object <name> --patch <spec> --spacing <mm> --fidelity 0.3 --mates <A,B> --expect-faces <faces now> [--grow 1] [--tol 0.3] [--renders <folder>] [--dry] 2>&1 | findstr "PATCH BUILD SHAPE SURF TOPO FIT GATES DRY WROTE PASS FAIL Traceback Error"
```

| Argument | Meaning |
|---|---|
| `--patch group:RS_patch` | The user saves an Edit Mode selection of the defect as vertex group `RS_patch`. Most reliable. |
| `--patch coarse:<mm>` | Everything outside the largest region of fine triangles (fine = longest edge below `<mm>`). Use when a coarse area sits inside finer mesh. Nose: `coarse:0.8` (1.3 mm dome, 0.44 mm band). |
| `--spacing` | Triangle size in mm. Match the finest neighbouring mesh and the smallest feature to keep (nose 0.45). |
| `--fidelity` | How hard the fit holds the old surface. 0.05 is smoother but shrinks; 1.0 is tighter. 0.3 is the default (nose: max change 0.05 mm, volume -0.14%). |
| `--grow` | Rings added around the patch so the seam lands in clean mesh. Default 1. |
| `--mates` | Neighbouring parts for the fit gate. Without them, fit is UNVERIFIED. |
| `--expect-faces` | Current face count of the object. The tool refuses to run on an object that was already resurfaced. |
| `--dry` | Builds in memory, prints the gates, writes flat-shaded before/after renders (`normal`, `left40`, `right40`, `graze75`) to `--renders`, and saves nothing. This is the preview. |

Without `--dry`, the tool saves only if no gate FAILs: it moves `<blend>` to `<blend>1`, then saves over `<blend>`. The object keeps its name, transform and collections; its mesh is replaced. The `.blend1` file is the backup of the previous state. Close the blend in Blender before a real run. The output is deterministic, so the dry run and the real run print the same numbers.

Output lines:
- `PATCH`: faces, vertices and boundary size. Check that the patch covers the defect and none of the protected features (pockets, rims, glue planes).
- `SHAPE`: distance from the original surface (p95, max, mean signed; negative mean = shrink), bounding box change, volume change.
- `SURF`: angle between neighbouring faces and bump (residual from a local smooth fit), patch against the reference band (6 rings outside the patch on the original). `seam` = edges crossing the patch boundary.
- `TOPO`: non-manifold edges (against the original), degenerate faces, smallest angle, winding errors, self-intersections.
- `FIT`: for each mate, overlapping triangle pairs and smallest gap before -> after, and whether the mate moved.
- `GATES`: PASS / FAIL / UNVERIFIED for shape (max change and bbox change within `--tol`), surface (patch p95 within 1.25x the band, seam within 1.5x), topology (nothing new, smallest angle above 5 degrees) and fit (no new overlaps, gap change under 0.02 mm, mates not moved).

Steps:
1. Get the object, the defect area (screenshot or `RS_patch` group), the protected features and the mating parts from the user. Ask about anything unclear.
2. Run with `--dry --renders Projects\<Name>\Renders\<date>_<topic>`. Report the output lines and the render folder, then stop. The user approves the look.
3. Run the same command without `--dry` and `--renders`. Expect the same `GATES` line, then `WROTE <blend> (previous -> <blend>1) faces <before>-><after>` and `PASS`.

When something fails:
- `FAIL patch: boundary not simple` or `has N loops`: the patch touches a hole or wraps around the part. Use an `RS_patch` group with one clean boundary, or change the `coarse` value.
- `FAIL faces X != expected Y`: already resurfaced, or the wrong file. Stop and report.
- Surface FAIL: lower `--spacing` or raise `--grow`. Shape FAIL: raise `--fidelity`. Topology FAIL: change `--spacing` by about 10%. Fit FAIL: the patch reaches a mating face; stop and ask the user to shrink the patch.
- Textured areas (fur, stitching): the tool smooths them flat, so keep them out of the patch. A patch with a socket or hole inside it is not supported yet; leave it out or ask.

## Copy and paste prompt

> Use the **Rebuild Jagged Surfaces** workflow in `Projects/Workflows/Rebuild Jagged Surfaces/Project.md`. Work on **[mesh name]** in the current Blender file. The attached screenshot marks **[the jagged area]**. Preserve **[silhouette or intentional details]** and the current fit with **[mating parts]**.
>
> Make one duplicate and rebuild a representative surface patch from the good geometry around the defect. Replace the damaged triangles with an evenly spaced mesh fitted to that shape and fade it into the existing surface. Preserve the attachment surfaces and the visible surface height at their edges. For an eye, keep the eye pose and how much of it is exposed. Show one before-and-after from the same angle with the parts fitted. Report the shape, fit, mesh, and surface-quality checks (PASS / FAIL / UNVERIFIED), then stop before saving or expanding the repair.

## Worked example

The [V5 EyeL scripts](../../SnoopyCandle/Scripts/eyeL_smooth_work/) illustrate the method. `field.py` samples the face in an eye-aligned frame, masks the fittings, and fits a constrained height field. `rebuild_s.py` uses the fitted field to replace the jagged triangles and feather the patch into the original cheek. `fitw.py` illustrates how to include object transforms when checking assembled fit. These scripts use the ChubbyBeagle scene, named parts, and temporary intermediate files. Use them as a reference for adapting the workflow to a new mesh.

The V5 nose (2026-11-29) was resurfaced with the runbook tool: `--object _TMP_V5_PlushNose_BackSmooth --patch coarse:0.8 --spacing 0.45 --fidelity 0.3 --mates _TMP_Head_V5_EarLSealed,V5_GlueKey12,V5_GlueKey13`. The faceted dome (2,341 faces, 1.3 mm) became about 13k faces at 0.5 mm; the rebuilt band, flat back and key pockets were kept. All gates passed: maximum change 0.05 mm, head and key fit unchanged, angle p95 3.7 degrees against 6.0 in the band. Renders: `SnoopyCandle/Renders/2026-11-29_nose-resurface/`.
