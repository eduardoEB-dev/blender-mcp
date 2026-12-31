CARD 10 - fix section() + remove the fallback (clicker3d.py only). Prev: card 9 (half done). Next: run both tests.

STOP the B.inside() theory. B.inside is fine. You read the DEBUG line backwards:
  hole=False = hole point NOT inside = CORRECT (it is a hole).
  base=False = point under the hole bottom NOT inside = WRONG (pin is off the part).
  wall[3]=False = outer wall point outside = WRONG (pin too close to the edge).
= pins still at the OLD place. Why (Claude checked, 2026-12-13):
  section(5.5) THROWS "TopologyException: side location conflict" (model has 16000 open edges, bad polygons).
  _sect() turns that into an empty Polygon -> intersection empty -> your fallback uses section(zs) alone = the old bug.
  With the fix below: slices 3.5/5.5/7/8.5/10.5 = 1127/1432/1590/1445/777 mm2, band after -2.5 = 549 mm2, outer r 13.2
  (old pins were at r 15.3 -> outside the halves at +/-3.5).

Do:
1. clicker3d.py section(), last 2 lines -> fix each polygon before the union:
     ps = [p.buffer(0) for p in polygonize(MultiLineString(segs))]
     ps = [p for p in ps if not p.is_empty]
     if not ps: return Polygon()
     g = unary_union(ps).buffer(0)
     return C.filled(g) if not g.is_empty else Polygon()
2. DELETE the "Dished/concave profile ... Fall back to the single slice at zs" block. Empty band -> die (keep that die).
3. Keep the rest of card 9 (120 deg spread, >= 8 mm, print "split: pin band area <a> mm2, pins at r ..").
   Expect band area ~549 mm2 (C.filled may change it a little), pins r ~13.
Do NOT edit clicker3d_blender.py or clicker_bl.py. No test scripts.

CHECK: both test cmds from QWEN6c.md. Done = all 6 "@@ probe pin" OK, split volume OK, BL DONE, no ERROR/Traceback/FAIL.
Append to FIXLOG.md: "card 10 DONE: <lines> | check: <pin band line + 6 probe lines>".
