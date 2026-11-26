# Teddy Candle

## Context
- Blend: `Projects/Teddy Candle/Blender/Teddy.blend` (backup `Teddy_backup_2026-11-21_preimport.blend` = empty pre-import)
- Current part: Arm cut mating faces verified clean (2026-11-24) — Arm.L PASS (0/3 repair attempts), Arm.R PASS (0/3). Working copy `Blender/Teddy_armcuts_2026-11-24.blend`. Renders `Renders/2026-11-24_arm-cuts/inspect_armL_cutface_003.png` + `inspect_armR_cutface_001.png`. QA: both arms have pre-existing Tripo source issues (no UV, ~26-29 degenerate faces, ~12-13 dup verts) — NOT introduced by cuts. M4g tail joint prototype + M4f coupons still pending (unchanged).
- Next: user physical fit test (M4f coupons, PLA/PETG) → confirm clearance → only then production. Other joints wait.

## Inputs (never modify)
- 2026-11-21 21:35–21:38 inputs replaced: TeddyFull.stl SHA 359224ce…, GLB f7abdf88…, 3mf ab525d6c… (below = old)
- `STL/TeddyFull.stl` SHA 3ed3b721…
- `GLB/teddy bear 3d model.glb` (12 Tripo regions) SHA 04a67613…
- `STL/teddy bear 3d model.3mf` (same, x100 = 100 mm tall) SHA 8acdc776…
