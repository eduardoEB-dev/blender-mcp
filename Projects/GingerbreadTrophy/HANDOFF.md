# GingerbreadTrophy HANDOFF - NOW (2026-12-16 07:20)

White icing strips rebuilt, turned over. Qwen cards9 (girl) + cards10 (boy) DONE 2026-12-16.

## Verify by Claude 2026-12-16 (from the files)
- Parts 132 / 56, meshes same as source, arms + legs 5.2-7.0 mm2 on the bed, brim outer_only 3, supports = 11 girl head strips only, slice times = table below.
- Real first-layer paths (sliced gcode): nothing off the bed. Girl A1 mini plate 2 collar brims are clipped at the bed edge: 0.11 mm from the edge, ~3.3 mm brim left of 8. A1 plate 1: 0.23 mm, ~6.2 of 8.
- Full re-run of check_3mf --slice: all 5 PASS, 0 FAIL 0 WARN

## Expected values + print notes
1. Read both FIXLOG.md files. Verify from the files, not Qwen's summary. 5 files, in `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\`:
   - `Girl\Seed\GB Girl White x11_a1mini_optimized.3mf`, `..._a1_optimized.3mf`, `..._p1s_optimized.3mf`
   - `Boy\Seed\GB Boy White x7_a1mini_optimized.3mf`, `..._p1s_optimized.3mf`
2. Expected (Claude's scratch dry runs of the same commands, all PASS, 0 FAIL 0 WARN, no Bambu warnings). Slice lines are in `Work\steps\03_run_try*.log`:

| File | Plates, min | Parts | Supports |
|---|---|---|---|
| Girl A1 mini | 3: 139 + 100 + 13 | 132 | 11 head strips only |
| Girl A1 | 2: 118 + 6 | 132 | 11 head strips only |
| Girl P1S | 2: 106 + 5 | 132 | 11 head strips only |
| Boy A1 mini | 1: 104 | 56 | none |
| Boy P1S | 1: 51 | 56 | none |

   Arms + legs: turned over, brim outer_only 3 mm. All files written 2026-12-16.
3. All good -> tell the user to print; watch the first layers on A1 / P1S (flip test print was A1 mini 0.2 only, user: good). Then update `Project.md` Next.
- Do NOT print the old files in `Girl\Seed\old\v1` and `Boy\Seed\old\v1`.

## Why
Arms/legs stood on 2 tips (0.4-1.6 mm2 on the bed) and still got PASS. Turned over: 5-7 mm2, nothing floating.

## Workflow changes (`G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize`, NOT committed, user has not asked)
- `pose_tools.py` (new): weak footing / better side. `slice_check.py` (new): real Bambu slice of every plate in the final gate.
- `check_3mf.py`, `analyze_3mf.py`, `optimize.py`, `flow_hooks.py`, `steps.json`, `WORKFLOW.md`: footing FAIL, supports on weak parts, small brim, `pose auto|no` question. `convert_printer.py`, `tmf_common.py`: no `/` in plate names.
- 2026-12-15 late: `optimize.py` doesn't re-ask repack when `--repack` is given; `space_objects.py` tries 15, 12, then 10 mm, keeps tower room only on multi-colour plates, avoids the P1S front-left corner.

## Open
- Runner-written logs (`Workflows\_logs\<workflow>\run_log.md`, so Qwen stops asking the user to add rows): proposed, user has not answered.
- Card 1 `init` can be repeated by Qwen and makes an extra folder (boy v4). Next cards: check for the run folder before init.
- Codex junk-folder fix (`c1_coupon.py`, `Projects\AGENTS.md`): unproven until Codex next saves a .blend.
- Packing onto more plates ignores brim width (girl A1 mini plate 2 was ~0.1 mm from the bed edge in the OLD file; new one not measured, slices clean).
