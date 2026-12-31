CARD 6 - loop variable 'src' overwrites the model source. Prev: card 5 (stopped at renders). Next: card 7.

Bug: clicker3d_blender.py uses 'src' for the imported/remeshed model (~174-182). Two later loops reuse the name 'src':
~381 "for src, paint, tag in ..." (render copies) and ~428 "for src, paint, tag in ..." (split preview).
After them src = top half, so ~418 hides the wrong object and ~456 DELETES CapSplit_T and leaves Model.001 in the saved .blend.
Allowed: in those two loops ONLY, rename the loop variable src -> so (the 'for' line + every use inside that loop body:
bm.from_mesh(src.data) and oc.matrix_world = src.matrix_world.copy()). Do not touch any other 'src'.
CHECK: py_compile. grep -n "src" in the file: the only hits are ~174-183 (model) and ~418 and ~456.
