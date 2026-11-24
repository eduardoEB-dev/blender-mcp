# Phase 2 checkpoints

1. Read the baseline saved arrays and prototype. Reproduced seven nonshared BVH pairs and classified all seven as proper crossings in projected triangle intersections. The exhaustive collar test found 17 crossings when allowing shared vertices.
2. Split hidden cap chords and solved against source skin and seat envelopes with the crease rim and joint profiles fixed. Saved the result in `scratch/refined.npz`. Skin crossings cleared. Near-seat cap contacts remained.
3. Relieved 16 receiver collar midpoints by 0.006 mm based on the residual contact pairs. Saved `scratch/refined_relief.npz`. Continuous translation passed at the stated tolerance.
4. Saved and reopened `out/EarL_refined_prototype.blend`. Verified exported float32 vertices, faces and alignment. The saved mesh passed continuous translation and local intersection checks. Saved the reports, renders, section and diagnostic STLs.

Run `refine.py`, `solve.py` and `continuous.py` for projected-surface and motion diagnostics. The intermediate `continuous_after.json` drives `relief.py`. `deliver.py` expects the benchmark diagnostic blend as Blender's starting file. `check_saved.py` opens the new file and saves its actual coordinates for continuous, static and print-orientation checks. All generated data belongs to this phase directory.

