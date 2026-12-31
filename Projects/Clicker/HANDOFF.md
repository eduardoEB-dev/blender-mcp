# Clicker handoff (2026-12-11)

## State
- Workflow built + tested (both paths, step runner): `G:\Blender\blender-mcp\Projects\Workflows\Image Clicker\`
  - Run: `python -I step.py init "<image | SVG Final folder | model.glb>" --design <Name>` → follow cards.
  - Out: `G:\Blender\blender-mcp\Projects\Clicker\<Name>\vN\` (3MFs, .blend, STL, Images, Work\build.json, Ad Images, Release).
- Flat test BlueGirl (`G:\gimp-mcp\Projects\SVG\Power Puff\Final\BlueGirl`): full run to release PASS (0 FAIL 0 WARN).
- 3D test GirlElf (`G:\Blender\blender-mcp\Projects\NPMixUp\TripoExports\GIrl\GirlElf.glb`): to test renders PASS; final render + release skipped (same code as flat).
- Test outputs deleted. **Nothing printed yet.** Not committed (branch svg-can-opener, folder untracked).

## Files
| File | Role |
|---|---|
| `clicker.py` / `clicker_blender.py` | flat CLI / Blender half |
| `clicker3d.py` / `clicker3d_blender.py` | 3D CLI (`--prep`, `--dry-run`) / Blender half (prep + build modes) |
| `clicker_lib.py` | stack, body2d, socket, write_seed, optimize, `support_on(slot)` + `SUPPORT_GLOBAL` |
| `clicker_bl.py` | Blender helpers (boolean+fixup, finalize, drop_specks, logo, probes, previews) |
| `switch.json` | MX + Choc specs, fit numbers |
| `step.py` / `steps.json` / `flow_hooks.py` | runner (20 steps, flat/3D via `when: flat/is3d`) |
| `Project.md` | rules, steps, options, fixing table |

Also changed: `G:\gimp-mcp\Projects\Workflow\SVG Creation\flow_hooks.py` (target `clicker`), `_runner\README.md` (Ported row).

## Key numbers (MX)
floor 1.6, plate 10.2-11.7 (hole 14.0, clip pocket 15.0), housing top 18.3, stem top 23.3, rim 20.4; face back 19.3 → 15.3 pressed; face 5.6 (0.6 inlay); socket pocket 14.6 x 4.0, boss Ø5.8, cross 4.25 x 1.4; body gap 0.8, wall 1.6; loop d11/d5 x 3.5; logo 0.6 deep.

## User decisions
MX default (Choc only if told); face down/up ASKed per design; cup follows outline; separate loop; 45 mm default, 0.4 nozzle preferred (thin → ASK thicken or 0.2); 3D = GLB colors; renders + release in workflow; TryCatch logo under body + watermark on renders.

## Gotchas found
- Face flip = x and z mirrored = rotation: no winding swap.
- Run `finalize()` on parts, gate `degenerate [1-9]` (validator rounds to 6 decimals).
- X2D aux fan: global lists via `x2d_fan_off(cfg)`, not strings.
- Supports: `support_top_z_distance 0.275` is GLOBAL; support filament = body slot, flush_into_support 0.
- Blender color attrs: CORNER domain (FACE invalid); set render_color_index; frame views from verts (bound_box stale).
- Tripo GLB: voxel remesh 0.2 + drop specks < 2 mm³ (triangulate first, never the biggest shell).
- run_blend: `skip` applies after `extra_shots` → clicker shots named hero3q/top/facefront/side/back.
- J key `base` = name; 3D base mode = `base_mode`.

## Next
1. Test-print body + face with a real MX switch → adjust `switch.json` fit if needed.
2. Open: Choc untested; 3D loop at the model's back (move to the side?); 3D default 4 colors (for A1 mini).
3. Commit when the user asks.
