# Live Blender: local sliver cleanup on _TMP_Head_V5_EarLSealed hat-seat plane near XY (415.7,-16.9),(417.8,-22.0).
# Collapse in-plane edges < LMIN whose both verts sit on z=259.62 -> plane preserved. Keeps a pre-clean mesh copy in memory. NEVER saves.
import bpy, bmesh, math
from mathutils import Vector
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; ZP = 259.62; LMIN = 0.03; R = 2.5
P0 = [Vector((415.7, -16.9, ZP)), Vector((417.8, -22.0, ZP))]
bk = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_preclean')
if bk is None: bk = D.data.copy(); bk.name = '_TMP_Head_V5_EarLSealed_preclean'
me = D.data; bm = bmesh.new(); bm.from_mesh(me)
onp = lambda v: abs(v.co.z - ZP) < 1e-5
def near(v): return any((Vector((v.co.x, v.co.y, ZP)) - p).length < R for p in P0)
def minang(f):
    vs = [v.co for v in f.verts]; out = []
    for k in range(len(vs)):
        a = vs[(k + 1) % len(vs)] - vs[k]; b = vs[k - 1] - vs[k]
        if a.length < 1e-12 or b.length < 1e-12: out.append(0); continue
        out.append(math.degrees(a.angle(b)))
    return min(out)
loc = [f for f in bm.faces if all(onp(v) for v in f.verts) and any(near(v) for v in f.verts)]
print('before: plane faces near pts %d, min angle %.3f, faces <1deg %d' % (len(loc), min(minang(f) for f in loc), sum(1 for f in loc if minang(f) < 1)))
for it in range(10):
    es = [e for e in bm.edges if e.calc_length() < LMIN and onp(e.verts[0]) and onp(e.verts[1]) and near(e.verts[0])
          and all(all(onp(v) for v in f.verts) for v in e.verts for f in v.link_faces)]   # only edges whose whole fan is in-plane
    if not es: break
    bmesh.ops.collapse(bm, edges=es[:1] if it > 5 else es, uvs=False)
bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=[e for e in bm.edges if near(e.verts[0]) and onp(e.verts[0]) and onp(e.verts[1])])
loc = [f for f in bm.faces if all(onp(v) for v in f.verts) and any(near(v) for v in f.verts)]
mixed = [f for f in bm.faces if any(near(v) for v in f.verts) and not all(onp(v) for v in f.verts)]
print('after: plane faces near pts %d, min angle %.3f, faces <1deg %d | non-plane faces touching zone %d (min angle %.2f)' % (len(loc), min(minang(f) for f in loc), sum(1 for f in loc if minang(f) < 1), len(mixed), min([minang(f) for f in mixed] or [99])))
bad = [f for f in loc if minang(f) < 1]
for f in bad[:8]: print('   remaining thin', tuple(round(x, 3) for x in f.calc_center_median()), round(minang(f), 3), [round(e.calc_length(), 4) for e in f.edges])
print('verts moved off plane:', sum(1 for v in bm.verts if near(v) and abs(v.co.z - ZP) < 0.01 and not onp(v)))
print('MESH nonmanifold %d open %d winding %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
bm.to_mesh(me); me.update(); bm.free()
print('dup verts', len(me.vertices), 'faces', len(me.polygons), '| backup mesh', bk.name, 'users', bk.users)
