# Source defects (Q7) — Spitfire v1

Date: 2026-12-14. Method: Q1–Q6 baseline outputs (GLB/blend read-only). Frame: mm, Z up, ground z=0, x=0, front=−Y, +X=car left.
Counts: **5 defects confirmed from source data; 2 categories checked and NOT present** (non-manifold, self-intersection).

| # | Defect | Location (mm) | Evidence | Severity |
|---|---|---|---|---|
| D1 | Extra door handle — a second handle protrusion on the door panel. Q4 visual: both L and R sides show TWO protrusions (a normal door handle + an extra). Q5 hotspot cluster x10–30, y−10..0, z40–50 (car-LEFT door) = asymmetric mirror-X signature → defect concentrated on LEFT; RIGHT extra = visual, asymmetry small. | L door y≈−28..−5, z≈45 (protrusion); R door visual | `Renders/2026-12-14_qwen-baseline/` side shots (L2/L4, R2/R4); `Data/profiles.json` hotspots `[15,-5,45]` n=275, `[25,-5,45]` n=232 | **high** — functional/visual, both sides |
| D2 | Front tyres sit 0.9 mm ABOVE ground (lowest tyre z ≈ 0.9 mm, not 0). Model floats at front; rear sits at ground. | front axle y≈−69..−61, z≈0.9 | Q1: FL lowest z vs ground_z=0.0 (Q2) | **med** — 0.9 mm gap; must close for print/stand |
| D3 | Front/rear tyre Ø mismatch: FL/FR 43.732 mm vs RR 41.839 mm → front tyres 1.893 mm larger diameter. | front y≈−68.97 (Ø43.732), rear y≈60.95 (Ø41.839) | Q1 `baseline_measurements.json` tyre diameters | **med** — inconsistent; affects stand/visual |
| D4 | Tyres FUSED into wheel arches: arch lip radius < tyre radius → tyre overlaps arch (not a clean gap). Front arch r≈18.8–19.0 vs tyre r≈21.866 → overlap −2.8/−3.0 mm; rear arch r≈21.1–21.3 vs tyre r≈20.92 → gap +0.16/+0.39 mm (near-tangent). Front = solid fusion, rear = near-touch. | front arch y≈−69..−61; rear arch y≈61..69 | Q1 arch radius vs tyre radius (gap values) | **high** — non-manifold join, print/assembly blocker at front |
| D5 | Open edges / loose parts / islands: 1 ISLAND in source (1 disconnected component). 0 non-manifold, 0 loose verts, 0 degenerate, 0 flipped, 0 dup verts. The single island = a separate disconnected part (likely a small detached element). | whole mesh (1 island) | Q2 `G1_source_qa.json` (`islands:1`) | **low** — 1 island only; otherwise clean manifold |
| D6 | Self-intersection: **NOT present** in sampled regions. Windshield region [0,−14,66] r30 → 0; Door-L [46,−28,45] r10 → 0. | windshield, door L | Q3 `G5a_selfx_*.json` | **n/a (checked clean)** |
| D7 | Non-manifold edges / flipped normals: **NOT present**. 0 non-manifold, 0 flipped, 0 degenerate, 0 dup verts. | whole mesh | Q2 `G1_source_qa.json` | **n/a (checked clean)** |

**Windshield:** no malformation found — Q3 sampled clean, Q4 visual frame present (note: folded-roof spike z77.581 at y−46..−41 is the folded roof standing over the cabin, NOT a windshield defect).

**Defect summary:**
- Confirmed defects: D1 (extra handle, bilateral), D2 (front float +0.9 mm), D3 (Ø mismatch 1.893 mm), D4 (tyre-arch fusion front), D5 (1 island).
- Clean (checked): non-manifold, self-intersection, flipped normals, degenerate, dup verts.
- Not present in source (COMPONENTS.md `present:false`): bumper_guards, front_indicator, side_marker.
