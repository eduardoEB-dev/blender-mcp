# READ-ONLY check of slope rebuild (edit mesh) vs _preslope copy: fixed verts, crease moves, slivers, facets (residual), stitch ridge,
# crossings (local), hat overlap at seated pose (GreenCurve translation 0; V5_HatRest as is).
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; S = pickle.load(open(SD + 'slope.pkl', 'rb')); c0 = Vector(S['c0']); crest = set(pickle.load(open(SD + 'crease_hub.pkl', 'rb'))['crest'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.from_edit_mesh(D.data) if D.mode == 'EDIT' else None
if bm is None: bm = bmesh.new(); bm.from_mesh(D.data)
L = bm.verts.layers.int['oid']; pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_preslope']
po = np.zeros(len(pre.vertices), int); pre.attributes['oid'].data.foreach_get('value', po)
prepos = {}
for i, o in enumerate(po):
    if o >= 0: prepos.setdefault(o, pre.vertices[i].co.copy())
patch = set(S['oids'])
reg = [v for v in bm.verts if (v.co - c0).length < 11]
moved = [(v, (v.co - prepos[v[L]]).length) for v in reg if v[L] in prepos]
mvp = [m for v, m in moved if m > 1e-7]
fx_seat = max([m for v, m in moved if abs(prepos[v[L]].z - ZP) < 1e-4] or [0])
outside = max([m for v, m in moved if v[L] not in patch] or [0])
crm = max([m for v, m in moved if v[L] in crest] or [0])
print('moved verts %d (p95 %.3f max %.3f) | seat-plane verts max move %.6f | verts outside patch max move %.6f | crease verts max move %.4f | new verts %d' % (len(mvp), np.percentile(mvp, 95) if mvp else 0, max(mvp) if mvp else 0, fx_seat, outside, crm, sum(1 for v in reg if v[L] == -3)))
PV = set(v for v in reg if v[L] in patch or v[L] == -3); PF = set(f for f in bm.faces if all(v in PV for v in f.verts))
def minang(f):
    p = [v.co for v in f.verts]; return min(math.degrees((p[(k + 1) % len(p)] - p[k]).angle(p[k - 1] - p[k], 0)) for k in range(len(p)))
ma = np.array([minang(f) for f in PF]); ar = np.array([f.calc_area() for f in PF])
print('PATCH faces %d: min angle p5 %.1f min %.2f, <5 deg %d, <1 deg %d; zero-area %d; n-gons %d; max valence %d' % (len(PF), np.percentile(ma, 5), ma.min(), (ma < 5).sum(), (ma < 1).sum(), (ar < 1e-8).sum(), sum(1 for f in PF if len(f.verts) > 3), max(len(v.link_edges) for v in PV)))
def dh(e): return math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
inner = [dh(e) for f in PF for e in f.edges if len(e.link_faces) == 2 and all(g in PF for g in e.link_faces) and not (e.verts[0][L] in crest and e.verts[1][L] in crest)]
stitch = [dh(e) for f in PF for e in f.edges if len(e.link_faces) == 2 and sum(1 for g in e.link_faces if g in PF) == 1 and not (all(abs(v.co.z - ZP) < 1e-4 for v in e.verts))]
ringF = set(g for v in PV for g in v.link_faces if g not in PF); ringF2 = set(h for g in ringF for v in g.verts for h in v.link_faces if h not in PF)
ref = [dh(e) for f in ringF2 for e in f.edges if len(e.link_faces) == 2 and not any(g in PF for g in e.link_faces) and not (e.verts[0][L] in crest and e.verts[1][L] in crest) and not all(abs(v.co.z - ZP) < 1e-4 for v in e.verts)]
print('DIHEDRAL patch interior (non-crease) p50 %.2f p95 %.2f max %.1f | stitch edges p50 %.2f p95 %.2f max %.1f | surrounding skin p50 %.2f p95 %.2f' % (np.median(inner), np.percentile(inner, 95), max(inner), np.median(stitch), np.percentile(stitch, 95), max(stitch), np.median(ref), np.percentile(ref, 95)))
# residual (facets/dents): patch verts vs surrounding
V = [v for v in bm.verts if (v.co - c0).length < 13]; X = np.array([tuple(v.co) for v in V]); VN = np.array([tuple(v.normal) for v in V]); ix = {v: i for i, v in enumerate(V)}
kd = KDTree(len(V))
for i, p in enumerate(X): kd.insert(p, i)
kd.balance()
def resid(vs):
    out = []
    for v in vs:
        i = ix[v]; n = VN[i]; nb = [j for (_, j, _) in kd.find_range(X[i], 2.0) if VN[j] @ n > 0.5]
        if len(nb) < 8: continue
        t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
        Q = X[nb] - X[i]; x, y, z = Q @ t1, Q @ t2, Q @ n
        c, *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x, y, x * x, x * y, y * y], z, rcond=None); out.append(abs(c[0]))
    return np.array(out)
rp = resid([v for v in PV if v[L] not in crest and abs(v.co.z - ZP) > 1e-4]); rs = resid([v for v in V if v not in PV and (v.co - c0).length < 10 and v[L] not in crest and abs(v.co.z - ZP) > 1e-4][::3])
print('RESIDUAL (dents/facets) patch non-crease verts p50 %.3f p95 %.3f max %.3f | surrounding skin p50 %.3f p95 %.3f' % (np.median(rp), np.percentile(rp, 95), rp.max(), np.median(rs), np.percentile(rs, 95)))
# segments along the lip curve: low-left / middle (hubs) / steep right by x
for lab, lo, hi in [('low left', 411, 414.5), ('middle', 414.5, 418.5), ('steep right', 418.5, 422)]:
    k = [rp_ for v, rp_ in zip([v for v in PV if v[L] not in crest and abs(v.co.z - ZP) > 1e-4], rp) if lo <= v.co.x < hi] if len(rp) == len([v for v in PV if v[L] not in crest and abs(v.co.z - ZP) > 1e-4]) else []
    ds = [dh(e) for f in PF for e in f.edges if len(e.link_faces) == 2 and lo <= f.calc_center_median().x < hi and not (e.verts[0][L] in crest and e.verts[1][L] in crest)]
    print('   %-11s x %.1f-%.1f: residual p95 %s | dihedral p95 %.2f max %.1f' % (lab, lo, hi, ('%.3f' % np.percentile(k, 95)) if k else '-', np.percentile(ds, 95) if ds else 0, max(ds) if ds else 0))
# crossings local
loc = [f for f in bm.faces if (f.calc_center_median() - c0).length < 12]
tris = []
for f in loc:
    vs = [v.co for v in f.verts]
    for k in range(1, len(vs) - 1): tris.append((vs[0], vs[k], vs[k + 1], f))
Tb = BVHTree.FromPolygons([p for t in tris for p in t[:3]], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))]); nx = []
for i, j in Tb.overlap(Tb):
    if i >= j: continue
    fi, fj = tris[i][3], tris[j][3]
    if fi is fj or set(fi.verts) & set(fj.verts): continue
    tb = tris[j][:3]; va = tris[i][:3]
    for k in range(3):
        a, b = va[k], va[(k + 1) % 3]; dd = b - a; Ln = dd.length
        if Ln < 1e-9: continue
        q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / Ln, a, True)
        if q is not None and 1e-6 < (q - a).length < Ln - 1e-6 and min((q - t).length for t in tb) > 1e-5: nx.append(tuple(round(c, 2) for c in q)); break
print('CROSSINGS within 12 mm: %d %s' % (len(nx), nx[:4]))
print('MESH nonmanifold %d open %d winding %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
for hn in ['_TMP_Hat_GreenCurve', 'V5_HatRest']:
    h = bpy.data.objects[hn]; Ms = Matrix.Identity(4) if hn == '_TMP_Hat_GreenCurve' else h.matrix_world
    T = BVHTree.FromPolygons([Ms @ v.co for v in h.data.vertices], [tuple(p.vertices) for p in h.data.polygons])
    def pen(pts):
        out = []
        for p in pts:
            q = T.find_nearest(p, 2.5)
            if q[0] is not None and (p - q[0]).dot(q[1]) < -1e-4: out.append(q[3])
        return out
    a = pen([prepos[v[L]] for v in reg if v[L] in prepos and (v.co - c0).length < 9]); b = pen([v.co for v in reg if (v.co - c0).length < 9])
    print('HAT %-20s (seated) head verts inside within 9 mm: before %d (max %.3f) | after %d (max %.3f)' % (hn, len(a), max(a or [0]), len(b), max(b or [0])))
