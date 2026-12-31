# 3MF Print Optimize: agent steps

> **Rule (all agents):** when asking the user to open, check or look at any file (3MF, render, image, folder), give its FULL absolute path (e.g. `G:\...\Name X2D.3mf`), never a bare file name. One full path per file.

You get one or more Bambu Studio `.3mf` files and usually a target printer. Make a **new** optimized 3mf for each one.
Follow the steps in order. The scripts do the work: you run them, ask the user the questions they print, and report the results.

- **Step runner (start here):** one run per source file: `python -I "<W>\step.py" init "<src.3mf>" --design <Name> --printers X2D,A1mini`, then follow each card (`next` / `run` / `approve`). It runs `plan` for every printer, works out rotate / spacing / Cooler Cup answers itself, asks you only what is left, then runs + gates every printer. State `<src folder>\StepRuns\Opt_<src>_vN\`. The steps below explain what it does.
- `W` = the full path of the folder this file is in.
- Run every script as `python -I "<W>\<script>.py" ...` with full quoted paths. This works in PowerShell and bash.
- This is not Blender work. Ignore `Active.md` and the repo's "Session start" rules. Do not open Blender.
- The user dictates, so expect garbled words: "X3D" = X2D, "A1 many" = A1mini, "brim line" may mean seam. Say how you read it.

## 0. Read the request
The user's message holds everything, in any order and on any line. Find all three before doing anything else:
- **Files:** every path ending in `.3mf` (relative paths start from your working folder).
- **Printer:** X2D / A1mini / A1 / P1S / P2S, even if misspelled ("a1 many" = A1mini, "x3d" = X2D).
- **Extras:** output name ("save as _x2d_optimized"), use ("functional"), nozzle.
- **Keyword "SAME LAYOUT" (user rule, 2026-12-09):** the plates already fit this printer. Put `--same-layout` in the init args: `--args="--nozzle 0.2 --same-layout"`. Never offer, ask about or use `--repack`. Plates that don't fit then = you opened the **wrong file**: the runner prints `STOP ... WRONG FILE` with the files already laid out for that printer. Show the user that list, ask which one, start a new `init` on it.
- Same `WRONG FILE` stop without the keyword when the source's folder already has a file for that printer.
- User gives an `_optimized.3mf`: init on its source file (same name without `_<printer>_optimized`; the runner prints the path).

The workflow folder path in the message is just this folder; it is not the task. Only ask for a file or printer if the message really has none.

## NEVER
1. Never edit `project_settings.config`, `model_settings.config` or `3dmodel.model` yourself (no zipfile, no hand-written Python). Only the scripts below change a 3mf.
2. Never change a printer by renaming fields, and never blank or delete gcode. Only `convert_printer.py` (run by `optimize.py`) switches printers.
3. Never overwrite the source file.
4. Never say a file is ready unless `check_3mf.py` printed `RESULT: PASS`. If it says FAIL, say so.
5. Never rotate, turn over, move, re-space or cut parts without the user's yes (the QUESTIONS step). Two standing yeses from the user, so never ask them: rotate art to the front, and re-space touching or close parts (see step 2).
6. Never run `optimize.py run` in the same turn as `plan` when plan printed questions. Ask first, then wait. **Exception: Cooler Cups only** (file name has "Cooler Cup"; never can openers, keychains or anything else). Support (ON/OFF) and use questions are already answered (step 2: supports OFF, functional), so the plan's `STOP HERE` doesn't apply to them. Add the overrides and run in the same turn. Stop only if the plan asks something else (`does not fit`, `AMS holds 4`, `no template`).
7. Never fetch web pages or URLs, and never read or edit the workflow's own `.py` files. Just run them.
8. Never report a run_log row or say "done" for a run unless you saw its `RESULT:` line and the output file exists. Copy the printer and nozzle from the `check_3mf.py` output, not from memory.
9. Never ask the user to switch the printer in Bambu Studio. `optimize.py run --printer <P>` does the switch, from any source printer.

## Printers

| Say | `--printer` | Bed (mm) | Notes |
|---|---|---|---|
| X2D | `X2D` | 256 x 256 x 261 | dual nozzle; user has dual AMS (8 slots) |
| A1 mini | `A1mini` | 180 x 180 x 180 | bed slinger: brims 8; AMS lite = max 4 colours per plate |
| A1 | `A1` | 256 x 256 x 256 | bed slinger; AMS lite = max 4 colours per plate |
| P1S | `P1S` | 256 x 256 x 250 | Front-left exclusion zone |
| P2S | `P2S` | 256 x 256 x 256 | |

- Nozzle: keep the source file's nozzle unless the user names one. A 0.2 nozzle file stays 0.2 (fine text/detail). Small letters/text = 0.2 nozzle: pass `--nozzle 0.2`. **Thin lines (outlines, small text under ~0.5 mm) on a 0.4 file: SUGGEST a 0.2 nozzle version to the user** (user rule, 2026-12-02: SisterHood P outline printed as dashes at 0.4, solid at 0.2). Save it as a new file `<src name> 0.2 nozzle.3mf`; keep the 0.4 file.
- 0.2 nozzle: max layer height is 0.14. Bambu error "line width is too small or the layer height is too large" = leftover 0.16 layer from a 0.4 run. Fix = run `optimize.py` with `--nozzle 0.2` (it sets 0.12). Never hand-edit. PETG on 0.2 has no template slot: ASK the user. Details: `reference\rules_and_facts.md` → "0.2 nozzle files".
- **Thin lines gate (user rule 2026-12-11, RolledOrBowled keychain: 0.2 mm brown lines broke up on a 0.4 nozzle).** `check_3mf` measures every colour vs one extrusion line (nozzle x 1.05) and prints `WARN THIN obj .. filament ..`. Over 10% = ASK the user, never fix on your own: (a) make the lines thicker in the art (keychain `--thicken <Color>=0.3`), or (b) print with a 0.2 nozzle (recommend it; no 0.2 template for that printer = say so). 5-10% = tell the user the same choice. User decides. Same check runs in keychain, sanitizer holder, can opener builds (`THIN` lines).
- **Plate = Supertack ALWAYS, every printer, every file (user rule, 2026-12-26). Never Textured PEI.** Templates are set to it; `check_3mf` FAILs on Textured. PLA Silk can't print on Supertack: ASK the user, never switch the plate yourself.
- X2D aux (side) fans: always OFF (script does it). Turn on only if user says needed. `check_3mf` WARN `X2D aux fan ON` = ask user.
- Templates exist for X2D 0.4/0.2, A1mini 0.4/0.2, A1 0.4, P1S 0.4, P2S 0.4. If the script says `no template`, ASK the user for a 3mf saved in Bambu Studio on that printer/nozzle, then run the `make_template.py` line it prints.
- No printer given and the file is already on the printer you need: still use `--printer` with the file's own printer.

## Steps

### 1. PLAN each file (read-only)
```
python -I "<W>\optimize.py" plan "<src.3mf>" --printer X2D [--nozzle 0.2] [--use functional|decorative]
```
Pass `--use` only if the user already said what the part is for. Read the whole output. It ends with **QUESTIONS** and a **NEXT** command line.

### 2. ASK (one message, then STOP)
- Put the QUESTIONS from **all** files into **one** message to the user. Number them and keep the script's wording short.
- Write the questions in your visible reply, not only in your thinking. The user cannot see your thinking.
- If a question tool is cancelled, denied or missing, write the questions as plain text and end your turn. **Never continue on assumptions**: a wrong guess (e.g. decorative for a cup) ruins the print.
- Never take answers from anywhere else (old plans, run logs, other files). Only the user answers.
- Skip any question the user's request already answers (e.g. they said "functional" or "rotate them").
- Use is a cup, mug, tumbler, holder, toy or anything handled: suggest FUNCTIONAL. A figure or ornament: suggest DECORATIVE.
- **Cooler Cups (any file with "Cooler Cup" in its name): never ask these two, the answers are fixed.** Use is always FUNCTIONAL (holds a soda can). Supports are always OFF on every part: add `--override "<id>:enable_support=0"` for each object the plan lists with `enable_support=1`, all in **one** `--override` joined with `;` (several `--override` flags lose all but the last). Object ids come from **this** file's plan, never an older file.
  - **Supports-OFF is a Cooler Cup rule only.** Every other product (can opener, keychain, figure, bucket...): **ASK** supports ON/OFF as the plan prints it. A note in `reference
ules_and_facts.md` (e.g. "can-opener slot bridges fine") can back your suggestion, never replace the question.
  - Cooler Cup on A1mini with `--space` → `does not fit` (user rule, 2026-11-30): the 5-part plate can't get 15 mm gaps on the 180 mm bed. Rerun **without** `--space` and accept the spacing WARNs. Don't ask.
- **A1mini/A1, any product (user rule, 2026-12-08):** a plate whose spacing lines are all `>= 10 mm apart` keeps its layout: no `--space`, WARNs accepted, never ask, never `--repack`. The step runner drops it by itself. Only gaps under 10 mm or a prime-tower overlap get `--space`.
  - **Cup body keeps the profile (user rule, 2026-12-01).** The cup object (name has "cup", not `* Insert`) uses the 0.16mm High Quality profile values: layer 0.16, 3 walls, 10% infill. No `layer_height`/`wall_loops`/`sparse_infill_density` override on it (0.12 + 4 walls + 15% = 10h vs 6h). `plan` sets this itself and `check_3mf.py` FAILs `Cooler Cup body overrides ...`. Never add `--override` for these on the cup. Other parts (cap, handle, spigot, pins) keep the functional 4 walls / 15%. Never switch to 0.20 Standard (user wants HQ quality).
  - **5+ colours = X2D only (user rule, 2026-12-01).** A Cooler Cup with more than 4 colours on any plate never goes on a single AMS: no A1mini (or A1) file at all, only X2D (dual AMS). On `AMS holds 4` for a cup, don't ask and don't merge: skip that A1mini run and say "X2D only (5+ colours)". **Exception:** exactly 1 colour over (5 on A1mini) when the user says that colour is paused + swapped by hand (Snoopy: one colour near the top). Then add `--manual-swap` to plan and run: the AMS FAIL becomes a WARN; tell the user which plates need the pause.
  - Both printers on a cup = one run per file per printer (e.g. Painted + Snap-In × X2D + A1mini = 4 runs). **Gate:** list the `*_optimized.3mf` files; a missing one = that run didn't happen.
- **Flat-printed art (user rule, 2026-11-29): anything that prints flat with art on top MUST be ironed.** E.g. the logo plate in a `... - Snap-In Logo.3mf` cup (object name ends `Insert`). The plan should list it as `keychain/plaque` with `ironing_type=top`; if it doesn't, add `--override "<id>:ironing_type=top"`. In a Snap-In file the art/lid direction checks skip the `* Insert` logos and the pocketed cup (pocket is always made at the front), so never rotate them. For a Snap-In logo, also add `<id>:layer_height=0.2`: it is 0.8/1.0 mm thick = exactly 4/5 layers, so the seated logo stands out as far as the embedded one. Never ask; just add them.
- **Never ask these two; the user always says yes:**
  - Rotate: the house rule is art at the front, seam at the back. A lid (cup cap) is different: its straw hole goes to the back, so the seam sits at the hole. `plan` works out both; always copy the `--rotate` from the NEXT line exactly, and leave it out when NEXT has none. Never make up a rotate angle.
  - Spacing: parts on a plate must be at least 10 mm apart (15 mm is best). For every `WARN plate N ... mm apart` or `FAIL plate N ... apart` line, add that plate to `--space` (e.g. `--space "2"`; several plates: `--space "2,3"`). It tries 15 mm, then 12, then 10 (2026-12-15: turned-over parts need more room), and keeps tower room only on multi-colour plates.
- `plate N uses K filaments ... AMS holds 4`: the file has too many colours for that printer. Show the user the plate and its colours, and ask: (a) which colours to merge (they merge them in Bambu Studio, save a new 3mf, and you plan that new file), or (b) print on X2D instead. Never pick, merge, drop or remap colours yourself, and never switch to X2D on your own.
- **Parts that barely touch the bed (user rule, 2026-12-15, GB Girl White: 88 bent strips stood on 2 tips and still got PASS):** the plan prints `POSE` (a better side exists) or `WEAK` (none: supports go ON by itself). For `POSE`, ask the plan's question. Yes = `--pose auto`, no = `--pose no` (supports instead). Runner: `step.py var "<out>" pose auto|no`. Tell the user that the side now on top prints on the bed.
- The final check now also slices every plate in Bambu Studio (allow 15+ minutes on big files; don't start it twice).
- Then stop and wait for the answers. Do not run step 3 in the same turn as the questions.

### 3. RUN with the answers
Copy the NEXT line from step 1 exactly, then fill in the answers:
```
python -I "<W>\optimize.py" run "<src.3mf>" --printer X2D --use functional --rotate "2:-90" --space "2" --override "6:enable_support=0"
```
- Output name: by default `optimize.py` writes `<src name>_<printer>_optimized.3mf` next to the source (e.g. `HW_CAN25.3mf` → `HW_CAN25_x2d_optimized.3mf`). Plan prints it as `output will be:`. Add a `"<dst.3mf>"` after the source **only** if the user asked for a different name.
- Cups: the product name is "Cooler Cup" (never "Coozie"). Use only that name in new cup files.
- `--rotate` / `--space`: only the ones the user said yes to.
- `--override "<obj>:<key>=<value>;..."`: per-object answers (supports off, a layer height the user asked for, a seam position).
- `--global "<key>=<value>"`: only when the user asks for a whole-file setting.

### 4. If RESULT: FAIL
Read every `FAIL` line and fix it with a flag, then run step 3 again:

| FAIL says | Fix |
|---|---|
| `art faces ... not the front` | add `--rotate` with the angle from step 1 (no need to ask) |
| `only N mm apart` / `mm apart (rule 10-15 mm)` / `prime tower overlaps` | add `--space "<plate>"` (no need to ask) |
| `does not fit` | ASK the user how to split the plate. Stop. |
| `uses K filaments ... AMS holds 4` | ASK (see step 2): merge colours in Bambu Studio, or X2D. Stop. |
| `no template` | ASK for a template file (see Printers) |
| `only N mm2 touches the bed and supports are off` | An override switched supports off on a part that needs them. Remove that override, or ASK: turn it over (`--pose auto`) or supports ON. |
| `Bambu slice warning` / `does not slice` | Bambu Studio itself rejects the plate. Show the user the line word for word and ASK. Never call the file ready. |
| `plate N name ... Bambu Studio rejects` | Run step 3 again on the **source** file (the script names repacked plates `1 of 2` since 2026-12-15; `1/2` gave an "Invalid name" popup per plate). Still FAIL = the source's plate name is bad: ask the user to rename that plate in Bambu Studio. |
| anything else | Stop. Report the FAIL line to the user word for word. Do not work around it. |

Try at most 2 fix rounds, then report what is still failing.

### 5. REPORT (short)
1. The output path(s).
2. The settings table that `check_3mf.py` printed (paste it as is).
3. What changed and why, in a few bullets: printer switch, rotations, re-spacing, supports.
4. Every `WARN` line, as "check in Bambu Studio" items. If the plan said `keychain/plaque`: say ironing, 0.16 layers, the lower nozzle temp and avoid crossing walls were set, and tell the user to dry the filament. Also any `!` flags from step 1 that need a manual step (variable layer height, slow down for small parts).
5. Remind the user to open the file in Bambu Studio and re-slice. Thumbnails stay old until they save from Bambu.

### 6. LOG
One row per run in `G:\Blender\blender-mcp\Projects\Logs\3MF_Print_Optimize\run_log.md` (Date | 3mf | Scope = printer(s) | Notes = answers given | Result = PASS/FAIL, warnings). step.py writes it at the log step; a run without step.py: add the row there yourself, newest last. Don't edit anything in this folder (write-protected for agents).

## Other tools (only when the user asks for that exact change)
`replace_meshes.py` (swap in new STLs), `split_objects.py`, `merge_parts.py`, `orient_objects.py` (lay a part on a face), `decimate_paint_object.py` (shrink files for Etsy), `space_objects.py`, `seam_orient.py`. Each script's first lines say how to use it. Background rules and lessons: `reference\rules_and_facts.md`.
