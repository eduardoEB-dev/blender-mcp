# 3MF Print Optimize

## Context

**Blend:** (none: 3MF print-settings workflow, no Blender scene)
**Current part:** v2 workflow: script driven (`optimize.py` plan/run + `check_3mf.py` gate), benchmarked with local Qwen
**Next:** (paused 2026-11-25) bench prompts were cut at the first newline (cmd.exe shell) until fixed: rerun all 3 cases (`python -I ../3MF_Bench/bench.py run <case>`), first verify a multi-line prompt reaches Qwen. Scores so far: coraline 7 -> 12 -> 14/15; cupholder 12/13; peanuts invalid (truncated prompt)

**2026-12-04:** X2D aux fans OFF rule (`tmf_common.x2d_fan_off`, used by `analyze_3mf.py` + holder_optimize; `check_3mf` WARNs). All existing X2D 3mfs bulk-fixed by `x2d_fan_off_bulk.py` (265 files; keep OFF, never restore). X2D_0.4 template now Bambu Studio 02.09. Details: `reference/run_log.md` last row.

**Agents: read and follow `WORKFLOW.md`.** Everything else here is background.

| Path | What |
|---|---|
| `WORKFLOW.md` | the steps an agent follows (short on purpose: local models have 32k context) |
| `optimize.py` | driver: `plan` (read-only + questions) then `run` (convert, rotate, space, settings, check) |
| `convert_printer.py` | the only way to switch printer/nozzle (uses `templates/<printer>_<nozzle>.json`) |
| `check_3mf.py` | final gate: PASS/WARN/FAIL + settings table |
| `seam_orient.py` | finds which way painted art faces; rotates it to the front (back seam rule) |
| `space_objects.py` | re-spaces touching parts on a plate |
| `analyze_3mf.py`, `apply_3mf.py` | per-object settings rules + applier (called by optimize.py) |
| `x2d_fan_off_bulk.py` | one-off bulk: X2D aux fans 0 in every 3mf (dry / `--apply` / `--restore <backup>`) |
| `templates/` | printer templates from real Bambu-saved files + `make_template.py` |
| `reference/` | rules and lessons, old v1 doc (run log moved to `G:\Blender\blender-mcp\Projects\Logs\3MF_Print_Optimize\run_log.md`) |
| `../3MF_Bench/` | benchmark cases + runner (kept outside this folder so agents never see the answers) |
| `archive/` | one-off scripts from old runs |
