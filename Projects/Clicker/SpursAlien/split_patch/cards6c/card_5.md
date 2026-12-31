CARD 5 - split heights (fix 4)
File: clicker3d.py, grep "h1 =" (~264).
- h1 (top) = HGT - zs, NO post. h2 (bottom) = zs + post (unchanged).
- check: h1 + h2 - post == cap height; die() if off by > 0.05.
CHECK: py_compile.
