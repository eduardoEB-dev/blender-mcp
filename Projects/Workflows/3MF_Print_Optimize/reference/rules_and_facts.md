# 3MF Print Optimize - reference

Background only. The agent steps are in `../WORKFLOW.md`. Read a section here only when a step or a FAIL line points to it.

## Rules (what the analyzer applies, and why)

The metrics come from the mesh in its plate orientation:
- **shape:** how evenly the side walls face all directions. ≥ 60% coverage means *round*, ≤ 30% means *faceted*, anything else is *mixed*.
- **shallow slopes:** the share of the surface tilted 3–35° from horizontal, where layer steps show.
- **bed contact:** the area of faces lying flat on the bed.
- **overhang:** the area of downward faces flatter than 30° from horizontal.

| Condition | Settings | Why |
|---|---|---|
| Round or mixed sides | `seam_position=back`, `seam_slope_type=external`, `seam_slope_conditional=0`, `wall_sequence=inner-outer-inner wall` | Puts the seam on the back and scarf-blends it. The outer wall is laid against a finished inner wall, so the surface is smoother. |
| Faceted (boxy) | `seam_position=aligned`, `seam_slope_type=none` | The seam hides in a corner. |
| Tiny part (< 10 mm across) | no scarf and no wall-order change | The loops are too short for those to help. |
| `fuzzy_skin` on | no scarf or wall-order change | Fuzzy skin already hides the seam. |
| Shallow slopes > 30% and height < 40 mm | `layer_height=0.08` | Fine layers on a short part cost little time. |
| Shallow slopes > 15%, or round | `layer_height=0.12` (if it's above that) | Smaller stair-steps on curves. |
| Round with no flat top | `top_surface_pattern=concentric` | The top-surface lines follow the round outline. |
| Decorative / functional | `wall_loops` at least 3 / at least 4 | Walls that look even / walls that survive drops. |
| Functional | infill at least 15%, gyroid | Isotropic strength. |
| Overhang < 30° over 25 mm² (and over 1% of the area) | `enable_support=1`, `tree(auto)`, threshold 30, `support_on_build_plate_only=1` if the overhang is over the bed | Tree supports leave fewer scars on curved parts. If the overhang is over the part itself, the analyzer flags it instead (supports would mark the surface). |
| `support_critical_regions_only=1` with real overhangs | set it to `0` | Critical-only left the Cat brim underside sagging. |
| Support on but no overhang | `enable_support=0` | |
| Bed footprint < 0.5 mm wide (2 x area / outline), e.g. a thin ring under a hollow knob | keep supports on, flag | Elephant-foot compensation shrinks the first layer to nothing, and Bambu then reports an "empty initial layer" (Cat `20_KnobR3Cap`, 0.40 mm ring). |
| Bed contact < 30 mm² or height/width > 2.5 | `brim_type=outer_only`, width 3 (tiny), 5, or 8 (slender or very small contact) | Prevents tipping and peeling, especially on the A1 mini bed slinger. |
| **Top-heavy**: part > 1.5× wider than its bed footprint (ball on a ring foot, leaning halves) | `brim_type=outer_only`, width 8 on A1 / A1 mini, else 5; also bumps the brim above to 8 | Staff `TopBall` (Ø32 on an 18 mm ring) popped off the A1 mini with no brim: the contact (191 mm²) and height looked fine, but the mass sits wider than the foot and the bed slinger shook it loose. |
| A1 / A1 mini (bed slinger) | any brim the analyzer adds is 8 wide | The bed moves under the part, so tall or top-heavy parts get shaken. |
| No bed contact | flag only | The part starts on supports or an edge, so the orientation needs checking. |
| Several filaments on one plate | one `layer_height` for every object on the plate (the smallest) | The prime tower needs the same layer height for all objects. |
| Whole file in scope | global `precise_z_height=1` | More even layer spacing. |
| Any plate multi-color (painted or several filaments) | global `precise_z_height=0` (overrides the row above) | Precise Z gives objects different layer heights, so the prime tower gets much bigger (Bambu warns about this). Silences the Bambu warning; on the HB cup plate (1 object) it made no measurable change. Matters when one plate has objects of different heights. |

| Global `fuzzy_skin` on | global `none`, per-object `fuzzy_skin` only on parts meant to be fuzzy (clouds) | A global setting applies to every object. Cat file had it on everything by accident; the 2026-10-28 run kept it as a "user override" |

**Flags (manual, never automatic):** consider flipping (the top flat face is bigger than the bed contact); non-manifold edges (re-export a clean STL from Blender); too big for the printer; small part (turn on slow-down-for-cooling or print it with other parts); variable layer height (Bambu Studio → Variable layer height → Adaptive → Smooth, which can't be scripted reliably).

## Bambu 3mf facts (learned)

- A 3mf is a zip:
  - `Metadata/project_settings.config` (JSON) holds the global process, filament and printer settings. Per-extruder keys are lists. `different_settings_to_system[0]` lists the changed process keys.
  - `Metadata/model_settings.config` (XML) has `<object id>` entries whose `<metadata key value>` lines are the **per-object overrides**, plus `<part>` entries (normal, modifier, negative, support blocker or enforcer) and `<plate>` entries listing their `model_instance` object ids.
  - `3D/3dmodel.model` holds the build items (world transforms). The meshes are in `3D/Objects/object_N.model`.
- Per-object overrides show up in Bambu Studio's object list (the settings icon) and affect only that object. **Prefer them over global changes.** Plates are physically separate, so a per-object override is effectively a per-plate setting.
- These are global or per-extruder only, so put them in `plan["global"]`: `precise_z_height`, `outer_wall_speed`, `outer_wall_acceleration`, `print_sequence`. `apply_3mf.py` rejects them as object overrides.
- Remove sliced gcode after editing. The thumbnails stay stale until the user saves from Bambu Studio.
- **The seam can't be placed inside a part**: every layer's outer wall starts somewhere on the outside. Back plus scarf is as hidden as it gets. "Back" is +Y on the plate, so rotate the part to make its least-seen side face the back.
- Some layer lines on curves always show with FDM. To reduce them, in order: 0.12 → 0.08 / variable layer height → matte PLA → sand or paint.
- A part on a supported, domed underside (like the Cat brim) will always show some scars. The real fix is a model change, such as a flat-bottom variant.
- Shallow top slopes (0–15°) always show stair-step rings, even at 0.08. Cat brim fix = flat brim printed upside down (visible top on the bed): no supports, no layer lines.
- The analyzer counts short bridges (e.g. a 1.2 mm groove ceiling) as overhang and suggests supports: ignore when the span is under ~5 mm.
- **Placement:** objects whose XY footprints overlap (e.g. helix snakes nested to save room) get Bambu's "conflicts of gcode paths at layer N". Keep a 10–15 mm gap between bounding boxes (tree supports need room). Move = edit `<item transform>` x/y in `3D/3dmodel.model` (last 3 numbers = x y z).
- **Tall part on a tiny tip** (Staff snakes: 202 mm helix on 2 mm tail) → spaghetti on every plate type; no setting fixes it. Fix = cut level at a hidden spot, print halves on the cut face, filament pins. Cutting square to a leaning body is worse (centre of mass far off the face).
- **Ball / top-heavy part on a small ring foot** (Staff TopBall Ø32 on 191 mm² ring, A1 mini) popped off with no brim; the analyzer's brim rule missed it (contact > 30, ratio < 2.5). Now an analyzer rule (top-heavy row in the Rules table).
- **Color skins** (`Head_EyeL/EyeR/Smile` = head ∩ prism, ~1.2 mm curved shells) have no flat face: printed alone they sit on nothing. They belong *inside* the head object as parts (`merge_parts.py`), not on their own plate. Merging adds a filament to that plate → prime tower → clear its corner (`wipe_tower_x/y` per plate) and one layer height for the plate.
- Before flipping, check *where* the overhang is (z/r histogram of down faces): low near-bed underside = short hidden supports (keep orientation); shoulders/tops = visible scars. SnoopyCandle body peg-down cut overhang 4778 → 1237 but moved scars to shoulder tops → kept upright.
- Groove ceilings / recess tops on a vertical wall are short cantilevers, not bridges: supports off (they'd scar the grooves).
- `orient_objects.py` flip: a normal ~(0,0,1) with float noise gave a random-axis 180° turn (104×176 head became 149×159) → near-antiparallel now snaps to a clean flip about X.
- After a printer switch in Bambu the plates re-grid (stride = bed × 1.2: A1 mini 216, 256 beds 307); plate-local = world − (col·stride, −row·stride). Columns = ceil(√plates) (3 plates = 2 cols, 5–9 = 3).
- **Support top Z distance 0.275** (user pref, 2026-11-01): easier support removal than default 0.2. Set global `support_top_z_distance` on every file with supports.
- Bambu "N overhang regions could not get support" with visible full trees = small hidden regions (pocket ceilings, peg ledges, dome rim within ~0.3 mm of bed). Cluster the down faces (z, xy, area) to confirm before changing anything.
- **Copied/duplicated objects in Bambu don't always carry per-object overrides** (SnoopyCandle keys 35/37 came in bare) → a multi-filament plate gets mixed layer heights → prime tower error. Re-run the analyzer on the plate after the user adds parts.
- **Merged parts drift on Bambu save**: part `matrix` (model_settings) grew by one offset per save (SnoopyCandle eyes 4x/5x off head) while `3dmodel` component transforms stayed right. After every user save, check part matrix == component translation; reset if not.
- **Swapping a mesh in a multi-part object** (head + color parts): replace only that part's sub-object vertices with STL − its `source_offset`; works if the new STL bbox center is unchanged. Weld STL verts exactly (float32), not rounded: rounding merges near verts into fake multi edges. Drop duplicate triangle pairs (zero-thickness fins).
- **Multi-color with supports:** `flush_into_support=1` (Bambu default) + `support_filament=0` prints supports in the purge color (black supports on a white head = smudges). Set support/interface filament to the body color and flush into support 0. Translucent whites (PLA Basic Jade White) show infill/black through walls → recommend matte white.
- **X2D aux fan:** no custom gcode needed to explain it. Stock layer-change/filament-change gcode sets aux = `first_x_layer_fan_speed` for the first `close_additional_fan_first_x_layers` layers, then M142 chamber auto-cooling capped by `additional_cooling_fan_speed`. To keep aux off: that key = 0 on every filament in the 3mf (project filament copies ignore the user's library preset).
- **X2D aux fan OFF by default (user rule 2026-12-04):** aux cooling causes too many issues. `analyze_3mf.py` / `holder_optimize.py` set `first_x_layer_fan_speed`, `first_x_layer_optional_fan_speed`, `additional_cooling_fan_speed`, `optional_cooling_fan_speed` = 0 on every filament (`tmf_common.x2d_fan_off`). Part (toolhead) fan untouched. On only when the user says it's needed: `--global "additional_cooling_fan_speed=<pct>"`. `check_3mf` WARNs if any is non-zero.
- **Slicer CLI test:** `bambu-studio.exe --slice <plate> --debug 2 --outputdir <dir> --export-3mf out.3mf <file.3mf>` works on these files (~2 min). Read `result.json` warnings + gcode: time header, support extrusion by tool (`M620 S<n>A`, `; FEATURE:`), aux (`M106 P2`, `M142`).
- **Overrides survive Bambu saves, globals don't:** prefer per-object for anything that must stick (`support_filament`, `flush_into_support`). Changing a filament preset in Bambu also resets that slot's aux-fan keys.
- Check globals the user changed in Bambu (e.g. `support_critical_regions_only=1` globally): build on their saved file, override per object only where it causes defects.
- **PLA Silk is not allowed on Supertack** (`supertack_plate_temp` 0): slicer error -61 'Filaments are not compatible with the plate type'. Per-plate fix: `<metadata key="bed_type" value="Textured PEI Plate"/>` in the plate block (not `curr_bed_type`). **Superseded by user rule 2026-12-26: Supertack always, never Textured PEI. Silk = ASK the user.**
- **Switching printer by script:** flatten system profiles (`inherits` chain) over a single-extruder template. Filament lists = 3 per filament on P2S, with `filament_self_index` + `filament_extruder_variant` in step. `wipe_tower_x/y` are per plate, never variant lists. See `Glove\Scripts\p2s_build.py`.
- **Painted multicolor on a tall part:** swaps scale with layer count and purge dominates. Glove 101 mm: 0.12 = 30 h, 451 g; 0.16 = 22 h, 352 g; 0.20 = 18 h, 297 g. Slice 2 heights before accepting 0.12.
- `result.json` filament ids are renumbered per plate. Read `; filament:` in the gcode header instead.
- **Prime tower size on painted parts = swap count × flush volume**, not precise Z / infill flush. Count same-nozzle swap pairs from `M620 S<n>A` in the gcode; merging near-identical paint colors (two blues, black + navy) is the big lever, then layer height (fewer layers), then the flush multiplier (manual in Bambu Flushing volumes dialog).
- **More copies on a plate:** Bambu Studio has no add-instance / `+` (user 2026-11-21). Use right-click → Clone, then re-run the analyzer on the saved file: copies can come in without per-object overrides. Color swaps are shared across objects within a layer, so the tower barely grows with more cups.
- **Rule out hardware before blaming settings:** HB cup white defects (2026-11-21) were a cardboard spool dragging in the AMS (feed resistance → extruder issues), not the 3mf. Ask about spool/feed/moisture when a known-good file prints badly.

## Cooler Cups (user rule, 2026-11-27)
- Always functional: it holds a can of soda.
- Never supports on any cup part (cup, cap, handle, spigot, pins). The user prints them all without supports and they come out fine.
- The product is called "Cooler Cup" in every file name and text.

## Standing yeses (user rule, 2026-11-27, all files)
- Always rotate art to the front with the seam at the back. Don't ask.
- Always re-space plates whose parts are under 10 mm apart (target 15 mm). Don't ask.
- Cup lids/caps: the art is on the flat top, so the art rule does not apply. Turn the lid so the **straw hole is at the back (+Y)**: the seam then sits at the hole. `seam_orient.py` finds the hole on the bed face (round flat part, off-centre hole). In all the cup files so far the hole is already at the back, so no rotation is needed. (User, 2026-11-27: the old art rule turned the Woodstock cap +45 deg, which was wrong.)

## Keychains / plaques / signs with art on top (user rule, 2026-11-27)
- Spurs v4 Can Opener (X2D, PLA, 6 colours on 1 nozzle) came out bad: colour specks and blobs on the art, strings, rough tops. Cause: 220°C ooze at every swap, dragged over the raised art; 0.12 layers = more swaps; no ironing.
- `analyze_3mf.py` detects them automatically (body ≤ 12 mm tall, ≥ 3× wider than tall, thin parts or paint on top) and sets: `ironing_type=top`, 0.16 layers (never 0.12 on 0.4+ nozzles), global `reduce_crossing_wall=1`, nozzle temp capped at PLA 210 / PETG 240 (Silk keeps its own). Prints `keychain/plaque` in the plan.
- A part's bottom resting on another part's top (art on the body) is not an overhang. The analyzer used to count it and turned supports on for flat keychains.
- Can-opener slot (~10 mm roof over open air): the plan asks about supports. Bambu can bridge it, so supports OFF is fine.
- Bad keychain prints: tell the user to dry the filament too (strings and fuzz = moisture). Specks, blobs and strings alone are not a reason to switch nozzles.
- **Small letters/text (user, 2026-11-28): use the 0.2 nozzle.** On the 0.4 the TexasBasketballTeamColor_v4 Can Opener letters were too small to come out clean. Small text = 0.2 nozzle, even on keychains.

## 0.2 nozzle files (user, 2026-11-28)
- Usually the user re-saves the file in Bambu Studio on "X2D 0.2 nozzle", then asks to optimize it. Run `plan`/`run` with `--printer X2D --nozzle 0.2`. Never move a 0.2 file back to 0.4.
- **Suggest 0.2 for thin lines (user rule, 2026-12-02).** A 0.4 file with thin outlines or small text (under ~0.5 mm): tell the user and offer a 0.2 copy (`run <src> "<src name> 0.2 nozzle.3mf" --printer <P> --nozzle 0.2`). SisterHood holder: white P outline was 30% under a 0.42 line and printed as dashes; the 0.2 copy sliced solid. Classic walls + thin-wall detect off drop lines narrower than the line width.
- 0.2 limits: line width 0.22 (first layer 0.25), layer height **0.04 to 0.14 max**. The template process is `0.12mm Balanced Quality @BBL X2D 0.2 nozzle`.
- **Bambu error "Slicing failed because the extrusion line width is too small or the layer height is too large"** = a per-object `layer_height` above 0.14 is left over from the 0.4 run (it was 0.16). Do NOT hand-edit it. Run `optimize.py run ... --nozzle 0.2`: the analyzer sets the object to 0.12. Check the settings table: the `layer` column must be ≤ 0.14.
- For keychains/plaques on 0.2 the analyzer sets 0.12 layers, caps temp at 210 (PLA), and turns avoid crossing walls on. The 0.4-only "0.16 layers" rule does not apply.
- PETG on 0.2: `templates/X2D_0.2.json` has PLA slots only, so `plan` FAILs with `PETG ... not in template`. Ask the user (do not pick): (a) rebuild the X2D_0.2 template from their PETG 0.2 file for this run and restore it after (same as the 0.4 PETG run on 2026-11-27), or (b) skip the PETG file.
- Output name: default is `<src>_x2d_optimized.3mf`. If the source already ends in `_x2d_optimized_thumbnail`, the name gets doubled; that's fine unless the user asks to overwrite or rename.
