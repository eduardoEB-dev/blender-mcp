# In memory: _TMP_TRY_v8L -> _TMP_TRY_v8C: triangulate trial ngons; collapse micro edges one at a time only when the link condition holds
# (manifold-safe); new-new -> midpoint, new-kept -> kept position; kept sealed verts never move. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
SRC = '_TMP_TRY_R1F'; OUT = '_TMP_TRY_R1C'; MICRO = float(globals().get('MICRO', 0.002))
S = bpy.data.objects['_TMP_Head_V5_EarRSealed'].data; Vs = np.zeros(len(S.vertices) * 3); S.vertices.foreach_get('co', Vs); Vs = Vs.reshape(-1, 3)
ks = KDTree(len(Vs))
for i, p in enumerate(Vs): ks.insert(Vector(p), i)
ks.balance()
bm = bmesh.new(); bm.from_mesh(bpy.data.meshes[SRC]); sl = bm.faces.layers.int['src']
r = bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if f[sl] == 1 and len(f.verts) > 3], quad_method='BEAUTY', ngon_method='EAR_CLIP')
for f in r['faces']: f[sl] = 1
kl = bm.verts.layers.int.new('kept')
for v in bm.verts: v[kl] = 1 if ks.find(v.co)[2] < 1e-7 else 0
def link_ok(e):
    a, b = e.verts
    na = set(x.other_vert(a) for x in a.link_edges); nb = set(x.other_vert(b) for x in b.link_edges)
    opp = set(v for f in e.link_faces for v in f.verts if v is not a and v is not b)
    return len(e.link_faces) == 2 and (na & nb) == opp
done = 0; skipped = 0
for it in range(5):
    ed = sorted([e for e in bm.edges if e.calc_length() < MICRO and not (e.verts[0][kl] and e.verts[1][kl]) and all(f[sl] == 1 for f in e.link_faces)], key=lambda e: e.calc_length())
    if not ed: break
    n_it = 0
    for e in ed:
        if not e.is_valid or e.calc_length() >= MICRO: continue
        if not link_ok(e): skipped += 1; continue
        a, b = e.verts
        if a[kl]: tgt = a.co.copy()
        elif b[kl]: tgt = b.co.copy()
        else: tgt = (a.co + b.co) / 2
        k = a if a[kl] else b
        a.co = tgt; b.co = tgt
        bmesh.ops.pointmerge(bm, verts=[a, b], merge_co=tgt); n_it += 1
    done += n_it
    if n_it == 0: break
print('micro collapse <%.0e: collapsed %d, skipped (link condition) %d' % (MICRO, done, skipped))
rem = [e for e in bm.edges if e.calc_length() < MICRO and not (e.verts[0][kl] and e.verts[1][kl])]
print('remaining micro edges %d %s' % (len(rem), [tuple(round(x, 3) for x in e.verts[0].co) for e in rem[:6]]))
out = bpy.data.meshes.get(OUT)
if out: bpy.data.meshes.remove(out)
out = bpy.data.meshes.new(OUT); bm.to_mesh(out)
nc = 0; seen = set()
for v in bm.verts:
    if v in seen: continue
    nc += 1; st = [v]; seen.add(v)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
print('%s v %d f %d shells %d nonmanifold %d open %d winding %d vol %.1f | loose %d' % (OUT, len(out.vertices), len(out.polygons), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True), sum(1 for v in bm.verts if not v.link_faces)))
bm.free(); out.polygons.foreach_set('use_smooth', [False] * len(out.polygons))
