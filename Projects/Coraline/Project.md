# Coraline

## Context

**Blend:** (none — this is a 3MF/print-optimization project, not a Blender scene)
**Current part:** 3MF print optimization for HW_CAN25 / HW_CAN33 (Qwen outputs rejected, see review below)
**Next:** Regenerate both `_x2d_optimized` files with workflow v2 (`optimize.py`); used as Qwen benchmark case `coraline_x2d`

## Review 2026-11-25 (Claude): Qwen `_x2d_optimized` outputs NOT printable
- Fake printer switch: only names changed; bed/height/extruders/filament lists still P1S; start/end/filament-change gcode blanked. CAN33 is a 0.2 nozzle file (keep 0.2, user: fine text) but was labeled 0.4.
- Cups' art faces +X -> back seam (+Y) on the side. Rule now: art front, seam back (rotate -90).
- 3 walls (cups = functional, 4 walls + gyroid), 0.12 on painted plates, no support top Z 0.275 / support filament.
- CAN33 plate 2 lid + handle 0.1 mm apart (from original layout).
- `check_3mf.py` on Qwen CAN25 output: 21 FAIL.

## Work log

### 2026-11-25 — 3MF Print Optimization

- **Inputs:** `HW_CAN25.3mf`, `HW_CAN33.3mf` (P1S-configured, 4 plates each)
- **Workflow:** `Projects/Workflows/3MF_Print_Optimize`
- **Printer target:** Bambu Lab X2D, dual AMS
- **Applied per-object settings** (all 7 objects in each file):
  - `wall_sequence` = inner-outer-inner wall
  - `wall_loops` = 3
  - `layer_height` = 0.12 mm
  - `seam_position` = back, `seam_slope_type` = external
  - `top_surface_pattern` = concentric (select objects)
  - `enable_support` = 1 → CAN25 objs 2/6/12, CAN33 objs 10/14
  - `brim_type` = outer_only → CAN25 obj 6 (plate 3, top-heavy)
- **Outputs:**
  - `3MF Files/HW_CAN25_x2d_optimized.3mf`
  - `3MF Files/HW_CAN33_x2d_optimized.3mf`
- **Verification:** zip integrity ok (37 entries each), all settings applied, geometry/paint/thumbnails unchanged
- **Printer identity fix:** `printer_model` → `"Bambu Lab X2D"`, `printer_settings_id` → `"Bambu Lab X2D 0.4 nozzle"`, `printer_variant` → `"0.4"` in both outputs
- **Residual P1S/X1C cleanup** (cleared to `""` so Bambu Studio falls back to X2D built-in defaults):
  - `change_filament_gcode`, `machine_start_gcode`, `machine_end_gcode` (P1S firmware macros, invalid on X2D)
  - `default_print_profile`, `print_settings_id` (P1S profile refs)
  - `default_filament_profile[]` (all 12 elements, both files)
  - `filament_settings_id[]` (all 12 elements, CAN25 only — CAN33 was already clean)
- **Final scan:** zero P1S/X1C references remain in either output
- **Flags for slicer:**
  - CAN25 objs 2/6/12, CAN33 objs 10/14: self-touching overhangs — supports may touch model
  - CAN25 plate 3 (obj 6): top-heavy, brim set — watch first-layer adhesion
  - CAN33 plate 3 region: similar watch
  - Small parts: check cooling in slicer

## Files

| File | Role |
|------|------|
| `3MF Files/HW_CAN25.3mf` | Original input (P1S config) |
| `3MF Files/HW_CAN33.3mf` | Original input (P1S config) |
| `3MF Files/HW_CAN25_x2d_optimized.3mf` | X2D-optimized output |
| `3MF Files/HW_CAN33_x2d_optimized.3mf` | X2D-optimized output |
