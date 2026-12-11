# TryCatch Designs: Smooth Surface Workflow

**For Claude:** the user gives you this file (or its folder), a `.blend` and an object name. Make that mesh glass-smooth (AI-generated / scanned bumps, fur noise, ripples gone), keep its glue-key pockets exact, show a preview beside it, and swap it in when the user says so. Do every step below without being asked. Stop and ask only where a step says **ASK**.

The user dictates prompts, so expect garbled words. Use what they most likely meant, and say how you read it.

Target look: the ears in `Projects\SnoopyCandle\Blender\SnoopyCandle_V4.blend` (`EarL_s`): no visible texture at all under flat shading.

## What the user gives

| Input | Meaning |
|---|---|
| `.blend` + object name | Smooth that mesh object |
| "smoother" / "less" (optional) | `--strength` up or down. Default **30**. 8 = light (fine ripples gone, broad waves stay), 30 = V4-smooth |
| "delete the other ..." (at apply) | Old versions to remove: pass with `--delete`. Only the ones named; **ASK** if unclear |

## Tools

Everything is in `G:\Blender\blender-mcp\Projects\Workflows\Smooth Surface\`. Run with `python -I`.

| File | Use |
|---|---|
| `step.py` | **Qwen: step runner, the only command you type.** `python -I step.py init "<file.blend>" --design <Name> --object <mesh>`, then follow each card (analyze → ASK neighbour/details → smooth → look → fit-cut offer → ASK apply → apply → log). State `<project>\StepRuns\Smooth_<object>_vN`, renders copied to its `Images\`. Config `steps.json`, hooks `flow_hooks.py`, engine `..\_runner\engine.py` |
| `smooth_surface.py` | The CLI. Picks live (socket) or headless by itself. |
| `bl_smooth.py` | Runs inside Blender. Never call it directly. |
| `bl_render.py` | Headless 6-view flat-shaded renders of the result (flat shading shows every bump). |

```
python -I smooth_surface.py analyze "<file.blend>" --object NAME [--fit NEIGHBOUR] [--keys auto|none|"K1,K2"]
python -I smooth_surface.py smooth  "<file.blend>" --object NAME [--strength 30] [--voxel MM] [--keys ...] [--fit NEIGHBOUR [--fit-cut]]
python -I smooth_surface.py apply   "<file.blend>" --object NAME [--delete "Old1,Old2"]
```

- `--keys auto` (default) = every object named `GlueKey_<object>*`. Each key gets an exact box pocket cut back in after smoothing (key size + `--clear 0.3` across, + `--depth-clear 0.2` along its long axis). `none` = no pockets.
- `--fit NEIGHBOUR` = the part it glues to (head, body). Reports how far the smoothed part pushes into it. `--fit-cut` also cuts the neighbour out of the part, so the glue face is an exact copy of the neighbour's surface again.
- Renders land in `%TEMP%\smooth_surface\<object>\after_*.png`.

## Steps

1. **Run `analyze`** on the object (add `--fit` if it glues to something). Read-only.
   - No such object: the tool lists the biggest meshes. Find the closest name, say how you read it, or **ASK**.
   - `unsaved: True` while LIVE: the user has unsaved work. Fine for the preview; at apply it gets saved too, say so.
   - `bad_edges` > 0: the remesh closes holes, so the shape there will change. Say so.
   - Keys found: name them in the report. None found but the part has square pockets: **ASK** which keys go with it.
   - Glues to a neighbour and no `--fit` given: **ASK** which object.
2. **Run `smooth`.** Makes `<object>_Smooth` beside the original (shifted −X by its width + 10 mm). The original is untouched.
3. **Look at the renders** (all 6, flat shading). Bumps left → rerun with higher `--strength`. Pockets ragged → check the keys match the pockets. For the before/after evidence, run `blender-asset-qa/scripts/surface_review.py --objects <object> --compare <object>_Smooth` (flat + grazing + zebra, matched cameras). Crisp details the user wants kept (piping, bands, seams, hard edges) must survive. **ASK** about them before smoothing a whole part.
4. **Report** (short): tris before/after, shape shift (`dev_p95`, `dev_max` mm), volume, pockets cut, fit overlap, and the surface-quality gate (G5d in `Workflows\Concealed Assembly Joints\Project.md`) as PASS / FAIL / UNVERIFIED. Tell the user the preview name and where it sits. **ASK** if it's good.
5. **Fit:** if `fit.inside` > 0, the part will clash when glued. Offer `--fit-cut` (rerun smooth with it). Only after the user agrees.
6. **Run `apply`** when the user OKs it. Saves the pre-smooth mesh to `<blend folder>\PreSmooth\<object>_presmooth.stl` (world coords), swaps the mesh into the original object (keeps name, place, collection), removes the preview and anything in `--delete`, saves the `.blend`.
7. **Log it.** Add a row to the Run log below, and a line to the project's `Project.md`.

## Rules (what the tools apply, and why)

| Condition | What happens | Why |
|---|---|---|
| File open in Blender, socket reachable | Runs live, saves only at apply | User reads "done" as done in their open file |
| File open, socket down (or another Blender holds 9876) | Stops: click N panel > BlenderMCP > Connect, close the other Blender | Never edit an open file behind Blender's back |
| File not open | Headless, saves after each step | Nothing else will save it |
| Smoothing method | Voxel remesh (size = longest side / 150, ~0.25 mm on a 37 mm ear), then implicit Laplacian: solve (I + strength·L)X = X0 by conjugate gradient, then push out along normals to the original volume | Taubin (explicit) at strength enough to kill broad waves went unstable: spiky, jagged mesh. Implicit is stable at any strength. Light Taubin left the waves |
| Pockets | Smoothed over, then recut as exact boxes from the keys (Exact boolean) | Locking the pocket area while smoothing left a box-shaped imprint + ragged walls |
| Volume target | original + half of each pocket box | Smoothing fills the pockets; recut removes them again |
| Glue face moves | Smoothing + inflate moves the side that touches the neighbour too (ear moved up to 1.9 mm into head) | Always check fit; `--fit-cut` restores an exact glue face |
| Target in Edit Mode | Leaves Edit Mode first; apply asserts the mesh swap took | Assigning mesh data in Edit Mode is silently ignored |
| Socket code | `ValueError` only, never `sys.exit` | Addon only catches Exception: SystemExit quits Blender |
| Preview already exists | Replaced | Rerun with a new strength just overwrites it |
| Key box axes | From the 3 edges at one corner of the 8-vert key | PCA on a near-cube picks random axes: pockets came out ~7 mm for 5.7 mm keys |
| `--fit-cut` solver | Manifold, then drop loose bits, then unpinch (split verts per fan) | Exact left the ear 1.7 mm inside the head with no error. Manifold left 11 pinch edges at the thin seam. Weld makes pinches worse |
| Fit "inside" count | Ray parity (2 of 3 rays) | Nearest-normal sign flagged 328 verts "inside" at seams; real count was 4 (0.4 mm) |
| Source already trimmed | Check the source still reaches its seams before smoothing | TMP_EarL_Remesh had lost the top 5 mm where ear meets face; smoothing can't bring it back. Use the original cut part |

## Run log

| Date | Source | Object | Tris | Strength | Shift p95 / max | Notes |
|---|---|---|---|---|---|---|
| 2026-11-08 | SnoopyDrDoom\Blender\DoomSnoopy.blend | TMP_EarL_Remesh → Clean_Ear_L | 295,720 → 99,638 | 30 | — / 1.87 | By hand before this tool (`SnoopyDrDoom\Scripts\knight_orig_ear_l_smooth\smooth3.py`). User: "looks amazing". 2 key pockets recut. Fit vs Original_DogKnight: 5667 verts inside, deepest 1.89 mm, fit cut not yet done |
| 2026-11-08 | DoomSnoopy (old Clean_Ear_L from .blend1 + live head, in scratch) | Clean_Ear_L → preview Clean_Ear_L_Full | 9,850 → 76,186 | 30 | 0.39 / 0.84 | `--fit Original_DogKnight --fit-cut`. Reaches face again (z max 134.9 vs 136.4 cut). Real overlap 4 verts ≤0.4 mm. 0 bad after unpinch |
| 2026-11-08 | scratch copy of DoomSnoopy.blend | TMP_EarR | 17,262 → 90,000 | 30 | 0.39 / 0.88 | Tool test, headless, `--fit TMP_BodyNoEarR --fit-cut`. Glue face copies body facets (hidden when assembled). Apply tested OK |
| 2026-11-15 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | EyeR_dome, EyeR_black | 22,672 → 141,368 / 34,148 → 227,636 | 30 / 8 (voxel 0.06) | 0.21/0.41 ; 0.05/0.10 | Scaled objects (PlushDog ×231.7): analyze volume shows 0.0, smooth OK (world space). Dome: smoothing rounded flat back + straight rim into pebble → dropped, regenerated from fit on 0.1 grid instead. Black: pupil/lid fine but 0.35 mm ring broke (gap + hair spikes, 69 specks) → ring rebuilt analytic (quarter-round r0.6) + Manifold union. Thin features (<3 voxels) don't survive; flat glue faces get rounded. Previews moved +30 Z (−X offset landed on EyeR) |
| 2026-11-15 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | _SC_Piece (hat brim) | 24,962 → 277,992 | 30 (voxel 0.4) | 0.91 / 1.59 | Brim pulled out −167 Y → seated temporarily for real fit (2829 verts, 1.21 mm into hat). Auto voxel 0.92 too coarse for thin tip. No --fit-cut: user wanted hat cut instead (hat − seated brim, Manifold, 53.6 mm³) |
| 2026-11-15 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | PlushEarR, PlushEarL | 12,834 → 160,046 / 12,460 → 152,932 | 30 (voxel 0.4) | 0.77/1.70 ; 0.74/1.65 | Plug/glue face/top guide kept EXACT: `SnoopyCandle/Scripts/ear_smooth_compose.py` = (smooth − head − keep hull) ∪ (orig ∩ keep hull+0.1), keep hull = verts <0.3 mm from head ∪ guide prism. R needed head jitter 0.003 mm to avoid 1 pinch edge (hole-fill repair made it worse: don't). Applied |
| 2026-11-15 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | _SC_Rest (hat) | 165,948 -> ~1.27M | weighted, T180 normalized (~30) / features 0.03 | 0.56 / 2.0 | Full smooth erased user features (top piping, front band) -> user stopped. Custom: voxel 0.4 remesh, weighted implicit (`SnoopyCandle/Scripts/hat_smooth_features.py`), exact recut recess/brim/cuff/head, ORIGINAL spliced back in feature zones (`hat_feature_splice.py`). Rule: ask about crisp details (piping, seams, bands) before smoothing a whole part. Applied |
| 2026-11-15 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | HatCuff | 61,960 -> 701,006 | 30 (voxel 0.4) | 0.60 / 1.33 | Blender MANIFOLD --fit-cut vs dense hat left 1-4 pinch edges even after unpinch + jitter. Fix: smooth w/o fit-cut, cut with manifold3d (numpy) vs seated hat -> 0 bad, overlap 0. Applied |
| 2026-11-15 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | PlushFootL, PlushFootR | 48,178 → 411,812 / 54,648 → 360,636 | 30 (voxel 0.4) | 0.74/1.53 ; 0.55/1.57 | Feet pulled −80 Z (no --fit; tops redone next). Remesh left 5/3 flakes ≤1.5 mm² + sole sagged 0.3 mm below bed → `SnoopyCandle/Scripts/foot_smooth_fix.py` drops flakes, clamps verts below orig zmin to it (flat sole 2,938 → 3,236 mm²). Default −X offset landed R preview on L foot → previews moved −130 Y. Not applied yet |
| 2026-11-15 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | _FeetSrc → PlushFeet_Smooth | 47,232 → 1,218,680 (cut: 368k v) | 30 (voxel 0.4) | 0.72 / 1.53 | Separate-foot smoothing didn't fix bumps where feet touched (ref cut ran through them) → smoothed joined source instead. Flat glue plane kept exact: smooth source extended past the plane (z<60), band blended back to raw below it, then cut (`SnoopyCandle/Scripts/feet_smooth_compose.py`). Pattern for any flat-cut part next to an unsmoothed neighbour |
| 2026-11-15 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | PlushArmR, PlushArmL | 22,498 → 258,956 / 23,708 → 276,108 | 30 (voxel 0.4) | 0.48/1.46 ; 0.51/1.34 | Glue face kept exact w/o --fit-cut: verts within 4 mm of body blended (smoothstep) to nearest raw-arm point (`SnoopyCandle/Scripts/arm_smooth_compose.py`). Remesh flakes (12 faces) dropped. Previews −150 Y |
| 2026-11-16 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | _SC_Piece (brim, after crease cuts) | 36,792 → 264,796 | 30 (voxel 0.4) | 0.90 / 1.67 | Brim pulled −167 Y. Step-1 top crease line gone (user liked). Outline shrinks ~1 mm all round, tips −2.4 L / −1.6 R mm; top +0.3, bottom −0.35 (inflate) — user OK. Step-2 wall NOT re-cut. Applied, saved (bad hat _SC_Rest saved too, user: hat next) |
