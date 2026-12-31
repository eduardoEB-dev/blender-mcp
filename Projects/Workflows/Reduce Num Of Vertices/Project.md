# TryCatch Designs: Reduce Num Of Vertices Workflow

**For Claude:** the user gives you this file (or its folder) and a `.blend` plus the mesh name(s), or a loose `.stl`. Reduce the vertices with Decimate Collapse, keep the full-res mesh safe, and confirm the result from the saved file. Do every step below without being asked. Stop and ask only where a step says **ASK**.

The user dictates prompts, so expect garbled words ("verices", "blender name"). Use what they most likely meant, and say how you read it.

## What the user gives

| Input | Meaning |
|---|---|
| `.blend` + object name(s) | Reduce those mesh objects in that file. "STL name" usually means the object an STL was imported as. The name can be left out if the file has only one mesh |
| Loose `.stl` | Writes `<name>_reduced.stl` next to it. The source is never changed |
| Ratio or target (optional) | Default ratio **0.1** (keeps 10% of tris). The user can say another ratio or a target tri count |

## Where this fits

Heavy imported reference mesh → **this workflow** → lighter `.blend` that's easier to pick on and keep. It's for reference and display meshes. Print jobs go through `..\3MF_Print_Optimize\Project.md`, web models through `..\Create Web Asset\Project.md` (which decimates to its own budget).

## Tools

Everything is in `G:\Blender\blender-mcp\Projects\Workflows\Reduce Num Of Vertices\`. Run with `python -I`.

| File | Use |
|---|---|
| `step.py` | **Qwen: step runner, the only command you type.** `python -I step.py init "<file.blend\|file.stl>" --design <Name>`, then `step.py var "<out>" objects "A,B"` and follow each card (analyze → ASK only if needed → reduce once → FLAG stop → report → log). State `<project>\StepRuns\Reduce_<stem>_vN`. Config `steps.json`, hooks `flow_hooks.py`, engine `..\_runner\engine.py` |
| `reduce_verts.py` | The CLI. `analyze` and `reduce` below. Picks live or headless by itself. |
| `bl_reduce.py` | Runs inside Blender (headless or through the socket). Never call it directly. |

```
python -I reduce_verts.py analyze "<file.blend|file.stl>" [--objects "A,B"] [--stl "<src.stl>"]
python -I reduce_verts.py reduce "<file.blend>" [--objects "A,B"] [--ratio 0.1 | --target-tris N] [--stl "<src.stl>"] [--fullres-dir <dir>]
python -I reduce_verts.py reduce "<file.stl>" [--ratio 0.1 | --target-tris N] [--out <file.stl>] [--force]
```

`--stl` adds a source STL from outside the project folder. `--force` replaces an existing `_reduced.stl`, so only pass it when the user asked. Set `BLENDER_EXE` if Blender isn't in Program Files.

## Steps

1. **Run `analyze`** with the named objects, or without `--objects` to list the heaviest meshes. It's read-only.
   - No names and more than one mesh: **ASK** which, showing the top of the list.
   - A named object doesn't exist: find the closest name in the list, say how you read it, or **ASK**.
2. **Read every line before reducing:**
   - `LIVE` + `unsaved changes: True`: the live save includes that session's unsaved work. Say so in the report. **ASK** first if other chats may be mid-task on the file.
   - `FLAG named in N scripts`: read how those scripts use it. If they cut or copy from that mesh, or assert its vert count, **ASK** first. A reference used for real cuts needs its full res.
   - Parts with exact fit (keys, sockets, sliced print parts): **ASK** first. Decimating softens fit surfaces.
   - `SHAPE-KEYS`: the tool refuses. **ASK**.
   - `users=N`: all objects sharing that mesh get reduced too.
3. **Run `reduce`.** The tool handles the mode, the full-res safety copy, the swap, the save and the check from disk.
4. **Read the report:**
   - It must end `saved + checked from disk` (or `output ... checked` for an STL).
   - `FLAG moved p99`: look at the detail (face, lettering, thin edges). If it's damaged, restore from the full-res file and rerun with a higher ratio.
   - `FLAG more open/non-manifold`: harmless for comparing; repair before booleans or printing.
5. **Report back** (short): a table of verts and tris before and after, how much the surface moved, file size before and after, where full res lives, and whether it ran live or headless. If the file didn't shrink much, name the next heaviest meshes.
6. **Log it.** Row in `G:\Blender\blender-mcp\Projects\Logs\Reduce Num Of Vertices\run_log.md` (step.py writes it), and a line to the project's `Project.md` saying the mesh is reduced and where full res is. Add a new lesson to Rules if you learned one.

## Rules (what the tools apply, and why)

| Condition | What happens | Why |
|---|---|---|
| File open in Blender, socket reachable | Runs live, saves there | A headless save would be overwritten by the session's next save. The user reads "done" as done in their open file |
| File open, socket down | Stops: click N panel > BlenderMCP > Connect | Same reason. Never edit an open file behind Blender's back |
| File not open | Headless, saves to `<name>_reducing.blend`, checks it, then swaps in. Old file becomes `.blend1` | A failed run leaves the source as it was |
| Source STL under the project (or `--stl`) matches | Nothing exported | Match = same tri count, same proportions, same tri center of mass, so an edited mesh can't pass as its source. Binary STLs only |
| No matching STL | Exports `<object>_fullres.stl` first to `<project>\STL\FullRes\` (or `FullRes\` if no `STL` folder), in world coords | Full res stays on disk and out of the `.blend`, so the file really shrinks. `.blend1` isn't protection: the next save replaces it |
| Target in Edit Mode | Leaves Edit Mode first | Assigning mesh data in Edit Mode is silently ignored: the script says done, the file is unchanged. The user often leaves Edit Mode on |
| Hidden or excluded target | Decimated through a temp object in the scene collection | A disabled object's modifiers never evaluate |
| Hidden backup objects | World transform computed from basis + parents | Saved `matrix_world` can be stale: a hidden 180 mm mesh read as 0.98 and would have exported wrong |
| Object has modifiers | Left in the stack, base mesh reduced | The tool doesn't apply anyone's modifiers |
| Target already at or under the amount | Skipped | Never adds tris |
| Socket code | `ValueError` only, never `sys.exit` | The addon only catches Exception, so SystemExit quits Blender |
| `moved` numbers | World-unit distance from 50,000 old verts to the new surface. FLAG at p99 > 0.3 mm | 0.3 is a starting guess, adjust as runs come in. First pass on the 180 mm test meshes was p99 ~0.01 mm. A second pass on an already reduced mesh hit 1.46 mm, so don't stack passes |
| Decimate can open edges | Open/non-manifold counts before and after, FLAG on increase | Ear test went from 0/0 to 2/1 at ratio 0.1 |

## Run log

Rows are in `G:\Blender\blender-mcp\Projects\Logs\Reduce Num Of Vertices\run_log.md` (moved 2026-12-25, editable; this folder stays read-only). step.py writes the row when you finish the log step.
