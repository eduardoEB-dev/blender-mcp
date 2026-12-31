# Keychain workflow — handoff (2026-12-02)

New workflow: `G:\Blender\blender-mcp\Projects\Workflows\SVG Keychain\` (`keychain.py` + `keychain_blender.py` + `Project.md`).
Same face as the sanitizer holder, no casing. One command = build + optimize (ironing) + gates.

**Status 2026-12-02:** BushLeague v1 approved + finalized for a P1S customer → only `BushLeague Keychain P1S.3mf` kept (X2D + A1 mini deleted). For the Qwen test below, add `--printers P1S` to Prompt 2 if you want it to match (expected lines then = P1S only).

## 1. You test first (Claude-built BushLeague v1)

Files: `G:\Blender\blender-mcp\Projects\Keychain\BushLeague\v1\`
- `BushLeague Keychain X2D.3mf`, `BushLeague Keychain A1 mini.3mf` (no 0.2: thin lines max 0.2%)
- `Images\layout.png`, `preview_front.png`, `preview_angle.png`, `STL\`, `.blend`

Check in Bambu:
- [ ] 1 plate, 1 object, 5 parts (Body + Black art, Tan, Olive, Orange), right colors
- [ ] Ironing = top on the object; seam back
- [ ] No repair warnings; slices clean
- [ ] Size OK? 87.8 × 79.4 × 4.0 mm (SVG size; big for a keychain → `--height-mm 50` if you want smaller)
- [ ] Tab/hole on top center, ring fits
- [ ] Test print: thickness 4.0 stiff enough, ironing finish

Tell Claude what to change → tool fix + rerun as `v2` before Qwen.

## 2. Qwen run (after your OK)

Method = Qwen training: Claude diagnoses read-only, Qwen runs every command. One prompt at a time, each in a **NEW Qwen chat (Build mode)**. Paste back only the result lines.
Test = Qwen repeats BushLeague into `v2` (should match v1). Then new designs the same way (next `vN`).

### Prompt 1 — dry run

```
Run this now yourself. Don't write a prompt for anyone.
Folder: G:\Blender\blender-mcp\Projects\Workflows\SVG Keychain
Command (run it exactly ONCE, keep the | findstr part):
python -I keychain.py "G:\gimp-mcp\Projects\Keychain\BushLeague\Final\BushLeague" --out-dir "G:\Blender\blender-mcp\Projects\Keychain\BushLeague\v2" --name BushLeague --dry-run 2>&1 | findstr /C:"art:" /C:"keychain" /C:"thin lines" /C:"0.2 nozzle" /C:"nonmanifold" /C:"FAIL" /C:"ERROR" /C:"dry run done"
Don't read or edit any files. Report only the output lines, then stop. Compare only against the expected result in this message.
Do NOT summarize: your whole reply must be the output lines, no ✓ marks, no comments.
Expected:
art: 84.77 x 69.43 mm (scale 0.01461 mm/px, SVG size)
keychain: 87.77 x 79.43 mm, plate 3 + relief 1 = 4.0 mm
keychain hole: d 4 mm at (43.89, 75.43), tab angle 90 deg
thin lines (% of area under a 0.42 mm line): Orange 0.1%, Olive 0.2%, Tan 0.1%, Black 0.1%
0.2 nozzle: no (Olive 0.2% <= 10%)
5 lines "@@ part ... nonmanifold 0" (Body, Black art, Tan, Olive, Orange)
dry run done: ...
No FAIL, no ERROR. Anything else: report it and stop.
```

STOP → Claude checks `v2\Images\layout.png` + `preview_angle.png`, asks you (workflow step 4).

### Prompt 2 — build + optimize (only after your OK)

```
Run this now yourself. Don't write a prompt for anyone.
Folder: G:\Blender\blender-mcp\Projects\Workflows\SVG Keychain
Command (run it exactly ONCE, keep the | findstr part):
python -I keychain.py "G:\gimp-mcp\Projects\Keychain\BushLeague\Final\BushLeague" --out-dir "G:\Blender\blender-mcp\Projects\Keychain\BushLeague\v2" --name BushLeague 2>&1 | findstr /C:"nonmanifold" /C:"IRONING OK" /C:"check_3mf" /C:"WROTE" /C:"filaments:" /C:"FAIL" /C:"ERROR"
Don't read or edit any files. Report only the output lines, then stop. Compare only against the expected result in this message.
Do NOT summarize: your whole reply must be the output lines, no ✓ marks, no comments.
Expected:
5 lines "@@ part ... nonmanifold 0"
BushLeague Keychain X2D.3mf: IRONING OK, 3MF validation PASS: 5 mesh(es)
BushLeague Keychain X2D.3mf: check_3mf RESULT: PASS (0 FAIL, 0 WARN)
WROTE G:\Blender\blender-mcp\Projects\Keychain\BushLeague\v2\BushLeague Keychain X2D.3mf
BushLeague Keychain A1 mini.3mf: IRONING OK, 3MF validation PASS: 5 mesh(es)
BushLeague Keychain A1 mini.3mf: check_3mf RESULT: PASS (0 FAIL, 0 WARN)
WROTE G:\Blender\blender-mcp\Projects\Keychain\BushLeague\v2\BushLeague Keychain A1 mini.3mf
filaments: 1=Black #010100, 2=Tan #F1C589, 3=Olive #566A22, 4=Orange #B15A1D
No FAIL, no ERROR. Anything else: report it and stop.
```

Claude then verifies the files on disk (not Qwen's words) and compares v2 vs v1.

## 3. Next designs

- **ShowStoppers**: only PNGs (`G:\gimp-mcp\Projects\Keychain\ShowStoppers\Images\ShowStoppers.png`). Needs SVG Creation (`new_project.py` / `image_to_layers.py` into `ShowStoppers\Drafts`) → Final → keychain.
- **0.2 nozzle path** not yet run for real: SisterHood art dry run gave White 57.9% thin → auto YES (scratch test wrote X2D/A1 mini 0.2 copies, all PASS). A real 0.2 keychain build = good second Qwen test.

## Open items

- Size: 88 mm OK (user 2026-12-02) → default stays SVG size.
- Holder seed filament-list bug: fixed in `sanitizer_holder.py` 2026-12-02 (test build check_3mf PASS). Old holder 3MFs not rebuilt.
- AGENTS.md workflow list: add `SVG Keychain` line (done by Claude 2026-12-02).

## MTOrnament v2 — NOW (2026-12-14 10:45) — RESUME HERE
**Resume:** new chat -> read `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\Project.md` (Context + all sections). v2 replaces v1 / the "Paint From Image" section below (old, superseded).
- Blend `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\MTOrnament v2.blend` (~465 MB, headless only: `python -I hl.py "<blend>" <script> [args]` in `v2\Scripts\`). No GUI Blender needed. Never kill blender.exe by name.
- Method: 1 Tripo GLB per piece -> `import_tripo.py` -> `relief_hf.py <Piece>` (cfg `hf.json`, placement `place.json`) -> pocket in Base -> print chain (Project.md "Print chain"). Ref image scale 0.1068 mm/px (Project.md "Name ribbon").
- Pieces in Tripo file-date order: Base, Bow, School, NameRibbonBottom = DONE. NEXT: **RedRibbonSwag** (`v2\TripoFiles\RedRibbonSwag\RedRibbonSwag.glb`, image `v2\Images\Red-Ribbon-Swag.png`; sits BEHIND name ribbon + school tails in ref -> `trim` by NameRibbonBottom/School like Bow by School). Then Nutcracker, Ballerina (Ballerina-Clean.png / Ballet-Clean.png).
- Print 3MFs `v2\Print\` = USER HAND-PAINTED MASTERS (Base, Bow, School, Name Ribbon): never overwrite; rebuild -> write NEW name. After any `relief_hf.py` rebuild of a piece run `paint_from_3mf.py <Obj>_Print <its master 3MF>` (hand paint back). Adding a pocket = Base rebuild -> paint_from_3mf Base.
- Name Ribbon: user fixed colours in Bambu 2026-12-14, synced into Blender (paint_from_3mf, 100 % vert match). 0h51 PASS.
- School: SVG dancer + stars inlay built (hf.json School.inlay), thin arms accepted as-is by user. School 3MF still has OLD dancer -> re-export after text.
- Open: text 'Universe Dance School' (School) + 'Athaliah' (name ribbon) -> user picks fonts. Crown + laurels under name ribbon not in any GLB (ask user: GLB/SVG?). Slot 2 Gold not auto-silk (s55 SILK1 = slot 1 only) -> user sets Silk Gold in Bambu. Base 3MF only at the very END (all pockets). 'Bow trimmed' 3MF re-export (old paint).
- Renders: `MTOrnament\Renders\<date>_<topic>\` (latest `2026-12-14_name-ribbon\asm_*`).
- Note: `Active.md` still points to v1 blend + `Keychain\Project.md` (only change on user "switch to").

## MTOrnament v1 — Paint From Image (2026-12-07, SUPERSEDED by v2 above)
**Resume:** new chat → read this section + `G:\Blender\blender-mcp\Projects\Workflows\Paint From Image\SPEC.md`. Ask user for Qwen's Phase 4 paste.
- Reset: old SVG-generator ornament dropped. New = Tripo mesh `MT Ornament` in `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\MTOrnament Keychain.blend` (reduced 0.1 by Qwen: 247,614 tris, 6 MB; full res `G:\Blender\blender-mcp\Projects\Keychain\FullRes\MT_Ornament_fullres.stl`).
- Goal: Bambu paint (per-triangle paint_color) from source image `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Images\Ornament.jpg`, sharp borders, X2D only, 6 filaments (Gold, RoyalBlue, Red, Black, White, Beige). Back flattened + one colour (Gold), printed back on bed, keep size 139.8 x 150 x 18.2. Guided region-by-region fixes if auto is wrong.
- Qwen builds it in `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Work\paint_dev\` (Workflows\ is NTFS write-denied for the Codex/Qwen sandbox). User copies into `Workflows\Paint From Image\` at the end. Test outputs `...\Work\paint_test\`.
- Phases: 1 prep PASS (cut y=3.6, non-manifold 0, overhang 1060 mm2). 2 labels PASS after 3 tries (bg 26%, beige box 130,360,260,470). 3 align PASS IoU 0.9519 (scale x/y 0.1492/0.1475 mm/px, Tripo 1.1% stretch). Labels then regressed (rerun without --beige-box → beige 7%).
- Phase 4a/4b PASS per Qwen (beige 0.76%, IoU 0.9519, readback 234182 tris match; paint_color fixed to Bambu hex-nibble encoding: Gold "4", Blue "8", Red "c", Black "1c", White "2c", Beige "3c" = correct). BUT `...\Work\paint_test\MTOrnament_paint_test X2D.3mf` hangs Bambu on open. Diagnosed: (1) object id=1 has `<components><component objectid="1"/>` + `<mesh>` = self-reference loop; (2) build item transform degenerate (`0 -0.329969 0 45.25 0.329969 0 0 0 0 100.75 128 0`, zero row, scale 0.33); (3) model_settings.config same bad transform, missing instance_id/identify_id/name/extruder metadata.
- **Pivot (2026-12-08): auto-paint abandoned → user hand-paints in Bambu + Claude paints regions by script.** Qwen out of loop for now.
- Work dir `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Work\paint_test\`:
  - **Main (user's)**: `MTOrnament_paint_test X2D.3mf` (Bambu-saved; mesh in `3D/Objects/object_1.model`, tri order == `mesh.npz` F, 234182 tris).
  - **Copy (Claude's)**: `MTOrnament_paint_test X2D_black_copy.3mf`. Flow: user paints main while Claude paints copy → user checks/fixes copy, saves → Claude merges copy→main → copies main over copy. Never make other copies.
  - Backups: `.user_2303.bak`, `.pre_black.bak`, `.pre_nc.bak`, `.pre_ath.bak` (.3mf).
- User filament order (Bambu codes): 1 Gold "4"/none, 2 Blue "8", 3 Black "0C", 4 Red "1C", 5 White "2C", 6 Beige "3C" (user's beige #F7E6DE looks white on screen; told to set #F7C99B for display).
- Tools in `...\Work\paint_dev\`: `sel_raised.py` (raised letters in image box; seed labels, block labels; env PANEL=label for panel z), `apply_paint.py <3mf> <sel.npy> <code>` (in place), `merge3.py` (3-way per-tri merge). Selections saved as `paint_test\sel_*.npy`. Image px↔mesh via `align.json` (labels.png: 1 Gold 2 Blue 3 Red 4 Black 5 White 6 Beige). Preview renders in `G:\Blender\blender-mcp\Projects\Keychain\Renders\2026-12-07_mtornament-paint\` — always check own preview before writing.
- Lessons: letters grow from seed tris by height above panel + block gold-labelled up tris + drop comps <20 seeds; low letter-base walls get missed → grow 8 rings to non-flat tris; curved ribbon (Athaliah) needs local ribbon z (kNN of blue flat tris) + keep within 0.6 mm of core + hole fill (>=2 sel neighbours). Wider boxes leak into neighbours (ballerina skirt) → trim by image px.
- **Done (in main):** Universe Dance School blue + banner panel white + fillets white; My Third + 2026 black; Nutcracker word blue; Athaliah white (merged 01:2x 2026-12-08, Athaliah box only; user's main edits elsewhere kept). User hand-painted nutcracker figure (in progress) + bg.
- **Next (resume):** user said Athaliah "not perfect yet, still needs work" → ask what's left. Then remaining regions one by one as user directs (ballerina, bow, ribbons, crown/laurels, snowflakes, frame, back Gold). Final: Gold back/bed check, export check, update `G:\Blender\blender-mcp\Projects\Keychain\Project.md`.
- Earlier Qwen pipeline fixes (kept for later): paint_code state 3 = "0C" (was "c"), decoder fix, `_fix_walls_speckles` in auto; Bambu warns "3mf not from Bambu Lab" on our seed 3MF (no Bambu metadata → filament colours ignored).
- Qwen habits seen: says "looks correct" on wrong previews (always check images myself / use numeric gates); worked around sandbox (temp + copy) → told to STOP instead; claims log writes it didn't do. New chat per phase: prompts must be self-contained (SPEC path, build folder, work dir, sandbox rule).
- Belt fix on old generator build (notches at belt ends) = moot after reset unless the user brings it back.
