# Remove Image Background

**Qwen:** card based. From this folder type only: `python -I step.py init "<source image>" --design <Name>`, then follow each card (`step.py run` / `next` / `approve` / `back`). Never call `bg_check.py` yourself; never skip a card; never judge by eye in place of a gate.

Output: `<source folder>\<stem>_Transparent.png` (same canvas). State: `<project>\StepRuns\BG_<stem>_vN` (review images in `Review\`).

## Steps

1. **Inspect** (step.py runs `bg_check.py inspect`, read-only): size, existing alpha, corner colour spread -> FLAT or TEXTURED background.
2. **Mask in GIMP** (GIMP MCP): open the source as a new image, layer mask. FLAT -> fuzzy select background from the corners + enclosed pockets (gaps inside arms, letters, handles). TEXTURED -> paint/trace the mask at full size. Export PNG with alpha to the exact path on the card. The card waits for that file (must be newer than the source) and checks it.
3. **Check** (step.py runs `bg_check.py check`): PNG, same size as source, transparent 5-95%, all 4 corners transparent, <= 20 stray specks, halo (edge pixels still background colour) <= 15%. Writes `review_light.png` + `review_dark.png`.
4. **ASK the user**: show both review images + the numbers. OK -> approve with their words. Fix -> back to mask.
5. **Log**: step.py writes the row in `G:\Blender\blender-mcp\Projects\Logs\Remove Image Background\run_log.md` + one line in the project's Project.md and reads both back (`LOGGED run log`, `LOGGED Project.md`).

## Rules

| Rule | Why |
|---|---|
| Source never overwritten | User keeps the original |
| Canvas size unchanged | Later steps (Tripo, SVG Creation) map pixels 1:1 |
| Gates are numbers, the user judges the look | Qwen claimed "looks correct" on wrong previews (2026-12-07) |
| Log = runner step, not a note | Qwen skipped a note-card log (2026-12-07) |

## Run log

Rows are in `G:\Blender\blender-mcp\Projects\Logs\Remove Image Background\run_log.md` (moved 2026-12-25, editable; this folder stays read-only). step.py writes the row when you finish the log step.
