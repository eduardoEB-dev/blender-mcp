# Patch 2: close belly / under-mitten hole (+ tiny pinch next to it), -X side. Run after patch1 (edited mesh, no re-import).
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\holefill.py", encoding="utf-8").read())
o = bpy.data.objects["Remix"]
bm = bmesh.new(); bm.from_mesh(o.data)
for loop in boundary_loops(bm):
    lo, hi = loop_box(loop)
    fs = fill_loop(bm, loop)
    print("filled", len(loop), "->", len(fs), "faces", [round(a, 1) for a in lo], [round(a, 1) for a in hi])
bm.to_mesh(o.data); bm.free(); o.data.update()
bm = bmesh.new(); bm.from_mesh(o.data)
print("boundary edges left", sum(1 for e in bm.edges if e.is_boundary), "nonmanifold", sum(1 for e in bm.edges if not e.is_manifold),
      "signed vol", round(bm.calc_volume(signed=True)))
bm.free()
