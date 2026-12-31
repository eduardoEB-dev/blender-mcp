# TryCatch Designs: Create Web Asset Workflow

**For Claude:** the user gives you this file (or its folder) and a `.blend`. Produce the web hero assets for the animated "3D printer prints the model" hero. Work on copies: the source `.blend` is never changed. Do every step below without being asked. Stop and ask only where a step says **ASK**.

The user dictates prompts, so expect garbled words. Use what they most likely meant, and say how you read it.

## What the user gets

Saved to `<project>\GLB\Hero\` (the folder directly under `Projects\`) unless they name another folder.

| File | What it is | Limits |
|---|---|---|
| `hero_<name>.glb` | The model that gets "printed". Assembled, 1 unit = 1 m, origin bottom-center, resting on Z=0, front faces +Z in glTF. One mesh per material (`Mesh_<Group>`), plus camera `HeroCam` | ≤ 100,000 tris, ≤ 2 MB |
| `hero_printhead.glb` | Dual-nozzle X2D-style head: blue housing, brass nozzles, dark gantry rail stubs. Housing 15% of model width. Origin exactly at the active (left) nozzle tip | ≤ 5,000 tris, ≤ 200 KB |
| `hero_bed.glb` | Round navy plate, 4 mm thick, 1 mm raised cyan ring. Top at Z=0, centered | ≤ 2,000 tris, ≤ 100 KB |
| `hero_poster.png` + `.webp` | Still from HeroCam, 1600², transparent background, model on bed, studio lights. WebP quality 85 | |

GLBs are glTF Binary, +Y up, no lights, Draco level 6 (position 14, normal 10). `<name>` is short and describes the model (`balloon`, `staff`): **ASK** if it isn't obvious.

## Where this fits

Model in Blender → **this workflow** → files go into the website code. Print jobs go through `..\3MF_Print_Optimize\Project.md`; this workflow doesn't touch them.

## Tools

Everything is in `G:\Blender\blender-mcp\Projects\Workflows\Create Web Asset\`. Run with `python -I`. Blender runs headless on a temp copy of the file, separate from any live Blender session, so it never disturbs what the user has open.

| File | Use |
|---|---|
| `step.py` | **Qwen: step runner, the only command you type.** `python -I step.py init "<file.blend>" --design <name>`, then follow each card (analyze → review/edit the plan → ASK only if unsure → build (plan checked first) → verify → look → deliver → report → log). Plan + builds live in `<project>\StepRuns\WebAsset_<name>_vN` (not `plans\`); deliver copies to `<project>\GLB\Hero\`, never overwriting without the user's OK. Config `steps.json`, hooks `flow_hooks.py`, engine `..\_runner\engine.py` |
| `web_asset.py` | The CLI. `analyze`, `build` and `verify` below. |
| `bl_analyze.py` | **Read-only.** Lists objects, tris, collections and materials; proposes a plan JSON and writes a 4-view contact sheet in the planned colors. |
| `bl_build.py` | Builds all deliverables from a reviewed plan. Never saves a `.blend`. |
| `bl_verify.py` | Re-imports the finished GLBs, renders check images, compares poster PNG and WebP. |
| `bl_common.py` | Helpers shared by the `bl_*` scripts. |
| `defaults.json` | The standing brief: budgets, palette, camera, lights, head, bed. Copied into each plan. |
| `plans\` | One `<blend name>_plan.json` per job, kept as the record, with `_views.png` and `_check_*.png`. |

```
python -I web_asset.py analyze "<file.blend>" --name <name> [--plan <out.json>] [--force]
python -I web_asset.py build "plans\<blend name>_plan.json" [--out <dir>] [--force]
python -I web_asset.py verify "plans\<blend name>_plan.json" [--out <dir>]
```

`analyze` refuses to replace an existing plan and `build` refuses to replace existing files, unless you pass `--force`. Only pass it for `build` when the user asked to replace that folder's files: otherwise use `--out` or **ASK**. Set `BLENDER_EXE` if Blender isn't in Program Files.

## Steps

1. **Check the file is current.** The tools read the saved `.blend`. If the user may have unsaved work in live Blender, say so before going on.
2. **Run `analyze`.** Read the whole report and open `plans\<name>_views.png` (top row: front −Y, right +X; bottom row: back +Y, top).
3. **Review the plan.** You are the engineer: the analyzer only proposes. Edit `plans\<name>_plan.json`:
   - **What's in the model.** `objects` is included, `excluded` is left out with the reason. Read every `FLAG`. The analyzer leaves out hidden objects, proxies and anything far from the main group, so check nothing real was dropped (a "separate cluster" can be a real part laid out apart). To add one, move it into `objects` with `group`, `target` and `rod`. **ASK** if you can't tell whether a part belongs, or the model isn't assembled in the file.
   - **Front.** The front must face −Y in the views. If it doesn't, set `rotate_z_deg`. **ASK** if the front isn't clear.
   - **Colors.** Compare the sheet to what the model really looks like. Fix `group` on objects, and `materials` for the group's hex/rough/metal. Objects with no material and no color word are guessed White, so check them. Read the project's `Project.md` or memory for intended colors (filament, printed look). **ASK** if still unclear.
   - **Units.** Check the reported size in mm is the real size; fix `unit_scale` if not.
   - **Anchor.** `anchor` sets the XY origin and base width. It should be the part the model stands on. If that's a tiny tip, the origin can look off-center, so pick the part the model visually stands on.
   - **Triangle targets.** Keep the sum ≤ `total_tris`. Give more to curved silhouettes and detailed faces (the viewer's eye goes there), less to hidden or back parts. Parts with a round outline keep it: don't cut flat discs too low (Cat brim stayed at full 4.5k).
4. **Run `build`.** Read any `FLAG` lines.
5. **Run `verify`.** It must end `all checks OK`. Then **look** at these:
   - `hero_poster.png`: true colors (red isn't pink, navy isn't lavender), whites have shading and aren't flat, nothing is cut off. Lower `poster.key` or `poster.exposure` if washed out; PNG viewers show transparency as black, which is fine.
   - `<name>_check_scene.png`: model faces the viewer, stands on the bed, nothing missing.
   - Surface damage from decimation: if a detailed area looks melted, raise that object's `target` and take the tris from elsewhere.
   Fix the plan and repeat 4–5 until clean.
6. **Report back** (short): the output folder, a table of tris and size per file, what you changed in review, and anything you weren't sure of.
7. **Log it.** Add a row to the Run log below. Add a new lesson to Rules if you learned one.

## Rules (what the tools apply, and why)

| Condition | What happens | Why |
|---|---|---|
| Anything in the source | Blender only opens a temp copy; evaluated meshes are used | Originals stay untouched. Modifiers, parents and shared mesh data are all handled the same way |
| Hidden, `hide_render`, wire/bounds display, `*Proxy`, `_*` names | Excluded | These are helpers, not the model. Cat's `CouchProxy` is one |
| Objects far from the main group (gap > 5% of size) | Excluded + FLAG | A `.blend` can hold other models: Cat's file also has the popcorn buckets |
| Multi-material object | Split by slot after decimating | Decimating first stops gaps opening at color boundaries |
| Straight round rod (≤ 400 tris, long and thin) | Rebuilt as 8-sided cylinder | 28 tris each, reads the same at web size. Bent rods are left alone |
| Part under 3k tris | Kept, capped at 1,500 | Small parts already look right and cost little |
| Other parts | Share of budget by detail and surface area, capped at source tris | Big high-detail parts need the most; never adds tris |
| Image textures | Dropped + FLAG | Deliverables are flat color for size and draw calls |
| More than 6 material groups | FLAG | Each group is a draw call |
| Bed at 1.4× base would sit inside the model's outline | Bed grows to 1.1× model reach + FLAG | Staff stands on a tail tip; 1.4× of that left wings hanging far past the bed |
| HeroCam fit | Model fills 80% of frame on its largest side, camera backs off only if the bed would clip | Wide models would otherwise cut off the bed |
| Light rig | Scales with model size | Same brightness on a 100 mm or a 500 mm model |
| View transform | Khronos PBR Neutral | AgX turned red salmon, Standard clipped whites |
| WebP | Saved from the render result, not from the loaded PNG | Saving the loaded PNG tone-mapped twice: Oct 30 Cat WebP came out visibly darker. Verify fails above 0.03 color difference |
| Changing `anchor` by hand in review | Re-derive `bed.diameter_factor` (1.1 x reach / new anchor width) | Analyzer sized the bed for the old anchor; beagle without grass overhung the bed |
| Two variants of one model | One plan each, `--out` subfolders per name | `hero_bed`, `hero_printhead`, poster differ per variant and would collide |
| White-heavy model | Start `poster.key` ~11, `rim` ~12 | Defaults blow whites and turn red pink |
| Head and bed | Built from scratch, colors from `head` and `bed` in the plan | Same parts every job; only size follows the model |

## For the website

- Needs Draco decoding: three.js `GLTFLoader` + `DRACOLoader`.
- Set `renderer.toneMapping = THREE.NeutralToneMapping` so live 3D matches the poster.
- Head path: head origin = active nozzle tip, so setting the head position to a point on the model puts the nozzle there. Scene Z=0 is the top of the bed (plate surface) in Blender, Y=0 in glTF.
- `hero_<name>.glb` has a different name per job, so the site needs that name as a setting.
- Rail stubs sit behind the head (+Y in Blender, −Z in glTF), where the real X rail runs.

## Run log

| Date | Source | Name | Tris | Size | Notes |
|---|---|---|---|---|---|
| 2026-11-03 | Cat In Hat\CanInHatCouch.blend | balloon | 99,776 | 285 KB | Workflow test only, built to temp; delivered `GLB\Hero\` is the Oct 30 run. Strings/rods → Brass. Brim kept at 4.5k |
| 2026-11-03 | Staff\Staff.blend | staff | 96,988 | 278 KB | Workflow test only, temp. Colors made up for the test. Bed-reach rule came from this run |
| 2026-11-03 | SnoopyCandle\Blender\SnoopyCandle_V3.blend | beagle | 96,987 | 297 KB | Delivered to `GLB\Heroeagle\`. Colors from `*_optimized.3mf` filaments. L_Jar (guide) out. Bed 1.91x body = 222 mm |
| 2026-11-03 | SnoopyCandle\Blender\SnoopyCandle_V3.blend | beagle-grass | 98,792 | 352 KB | Delivered to `GLB\Heroeagle-grass\`. GrassBase 16k. Bed 246 mm. Poster key 11, rim 12, fill 4, exposure -0.6 (both): defaults blew white-heavy model, red went pink |
