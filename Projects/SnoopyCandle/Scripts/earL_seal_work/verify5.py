# Live Blender READ-ONLY: current sealed preview vs pre-crease copy / precut / original. Alignment via 'oid' attribute.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; cur = D.data; pc = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precrease']; pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']
O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']
CH = pickle.load(open(SD + 'crease_hub.pkl', 'rb')); prot = set(CH['prot']); crest = set(CH['crest'])
oid = np.zeros(len(cur.vertices), int); cur.attributes['oid'].data.foreach_get('value', oid)
Xc = np.array([tuple(v.co) for v in cur.vertices]); Xp = np.array([tuple(v.co) for v in pc.vertices])
k = oid >= 0; dmv = np.zeros(len(Xc)); dmv[k] = np.linalg.norm(Xc[k] - Xp[oid[k]], axis=1)
isprot = np.array([o in prot for o in oid]); iscr = np.array([o in crest for o in oid])
print('PROTECTED verts (hat contact + seat plane in strip) %d: max movement %.6f mm' % (isprot.sum(), dmv[isprot].max()))
pl = k & (np.abs(Xp[np.where(k, oid, 0)][:, 2] - ZP) < 1e-5); print('ALL seat-plane verts %d max movement %.6f' % (pl.sum(), dmv[pl].max()))
print('CREST verts %d: max movement vs current preview (pre-crease) %.4f mm, p95 %.4f' % (iscr.sum(), dmv[iscr].max(), np.percentile(dmv[iscr], 95)))
bm = bmesh.new(); bm.from_mesh(cur); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.faces.ensure_lookup_table()
OIDL = bm.verts.layers.int['oid']
def minang(f):
    vs = [v.co for v in f.verts]; out = []
    for kk in range(3):
        a = vs[(kk + 1) % 3] - vs[kk]; b = vs[kk - 1] - vs[kk]; out.append(0 if a.length < 1e-12 or b.length < 1e-12 else math.degrees(a.angle(b)))
    return min(out)
hubF = [f for f in bm.faces if any(v[OIDL] == -1 for v in f.verts)]
hubR = [f for f in bm.faces if f not in hubF and any(any(w[OIDL] == -1 for e in v.link_edges for w in [e.other_vert(v)]) for v in f.verts)]
ang = np.array([minang(f) for f in hubF]); ar = np.array([f.calc_area() for f in hubF])
print('FAN fills: tris %d, min angle p5 %.1f min %.2f; area min %.5f; tris <5 deg %d' % (len(hubF), np.percentile(ang, 5), ang.min(), ar.min(), (ang < 5).sum()))
dh = [math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) for f in hubF for e in f.edges if len(e.link_faces) == 2]
print('FAN fills: dihedral p50 %.1f p95 %.1f max %.1f (includes rim crease edges)' % (np.median(dh), np.percentile(dh, 95), max(dh)))
inner = [math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) for f in hubF for e in f.edges if len(e.link_faces) == 2 and all(g in hubF for g in e.link_faces) and not all(v[OIDL] in crest for v in e.verts)]
print('FAN fills interior edges dihedral p50 %.1f p95 %.1f max %.1f' % (np.median(inner), np.percentile(inner, 95), max(inner)))
# crease ends: chain end verts (lip crease ends near mouth (409,-26,257) and under brim (424,-40,265))
for p in [Vector((409.2, -26.3, 256.9)), Vector((424.4, -40.1, 264.9)), Vector((429.9, -41.2, 264.9))]:
    fs = [f for f in bm.faces if (f.calc_center_median() - p).length < 1.2]
    a = [minang(f) for f in fs]; d2 = [math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) for f in fs for e in f.edges if len(e.link_faces) == 2]
    print('CREASE END %s: faces %d min angle %.2f, slivers<2deg %d, dihedral p95 %.1f max %.1f' % (tuple(p), len(fs), min(a), sum(1 for x in a if x < 2), np.percentile(d2, 95), max(d2)))
loc = [f for f in bm.faces if (f.calc_center_median() - Vector((419, -36, 260))).length < 14]
zero = [f for f in loc if f.calc_area() < 1e-6]; sl = [f for f in loc if minang(f) < 1]
print('STRIP area faces %d: zero-area %d, min angle <1 deg %d' % (len(loc), len(zero), len(sl)), [tuple(round(x, 2) for x in f.calc_center_median()) for f in sl[:5]])
def cross(bmx, c0, r):
    bmx.faces.ensure_lookup_table(); Tb = BVHTree.FromBMesh(bmx); n = 0
    for i, j in Tb.overlap(Tb):
        if i >= j: continue
        fi, fj = bmx.faces[i], bmx.faces[j]
        if (fi.calc_center_median() - c0).length > r or set(fi.verts) & set(fj.verts): continue
        hit = False
        for fa, fb in ((fi, fj), (fj, fi)):
            tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]
            for kk in range(3):
                a, b = va[kk], va[(kk + 1) % 3]; dd = b - a; L = dd.length
                if L < 1e-9: continue
                q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
                if q is not None and 1e-6 < (q - a).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = True; break
            if hit: break
        n += hit
    return n
b2 = bmesh.new(); b2.from_mesh(pc); bmesh.ops.triangulate(b2, faces=[f for f in b2.faces if len(f.verts) > 3])
c0 = Vector((404, -22, 235))
print('CROSSINGS within 45 mm of socket: pre-crease %d, current %d' % (cross(b2, c0, 45), cross(bm, c0, 45))); b2.free(); bm.free()
# ear exposure vs original (outside old socket lining)
sock = np.load(SD + 's0.npz')['sock']
def T(o=None, me=None, Mx=None, polys=None):
    if o is not None:
        Mx = Mx or o.matrix_world; ps = polys if polys is not None else o.data.polygons
        return BVHTree.FromPolygons([Mx @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in ps])
    return BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TS = T(o=O, polys=[p for p in O.data.polygons if sock[p.index]]); TO = T(o=O); TC = T(me=cur)
def reg(p): return 'top' if p[2] > 252 else ('lower' if p[2] < 215 else ('front' if p[1] < -25 else 'back'))
def expo(TH):
    out = {}
    for p in E.data.polygons:
        c = M @ p.center
        if (c - Vector((404, -22, 225))).length > 60 or TS.find_nearest(c, 1.0)[0] is not None: continue
        co, n, i, d = TH.find_nearest(c, 50); st = 'contact' if d <= 0.05 else ('out' if (c - co).dot(n) > 0 else 'in')
        out.setdefault(reg(c), {'out': 0, 'contact': 0, 'in': 0})[st] += p.area
    return out
eo, ec = expo(TO), expo(TC)
print('EAR exposure outside old socket lining, mm2 exposed/buried: ' + '; '.join('%s original %.0f/%.0f current %.0f/%.0f' % (k, eo[k]['out'], eo[k]['in'], ec[k]['out'], ec[k]['in']) for k in eo))
