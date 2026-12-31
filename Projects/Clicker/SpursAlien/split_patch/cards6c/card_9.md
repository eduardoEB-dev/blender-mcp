CARD 9 - pin PLACEMENT fix (clicker3d.py only). Prev: pin probes FAIL. Next: run both tests.

Diagnosis (Claude, 2026-12-13): frames are FINE. Do NOT touch matrix_world / cutter z / prims / probes in clicker3d_blender.py.
Bug = clicker3d.py ~240: pins are picked on section(zs).buffer(-2.5) = ONLY the split plane. The saucer rim is thin:
at zs +/- 3.5 the cap is much narrower than at zs, so pins at r~15 sit OUTSIDE the halves there
(DEBUG: base=False, wall[3] (the outer point, -y) False; hole "OK" only because it is outside the cap = false pass).
Also pins cluster at the front (sorted by y) -> spread them.

Do (clicker3d.py ~240-260, nothing else):
1. band = intersection of section(z) for z in (zs-3.5, zs-1.5, zs, zs+1.5, zs+3.5), then .buffer(-2.5).
   Use the same try/make_valid guard as _area. Empty -> die("--split ...: halves too thin for 3.0 mm pins at z=..").
   MultiPolygon -> C.biggest (keep).
2. Spread: from cand (same socket-square filter), pick pin 0 = cand with min y; pins 1, 2 = cand closest to angle
   +120 / +240 deg from pin 0 around the band centroid. Still require >= 8 mm apart, else die (keep message).
3. Print "split: pin band area <a> mm2, pins at r <r0> <r1> <r2> mm" (r from band centroid).

CHECK: run both test cmds from QWEN6c.md (auto out-dir split_test, none out-dir split_test_none).
Done = all 6 "@@ probe pin" OK, split volume OK, BL DONE, no ERROR/Traceback/FAIL in either run.
