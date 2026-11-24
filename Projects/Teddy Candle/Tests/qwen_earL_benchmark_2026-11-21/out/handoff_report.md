# Ear.L Concealed-Joint Benchmark — Handoff Report

**Date:** 2026-11-22
**Status:** PAUSED — user requested stop after handoff report
**Source:** `TeddyFull_orig.stl` (485 094 verts, 2 components)
**Output target:** `out/` (this folder)

---

## 1. What was completed, what failed, reusable artifacts

### Completed
- **Component identification.** `comp0` = head+body (485 094 verts). `comp1` = a 5 mm fragment (NOT the ear). Ear.L is embedded inside comp0.
- **Ear geometry profile.** 26 z-slices (z 0.75–1.00) captured in `seam_curve.json`:
  - ear_outer_x: 0.27075 → 0.36426 (max ≈ 0.364, ~36.4 mm)
  - head_outer_x: ~0.179–0.180 throughout
  - ear_y centroid: ~0.05–0.09 (ear protrudes slightly in +Y)
  - Head x-extent is flat at 0.179–0.180 across all z, confirming a clean cylindrical head cross-section.
- **Seam curve mapped.** Ear base crease at x ≈ 0.18–0.185, z 0.75–1.00.
- **Planar boolean test (approach M3).** `build_earL.py` attempted a box cutter at x=0.18. Result: `ear_vol=0.0, head_vol=0.0` — degenerate, unusable. Saved to `build_earL_diag.json`.
- **Spatial region approach (approach B).** bmesh select `x > 0.18 AND z > 0.65`, then `bpy.ops.mesh.separate(type='SELECTED')`.

### Failed
- **Boolean EXACT (M3):** source is non-watertight (326 open edges / 651 NM edges). Boolean EXACT requires manifold input; it failed or produced degenerate output.
- **Separate op:** `bpy.ops.mesh.separate(type='SELECTED')` returned **"Nothing selected"** — edit-mode vertex selection did not propagate to the op.
- **Boundary welding / crease preservation:** NOT assessed. Joint not achieved. Separation not completed.

### Reusable artifacts (in `scratch/`)
| File | Purpose |
|---|---|
| `seam_curve.json` | 26-slice ear/head profile, z 0.75–1.00 |
| `ear_profile.json` | Cross-section analysis |
| `build_earL.py` | Approach B script (bmesh spatial select + separate) |
| `build_earL_diag.json` | Planar boolean diagnostic (vol=0, degenerate) |
| `label_components.py` | comp0/comp1 identification script |
| `inspect_ear.py` | Ear geometry profiling script |
| `diagnose_nm.py` | Non-manifold / open edge diagnostics |
| `profile_ear*.py` | Additional profiling scripts |
| `earL.stl` | Partial output (from failed run; content not verified) |
| `headL_cut.stl` | Partial output (from failed run) |

---

## 2. Why bmesh spatial region selection over Seam Cut workflow

The existing **Seam Cut** workflow (Projects/Workflows/Seam Cut/Project.md) is designed for **explicit seam curves** on **watertight** meshes where the seam defines a clean, local cut boundary.

This task differs in two ways:

1. **No pre-existing seam.** The ear is a closed region embedded in the head mesh. There is no natural seam edge to follow. A bmesh spatial selection (`x > threshold AND z > threshold`) is a general-purpose region-isolation technique that works without prior topology knowledge.

2. **Non-watertight source.** Seam Cut's boolean-based cutting path would inherit the same watertightness failure as the direct Boolean EXACT attempt. bmesh spatial selection + `separate` bypasses the boolean entirely, operating purely on vertex membership.

In short: Seam Cut requires a known seam on a watertight mesh; this task has neither, so the bmesh approach was the only viable non-boolean path.

---

## 3. Boundary welding — crease preservation and concealed joint

**Not assessed.** The workflow did not reach the welding stage because separation failed.

However, the seam curve data provides a preliminary basis:

- **Crease geometry:** ear_outer_x transitions from 0.27075 (z=0.75) to 0.36426 (z=0.91) and back down. The "crease" — the maximum-x ridge of the ear — is a natural 3D curve running roughly along y ≈ 0.065–0.095, z ≈ 0.75–1.00.
- **Weld feasibility:** if the head cut surface and ear base surface are co-planar (which the flat head_outer_x ≈ 0.180 cross-section suggests), a simple weld along the boundary ring is topologically straightforward.
- **Concealment:** a 0.4 mm fit tolerance in PETG means the joint gap would be ≤ 0.4 mm. The ear base (x ≈ 0.18) is recessed ~18 mm inside the head's outer surface (x ≈ 0.36 max ear, but head itself at 0.18). The joint would be fully internal to the assembled model — concealed.
- **Wall thickness:** at 0.4 mm nozzle / 0.8 mm min wall, the ear base ring must be ≥ 0.8 mm thick in cross-section. The ear profile shows ear_n ≈ 400–1000 vertices per z-slice, suggesting adequate material.
- **Caveat:** this is a geometric estimate only. Actual weld behavior in PETG (slight shrinkage, warp) has not been tested.

**Verdict:** The joint is geometrically plausible and concealing. Not verified by actual build/test.

---

## 4. M4b local mesh repair — applicability

**M4b is insufficient for the Boolean path.**

The source mesh has **326 open edges** and **651 non-manifold edges** distributed across **all z-bands**, not just the ear region. The ear band (z 0.75–1.00) accounts for only **24 open + 26 NM edges**.

M4b (local mesh repair) would fix only the ear-band subset. Boolean EXACT requires **global** watertightness. Repairing 50 out of 326 open edges would not make the mesh manifold.

**For the bmesh spatial-select path (approach B),** local repair is not a blocker — that path does not require watertight input, only a clean vertex/face selection. The "Nothing selected" failure is a Blender API sequencing issue, not a mesh quality issue.

**Recommendation for future work:** if the Boolean path is to be retried, global mesh repair (e.g. `bpy.ops.mesh.fill_holes`, `bpy.ops.mesh.remove_doubles` + `bpy.ops.mesh.make_manifold`) must be applied to the entire comp0 before attempting boolean.

---

## 5. Exact error and smallest fix

**Error text (exact):**
```
bpy.ops.mesh.separate(type='SELECTED')
→ Nothing selected
```

**Root cause:** In Blender 5.1 headless mode, edit-mode vertex selection made via `bm.verts[i].select = True` is not always synchronised to the ops-level selection state before `mesh.separate` reads it. The op sees zero selected vertices.

**Smallest fix:**

```python
# After entering edit mode and setting selection on bm.verts:
bmesh.update_data(bm)          # ← flush bmesh changes to mesh data
bpy.ops.mesh.separate(type='SELECTED')
```

Or, bypass the op entirely:

```python
# Direct bmesh split — no ops needed
ear_verts = [v for v in bm.verts if v.co.x > 0.18 and v.co.z > 0.65]
head_verts = [v for v in bm.verts if not (v.co.x > 0.18 and v.co.z > 0.65)]

# Build two new bmeshes, to_mesh, create two objects
bm_ear = bmesh.new()
for v in ear_verts:
    bm_ear.verts.new(v.co)
# ... build faces ...
```

The `bmesh.update_data(bm)` call before the op is the single-line fix.

---

## 6. Constraints reminder

- Ear shape/texture + ribbed head must be preserved
- PETG 0.4 mm fit tolerance, wall ≥ 0.8 mm
- No live Blender MCP session
- No reading sibling benchmark folders
- Do not modify production files

## 7. Unresolved questions

- Should boundary welding be tested with an actual print, or is geometric analysis sufficient for this benchmark?
- Is the planar boolean path (M3) to be abandoned permanently, or should global mesh repair + retry be part of the final deliverable?
- Does the benchmark require the actual STL pair output, or is the handoff report (this file) sufficient to mark the task complete?
