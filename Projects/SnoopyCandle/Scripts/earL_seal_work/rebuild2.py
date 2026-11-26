# Live Blender: rebuild preview on _TMP_Head_V5_EarLSealed from PRECUT reference (topology unchanged, vertex positions only):
#  A) near-mouth bulge: displacement toward ORIGINAL exterior skin (ray along vertex normal, socket faces excluded), smoothed (screened
#     Laplacian, data weight BETA) on old seal-patch verts; patch boundary + seat plane verts fixed (0).
#  B) approved under-brim strip: bilaplacian fairing in 3D; fixed = strip boundary ring, crease chains (> ANG deg, len > 5 mm),
#     seat-plane verts, hat-contact face verts.
# Current recut mesh kept in memory as _TMP_Head_V5_EarLSealed_recut1. Display proposals hidden. NEVER saves.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; BETA = float(globals().get('BETA', 0.05)); ITER = int(globals().get('ITER', 600)); RAYMAX = 3.0; ANG = 20.0
pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']; D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']
def T(o, Mx=None, polys=None):
    Mx = Mx or o.matrix_world; ps = polys if polys is not None else o.data.polygons
    return BVHTree.FromPolygons([Mx @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in ps])
TH = T(bpy.data.objects['V5_HatRest']); TG = T(bpy.data.objects['_TMP_Hat_GreenCurve'])
sock = np.load(SD + 's0.npz')['sock']
TOx = T(O, polys=[p for p in O.data.polygons if not sock[p.index]])          # original exterior skin (socket removed)
bm = bmesh.new(); bm.from_mesh(pre); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
nV = len(bm.verts); X = np.array([tuple(v.co) for v in bm.verts]); VN = np.array([tuple(v.normal) for v in bm.verts])
nbr = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
P = pickle.load(open(SD + 'f1_patch.pkl', 'rb'))
kd = KDTree(nV)
for i, p in enumerate(X): kd.insert(p, i)
kd.balance()
patch = set(kd.find(Vector(p.tolist()))[1] for p in P['NP'])
Va = np.vstack([np.load(SD + 's0.npz')['V'], P['EBV'], P['NP']]); pbound = set(kd.find(Vector(Va[i].tolist()))[1] for i in P['L'])
onplane = set(i for i in range(nV) if abs(X[i, 2] - ZP) < 1e-5)
hatv = set()
for f in bm.faces:
    c = f.calc_center_median()
    if (c - Vector((415, -30, 255))).length < 30 and (TH.find_nearest(c, 0.05)[0] is not None or TG.find_nearest(c, 0.05)[0] is not None):
        hatv |= set(v.index for v in f.verts)
print('patch verts %d, patch boundary %d, plane verts(local) %d, hat-contact verts %d' % (len(patch), len(pbound), len(onplane & patch), len(hatv)))
# ---- B) strip fairing
S = pickle.load(open(SD + 'strip.pkl', 'rb')); Zs = set(S['Z'])
sv = set(v.index for i in Zs for v in bm.faces[i].verts)
sbound = set()
for e in bm.edges:
    lf = [f.index in Zs for f in e.link_faces]
    if sum(lf) == 1: sbound |= {e.verts[0].index, e.verts[1].index}
sharp = [e for e in bm.edges if len(e.link_faces) == 2 and (e.link_faces[0].index in Zs or e.link_faces[1].index in Zs) and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal)) > ANG]
adj = {}
for e in sharp:
    for v in e.verts: adj.setdefault(v.index, []).append(e)
seen = set(); crest = set()
for e0 in sharp:
    if e0 in seen: continue
    comp = []; st = [e0]; seen.add(e0)
    while st:
        e = st.pop(); comp.append(e)
        for v in e.verts:
            for f in adj[v.index]:
                if f not in seen: seen.add(f); st.append(f)
    if sum(e.calc_length() for e in comp) > 5: crest |= set(v.index for e in comp for v in e.verts)
hubs = set(i for i in sv if len(nbr[i]) > int(globals().get('HUBDEG', 15)))
fixed = sbound | crest | onplane | hatv | hubs
print('B: high-valence hubs fixed:', [(i, len(nbr[i]), tuple(np.round(X[i], 2))) for i in sorted(hubs)][:8])
free = np.array(sorted(i for i in sv if i not in fixed))
print('B: strip verts %d, fixed: boundary %d crest/crease %d plane %d hat %d -> free %d' % (len(sv), len(sv & sbound), len(sv & crest), len(sv & onplane), len(sv & hatv), len(free)))
# ---- A) bulge correction field
d = np.zeros((nV, 3)); valid = np.zeros(nV, bool); devs = []
for i in patch:
    if i in onplane or i in pbound: continue
    p = Vector(X[i].tolist()); n = Vector(VN[i].tolist()); best = None
    for s in (1, -1):
        h = TOx.ray_cast(p - s * n * RAYMAX, s * n, 2 * RAYMAX)
        if h[0] is not None and h[1].dot(n) > 0.5:
            t = (h[0] - p).dot(n)
            if best is None or abs(t) < abs(best[1]): best = (h[0], t)
    if best: d[i] = np.array(best[0]) - X[i]; valid[i] = True; devs.append(-best[1])
devs = np.array(devs); print('A: patch verts with original-skin reference %d; dev (+ = patch above original) p50 %.3f p95 %.3f max %.3f' % (valid.sum(), np.median(devs), np.percentile(devs, 95), devs.max()))
mov = np.array(sorted(i for i in patch if i not in onplane and i not in pbound and i not in crest and i not in hatv and i not in hubs))
idx = -np.ones(nV, int); idx[mov] = np.arange(len(mov))
deg = max(len(nbr[i]) for i in mov); NB = np.full((len(mov), deg), -1)
for k, i in enumerate(mov): NB[k, :len(nbr[i])] = nbr[i]
msk = NB >= 0; NBi = np.where(msk, idx[np.where(msk, NB, 0)], -1)    # -1 -> fixed neighbour (delta 0)
cnt = msk.sum(1)[:, None]; dv = d[mov]; vv = valid[mov][:, None].astype(float)
delta = dv * vv
for it in range(ITER):
    nsum = np.where((NBi >= 0)[..., None], delta[np.where(NBi >= 0, NBi, 0)], 0).sum(1)
    delta = (1 - BETA * vv) * nsum / cnt + BETA * vv * dv
X2 = X.copy(); X2[mov] += delta
mag = np.linalg.norm(delta, axis=1); print('A: correction |delta| p50 %.3f p95 %.3f max %.3f; moved >0.02: %d verts' % (np.median(mag), np.percentile(mag, 95), mag.max(), (mag > 0.02).sum()))
# harmonic membrane (Jacobi): free vert = mean of neighbours; convex-hull bounded -> stable on fan topology
dgB = max(len(nbr[i]) for i in free); NBf = np.full((len(free), dgB), -1)
for k, i in enumerate(free): NBf[k, :len(nbr[i])] = nbr[i]
mf = NBf >= 0; cf = mf.sum(1)[:, None]; Y = X2.copy()
for it in range(int(globals().get('HITER', 3000))):
    Y[free] = np.where(mf[..., None], Y[np.where(mf, NBf, 0)], 0).sum(1) / cf
sol = Y[free]
mvB = np.linalg.norm(sol - X2[free], axis=1); X2[free] = sol
print('B: fairing moved free verts p50 %.3f p95 %.3f max %.3f mm' % (np.median(mvB), np.percentile(mvB, 95), mvB.max()))
for k in np.argsort(-mvB)[:4]: print('     top move %.3f at %s deg %d' % (mvB[k], np.round(X[free[k]], 2), len(nbr[free[k]])))
assert mvB.max() < float(globals().get('MAXMV', 2.0)), 'fairing unstable'
# ---- write
for i, v in enumerate(bm.verts): v.co = Vector(X2[i].tolist())
me = bpy.data.meshes.new('_TMP_Head_V5_EarLSealed_new'); bm.to_mesh(me); bm.free()
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
old = D.data; r1 = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_recut1')
if r1 is None: old.name = '_TMP_Head_V5_EarLSealed_recut1'; D.data = me
else: D.data = me; bpy.data.meshes.remove(old); old = r1          # recut1 already saved: discard previous rebuild
me.name = '_TMP_Head_V5_EarLSealed'
for n in ['_TMP_EarL_StripProposal', '_TMP_EarL_StripProtected', '_TMP_EarL_BackProposal']:
    o = bpy.data.objects.get(n)
    if o: o.hide_set(True)
pickle.dump(dict(mov=mov, delta=delta, free=free, crest=sorted(crest), sv=sorted(sv), fixed=sorted(fixed)), open(SD + 'rebuild2.pkl', 'wb'))
print('dup now = rebuilt pre-cut preview (%d verts); recut kept in memory as %s' % (len(me.vertices), old.name))
