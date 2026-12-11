# Handoff: snap-in Qwen tests + cup folder cleanup (2026-11-29)

Start a new Claude chat with: `Read G:\Blender\blender-mcp\Projects\NewCupProject\Work\HANDOFF.md and continue.`

## How we work (keep it cheap)
- Claude does the read-only diagnosis and reports the case in a few lines.
- Claude writes + tests any repair scripts. Each prints a short result line (WROTE / METRICS / PASS|FAIL).
- Then Claude gives Qwen prompts **one at a time, numbered**. New Qwen chat per cup; the dry run and the write for one cup go in the same chat (or use a self-contained prompt).

## Done
- **Snap-in logo** = `G:\gimp-mcp\Projects\Workflow\SVG Cup Append\cup_insert.py` (+ `cup_pocket_blender.py`). Doc section "Snap-in logo" in `SVG_Cup_Append_Workflow.md`.
  - Fixed: doubled sliver triangles on the pocket rim (4-face edges, Texans) → dropped; prints `pocket rim: dropped N doubled sliver pair(s)` (normal).
  - Staging temp files now go to the work folder (cup_append, cup_insert, cup_paint).
- **Qwen test 1: Grinch** → PASS (matches reference). Out: `Drafts\Grinch\Grinch Cooler Cup - Snap-In Logo.3mf`.
- **Folder layout** (all cups except Texans):
  - `Final\` root = `Cooler Cup Base - Final.3mf` only.
  - `Final\<Teams|Characters>\<Name>\` = release 3MFs only (optimized + thumbnails), named `<Title> X2D.3mf` / `<Title> A1 mini.3mf`. No ` - Etsy` in names; a copy reworked under 20 MB goes in `...\<Name>\Etsy\` (Snoopy).
  - `Drafts\<Name>\` = every other 3MF; `Drafts\<Name>\work\` = latest work folder (+ `work\Lid`, `work\Insert`), `Drafts\<Name>\old\` = older runs.
  - Teams: Providence, Spurs BW, Spurs Color, Spurs Coozie, Spurs V2, Texans. Characters: Capibara, Grinch, Snoopy, Stitch, Stitch Grinch, Woodstock.
  - Workflows updated to match: SVG Cup Append, Repair, Paint, 3MF Release, Cup Pipeline (state file now has `Group:`). Everything before 3MF Release is a draft.

## Pending
1. ~~Texans move~~ DONE 2026-11-29: `Drafts\Texans\` (+ `work\`, `work\Lid`, `work\Work\cup_only.3mf`), release renamed → `Final\Teams\Texans\Horn Texas Football Team Cooler Cup X2D.3mf` / `A1 mini.3mf` (no ` - Etsy`), PIPELINE.md paths + `Group: Teams` fixed, `texans.html` → `3MF_Release\descriptions\`. Drafts\Texans still holds 7 render PNGs (dupes of `Cup\Ad Images\Texans\Drafts`), left alone.
2. ~~Spurs Color snap-in release~~ DONE: `Final\Teams\Spurs Color\Texas Basketball Team Color Cooler Cup - Snap-In Logo X2D.3mf` (8 reused renders, hero hero_cup_logo, discrepancies none). Release log updated.
3. **Qwen test 2: Texans** → PASS (2026-11-29, re-checked by Claude). Out: `Drafts\Texans\Texans Cooler Cup - Snap-In Logo.3mf`. Src `Drafts\Texans\Texans Cooler Cup - Final.3mf`. Ref re-run 2026-11-29 → `Work\Texans_ref_SnapIn.3mf` (3 plates, logo plate 'Texans Logo', insert 25340 faces, PASS). Insert = 2 islands (head + right horn, art gap) → prints as 2 pieces, each own pocket.
4. Pipeline/workflow logs for Texans fixed (PIPELINE step numbers; Append, Paint, Renders, Cup Pipeline rows added).
5. **Snap-in batch DONE 2026-11-29 (Claude, not Qwen):** releases `Final\<Group>\<Name>\<Title> - Snap-In Logo X2D/A1 mini.3mf` for Grinch (script-repainted art via adapter work folder, title now generic "Green Holiday Grump"), Woodstock, Capibara (src `Capibara Cooler Cup.3mf`: `- Final` has 28 bad art edges), Stitch, Stitch Grinch ("Happy Blue Creature Holiday Suit"), Spurs BW (2 colorways), Texans. X2D only: Capibara, Stitch, Stitch Grinch (>4 colors). All optimize PASS, releases discrepancies none, <16 MB.
   - Code changes: `cup_insert.py` refuses unpainted relief (`--allow-unpainted`), keeps body paint (stripes/ribs), welds zero-area slivers. Optimize `tmf_common.snapin_skip`: art/lid direction checks skip `* Insert` + pocketed cup. Backups of optimize files: `%TEMP%\*.bak`.
   - Docs: snap-in mandatory (Cup Append + Cup Pipeline step 5b; optimize/release run for both sets).
6. **Snoopy DONE:** `Final\Characters\Snoopy\Holiday Beagle Cooler Cup - Snap-In Logo X2D/A1 mini.3mf` (19.3 MB). Src = Etsy decimated copies, art painted by nearest layer STL (`%TEMP%\snoopy_paint.py`), 4-color duplicate cups dropped (`cup_insert.py --drop-objects`), 2 runs (regular + X-Mas). A1 mini: yellow → white.
   - Paint redo: Grinch, Snoopy, Capibara now workflow-painted (`cup_paint.py --allow-missing` new). Kept hand paint: Spurs BW (grey 3rd tone not in BW layer set), Stitch (work folder lacks Green/Yellow layers), Stitch Grinch (no work folder).
7. Logo plates/objects in all snap-in releases renamed to `Snap-In Logo` / `Logo Insert` (Snoopy: holiday suit / Santa hat); cup_insert now names them so. User removes Stitch Grinch pause in Bambu.
8. Qwen prompts 3-5 for Texans obsolete (Claude did it).

## Next-cup recipe (Claude)
1. Reference run (into scratchpad, never Final):
   `python -I "G:\gimp-mcp\Projects\Workflow\SVG Cup Append\cup_insert.py" "<Drafts\<Name>\<relief 3MF>>" "<scratch>\<Name> Snap-In.3mf" --name <Name> --work "<scratch>\<Name>Insert"`
   Need `3MF validation PASS` + `wrote`. On FAIL: diagnose (bad edges → locate r/u/z), fix, re-run. Look at `preview_fit.png` + `preview_insert.png`.
2. Copy the ref to `NewCupProject\Work\<Name>_ref_SnapIn.3mf`; check: `python -I NewCupProject\Work\check_insert.py <ref>` → PASS.
3. Give Qwen prompt 1 (dry run), compare its numbers to the ref, then prompt 2 (write + check).

## Qwen prompt templates
**1 (new chat, dry run):**
```
Follow G:\gimp-mcp\Projects\Workflow\SVG Cup Append\SVG_Cup_Append_Workflow.md, section "Snap-in logo".
Make a snap-in logo for the <Name> cup.
Src: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\<relief 3MF>
Name: <Name>
Do the dry run only, then report the numbers and previews and stop.
```
**2 (write + check; self-contained):**
```
Follow G:\gimp-mcp\Projects\Workflow\SVG Cup Append\SVG_Cup_Append_Workflow.md, section "Snap-in logo".
Write the <Name> snap-in logo (dry run already done and approved, skip it).
Src: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\<relief 3MF>
Out: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\<Name> Cooler Cup - Snap-In Logo.3mf
Name: <Name>
Gate: you must see "3MF validation PASS" and "wrote <path>". If either is missing, report the last lines and stop.
Then run this check and paste its 3 result lines (METRICS, REF, PASS|FAIL) exactly:
python -I "G:\Blender\blender-mcp\Projects\NewCupProject\Work\check_insert.py" "<Out>" "G:\Blender\blender-mcp\Projects\NewCupProject\Work\<Name>_ref_SnapIn.3mf"
Report: out path, validation line, plate number + name, and the 3 check lines.
```

## Backups (scratchpad, may be cleared)
Original workflow files before today's edits: `C:\Users\eduar\AppData\Local\Temp\claude\9d7da5965e348293\cdbbedc2-0a01-4d9b-9b2b-fb5a0b2f9164\scratchpad\wf_backup\` and `wf_backup2\`.
