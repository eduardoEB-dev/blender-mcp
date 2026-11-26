# Live Blender READ-ONLY: rebuilt pre-cut preview (dup) vs precut reference + original head + virtually seated ear.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; RAD = 2.5
pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']; D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; new = D.data; O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']
R2 = pickle.load(open(SD + 'rebuild2.pkl', 'rb')); S = pickle.load(open(SD + 'strip.pkl', 'rb'))
X0 = np.array([tuple(v.co) for v in pre.vertices]); X1 = np.array([tuple(v.co) for v in new.vertices]); N0v = np.array([tuple(v.normal) for v in pre.vertices])
mv = np.linalg.norm(X1 - X0, axis=1); moved = np.nonzero(mv > 1e-7)[0]
nrm = np.abs(((X1 - X0) * N0v).sum(1)); tan = np.sqrt(np.maximum(mv ** 2 - nrm ** 2, 0))
print('MOVED verts %d; |move| p95 %.3f max %.3f; normal comp p95 %.3f max %.3f; tangential p95 %.3f max %.3f' % (len(moved), np.percentile(mv[moved], 95), mv.max(), np.percentile(nrm[moved], 95), nrm.max(), np.percentile(tan[moved], 95), tan.max()))
fx = np.array(R2['fixed']); print('PROTECTED strip-fixed verts (boundary/crest/plane/hat/hubs) %d moved: %d' % (len(fx), (mv[fx] > 1e-7).sum()))
pl = np.nonzero(np.abs(X0[:, 2] - ZP) < 1e-5)[0]; print('seat-plane verts %d moved: %d; verts with z>ZP+0.005 moved: %d (strip free only expected)' % (len(pl), (mv[pl] > 1e-7).sum(), ((X0[:, 2] > ZP + 0.005) & (mv > 1e-7)).sum()))
def T(me=None, o=None, Mx=None, polys=None):
    if o is not None:
        Mx = Mx or o.matrix_world; ps = polys if polys is not None else o.data.polygons
        return BVHTree.FromPolygons([Mx @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in ps])
    return BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0)); TE = T(o=E, Mx=M)
sock = np.load(SD + 's0.npz')['sock']; TOx = T(o=O, polys=[p for p in O.data.polygons if not sock[p.index]]); TO = T(o=O)
TN = T(me=new); TP = T(me=pre)
# residual (faceting) in strip: free verts before/after
free = R2['free']
def resid(X, idxs, kd, VN):
    out = []
    for i in idxs:
        p = X[i]; n = VN[i]; nb = [j for (_, j, _) in kd.find_range(p, RAD) if VN[j] @ n > 0.5]
        if len(nb) < 8: continue
        t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
        Q = X[nb] - p; x, y, z = Q @ t1, Q @ t2, Q @ n
        c, *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x, y, x * x, x * y, y * y], z, rcond=None); out.append(abs(c[0]))
    return np.array(out)
ctr = X0[R2['sv']].mean(0); loc = np.nonzero(np.linalg.norm(X0 - ctr, axis=1) < 20)[0]
VN1 = np.array([tuple(v.normal) for v in new.vertices])
for lab, X, VN in [('precut', X0, N0v), ('rebuilt', X1, VN1)]:
    kd = KDTree(len(loc))
    for i in loc: kd.insert(X[i], i)
    kd.balance()
    for sub, ids in [('free', free), ('pinned crest/hub', sorted(set(R2['crest']) | set(i for i in R2['fixed'] if i in set(R2['sv'])) - set(R2['crest']) & set()) or R2['crest'])]:
        r = resid(X, ids, kd, VN); print('STRIP residual %-7s %-16s p50 %.3f p95 %.3f max %.3f (sound ref 0.010-0.030)' % (lab, sub, np.median(r), np.percentile(r, 95), r.max()))
# ridge check along protected edges: dihedral of edges with one fixed and one free endpoint, and crest edges, precut vs rebuilt
fxs = set(R2['fixed']); frs = set(free.tolist()); cr = set(R2['crest'])
def dih(me, pairs):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); out = {}
    for e in bm.edges:
        a, b = e.verts[0].index, e.verts[1].index
        if len(e.link_faces) == 2 and (a, b) in pairs or (b, a) in pairs:
            out[(min(a, b), max(a, b))] = math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
    bm.free(); return out
bmp = bmesh.new(); bmp.from_mesh(pre)
edges_fx = set(); edges_cr = set()
for e in bmp.edges:
    a, b = e.verts[0].index, e.verts[1].index
    if (a in fxs) != (b in fxs) and (a in frs or b in frs): edges_fx.add((a, b))
    if a in cr and b in cr: edges_cr.add((a, b))
bmp.free()
for lab, es in [('fixed/free junction', edges_fx), ('crest/crease chain', edges_cr)]:
    d0 = dih(pre, es); d1 = dih(new, es); k = [x for x in d0 if x in d1]
    a0 = np.array([d0[x] for x in k]); a1 = np.array([d1[x] for x in k])
    print('EDGES %-20s n %4d dihedral precut p50 %.1f p95 %.1f | rebuilt p50 %.1f p95 %.1f max %.1f; edges sharper by >10 deg: %d' % (lab, len(k), np.median(a0), np.percentile(a0, 95), np.median(a1), np.percentile(a1, 95), a1.max(), (a1 - a0 > 10).sum()))
# lip sections: lines across the lip (perp. to crest) - max normal deviation precut->rebuilt within 3 mm of crest
crestP = X0[R2['crest']]; kc = KDTree(len(crestP))
for k_, p in enumerate(crestP): kc.insert(p, k_)
kc.balance()
nearc = [i for i in free if kc.find(X0[i])[2] < 3.0]
print('LIP: free verts within 3 mm of crest %d; normal deviation p50 %.3f p95 %.3f max %.3f mm' % (len(nearc), np.median(nrm[nearc]), np.percentile(nrm[nearc], 95), nrm[nearc].max()))
# bulge vs original skin, visible (outside seated ear by >0.05), by region
P = pickle.load(open(SD + 'f1_patch.pkl', 'rb')); kdp = KDTree(len(X0))
for i, p in enumerate(X0): kdp.insert(p, i)
kdp.balance(); pidx = [kdp.find(Vector(p.tolist()))[1] for p in P['NP']]
def reg(p): return 'top' if p[2] > 252 else ('lower' if p[2] < 215 else ('front' if p[1] < -25 else 'back'))
for lab, X in [('precut', X0), ('rebuilt', X1)]:
    rr = {}
    for i in pidx:
        p = Vector(X[i].tolist()); h = TE.find_nearest(p, 50)
        if h[0] is None or (p - h[0]).dot(h[1]) < 0.05: continue          # inside/contact of seated ear
        n = Vector(N0v[i].tolist()); best = None
        for s in (1, -1):
            hh = TOx.ray_cast(p - s * n * 3, s * n, 6)
            if hh[0] is not None and hh[1].dot(n) > 0.5:
                t = (p - hh[0]).dot(n)
                if best is None or abs(t) < abs(best): best = t
        if best is not None: rr.setdefault(reg(X[i]), []).append(best)
    print('BULGE %-7s visible patch vs original skin (+out):' % lab, {k: 'n%d p50 %.3f p95 %.3f max %.3f' % (len(v), np.median(v), np.percentile(v, 95), max(v)) for k, v in rr.items()})
# ear coverage (virtual seated ear): exposed / contact / buried
TS = T(o=O, polys=[p for p in O.data.polygons if sock[p.index]])
def expo(TH):
    out = {}
    for p in E.data.polygons:
        c = M @ p.center
        if (c - Vector((404, -22, 225))).length > 60: continue
        if TS.find_nearest(c, 1.0)[0] is not None: continue          # ear plug lining the old socket -> not visible exterior
        co, n, i, d = TH.find_nearest(c, 50); st = 'contact' if d <= 0.05 else ('out' if (c - co).dot(n) > 0 else 'in')
        out.setdefault(reg(c), {'out': 0, 'contact': 0, 'in': 0})[st] += p.area
    return out
eo, ep, en = expo(TO), expo(TP), expo(TN)
print('EAR COVER outside old socket lining (mm2 exposed/contact/buried): original | precut seal | rebuilt seal')
for k in eo: print('   %-6s %6.0f/%5.0f/%5.0f | %6.0f/%5.0f/%5.0f | %6.0f/%5.0f/%5.0f' % ((k,) + tuple(eo[k][s] for s in ('out', 'contact', 'in')) + tuple(ep[k][s] for s in ('out', 'contact', 'in')) + tuple(en[k][s] for s in ('out', 'contact', 'in'))))
# new crossings (local) rebuilt vs precut
def cross(me):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.faces.ensure_lookup_table(); Tb = BVHTree.FromBMesh(bm); n = 0
    for i, j in Tb.overlap(Tb):
        if i >= j: continue
        fi, fj = bm.faces[i], bm.faces[j]
        if (fi.calc_center_median() - Vector((404, -22, 235))).length > 45 or set(fi.verts) & set(fj.verts): continue
        hit = False
        for fa, fb in ((fi, fj), (fj, fi)):
            tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]
            for k in range(3):
                a, b = va[k], va[(k + 1) % 3]; dd = b - a; L = dd.length
                if L < 1e-9: continue
                p = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
                if p is not None and 1e-6 < (p - a).length < L - 1e-6 and min((p - q).length for q in tb) > 1e-5: hit = True; break
            if hit: break
        n += hit
    bm.free(); return n
print('CROSSINGS within 45 mm: precut %d, rebuilt %d' % (cross(pre), cross(new)))
