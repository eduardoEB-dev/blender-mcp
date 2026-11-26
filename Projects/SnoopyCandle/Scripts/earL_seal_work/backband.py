# Live Blender: map _TMP_EarL_BackProposal (built on first recut, verts = recut vert + 0.03 n) -> precut verts -> current dup (via 'oid'),
# rebuild band by normal-direction Taubin smoothing of band interior verts (band boundary, seat plane fixed). Keeps pre-step copy. NEVER saves.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; NIT = int(globals().get('NIT', 40)); LAM, MU = 0.5, -0.53
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']; BP = bpy.data.objects['_TMP_EarL_BackProposal'].data
bk = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_preback')
if bk is None: bk = D.data.copy(); bk.name = '_TMP_Head_V5_EarLSealed_preback'
from mathutils.bvhtree import BVHTree
TBP = BVHTree.FromPolygons([v.co for v in BP.vertices], [tuple(p.vertices) for p in BP.polygons])
kp = KDTree(len(pre.vertices))
for v in pre.vertices: kp.insert(v.co, v.index)
kp.balance()
m = {}; miss = 0
for v in BP.vertices:
    co, i, d = kp.find(v.co)
    if 0.02 < d < 0.04: m[v.index] = i
    else: miss += 1
bf = [[m[i] for i in p.vertices] for p in BP.polygons if all(i in m for i in p.vertices)]
print('BackProposal verts %d mapped %d (unmatched %d); faces mapped %d / %d' % (len(BP.vertices), len(m), miss, len(bf), len(BP.polygons)))
oid = np.zeros(len(D.data.vertices), int); D.data.attributes['oid'].data.foreach_get('value', oid)
cur = {o: i for i, o in enumerate(oid) if o >= 0}
bm = bmesh.new(); bm.from_mesh(bk); bm.verts.ensure_lookup_table()
bandF = set(f for f in bm.faces if (f.calc_center_median() - Vector((395, 2, 248))).length < 20 and all((lambda h: h[0] is not None)(TBP.find_nearest(x.co, 0.08)) for x in f.verts))
for f in []:
    vs = [bm.verts[cur[o]] for o in f if o in cur]
    if len(vs) != len(f): continue
    fs = set(vs[0].link_faces)
    for x in vs[1:]: fs &= set(x.link_faces)
    bandF |= fs
bv = set(x for f in bandF for x in f.verts)
bnd = set()
for f in bandF:
    for e in f.edges:
        if sum(1 for g in e.link_faces if g in bandF) == 1: bnd |= set(e.verts)
fixed = bnd | set(x for x in bv if abs(x.co.z - ZP) < 1e-5)
inn = [x for x in bv if x not in fixed]
X0 = {x: x.co.copy() for x in bv}
def resid(ids):
    out = []
    for x in ids:
        ring = set(x2 for e in x.link_edges for x2 in [e.other_vert(x)]); ring |= set(y for r in list(ring) for e in r.link_edges for y in [e.other_vert(r)]); ring.discard(x)
        if len(ring) < 8: continue
        n = x.normal; t1 = n.orthogonal().normalized(); t2 = n.cross(t1)
        Q = np.array([tuple(r.co - x.co) for r in ring]); a = Q @ np.array(tuple(t1)); b = Q @ np.array(tuple(t2)); z = Q @ np.array(tuple(n))
        c, *_ = np.linalg.lstsq(np.c_[np.ones_like(a), a, b, a * a, a * b, b * b], z, rcond=None); out.append(abs(c[0]))
    return np.array(out)
r0 = resid(inn)
print('band faces %d verts %d interior %d fixed %d; world bb %s %s' % (len(bandF), len(bv), len(inn), len(fixed), tuple(round(min(x.co[k] for x in bv), 2) for k in range(3)), tuple(round(max(x.co[k] for x in bv), 2) for k in range(3))))
for it in range(NIT):
    for w in (LAM, MU):
        for x in inn: x.normal_update()
        nw = {}
        for x in inn:
            nb = [e.other_vert(x).co for e in x.link_edges]; d = sum(nb, Vector()) / len(nb) - x.co
            nw[x] = x.co + w * d.dot(x.normal) * x.normal
        for x, p in nw.items(): x.co = p
r1 = resid(inn); print('band interior residual (2-ring quad fit) before p50 %.3f p95 %.3f max %.3f -> after p50 %.3f p95 %.3f max %.3f' % (np.median(r0), np.percentile(r0, 95), r0.max(), np.median(r1), np.percentile(r1, 95), r1.max()))
mv = np.array([(x.co - X0[x]).length for x in inn]); print('band interior moved p50 %.3f p95 %.3f max %.3f mm' % (np.median(mv), np.percentile(mv, 95), mv.max()))
print('MESH nonmanifold %d open %d winding %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
pickle.dump(dict(oids=[x[bm.verts.layers.int['oid']] for x in bv], inner=[x[bm.verts.layers.int['oid']] for x in inn]), open(SD + 'backband.pkl', 'wb'))
me = bpy.data.meshes.new('_TMP_b'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
old = D.data; D.data = me; me.name = '_TMP_Head_V5_EarLSealed'
if old.users == 0 and old is not bk and old.name != '_TMP_Head_V5_EarLSealed_precrease': bpy.data.meshes.remove(old)
print('applied; pre-step copy', bk.name)
