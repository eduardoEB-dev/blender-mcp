CARD 1 - give the halves their own print key. Prev: none. Next: card 2.

Bug: clicker3d_blender.py ~378 records BOTH halves as object "Cap". place_print (clicker_bl.py) groups by object, so it flips the
whole group with the first record's flip -> in the 3MF the halves are STACKED (top half dome-down at z 0-11.5, bottom half on top).
Allowed: that one recs.append line in clicker3d_blender.py only.
Fix: replace the object key "Cap" with
  ("CapB" if o is bot else "CapT") if cap_bot is not None else "Cap"
Keep paint= and flip= exactly as they are.
CHECK: python -I -m py_compile on the file.
