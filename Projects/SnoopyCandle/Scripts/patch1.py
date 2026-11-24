# Patch 1 (user cleaned old-arm leftovers by hand, -X side): close leg-top hole + small foot holes. Works on edited mesh (no re-import).
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\holefill.py", encoding="utf-8").read())
o = bpy.data.objects["Remix"]
bm = bmesh.new(); bm.from_mesh(o.data)
done = 0
for loop in boundary_loops(bm):
    lo, hi = loop_box(loop)
    leg = hi[1] < -28 and len(loop) > 50          # leg top (y -47..-31)
    foot = len(loop) < 20 and lo[1] < -40           # small foot holes
    if leg or foot:
        fs = fill_loop(bm, loop)
        print("filled", len(loop), "->", len(fs), "faces", [round(a, 1) for a in lo], [round(a, 1) for a in hi])
        done += 1
bm.to_mesh(o.data); bm.free(); o.data.update()
bm = bmesh.new(); bm.from_mesh(o.data)
print("boundary edges left", sum(1 for e in bm.edges if e.is_boundary), "nonmanifold", sum(1 for e in bm.edges if not e.is_manifold))
for loop in boundary_loops(bm):
    lo, hi = loop_box(loop); print("open", len(loop), [round(a, 1) for a in lo], [round(a, 1) for a in hi])
bm.free()
