# Sanitizer Holder handoff

## ▶ NEXT JOBS (user OK 2026-12-27): START HERE
One group per chat. Tick a box when its files are written + checked, then stop and tell the user to open a new chat for the next one.

### Job A: X2D nozzles in the released files (first, all files in one go)
- [x] **DONE 2026-12-28** (user OK'd the split): 29 `Final\` + 27 working files written with `Workflows\SVG Sanitizer Holder\nozzle_split.py`. All 56 slice clean, only nozzle map + flush changed vs `_old\Before Nozzle Split\`. Casing color always stays on main (new rule). `holder_optimize.py` now uses the same module. Ya Comio not touched (not released). Not print tested. Rest of this block = history.
- All `Final\*\*X2D*.3mf` (29 files) + the matching X2D `- Optimized.3mf` working files (list = `_old\Before Thin Face\` folders). Not A1 / A1 mini / P1S / P2S.
- Now: `filament_map_mode` "Auto For Flush", so Bambu can put black on the aux (Bowden) nozzle = rough, stringy black (likely cause, Ya Comio v3 print).
- Rule, already coded in `Workflows\SVG Sanitizer Holder\holder_optimize.py`: `nozzle_groups` (<= 4 colors all main; more -> smallest non-dark colors on aux, max 4 per nozzle), `flush` (dark > light volumes), `set_plate_maps` (every plate = Manual + maps). That file runs on import (reads argv), so move the functions into a small module both can use, or copy them into a new in-place script like `thin_holder.py`.
- More than 4 colors: Blue Girl 5, Christmas Beagle 5, Red Girl 6, Festive Blue Monster 7, Monster 8 (0.4 + 0.2 nozzle). Show the user the main / aux split of these.
- Watch: Dumpling v1 X2D and Big Letter P X2D have their own flush numbers (not flat 280); never lower a value that is already higher. 0.2 nozzle files have `flush_multiplier` 0.6 / 1. Painted colors (Dumpling v1) count too.
- Backup `_old\Before Nozzle Split\`, `check_3mf.py --slice` on every file, compare with backup: only filament map + flush may change.

### Job B: listing pictures of the thin holders (one group per chat)
- [x] 1. Dumpling v1, v2, v3: **DONE 2026-12-28**, 13 files, only pictures / previews changed, all slice clean. Backup `Final\Dumpling\_old\Before Thin Pictures\`
- [x] 2. Valentines - Dumplings v1 (Sweetheart), v2 (Be Mine), v3 (Heart Hug): **DONE 2026-12-28**, 12 files, only pictures / previews changed, all slice clean. Backup `Final\Valentines - Dumplings\_old\Before Thin Pictures\`. No `casing_v2\` folder here: old scenes = `Ad Images\Valentines - Dumplings\vN\`. The "Extract all to print" zips not rebuilt
- [x] 3. Religion v1 (Jesus), v2 (Faith Cross), v3 (Guardian Angel): **DONE 2026-12-28**, 12 files, only pictures / previews changed, all slice clean. Backup `Final\Religion\_old\Before Thin Pictures\`. Old scenes = `Ad Images\Religion\vN\` (no `casing_v2\`). The 4 Jesus "Extract All To Print" zips not rebuilt (still thick face)
- [x] 4. VirginMary v1 (Floral), v2 (Guadalupe), v3 (Heart): **DONE 2026-12-28**, 12 files, only pictures / previews changed, all slice clean. Backup `Final\VirginMary\_old\Before Thin Pictures\`. Old scenes = `Ad Images\VirginMary\vN\` (no `casing_v2\`). The 4 "Extract all to Print" zips not rebuilt (still thick face)
- [x] 5. Girls: BlueGirl v1, GreenGirl v1, RedGirl v1: **DONE 2026-12-28**, 4 files (Green also A1 mini), only pictures / previews changed, all slice clean. Backups `Final\<Girl>\_old\Before Thin Pictures\`. Old scenes = `Ad Images\<Girl>\casing_v2\`. Blue front view: 2 tiny casing corners show under the cheeks (user OK). `Ad Images\GirlsSet` + `PowerGirls` trio pictures not redone (still thick face)
- [x] 6. Christmas A: Snowman v3, Snoopy v1, GingerbreadGirl v2: **DONE 2026-12-28**, 7 files (Snowman X2D + A1 mini, Snoopy X2D, Gingerbread X2D + A1 mini + A1 + P1S), only pictures / previews changed, all slice clean. Backups `Final\<Design>\_old\Before Thin Pictures\`. Old scenes = `Ad Images\<Design>\casing_v2\`. The 2 Snowman files had no plate previews before: added
- [x] 7. Christmas B: GreenMonster v6 (released as v7), Stitch v1, Stitch v3: **DONE 2026-12-28**, 6 files (Green Monster X2D + X2D 0.2 + A1 mini, Monster X2D + X2D 0.2, Festive Blue Monster X2D), only pictures / previews changed, all slice clean. Backups `Final\GreenMonster\_old\Before Thin Pictures\`, `Final\Stitch\_old\Before Thin Pictures\`. Old scenes = `Ad Images\GreenMonster\casing_v2\`, `Ad Images\Stitch\v1\casing_v2\`, Stitch v3 = `Ad Images\Stitch\casing_v2\` (new in `Stitch\v3\thin\`). Green Monster A1 mini + X2D 0.4 had no pictures: added with new `embed_pictures.py --add` (user OK). Still open in those 2: title "GreenMonster_v6 Sanitizer Holder", no designer / description (ask user)
- [ ] 8. Teams: Robstown v3, SV v1, SisterHood v3, Providence v6 (special: cross on the casing, own render folder `Final\Providence\Renders`, 3 pictures not 7)
- **How (worked for group 1), scripts in `Workflows\SVG Sanitizer Holder\`:**
  1. `python -I thin_scene.py "<Final X2D .3mf>" "<Ad Images\..\casing_v2>" "<Ad Images\..\thin>"` = scenes + specs from the finished 3MF (this solves the trap below); must say same colors + grooves line up.
  2. `G:\gimp-mcp\Projects\Workflow\Renders\run_blend.py <thin>\render_views.blend <3mf> <thin>\Views --spec <thin>\spec_views.json --test` (same for pair -> `Pair`; **absolute paths only**, relative ones make Blender write to `C:\`), show user, then without `--test`.
  3. `python -I embed_pictures.py "<thin>" "<Final .3mf>" ... [--dry]` = pictures, cover, thumbnails, plate previews (drawn by Bambu's command line), backup, compare, slice check.
- Goal per design: re-render Views + Pair with the thin face into `Ad Images\<Design>[\vN]\thin\`, same theme / bottle / camera as the current pictures (read the old spec_*.json), then put them in every `Final\` 3MF of that design (all printers), incl. cover, thumbnails and plate previews (plate 2 still shows the old biscuits).
- **Trap:** `prep_holder_render.py` reads the build `.blend`, and those are still THICK (only the 3MFs were converted; the script stops with PAINT ERROR on painted faces). So take the geometry from the converted 3MF, or rebuild the blend thin. Never change the released 3MF meshes to match a rebuild.
- Current pictures: newest of `Ad Images\<Design>[\vN]\casing_v2\` or `\vN\`. Those folders hold ready scenes (`render_views.blend`, `render_pair.blend`, spec_*.json): swapping the thin face + casing into them may be the shortest way (idea, not tried).
- Test render first, show the user, then finals. Steps: `Render_Workflow.md`. Combined group pictures = user does them with Codex.
- Embed check: compare with a backup, only pictures / previews may change.

## ▶ THIN FACE LIVE IN ALL HOLDERS, 2026-12-27
**State:** Ya Comio v5 print = "worked amazing". Thin face + V bars is the workflow default AND in every released file.
- Face 5.8 -> 3.4 (plate 2.2, black/outline 1.2, others 0.8, relief <= 0.6 kept), loop full thickness, 2 square bars 5x2x2 in V grooves, **no spares** (user noticed 4). Big Letter P: 1 bar 10 long (only room for one groove).
- Done with `Workflows\SVG Sanitizer Holder\thin_holder.py`: 79 files in `Final\` + Ya Comio P1S / A1 mini print files + 80 `- Optimized` working files. Originals: `_old\Before Thin Face\` next to each. All 81 print files sliced clean in Bambu; compared to backups: only meshes, part settings, listing text changed.
- Old casings / faces do not mix with new ones (slots vs grooves).
- Defaults changed in `sanitizer_holder.py`, `holder_optimize.py` (auto X2D nozzle grouping + flush), `release_holder.py` (listing text), docs. Previous scripts: workflow `_old\`.
**Next:** Job B (listing pictures) above, one group per chat. Job A done 2026-12-28.
Older faults, not from this: check_3mf FAIL on Big Letter P X2D (tower off bed), Sisterhood X2D (filament map lists), Monster X2D (old gcode).

## Casing v2 live in all holders, 2026-12-25
**State:** Casing v2 "Wave" test print PASSED on X2D ("worked perfectly"). User OK'd switching tools + updating every release (no Dumpling test; user prints SV itself, nothing waits on it).
- Tools: `sanitizer_holder.py` builds with v2 (`--scoop` default 0, refused if > 0); `smooth_step.py` refuses v2; new `swap_casing.py`.
- 3MFs: all 37 in `Final\` + 34 working files (`- Optimized`, Stitch 0.2) of the released versions swapped. Same slots/pins, face untouched, validate + slice check OK. Originals: `_old\Before Casing v2\` next to each file.
- Pictures: DONE, re-rendered to `Ad Images\<Design>[\vN]\casing_v2\`, embedded into `Final\` 3MFs (+ plate previews). Every file verified against its backup: only casing + pictures changed.
- Older faults, NOT from the swap, still open: check_3mf FAIL on Big Letter P X2D (prime tower off bed), Sisterhood X2D (filament map lists), Monster X2D (old gcode template). Green Monster A1 mini + X2D 0.4 never had listing pictures (added 2026-12-28).
- **Next:** user prints SV X2D; fix the 3 older faults only if user OKs.

**User decisions**
- v1 (`Workflows\SVG Sanitizer Holder\casing_template.stl`) = someone else's: leave alone. Measuring it OK; no copying, cutting, tracing or booleans of its mesh.
- Style C "Wave" (A Soft, B Facet kept in `v2\Options\`). Printers: all 5.
- Mouth: keep v1 size + the inside slope. Smaller lips were tested before, did not work: don't re-propose 0.4 lip. Original without slope was far too hard to pull out.

**Files:** `casing_v2.py` (dimensions at top; run `python -I casing_v2.py --out .`), `casing_v2_blender.py`, `make_test_3mf.py` (never overwrites), `casing_v2.stl/.json/.blend`, `Test 3MF\Casing v2 Test <X2D|A1mini|A1|P1S|P2S>.3mf`, `Renders\2026-12-25_casing-v2\`

**Fit numbers:** cavity 42.0 x 24.6, end wall y 23.5; mouth ellipse `MOUTH_W/D` 40.4 x 23.2 (bigger = easier); slope `MOUTH_RAMP` 4.2 from y -18.3; scoops 2.0 built in; plate 5.19 at x +-17; min wall 1.66.
Closed-end corners roomier than v1 (up to ~1.8): suspect these first if it seesaws.

**Checks done:** 0 non-manifold, validate_3mf + slice_check + check_3mf PASS on all 5, `bisc.py` 26 mm slots cut clean.
Keep cavity stations >= 3 mm apart for |y| < 14, else `bisc.py` takes small cavity facets for pin holes and fails.

---
# OLD (2026-12-01/02, history)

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
