STATUS (2026-12-12 21:10, 2nd Qwen chat stopped at 17:44). Claude checked the code. State per fix:
- 3 DONE (widest). bm_stats tuple bug DONE (line ~219).
- 1 NOT done: top not moved; socket_probes + "cap back on the stem" still use cap_assembled (~298-301); full cap not deleted.
- 2 HALF: full_vol computed, probe line "@@ probe split volume" NOT printed yet.
- 4 WRONG: clicker3d.py ~264 h1 adds the post to the TOP half -> h1 = HGT - zs (no post).
- 5 NOT done: clicker3d.py ~291-292 prints TWO SUPPORTS lines -> one line only. clicker3d_blender.py _ov (~302) does not flip bottom.
- 6 WRONG (~246-283): uses r_wall 1.2 (spec 2.15), "base" checked at SAME z (spec: pin xy at split +/- 3.5 IS inside),
  comment says hole bottom NOT inside (wrong). Rewrite exactly per fix 6 below.
- 7 HALF: bot/top one flat color each (spec: PAINTED per-color copies like preview_angle); --split none must delete stale preview_split.png.
Do fixes in this order: 5, 1, 2, 4, 6, 7. Do NOT ask to proceed - just do them. Then run BOTH tests.
Keep your context small: read only the line ranges named, not whole files.

QWEN 6c - split saucer fixes. NEW chat: everything you need is here. Work ONE fix at a time, in order.
Edit ONLY: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py and clicker3d_blender.py
Never edit Projects\Workflows\. keep=True ONLY on the pin-hole cutter (bot DIFFERENCE, then top uses it) - nowhere else. No new scripts. A probe that passes by checking the wrong object = bug.

Context: --split auto|<mm> cuts the 3D cap into bottom half (has socket + post, prints FLIPPED, split face on bed) and
top half (prints as assembled, split face on bed). 3 pin holes d1.9, 3.0 deep into EACH half (filament pins + glue). No supports.

6b result was a FALSE PASS. Fix:
1. Halves at assembled height. clicker3d_blender.py ~298: offset = back_rest - min z of the FULL cap; apply the SAME offset to
   bot AND top (top is not moved now). socket_probes + "cap back on the stem" probe run on BOT, not cap_assembled.
   Delete the full cap object after the split (not in blend, not in renders).
2. Lost volume: halves = 13581 mm3, full cap = 15099. Add probe:
   "@@ probe split volume: full <v> halves <v> diff <v> OK|FAIL" (OK when |full - halves - pin holes| < 1%).
   Hint: cutter_b starts at z 0 (cap may go below 0) - start both cutters 2 mm outside the cap bbox in z.
3. --split auto = WIDEST section (largest section(z).area between lo and HGT-2), NOT the midpoint (clicker3d.py ~222).
   Print "split: widest at <z> mm (<area> mm2)". Expect about 7 mm above the saucer bottom, not 10.1.
4. split: line heights: top half = HGT - zs (NO post), bottom half = zs + post. Check: top + bottom - post = cap height.
5. Overhang in PRINT orientation, split face on the bed: top as assembled; bottom FLIPPED (down-facing after flip =
   normal.z > +0.7071 before flip), measured from the split face. Socket roof not counted.
   --split none must give the old one-piece number again (about 1210 mm2, not 0).
   SUPPORTS: one line only. Split: "SUPPORTS: off (split), overhang top <n> bottom <n> mm2"; either half > 40 -> "WARNING: split half overhang".
6. Pin probes (replace the outer-edge wall probe): per pin, per half:
   hole: pin xy at split face +/- 1.5 NOT inside; hole bottom: pin xy at +/- 3.5 IS inside;
   wall: 4 points 2.15 mm from pin center (hole edge + 1.2) at +/- 1.5 ALL inside.
7. preview_split.png: halves at assembled xy, top lifted 15 mm, PAINTED (per-color copies like preview_angle), view from front-above.
   Write it only with --split; with --split none delete a stale one.

TEST (two out-dirs, so the previews don't overwrite each other):
python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --name SpursAlien --out-dir "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test" --body beam --body-color White --colors 5 --split auto --dry-run
python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --name SpursAlien --out-dir "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test_none" --body beam --body-color White --colors 5 --split none --dry-run
Done = both runs: no ERROR, Traceback, FAIL; split volume OK; none overhang ~1210.

Paste back ONLY, per run, the RAW lines (copy, don't summarize): colors:, base:, split:, cap:, body:, SUPPORTS:, WARNING, BL overhang,
@@ probe, @@ part, ERROR/Traceback. Then files changed + one line on what preview_split.png shows.
