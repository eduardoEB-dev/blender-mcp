# Export cup holder STLs (print-oriented, centered, z0 on bed) -> Pop Corn Bucket/STL/CupHolder/<A1 mini|X2D>/
# Run inside Blender after cup_holder.py. BandBot flipped (flat top face on bed); BandTop + Holder upright.
# BandTop also exported as _Red (below seam) + _White (above) parts w/ shared origin, and whole w/ seam edge loop.
# FitTest = holder cut at z <= FIT_Z (floor + ring base + bottom-key slot) -> quick cup/key fit print.
import bpy, bmesh, os, math
from mathutils import Matrix, Vector

TAG = globals().get("PB_TAG", "")
_src = open(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\Scripts\bucket.py", encoding="utf-8").read()
exec(_src.split("\nc = coll(")[0])                # bucket math only (seam heights)
SEAM1 = bands[1][1]                                # Ring5 red (below) / Ring4 white (above)
FIT_Z = 23.0
OUT = os.path.join(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\STL\CupHolder", {"": "A1 mini", "_X2D": "X2D"}[TAG])
os.makedirs(OUT, exist_ok=True)
P = "CH%s_" % TAG
PARTS = [("BandBot", "CupHolder_1_BandBottom", True), ("BandTop", "CupHolder_2_BandTop", False),
         ("Holder", "CupHolder_3_Holder", False)]

coll = bpy.data.collections.get("_export") or bpy.data.collections.new("_export")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)

def center_of(me):
    vs = [v.co for v in me.vertices]
    return Vector(((min(v.x for v in vs) + max(v.x for v in vs)) / 2, (min(v.y for v in vs) + max(v.y for v in vs)) / 2,
                   min(v.z for v in vs)))

def export(me, fname, c=None):
    """c = shared shift (color parts keep same origin -> line up in Bambu); default = own bbox."""
    c = c if c is not None else center_of(me)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("_exp", me); coll.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, fname + ".stl"), export_selected_objects=True, ascii_format=False)
    bpy.context.view_layer.update()
    print(f"{fname:28s} {tuple(round(d, 1) for d in o.dimensions)} mm  non-manifold {nm}")
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)

def seam_cut(me, z, keep=None):
    """Bisect at plane z. keep None = whole mesh w/ edge loop (paint line); 'below'/'above' = capped half."""
    bm = bmesh.new(); bm.from_mesh(me)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                               plane_co=(0, 0, z), plane_no=(0, 0, 1),
                               clear_inner=(keep == 'above'), clear_outer=(keep == 'below'))
    if keep:
        cut = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        bmesh.ops.triangle_fill(bm, edges=cut, use_beauty=True, use_dissolve=False)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    out = bpy.data.meshes.new("_seam"); bm.to_mesh(out); bm.free(); return out

for n, fname, flip in PARTS:
    me = bpy.data.objects[P + n].data.copy()
    if flip: me.transform(Matrix.Rotation(math.pi, 4, 'X'))
    export(me, fname)                              # v2: no color split (user)

# fit test: holder bottom slice
src = bpy.data.objects[P + "Holder"]
t = src.copy(); t.data = src.data.copy(); coll.objects.link(t); t.matrix_world = Matrix.Identity(4)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = Vector((v.co.x * 1000, v.co.y * 1000, v.co.z * 1000 + 500 + FIT_Z))
cm = bpy.data.meshes.new("_cut"); bm.to_mesh(cm); bm.free()
cu = bpy.data.objects.new("_cut", cm); coll.objects.link(cu)
m = t.modifiers.new("b", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cu; m.solver = 'EXACT'
bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name)
bpy.data.objects.remove(cu); bpy.data.meshes.remove(cm)
me = t.data; bpy.data.objects.remove(t)
export(me, "CupHolder_0_FitTest")
bpy.data.collections.remove(coll)
