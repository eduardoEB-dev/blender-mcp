# NPMixUp HANDOFF

**DONE (user 2026-12-27): elves printed great and were given out. Nothing open. Everything below = history.**

## ▶ ELF SPLIT - NOW (2026-12-15 ~10:55) - read this first, ignore the older ribbon part below
GOAL: 14 elves (13 girls + 1 boy) reprinted as pieces, glued into the EXISTING s55 backings. User wants them Thu 2026-12-17 15:00. Whole-elf reprint sliced at 64-77 h = too late. Backup = paint the pink cuffs + eye whites of the printed elves.

WHY: 0.2 whole-elf print had pink right cuffs + eye whites. `G:\Blender\blender-mcp\Projects\NPMixUp\Retrospect\RETROSPECT.md`.

USER DECISIONS: A1 mini + X2D, both have 0.2 + 0.4 nozzles. Big pieces 0.4, small 0.2. Face = beige + white on MAIN, black on AUX, mouth (red / black) separate. No extra flushing (waste). Qwen does the plate cards, Claude checks (weekly usage 58 % on 12-15).

### MERGED SET = USE THIS (user 2026-12-15 13:10) - the Split Hats / Bodies / Faces / Gold / Mouths files below are REPLACED, don't print them
Pieces: hat + bell | face + hands + white cuffs + mouth | torso + button | hair (girl + bangs + tuft, from the old Brown x14 plate, printing on A1 mini 12-15, still fits). 82 to glue. No bleed test, no 1-face test (5h33 for one face = waste; flush time is the same for 1 or 14): start the x14 faces, look at the cuffs after 1-2 h.
Tongue = WHITE, user paints it with a red acrylic marker (red on the aux 0.2 = +3 h flush).
Files in `G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Split\Merged\`:
- `NPMixUp55 M Faces x14 X2D 0.2 nozzle.3mf` READY 13h41, beige + white main, black aux, colours 1 mm deep (the cards1 faces file missed that = black under the skin). 15:20 boy face 2 non-manifold edges fixed in place (`Scripts/s55_unpinch.py`, now also run by s55_split_plates.py), re-sliced Success, same 13h41 + grams
  - 2026-12-16 09:30: user printed hair + faces, faces bad round the mouth -> WHOLE MOUTH WHITE now (was black + white tongue), same file name, sliced Success 13h37, map 1 1 2. Old file: `Merged/Work/faces_black_mouth_backup.3mf`. Left on X2D: faces reprint 13h44 (0.2), bodies 3h29 + hats 5h37 (0.4).
  - 2026-12-16 09:54: grey shadows round eyes / mouth (photo `Retrospect/20261216_093612.jpg`) = black 1 mm sideways under the thin beige slopes. FIX: eyes, brows, lashes = straight-down inlay parts (`Scripts/s55_face_inlay.py`, run after s55_split_plates.py, before s55_seed.py). Sliced Success 13h44; `Scripts/s55_hidden_black.py <gcode> <png>` on the slice: only a ~0.1 mm rim left. NOT test printed. Black inlays have 124 (girl) / 36 (boy) non-manifold edges: slices fine, don't "repair" in Studio. Picture `Renders/2026-12-16_faces-inlay/hidden_black_before_after.png`.
  - 2026-12-16 10:24 USER PICKED BURLYWOOD skin, BLACK mouth + white tongue (all inlays now) -> PRINT `Merged/NPMixUp55 M Faces x14 X2D 0.2 nozzle BURLYWOOD.3mf`, 14h19, sliced Success, map 1 1 2, flush burlywood > white 500, white > burlywood 250 (x 0.6). Build: s55_split_plates -> s55_face_inlay -> `SKIN=#D6B074 BASE=NP5_Skin` s55_seed m_faces -> s55_run -> s55_nozzle_split -> `s55_flush.py in out 1 2 500 2 1 250`. Editor view looks speckled = overlapping parts, slice is clean (user confirmed). The beige all-white-mouth file stays as backup.
- `NPMixUp55 M Bodies x14 X2D.3mf` READY 3h29, green + gold main, red aux
- `NPMixUp55 M Hats x14 X2D.3mf` READY 5h37, green + gold main, red + black aux. Black on the girl bells is still a ragged blob at 0.4 (widening did not help) -> asked user: gold-only bells + black marker?
REBUILD: `MERGE=1` s55_split_2d.py -> `MERGE=1` headless s55_split_build.py -> s55_split_plates.py -> s55_seed.py m_faces|m_hats|m_bodies (BASE=NP5_Skin / NP5_Green) -> `sh Scripts/s55_merged_run.sh` (see its first line). Blend `Blender/NPMixUp_Split55_merged.blend`, picture `Renders/2026-12-15_elf-split/merged_pieces.png`.
Main / aux = left / right NOT verified: check the grouping panel by colours.

STATE
| Plate | Printer | File in `G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Split\` | State |
|---|---|---|---|
| Fit test, 1 girl, 1 colour | A1 mini 0.4 | `NPMixUp55 Split FIT TEST girl A1mini.3mf` | READY 1h02, 7 g; print not confirmed |
| Brown hair x14 | A1 mini 0.4 | `NPMixUp55 Split Brown x14 A1mini.3mf` | READY 2h57, 22 g; print after fit OK |
| Hats x14 | X2D 0.4 | `NPMixUp55 Split Hats x14 X2D.3mf` | READY 4h19, Claude verified: green main, red aux, 0 same-nozzle changes |
| Bodies x14 | X2D 0.4 | `NPMixUp55 Split Bodies x14 X2D.3mf` | READY 2h20, Claude verified: green main, red aux, 0 same-nozzle changes |
| Faces x14 | X2D 0.2 | `NPMixUp55 Split Faces x14 X2D 0.2 nozzle.3mf` | READY 14h02, Claude verified: map 1 1 2 (beige + white main, black aux). Faces lie flat, art up: 'art faces' FAIL = false, don't rotate |
| Gold bells + buttons | A1 mini 0.4 | `NPMixUp55 Split Gold x14 A1mini.3mf` | READY 0h39, Claude verified |
| Mouths x14 | A1 mini 0.2 | `NPMixUp55 Split Mouths x14 A1mini 0.2 nozzle.3mf` | READY 1h47, Claude verified |
Optional: `G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Elves\NPMixUp55 Bleed test X2D 0.2 nozzle.3mf` (1h02; main beige / white / gold, aux red) = is white clean after beige with normal flush.

NEXT CHAT (12-15: cards1 all DONE + verified, steps 1-3 done; X2D 20h41, A1 mini 5h23 + fit test 1h02. Waiting on user: fit test result; bells A gold only + marker / B 0.2 nozzle / C as is)
1. Read `G:\Blender\blender-mcp\Projects\NPMixUp\cards1\FIXLOG.md`. Check against the files, not Qwen's summary. The cards were NOT tested by Claude; a FAIL = fix the script / card, don't do Qwen's step.
2. Faces: card 3's hours are from BEFORE the nozzle split (auto grouping). Slice the final file again: `bambu-studio.exe --slice 1 --debug 1 --outputdir <dir> --export-3mf out.3mf <file>` -> `python Scripts/s55_rep.py <dir>`: slots 1 + 2 (beige, white) on map 1, slot 3 (black) on map 2.
3. Hats + bodies: Grouping is AUTO -> check green and red each get their own nozzle (else lots of flush); fix with `s55_nozzle_split.py <src> <dst> <main slots> 0`.
4. Check supports: boy face 343 mm2 + boy body 161 mm2 overhang (full-size mm2), girls ~none. Boy face has 2 nonmanifold edges.
5. Add up hours per printer -> tell the user if Thu 15:00 works. Ask for the fit test result.
6. Fit too tight / loose -> GAP (.18) + INS_IN / POCK_OUT (.14 / .13), full-size mm, in `Scripts/s55_split_2d.py`, rebuild all (Project.md "## Elf split").
7. Later: grouping + flat-flush check in check_3mf.py (user said yes to "save retrospect, add checks", not done).

FACTS
- X2D filament_map 1 = main (direct drive), 2 = aux (Bowden), aux can't reach x < 20.5. Max 4 colours per nozzle (1 AMS each).
- All old files have flush 280 for every pair, multiplier 0.6 main / 1 aux. Studio may regroup or recalculate on open: compare its Filament Grouping panel before Print.
- Don't print `NPMixUp55 Elves x14 X2D 0.2 nozzle skin core.3mf` as it is (auto grouping).
- Pieces: girl 9, boy 6 = 123 to glue. Button + Tuft tiny; button could be gold paint.
- Nothing committed to git.

---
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
