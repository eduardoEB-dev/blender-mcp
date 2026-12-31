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
6. **Log it.** Add a row to the Run log below, and a line to the project's `Project.md` saying the mesh is reduced and where full res is. Add a new lesson to Rules if you learned one.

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

| 2026-11-14 | SnoopyCandle\Blender\SnoopyCandle_V4.blend | PlushDog2 | 1,967,846 → 196,784 | 0.0121 mm | Live, no unsaved changes at analysis; saved + checked from disk. Verts 983,913 → 98,382. Moved mean/max 0.0034/0.0239 mm; open/non-manifold unchanged 0/0. 313 → 275 MB; remaining heavy meshes include RemixHead_presplit and RemixHead_precheek/precrease. Full res = `SnoopyCandle/STL/ChubbyBeagle/plush dog 3d model 2.stl` |

2026-11-14: SnoopyCandle `Blender/SnoopyCandle_V4.blend`, `PlushDog`: 963,120 → 96,299 verts; 1,926,268 → 192,626 tris (0.1). Live, including unsaved session changes; saved + checked from disk. Moved mean/p99/max 0.0075/0.0272/0.1366 mm; open/non-manifold unchanged 0/1. File 303 → 265 MB; remaining heavy meshes include RemixHead_presplit (1,204,486 tris), RemixHead_precheek and RemixHead_precrease (878,196 each). Full res: `SnoopyCandle/STL/ChubbyBeagle/plush dog 3d model.stl`.

| Date | Source | Object | Tris | Moved p99 | Notes |
|---|---|---|---|---|---|
| 2026-11-06 | SnoopyDrDoom\Blender\DoomSnoopy.blend | Original_DogKnight | 1,972,389 → 197,237 | not measured | Ran live by hand before this tool existed, `SnoopyDrDoom\Scripts\knight_original_decimate.py`. 355 → 316 MB. Full res = `STL\Example STL\medieval dog knight 3d model - original.stl` |
| 2026-11-07 | NewCupProject\Redesign\CupKoozie.blend | water bottle 3d model | 1,934,357 → 193,435 | 0.0001 (mesh 0.98 mm tall, pre-scale) | Live. 42 → 5 MB. Full res = `Redesign\water bottle 3d model.stl`. Mesh was in Edit Mode. Socket was first held by a 2nd Blender window (BLU file): check `bpy.data.filepath` reply when "unreachable" |

| 2026-11-15 | SnoopyCandle V4 current 24 printable parts | all current print parts | export tris 5,357,476 -> 768,342 (-85.66%) | max checked joint 0.02370 mm | Live; saved + checked from disk. Initial ratio .1 opened some complex raw-ngon meshes; refined from triangulated protected sources, Collapse with zero-weight locks on sensitive vertices. Most smooth parts ~10%, sensitive parts retain more, 8 simple connectors unchanged. All reduced exports closed after exact weld. 483 -> 376.67 MB. Full res: pre_all_parts_reduce.blend, Current_Parts exports and STL/FullRes/2026-11-15_ChubbyBeagle. Detailed report: ChubbyBeagle/Reduced_Parts/REDUCTION_REPORT.md. |
| 2026-12-07 | Keychain\MTOrnament1\MTOrnament Keychain.blend | MT Ornament | 2,476,146 -> 247,614 | 0.0153 mm | Qwen via step.py, live; saved + checked from disk. Verts 1,237,995 -> 123,729. Mean/max 0.0042/0.0634; open/non-manifold 0/0. 56 -> 6 MB. Full res `Keychain/FullRes/MT_Ornament_fullres.stl` (no STL\FullRes folder used). Qwen said it updated Project.md but didn't: check logs after Qwen runs. |
| 2026-12-08 | NPMixUp\Blender\MixupTrophy.blend | MixUpTrophy1 - Ind, MixUpTrophy2 - Ind | 2,398,620 → 239,862; 2,496,400 → 249,640 | 0.0197 / 0.0153 mm | Live, no unsaved changes; saved + checked from disk. Open/NM 0/0 both. 226 → 23 MB. Full res = NPMixUp/STL/*.stl |
