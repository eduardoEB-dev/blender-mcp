CARD 12 - top half at assembled height. Prev: card 11 (--split none crash fixed, both runs pass). Next: card 13.

Bug (Claude 2026-12-13, seen in split_test\Images\preview_angle.png): top half (dome) sits LOW, not on the bottom half.
clicker3d_blender.py ~247 sets "cap = bot", then ~305 "cap.location.z = _capz_loc" moves ONLY bot. top never moves.
Allowed: clicker3d_blender.py ~302-310 only.
Fix: after "cap.location.z = _capz_loc": if cap_top is not None -> top.location.z = _capz_loc (SAME offset), view_layer.update().
Add probe right after the "cap back on the stem" probe (split only):
  tz = min world z of top verts; bz = max world z of bot verts
  print "@@ probe top on bottom: z <tz> vs <bz> OK|FAIL" (OK when |tz - bz| < 0.02)
CHECK: py_compile clicker3d_blender.py. No test run yet (card 16).
Append FIXLOG.md: "card 12 DONE: <lines> | check: py_compile OK". Then next card.
