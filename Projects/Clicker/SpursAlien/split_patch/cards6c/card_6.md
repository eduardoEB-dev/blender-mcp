CARD 6 - pin probes rewrite (fix 6)
File: clicker3d_blender.py, grep "Per-pin probes" (~246-283). Rewrite the block + its comment.
Per pin, per half (sz = split z; top uses +, bottom uses -):
- hole: (px, py, sz +/- 1.5) NOT inside
- hole bottom: (px, py, sz +/- 3.5) IS inside
- wall: 4 pts at radius 2.15 (hole edge + 1.2) at sz +/- 1.5 ALL inside
- print "@@ probe pin<i> top|bottom: OK|FAIL (hole, bottom, 4x wall)"; on FAIL one DEBUG line with the 6 bools.
CHECK: py_compile. grep: no "r_wall = 1.2" left.
