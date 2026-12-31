"""Import a Tripo GLB into the blend (mm, front -y, bottom z=0, centred on x_off).
Run: python -I hl.py <blend> import_tripo.py <glb> <ObjName> <width_mm> <x_off>
New blend (file missing) -> empty scene in mm, saved to <blend>."""
import bpy, bmesh, os, sys
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
blend, glb, name, width, xoff = a[0], a[1], a[2], float(a[3]), float(a[4])
if not bpy.data.filepath:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    u = bpy.context.scene.unit_settings; u.system = "METRIC"; u.scale_length = 0.001; u.length_unit = "MILLIMETERS"
assert name not in bpy.data.objects, f"{name} already in blend"
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=glb, merge_vertices=True)
new = [o for o in bpy.data.objects if o not in before]
o = next(o for o in new if o.type == "MESH")
mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Identity(4); o.data.transform(mw)
for e in new:
    if e != o: bpy.data.objects.remove(e)
col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
for c in list(o.users_collection): c.objects.unlink(o)
col.objects.link(o)
o.name = o.data.name = name
import numpy as np
co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
lo, hi = co.min(0), co.max(0); k = width / (hi[0] - lo[0])
c = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
co = (co - c) * k + np.array([xoff, 0, 0]); o.data.vertices.foreach_set("co", co.ravel()); o.data.update()
# report
lo, hi = co.min(0), co.max(0)
e = np.empty(len(o.data.loops), np.int64); o.data.loops.foreach_get("edge_index", e)
cnt = np.bincount(e, minlength=len(o.data.edges)); nm = int((cnt != 2).sum())
imgs = [(n.image.name, tuple(n.image.size)) for m in o.data.materials if m and m.use_nodes for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
for im in bpy.data.images:
    if im.source == "FILE" or im.packed_file: im.pack() if not im.packed_file else None
print(f"@@ {name}: scale x{k:.2f}, size {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f} mm (x,y=depth,z), x {lo[0]:.1f}..{hi[0]:.1f}")
print(f"@@ {name}: tris {sum(len(p.vertices)-2 for p in o.data.polygons)}, verts {len(o.data.vertices)}, nonmanifold edges {nm}, mats {[m.name for m in o.data.materials]}, images {imgs}")
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
print(f"@@ saved {blend} ({os.path.getsize(blend)/1e6:.0f} MB)")
