# Paint From Image — build spec (Claude, 2026-12-07). Qwen builds it.

> **Rule (all agents):** when asking the user to open, check or look at any file (3MF, render, image, folder), give its FULL absolute path (e.g. `G:\...\Name X2D.3mf`), never a bare file name. One full path per file.

Goal: color a single 3D mesh (Tripo model) from its source image as Bambu Studio paint (per-triangle `paint_color` in the 3MF), sharp borders, X2D only. Auto pass + guided region-by-region fixes. New step-runner workflow (same card structure as `..\Reduce Num Of Vertices`).

## Test case (real)
- Blend `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\MTOrnament Keychain.blend`, object `MT Ornament` (123,729 v / 247,614 tris, triangles).
- Mesh stands up: X 139.9 wide, Y 29.2 deep, Z 150 tall. FRONT = -Y (relief). BACK = +Y, already flat at y≈+3.7 except bow (to +14) and hanger.
- Image `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Images\Ornament.jpg` (the Tripo source, white background, shaded: shine on blue + gold = ignore).
- Image x → +X, image up → +Z (front view from -Y).

## User decisions (2026-12-07)
1. Back = one color (arg `--back`, default Gold). Flatten the back: cut at the back plane, cap it. Bow back just becomes flat.
2. Print back on the bed (rotate so front faces +Z, min z = 0).
3. Keep size (no scaling).
4. Claude/Qwen may test on scratch copies; never save the user's .blend.
5. 6 filaments: 1 Gold #F8C204, 2 RoyalBlue #011AA3, 3 Red #F2041B, 4 Black #080605, 5 White #F8F7F7, 6 Beige #F7C99B (same hex as SVG Keychain MTOrnament). Ballerina skin = White.
6. Sharp borders (subdivided paint triangles).
7. If auto mapping is wrong: GUIDED mode, one region at a time (user names it, e.g. "gold snowflakes"), checked live in Blender, undo per region.

## Files (folder `G:\Blender\blender-mcp\Projects\Workflows\Paint From Image\`)
- `bl_paint.py` — DONE by Claude, untested. Runs in Blender headless: `blender -b <blend> --python bl_paint.py -- <object> <out.npz> <auto|none|y> <auto|+y|-y>`. Triangulates, finds back plane, bisects + `holes_fill` cap, rotates back-down, centers, writes `V F N` npz. Prints INPUT / BACK / FRONT / CUT / OUTPUT / BED / `MESH OK`. Blender exe: newest `C:\Program Files\Blender Foundation\Blender *\blender.exe` (copy `blender_exe()` from `..\Reduce Num Of Vertices\reduce_verts.py`).
- `paint_image.py` — TO BUILD. Subcommands (all print one `... OK` line at the end; gates read them):
  - `prep <blend> --object O --work <dir>` → runs bl_paint.py → `<work>\mesh.npz`. Gate: `MESH OK`, non-manifold 0.
  - `labels <image> --work <dir>` → background = flood fill from the 4 corners (near-white, tolerance), NOT all white (the inner field is white). Classify each pixel to the 6 palette colors in HSV/Lab with hue priority: saturated → nearest hue (blue/gold/red/beige), low-sat → White if bright, Black if dark. Shine (bright, low-sat pixels inside a blue/gold area) → majority filter fixes it: mode filter 5 px, then merge components < 30 px into their biggest neighbour. Write `labels.png` (index 0..6, 0=bg) + `labels_preview.png` (real colors) + per-color % . `LABELS OK`.
  - `align --work <dir>` → mesh front silhouette (project tris with N.z > 0 onto x,y, raster at image res) vs image foreground; fit scale+offset from bboxes, print IoU. Gate IoU ≥ 0.95 → `ALIGN OK` + save `align.json` (mm↔px).
  - `auto --work <dir>` → per triangle: N.z < -0.5 (bed/back cap) or on the back → back color; else sample labels at the triangle projected to x,y. Leaf color = label at centroid. If the 3 corners + centroid disagree, subdivide (depth up to 4, ~0.05 mm) per Bambu encoding below. Save `paint.npz` (per tri code string + flat label). Print counts per color. `AUTO OK`.
  - `region --work <dir> --name N --color C (--box x0,y0,x1,y1 mm | --sel)` → repaint only triangles inside box (or the live Blender selection via socket 127.0.0.1:9876, `ValueError` only, never sys.exit in socket code) whose image label is C (or force C with `--force-color`). Store as `regions\NN_<name>.npz` (old codes kept → `undo N` restores). `REGION OK`.
  - `preview --work <dir>` → live Blender (socket): create/replace object `<O> Paint` (not the original) with a FACE color attribute from the flat labels. User views with Viewport Shading > Attribute. `PREVIEW OK`.
  - `export --work <dir> --out <3mf>` → seed 3MF (copy section 7 of `..\SVG Keychain\keychain.py`: one object, ONE part, extruder 1, `paint_color` on each triangle, 6 filaments in `filament_colour`) → `..\3MF_Print_Optimize\convert_printer.py seed conv --printer X2D --nozzle 0.4` → `check_3mf.py`. Read back with `..\3MF_Print_Optimize\tmf_common.py painted_parts()` + `paint_states()`: every triangle painted, colour counts = paint.npz counts. `EXPORT OK`. No ironing (3D relief).

## Bambu paint encoding (TriangleSelector, from PrusaSlicer; decoder already in tmf_common.paint_states)
- Serialize a triangle to a list of 4-bit nibbles, then the hex string is the nibbles REVERSED (decoder reads reversed).
- Leaf, state s (s = filament number 1..6; 0 = object filament): s < 3 → nibble `s << 2`; s ≥ 3 → nibble `0b1100` then nibble `s - 3`.
- Split into 4: nibble `3 | (special_side << 2)` with special_side 0, then the 4 children serialized in order child 3, 2, 1, 0.
- Children of tri (v0,v1,v2), m01/m12/m20 = midpoints: c0 = (v0,m01,m20), c1 = (m01,v1,m12), c2 = (m20,m12,v2), c3 = (m01,m12,m20).
- RISK: child order/geometry unverified. Test: paint one big triangle half/half, open in Bambu Studio, user looks. If scrambled → fallback depth 0 (whole-triangle colors).

## Workflow (steps.json, copy step.py shim from ..\Reduce Num Of Vertices)
prep → labels → ASK labels_preview OK → align → auto → preview → ASK (OK / guided) → region loop (`when: guided`: region → preview → ASK, repeat; `back` to region) → export → ASK user opens in Bambu → log.
- log = a RUN step the runner does itself (hook `kind_log`): writes the row in `G:\Blender\blender-mcp\Projects\Logs\Paint From Image\run_log.md` via `E.write_log(st, cells, cols)` + one line in the project's Project.md, reads both back, prints `LOGGED Project.md` + `LOGGED run log`; gate must have both. Never a `note` step (Qwen skipped a note log on 2026-12-07).
- State `<project>\StepRuns\Paint_<stem>_vN`. Output 3MF `<blend dir>\<stem> X2D painted.3mf`, never overwrite.
- Write steps.json with the Write tool, not a Python heredoc (backslash escapes break paths).
- Also write `Project.md` (doc the cards quote: What the user gives, Tools, Steps, Rules).
