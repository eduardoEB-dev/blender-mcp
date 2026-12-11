# Sanitizer Holder: Qwen training handoff (2026-12-01, updated after fit test + scoops)

Next session: read this file, `Project.md` here, and the workflow doc
`G:\Blender\blender-mcp\Projects\Workflows\SVG Sanitizer Holder\Project.md` (rules 1-10, steps 1-11).
Method = memory `qwen-training-method`: Claude only reads, checks and writes prompts. Qwen does every write.
One prompt at a time. The user runs each prompt in a NEW Qwen chat (Build mode) and pastes the lines back.

## >>> PAUSED 2026-12-02: user test-printing biscuit versions. Come back after the print test. <<<
- Pins -> biscuits on all 3 (by Claude): `<Name>4\<release names>.3mf`, 8 files (GreenMonster + Providence: A1 mini, X2D;
  SisterHood: A1 mini, X2D, A1 mini 0.2 nozzle, X2D 0.2 nozzle). All `RESULT: PASS`, face ironing kept, casing supports off.
- Per holder: 4 pin holes filled; 2 slots 26.4x2.4 along old pin pairs (casing x +-17), 2.4 deep face / 3.0 casing;
  2 biscuits 26x5x2 on plate 2 (casing colour). Glue gap 0.2/side, 0.4 depth. Biscuits lock sideways only: align casing open end to face edge when gluing.
- Script: `Workflows\SVG Sanitizer Holderiscuitsun.py` (+ `bisc.py`), then `split_objects.py` + `optimize.py run --override "<casing id>:enable_support=0"`.
  `sanitizer_holder.py` still cuts pins (not patched).
- `Final\` NOT updated yet (still pin versions); 0.2 nozzle SisterHood files exist in Final (pin version).
- **On return, ask user:** biscuit fit (tight/loose/glue gap), slot bridges clean, alignment OK? Then: promote v4 -> `Final\` (re-run release_holder?),
  and whether to patch `sanitizer_holder.py` to cut biscuits natively (Qwen training method: Claude writes prompts, Qwen edits).

## Session 2 (2026-12-01, later): fit test done, finger scoops added
- **Fit test was SisterHood v2 casing (NO ribs, original Minnie fit)**, not Providence. Result: no supports needed;
  bottle pops in hard and is hard to get out. -> ribs not needed (`--grip 0` default stays), Providence v2 (grip 0.5) never printed.
- **New: finger scoops** (`--scoop`, default **2.0** mm, 0 = off, max 2.5). User design: r7 groove along the inner top
  (back) edge of each arm, straight out the open end, end flared with a 1.5 mm round (no sharp corner). Fingers spread the
  arms, thumb pushes the bottle out through the thumb hole. 4 probes per arm (cut / arm left / round end / outer wall).
- **Casing supports off** (per-object support metadata removed; project setting was already off).
- Installed via `G:\gimp-mcp\Scripts\patch_holder_v3.py` (Qwen fetched copies to `Patch_v3`, patched, user installed, Qwen deleted copies).
  Workflow doc updated (rule 5, model table, step 8, args, notes).
- **SisterHood v3 built by Qwen** (same args as v2 + default scoop): `SisterHood\v3\SisterHood_v3 Sanitizer Holder.3mf`,
  28 probes OK, validation PASS 6 meshes, no supports. Claude verified files read-only (casing STL identical to scratch test).
  Qwen's paste dropped one probe line (`casing pin3 hole`); tool dies on any FAIL, so it passed. Verify from files when a paste looks short.

## Session 3b (2026-12-01, late): ALL 3 RELEASED
- Renders: `G:\gimp-mcp\Scripts\prep_holder_render.py "<Name>\vN" --theme <t> [--bottle dome|classic] [--out sub] --apply`
  -> `SanitizerHolder\Ad Images\<Name>\` render_views/pair.blend + specs; then Qwen `run_blend.py` -> `Views\` (6 shots) + `Pair\` (pair_hero = front+back).
  Bottle **dome** (default going forward: black 33x21.5x20 dome cap from user ruler photos in `SanitizerHolder\Images`, floats 5 mm) used on
  GreenMonster only; SisterHood + Providence = classic flat gold cap (user OK). layer_lines 0 (face prints flat, ironed).
- Release: `G:\gimp-mcp\Scripts\release_holder.py <Name> "<Title>" --apply` (description + clean_3mf X2D/A1 mini, pair hero first, 7 pics)
  -> `SanitizerHolder\Final\<Name>\<Title> X2D|A1 mini.3mf`. `release_audit.py` is cup-only (don't run); Claude verified files read-only.
- Titles: Sisterhood Crest / Big Letter P / Green Holiday Grump + " Hand Sanitizer Holder Keychain". All DISCREPANCIES none, 7 pics, ironing kept.
- User considered cap up (Minnie style) then kept cap down as built. Tools tested on scratch via env `SH_TEST_ROOT`.
- **Left:** log rows in workflow docs (user adds; Qwen/Claude can't write there), this folder's `Project.md` Current/Next still says v2.

## Session 3 (2026-12-01, night): scoop test PASSED, all 3 v3 optimized
- Scoop print OK -> `--scoop 2` stays default. Built Providence v3 (v2 args minus `--grip`) + GreenMonster v3 (Qwen; Claude
  matched scratch builds by sorted triangle sets). Colors: SisterHood = 3 (ivory dropped; user saved over build 3MF, then
  `cp` -> `- Colors.3mf`), Providence = build colors as-is (`cp`), GreenMonster = Save As in Bambu (body now white, filament 4).
- `holder_optimize.py --apply` done for all 3 (Qwen). Verified from files: Face ironing top, Casing none, supports 0, X2D + A1mini.
  Ids: SisterHood face 6/casing 8, Providence 5/7, GreenMonster 6/8.
- **Next:** Renders (`G:\gimp-mcp\Projects\Workflow\Renders\Render_Workflow.md`, no Qwen prompts yet) on each `- Optimized.3mf`;
  then workflow-doc log rows + this folder's `Project.md` Current/Next (via Qwen patch flow; Project.md is still stale at v2).

## Where we stopped (session 2, superseded by session 3 above)
- **Waiting on the user:** set colors in Bambu -> save `SisterHood_v3 Sanitizer Holder - Colors.3mf` in `SisterHood\v3`,
  slice plate 2 (confirm no supports), reprint the casing.
- User checks: fingertips fit the scoops / arms spread enough / thumb pushes bottle out / still holds when shaken cap down.

## Next steps
1. **Scoop result**: good -> rebuild Providence + GreenMonster as v3 with scoops (user said wait for the print first).
   Too shallow/deep -> `--scoop` 1.5..2.5 in a new vN. Providence v3: same args as v2 but **drop `--grip 0.5`**
   (see `Providence\v2\Work\build.json`). GreenMonster v3: from `GreenMonster\v2\Work\build.json`, `--name GreenMonster_v3`.
   Get expected lines by a scratch build first (`--out-dir <scratchpad>`), never into a real folder.
2. **Body color STOP (user, per design):** the user sets colors in Bambu and saves `<Name>_vN Sanitizer Holder - Colors.3mf` in that `vN` folder.
3. **Optimize (Qwen):** `holder_optimize.py`, dry run first, then `--apply` (template below). All 3 current designs have <= 4 filaments,
   so each gets X2D + A1mini. Bambu renumbers objects on save, so take the FACE/CASING object ids from the dry run output, not from older runs.
4. **Renders:** `G:\gimp-mcp\Projects\Workflow\Renders\Render_Workflow.md` on the `- Optimized.3mf`. Read that doc first; no Qwen prompts written for it yet.
5. **Log** a row in the workflow doc + update `Project.md` Current part / Next.

## Current builds (all 2 plates, validated)
| Design | Folder | Face | Notes |
|---|---|---|---|
| Providence | `Providence\v2` | 63×97×5.8, full-width flat base (`--base --base-width 63`), cap down, grip 0.5 | Not printed; superseded plan = v3 without grip, with scoops. v0 = cap-left dry run, v1 = base dry run. Small notch where the upper serif meets the base (user didn't ask to fill it) |
| SisterHood | `SisterHood\v3` | 63×87.75, cap inset 10, 4 filaments, scoop 2.0, no supports | **Current.** v2 casing = the fit test print (no ribs). 20.6 mm² casing corners show (user didn't pick `--base`). v1 = old one-plate build |
| GreenMonster | `GreenMonster\v1`, `\v2` | v1 71×78 (36.9 mm²), v2 88×95 (cap inset 4, 0 mm²) | Rebuilt from `SVGs Drafts\Grinch_v1` with `--keep-main 25`. Body is black (user said leave it, recolor in Bambu) |

## User rules learned this session (also in workflow doc / memory)
- 3MF = 2 plates: Face (multi-color) on plate 1, Casing (one color) on plate 2.
- Versions: `<Name>\vN` + `--name <Name>_vN --out-dir ...`. Never `<Name>_X` sibling folders. Never overwrite.
- Names: **Green Monster**, never Grinch, in outputs.
- `--base` only for art narrower than the casing (case by case). `--grip` opt-in and NOT needed (fit test). `--scoop 2` on by default. Casing: no supports.
- Stages: Build -> STOP body color -> Optimize (ironing `top`, X2D + A1mini if <= 4 colors, else X2D only) -> Renders.

## Prompt template (keep all of it; Qwen needed every line)
```
Run this now yourself. Don't write a prompt for anyone.

Run from folder: <folder>

<one command, full paths> 2>&1 | findstr /B "<line starts> ERROR Traceback"

Make exactly ONE tool call: this command, with the "| findstr" part exactly as written. No test run first, no second run after, even if the output looks wrong. Don't read or edit any files. Do NOT summarize: your whole reply must be the output lines, copied character for character (full lines, no "...", no ✓ marks, no comments). Then stop. Compare only against the expected result in this message.

Expected (N lines):
<exact lines>

Anything else: report it and stop. Never close or kill any program.
```
- Qwen mistakes seen: it summarized with ✓ marks (twice) and ran an `--apply` twice (the hash guard refused the 2nd run). The "exactly ONE tool call" and
  "Do NOT summarize" lines fixed both. If output still looks off, check the files directly (read-only) before the next prompt.
- `findstr /B` needs the line to start with the word. The tool's `plate N:` lines start with 2 spaces, so use findstr without `/B` for build runs
  (see the build prompts: `findstr "set: casing: face: @@ product plate validation filaments: wrote WARN ERROR FAIL Traceback"`).
- Get the expected lines by dry-running the tool into the scratchpad (`--out-dir <scratch>`) first. Never into a real folder.

## Optimize prompt (fill in <Name>_vN, folder, ids, filament count)
Dry run, then the same command with `--apply`:
```
Run from folder: G:\Blender\blender-mcp\Projects\Workflows\SVG Sanitizer Holder
python -I holder_optimize.py "G:\Blender\blender-mcp\Projects\SanitizerHolder\<Name>\vN\<Name>_vN Sanitizer Holder - Colors.3mf" 2>&1 | findstr "FACE CASING FILAMENTS IRONING validation WROTE A1MINI plate DRY REFUSED ERROR Traceback"
```
Dry expected: `FACE object <id>: ironing_type top` / `CASING object <id>: untouched` / `FILAMENTS <n>: X2D + A1mini` / `DRY OK. Add --apply to write.`
Apply expected: `IRONING OK <Name>_vN Sanitizer Holder - Optimized.3mf`, `3MF validation PASS: <k> mesh(es)`, `WROTE ...- Optimized.3mf`,
2 `plate` lines (A1mini re-grid), `IRONING OK ... - Optimized A1mini.3mf`, `3MF validation PASS`, `WROTE ...- Optimized A1mini.3mf`.
k = face parts + 1 (Providence 5, SisterHood 6, GreenMonster 6).

## Changing workflow files (Claude never edits them)
1. Write + test a hash-guarded patch script in `G:\gimp-mcp\Scripts\` (dry by default, `--apply`, rejects unknown args, refuses workflow paths).
   Test on scratch copies only. Write generator/test scripts with the Write tool: Git Bash heredocs drop `\\` backslashes.
2. Qwen: `wf_fetch.py --why "<reason, no copy/move/del/ren words>" "<...\SanitizerHolder\Patch_x>" "<workflow file>"`, then the patch `--apply` on the copy.
3. The user installs with `! cp ... && sha256sum ...`.
4. Qwen: `delete_patch_copies.py "<Patch_x>" "<workflow folder>" --apply` (add `--allow-old <sha12>` for a superseded copy).

Current hashes (sha256[:12], after patch_holder_v3): `sanitizer_holder.py 6ae357fd15cf`, `holder_blender.py e669c7789867`,
`holder_optimize.py 1f14779f2637`, workflow `Project.md adb1a7935921`, this folder's `Project.md 47e922916918`.

## Helper scripts in G:\gimp-mcp\Scripts (all dry by default, `--apply` to act)
| Script | Does |
|---|---|
| `move_to_version.py "<run folder>" "<design>\vN" [--make-parent]` | moves a whole run folder into a version folder |
| `root_run_to_version.py "<design>" vN` | moves loose root run files (Images/STL/Work/3mf/blend/blend1) into vN |
| `delete_dry_run.py "<folder>"` | deletes a folder only if it holds dry-run files only (no 3MF/.blend) |
| `delete_patch_copies.py "<patch folder>" "<workflow folder>" [--allow-old sha]` | deletes installed patch copies |
| `delete_superseded.py "<old design>" "<new design>"` | deletes an old design folder once every vN has a validated replacement 3MF |
| `wf_fetch.py` | copies workflow files out to a project folder (the only way to get a copy to patch) |
