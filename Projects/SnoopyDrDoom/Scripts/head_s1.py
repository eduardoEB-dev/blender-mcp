# Head v2 (user 2026-11-02): head straight from Snoopy1, no mending w/ candle head. Snoopy1 x8.7 remix transform
# (Ref_Snoopy1), cut at candle neck plane z NECK_Z, keep above, cap flat. Ears + nose stay merged (one piece).
# Old mended Head/EarL/EarR/Nose -> hidden collection Old_v1. Full candle scale; FIG_S later.
NECK_Z = 98.2                       # candle RemixHead bottom (neck end)
old = coll("Old_v1")
for n in ("Head", "EarL", "EarR", "Nose"):
    o = bpy.data.objects.get(n)
    if o: o.name = n + "_v1"; link(o, "Old_v1")
bpy.context.view_layer.layer_collection.children["Old_v1"].hide_viewport = True
bm = bmesh.new(); bm.from_mesh(bpy.data.objects["Ref_Snoopy1"].data)
res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, NECK_Z),
                             plane_no=(0, 0, 1), clear_inner=True)
E = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
bmesh.ops.holes_fill(bm, edges=E, sides=0)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
o = bpy.data.objects.get("Head")
if o: bpy.data.objects.remove(o, do_unlink=True)
h = mesh_obj("Head", bm, "Parts", "white")
bm = bmesh.new(); bm.from_mesh(h.data)
print("Head", len(h.data.vertices), *bbox(h), "nonman/boundary", health(h), "parts", len(bmesh.ops.split_edges(bm, edges=[])) if False else "")
bm.free()
