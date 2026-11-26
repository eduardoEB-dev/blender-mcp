# Export popcorn bucket STLs -> Pop Corn Bucket/STL (run inside Blender after bucket.py).
# All files share one offset (whole bucket centered on XY, bottom z0) -> color parts line up when
# loaded together in Bambu Studio ("load as single object with multiple parts" -> pick filament per part).
import bpy, bmesh, os
from mathutils import Matrix

TAG = globals().get("PB_TAG", "")              # "" = A1 mini, "_X2D" = X2D (see bucket.py)
OUT = os.path.join(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\STL", {"": "A1 mini", "_X2D": "X2D"}[TAG])
os.makedirs(OUT, exist_ok=True)
PARTS = [("PopcornBucket" + TAG, "PopcornBucket%s_OnePiece" % TAG)] + \
        [("PB%s_%s" % (TAG, n), "Color_%d_%s" % (i, n)) for i, n in enumerate(
            ("Brim_White", "Ring5_Red", "Ring4_White", "Ring3_Red", "Ring2_White", "Ring1_Red"), 1)]

ref = bpy.data.objects["PopcornBucket" + TAG].data                 # mesh coords (object location = scene offset only)
xs, ys, zs = ([v.co[i] for v in ref.vertices] for i in range(3))
SHIFT = Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs)))
coll = bpy.data.collections.get("_export") or bpy.data.collections.new("_export")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
for name, fname in PARTS:
    me = bpy.data.objects[name].data.copy(); me.transform(SHIFT)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("_exp", me); coll.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, fname + ".stl"), export_selected_objects=True,
                          ascii_format=False)
    print(f"{fname:26s} {tuple(round(d, 1) for d in o.dimensions)} mm  non-manifold {nm}")
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
bpy.data.collections.remove(coll)
