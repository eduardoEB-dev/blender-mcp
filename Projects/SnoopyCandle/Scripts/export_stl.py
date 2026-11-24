# V3 STL export (2026-11-01): one STL per printable part, assembled-in-place coords (mm). Body = Remix ∪ ArmL ∪ ArmR
# (temp copy, MANIFOLD union; scene objects untouched). Glue keys: collar 5.8 tall, ear/nose 6.2 -> 2 STLs, count in name,
# tilted keys squared to world axes (flat on bed). Pre-triangulated via safe_tri (exporter's own ngon triangulation
# made duplicate diagonals -> Bambu non-manifold edges after weld).
import bpy, bmesh, os
from mathutils import Matrix, Vector
STL = bpy.path.abspath("//../STL")
os.makedirs(STL, exist_ok=True)
PARTS = {"Body.stl": ["Remix", "ArmL", "ArmR"], "Head.stl": ["RemixHead"], "EarR.stl": ["EarR_s"], "EarL.stl": ["EarL_s"],
         "Nose.stl": ["Nose"], "Collar.stl": ["Collar"], "Bowl.stl": ["Bowl"], "Paw.stl": ["Paw"], "Spot.stl": ["Spot"],
         "Dowel.stl": ["Dowel"], "GlueKey_collar_x4.stl": ["GlueKey1"],
         "GlueKey_earnose_x6.stl": ["GlueKey5"],   # tail rejoined to body (tailjoin.py) -> no Tail / GlueKey_tail
         "Head_EyeL.stl": ["EyeL_c"], "Head_EyeR.stl": ["EyeR_c"], "Head_Smile.stl": ["Smile_c"],   # colorparts.py: load w/ Head.stl as parts
         "GrassBase.stl": ["GrassBase"],   # grassbase.py: optional
         "SnowBase.stl": ["SnowBase"]}   # snowbase.py: optional
ONLY = globals().get("ONLY")       # run.py export_stl.py ONLY=["SnowBase.stl"] -> export just those
exec(open(os.path.join(bpy.path.abspath("//../Scripts"), "safe_tri.py"), encoding="utf-8").read())
view = {o.name: o.hide_get() for o in bpy.data.objects}


def check(ob):
    b = bmesh.new(); b.from_mesh(ob.data); b.transform(ob.matrix_world)
    nm = sum(1 for e in b.edges if len(e.link_faces) != 2); v = b.calc_volume(signed=True)
    xs = [p.co for p in b.verts]; dims = [max(c[i] for c in xs) - min(c[i] for c in xs) for i in range(3)]
    b.free(); return nm, v, dims


for fn, names in PARTS.items():
    if ONLY and fn not in ONLY: continue
    src = [bpy.data.objects[n] for n in names]
    ob = src[0].copy(); ob.data = src[0].data.copy(); ob.name = "_exp"; bpy.context.scene.collection.objects.link(ob)
    if names[0].startswith("GlueKey"):              # square box to world axes
        me = ob.data; v0 = me.vertices[0]; ax = []
        for e in me.edges:
            if v0.index in e.vertices:
                o = e.vertices[1] if e.vertices[0] == v0.index else e.vertices[0]; ax.append((me.vertices[o].co - v0.co).normalized())
        ax.sort(key=lambda a: abs(a.z)); R = Matrix((ax[0], ax[1], ax[0].cross(ax[1]))); me.transform(R.to_4x4())
    if "print_up" in src[0]:                         # tail.py: stand on cut face, on bed
        me = ob.data; me.transform(Vector(src[0]["print_up"]).rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4())
        me.transform(Matrix.Translation((0, 0, -min(v.co.z for v in me.vertices))))
    for o in src[1:]:
        m = ob.modifiers.new("u", 'BOOLEAN'); m.operation = 'UNION'; m.object = o; m.solver = 'MANIFOLD'
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=m.name)
    b = bmesh.new(); b.from_mesh(ob.data); safe_tri(b); b.to_mesh(ob.data); b.free()
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.stl_export(filepath=os.path.join(STL, fn), export_selected_objects=True, apply_modifiers=True)
    nm, v, d = check(ob)
    print(f"{fn:16s} nonmanifold {nm}  vol {v / 1000:7.1f} cm3  size {d[0]:.1f} x {d[1]:.1f} x {d[2]:.1f}  fits180 {max(d) <= 180}")
    me = ob.data; bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me)
for n, h in view.items():
    if n in bpy.data.objects: bpy.data.objects[n].hide_set(h)
