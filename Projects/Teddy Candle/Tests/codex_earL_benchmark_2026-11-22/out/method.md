# Reusing the Teddy Ear.L method

This workflow preserves the original skin by cutting along mesh edges and placing all modeled joint surfaces behind the cut. It works best when the source has a densely triangulated exterior, the seam is a single closed loop, and the seam has a simple projection along a plausible insertion axis.

## Reproduction

Run scripts from this benchmark's `scratch` directory and retain the provided directory layout. Use Blender 5.1.2 with `-b --factory-startup --python-exit-code 1 -P <script>` for scripts marked Blender. Use the existing system Python with NumPy, SciPy and Matplotlib for the other scripts. Each script resolves project or benchmark paths from its own location. Some scripts overwrite benchmark-derived files when rerun. Use a disposable copy of the run directory in the same parent to preserve the recorded run.

| Steps | Runtime | Result |
| --- | --- | --- |
| `source.py`, then `seed.py` | Blender | Import the archived STL and GLB, record the baseline, and find original-surface Tripo samples. |
| `trace.py`, then `geodesic.py` | Python | Trace the axial sections, choose crease targets, then cut the source face graph along a weighted path. |
| `preview.py` | Blender | Render the crease views before creating the joint. |
| `joint.py`, `validate.py`, `collision_detail.py` | Blender | Create the initial joint, inspect the actual mesh and classify near-seat and mid-travel intersections. |
| `inherited.py` | Python | Identify the six detached two-face source fragments. The historical JSON key says “tetrahedra,” but each output component has two faces and four vertices. |
| `joint_trial2.py`, `validate_trial2.py` | Blender | Build and validate the recessed-collar variant with the detached fragments excluded. |
| `compare.py` | Blender | Measure reference-to-source and source-ear-to-reference surface distances. |
| `section.py`, `section_trial2.py`, `export_diagnostic.py` | Python | Draw exact triangle-plane sections and write and verify diagnostic STL files. |

`split_attempts_1_2.py` and `split.py` preserve the rejected clipping approaches for diagnosis. Their implicit cutoff intersected the head as well as the ear because the overall head folds back through the axial height band. The geodesic method confines the cut to a single skin loop, converting a difficult volumetric separation into an edge-path and face-connectivity problem.

## Applying it to another organic model

1. Choose the original mesh as the exterior authority. Check the registration and reject filled reference surfaces before using part labels to seed the cut.
2. Fit a local frame to junction samples, inspect radial sections, and locate a consistent crease branch. A broad smooth junction or a split crease may need annotated surface anchors or several overlapping section frames.
3. Trace paths between nearby crease anchors on the original skin. Use only well-supported edges and guard against retracing. Confirm that the resulting loop disconnects the intended region and compare the exterior face sets to the baseline.
4. Preserve the cut rim while designing the interior. A simple projected loop permits a constrained triangulation, but a clean projection alone does not guarantee that the cap stays inside the skin. Where ribbing causes the skin to fold through the cap, fit the collar against signed section intervals before adding the central key.
5. Inspect cap and skin intersections independently of edge incidence. Sweep the insertion direction through the engagement range and refine sampling close to the seat. Inspect structural thickness by distance from the cut and distinguish the narrow edge from the bulk wall. A successful sweep and topology check support a fit coupon, which can confirm tolerances for the printer and material.

The benchmark found five small reversals in the seam's polar angle, although the whole projected rim is simple. Those reversals and the source's extra rib surfaces complicate a collar derived solely by shrinking the rim. A constrained collar fit to signed surface limits is the remaining engineering task.

