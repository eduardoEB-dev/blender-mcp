CARD 1 - overhang in print orientation (fix 5)
File: clicker3d_blender.py, `def _ov` (~302-314).
- top: as assembled, down-facing = normal.z < -0.7071, measured from the split face (not back_rest).
- bottom: FLIPPED, down-facing after flip = normal.z > +0.7071 BEFORE flip, measured from the split face.
- socket roof not counted. --split none: keep the old one-piece calc (cap, back_rest).
- Print: "BL overhang top <n> mm2, bottom <n> mm2" (split) and always "BL overhang total <n> mm2".
CHECK: python -m py_compile on the file. Bottom must NOT be ~1202 (that is the full-cap number).
