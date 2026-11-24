import bpy, bmesh, math, mathutils, sys
D = sys.argv[-1]
R = mathutils.Matrix.Rotation
jobs = {  # object -> (file, rotation into print orientation)
    "New_Cup_NoFloats_Half": ("cup.stl", mathutils.Matrix.Identity(4)),                 # upright
    "Cap": ("cap.stl", R(math.pi, 4, 'X')),                                             # top face on bed
    "Handle": ("handle.stl", mathutils.Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))),  # flat C, as original STL
    "HandlePin": ("handlePin.stl", R(-math.pi / 2, 4, 'Y')),                            # head down (+X -> -Z)
}
for name, (fn, M) in jobs.items():
    src = bpy.data.objects[name]
    me = src.data.copy(); me.transform(src.matrix_world); me.transform(M)
    vs = [v.co for v in me.vertices]
    mn = mathutils.Vector([min(v[i] for v in vs) for i in range(3)]); mx = mathutils.Vector([max(v[i] for v in vs) for i in range(3)])
    me.transform(mathutils.Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
    bm = bmesh.new(); bm.from_mesh(me)              # remove boolean micro-slivers that collapse in float32 STL
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.005)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.005)
    for _ in range(3):
        bad = [e for e in bm.edges if not e.is_manifold]
        if not bad: break
        bmesh.ops.delete(bm, geom=list({f for e in bad for f in e.link_faces}), context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        r = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bmesh.ops.triangulate(bm, faces=r["faces"])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("exp_" + name, me); bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.stl_export(filepath=f"{D}/{fn}", export_selected_objects=True, ascii_format=False, apply_modifiers=True)
    bpy.data.objects.remove(ob)
for name, (fn, M) in jobs.items():
    bpy.ops.wm.stl_import(filepath=f"{D}/{fn}"); o = bpy.context.selected_objects[0]
    bm = bmesh.new(); bm.from_mesh(o.data)
    print(f"EXP {fn}: faces {len(o.data.polygons)} dims {tuple(round(x, 2) for x in o.dimensions)} "
          f"zmin {min(v.co.z for v in o.data.vertices):.3f} nonmanifold {sum(not e.is_manifold for e in bm.edges)} vol {bm.calc_volume():.0f}")
    bm.free(); bpy.data.objects.remove(o)
