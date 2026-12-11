"""Tripo machine glb -> collection 'Tripo_Machine', object 'Tripo_Machine_Src' (mm, upright, front -y, feet z=0), left of the trophies. Run via bx.py."""
import bpy, math
from mathutils import Matrix
X0 = -340.0
assert "Tripo_Machine_Src" not in bpy.data.objects, "already imported"
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath="G:/Blender/blender-mcp/Projects/NPMixUp/TripoExports/Machine/machine.glb", merge_vertices=True)
new = [o for o in bpy.data.objects if o not in before]; o = next(o for o in new if o.type == "MESH")
col = bpy.data.collections.get("Tripo_Machine")
if col is None: col = bpy.data.collections.new("Tripo_Machine"); bpy.context.scene.collection.children.link(col)
for c in list(o.users_collection): c.objects.unlink(o)
col.objects.link(o)
mw = o.matrix_world.copy(); o.parent = None
o.data.transform(mw); o.data.transform(Matrix.Scale(150.0 / max(v.co.z for v in o.data.vertices), 4))  # GLB is 1000 mm high -> 150 like the girl
o.matrix_world = Matrix.Translation((X0, 0, 0))
o.name = o.data.name = "Tripo_Machine_Src"; bpy.context.view_layer.update()
for e in new:
    if e != o: print("extra removed", e.name); bpy.data.objects.remove(e)
print(o.name, [round(v, 1) for v in o.dimensions], len(o.data.polygons), len(o.data.vertices), o.data.materials[:], [tuple(round(x, 1) for x in o.matrix_world @ __import__("mathutils").Vector(c)) for c in (o.bound_box[0], o.bound_box[6])])
import bmesh
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = bytearray(len(bm.verts)); isl = []
for v in bm.verts:
    if seen[v.index]: continue
    st = [v]; seen[v.index] = 1; n = 0; lo = [1e9] * 3; hi = [-1e9] * 3
    while st:
        a = st.pop(); n += 1
        for i in range(3): lo[i] = min(lo[i], a.co[i]); hi[i] = max(hi[i], a.co[i])
        for e in a.link_edges:
            b = e.other_vert(a)
            if not seen[b.index]: seen[b.index] = 1; st.append(b)
    isl.append((n, [round(q, 1) for q in lo], [round(q, 1) for q in hi]))
isl.sort(reverse=True, key=lambda t: t[0]); print("shells", len(isl)); [print(i) for i in isl[:25]]
print("nonmanifold", sum(1 for e in bm.edges if not e.is_manifold)); bm.free()
for m in o.data.materials: print([(n.image.name, tuple(n.image.size)) for n in m.node_tree.nodes if n.type == "TEX_IMAGE"])
