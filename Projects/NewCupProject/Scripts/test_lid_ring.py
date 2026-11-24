"""Export a short test ring (top of the cup, z >= Z_CUT) + the cap, to test the lid snap fit
without printing the whole cup. Output: NewSTL/test/lid_test_ring.stl, NewSTL/test/cap.stl.

Run: blender -b <file.blend> --python test_lid_ring.py
"""
import bpy, bmesh, math, mathutils, os

Z_CUT = 104.5
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "NewSTL", "test")
os.makedirs(OUT, exist_ok=True)

cup = bpy.data.objects["New_Cup_NoFloats_Half"]
ring = cup.copy(); ring.data = cup.data.copy(); bpy.context.scene.collection.objects.link(ring)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = (v.co.x * 120, 41.91 + v.co.y * 120, Z_CUT + (v.co.z + 0.5) * 30)
bme = bpy.data.meshes.new("Box"); bm.to_mesh(bme); bm.free()
box = bpy.data.objects.new("Box", bme); bpy.context.scene.collection.objects.link(box)
md = ring.modifiers.new("b", 'BOOLEAN'); md.operation = 'INTERSECT'; md.solver = 'EXACT'; md.object = box
me = bpy.data.meshes.new_from_object(ring.evaluated_get(bpy.context.evaluated_depsgraph_get()))
ring.modifiers.clear(); ring.data = me; bpy.data.objects.remove(box); bpy.data.meshes.remove(bme)


def export(ob, path, M):
    m = ob.data.copy(); m.transform(ob.matrix_world); m.transform(M)
    vs = [v.co for v in m.vertices]
    mn = [min(v[i] for v in vs) for i in range(3)]; mx = [max(v[i] for v in vs) for i in range(3)]
    m.transform(mathutils.Matrix.Translation((-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2])))
    bm = bmesh.new(); bm.from_mesh(m)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.005)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.005)
    for _ in range(4):                               # repair slivers where the slice cut the mesh
        bad = [e for e in bm.edges if not e.is_manifold]
        if not bad: break
        bmesh.ops.delete(bm, geom=list({f for e in bad for f in e.link_faces}), context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        r = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bmesh.ops.triangulate(bm, faces=r["faces"])
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm = sum(not e.is_manifold for e in bm.edges); bm.to_mesh(m); bm.free()
    e = bpy.data.objects.new("exp", m); bpy.context.scene.collection.objects.link(e)
    bpy.ops.object.select_all(action='DESELECT'); e.select_set(True); bpy.context.view_layer.objects.active = e
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, ascii_format=False)
    print(f"TEST {os.path.basename(path)} dims {tuple(round(x, 2) for x in e.dimensions)} nonmanifold {nm} faces {len(m.polygons)}")
    bpy.data.objects.remove(e)


export(ring, os.path.join(OUT, "lid_test_ring.stl"), mathutils.Matrix.Identity(4))
# cap test ring: rim + plug only (top plate removed), cut 5mm above the rim seat; print cut face down
Z_CAP_CUT = 116.84 + 5.0   # above the finger scoop
cap = bpy.data.objects["Cap"]
capr = cap.copy(); capr.data = cap.data.copy(); bpy.context.scene.collection.objects.link(capr)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = (v.co.x * 120, 41.91 + v.co.y * 120, Z_CAP_CUT - (0.5 - v.co.z) * 30)
bme = bpy.data.meshes.new("Box"); bm.to_mesh(bme); bm.free()
box = bpy.data.objects.new("Box", bme); bpy.context.scene.collection.objects.link(box)
md = capr.modifiers.new("b", 'BOOLEAN'); md.operation = 'INTERSECT'; md.solver = 'EXACT'; md.object = box
me = bpy.data.meshes.new_from_object(capr.evaluated_get(bpy.context.evaluated_depsgraph_get()))
capr.modifiers.clear(); capr.data = me; bpy.data.objects.remove(box); bpy.data.meshes.remove(bme)
export(capr, os.path.join(OUT, "cap_test_ring.stl"), mathutils.Matrix.Rotation(math.pi, 4, 'X'))
bpy.data.objects.remove(capr)
bpy.data.objects.remove(ring)
