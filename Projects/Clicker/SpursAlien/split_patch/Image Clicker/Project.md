# Image Clicker Workflow (image / SVG set / 3D model → fidget clicker 3MFs with an MX switch)

**For Qwen and other agents:** the user gives you an **image**, an **SVG set** or a **3D model (GLB or .blend)**. You turn it into a printable **fidget clicker**: a mechanical keyboard switch (MX style) sits in a cup **body** with a keyring loop; the art sits on the switch stem and clicks when pressed.
- **Flat** (image / SVG set): a flat multi-color **face** (like the SVG Sanitizer Holder face) + a body that follows the art outline. No supports.
- **3D** (GLB / GLTF / STL / OBJ): the model itself is the **cap**, painted with the GLB's colors, on a flat base that holds the socket. The cap may need supports.

One command builds AND optimizes (both plates, printers). Output: Bambu 3MFs (plate 1 face/cap, plate 2 body), STLs, previews, .blend, renders, release 3MFs.

Do every step below without being asked. Stop and **ASK** only where a step says **ASK**. Never skip the dry run or the image check.

## User rules (do not break)

1. **MX-style switch** (Cherry MX / Gateron / Kailh BOX / Outemu, plate mount) unless the user says **low-profile Choc** (`--switch choc`, untested: say so). Fit numbers come from the switch specs in `switch.json` (gap 0.8, wall 1.6, 14.0 plate hole, 1.5 plate). Never change them without the user.
2. **Two parts, face/cap prints separately** from the body. Flat: no supports anywhere. 3D: body never has supports; cap supports only when the overhang needs it (tool decides, `SUPPORTS:` line).
3. **Flat face direction: ASK every design** (face down = art on the bed, glossy; face up = ironed). Never assume.
4. **Size: 45 mm** across (flat: width; 3D: widest side) unless the user asks. Must print on a **0.4 nozzle** (user prefers 0.4): thin lines → ASK thicken (`--thicken <Color>=0.3`) or 0.2 nozzle.
5. **3D colors = the GLB's colors** (grouped to `--colors`, default 4) unless the user says otherwise.
6. **Body:** cup follows the art outline, separate keyring **loop** (d5 hole) outside the cup. **No engraving** under the bottom (designs are sold). `--logo` engraves "TryCatch Designs" ONLY when the user says the design goes **free on MakerWorld** (`--user-ok` with their words). Renders get the TryCatch watermark (automatic).
7. **No negative parts.** Every hole is a real hole in the mesh.
8. **One folder per design, versions inside:** `G:\Blender\blender-mcp\Projects\Clicker\<Name>\vN\`. Re-run or variant = next `vN`. Never `--force`.
9. **Names:** **Green Monster** (`GreenMonster`), never "Grinch", in folders, names, titles.
10. **Never edit files in `Projects\Workflows\` or `G:\gimp-mcp\Projects\Workflow\`.** Never write your own scripts. Wrong output → change the flags (**Fixing problems**). After **2 failed tries**, stop and **ASK**.

## Tools

Everything is in `G:\Blender\blender-mcp\Projects\Workflows\Image Clicker\`. Run with `python -I` (Python 3.11, needs `shapely>=2 numpy scipy pillow`). Blender 5.x is found automatically; Blender MCP is **not** needed.

| File | What it is |
|---|---|
| `step.py` | **Qwen: the only command you type.** `python -I step.py init "<image | SVG Final folder | model.glb | model.blend>" --design <Name>`, then follow each card. Config `steps.json`, hooks `flow_hooks.py`, engine `..\_runner\engine.py` |
| `clicker.py` | Flat clicker (SVG set → face + body + 3MFs). Called by step.py |
| `clicker3d.py` | 3D clicker (model → cap + body + 3MFs). `--prep` = import + orientation views only. Called by step.py |
| `clicker_blender.py`, `clicker3d_blender.py`, `clicker_bl.py` | Blender halves (never run them yourself) |
| `clicker_lib.py` | Shared: switch stack, body outline, socket, 3MF seed, optimize |
| `switch.json` | Switch specs + fit numbers (mx, choc) |

```
python -I clicker.py "<SVG Final folder>" --face down|up --out-dir "<...\Clicker\<Name>\vN>" --name <Name> [--dry-run] [options]
python -I clicker3d.py "<model.glb>" --out-dir "<...\Clicker\<Name>\vN>" --name <Name> [--prep | --dry-run] [options]
```

## Input

- **Image (png/jpg) or an `Images\` folder:** run `python -I step.py init "<image>" --design <Name>`. It starts SVG Creation for a **clicker** (flat) and its cards lead back here. Don't ask what it is for; don't read `SVG_Creation_Workflow.md`.
- **SVG set:** `G:\gimp-mcp\Projects\SVG\<Name>\Final\<Name>\` (one SVG per color). Drafts only → ASK the user which draft.
- **3D model:** the model FILE (`.glb` or `.blend` preferred: they carry colors; a `.blend` gives every mesh object that renders, material base colors; `.stl` / `.obj` = one color). Tripo exports work (holes in the mesh are fixed by a voxel remesh, 0.2 mm).

## Output

`G:\Blender\blender-mcp\Projects\Clicker\<Name>\vN\`:
- `<Name> Clicker <printer>.3mf`: plate 1 face/cap, plate 2 body (`<Name> Clicker - Face|Cap|Body` objects)
- `<Name> Clicker.blend` (collections Assembled, Print), `STL\`, `Images\` (layout, orient (3D), preview_front/angle/section/bottom/print)
- `Work\build.json` (sizes, colors, assign for renders), `Ad Images\` (renders, `Drafts\*_logo.png` watermarked), `Release\` (`<Title> <printer>.3mf` + description HTML)
- Final copy: `G:\Blender\blender-mcp\Projects\Clicker\Final\<Title>\` (release 3MFs + HTML, written by the release step)

## Model spec

- **Switch stack (MX):** floor 1.6, switch plate 10.2-11.7 (14.0 hole, clip pocket 15.0 below), housing top 18.3, stem top 23.3. Face/cap back rests at 19.3, pressed 15.3 (4 mm travel). Rim 20.4.
- **Face/cap socket:** 14.6 square pocket, 4.0 deep, Ø5.8 boss with a 4.25 x 1.4 "+" (MX stem). Cover over the pocket 1.6 → face 5.6 mm thick (0.6 color inlay).
- **Body:** art outline + 0.8 gap + 1.6 wall (closed 3.0), loop d11/d5 x 3.5 at the bottom (default top, `--tab-angle`), "TryCatch\nDesigns" 0.6 deep under the floor (mirrored, reads from below).
- **3D beam body (`--body beam`):** round flared stand instead of the cup: top d(post + 0.8 gap + 1.6 wall) at the rim, bell flare (`--beam-curve`, 1 = cone) to a flat `--beam-bottom-mm` (40) bottom, no loop, logo underneath only with `--logo`. The cap gets a round post (d = socket + corners, body color) under its balance point; the model is cut flat at the lowest height that covers the post; post = 5.6 + `--beam-post-mm` (1.0) = clearance under the model when pressed. Print: beam bottom down (no supports), cap post down (supports under the model).
- **3D base:** `cut` = model cut flat at the lowest height where the socket fits (only if ≤ 20% of the height); else `plinth` = 5.6 mm plinth under the whole model (model kept). The body follows the base outline.

## Steps

1. **Check the input.** The card lists the SVGs (flat) or the model (3D). Flat: look at `_check.png` / AllColors preview.
2. **ASK face direction (flat):** face down (art on the bed: glossy, colors 0.6 deep, no ironing) or face up (ironed top). Every design.
3. **3D: import + orientation.** `orient.png` shows front/side/top/3-4 views with the GLB colors. **ASK** the user: front + up right? colors right? Wrong → `--rot x,y,z` (degrees) and redo.
4. **Dry run.** Builds everything except the 3MFs. Every `@@ probe` must be OK, every `@@ part` `nonmanifold 0 degenerate 0`.
5. **Look at the images** (layout, preview_front/angle/section/bottom). Body follows the outline, loop outside, switch centered under the art, TryCatch logo readable from below (only with --logo), all colors there.
6. **ASK the user:** sizes (face/cap + body), colors, flat THIN LINES (thicken or 0.2), 3D base cut/plinth + supports, **which printer**. Changes → `step.py set --args` + back to the dry run.
7. **Build + optimize.** Writes the 3MFs per printer (A1 mini skipped above 4 colors: `A1MINI SKIP`), check_3mf must PASS with 0 FAIL.
8. **Report:** paths, face/cap + body sizes, colors (slot = color), supports, thin-line warnings, printers. Remind: test-print the body with a real switch first (fit).
9. **Bambu check (STOP):** user opens the 3MFs in Bambu Studio: 2 plates, colors right, slice OK. Re-saved file → `var resaved`.
10. **Renders:** spec written from the build (tabletop, 5 shots: hero3q, top, facefront, side, back). Test → **ASK** OK → final (watermarked `*_logo.png`).
11. **Release:** **ASK** the title (generic). The step writes the description HTML and the release 3MFs (`clean_3mf.py` + check + validate), then copies the release 3MFs + HTML to `G:\Blender\blender-mcp\Projects\Clicker\Final\<Title>\` (one folder per title).
12. **Log** row for the user + update `G:\Blender\blender-mcp\Projects\Clicker\Project.md`.

## Options

| Flag | Tool | What |
|---|---|---|
| `--width-mm` / `--height-mm` | flat | size (default width 45) |
| `--size-mm` / `--height-mm` | 3D | widest side (default 45) / height |
| `--switch choc` | both | low-profile Choc (untested) |
| `--tab-angle 90` / `--tab-shift` | both | loop direction (90 = top, 270 = bottom) / slide along the edge |
| `--logo` | both | engrave TryCatch Designs under the body: ONLY free MakerWorld designs (user says so). Default = none |
| `--thicken <Color>=0.3` / `--thicken-gap` | flat | widen thin lines (also the base color) |
| `--keep-main <px>`, `--merge`, `--outline`, `--body-color` | flat | art cleanup / colors (same as keychain) |
| `--rot x,y,z` | 3D | orientation in degrees |
| `--colors N` | 3D | filaments for the cap (default 4; A1 mini max 4) |
| `--base cut|plinth`, `--cut-mm` | 3D | base style / cut height |
| `--supports on|off` | 3D | override the auto support choice |
| `--body beam` / `--beam-bottom-mm 40` / `--beam-curve 2.2` / `--beam-post-mm 1.0` | 3D | flared round stand instead of cup + loop (user asks) |
| `--voxel 0.2` | 3D | remesh size for models with holes |
| `--split auto|<mm>` (+ `--split-joint biscuits|pins`) | 3D | cap prints as 2 halves, no supports. Joint = 2 printed biscuits (default, user 2026-12-17: alignment only, shallow; 10 + 6 mm long = fits one way) on the body plate; `pins` = 3 filament pin holes |
| `--separate "<object>"` | 3D | that model object prints as its own part (plate 3), chin glued into a pocket in the cap top |
| `--head-svg "<path>"` (+ `--head-svg-color`, `--head-svg-raise 0.6`, `--head-svg-width`) | 3D + `--separate` | user's SVG (e.g. eyes) = raised part in its own color, placed where the painted detail is; the part prints one solid color |
| `--cap-svg-top "<dir>"` / `--cap-svg-bottom "<dir>"` | 3D | cap paint from an SVG layer set (SVG Creation `Final\<Name>` folder, one SVG per color, names = build filaments). Canvas = cap's full XY square (centered), top view; bottom set seen THROUGH from the top. Mesh cut along the art edges (knife) + per-face color + despeckle (< 0.1 mm2) = crisp paint borders, shape unchanged. Split: each half uses its own side |

## Fixing problems

| Problem | Fix |
|---|---|
| `@@ probe ... FAIL` / `nonmanifold` / `degenerate` | 2 tries with a different `--close` (flat) or `--voxel 0.25` (3D), then ASK |
| `THIN LINES` (flat) | ASK: `--thicken <Color>=0.3` or 0.2 nozzle |
| `switch housing does not fit` | art too small/narrow: ASK for a bigger `--width-mm` |
| 3D model lies down / faces away | `--rot 90,0,0` / `--rot 0,0,180` then back prep3d |
| 3D colors wrong / too many | `--colors N`; user names a color → ASK |
| loop on the wrong side | `--tab-angle 270` (bottom), 0 (right), 180 (left) |
| 3D painted detail ragged (eyes, lines; zigzag edge, worse after slicing) / THIN WARN on it | ASK: user makes an SVG of that detail, gives the path → `--head-svg "<path>"` (`--separate` part only for now) |
| 3D cap paint ragged (lines/rings/dots zigzag in Bambu) | ASK: SVG of the cap top + bottom. Source = flat views of the art (e.g. concept Top/Bottom views) aligned to the model paint (`Scripts\cap_views.py` renders the model paint at exact scale), traced with SVG Creation (`--width-mm` = cap size) → `--cap-svg-top/-bottom "<Final dir>"` |
| A1 mini skipped | > 4 colors: fewer colors or another printer, ASK |

## Lessons learned

- Tripo GLBs are full of tiny open shells: voxel remesh + drop specks < 2 mm³ keeps one solid cap.
- `WARNING colors: ... ONE color`: a GLB from a .blend with Emission/toon materials comes out black (SpursAlien v1). Use the .blend.
- `.blend` input (2026-12-12): every renderable mesh object is joined, colors = material base colors. 5+ colors and the user wants an A1 mini copy → separate 4-color GLB + separate vN with `--colors 4` (SpursAlien 2026-12-12).
- Paint is per triangle: edges zigzag ~0.15 mm (voxel 0.2 mesh) and the slicer shows it (SpursAlien eyes 2026-12-13, user: "not professional"). Paint-edge smoothing (prototype) gained little. Fix = user's SVG → `--head-svg`: raised geometry edge is crisp. Painted detail the user accepts: THIN WARN is expected, tell the user.
- Cap paint (2026-12-13, SpursAlien v6): per-triangle zigzag on cap lines too. Fix = `--cap-svg-*`: knife the halves AFTER the split (split boolean on a knifed mesh lost 26% volume), each half its own side only (steep rim/lip faces picked the wrong side by normal sign = specks), despeckle ALL faces (groove faces fail the model-surface test -> base-color specks). Never sample steep faces offset (made raised dots ragged).
- Split halves joint (user 2026-12-17): filament pins do not hold/locate a round cap. Default = 2 biscuits (`cap_joint.py`, same slot shape as the sanitizer holder: chamfered mouth, peaked roof), long one at the front, short one at the back.

## Log

| Date | Design | Kind | Result |
|---|---|---|---|
