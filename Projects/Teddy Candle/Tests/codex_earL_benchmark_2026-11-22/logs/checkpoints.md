# Teddy Candle Ear.L checkpoints

| Stage | Checkpoint | Evidence |
| --- | --- | --- |
| A | Blender 5.1.2 read both correct inputs. Verified 100 mm scale and direct GLB alignment. Baseline had 326 open and 325 overfull edges. | [Source baseline](stage_A.json) |
| B | Original edge geodesic produced a 363-edge, 57.19 mm loop. Four rendered views place it in the ear-base junction, with local rib steps. | [Separation metrics](stage_B.json) · [Seam preview](../out/seam_1.png) |
| C | Closed ear by edge incidence with a keyed plug. First variant preserved the exact source triangle partition. Recessed-collar variant excluded six detached two-face components. | [First joint](stage_C.json) · [Revised joint](stage_C_trial2.json) · [Fragments](inherited.json) |
| D | Revised candidate cleared sampled poses from 0.05 to 17 mm. Seven cap-to-ear-skin intersections and near-seat contacts remain. No print release. | [First sweep](stage_D.json) · [Contact classification](collision_detail.json) · [Revised sweep](stage_D_trial2.json) · [QA](asset_qa_trial2.json) |
| E | Saved comparative renders, two actual mesh-section views, diagnostic STL files and disposable Blender prototypes. | [Benchmark report](../out/benchmark_report.md) · [STL round trip](diagnostic_stl_roundtrip.json) |

