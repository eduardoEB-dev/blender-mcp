# 3MF Print Optimize: agent steps

You get one or more Bambu Studio `.3mf` files and usually a target printer. Make a **new** optimized 3mf for each one.
Follow the steps in order. The scripts do the work: you run them, ask the user the questions they print, and report the results.

- `W` = the full path of the folder this file is in.
- Run every script as `python -I "<W>\<script>.py" ...` with full quoted paths. This works in PowerShell and bash.
- This is not Blender work. Ignore `Active.md` and the repo's "Session start" rules. Do not open Blender.
- The user dictates, so expect garbled words: "X3D" = X2D, "A1 many" = A1mini, "brim line" may mean seam. Say how you read it.

## 0. Read the request
The user's message holds everything, in any order and on any line. Find all three before doing anything else:
- **Files:** every path ending in `.3mf` (relative paths start from your working folder).
- **Printer:** X2D / A1mini / A1 / P1S / P2S, even if misspelled ("a1 many" = A1mini, "x3d" = X2D).
- **Extras:** output name ("save as _x2d_optimized"), use ("functional"), nozzle.

The workflow folder path in the message is just this folder; it is not the task. Only ask for a file or printer if the message really has none.

## NEVER
1. Never edit `project_settings.config`, `model_settings.config` or `3dmodel.model` yourself (no zipfile, no hand-written Python). Only the scripts below change a 3mf.
2. Never change a printer by renaming fields, and never blank or delete gcode. Only `convert_printer.py` (run by `optimize.py`) switches printers.
3. Never overwrite the source file.
4. Never say a file is ready unless `check_3mf.py` printed `RESULT: PASS`. If it says FAIL, say so.
5. Never rotate, move, re-space or cut parts without the user's yes (the QUESTIONS step).
6. Never run `optimize.py run` in the same turn as `plan` when plan printed questions. Ask first, then wait.
7. Never fetch web pages or URLs, and never read or edit the workflow's own `.py` files. Just run them.

## Printers

| Say | `--printer` | Bed (mm) | Notes |
|---|---|---|---|
| X2D | `X2D` | 256 x 256 x 261 | dual nozzle; user has dual AMS (8 slots) |
| A1 mini | `A1mini` | 180 x 180 x 180 | bed slinger: brims 8 |
| A1 | `A1` | 256 x 256 x 256 | bed slinger |
| P1S | `P1S` | 256 x 256 x 250 | Textured PEI; front-left exclusion zone |
| P2S | `P2S` | 256 x 256 x 256 | |

- Nozzle: keep the source file's nozzle unless the user names one. A 0.2 nozzle file stays 0.2 (fine text/detail).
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
- The house rule is **art at the front, seam at the back**. Recommend yes to every rotate question.
- Then stop and wait for the answers. Do not run step 3 in the same turn as the questions.

### 3. RUN with the answers
Copy the NEXT line from step 1 exactly, then fill in the answers:
```
python -I "<W>\optimize.py" run "<src.3mf>" --printer X2D --use functional --rotate "2:-90" --space "2" --override "6:enable_support=0"
```
- Output name: by default `optimize.py` writes `<src name>_<printer>_optimized.3mf` next to the source (e.g. `HW_CAN25.3mf` → `HW_CAN25_x2d_optimized.3mf`). Plan prints it as `output will be:`. Add a `"<dst.3mf>"` after the source **only** if the user asked for a different name.
- `--rotate` / `--space`: only the ones the user said yes to.
- `--override "<obj>:<key>=<value>;..."`: per-object answers (supports off, a layer height the user asked for, a seam position).
- `--global "<key>=<value>"`: only when the user asks for a whole-file setting.

### 4. If RESULT: FAIL
Read every `FAIL` line and fix it with a flag, then run step 3 again:

| FAIL says | Fix |
|---|---|
| `art faces ... not the front` | ASK, then add `--rotate` with the angle from step 1 |
| `only N mm apart` / `prime tower overlaps` | ASK, then add `--space "<plate>"` |
| `does not fit` | ASK the user how to split the plate. Stop. |
| `no template` | ASK for a template file (see Printers) |
| anything else | Stop. Report the FAIL line to the user word for word. Do not work around it. |

Try at most 2 fix rounds, then report what is still failing.

### 5. REPORT (short)
1. The output path(s).
2. The settings table that `check_3mf.py` printed (paste it as is).
3. What changed and why, in a few bullets: printer switch, rotations, re-spacing, supports.
4. Every `WARN` line, as "check in Bambu Studio" items. Also any `!` flags from step 1 that need a manual step (variable layer height, slow down for small parts).
5. Remind the user to open the file in Bambu Studio and re-slice. Thumbnails stay old until they save from Bambu.

### 6. LOG
Add one row to `<W>\reference\run_log.md`: date | file(s) | printer | answers given | result (PASS/FAIL, warnings).

## Other tools (only when the user asks for that exact change)
`replace_meshes.py` (swap in new STLs), `split_objects.py`, `merge_parts.py`, `orient_objects.py` (lay a part on a face), `decimate_paint_object.py` (shrink files for Etsy), `space_objects.py`, `seam_orient.py`. Each script's first lines say how to use it. Background rules and lessons: `reference\rules_and_facts.md`.
