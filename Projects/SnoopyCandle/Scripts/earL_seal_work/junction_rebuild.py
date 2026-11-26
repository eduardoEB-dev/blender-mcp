# Live Blender on _TMP_Head_V5_EarLSealed: rebuild under-brim junction near PC.
# 1) planar big faces (step wall n-gon etc.) within RB of PC -> CDT retriangulation with interior grid (shape unchanged).
# 2) front-skin quadratic fit (samples: skin faces near PC, not wall/top/seat planes) extrapolated over the knife edge; step-wall verts within RJ
#    pulled along wall normal toward that surface with smooth falloff (adds material on the hat side). Top flat (z>=ZT), seat plane, lip crease
#    chain (except its knife-tip verts) fixed. 3) harmonic relax of free skin verts within RJ (excluding planes and moved wall verts).
# Pre-step mesh kept in memory (_prejunction2). Diagnostic overlays hidden. NEVER saves.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
PC = Vector((424.65, -39.8, 264.75)); RB = 6.0; RJ = float(globals().get('RJ', 2.2)); ZT = 264.97; ZP = 259.62; G = 0.25
NW = Vector((-0.82, 0.57, 0.0)).normalized()
crest = set(pickle.load(open(SD + 'crease_hub.pkl', 'rb'))['crest'])
for n in ['_TMP_EarL_JunctionKnife', '_TMP_EarL_CrestPinned', '_TMP_EarL_StripProposal', '_TMP_EarL_StripProtected', '_TMP_EarL_BackProposal', '_TMP_CUT_v5_Crossings']:
    o = bpy.data.objects.get(n)
    if o: o.hide_set(True)
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']
bk = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_prejunction2')
if bk is None: bk = D.data.copy(); bk.name = '_TMP_Head_V5_EarLSealed_prejunction2'
bm = bmesh.new(); bm.from_mesh(bk); L = bm.verts.layers.int['oid']
# 1) retriangulate big planar faces near PC
def planar(f):
    n = f.normal; c = f.calc_center_median(); return max(abs((v.co - c).dot(n)) for v in f.verts) < 1e-4
big = [f for f in bm.faces if (f.calc_center_median() - PC).length < RB and (len(f.verts) > 4 or f.calc_area() > 1.0) and planar(f)]
nb_ = 0
for f in big:
    n = f.normal.copy(); u = n.orthogonal().normalized(); w = n.cross(u); loop = list(f.verts); c = f.calc_center_median()
    uv = [Vector(((v.co - c).dot(u), (v.co - c).dot(w))) for v in loop]
    xs = [p.x for p in uv]; ys = [p.y for p in uv]; P2 = np.array([tuple(p) for p in uv])
    def inside(p):
        x, y = p; ins = False; j = len(P2) - 1
        for i in range(len(P2)):
            if (P2[i, 1] > y) != (P2[j, 1] > y) and x < (P2[j, 0] - P2[i, 0]) * (y - P2[i, 1]) / (P2[j, 1] - P2[i, 1] + 1e-15) + P2[i, 0]: ins = not ins
            j = i
        return ins
    a = P2; b = np.roll(P2, -1, 0); ab = b - a; l2 = np.maximum((ab ** 2).sum(1), 1e-12)
    def segd(p):
        t = np.clip(((p - a) * ab).sum(1) / l2, 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1).min()
    pts = []
    for i, y in enumerate(np.arange(min(ys), max(ys), G * 0.866)):
        for x in np.arange(min(xs) + (i % 2) * G / 2, max(xs), G):
            if inside((x, y)) and segd(np.array((x, y))) > 0.6 * G: pts.append(Vector((x, y)))
    out = delaunay_2d_cdt(uv + pts, [(i, (i + 1) % len(uv)) for i in range(len(uv))], [list(range(len(uv)))], 1, 1e-7)
    ov, of, ovo = out[0], out[2], out[3]
    vm = {}
    for k, p in enumerate(ov):
        src = ovo[k][0] if ovo[k] else None
        if src is not None and src < len(uv): vm[k] = loop[src]
        else: nv = bm.verts.new(c + u * p.x + w * p.y); nv[L] = -2; vm[k] = nv
    bmesh.ops.delete(bm, geom=[f], context='FACES_ONLY')
    for tri in of:
        try:
            nf = bm.faces.new([vm[k] for k in tri]); nf.normal_update()
            if nf.normal.dot(n) < 0: nf.normal_flip()
        except ValueError: pass
    nb_ += 1; print('retriangulated planar face: %d verts, normal %s -> %d tris' % (len(loop), tuple(round(x, 2) for x in n), len(of)))
bm.normal_update()
# 2) front-skin fit
def onplane(v): return v.co.z >= ZT or abs(v.co.z - ZP) < 1e-4
wall = set(v for f in bm.faces if abs(f.normal.dot(NW)) > 0.999 and (f.calc_center_median() - PC).length < RB for v in f.verts)
skin = [v for v in bm.verts if 0.4 < (v.co - PC).length < 3.5 and v not in wall and not onplane(v) and v.normal.dot(NW) < -0.2]
nf_ = Vector((0, 0, 0))
for v in skin: nf_ += v.normal
nf_.normalize(); e1 = nf_.orthogonal().normalized(); e2 = nf_.cross(e1)
Q = np.array([tuple(v.co - PC) for v in skin]); x, y, z = Q @ np.array(e1), Q @ np.array(e2), Q @ np.array(nf_)
A = np.c_[np.ones_like(x), x, y, x * x, x * y, y * y]; cf, *_ = np.linalg.lstsq(A, z, rcond=None); res = np.abs(A @ cf - z)
print('front-skin samples %d, normal %s, fit residual p95 %.3f max %.3f' % (len(skin), tuple(round(c, 2) for c in nf_), np.percentile(res, 95), res.max()))
def S(p):  # signed height of p above fitted skin (along nf)
    q = p - PC; xx, yy, zz = q.dot(e1), q.dot(e2), q.dot(nf_); return zz - cf @ np.array([1, xx, yy, xx * xx, xx * yy, yy * yy])
X0 = {v: v.co.copy() for v in bm.verts if (v.co - PC).length < RJ + 1}
mvw = []
for v in list(wall):
    r = (v.co - PC).length
    if r >= RJ or v.co.z >= ZT or abs(v.co.z - ZP) < 1e-4: continue
    # move along NW (into hat side) until on extended skin: solve S(p + t NW) = 0 by secant
    t0, t1 = 0.0, 0.3; f0, f1 = S(v.co), S(v.co + NW * t1)
    if f0 >= 0: continue                         # wall point already on/outside extended skin -> no extension needed
    for it in range(30):
        if abs(f1 - f0) < 1e-12: break
        t2 = t1 - f1 * (t1 - t0) / (f1 - f0); t0, f0 = t1, f1; t1 = t2; f1 = S(v.co + NW * t1)
        if abs(f1) < 1e-6: break
    if not (0 < t1 < 2.0): continue
    s = max(0.0, 1 - r / RJ); s = s * s * (3 - 2 * s)
    v.co = v.co + NW * (t1 * s); mvw.append(t1 * s)
print('wall verts pulled toward extended skin: %d, extension p50 %.3f max %.3f mm' % (len(mvw), np.median(mvw) if mvw else 0, max(mvw) if mvw else 0))
# 3) harmonic relax of free skin verts near the corner (not planes, not crease chain except tip verts on the wall, not moved wall)
free = [v for v in bm.verts if (v.co - PC).length < RJ and not onplane(v) and v not in wall and v[L] not in crest]
ring = set(v for v in bm.verts if RJ <= (v.co - PC).length < RJ + 0.6)
for it in range(300):
    for v in free:
        nb = [e.other_vert(v).co for e in v.link_edges]; v.co = sum(nb, Vector()) / len(nb)
mv = [(v.co - X0[v]).length for v in X0 if v.is_valid]
print('corner region verts moved p95 %.3f max %.3f' % (np.percentile(mv, 95), max(mv)))
pickle.dump(dict(PC=tuple(PC), RJ=RJ), open(SD + 'junction2.pkl', 'wb'))
print('MESH nonmanifold %d open %d winding %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
me = bpy.data.meshes.new('_TMP_j2'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
old = D.data; D.data = me; me.name = '_TMP_Head_V5_EarLSealed'
if old is not bk and old.users == 0: bpy.data.meshes.remove(old)
