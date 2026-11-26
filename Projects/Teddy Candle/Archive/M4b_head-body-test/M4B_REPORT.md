# M4b: Teddy head/body test (2026-11-21)

Engine: staged M3 `plane_cut.py` 0.2-m3b (SHA e32ea49d…, unchanged), harness `run_cut.py` (8b443b78…). Scratch: this folder. Renders: `G:\Blender\blender-mcp\Projects\Teddy Candle\Renders\2026-11-21_head-body-test\`.
Originals untouched (SHA-256 checked before and after): TeddyFull.stl 3ed3b721…, GLB 04a67613…, 3MF 8acdc776….

## Repair (scratch copy -> repaired/teddy_R.stl, teddy_repair.py)
- Removed 324 reverse-wound duplicate tri pairs (= 162 zero-volume 2-tri flaps, 648 tris, area 6.8e-5).
- Removed 1 dangling tri (2 open edges + 1 valence-3 edge) at the +x leg (0.385,-0.17,0.099).
- 0 vertices moved, 0 faces added; repaired tris = exact subset of original (649 fewer).
- Result: 0 open, 0 non-manifold, 0 winding errors; volume +1.05e-7 (4.7e-7 rel); self-intersection pairs 52 -> 6 (all on back body z 0.38-0.43, 0.17 from the neck plane, left as is).
- Still 2 shells: main + part_9 floating blob (2,352 tris) near leg +x. Untouched; goes with body part.

## Head/body cut (unchanged M4 plane: point 0.0011,0.0354,0.5956, normal 0.002,-0.046,0.999; nudge 0, offset 0)
- 1 outline, 0 crossings, no warnings. Cut 10.1 s, peak 2.9 GB.
- Head 360,024 tris, 1 shell, vol 0.08531. Body 640,034 tris, 2 shells (incl. part_9), vol 0.13963.
- Both watertight, winding OK, cap normals 100% outward, 0 wrong-side faces.
- Caps identical (12,868 tris each, area 0.0807 ≈ 32 mm equiv. dia. at 100 mm print). Min angle 0.74° (1 tri < 1°), p5 26.6°. Max cap off-plane 2.8e-5 (snap, 15 verts).
- Volume error -2.5e-12. Original verts missing 0; new verts 6,955 all on plane.
- Independent check (preserve.py): all 345,518 tris above and 625,562 below the plane present verbatim; only 1,132 band tris split.
- Split faces at cut: 18 micro tris, min angle 0.20-0.23° (8/12 < 1°). Cosmetic, not printable defects.
- Seam vs Tripo: Tripo head/body loop rms 0.0035 / max 0.0079 from plane (≤0.8 mm at 100 mm). Cut sits in the natural crease under the head lip; outline irregular (rib grooves, jag p95 0.0037) — follows existing surface, nothing invented.

## Per-connection recommendation
| Connection | Tripo loop flatness (rms rel / max) | Method | Why |
|---|---|---|---|
| head/body | 1.6% / 0.0079 | M3 planar (done) | single loop, crease, flat glue face |
| tail | 1.5% / 0.0041 | M3 planar | round, flattest, clean |
| ears | 4% / 0.012 | M3 planar (or keep on head) | single outline OK; shift ≤1.2 mm. Seam Cut only if exact Tripo line wanted |
| arms | 6.5% / 0.049, body loop folds (2-13 crossings) | Seam Cut | plane would bite 4-5 mm into arm/body ribs |
| legs | 13% / 0.057, arm-leg triple junction | Seam Cut | same; seeds = Tripo loop; arm-leg contact must be in ring |
| eyes, nose | 4-5%, tiny | keep in head | caps would be ~0.4 mm lenses |
Direct Tripo cap reconstruction: not recommended (open patches inherit flaps/NM edges, 19 holes, sawtooth boundaries jag 1.1-1.5, non-planar loops -> curved caps hard to make identical/non-intersecting). Keep Tripo loops as reference/picks only.
