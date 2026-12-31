CARD 13 - delete full cap + section preview uses both halves. Prev: card 12 (top moved). Next: card 14.

Allowed: clicker3d_blender.py ~302-310 and the "section_copy" line (~430).
1. Split only: after the "top on bottom" probe, delete the full cap: bpy.data.objects.remove(cap_assembled, do_unlink=True).
   (Only when cap_top is not None. With --split none cap_assembled IS cap - never delete it.)
2. section_copy: split -> [bot, top, body] + prox; none -> [cap, body] + prox (as now).
CHECK: py_compile. grep cap_assembled: no use after the delete.
Append FIXLOG.md: "card 13 DONE: <lines> | check: <result>". Then next card.
