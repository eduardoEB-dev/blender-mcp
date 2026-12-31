# SVG Can Opener Workflow (SVG layer set → multi-color can-tab opener keychain)

**For Qwen and other agents:** the user gives you a **layer-set folder** (SVGs, one per color + `layers.json`). You turn it into a printable **can-tab opener keychain**: a flat body in the outline color, the art raised on top with **each color as its own part**, a **can-tab slot** on one flat side and a **keychain hole** on the opposite side. Output is a Bambu 3MF with filaments already assigned, plus STLs, previews and a .blend.

Do every step below without being asked. Stop and **ASK** only where a step says **ASK**. Never skip the dry run or the preview check.

## Why this workflow exists (read once)

The old example openers (`Projects\Can Opener\Example STL\`) were **one solid mesh**. Only the blue top layer was separate, so the Coke and the teal/pink/orange Spurs colors could not be printed in their own colors. This tool builds **every color as a separate closed shell and a separate 3MF part**, so each color prints with its own filament and needs no painting.

## Tools

Everything is in `G:\Blender\blender-mcp\Projects\Workflows\SVG Can Opener\`. Run with `python -I` (Python 3.11; needs `shapely>=2 numpy pillow`). Blender 5.x is found automatically under `C:\Program Files\Blender Foundation\`. Blender MCP is **not** needed: the script runs Blender headless.

| File | What it is |
|---|---|
| `step.py` | **Qwen: step runner, the only command you type.** `python -I step.py init "<layer set>" --design <Name>`, then follow each card (check → dry run → images → ASK slot → build → report → Bambu → validate → log). Output `Projects\Can Opener\<Name>\vN`. Config `steps.json`, hooks `flow_hooks.py`, engine `..\_runner\engine.py` |
| `can_opener.py` | **The build tool** (step.py runs it; by hand only without step.py). Reads the SVGs, sizes the art, ranks slot sides, calls Blender, writes the 3MF, then validates it |
| `opener_blender.py` | Blender half (called by `can_opener.py`; never run it yourself): extrudes, cuts the slot, exports STLs, renders previews, saves the .blend |
| `validate_3mf.py` | Mesh checker for the 3MF (open edges, bad edges, flipped shells). Run it again on any file the user re-saves in Bambu |
| `..\3MF_Print_Optimize\convert_printer.py` | Used by `can_opener.py` to fill in the full Bambu printer/filament settings (default X2D 0.4) |

```
python -I can_opener.py "<layer set folder>" [options]
```

## Input from the user

- **Layer set folder**, e.g. `G:\gimp-mcp\Projects\Spurs\Final\Spurs_v4` or `G:\gimp-mcp\Projects\Capibara\Final\Adorable Capybara`. It must contain `layers.json` and the `<Name>_<Color>.svg` files listed in it.
  - No `layers.json` → it isn't a layer set. **ASK** the user for the right folder, or make one with the SVG Creation workflow (`G:\gimp-mcp\Projects\Workflow\SVG Creation\`).
- Anything else (size, slot side, outline color) is optional; use the defaults below unless the user says otherwise.

## Output

The folder is `G:\Blender\blender-mcp\Projects\<Name>\`, where `<Name>` is the `name` value in `layers.json` (Spurs_v4, Capibara). Change it with `--out-dir`. If the folder already holds files that are not from this tool, the script stops: **ASK** the user before passing `--force` or choosing another `--out-dir`.

```
<Name>\
  <Name> Can Opener.3mf          <- the deliverable: 1 object, 1 part per color, filaments set
  <Name> Can Opener.blend        <- Body, each color, hidden SlotCutter/NotchCutter
  Project.md                     <- created if missing (repo rule)
  STL\<Name> Can Opener - Body.stl, - <Outline> art.stl, - <Color>.stl ..., - All.stl
  Images\candidates.png          <- slot side choices A/B/C drawn on the art
  Images\preview_top.png, preview_angle.png, preview_bottom.png, preview_slot.png
  Work\  job json, mesh json, seed 3MF (debug only)
```

## What the model is (dimensions copied from the working Coke opener)

| Piece | Spec |
|---|---|
| Body | Art silhouette with its holes filled, plus a **1.5 mm** border (`--border`). **4 mm** thick and flat on the bed. Printed in the **outline color** (filament 1) |
| Art | One closed shell per color standing on the body top. Outline color **0.8 mm**, others **0.6 mm** (`--heights`). The outline color wins overlaps and fills hairline gaps |
| Slot block | A **26 × 24 mm** solid block on the chosen side makes that edge dead flat for the slot |
| Can-tab slot | **20 mm wide, 2 mm tall (z 1–3), 21 mm deep**, with a 1 mm 45° flare at the mouth (floor and roof). The **finger notch** is 10 mm wide and cut through the 1 mm floor, ending round at 10.5 mm from the edge. Same as Coke |
| Keychain tab | **4 mm hole** in an **r4 tab**, 4 mm thick, flush with the bottom. Sits **opposite the slot**. The hole is kept **≥1 mm clear of the body**, so a key ring can thread through |
| Size (default) | The art box is about **2000 mm²**, with the long side ≤ 70 mm and the short side ≤ 33 mm. That lands between the Spurs example (59.7×31.1) and Coke (74×36). Spurs_v4: art 62.9×31.8. Capybara (tall art): art 33.0×45.2, body 36×55 |
| Filaments | 1 = outline/base color, then the other colors in `layers.json` order. The hex colors come from `layers.json` |

**Outline / base color** (`--outline`): this is the body color. By default the script picks Black if present, else White, else the **darkest** color. Capybara → Brown2 (dark brown), which is correct. For Spurs_v4 the keyline is **White**, so pass `--outline White`. If the logo has a clear keyline/outline color different from the default, pass it. If it isn't obvious, **ASK**.

## Picking the slot side (important)

### Rule 1: the slot goes on a SHORT END (lever rule). This beats flatness.
A can opener is a **lever**: the slot hooks the can's pull tab, and the user pushes down on the **far end**. So:
- **Slot on a short end** (the long axis points away from the slot): the whole body length is the lever, so it's easy to lift the tab. The body points away from the tab, so it clears the can top. **Correct.**
- **Slot on a long side** (e.g. the bottom of a wide banner like Spurs): the lever is only as long as the body is tall, and the long body sticks out sideways over the can, where it hits the rim and the can top. **Wrong**, even when that side is the flattest.
- Wide logo or text (Spurs, Coke): the slot goes on the **left or right end**. For text, the start of the text (left of the first letter) is a good default. Example: Spurs = left of the "S", keychain on the right end.
- Tall logo (Capybara): the long axis is vertical, so the slot goes on the **bottom or top end** (Capybara = bottom, under the belly).
- Near-round logo (aspect < 1.15): there's no long axis, so pick by flatness only.

The script finds the long axis (the long side of the smallest rotated box around the body) and prints it, e.g. `long axis: 0/180 deg, 65.9 x 34.8 mm (aspect 1.90)`. Every side gets a penalty of `--lever-weight` (default 1.0) mm² per degree away from the nearest long-axis end.

### Rule 2: among the ends, the flattest wins
The script tries every direction (every 5°) and measures how much material it must **add** to make a flat 26 mm edge there. Less added means a flatter side. It keeps the 3 best sides at least 45° apart, as **A, B, C**. Each candidate line says `END (long lever)` or `SIDE (short lever, body hits can)`.
- **Never recommend a `SIDE` candidate.** If A is a `SIDE`, something is off (odd shape): **ASK** the user.
- If the build prints `WARNING: slot is .. deg off the long axis`, stop and **ASK**.
- `--prefer-angle` (optional, no default) adds a lean toward one side, e.g. `--prefer-angle 180` to break a tie toward the left end.

- `candidates.png` shows the art with the three 26×24 slot blocks drawn as boxes, labelled A (red), B (blue) and C (green). The slot mouth is on the box side nearest the letter.
- Angles: 0 = right, 90 = top, 180 = left, 270 = bottom.
- Typical results:
  - **Spurs_v4**: A = left end (195°, 12.2 mm² added, END), B = right end (330°, SIDE/borderline), C = top (65°, SIDE). Build **A**. An earlier version put the slot on the bottom (long side), and the user rejected it: it would hit the can.
  - **Capybara**: A = bottom (270°, 12.6, END) under the feet and belly, B = top (90°, 63.6, END), C = right (SIDE).
- **ASK the user which candidate (A/B/C)** after the dry run. Show `candidates.png` and say which is recommended (A) and why (mm² added). Exception: if the user already named a side, use it (`--opener-angle`).

## Steps

1. **Check the input.** Read `layers.json` (name, colors + hex, size). Look at the layer set's `_check.png` if there is one. Decide the outline color (see above; **ASK** if unclear).
2. **Dry run.**
   ```
   python -I can_opener.py "<layer set>" --dry-run [--outline <Color>]
   ```
   Read the printed lines: `art:` size, the candidate list, `slot:`, `body:` size, `keychain hole:`, and the six `slot probe` lines. **All six probes must say OK**. Any `FAIL` means the slot is not built right: stop and report it.
3. **Look at the images** (open each PNG):
   - `candidates.png`: are A/B/C sensible?
   - `preview_top.png`: are all colors present and nothing missing? Compare with `_check.png`.
   - `preview_angle.png`: is the slot side flat, and is the tab opposite it?
   - `preview_slot.png`: do you see the dark slot opening and the round finger notch?
   - `preview_bottom.png`: is the bottom flat and in one piece, with the keychain hole open?
4. **ASK the user**: "Slot on A (recommended, <side>), B (<side>) or C (<side>)? Size <body W×H> mm OK?" Attach or point to `candidates.png` and `preview_angle.png`.
5. **Adjust** if needed (see Options) and dry-run again until the user is happy.
6. **Build.** Run the same command without `--dry-run`, adding `--opener <letter>` (and `--force` if the folder already has a previous run of this tool). Require **all** of these:
   - every `@@ part ... nonmanifold 0`
   - all `slot probe ... OK`
   - `3MF validation PASS`
   - `wrote ...\<Name> Can Opener.3mf`

   If any is missing, the 3MF was not published. Report the lines above the failure.
7. **Report back**:
   - the 3MF path
   - body size (W×H×4 mm + art height)
   - slot side and angle, and tab position
   - the filament list (`filaments: 1=... 2=...`)
   - validation PASS
   - the preview images

   Say that a Bambu Studio check and a test print are still pending.
8. **Bambu check** (user, or you if Bambu is available):
   - Open the 3MF and check the object shows N parts with the right colors and no repair warnings.
   - Slice and confirm the slot is a clean 2 mm gap (layer view, z 1–3 mm).
   - If the user re-saves the file, run `python -I validate_3mf.py "<file>"` on it again.
9. **Log** a row at the bottom of this file. Update `Projects\<Name>\Project.md` (`Current part` / `Next`).

## Options

| Option | Effect |
|---|---|
| `--dry-run` | Candidates, previews and STLs only; no 3MF, no .blend |
| `--opener A\|B\|C` | Which slot candidate to build (default A) |
| `--opener-angle 270` | Force the slot side by angle (0 right, 90 top, 180 left, 270 bottom). Overrides `--opener` |
| `--opener-shift 5` | Slide the slot along its edge in mm (+ = counter-clockwise around the body) |
| `--lever-weight 1.0` | Penalty in mm² per degree away from a long-axis end (lever rule). `0` = pure flatness (don't, unless the user asks) |
| `--prefer-angle 180` / `--prefer-weight 0.1` | Optional extra lean toward one side (no default) and how hard |
| `--tab-angle 90` / `--tab-shift -4` | Keychain tab direction (default: opposite the slot), slide it sideways in mm |
| `--width-mm 62` / `--height-mm 32` | Art size (only one of the two; the aspect ratio is kept). Default: auto size |
| `--outline White` | Body/base color: wins overlaps, fills gaps |
| `--heights "White=0.8,Pink=0.6"` | Raise per color above the body top, in mm |
| `--border 1.5` | Body edge outside the art, in mm |
| `--clean-px 0.5 --min-area-px 10` | Keep finer details (defaults 1.5 / 200 svg px). Use this when small pieces vanish (Spurs needs it: spur rowel, thin grey lines) |
| `--printer X2D\|A1mini\|A1\|P1S\|P2S` / `--nozzle 0.4` | Bambu printer template for the 3MF settings |
| `--out-dir DIR` / `--blender EXE` / `--force` | Output folder, Blender path, overwrite |

## Fixing problems

| Problem | Fix |
|---|---|
| `WARNING: color X vanished in cleanup` or small pieces missing in `preview_top.png` | Add `--clean-px 0.5 --min-area-px 10` |
| `WARNING: a lot of material added` / an ugly block sticking out on the slot side | Choose another candidate, or `--opener-shift` to slide it to a flatter spot. Show the user `candidates.png` |
| Slot side the user wants isn't in A/B/C | `--opener-angle <deg>` (look at the art: bottom = 270) |
| `slot probe ... FAIL` | The body is too thin there for a 26×24 block. Use a different side or a bigger `--width-mm`/`--height-mm`. Never deliver with a FAIL |
| `art color X reaches the keychain hole` / tab in a bad spot | `--tab-shift` or `--tab-angle` |
| Body much bigger than 74×36 | Fine for tall art (Capybara 36×55). If the user wants it smaller, use `--height-mm` (keep art ≥ ~28 mm on the slot side; the block is 26 mm) |
| `non-manifold parts after Blender` | Usually zero-width slivers in the SVG. Try `--clean-px 1.0`, else fix the layer set |
| `already has other files` | The output folder belongs to another project: **ASK**, then `--out-dir` |
| `convert_printer failed` / no template | Pass a printer that has a template (X2D, A1mini, A1, P1S, P2S) |
| `3MF validation FAIL` | Read the per-object counts printed above it, report them, don't hand over the file |

## Lessons learned

- **One solid mesh can't be multi-color.** Every color must be its own closed shell **and** its own 3MF part with its own filament (the reason the Coke/Spurs example STLs failed).
- Colors **touch** the body top (z = 4); they don't sink into it. Separate parts must not overlap, because Bambu would have to decide which part wins.
- The slot needs a **truly flat** edge. The tool clips only under the slot block so the rest of the outline stays untouched. An earlier version clipped across the whole body and cut a piece off the logo.
- **Lever rule (user feedback, Spurs_v4):** a slot on the long bottom side was flattest but wrong: short lever, and the wide body hits the can. The slot must be on a short end of the long axis, with the keychain on the other end. Flatness only decides between the ends.
- Concave sides (Spurs bottom arch) get two small "feet" each side of the slot mouth where the block fills the curve. That's expected.
- The slot probes check 6 points: slot gap and notch must be empty; roof, floor and side/back walls must be solid. This catches a boolean that silently failed.

## Log

| Date | Layer set | Output | Result |
|---|---|---|---|
| 2026-11-27 | `G:\gimp-mcp\Projects\Spurs\Final\Spurs_v4` (`--outline White --clean-px 0.5 --min-area-px 10`) | `Projects\Spurs_v4\Spurs_v4 Can Opener.3mf` | Tool test by Claude. Art 62.93×31.78, body 65.9×39.7×4, slot A bottom 260° (16.6 mm²), tab top, 6 filaments, validation PASS, probes OK. Not printed |
| 2026-11-27 | Spurs_v4 rebuild (same options) | `Projects\Spurs_v4\Spurs_v4 Can Opener.3mf` | User: the bottom slot hits the can, it should go left of the "S". Added the lever rule. Now slot A = left end 195°, tab = right end 15°, body 69.1×34.8×4, validation PASS, probes OK. Not printed |
| 2026-11-27 | `G:\gimp-mcp\Projects\Capibara\Final\Adorable Capybara` (defaults, base Brown2) | `Projects\Capibara\Capibara Can Opener.3mf` | Tool test by Claude. Art 33.0×45.2, body 36.0×55.2×4, slot A bottom 270° (12.6 mm²), tab top, 5 filaments, validation PASS, probes OK. Not printed |
