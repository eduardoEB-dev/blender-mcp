# NPMixUp ribbon v2: Qwen run (2026-12-09)

## NEW (2026-12-09, later): SVG route replaces the image masks
- `Scripts\ribbon_svg.py` reads clean outlines from `SVG\Ribbon\Drafts\Ribbon_v1\Ribbon_*.svg` (Red, BackRed, Gold, Cream, Star, Swoosh). Same layer heights and JSON layout → `Work\ribbon_svg.json` + preview `Renders\2026-12-09_ribbon-v2\svg_preview.png`.
- Rims = gold parts in the top wings; snowflakes dropped (Bambu); red panel points that hug the star are dropped so the edge runs straight behind it.
- User OK on `svg_preview.png` ("the winner").
- BUILT: `Scripts\build_ribbon_svg.py` (via bx.py, ~6 s) reads `Work\ribbon_svg.json`; rounded front edges = 8 stacked inset prisms (json `steps`), Manifold unions, no bmesh bevel. 4 PART lines, all nonmanifold 0. Renders `np3_front/oblique/close.png` by `render_ribbon_v2.py`.
- Next: user reviews renders; then STL/3MF export (ask first).

## WHERE WE ARE (end of chat 2026-12-09) — read first
- `Scripts\ribbon_v2.py` (system Python, ~1 min) = the main script: image → masks → mirrored red, glyph text, big star, layers → `Work\ribbon_v2.json` + **2D shaded preview** `Renders\2026-12-09_ribbon-v2\v2_preview.png`.
- **Rule from user: check the 2D preview BEFORE any Blender build** (saves credits). The user may draw marks over `v2_preview.png` → read it to see the issues.
- Last preview = clean, **waiting for user OK**:
  - side dimples fixed (tails run under the panel, corner closed)
  - gold border = fitted curve up to XE=880, then straight (no taper, no dip): top edge runs to the star's top-left inner corner, ends behind the star (user 2026-12-09)
  - side notches: user gave up, leave them
  - open: bumps at band's left end, panel edge right of the star, right tail (user's green circles); fix one at a time
  - small star + its swoosh left out
  - blips smoothed (`sm()` buffer 0.5)
- Layers (mm from flat back):

  | Layer | Parts | Height |
  |---|---|---|
  | 1 | back ribbon (tails) | 3.0 |
  | 2 | front ribbon (panel) | 5.0 |
  | 2.5 | gold rims + gold border/star tail | 6.0 |
  | 3 | text + big star | 7.0 |

  Only FRONT edges rounded (`BEV`: red 1.5 mm; rims 0.6, border 0.8, text 0.5, star 1.0). Snowflakes: user adds via SVG in Bambu.
- **NEXT (after user OK): rewrite `Scripts\build_ribbon_v2.py`.**
  - The current bevel (dissolve front into n-gon → `bmesh.ops.bevel`, `clamp_overlap` off) re-triangulated wrongly and filled the red between the tails. Don't use it.
  - Build each rounded layer as stacked inset prisms instead: shapely `buffer(-inset)` per step, quarter-circle profile, ~8 steps of ≈0.2 mm.
  - Or build a direct terraced mesh: annulus faces via shapely CDT, plus walls; then remove doubles.
  - Also: JSON now has a `"swoosh"` key that can be empty, and the inlay depths changed (`INL`). Update the build to match.
  - Then Qwen runs: prompt 1 (ribbon_v2.py), then build, then render (prompts below; prompt 1 also makes the preview).
- `NP3_*` objects in Blender are from an older version (they have the bad red fill). The rebuild replaces them.
- Old objects the user may delete: `NP_Ribbon`, `NP_Ribbon_curved`, `NP2_*`.

Claude wrote the scripts and tested the 2D stage; Qwen runs them. One prompt per **NEW Qwen chat (Build mode)**. Paste back only the result lines.
Blender must be open with `G:\Blender\blender-mcp\Projects\NPMixUp\Blender\MixupTrophy.blend` and the MCP socket running (port 9876).
Blender only: no STL/3MF export, no saving the .blend.

What it builds (from `Images\The Great North Pole Magic Mix-Up v1.png`):
- red mirrored left/right
- the front edges of every part bevelled
- text made from the Cooper Black fonts, fitted per letter
- stars + swoosh as their own piece
- no snowflakes (user adds them from SVG in Bambu)

Objects: `NP3_Red`, `NP3_Cream`, `NP3_Yellow`, `NP3_Stars` at x≈842-958. The old `NP2_*` get hidden.

## Prompt 1: 2D layout from SVG (system Python, ~10 s)
```
Run this exact command in G:\Blender\blender-mcp\Projects\NPMixUp and do nothing else:
python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/ribbon_svg.py
Do not edit any file. Do not fix errors. Report only: the "DONE" line, the "PREVIEW" line, and any error text (last 15 lines).
```
Expected: `DONE size 115.0 x 59.0 mm | ...`, then `PREVIEW .../svg_preview.png`.
Check images: `G:\Blender\blender-mcp\Projects\NPMixUp\Renders\2026-12-09_ribbon-v2\svg_preview.png`.

## Prompt 2: build in Blender
```
Run this exact command in G:\Blender\blender-mcp\Projects\NPMixUp and do nothing else:
python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_ribbon_svg.py
Do not edit any file. Do not fix errors. Do not save or export anything. Report only the lines starting with "PART" and "BUILD DONE", or the full error text.
```
Expected: 4 PART lines, all `nonmanifold 0`, then `BUILD DONE` (~6 s). NP3_Red dims (115.0, 5.0, 59.0).

## Prompt 3: renders
```
Run this exact command in G:\Blender\blender-mcp\Projects\NPMixUp and do nothing else:
python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/render_ribbon_v2.py
Do not edit any file. Report only the line starting with "RENDERED" or the full error text.
```
Look at: `G:\Blender\blender-mcp\Projects\NPMixUp\Renders\2026-12-09_ribbon-v2\np3_front.png`, `np3_oblique.png`, `np3_close.png`.

## If something fails
Don't let Qwen fix it. Bring the error/result lines + render to Claude.
Tunables (top of `Scripts\ribbon_svg.py`; also `NSTEP` = rounding steps):
- `LEV`: red levels, mm
- `INL`: inlay depths
- `BEV`: bevel widths, mm
- `WIDTH`: overall width, 115 mm
