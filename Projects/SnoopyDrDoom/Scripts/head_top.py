# Step 2 head: restore rounded skull top (candle head was cut flat at z190 for the bowl).
# Dome = Snoopy1 (same x8.7 remix transform) above z190, capped. Ear-cap outlines (EarL/R flat tops) extruded up
# split the dome: inside -> ear tops (ears keep their own split seam), rest -> head. Overlap OV below z190 for clean union.
# Full candle scale; scaling to FIG_S later. Rerun-safe from Src_* + Ref_Snoopy1.
OV = 0.1
CUT = CANDLE_CUT_Z

def dome():
    bm = bmesh.new(); bm.from_mesh(bpy.data.objects["Ref_Snoopy1"].data)
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, CUT - OV), plane_no=(0, 0, 1), clear_inner=True)
    E = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.holes_fill(bm, edges=E, sides=0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return mesh_obj("_Dome", bm, "Work")

def ear_prism(ear):
    o = bpy.data.objects[ear]
    bm = bmesh.new(); bm.from_mesh(o.data)
    cap = [f for f in bm.faces if f.calc_center_median().z > CUT - 0.01 and f.normal.z > 0.99]
    keep = set(cap)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for v in bm.verts: v.co.z = CUT - 2 * OV
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]: v.co.z = CUT + 60
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj("_Prism" + ear[-4:], bm, "Work")

head = copy_obj(bpy.data.objects["Src_Head"], "Head", "Parts", "white")
ears = {n: copy_obj(bpy.data.objects["Src_" + n], n, "Parts", "black") for n in ("EarL", "EarR")}
copy_obj(bpy.data.objects["Src_Nose"], "Nose", "Parts", "black")
d = dome()
for n, ear in ears.items():
    pr = ear_prism("Src_" + n)
    top = copy_obj(d, "_Top" + n, "Work"); boolean(top, pr, 'INTERSECT')
    boolean(d, pr, 'DIFFERENCE')
    boolean(ear, top, 'UNION')
    for x in (pr, top): bpy.data.objects.remove(x, do_unlink=True)
boolean(head, d, 'UNION')
bpy.data.objects.remove(d, do_unlink=True)
for o in [head, *ears.values()]:
    print(o.name, len(o.data.vertices), *bbox(o), "nonman/boundary", health(o))
for c in ("Src", "Ref"): bpy.context.view_layer.layer_collection.children[c].hide_viewport = True
