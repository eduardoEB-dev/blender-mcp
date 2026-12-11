# Keychain

## Context
- Blend: `Projects/Keychain/BushLeague/v1/BushLeague Keychain.blend` (built headless by the workflow tool)
- Current part: BushLeague v1 FINAL for a customer on **P1S** (user 2026-12-02): `BushLeague Keychain P1S.3mf` only (X2D + A1 mini deleted). 87.8×79.4×4.0, 4 filaments, ironed, all gates PASS. User approved the look
- Released 2026-12-02: `BushLeague/v1/Release/Bush League Keychain P1S.3mf` (title "Bush League Keychain" — user OK'd the name: customer's own logo), 1 picture (thumb render, tabletop, `G:\gimp-mcp\Projects\Keychain\BushLeague\Ad Images\` spec.json there), DISCREPANCIES none, check_3mf PASS. `release_audit.py` is cup-only (3 FAIL on cup rules: folder, X2D/A1 name, "Cooler Cup") → not used for keychains
- Current car keychains: `RedConvertible/v1/RedConvertible Keychain P1S.3mf` and `TriumphSpitfire/v1/TriumphSpitfire Keychain P1S.3mf` built for P1S 0.4 mm with all workflow build checks passing.
- **MTOrnament (active 2026-12-07, finishing w/ Qwen):** blend `Keychain/MTOrnament/v1/MTOrnament Keychain.blend`; built X2D 0.4 + 0.2-nozzle 3MFs (2026-12-04) in `v1/`; per-color STLs `v1/STL/` (+ older `MTOrnament Keychain X2D.stl` moved in from stray `Projects/MTOrnament/`, removed); plans/job in `v1/Work/`. Source/tracking: `G:/gimp-mcp/Projects/SVG/MTOrnament/HANDOFF.md`. 2026-12-07: head hills (hair, face, eyes, mustache, nose) added to source; next = Qwen prompt 19 build, user checks. 2026-12-07: MT Ornament mesh reduced 1,237,995 v / 2,476,146 tris -> 123,729 v / 247,614 tris (ratio 0.1, live); full res STL: `Projects/Keychain/FullRes/MT_Ornament_fullres.stl`; old file kept as `MTOrnament Keychain.blend1`.
- 2026-12-07 MTOrnament reset (new Tripo blend); now Paint From Image build by Qwen, status in HANDOFF.md "MTOrnament — Paint From Image". Reduced (Qwen, Reduce Num Of Vertices, 0.1, live): object `MT Ornament` 2,476,146 -> 247,614 tris, p99 0.0153 mm, 0/0 open; 56 -> 6 MB. Full res: `Keychain/FullRes/MT_Ornament_fullres.stl`.
- 2026-12-08 MTOrnament paint: Claude cleaned "Athaliah" banner (blue vs letter/gold edges by ribbon height), merged into `v1/Work/paint_test/MTOrnament_paint_test X2D.3mf` (926 faces, no overlap w/ user's 12:50 edits); backup `X2D.pre_claude.bak.3mf`. User picks next paint area.
- 2026-12-08 MTOrnament: hanging-loop hole cut through (Blender Manifold boolean: r4.1 through + r5.1 x0.4mm bed slab at (0.984,64.176)), bow blue/gold cleaned (thin gold strips->blue, specks), merged into `X2D.3mf` (user's 13:33 edits kept); backup `X2D.pre_claude2.bak.3mf`. Mesh now 234,964 tris, 0 nonmanifold.
- **RolledOrBowled (active 2026-12-10):** `v2/RolledOrBowled Keychain P1S.3mf` — 40.00×47.25×4.0 mm, 3 filaments (1=Orange #FF5C00, 2=White #FDF7E1, 3=Brown #361103), ironed, all gates PASS. Thin lines: Brown 43.4% > 10% → 0.2 nozzle YES but P1S no template (skipped, expected). 1 picture. Released 2026-12-10: `v2/Release/RolledOrBowled Keychain P1S.3mf`, DISCREPANCIES none, check_3mf PASS. Old v1 final kept as `RolledOrBowled_old_20261210_131309`.
- Next: Bambu Studio review of both car keychains. ShowStoppers still needs an SVG layer set.

## Notes
- Workflow: `Projects/Workflows/SVG Keychain/Project.md` (tool `keychain.py`)
- Source art: `G:\gimp-mcp\Projects\Keychain\<Name>\Final\<Name>` (SVG Creation layout). Outputs here: `<Name>\vN\`
- User rules (2026-12-02): plate 3.0 + relief 1.0 = 4.0 mm; size = SVG size; build + optimize in one go (ironing, X2D + A1 mini ≤4 colors); 0.2 nozzle copies auto when thin lines; no negative parts; versions in `vN`
- Handoff / Qwen prompts: `Projects/Keychain/HANDOFF.md`
