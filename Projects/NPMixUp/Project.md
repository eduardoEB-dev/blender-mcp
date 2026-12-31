# NPMixUp — North Pole Magic Mix-Up trophy

## Context
- Blend: `G:\Blender\blender-mcp\Projects\NPMixUp\Blender\MixupTrophy.blend`
- Current part: DONE (user 2026-12-27): elves printed great and were given out. Nothing open. Next: none.
- Before: ELF SPLIT 55 % (2026-12-15) -> "## Elf split" + `cards1/START.md` (Qwen). Before: RIBBON FLAT reprint (2026-12-11) -> "## Ribbon FLAT". Before: ELF REPRINT 0.2 + MACHINE dark-under fix, waiting for user pick C / C2 (2026-12-11). Before: PUZZLE SPLIT (elves + machine in max 2-colour pieces, 13 girls + 1 boy) -> "## Puzzle split". Before: PRINT PREP (user 2026-12-10: ribbon "looks fantastic", export OK) -> "## Print prep". Ribbon DONE. Cog DONE + user 2026-12-10: "looks amazing, I am blown away". Machine, Elf Boy, Elf Girl, Cog, layout = DONE. Shown now: girl (`NP5_Elf` + `NP7_Backing_Girl` + `NP7_Machine` + `NP7_Cog`); hidden: `NP6_Elf` + `NP7_Backing_Boy`. Earlier done: name plates, base assembly, SVGs. Trophy refs full res: `STL/MixUpTrophy1 - Ind.stl`, `STL/MixUpTrophy2 - Ind.stl`.
- Base done → `STL\Base\NPMixUp_Base.stl` (+ `NPMixUp_Body_full.stl`, `NPMixUp_Pin_x2.stl`). Qwen doing name plates 0.2 nozzle 3MF.
- Banner done → `STL\Banner\NPMixUp Banner A1 mini.3mf` (fil 1 cream, 2 yellow, 3 red; check PASS). Body w/ flat banner glue face → `STL\Base\NPMixUp_Body_noBanner.stl` (not final, elf + colours pending).
- Current (2026-12-09): rebuilding ALL pieces from scratch (not from AI mesh). Start = ribbon from `Images\The Great North Pole Magic Mix-Up Ribbon.png`, match image exactly, clean font letters. Later: same for other pieces, then indent them into a base.
- Next (2026-12-16): reprint faces in BURLYWOOD (black mouth, white tongue, inlays, 14h19), then bodies + hats on X2D; hair done. Earlier (2026-12-15): MERGED elf set (HANDOFF.md "MERGED SET"): user prints `STL/Size55/Split/Merged/` faces 13h41, bodies 3h29, hats on X2D; brown hair printing on A1 mini; then glue, paint tongues red. Before (2026-12-13): A1 mini prints ALL 13 backings (12x `Backing Girl x1 A1mini.3mf` + new `STL/Size55/Backing/NPMixUp55 Backing Boy x1 A1mini.3mf`, 0h51, PASS; plan `backing1boy` in s55_seed.py), X2D = elves only. PrintStep.md A1 steps 6-7.
- Before (2026-12-12 16:30): delivery POSTPONED to next week; elves stay 0.2 (`STL/Size55/Elves/NPMixUp55 Elves x14 X2D 0.2 nozzle skin core.3mf`, 46h45, slot 1 = SKIN) after machines x6. Done: cogs, ribbons 5 (2nd 5 printing), fit test A OK (test backing kept = 13 backings left). 0.4 elf fixes (E2 halves black, eye/mouth insert idea) dropped. Then the 55 % set, order + checkboxes in `G:\Blender\blender-mcp\Projects\NPMixUp\PrintStep.md`, all plates ready. ALWAYS save the blend after each change. Deadline postponed to week of 2026-12-14.
- Later: body split / colours; elf insert (girl elf from Trophy1, boy for Samson).

## Elf split (2026-12-15) - pieces cut, fit test file ready, plates = Qwen cards1
- WHY: 0.2 whole-elf print (14) came out with pink right cuffs + eye whites: red + white + black on the aux nozzle, flat flush 280 for every pair. See `Retrospect/RETROSPECT.md`. Regrouped reprint = 64-77 h -> too late for Thu 2026-12-17 15:00.
- USER: split, big pieces 0.4, small 0.2, A1 mini + X2D (both have 0.2 + 0.4), glue into the EXISTING backing, mouth separate, face = beige + white (main), black (aux).
- PIECES: girl 9 (Hat, Tuft, Bell, Hair, Bangs, Face, Body, Button, Mouth), boy 6 (Hat, Bell, Hair, Face, Body, Mouth). 0.2 mm between neighbours, 0.15 round the mouth, holes for the printed backing's nubs. Boy face: 2 nonmanifold edges.
- REBUILD: `python -I Scripts/s55_split_2d.py` -> headless `Scripts/s55_split_build.py` -> `python -I Scripts/s55_split_plates.py` -> cards1. Blend `Blender/NPMixUp_Split55.blend`. Preview `Renders/2026-12-15_elf-split/`.
- `Scripts/s55_nozzle_split.py` = manual main / aux grouping (last arg 0 = keep flush).

## Ribbon FLAT (2026-12-11) — files made, user to print on A1 mini
- USER photo: gold "Magic Mix-Up" lumpy. Cause: letter tops followed the domed red (each letter over several 0.16 layers -> tiny top islands, concentric top pattern). USER: letters flat, then "make the ribbon flat as well as the stars, keep the edges beveled" -> flat terraces, flat stars, reprint all 14.
- Variant `d17f` (env FLAT=1 in `ribbon_deep_2d.py`): panel one flat level 17 above navy (no bow, no dish), GLB round edge kept; tails flat as before; letters flat (all tops 11.55 mm at 55 % = on the layer grid); rims / border flat; stars flat top at the old apex height + 0.8 chamfer (`flatstar` in ribbon_deep_build.py). Same outline -> clips / backings / elves untouched.
- In the blend (headless, saved): NP3_* = d17f. Dome back: place NAME=d17s. Old print / s55 npz: `Work/Backup_2026-12-11_ribbon-dome/`.
- Print: ribbon-only print_build (skip elves / backings), top_surface_pattern=monotonicline + ironing_type=top per object. Files `STL/Size55/Ribbon/NPMixUp55 Ribbons x5 A1mini flat.3mf` (print 2x) + `... x4 A1mini flat.3mf`. Old non-flat ribbon files = don't print.
- REBUILD: `FLAT=1 sh Scripts/ribbon_deep.sh d17f 17 5 4` -> headless place + print_dump (NP3 only) -> `print_filler.py` -> print_build ribbon part -> `s55_parts.py Ribbon_Red Ribbon_Cream Ribbon_Gold` -> `s55_seed.py ribbons5|ribbons4` -> `s55_run.py ... A1mini 0.4 125,127|72.5,128.01 --override "<id>:top_surface_pattern=monotonicline;<id>:ironing_type=top"` ids 1000..
- STAR / SWOOSH CHANNEL (user 2026-12-12 screenshot): old 0.15 clearance (stars were own pieces) + swoosh round edge = groove. FLAT now adds `gapfill` (2D: 1 mm closing of border + swoosh + stars, only at swoosh-star joints, + swoosh edge squared within 0.7 of a star), gold, top = swoosh top (20 from back), cut out of the red. Render `gapfill_oblique.png`, `gapzoom_front.png`.
- `Scripts/s55_flat_letters.py` = snaps letter tops of a CURVED ribbon flat (not needed for d17f).
- Renders `Renders/2026-12-11_ribbon-flat/` (old_vs_flat_*, flat_stars_*).

## Machine black see-through (2026-12-11) — fixed files made, not printed, user to check
- USER: "a lot of black behind the gold and green" on the machines. Cause = geometry: navy ledge = 1.5 mm slab under the whole machine, walls + back painted navy -> slicer fills layers < 1.5 navy; bolts / clouds / pipe edges stand only ~0.9 above it. Crack floor sloped 6.06-6.42 -> 2 slice planes cut it -> black 4x wider than the crack under the green.
- Slicer-only fixes tested, NOT good: BASE gold alone ~no change; max_width 1.2 = green only 0.32 mm over gold; 2.5 / 4 no gain.
- FIX `Scripts/s55_core.py MachineP` -> `Work/s55_MachinePc.npz` (paint only, front unchanged): ledge walls < 1.45 + back faces = colour of the front face above; dark detail walls = neighbour colour; crack floor snapped flat to h 6.28 (max move 0.22).
- Result (G-code): navy under gold 25 -> 5 %, under white 34 -> 0 %, black under green 16 -> 0 %. Small navy spots left in the bolts. Side effect: ledge outer wall above the pocket (0.4 mm strip) partly gold / white instead of navy.
- FILES `STL/Size55/Machines/NPMixUp55 Machines for globe insert 1 x8 X2D colour core.3mf` 11h35, `... 2 x6 X2D colour core.3mf` 10h21. Slots CHANGED: 1 gold, 2 green, 3 white, 4 navy, 5 red, 6 black. check_3mf = only false FAIL "art faces 28 deg" (seam heuristic, same orientation / seam as the approved file); slice OK.
- REBUILD: `python -I Scripts/s55_core.py MachineP` -> `BASE=NP5_Gold python -I Scripts/s55_seed.py machinesPc|machinesPc6 <seed>` -> `s55_run.py <seed> <final> X2D 0.4 185,180|108.25,172.85 --override "<id>:ironing_type=no ironing;<id>:sparse_infill_density=10%"` (ids 1000..), copy fin.3mf by hand (false FAIL).
- Proof `Renders/2026-12-11_machine-black/machine_under_old_vs_new.png`.

## Elf black see-through (2026-12-11) — fixed file made, not printed
- USER: printed 0.4 elves show black through the skin round eyes / mouth. Cause: `mmu_segmented_region_max_width` 0 = painted colours fill inward without limit; black filled under the domed face, thin skin over it. Also base (unpainted) = green.
- USER: reprint in 0.2 (X2D dual 0.2 nozzles), knows it takes longer.
- FIX: base = SKIN (env `BASE=NP5_Skin` in s55_seed.py, all else painted) + `mmu_segmented_region_max_width` 1.0, interlocking depth 0 -> every colour = 1 mm shell over a skin core.
- FILE `STL/Size55/Elves/NPMixUp55 Elves x14 X2D 0.2 nozzle skin core.3mf`: PASS (thin-line WARNs as before), CLI 46h45. Slots: 1 skin, 2 green, 3 red, 4 brown, 5 white, 6 black, 7 gold (ORDER CHANGED). Black 7.9 -> 6.5 g, skin 28 -> 62 g.
- Proof `Renders/2026-12-11_elf-black/old_under.png` vs `new_under.png` (colour 0.4 / 0.8 / 1.2 mm under the top, from the G-code; `Scripts/s55_under.py`). Old = black blob under the cheek / mouth; new = skin, black only round the mouth walls.
- REBUILD: `BASE=NP5_Skin python -I Scripts/s55_seed.py elves_fine <seed>` -> `GL='{"mmu_segmented_region_max_width":"1.0","mmu_segmented_region_interlocking_depth":"0"}' python -I Scripts/s55_run.py <seed> <final> X2D 0.2 170,193`.
- Old 0.4 + old 0.2 elf files still have the problem.
- 0.2 elf fix checked from the front: only ~1 % of the visible surface changes (small edges by chin / hands); `Renders/2026-12-11_elf-black/front_elf02.png`.
- 0.4 BACKUP elves: the 1 mm cap is BAD at 0.4 (9 % of the front changes, skin streaks in the hat / hair; `front_elf.png`). 2 mm cap (E2) or repaint (E3, `s55_core.py`, plan `elvesc`) only halve the black under the skin. No clean 0.4 fix yet. Candidates `Work/s55_cmp/E*.final.3mf`.
- MACHINES (taken over from another chat 2026-12-11): user saw black / navy behind the gold + green. Candidates in `Work/s55_cmp/` (plate 1 x8 only), pictures `Renders/2026-12-11_elf-black/machine_*.png`, `front_machine.png`:
  - A = old file. B / D = width cap: BAD (8-9 % of the front changes colour).
  - C = other chat's repaint (`s55_core.py MachineP`, gold core): navy / black under light colours ~gone, BUT the thin navy outline round clouds / lightning / pipe turns white / gold (3.2 % of the front). False check FAIL "art faces 28 deg" (orientation same as old).
  - C2 = repaint with `LEDGE=1.05 DARKW=NP5_Black SUF=2` (ledge band above the pocket stays navy, only black walls repainted) -> plan `machinesPc2`: outline kept, crack black gone from under the green (14 -> 0 %), but navy still under thin gold bolts (14 -> 10 %). 12h31, PASS.
  - Run: `BASE=NP5_Gold python -I Scripts/s55_seed.py machinesPc2 <seed>` -> `s55_run.py <seed> <final> X2D 0.4 185,180 --override "<id>:ironing_type=no ironing;<id>:sparse_infill_density=10%"` ids 1000-1007 (plate 2: machinesPc26, 1000-1005, tower 108.25,172.85).
  - Measure: `s55_under.py <sliced.3mf> <png> <box> auto` -> `s55_darkdepth.py` / `s55_frontdiff.py`.
  - WAITING: user picks C or C2, slices them to double check. Then plate 2 + final files.

## Girl ledge removed (2026-12-10) — DONE, saved, user: "looks fantastic"
- Tripo girl had a ~1 mm navy sticker ledge, boy not. Now trimmed at the colour edge; low edges (hat, bell, hair, ear tip sat up to 1 mm BELOW the backing face) lifted up to 2.3 mm, fading inward; walls in part colour; navy only on the hidden back. Elf ~1 mm smaller all round, gap to machine up to ~1.5 mm, machine + boy untouched. Her backing rebuilt (173.6 x 188.2).
- REBUILD: `sh Scripts/girl_ledge.sh` -> bx `Scripts/save_blend.py`. Knobs on line `TGT, FADE, RND, INSET, SM` in `girl_ledge_field.py`. Source = elf WITH ledge (`Work/tripo_color_*`, `tripo_labels.npz`, backup blend) -> don't re-dump colours from the trimmed elf, don't delete the backup.
- REVERT (tested): `sh Scripts/girl_ledge_revert.sh` -> bx `Scripts/save_blend.py`. Only swaps her + her backing, rest of the blend stays. Backup: `Blender/Backup_2026-12-10_girl-ledge/`. After the cog is in: also rebuild her backing (final -> backing.py -> build), the backup one has no cog.
- After a full machine_rebuild.sh / tripo_elf_cut.py: run girl_ledge.sh again.
- Renders `Renders/2026-12-10_cog/`: `sheet_girl_before_after.png`, `sheet_girl_close.png`.

## 55 % SIZE = GO (user 2026-12-10): new files only, full-size files stay as they are
- Everything scales, base + name plates too. Files: `STL/Size55/`, blend `Blender/NPMixUp_Size55.blend` (world = full-size world x 0.55). Elves + machines print WHOLE (no puzzle).
- READY, PASS + CLI slice: `STL/Size55/Base/NPMixUp55 Bases x14 X2D.3mf` (7h19, 171 g, 6 % infill) and `STL/Size55/NamePlates/NPMixUp55 NamePlates x15 A1mini 0.2 nozzle.3mf` (4h04, silk gold, Textured PEI, ironing; all 15 names).
- Base 82.9 x 28.05 x 14.7. Pocket for plate 52.8 x 10.23 (+0.15/side, 0.82 deep). SLOT needs a backing tab 55 x 4.0 x 6.0, front face at y -39.05 (= backing 4 mm thick, not 3.3). Names 12 % bigger than plain 55 %, strokes thickened to ~0.44.
- Rebuild: headless `Scripts/s55_base.py` -> `python -I Scripts/s55_base_3mf.py <seed>`; `python -I Scripts/s55_nameplates.py` -> `s55_nameplate_3mf.py <seed>` -> optimize (nozzle 0.2, ironing_type=top) -> nameplate_finish.py -> apply_3mf.py -> check.
- ALL PLATES MADE, PASS + CLI slice (0.16 layers, 10 % infill, no ironing; backings 0.2 / 8 %): X2D `Elves/... Elves x14` 16h02 (13 girls + boy), `Machines/... 1 x8` 12h07 + `2 x6` 10h08, `Backing/... Girl x4` 3h17 (print 3x) + `Girl+Boy` 1h42. A1 mini `Cog/... x14` 3h16, `Ribbon/... x5` 7h47 (2x) + `x4` 6h48, spare `Backing Girl x1` 0h50. Sum X2D ~57 h with bases, A1 mini ~30 h with name plates.
- Elves with 0.2 nozzle = 46h51 (file is there too, with ironing) -> X2D ~88 h, misses Sunday; told user, 0.4 recommended.
- Thin details (paint only, `Scripts/s55_parts.py`): girl's lashes + bell mark widened, small globe stars bigger, swoosh white only in the wide bend, boy's button sliver green. Backing 4 mm, nubs d2 x 0.6, pocket gap 0.14+ everywhere, 0 crossings.
- GLOBE INSERT (user 2026-12-10: Neon City silk, own piece, 0.2 nozzle): globe + white rim + stars + swoosh = D shape 22.2 x 14 x 3.9, glued in a pocket of the machine (floor 0.96 above its back, 0.15 gap, no nub). `Globe/NPMixUp55 Globes x15 A1mini 0.2 nozzle.3mf` (14 + 1 spare, slot 1 = PLA Silk 230 C, Textured PEI) -> print right after the name plates. Machines = `Machines/NPMixUp55 Machines for globe insert 1 x8` 12h03 + `2 x6` 10h01 (6 colours, no purple). One-piece machines = `Machines/One-piece backup/`, don't mix.
  - Rebuild: `s55_parts.py Machine` + `s55_parts.py Machine --fine` -> `s55_globe_2d.py` -> headless `s55_globe.py` (run after s55_backing.py, which empties the blend) -> seeds `globes`, `machinesP`, `machinesP6` -> `SILK1="@BBL A1M 0.2 nozzle" s55_run.py ...`. Globe turned -120 on the plate, else check_3mf FAILs (art side).
- REBUILD: `python -I s55_parts.py` -> `s55_backing_2d.py` -> headless `s55_backing.py` (writes the blend, fit test) -> `python -I s55_seed.py <plan> <seed>` -> `python -I s55_run.py <seed> <final> <printer> <nozzle> <tower x,y or -> --override ..` (checks, slices, draws the print lines `Work/*_lines.png`) ; render `s55_render.py`.
- USER asked: half size / 13Chime size? 13Chime clock = 85 x 112 mm; ours at 55 % = 108 x 103 (full = 196 x 188). On the same base: 127 mm tall vs 205.
- Compare renders: `Renders/2026-12-10_size-compare/` (`Scripts/size_compare.py` -> `size_compare_labels.py`).
- CLI times at 55 %, X2D: 12 elves whole 15h31, 6 machines whole 11h09, 6 ribbons 8h39, 4 backings 3h06, 14 cogs 3h15.
- (Old plan to reuse the full-size base dropped.) Lashes (~0.3 mm), globe stars, gauge marks need thickening.
- BASES: user set infill 15 -> 6 %: 4 per plate 11h01 -> 7h03 (CLI same: 7h02, 231 g -> 182 g). 14 bases at 6 % = about 25h X2D.

## Puzzle split (2026-12-10) — pieces + plates made, not printed yet
- USER: no way by Sunday with 7-colour plates -> elves + machine as separate pieces, max 2 colours each, own nub + indentation, glued like a puzzle. Old plates stay as they are. TOTAL = 14 trophies: 13 girls + 1 boy. 1 X2D + A1 MINI. Machine supports ON. Glacier plate.
- PIECES: Girl 13, Boy 10, Machine 14 (`Work/puzzle_{Part}_{Piece}.npz`, blend `Blender/NPMixUp_Puzzle.blend`). Straight cuts seen from the front along the colour borders, ~0.22 between neighbours. Base pieces stand on the backing (nub d4 x 1, small d2.5 x .8); eyes, mouth, gauge, needle, red button, stars, swoosh, crack = tiles in pockets of their host (0.15 gap, mini nub d2 x .6; swoosh + crack no nub).
- Hidden gaps (under bow, ear, pipes, gauge) filled solid = almost no supports (boy has a bit at the edges). Boy's sliver of a gold button (1 mm2) = green now.
- NEW BACKINGS needed: `STL/Print/Puzzle/Backing {Girl,Boy} Puzzle X2D.3mf` = old backing + the machine's navy ledge + a nub per piece. Old backings don't fit the puzzle pieces.
- Checked: 0 nonmanifold, 1 body each, nothing crosses in either backing.
- REBUILD: headless `puzzle_map.py` -> `python -I Scripts/puzzle_2d.py` -> headless `puzzle_build.py` -> headless `puzzle_check.py` -> `python -I Scripts/puzzle_plates.py full|fit|set` -> `python -I Scripts/puzzle_run.py full|fit|set` (`--glob`, `--ov`, `--scratch` = times only) ; backings `GROT="--rotate 1000:61" sh Scripts/puzzle_backing_seed.sh`.
- Plates: one file per colour pair in `STL/Print/Puzzle/`, whole run of 14; 10 mm apart, 6 mm only where that saves a plate (PASS with WARNs). 0.16 layers, 3 walls, 10 % infill. Fit test = `FIT TEST face one colour A1mini.3mf` (1h29, any one filament).
- TIMES whole run of 14 (CLI): X2D plates 83h43 + 14 backings x 3h04 = 43h; A1 mini 16h12. Faster walls (outer 150 instead of 60, `--glob`, not applied, needs user OK): X2D 66h07, backing 2h48, A1 mini 12h39. 0.2 layers = about 15 % less (user did not approve).
- Ribbon (6h30 X2D / 9h A1 mini each) is the next bottleneck -> offer the same split (red body + letters as own pieces).
- USER asked if the green on the bow's sides gets hidden: yes, hair + bell cover it (`Scripts/puzzle_paint_check.py`, `Renders/.../bow_glued.png`).
- Painted pieces must face the front on the plate (`TURN` in puzzle_plates.py), else check_3mf FAILs.
- Renders `Renders/2026-12-10_puzzle/sheet_puzzle.png`.

## Print prep (2026-12-10) — files made, Machine waits for an answer
- USER: elf, machine, cog, ribbon with stars, navy backing = separate prints, glued into the backing pocket (2 mm); small nubs on the backing + small holes behind each part, no supports in them. > 4 colours = X2D only; <= 4 = A1 (mini) or X2D. Backing: less infill, faster (base carries the weight).
- PRINT BLEND = `Blender/NPMixUp_Print.blend` (final print meshes, RibbonClip applied; main blend not touched). Boy parts hidden.
- Nubs d4 x 1 mm, holes d4.5, 1.3 straight + 45 deg cone roof; 2 per part, spots in `Work/print_nubs.json` (same for machine / cog / ribbon on both backings).
- Stars + swoosh fused to the ribbon (gap filler) = one piece. Elf backs navy -> green (glued side, never seen) = 7 colours. Machine keeps navy (1.2 ledge shows). Elves / machine 1.2-1.6M -> 420k tris, colour borders locked, moved max 0.06.
- Checked: 0 nonmanifold, nothing crosses, tightest side gap 0.155 (elf in pocket).
- REBUILD: bx `Scripts/print_dump.py` -> `python -I Scripts/print_nubs.py` -> `python -I Scripts/print_filler.py` -> headless `Scripts/print_build.py` -> headless `Scripts/print_check.py` -> `python -I Scripts/print_3mf_seed.py STL/Print/Seeds 128` (+ `STL/Print/Seeds_A1mini 90`) -> `sh Scripts/print_3mf_run.sh`.
- FILES `STL/Print/NPMixUp {Elf Girl, Elf Boy, Cog, Ribbon, Backing Girl, Backing Boy} X2D.3mf`, `{Cog, Ribbon} A1mini.3mf`: 1 per plate, all check PASS + CLI slice OK. Backing 0.2 layer / 8 % infill / 3 walls. Elves supports ON. `--rotate` on Elf Boy + Backing Girl only clears a false "lid straw hole" FAIL.
- MACHINE: not made; workflow asks supports ON / OFF. Bambu says "floating regions" without supports -> suggest ON. Globe slot (NP7_Globe) = PLA Silk Neon City -> needs Textured PEI (Silk not on SuperTack).
- TIMES (CLI): elf girl 12h16, boy 11h25, machine 9h37 (no supports), ribbon X2D 6h30 / A1mini 9h02, backing 2h51, cog 0h50. TWO per plate X2D: elves 15h15 (0.16) / 11h42 (0.20), machines 12h42 (0.16), ribbons 10h32. 4 per plate = no room for the prime tower.
- 15 trophies on one X2D = ~230 h even at 2 per plate -> does NOT fit before Sunday midday; told user.
- Renders `Renders/2026-12-10_print-prep/sheet_parts.png`.

## Ribbon deep (2026-12-10) — DONE, user: "looks fantastic"
- In the blend: `NP3_Red / Cream / Yellow / Stars / SmallStar` = variant d17s (user 2026-12-10: 17 mm + snowflakes). Old flat ones = `NP3flat_*` (hidden). Blend + json before = `Blender/Backup_2026-12-10_pre-ribbon/`.
- Red = OUR outline (unchanged, so clips / backings / cog untouched) + shape MEASURED on the GLB (round edge x1.35, raised lip, ~0.9 dished face, tails behind). Not the GLB mesh itself: no wrinkles.
- d17s, mm above navy: middle 17, top corners 14-16, sides 12, bottom ~15, tails 5.5 (d15 = 2 less). Letters +2, each a flat tile tilted to the red under it, 1.2 sunk. Rims / border / stars / swoosh grow with the red (rims + border start at the navy, solid; stars + swoosh solid to the back).
- Checked: 0 nonmanifold, nothing crosses base / elves / machine / cog, tails 0.53 from base, stars 0.8 above base top, weight centre y -71.6. Shelf measured on d15: worst 0.4 under (machine x 146); d17s is 2 mm higher there = above everything.
- Rebuild: `sh Scripts/ribbon_deep.sh NAME TOP SIDE BOT` (d12 = 12 4 3, d15 = 15 5 3, d17s = 17 5 4; flakes always included now) -> `Work/ribbon_deep_NAME.npz`; then bx `Scripts/ribbon_deep_place.py` (line-1 NAME / SAVE).
- Renders `Renders/2026-12-10_ribbon-update/`: `sheet_user.png` (before / 12 / 15 / 17), `sheet_d15_views.png`, `sheet_d15_close.png`, FINAL `d17s_sheet.png`.
- RED: user "pinkish" -> `NP3_Red` now = `NP5_Red` colour (0.631, 0.007, 0.017), same as hat / pipe. GOLD: `NP3_Yellow`, `NP3_Stars`, `NP3_SmallStar` now = `NP5_Gold` (0.888, 0.456, 0.009), same as machine / cog (user 2026-12-10). Render `gold_sheet.png`.
- SNOWFLAKES: in, from `SVG/Snowflake/Snowflake.svg`, part of `NP3_Cream`, 18.4 mm high, +2 mm like the letters; ribbon frame (-57.9, 47.6) + (58.6, 47.9); 1.6+ mm to letters, 3.6 to the edge. Auto-fit in ribbon_deep_2d.py.

## HANDOFF Ribbon (2026-12-10) — background (done, see "Ribbon deep")
- USER (2026-12-10): "I want the ribbon updated.. not so much the text.. only the ribbon. I think we can use the glb for it to update it and make it look nicer."
- USER (2026-12-10): ribbon must POP OUT more, like the bottom of the elves and the machine; "right now it is too flat". So thicker = wanted, not a question any more.
  - Now above the backing face (y -71): red only 3 mm, text 5 mm. Elves + machine: up to 15 mm (y -86), machine foot 9..14 mm. GLB real depth at our width = 11.9 mm = ~10 mm above the backing with 2 sunk.
  - USER SCREENSHOT `Renders/2026-12-10_cog-build/user_ribbon_too_flat.png`: circled = the flat cut bottoms of the elf + machine foot stick out like a shelf above the ribbon top edge. GOAL = ribbon top edge at least level with them, so the shelf is gone and they look BEHIND the ribbon.
  - MEASURED, mm above the navy right at the ribbon edge: girl 4-5 (x 40-60), 9.4 (60-70), 13.9 (70-90), 9.9 (90), 7-9 (100-120); boy 12.6-13.8 (x 50-80), 6-9 (80-120); machine 14-15 (x 110-160), 11.9 (160), 9.5 (170); cog 6.3-7.9 (170-190).
  - So the GLB's own depth (~10 mm) is NOT enough in the middle. Target red: ~15 mm at the raised top panel (x ~70-160), falling to ~10 at the sides / gold rims, ~10-12 at the bottom, tails ~5-6. Letters + 2 mm on top (~17). Show 2-3 depths side by side (picture angle of the screenshot + side view) before finishing. If 15 looks too heavy: lower the elf / machine bottoms towards the ribbon instead (ask).
  - Thicker panel must be solid to the flat back. Text / star inlay heights move up with it. `_ElfClip` runs y -60..-95, so elves / machine / cog stay cut right at any ribbon depth. Cog is only 5..10 mm deep next to the ribbon -> then it really sits behind it.
  - Check after: panel front not past the base front edge (base y -93.5..-42.5, sloped) and the name plate still readable from above; weight centre now y -69.7 (moves forward a bit).
- STATE: nothing changed yet, GLB only looked at (headless). Blend saved (495 MB), everything else done.
- SOURCE `TripoExports/Ribbon/Ribbon.glb` (70 MB) + `Ribbon.stl`: 2,422,324 tris, 1 mesh, 0 nonmanifold, 1.0 wide x 0.503 high x 0.078 deep (= 152.3 x 76.6 x 11.9 mm at our width). Text, 2 snowflakes, rims, border, swoosh and both stars are all fused into it. Picture: `Renders/2026-12-10_cog-build/sheet_ribbon_src.png` (front, clay, oblique, top).
- NICER THERE than ours: soft rounded (pillow) panel edge, raised top panel with a step over the gold rims, tails with rounded edges that clearly sit behind, rounded gold rims / border. WORSE: panel has wrinkles between the letters, letters softer than ours.
- NOW in the blend (built from SVG, flat with small rounded edges): `NP3_Red` (back 3.0, panel 5.0), `NP3_Cream` (text), `NP3_Yellow` (rims, bottom border, Magic Mix-Up), `NP3_Stars`, `NP3_SmallStar` (+ swoosh). World: x 36.6..188.9, z 19.2..97.4, back y -69, red front y -74, text to y -76. 152.3 x 78.2. Scripts `ribbon_svg.py` -> `Work/ribbon_svg.json` -> `build_ribbon_svg.py`; placed by the NP3 loop in `machine_build_backing.py`.
- DECIDED (user 2026-12-10): ONLY THE RED comes from the GLB. Gold rims, bottom border, swoosh, stars, letters = OURS (user: ours is better), but THICKER: they grow with the red and keep their height above it, all solid down to their pocket / the back.
- HOW: text has to come off the GLB panel: read its surface as a height map, cut out letters / snowflakes / rims / border / stars, fill the panel smoothly from what is around them, keep edges + tails exact, then stretch the depth to the target. Our inlays follow the new panel height (now they start at 4.4 mm, tops 6-7 mm from the back).
- EASIEST IF THE OUTLINE STAYS THE SAME: ours is 1.948 wide:high, GLB 1.988 (2 % flatter) -> fit the GLB to `Work/ribbon_silhouette.wkt`. Then elves, machine, cog and both backings stay as they are.
- IF THE OUTLINE CHANGES, redo: `Work/ribbon_silhouette.wkt` -> `_ElfClip` (ribbon outline + 0.3, filled down; made by build_elf_place.py / elf_place.py, which are old NP4 scripts -> rebuild only the clip, don't run them whole) -> dump `Work/elfclip.npz` -> `sh Scripts/cog_rebuild.sh` (cog + both backings). Check the elf elbows and machine foot still go behind the ribbon.
- LIMITS: back flat at y -69 (2 mm sunk in the pocket). Backing lift / tab / base slot hang on the ribbon outline (backing.py). Tail tips hang past the base sides: keep 0.5 clearance to the base. Machine foot, cog and elves stand up to 15 mm proud right above the ribbon, so a thicker ribbon fits there.
- ASK USER: snowflakes from the GLB? (dropped 2026-12-09, user planned them in Bambu; not answered yet -> default = leave out). Depth = user picks from the side by side.
- USER RULES: no export yet, save the blend after every change, 4 mm navy border stays. Active.md names another project: don't change it unless told "switch to X". Blend > 1 GB = stop and ask. Renders -> new folder `Renders/<date>_ribbon-update/`. Deadline postponed to week of 2026-12-14.
- Backup first: copy `NP3_*` (hidden) or `Work/ribbon_*` + the blend, so the old ribbon can come back.
- Tools: bx = `python -I Scripts/bx.py <script>` (runs in the open Blender, port 9876). Trophy renders = bx `Scripts/machine_render.py` (line-1 globals WHO / DIR / PRE / XV); it shows the NP3_* objects by name, so keep those names. Headless: `"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P <script>` (pattern: `Scripts/cog_build.py`).

## Cog (2026-12-10) — DONE, saved, user: "looks amazing"
- In the blend: `NP7_Cog` (collection `Tripo_Cog`, one colour `NP5_Gold`, world verts, live RibbonClip, ~230k tris, decimated from 2.4M). Same cog for both trophies. Both backings rebuilt with it: boy 200.5 x 188.2, girl 196.2 x 188.2 -> X2D only.
- Source `TripoExports/Cog/Cog.glb` = matches `Images/Golden Six-Spoke Gear Cog.png` (9 teeth, 6 spokes, open hub). View angle fitted to that picture (yaw -17.4, pitch 11.6). Source not in the blend.
- PLACE: x 151..217, z 51..121 (visible from x 172.6). Flat back, 2 mm sunk. Front 5 mm from the back beside machine / ribbon, rising to 14 mm at the far right = the angle.
- Checks: cog / backings nonmanifold 0, cog = one piece, no contact with machine, ribbon or pocket walls. Worst overhang < 60 deg from vertical, 9 mm2 over 50. Weight centre x 118 (base 37..188) -> cog does not tip it (solid volumes).
- KNOBS = "cog" in `Scripts/placement.json`: cx, cz, w, d0 / dx / dz (front depth at x 175, z 86 + slopes), yaw / pitch / roll, tris, drop (polygons x, z = scraps left of the hub; move them if the cog moves).
- REBUILD (project folder, Git Bash): `sh Scripts/cog_rebuild.sh` -> bx `Scripts/save_blend.py`. Cuts headless, doesn't touch elves / machine colours; shows the boy afterwards.
- `machine_outline.py final` now adds `Work/cog_sil.wkt` / `cog_foot.wkt` to both trophies (machine_rebuild / girl_ledge keep the cog). If the MACHINE moves -> cog_rebuild.sh after it. `Work/elfclip.npz` = dump of `_ElfClip` (redo if the ribbon changes).
- UNDO: outlines + backing json without cog in `Work/Backup_2026-12-10_pre-cog/`.
- Renders `Renders/2026-12-10_cog-build/`: `sheet_v3_girl.png`, `sheet_v3b_boy.png`, `zoom_v3.png`.
- USER RULES: cog = separate piece, angled, gold same as elf + machine, 4 mm navy border, no export yet. Active.md names another project; don't change it unless told "switch to X". Blend > 1 GB = stop and ask.
- NEXT: ribbon first; then apply RibbonClip, decimate, 3MF (user says when).

## Elf tilt + pipe + ear (2026-12-10) — DONE, saved (layout: user "looks perfect"; pipe / ear repair came after, not reviewed yet)
- Renders `Renders/2026-12-10_elf-tilt/`: `sheet_tilt.png`, `close_boy.png`, `close_girl.png`, `sheet_views.png`, `sheet_close.png`.
- USER: elf further left + turned left, left elbow behind the ribbon, loop pipe with its flange visible (NB picture); red pipe by the ear removed; right ear + lower pipe repaired.
- `Scripts/placement.json`: both elves from home: 7 deg CCW round (80, 130), then dx -13, dz -9. `hook_up` + `collar_up` = loop pipe hook / flange raised (source mm). `sleeve` = right sleeve tucked in (boy 1.3, girl 3.05 mm), because her sleeve cut the machine's lower pipe.
- `Scripts/elf_shift.py` does move + sleeve; keeps home in `o["home_loc"]` + vertex attribute `home_co`. `HOME = 1` as line 1 = back home. NEEDED before boy_rebuild / boy_recolor or any colour re-dump; machine_rebuild.sh puts the elves back (or run elf_shift.py alone). Tell the user, the jump to the right looks like a bug.
- Red pipe cut out with `Scripts/loop_red.wkt` (made once by machine_loop_red.py, don't run again; goes with the current hook_up / collar_up) in machine_outline.py trim; no navy ledge round hook + lower pipe (`noledge`).
- Boy's right ear: new even bend in boy_elf_cut.py (14..25 forward, ear only); the old one creased it. Hat / cloud gap in the backing closed (`CLOSE_IN` in machine_rebuild.sh).
- Checks: nonmanifold 0 on all five parts; elf vs machine and elf vs ribbon: 0 crossing faces, both elves. Small brown speck left where boy's hair meets the ear.


## Machine (Tripo, 2026-12-10) — DONE, user likes it
- Source `TripoExports/Machine/machine.glb` (72 MB, 2,476,714 tris, 1 shell, 0 nonmanifold). `Tripo_Machine_Src` removed from the blend again (cut script re-imports it when missing). Ref `Images/Whimsical Green Steam Machine Sticker.png`.
- USER: size vs elf = like the NB picture; SAME machine for both trophies; gold = same gold as the elf; GLOBE = Bambu PLA Silk "Neon City" (own slot `NP7_Globe`, viewport colour is only a stand-in), not navy.
- PLACEMENT = `Scripts/placement.json`: machine_cx 141.2, z0 81.6, K 0.776 (user 2026-12-10: 5 mm left for more cog room). Elves -> "## Elf tilt".
  - ELVES: now x 24.5..112.5 (boy) / 27.8..112.5 (girl). `Work/boy_*`, `Work/tripo_*` and their colour scripts stay in the OLD (home) coordinates -> `HOME = 1` first, see "## Elf tilt".
- In the blend: `NP7_Machine` (collection `Tripo_Machine`, world verts, live RibbonClip, 7 slots: NP5_Green / Red / White / Black / Gold / Rim + NP7_Globe), `NP7_Backing_Boy`, `NP7_Backing_Girl` (178 / 174.6 x 188.2). 17 mm deep (2 sunk). All nonmanifold 0, one piece, no contact with either elf. Shown = boy; girl = hide NP6_Elf + NP7_Backing_Boy, show NP5_Elf + NP7_Backing_Girl. Old NP5 / NP6 backings hidden, do NOT fit the moved elves any more.
- Behind the elf: cut by boy + girl outlines + 0.5 mm (`GAP` in machine_outline.py). Navy ledge trimmed to 1.2 mm (`LEDGE`), 0.6-0.8 proud of the backing; low parts (bolts, loop pipe) lifted a bit by the depth curve in machine_cut.py. Backing border 4 mm round that (`ELF_FILL=0`).
- REBUILD (project folder, Git Bash): `sh Scripts/machine_rebuild.sh` (geometry, wipes colours) -> `sh Scripts/machine_recolor.sh` -> bx `Scripts/machine_finish.py` (removes source, checks, saves). Only colours changed: `python -I Scripts/machine_color_labels.py` -> bx `Scripts/machine_color_apply.py` (do NOT re-dump after apply, the cut-wall slot is gone).
- Renders: bx `Scripts/machine_render.py` (+ line-1 globals WHO / TAGS / CT / PRE) -> `python Scripts/machine_sheet.py` -> `Renders/2026-12-09_machine/sheet_views.png`, `sheet_close.png`; undersides + cut walls: `machine_render_check.py`. `bx.py` now stops with exit 1 on a Blender error.

## Elf Boy (Tripo, 2026-12-09) — DONE, approved
- Active.md names another project; user opens this one by path. Don't change Active.md unless told "switch to X".
- Boy = Samson only; girls = all the others. Ref `Images/Surprised Cartoon Elf Boy.png`. Source `TripoExports/Boy/elf boy character 3d model.glb` (user moved the girl to `TripoExports/Girl/`): 2,499,564 tris, 1 shell, 0 nonmanifold, 1000 mm high -> import scales to 150.
- In the blend: `NP6_Elf` (collection `Tripo_ElfBoy`, live RibbonClip, 8 slots sharing the `NP5_*` materials) + `NP6_Backing`. Same spot + depth as the girl: x 38..123.2, z 88..178.5, 17 mm deep (2 sunk). All nonmanifold 0. `NP5_*` (girl) hidden, not changed: hide NP6_*, show NP5_* to see her trophy. `_Src` removed (cut script re-imports it when missing -> delete again after).
- Backing: boy has his OWN (`NP6_Backing`, 160.3 x 169.9 like hers).
- REBUILD (project folder, Git Bash): bx elf_shift.py with `HOME = 1` -> `sh Scripts/boy_rebuild.sh` (geometry; wipes colours) -> `sh Scripts/boy_recolor.sh` -> bx `Scripts/save_blend.py`. All boy scripts = `Scripts/boy_*`, data `Work/boy_*`. Then machine_rebuild.sh + machine_recolor.sh + machine_finish.py (puts him back).
- `boy_elf_cut.py` bends (local mm): right ear 14..25 forward (was behind the cut; redone 2026-12-10), hat tail + pom-pom 14 and right hat / hair edge 10 forward (they sat BELOW the backing face), their backs pushed through the cut = solid to the bed; ramps start just before Tripo's front / back seam ridge so it hides in the pocket.
- BORDER (user 2026-12-09): same 4 mm all round the elf like the ribbon, no straight sides -> env `ELF_FILL=0` for backing.py (fill-down only below the ribbon), set in boy_rebuild.sh. Girl's `NP5_Backing` still has a small straight side under her right ear -> user: does not matter, the machine goes there.
- `boy_elf_outline.py`: pocket gaps < 0.8 mm closed (left a 0.05 mm backing sliver between ear + hat).
- DIFFERENT from the girl: no sticker ledge on this model -> colours go right to the edge, navy (`NP5_Rim`) only on the hidden back.
- `boy_color_labels.py`: boy zones; end block "leaks" = brow / fringe / hair-tip shadow corners put back to skin.
- Renders `Renders/2026-12-09_elf-boy/`: `sheet_views.png`, `sheet_close.png`, `sheet_tripo.png` (source beside the girl).

## Tripo elf inspected (2026-12-09, later) — girl, DONE
- `TripoExports/Girl/GirlElf.glb` + `.stl` = same mesh: 2,467,356 tris, 1 shell, watertight, 0 non-manifold (Tripo's "needs fixes" already baked in). 145.2 x 88.5 x 150 mm, 2K texture, no separate parts.
- Imported (`Scripts/import_tripo_elf.py`) -> collection `Tripo_ElfGirl`, object `Tripo_ElfGirl_Src` at x -170, untouched. Blend now ~300 MB. Renders `Renders/2026-12-09_tripo-elf/` (`sheet_compare.png`, `sheet_tripo.png`; script `render_tripo_elf.py`).
- Cut scan (`Scripts/tripo_cut_scan.py`, local y, front = -y): cut y +6 keeps 99.3 % of front surface, 96.4 % of silhouette solid at the cut, 30.3 mm deep at trophy scale (x0.603, elf 90.5 high). Cut without squash to ~18 mm would lose 37 % of the front -> needs depth squash, not a shallower cut.
- USER 2026-12-09: whole Tripo elf (path a), total depth 17 mm, gaps behind hands/bow LEFT OPEN (supports, rash is hidden), prints on its back. User will also get a Tripo Elf Boy -> `TripoExports/BoyElf.glb`.
- DONE, saved: `NP5_Elf` (cut copy, texture kept, live RibbonClip) + `NP5_Backing` (outline + pocket for it). Old `NP4_Elf_*` + `NP3_Backing` only hidden. World x 38..125.6, z 88..178.5, y -69..-86 (2 mm sunk in backing, 15 proud). Nonmanifold 0.
- `Scripts/tripo_elf_cut.py`: cut local y +6, right ear bent forward 12 (was behind the cut -> jagged), temple speck relaxed, K 0.6033, depth x0.338. -> `Work/tripo_elf_world.npz`.
- REBUILD (project folder, Git Bash): bx `Scripts/tripo_elf_cut.py` -> `python -I Scripts/tripo_elf_outline.py` -> `ELF_SIL=tripo_elf_sil.wkt ELF_FOOT=tripo_elf_foot.wkt BACKING_OUT=tripo_backing.json python -I Scripts/backing.py` -> bx `Scripts/build_backing_tripo.py` -> bx `Scripts/save_blend.py`. Without the env vars backing.py still builds the old SVG-elf backing.
- Checks: `Scripts/tripo_support_scan.py` (open gaps; biggest = bow, left ear, hands, arms, up to 10 mm), `Scripts/render_tripo_asm.py` -> `sheet_trophy.png`. `sheet_gaps.png` = gap map (magenta >= 1 mm).
- User loves the look. `Tripo_ElfGirl_Src` REMOVED from the blend (size); `tripo_elf_cut.py` re-imports it from the GLB when missing -> delete it again after. User also deleted the old trophy/body/banner objects from the blend (STLs on disk). Reduce `NP5_Elf` only AFTER the colour split (`Workflows/Reduce Num Of Vertices`, gentler than 0.1).
- DEADLINE: whole trophy done by Sunday 2026-12-13 midday.
- NAME PLATES (2026-12-09): 15 names (Rainey added), beige / gold / navy (user may recolour the beige -> white in Bambu). 0.4 nozzle first, user slices + judges; if not good -> 0.2. Print files: `STL/NamePlates/NPMixUp NamePlates Navy A1 mini 0.4_a1mini_optimized.3mf` (6+6+3) and `... Navy X2D 0.4_x2d_optimized.3mf` (8+7), both PASS. Old green/cream files = without "Navy". 0.2 drafts (PASS, but NO ironing / 220 C) in `STL/NamePlates/Work/02nozzle_not_finished`.
- GOLD = SILK (user) -> slot 2 = Bambu PLA Silk (230 C), other slots 210, bed = Textured PEI (back is hidden in the base; Silk not allowed on SuperTack). Done by `Scripts/nameplate_finish.py` -> apply_3mf.py on the two 0.4 files. CLI slice OK, no warnings: A1 mini 2h28 + 2h28 + 1h35; X2D 2h52 + 2h34.
- BASES X2D: `STL/Base/NPMixUp Bases X2D.3mf` (15 wide bases, navy, plates 1+4+4+4+2, plate 1 = fit test; `Scripts/build_base_3mf.py`, STL `STL/Base/NPMixUp_Base_wide.stl`). Qwen runs the 3MF workflow on it (decorative).
- Plates GOTCHA: analyze_3mf doesn't see them as keychain/plaque (gold frame = "body", taller than the letters) -> add `--override "1000:ironing_type=top;...;1014:ironing_type=top"` and apply a global plan (nozzle_temperature 210, reduce_crossing_wall 1) with apply_3mf.py. Seeds: build_nameplate_3mf.py, env `PER` / `COLS` (X2D = 8 / 2).
- BASE WIDENED (user, 2026-12-09): lip 139.5 -> 150.7, top +2/side (build_base_v2.py; HW_TOP/HS in backing.py). Plate pocket + backing slot unchanged, nothing above moved. Backing notch used to cut 0.7 mm/side into the base -> fixed (`BASE_N`), overlap 0. `NP3_Backing` (old, hidden) no longer fits the base.
- COLOUR SPLIT DONE (2026-12-09), saved, USER APPROVED colours + no blush: `NP5_Elf` has 8 material slots `NP5_{Green,Red,HairBrown,Skin,White,Black,Gold,Rim}` per face, geometry untouched, texture material kept (fake user). Rim = ledge round the outline + walls + back, navy; own slot so it can change. Blush dropped (= skin).
  - Rebuild: bx `Scripts/tripo_color_dump.py` -> `python -I Scripts/tripo_color_labels.py` -> bx `Scripts/tripo_color_apply.py` -> bx `Scripts/render_tripo_colors.py` -> `python Scripts/_sheet_colors.py` -> save. After the dump, if NP5_Elf geometry changed: `python -I Scripts/tripo_color_front.py` before labels.py.
  - Method: confident texture colours = seeds, shadow/highlight/outline = filled by geodesic watershed, borders snapped into grooves. Hand zones (eyes, brows, mouth, bell, cuffs, skin) in front px, 0.05 mm. Elf Boy: new zones needed.
  - Renders `Renders/2026-12-09_elf-colours/sheet_views.png`, `sheet_close.png`.
- 0.2 NAME PLATES: user wants 0.2 nozzle -> Qwen prompt `STL/NamePlates/QWEN_0.2_nozzle.md` (tested on scratch copies, PASS + CLI slice OK: A1 mini 5h44 + 5h44 + 3h46, X2D 6h38 + 5h58). Print = files ending ` PRINT.3mf`.
- LEDGE = NAVY (user 2026-12-09) -> `NP5_Rim` = backing navy, set in tripo_color_apply.py. Elf = 8 filaments now = all 8 X2D slots. Elf prints on X2D only. User 2026-12-09: do NOT export for print yet, more work first (Elf Boy, machine / cog, backing). Later: decimate (keep colour borders) -> painted 3MF.

## HANDOFF 2026-12-09 (Tripo elf) — background
- `Active.md` names another project; user opens this one by path. Don't change Active.md unless told "switch to X".
- State: elf v2 in `Blender/MixupTrophy.blend`, saved, NP4_Elf_* nonmanifold 0. Done this chat: hat trim/bow smoothing, round bell, finger creases, nose foot, ear insides + hands from Trophy1 (details in "## Elf Girl v2").
- INCOMING: Tripo model of the elf girl. GLB was recommended (mesh + UV + texture in one file); split-into-parts export too if offered. File names/location not known yet -> ask/look when user gives them.
- NOT DECIDED (user's call): (a) Tripo mesh = whole elf, or (b) only its depth, on our SVG outlines/colours, like the Trophy1 hands + ears. Claude suggested (b): keeps crisp colour edges.
- First steps: check file size -> import into its own collection, away from the trophy -> report parts, tris, dims, orientation, texture -> render beside current elf -> ask (a) or (b).
- Path (b) pieces to reuse: `Scripts/t1girl_raycast.py` (object -> front depth npz; object name + output path are hardcoded; front = -y), `Scripts/t1_ear_fit.py` (SVG -> depth fit; start landmarks `dst` are hand-picked for Trophy1, must be re-picked; per-group method `SIMFIRST`), `t1_src` / `t1_sample` / `HAND_T1` / `ear_t1` in `Scripts/elf_dome_v2.py`. Write Tripo versions to new npz/json names, keep the Trophy1 ones.
- ALWAYS look at the fit overlays (arg 1 = output dir, `t1fit_<group>.png`): low edge distance alone was misleading (fits collapsed onto wrong edges).
- Path (a): texture -> 7 filaments (Green, Red, HairBrown, Skin, White, Black, Gold), SVG layers can give the clean borders.
- KNOWN ISSUES in current elf (not fixed):
  - Left hand: steep dark drop at the wrist, lower-left and right side near the cuff. Softened, still visible in `close_hands_front.png`.
  - Right hand: fingers faint, gaps shallow; small lump at the lower-left wrist (`close_handR_oblique.png`, current).
  - Right ear inside: warped copy of the left, slightly wavy.
  - Small nick where left ear / hair / left hand meet; 0.1 mm stair steps on some part edges.
  - User has not reviewed the Trophy1 hands yet.
- Rebuild (from project folder): `python -I` on `Scripts/elf_dome_v2.py`, `Scripts/elf_place.py`, `Scripts/backing.py`; then `python -I Scripts/bx.py <script>` on `Scripts/build_elf_dome.py`, `Scripts/build_backing_final.py`, `Scripts/build_elf_place.py`, `Scripts/save_blend.py` (prints is_dirty; if True run it again).
- Close-up: copy `Scripts/render_elf_close.py`, put `CLOSE = "x,z,size,tag"` (world mm) as line 1, run via bx. Handy: hands 93,122,30; right hand 112,125,22; left ear 73,126,18; right ear 117,140,16; nose 102,136,10. World -> elf mm: x = (xw-38)/1.3+0.2, y = (zw-88)/1.3+0.2.
- Renders: new chat = new folder `Renders/<date>_<topic>/`. `OUT` in elf_dome_v2.py and the path in render_elf_close.py still point to `Renders/2026-12-09_elf-girl`.

## Elf Girl v2 (2026-12-09, later) — CURRENT
- User switched source to `SVG/Elf Girl v2 Layers` (one SVG per part, layers.json = back->front; combined `SVG/Elf Girl v2.svg`; ref `Images/Wide-Eyed Elf Girl Sticker.png`). 66.88 x 70 mm frame.
- `Scripts/elf_v2_layers.py` (loader, M L H V C Q Z, nonzero holes) -> `Scripts/elf_dome_v2.py` (~20 s) writes the SAME `Work/elf_dome.npz/json` + `elf_silhouette.wkt` -> rest of chain unchanged. Preview `Renders/2026-12-09_elf-girl/elf_v2_preview.png`.
- Knobs: `R` per layer id (rim e, rise D), `INLAY` (offset, dome, parent), `MODS` peach relief (nose +0.9, ear bowls -1.2/-1.0, finger creases -0.7) (ear bowls + creases now overridden by `EAR_T1` / `HAND_T1`), `AMODAL`. Outline absorbed (front part takes the line), inner strokes = grooves. Multi-part layers split `<id>_<k>`. `SOFT` red hat trim + bow: outline open 0.3 / close 0.6, top blur 0.5 mm, grooves = only fold lines (`SOFT_GROOVE` area >= 0.4, inside >= 0.6 mm from edge, length >= 2 mm), smooth + round tips. Debug: `ELF_DBG=1` -> `Work/_elf_dbg.pkl`.
- REBUILD ORDER v2: `python -I Scripts/elf_dome_v2.py` -> then same as v1 below from `elf_place.py`. Close-up renders: bx `Scripts/render_elf_close.py` (set `CLOSE = "x,z,size,tag"` world mm at top).
- Built + placed + saved (same placement S 1.3, XL 38, ZB 88): elf x 38..124.4, z 88..178.5; backing 160.3 x 169.9. All nonmanifold 0.
- v1 outputs backed up `Work/elf_dome_v1.{npz,json}`, `Work/elf_silhouette_v1.wkt`; v1 = run `elf_dome.py` instead of v2.
- `CREASE` finger creases = exact-distance rounded grooves (shoulder r 0.9, depth 0.7, fade 30 % at both tips), not raster-carved (were jagged).
- `BUMP` nose = exact-distance soft foot (0.3 mm outside edge, smoothstep ramp 1.0 mm inside) x poisson dome 0.9; was raster-stepped rim.
- `EAR_T1` ear insides = Trophy1 girl relief (`Work/t1girl_depth.npz`), fit by `Scripts/t1_ear_fit.py` -> `Work/t1_ear_fit.json` (similarity + per-ear affine on outlines). T1 right ear is cut off -> right bowl TPS-warped onto left, uses left relief. Detail = T1 minus harmonic base, bowl+1.2 mm zone, 0.6 mm edge fade, blur 0.2 mm; replaces ear-bowl dips + grooves there.
- `HAND_T1` hands = Trophy1 relief x0.55 (fit same json; right hand uses similarity-first fit). Detail = T1 minus harmonic base on eroded hand, clamp <0, soft cap at p95 (T1 wrist spike), never below our dome within 3.5 mm of cuff, 1.2 mm outline blend, 1.5 mm cuff fade. Replaces our finger CREASEs on those hands.
- `ROUND` bell = clipped to circle round the SVG bell (r = 0.6 quantile of free-edge distances, 6.38 mm), nubs -> hat crown.

## Elf Girl v1 (2026-12-09) — HANDOFF (superseded by v2)
- STATE: built + placed + saved in `Blender/MixupTrophy.blend`. Objects `NP4_Elf_{Green,Red,HairBrown,Skin,White,Black,Gold}` + `NP4_Elf_Core` (dark-green core under all colours), all nonmanifold 0. Mesh data sits at x~1100/z~20; placement = object matrix (scale 1.3 x/z, depth 1:1) + live Boolean `RibbonClip` (hidden cutter `_ElfClip` = ribbon outline +0.3) -> arms/torso go BEHIND the ribbon (Trophy 2 style). Elf world x 35.4..122.6, z 88..178.5, back y -69 (2 mm into backing), front ~ -77.4.
- `NP3_Backing` grown: ribbon + elf outline, same 4 mm border, 2 mm pocket for both. 161.5 x 169.9.
- Source: `SVG/Elf Girl/Drafts/ElfGirl_v1` (user's v1 with own Hands / EarRight / HairRight depth layers). Colour map: Peach/Hands/EarRight -> Skin, HairRight -> HairBrown (7 filaments + core). Same mm frame as the original image `SVG/Elf Girl/Images/Elf Girl GIMP.png` (px -> mm via `OM` in elf_dome.py).
- Main script `Scripts/elf_dome.py` (system python, ~15 s) -> `Work/elf_dome.npz/json`, `Work/elf_silhouette.wkt`, 2D preview `Renders/2026-12-09_elf-girl/elf_dome_preview.png`. Knobs:
  - `R` per region: seed point, rim height e, dome rise D (back->front order = e). `INLAY` eyes/shines/brows/mouth/tongue/button ride parent surface (+offset). `AMODAL` face/hat domes run under hands/band. Front parts lift locally (harmonic) to clear what's behind (`GAP` 0.4).
  - `MODS` nose bump (+0.9). `FINGERS` crease lines (orig px) -> rounded creases (`CR_R` 1.2, `CR_D` 0.9). `EARS` puffy ear + leaf hollow (depth `EAR_HD` 1.2, rim 1.8 L / 1.1 R). `EAR_TIP` left ear tip pointed, rounded r 0.6 (like right ear).
  - `BEND` hat tail swings pom-pom (-2.0, +2.6) mm; pom-pom = round hull; `SEP` keeps >= 0.8 mm gap ear/pom-pom. `BROW_GAP` 0.7 mm skin ring around brows (not touching hair). `HAT_EDGE` hat left edge above pom-pom straightened (hull fill of the dip, y 48-58). `BAND_EDGE` band left edge below hat = v1 red edge (band had taken the outline stroke -> bump); hat corner by band = v1 green wedge, no sliver to band. Inlays never take outline lines.
- Placement knobs: `Scripts/elf_place.py` (`S` 1.3, `XL` 38, `ZB` 88 -> shows cuffs, arms, button above ribbon) -> `Work/elf_place.json` + `Work/elf_world.wkt` (read by backing.py + build_elf_place.py).
- REBUILD ORDER (after any change): `python -I Scripts/elf_dome.py` -> `python -I Scripts/elf_place.py` -> `python -I Scripts/backing.py` -> bx `Scripts/build_elf_dome.py` -> bx `Scripts/build_backing_final.py` -> bx `Scripts/build_elf_place.py` -> SAVE (`bpy.ops.wm.save_mainfile()`). bx = `python Scripts/bx.py <script>`.
- Renders: bx `Scripts/render_assembly_elf.py` -> `Renders/2026-12-09_elf-girl/asm_elf_{front,oblique}.png`; `Scripts/render_elf.py` = elf alone (only valid before placement).
- Dropped/parked: flat-terrace builds (`elf_svg.py` + `build_elf_svg.py`, v2 SVG); Trophy1 girl salvage (`MixUpTrophy1 - Ind (reduced)2` in blend = user's Bambu cut, `Scripts/t1girl_raycast.py` -> `Work/t1girl_depth.npz`; smoke ball must go if ever used).
- NEXT (new chat): user selects things in Blender and says what to fix -> read selection (`bpy.context.selected_objects`, edit-mode selection / 3D cursor), map to elf region (world -> elf mm: x = (xw - 38)/1.3 + 0.2, y = (zw - 88)/1.3 + 0.2), edit knob in elf_dome.py, rebuild, save. Then machine / cog (right side) -> backing grows again; later apply RibbonClip + export. Elf Boy preview pending review (boy insert).

## From scratch (2026-12-09)
- Decision: build every piece from scratch (clean geometry), match reference images exactly; then indent pieces into a base later. Old depth-map banner (below) = superseded.
- Ribbon reference: `Images\The Great North Pole Magic Mix-Up Ribbon.png` (1774x887 RGBA). Colour split (HSV) is clean: cream / yellow / red. No SVG needed (outlines traced from image; can export SVG if hand edits wanted).
- Fonts:
  - Cooper Black Regular -> The Great North Pole (`C:\Windows\Fonts\COOPBL.TTF`)
  - Cooper Black Italic -> Magic Mix-Up (`C:\Users\eduar\AppData\Local\Microsoft\Windows\Fonts\Cooper Black Italic.otf`, installed 2026-12-09)
  - Cooper Black Italic -> Participant
- Text plan: font glyphs fitted per letter (position/rotation/scale) to image letters -> clean outlines, flat tops, vertical walls.
- v1 built (Blender only, no STL): `Scripts\ribbon2d.py` (image -> class masks; red levels by seeded watershed on shading lines) -> `Scripts\ribbon2d_prisms.py` (polygons, mm, 115 mm wide) -> `Scripts\build_ribbon2d.py` (Blender). Objects `NP2_Red`, `NP2_Cream`, `NP2_Yellow`, `NP2_Stars` at x~702-818 (upright, front -y, back y=0).
- Levels (mm from back): back ribbon/tails 3.0, curl 3.8, panel 5.0; inlays sunk 0.6: rims 4.4-5.6, border 2.4-6.2, text 4.4-6.4; stars+swoosh own piece 0-7.0, pocket +0.15.
- Text in v1 = traced from image (placeholder) -> replace with Cooper Black glyphs once italic installed.
- **v2 LAYERS (user, 2026-12-09)** — mm from flat back:
  1. Back ribbon (tails) 3.0
  2. Front ribbon (panel) 5.0
  2.5 (halfway 2↔3) gold rims top-left/right of front ribbon + star tails (swoosh) + bottom gold border: 6.0
  3. Text + stars: 7.0
- v2 rules: red mirrored L/R; only FRONT edges rounded (red 1.5 mm, 6 segs); no red under swoosh/small star; small star left out for now; snowflakes via SVG in Bambu.
- v2 workflow: check `Renders\2026-12-09_ribbon-v2\v2_preview.png` (2D shaded preview from `Scripts\ribbon_v2.py`) BEFORE any Blender build. Blender build must not use ngon-dissolve bevel (it filled the red between tails) -> build terraced/stacked rounded prisms instead.

## Banner (2026-12-08)
- Depth map of source Trophy2 front (0.2 mm) → flood-fill mask (main + 2 tails + stars, elf sleeve leak cut) → `Scripts\banner_masks.py` → `Work\banner_prisms.json` → `Scripts\build_banner.py` (Blender).
- Banner = body ∩ mask prism in front of plane h=19.3 (y=-19.3 source frame) → flat back, prints face-up; body keeps flat glue face.
- Colours = raised components (top-hat >0.7 mm): cream = The Great North Pole + snowflakes (9 clipped to disk, ribbon curl), yellow = Magic Mix-Up + swoosh + stars. Colour prisms end 0.6 mm under local banner surface.
- 2026-12-09 gold added (`Scripts\banner_extras.py` + `banner_streaks.py`, called from banner_masks): top streaks = recessed top rim of left/right wings; full yellow bottom border under Magic; lower swoosh behind stars moved from body into banner (full-thickness yellow, adds to outline). Rebuilt + exported, 3MF check PASS. Old 3MF → `STL\Banner\Work\NPMixUp Banner A1 mini_2026-12-08.3mf`.
- 2026-12-09 v2 clean rebuild (faceted AI text fixed): `banner_masks.py` → `banner_heightfield.py` (smoothed red surface + letter tops, edge-preserving bilateral) → `build_banner_hf.py` (Blender) → export_banner → 3MF PASS. Text = flat-sided, walls = smooth outline prisms; stars keep source facets; stars + swoosh full-depth yellow, no red round stars; strip under stars + edge red fins removed. Swoosh and small star = 2 loose yellow pieces (glue into body pocket). Old parts kept hidden as `NP_Banner*_v1`; pre-v2 3MF → `Work\NPMixUp Banner A1 mini_2026-12-09_gold.3mf`.
- 2026-12-09 ribbon-first rebuild (user's own cut `MixUpTrophy2 - CutBanner` = reference only, open mesh). `NP_Ribbon` (Blender only, no STL) = red ribbon outline (no text/stars/swoosh, edge bridged under big star) as flat slab: front plane h 25.4, back h 19.3 (6.1 mm), at x +480 beside scene. `Scripts\build_ribbon_flat.py` (outline `Work\ribbon_prism.json` from banner_masks). Curved-face version hidden as `NP_Ribbon_curved` (`build_ribbon.py`). Next: rebuild text/stars/streaks on flat front.
- Source `MixUpTrophy2 - Ind` was moved in scene (2026-12-09). Banner scripts now use fixed `zmin = 11.504215` (old placement); never read src matrix. Missing 15th name (add to NAMES in both nameplate scripts, rerun → plate 3)

## ASSEMBLY v1 DONE in Blender (2026-12-09, saved .blend) — S133
- Ribbon scaled 1.325 (`RS` in ribbon_svg.py) -> 152.3 x 78.2; depths/bevels unchanged. `NP_Base` has slot (`SLOT` in build_base_v2.py: 100.4 x 6.4 x 10.2 at x 112.75, y -71.2..-64.8 world), no pins. `NP3_Backing` navy 160.3 x 6 x 88.8 (tab 100x10), back face y -65.
- Rebuild order: `ribbon_svg.py` -> `backing.py` -> bx `build_base_v2.py` -> bx `build_ribbon_svg.py` -> bx `build_backing_final.py`. Renders `Renders6-12-09_ribbon-v2inal_{front,oblique,side}.png`. Preview script `build_backing.py` = old variants (stale).
- Next: elf / machine / cog etc. -> backing grows upward + wider. No STL export yet. Review the Elf Boy all-colors preview for the boy insert.

## Small star + swoosh (2026-12-09)
- From `SVG\Bottom Star and Swoosh\Bottom Star and Swoosh.svg` (layers star/swoosh, units = v1 image px; found at img offset 504,693, placed relative to the big star). In `Scripts
ibbon_svg.py` (JSON key `small`) + `build_ribbon_svg.py` -> `NP3_SmallStar` (one gold piece: swoosh 6.0, 0.15 clearance to big star). Hangs below ribbon -> held by backing.
- Both stars FACETED (user ref): sharp 10-pt outline (`star10`), edge 6.3, apex over centre = 6.3 + 0.17*R (big 7.9, small 7.2); ridges to tips. Tunables `FACET_E`, `FACET_K` in ribbon_svg.py.
- Next: navy backing behind ribbon (ribbon + stars indent, tab into base like `ProjectsChime`); grows upward as more pieces get built. Review the Elf Boy all-colors preview for the boy insert.
- Backing PREVIEW (2026-12-09): `Scriptsacking.py` (silhouette `Work
ibbon_silhouette.wkt` from ribbon_svg.py, +4 mm border, flat bottom, tab 100x10) -> `Workacking.json` -> `Scriptsuild_backing.py` (variants on base COPIES `NPV_A_*` x+250 / `NPV_B_*` x+450; real NP_Base untouched). Backing 6 thick, front edge round 1.0, ribbon indent 2.0 (+0.2), back face y -51 world, slot -50.8..-57.2 (clear of old pin holes). A = 117.2 wide (confined), B = 123 wide shifted -2.5 (overhang left ~5). Renders `Renders6-12-09_ribbon-v2acking_{A,B}_{front,oblique}.png`. Waiting for user pick.
- Backing v2 preview (user: same border all round incl. tails, sit lower): variants S100 (ribbon x1.0, tail tips rest on base, stars 3.7 above, backing 123x63) / S133 (ribbon x1.325 = 152 wide, tails hang past base sides, stars 0.8 above, backing 160x86). Backing notched around base top corners. Renders `backing_S100_*`, `backing_S133_*` (+ `_exploded`). Backing filled straight down to base top (no gaps). Slot 100.4x6.4x10.2 cut in base COPIES only (real NP_Base: no slot yet).
- Slot/backing moved FORWARD to centre of base top depth (user: no front platform, like reference): backing back face y -65 world (slot -64.8..-71.2), base top half-width there 56.5 (`HW_TOP`).

## Base v2 (2026-12-09)
- From scratch, replaces AI-cut base (ugly top-left edges): `Scripts\build_base_v2.py` → `NP_Base` (old kept hidden as `NP_Base_old`). Same frame/location, top 26.8 local (body bottom), pins same spots.
- Pin holes REMOVED (user 2026-12-09; backing plugs into a slot instead). build_base_v2.py re-applies navy.
- Plinth step (0.8 top chamfer) → tapered block, flat top (covers body footprint x54-169.5, y-82.5..-48.3 world) → front face leans ~8.5°, plate pocket 96.3x18.9 (4 chamfer) x1.2 deep centred on face. Symmetric about x=112.75 world (body centre): front (plate side) narrower, back wider w/ 3 mm corner chamfers. Closed mesh, 139.5x51.0x26.8 (now 150.7 wide, see Tripo section).
- Colour navy #1B2A5E (material `NP_Base_navy`). Look target: `Images\The Great North Pole Magic Mix-Up - NB.png` (navy base + navy backing, yellow plate frame).
- Renders `Renders\2026-12-09_base-remake\v2_*.png`. Not exported yet (`STL\Base\NPMixUp_Base.stl` = old).

## Base (2026-12-08)
- Scripts `build_base_a..e.py`, `export_base.py`. Copy of Trophy2 → old plaque flattened to face (99x19.4), pocket 96.3x18.9x1.2 (plate +0.15/side) at x148.8 z23.1 (source frame) → rotated -8.39° about X (underside was sloped; now flat, face leans back) → z=0.
- Split at z 26.8 (base top): NP_Base / NP_Body. 0.1 mm skin trimmed off body front bottom.
- Pins: 2x Ø5.0 x 11.4 (0.4 chamfer) printed; holes Ø5.4 x 6 deep in base top + body bottom at x112/186, y-1. Glue.

## Plan
- Trophy2 = base for all. Trophy1 girl elf = interchangeable insert onto Trophy2. Girls = all except Samson.
- Split like `Projects\13Chime` (base w/ slot, top piece, separate name plate).

## Name plate
- 96 x 18.6 mm octagon (4 mm chamfer) = Trophy2 plaque outer frame. Cream panel 1.2 inside frame (fil 1, sits in 1.2 base recess), yellow frame 2.4 w x 2.4 tall full height (fil 2, edges all yellow), name + snowflakes +1.0 green (fil 3). 3MF part id must = component objectid (else colours lost).
- Font Georgia Bold Italic, cap 7.5, shrinks to 65 mm. Snowflake = Segoe UI Symbol U+2744, 9 mm.
- Pipeline: `Scripts\build_nameplates.py` (live socket, exports STLs to `STL\NamePlates`) → `Scripts\build_nameplate_3mf.py` seed → convert_printer A1mini → apply_3mf (walls 3, ironing top) → check_3mf PASS.
