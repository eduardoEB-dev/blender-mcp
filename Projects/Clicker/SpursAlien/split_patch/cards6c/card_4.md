CARD 4 - split volume probe (fix 2)
File: clicker3d_blender.py, after the pin-hole booleans (~237). full_vol already computed (~219).
- pin hole vol = 3 * 2 * pi * (pin_d/2)^2 * pin_depth (both halves).
- print "@@ probe split volume: full <v> halves <v> diff <v> OK|FAIL", OK when |full - halves - pinholes| < 1% of full.
- cutters already span zmin_c..zmax_c - leave that.
CHECK: py_compile.
