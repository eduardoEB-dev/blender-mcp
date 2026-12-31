# TryCatch Designs: Seam Cut Workflow

**For Claude:** the user gives you this file (or its folder), a `.blend`, the object to cut, and a picks file of world coords traced along a seam (crease) on that object. Cut the piece inside the seam loop off as its own object, with smooth hidden cut faces on both sides, move it away, and swap it in when the user says so. Do every step below without being asked. Stop and ask only where a step says **ASK**.

The user dictates prompts, so expect garbled words. Use what they most likely meant, and say how you read it.

First use: `SnoopyDrDoom\Blender\DoomSnoopy.blend`, head + ears off the hood (`Clean_Head`, 2026-11-08). Picks: `SnoopyDrDoom\Parts\Head.md`.

## What the user gives

| Input | Meaning |
|---|---|
| `.blend` + object name | The mesh to cut (must be one closed solid) |
| Picks file (`.md`) | Seam coords, one batch per paste. Either the user's own file (`pick_to_file.py` or pasted `[[x,y,z],...]` blocks) or a table Claude keeps |
| New piece name | Name for the cut-off object (user names pieces) |
| Optional: side | Which side of the seam is the piece. Default = smaller skin area. **ASK** if both sides are similar size |
| Optional: move | Where to put the piece. Default `0,0,70` (70 mm up) |
| Optional: strays | Pick numbers to leave out (`--drop`). Auto: points > 3 mm from both ring neighbours |

## How the user picks (cheapest: no pasting in chat)

1. Open `pick_to_file.py` in Blender's Text Editor, set `PICKS_FILE` once per job.
2. Edit Mode, select verts along the crease (any order inside a batch), Run Script. Each run appends one batch. Go round the seam in batches, each batch starting near where the last ended.
3. Close the loop (last batch back to the first). Then tell Claude: file, object, picks file, piece name.

Pasting into chat (old way) still works: Claude appends each paste as a batch to a table `.md` (`sc_core.add_batch`).

## Tools

All in `G:\Blender\blender-mcp\Projects\Workflows\Seam Cut\`. Start with `python -I`; the CLI re-runs itself in `.venv` (numpy, scipy, scikit-image, pyamg).

| File | Use |
|---|---|
| `step.py` | **Qwen: step runner, the only command you type.** `python -I step.py init "<file.blend>" --design <Name> --object <mesh> --piece <NewName> --picks "<picks.md>"`, then follow each card (check picks → preview → ASK only if seam/side doubtful → look → ASK apply → apply + read back → log). State `<project>\StepRuns\SeamCut_<piece>_vN`, renders copied to its `Images\`. Config `steps.json`, hooks `flow_hooks.py`, engine `..\_runner\engine.py` |
| `seam_cut.py` | The CLI. Picks live (socket) or headless by itself |
| `sc_core.py` | Picks order, seam trace, harmonic field, cutter |
| `bl_cut.py` | Runs inside Blender. Never call it directly |
| `bl_render.py` | Headless 6-view flat renders |
| `pick_to_file.py` | User's pick script (Blender Text Editor) |

```
python -I seam_cut.py setup                                   (once)
python -I seam_cut.py check   "<picks.md>" [--drop "34,66"]
python -I seam_cut.py preview "<file.blend>" --object NAME --picks "<picks.md>" --piece NEW [--side smaller|larger|x,y,z] [--level 0.3] [--voxel 0.3] [--move 0,0,70] [--drop ...] [--force]
python -I seam_cut.py apply   "<file.blend>" --object NAME --piece NEW
python -I seam_cut.py discard "<file.blend>" --object NAME --piece NEW
```

Work files + renders: `%TEMP%\seam_cut\<piece>\`.

## Steps

1. **Run `check`** on the picks after each batch the user adds (free, no Blender). Report: strays, gaps > 2 mm (where), `closed`. Not closed → tell the user where the open stretch is (coords both ends), wait for more picks.
2. **Run `preview`** once closed. Makes `_SC_Piece` (moved by `--move`) and `_SC_Rest` (hidden) beside the untouched source. ~4-5 min for a head-sized piece (most of it the field solve).
   - `picks up to X mm off the mesh` stop: mesh changed since picking or wrong object. **ASK**.
   - `seam` line: `concave_frac` should be > 0.9 (seam on a crease). Low = picks not on a crease or the trace wandered: look at renders, **ASK**.
   - `does not split the mesh in 2`: loop has a hole. Find the gap, ask for picks there.
   - `regions`: piece = smaller area by default. If the two are close, **ASK** which side.
3. **Look at the renders** (piece + rest crop, flat shading). Hidden cut faces must be smooth (no steps, spikes, slivers). Check the visible seam edge too: run `surface_review.py` on the source vs `_SC_Rest` (and the piece) with a close-up on the seam. This is gate G5d in the Concealed Assembly Joints rubric.
4. **Check the geometry** (gates G1, G4, G5a in `Workflows\Concealed Assembly Joints\Project.md`): source defect baseline (`qa_check.py --profile print` on the source); exterior deviation off the seam vs the source (must be 0); `self_intersect.py` on piece and rest. Defects that already existed in the source are listed as inherited, not as new.
5. **Report** (short): seam verts/mm/concave %, piece + rest verts, volumes (`vol_check` ≈ 0), bad edges (must be 0), loose bits removed, exterior deviation, new vs inherited defects, crossings, G5d status, where the piece sits. **ASK** if good.
6. **Run `apply`** on OK: source keeps its name with the rest mesh, piece = new object in the source's collection at the moved spot, temp objects + cutter removed, `.blend` saved. Then read the saved file back (reopen, or reload the mesh) and confirm the vert/face counts and bad edges match the preview. A clean script run alone is not success.
7. **Log it.** Row in `G:\Blender\blender-mcp\Projects\Logs\Seam Cut\run_log.md` (step.py writes it) + a line in the project's `Project.md`.
8. **Assembly split?** Choose the connector with `Workflows\Concealed Assembly Joints\Project.md` (*Connector choice*) before adding keys, plugs or glue faces.

## Settings

| Setting | Default | Change when |
|---|---|---|
| `--level` | 0.3 | Where the hidden cut sits between piece skin (1) and rest skin (0). Lower = bigger piece, thinner rest wall. 0.5 = halfway. Head in hood: 0.3 gave a round head back + ~6.5 mm hood wall (median) |
| `--voxel` | 0.3 mm | Field grid. Smaller = slower (cells ∝ 1/voxel³). 0.3 fine for 20-80 mm pieces |
| `--side` | smaller | `x,y,z` point on the piece's skin when "smaller" is wrong |

## Rules (what the tools do, and why)

| Condition | What happens | Why |
|---|---|---|
| Seam on skin | Dijkstra on mesh edges through ordered picks, concave edges cheap | Follows the real crease, fills gaps between picks |
| Pick order | Per batch nearest-neighbour from last batch end, then 2-opt on the whole ring | Picks inside a batch come in any order; a point left at a batch end (#236) made a 37 mm jump |
| Hidden cut surface | Harmonic field in the solid: 1 on piece skin, 0 on rest skin, cut at `--level` | Smoothest possible split, meets the seam on the crease. Distance bisector gave spikes (both nearest points on the shared seam). Fixed 3.8 mm hood shell leaked into the whole body |
| Inside test | Ray parity on 3 axes, majority vote | z only gave stripe errors |
| Cutter | Marching cubes of the field + 60 Taubin passes, largest part only, Manifold boolean | Smooth faces, no voxel steps (old 0.3 voxel label cutter left staircase + slivers) |
| Loose bits | Every island but the largest removed from both results | Tiny crease slivers (5-12 verts) at the seam |
| Seam edge looks beaded close up | Left as is; reported as a G5d exception, **ASK** if acceptable at print size | Comes from the decimated mesh's long thin crease tris, not the cut |
| File open, socket down | Stops: N panel > BlenderMCP > Connect | Never edit an open file behind Blender's back |
| File not open | Headless, saves after preview and apply | Nothing else will save it |
| Socket code | Errors returned as result, never `sys.exit` | Addon only catches Exception: SystemExit quits Blender |
| Source changed between preview and apply | apply refuses (vert count) | Multi-chat edits on the same file |

## Run log

Rows are in `G:\Blender\blender-mcp\Projects\Logs\Seam Cut\run_log.md` (moved 2026-12-25, editable; this folder stays read-only). step.py writes the row when you finish the log step.
