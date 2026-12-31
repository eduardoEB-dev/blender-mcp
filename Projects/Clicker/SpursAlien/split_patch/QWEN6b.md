Answer: 4 (own answer). Fix it yourself, in G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker only.
clicker3d_blender.py IS yours to edit (QWEN6.md step 3). Do NOT add keep=True: that prints the pins twice. The real bug = pins built wrong.

Spec (QWEN6.md step 3) = filament pins, so HOLES in BOTH halves, NO printed pegs, NO "Pin" parts:
1. Before the split block: `pin_objs = []` (fixes --split none NameError). Leave it empty; delete the "Pin" part_record loop or keep it empty.
2. Remove the UNION. For each pin: one cylinder d pin_d, height 2*pin_depth, CENTERED AT z_split
   (B.prims makes it centered at z=0 -> set obj.location.z = z_split before B.boolean). B.boolean(bot, h, "DIFFERENCE", keep=True),
   then B.boolean(top, h, "DIFFERENCE") (removes it). B.clean each. -> hole 3.0 down into bottom, 3.0 up into top.
3. Missing from QWEN6.md, do them now:
   - probes b) pins aligned (point at z_split -/+ 1.5 on pin xy NOT inside bot/top) and c) pin wall (1.2 mm out from hole edge IS inside)
   - flip: bottom half part_record(..., flip=True), top no flip
   - overhang per half in print orientation: "BL overhang top <n> mm2, bottom <n> mm2" + keep the total line
   - Images\preview_split.png (halves 15 mm apart, painted, angle view)
4. "cap back on the stem: z 16.000 vs 19.300 FAIL" is NOT expected. Every probe FAIL = bug. Find why (print min z of cap before/after
   the split, with --split none and --split auto) and fix it.

TEST with EXACTLY this command (yours used the wrong GLB, name and no out-dir), then again with --split none:
python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --name SpursAlien --out-dir "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test" --body beam --body-color White --colors 5 --split auto --dry-run
Done = both runs: no ERROR, no Traceback, no probe FAIL.

Paste back ONLY (for each run): lines starting colors:, base:, split:, cap:, body:, SUPPORTS:, BL overhang, @@ probe, @@ part,
any ERROR/Traceback, files changed, and one line on what preview_split.png shows.
