Run this now yourself. Don't write a prompt for anyone.

TASK: add a SPLIT SAUCER option to the 3D clicker (the cap prints as two halves glued together, so it needs NO supports).
Work ONLY in a new copy. Never write in G:\Blender\blender-mcp\Projects\Workflows\.

1. Copy the folder G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\beam_patch\Image Clicker  ->  G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker
   (all files). Edit only the copy. Read clicker3d.py, clicker3d_blender.py, clicker_bl.py (slab, boolean, finalize,
   part_record, place_print), clicker_lib.py (write_seed, optimize) first.

2. clicker3d.py
   - New arg: --split, default "none"; values none | auto | <mm>. <mm> = height above the model bottom.
     auto = the z of the widest section of the model (biggest section(zz).area, zz from 0.2 to HGT-0.2 in 0.2 steps).
   - The split z must be above the cut / post top (zc) + 2.0 and below HGT - 2.0, else die with a clear message.
   - Pins: 3 holes d1.9 (for 1.75 filament pins), each 3.0 deep into each half (pin length 5.5).
     Place them on the split section shrunk by 2.5 mm (section(zs).buffer(-2.5)), at least 2.2 mm from the socket
     square (need) and from each other 8 mm or more. Use uneven angles (e.g. 0, 110, 235 deg) so the halves only
     fit one way. If 3 do not fit: die and say why.
   - Put in the job json: "split_z": zs (model frame) or null, "pins": [[x, y], ...], "pin_d": 1.9, "pin_depth": 3.0.
   - Print: "split: at <zs> mm (top half <h1> mm, bottom half <h2> mm incl. post), 3 pins d1.75 x 5.5 (filament), superglue"
   - When split is on: SUP = False unless --supports on (print "SUPPORTS: off (split)").
   - 3MF groups: plate 1 = "Cap" = both halves (objects "Cap Top" + "Cap Bottom", both painted), plate 2 = "Body".
     build.json: add "split_z", "pins", parts list.

3. clicker3d_blender.py (build mode)
   - The cut/post/plinth + socket_cut stay as they are. If split_z: BEFORE B.finalize, make two copies of the cap:
     top = cap minus slab below split_z; bottom = cap minus slab above split_z (B.slab with big_box, B.boolean).
     Cut the pin holes (cylinders d pin_d) into both: top from split_z up pin_depth, bottom from split_z down pin_depth.
     B.clean + B.finalize each half. Paint each half the same way as the cap now (nearest original surface; new faces
     = base slot). Then remove the one-piece cap from the outputs (keep it hidden for the assembled renders if easier).
   - Print orientation: top half = split face on the bed (dome up, no flip). Bottom half = flip=True (split face on
     the bed, post/socket up). Use part_record(..., flip=...) and place_print.
   - Overhang: report per half in ITS print orientation: "BL overhang top <n> mm2, bottom <n> mm2". Keep the line
     "BL overhang <total>" so clicker3d.py still parses it.
   - Probes (print "@@ probe ... OK/FAIL"):
     a) each half: nonmanifold 0, shells 1, volume > 0
     b) pins aligned: each pin xy is a hole in BOTH halves (point at split_z +/- 1.5 is NOT inside the half)
     c) pin wall: point 1.2 mm out from each hole edge at split_z +/- 1.5 IS inside the half
     d) socket still opens (existing socket_probes run on the bottom half)
   - New image Images\preview_split.png: halves exploded 15 mm apart, painted, angle view.

4. TEST (dry run, nothing else). Run and wait for it to finish:
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --name SpursAlien --out-dir "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test" --body beam --body-color White --colors 5 --split auto --dry-run
   Fix your code until it runs with no ERROR and no probe FAIL.

5. Paste back ONLY: the lines starting with colors:, base:, split:, cap:, body:, SUPPORTS:, BL overhang, @@ probe, @@ part,
   any ERROR/Traceback, and the list of files you changed. Open preview_split.png and say in one line what you see.
