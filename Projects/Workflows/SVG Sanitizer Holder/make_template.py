"""One-time: build casing_template.stl from the Minnie PocketBac holder 3MF (casing part + its negative cylinder
-> real thumb hole). Run with Blender:  blender -b --factory-startup --python make_template.py -- <src.3mf>
Writes casing_template.stl + casing_template.json next to this file. Casing local frame: top plate (face glue side)
= +Z (top z = 13), open end (bottle/cap side) = -Y, closed end with thumb hole = +Y."""
import bpy, bmesh, json, os, re, sys, zipfile
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[sys.argv.index("--") + 1]
z = zipfile.ZipFile(src)
objs = z.read("3D/Objects/object_12.model").decode()
main = z.read("3D/3dmodel.model").decode()
def mesh(i):
    m = re.search(rf'<object id="{i}".*?</object>', objs, re.S).group(0)
    V = [tuple(map(float, v)) for v in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', m)]
    T = [tuple(map(int, t)) for t in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', m)]
    return V, T
def comp(i):  # 3MF row-vector 3x4 -> Blender column Matrix
    t = list(map(float, re.search(rf'objectid="{i}"[^>]*transform="([^"]+)"', main).group(1).split()))
    return Matrix(((t[0], t[3], t[6], t[9]), (t[1], t[4], t[7], t[10]), (t[2], t[5], t[8], t[11]), (0, 0, 0, 1)))
bpy.ops.wm.read_factory_settings(use_empty=True)
def make(name, i, mat):
    V, T = mesh(i); me = bpy.data.meshes.new(name); me.from_pydata(V, [], T); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = mat; return o
cas = make("Casing", 1, Matrix.Identity(4))
cyl = make("ThumbCyl", 5, comp(1).inverted() @ comp(5))          # cylinder in casing-local frame
mod = cas.modifiers.new("hole", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = cyl; mod.solver = "EXACT"
bpy.context.view_layer.objects.active = cas; bpy.ops.object.modifier_apply(modifier=mod.name)
bm = bmesh.new(); bm.from_mesh(cas.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
nm = sum(1 for e in bm.edges if not e.is_manifold); bm.to_mesh(cas.data); bm.free()
c = cyl.matrix_world @ Vector((0, 0, 0)); ax = (cyl.matrix_world.to_3x3() @ Vector((0, 0, 1)))
bpy.data.objects.remove(cyl)
cas.select_set(True)
bpy.ops.wm.stl_export(filepath=os.path.join(HERE, "casing_template.stl"), export_selected_objects=True, ascii_format=False)
vs = np.array([v.co[:] for v in cas.data.vertices])
info = {"source": os.path.basename(src), "bbox_min": vs.min(0).round(3).tolist(), "bbox_max": vs.max(0).round(3).tolist(),
        "top_z": float(vs[:, 2].max()), "open_end": "-Y", "thumb_hole": {"center": [round(x, 3) for x in c], "axis": [round(x, 4) for x in ax]},
        "nonmanifold_edges": nm, "faces": len(cas.data.polygons)}
json.dump(info, open(os.path.join(HERE, "casing_template.json"), "w"), indent=1)
print("@@", json.dumps(info))
