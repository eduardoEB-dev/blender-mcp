# Eye + smile color parts (user 2026-11-01): gimp-mcp SVG outlines (SnoopyHeadSVGs) fitted onto RemixHead by
# svgparts/register.py -> svgparts/outlines.json (3D outline pts on skin + outward dirs + chart uv). Per outline: prism
# = ruled wall from OUT mm outside to DEPTH mm inside along dirs, caps triangulated in chart uv. Part = head ∩ prism,
# head -= prisms. Parts load with Head.stl as one multi-part object in Bambu -> assign black. Rerun-safe from hidden
# RemixHead_precolor. Never raise SystemExit.
import bpy, bmesh, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DEPTH = globals().get("CP_DEPTH", 1.2)     # part depth under skin at the outline (deeper inside the bump)
OUT = 3.0
J = json.load(open(bpy.path.abspath("//../Scripts/svgparts/outlines.json")))
NAMES = {"EyeL": "EyeL_c", "EyeR": "EyeR_c", "Smile": "Smile_c"}

head = bpy.data.objects["RemixHead"]
if head.mode == 'EDIT':
    bpy.ops.object.mode_set(mode='OBJECT')
bk = bpy.data.objects.get("RemixHead_precolor")
if bk is None:
    bk = bpy.data.objects.new("RemixHead_precolor", head.data.copy()); bpy.context.scene.collection.objects.link(bk)
    bk.matrix_world = head.matrix_world.copy(); bk.hide_set(True); bk.hide_render = True
else:
    old = head.data; head.data = bk.data.copy(); head.data.name = "RemixHead"; bpy.data.meshes.remove(old)
bvh = BVHTree.FromObject(bk, bpy.context.evaluated_depsgraph_get())


def prism(name, ring):
    P = [Vector(p) for p in ring["p"]]; D = [Vector(d) for d in ring["dir"]]; n = len(P)
    t = bmesh.new()                                         # cap triangulation in chart uv
    tv = [t.verts.new((u, v, 0)) for u, v in ring["uv"]]
    for i in range(n):
        t.edges.new((tv[i], tv[(i + 1) % n]))
    t.verts.index_update()
    tri = bmesh.ops.triangle_fill(t, use_beauty=True, use_dissolve=False, edges=t.edges[:])["geom"]
    caps = [tuple(v.index for v in f.verts) for f in tri if isinstance(f, bmesh.types.BMFace)]
    t.free()
    b = bmesh.new()
    O = [b.verts.new(P[i] + D[i] * OUT) for i in range(n)]
    I = [b.verts.new(P[i] - D[i] * DEPTH) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        b.faces.new((O[i], O[j], I[j], I[i]))
    for c in caps:
        b.faces.new([O[k] for k in c]); b.faces.new([I[k] for k in reversed(c)])
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    dmin = min(bvh.ray_cast(sum((I[k].co for k in c), Vector()) / 3 + D[c[0]] * 0.0, D[c[0]], 50)[3] or 0 for c in caps)
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    print(f"{name}: ring {n} caps {len(caps)} min skin depth over inner cap {dmin:.2f} top z {max(p.z for p in P):.2f}")
    return ob


def boolean(ob, cutter, op):
    m = ob.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'MANIFOLD'
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)


col = head.users_collection[0]
for key, nm in NAMES.items():
    old = bpy.data.objects.get(nm)
    if old:
        me = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(me)
    cut = prism("_cut_" + key, J[key][0])
    part = bpy.data.objects.new(nm, bk.data.copy()); part.data.name = nm; col.objects.link(part)
    part.matrix_world = head.matrix_world.copy(); part.color = (0.03, 0.03, 0.03, 1)
    boolean(part, cut, 'INTERSECT')
    boolean(head, cut, 'DIFFERENCE')
    b = bmesh.new(); b.from_mesh(part.data)
    print(f"  {nm}: verts {len(b.verts)} vol {b.calc_volume():.1f} mm3 nonmanifold {sum(not e.is_manifold for e in b.edges)}")
    b.free()
    me = cut.data; bpy.data.objects.remove(cut); bpy.data.meshes.remove(me)
b = bmesh.new(); b.from_mesh(head.data)
print(f"RemixHead vol {b.calc_volume() / 1000:.1f} cm3 nonmanifold {sum(not e.is_manifold for e in b.edges)}"); b.free()
