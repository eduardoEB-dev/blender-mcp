CARD 3 - halves at assembled height, delete full cap (fix 1)
File: clicker3d_blender.py, grep "back_rest - min" / "_capz_loc" (~290-301), and per-color copies (~335-343).
- offset = back_rest - min z of the FULL cap; set the SAME offset on bot AND top.
- socket_probes + "@@ probe cap back on the stem" run on BOT, not cap_assembled.
- per-color copies: split -> build from bot (slots_bot) and top (slots_top); none -> cap + slots as before.
- after the offset is applied: delete the full cap object (not in blend, not in renders).
CHECK: py_compile. grep: no use of cap_assembled after the delete.
