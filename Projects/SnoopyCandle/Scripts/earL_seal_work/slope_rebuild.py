# Live Blender (edit-mode bmesh) on _TMP_Head_V5_EarLSealed: rebuild approved slope patch below the lip.
# 1) retriangulate fan hubs (valence > 12) and n-gons inside the patch (CDT + graded interior points, rim fixed, quadratic heights)
# 2) lip crease chain verts inside the patch: along-chain smoothing, cap min(0.05, 0.3*shortest edge); chain ends/branches fixed
# 3) free skin: harmonic init + explicit bilaplacian flow; fixed = patch boundary ring, seat-plane verts, crease verts (after step 2)
# Backup of the pre-step mesh saved as mesh '_TMP_Head_V5_EarLSealed_preslope'. NEVER saves the file.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; CMAX = 0.05
S = pickle.load(open(SD + 'slope.pkl', 'rb')); crest = set(pickle.load(open(SD + 'crease_hub.pkl', 'rb'))['crest'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.from_edit_mesh(D.data); L = bm.verts.layers.int['oid']
if bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_preslope') is None:
    cp = bm.copy(); bk = bpy.data.meshes.new('_TMP_Head_V5_EarLSealed_preslope'); cp.to_mesh(bk); cp.free()
by = {}
for v in bm.verts: by.setdefault(v[L], v)
F = set()
for fo in S['faces']:
    vs = [by.get(o) for o in fo]
    if None in vs: continue
    c = set(vs[0].link_faces)
    for x in vs[1:]: c &= set(x.link_faces)
    F |= c
print('patch faces mapped %d / %d' % (len(F), len(S['faces'])))
def bverts(F): return set(v for f in F for e in f.edges if sum(1 for g in e.link_faces if g in F) == 1 for v in e.verts)
onp = lambda v: abs(v.co.z - ZP) < 1e-4
def sharp(e): return len(e.link_faces) == 2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) > 20
B0 = bverts(F)
X0 = {v: v.co.copy() for f in F for v in f.verts}
# 1) hubs / n-gons
def minang(f):
    p = [v.co for v in f.verts]; return min(math.degrees((p[(k + 1) % len(p)] - p[k]).angle(p[k - 1] - p[k], 0)) for k in range(len(p)))
hubs = [v for v in set(v for f in F for v in f.verts) if len(v.link_edges) > 12 and v not in B0 and not onp(v) and v[L] not in crest]
done = 0
for h in sorted(hubs, key=lambda v: -len(v.link_edges)):
    if not h.is_valid: continue
    fan = list(h.link_faces)
    if any(f not in F for f in fan): continue
    be = {}
    for f in fan:
        for e in f.edges:
            if h not in e.verts: be.setdefault(e.verts[0], []).append(e.verts[1]); be.setdefault(e.verts[1], []).append(e.verts[0])
    if any(len(n) != 2 for n in be.values()): continue
    loop = [next(iter(be))]; prev = None
    while True:
        nx = [w for w in be[loop[-1]] if w is not prev]
        if nx[0] is loop[0]: break
        prev = loop[-1]; loop.append(nx[0])
        if len(loop) > len(be): break
    if len(loop) != len(be): continue
    P = np.array([tuple(x.co) for x in loop]); c = P.mean(0); _, _, Wt = np.linalg.svd(P - c); n = Wt[2]
    if n @ np.array(tuple(h.normal)) < 0: n = -n
    e1 = Wt[0]; e2 = np.cross(n, e1); uv = np.array([((p - c) @ e1, (p - c) @ e2) for p in P])
    ringv = set(loop) | set(w for x in loop for e in x.link_edges for w in [e.other_vert(x)] if w is not h)
    Q = np.array([tuple(x.co) for x in ringv]) - c; xq, yq, zq = Q @ e1, Q @ e2, Q @ n
    cf, *_ = np.linalg.lstsq(np.c_[np.ones_like(xq), xq, yq, xq * xq, xq * yq, yq * yq], zq, rcond=None)
    rs = np.median(np.linalg.norm(uv - np.roll(uv, -1, 0), axis=1)); a = uv; b = np.roll(uv, -1, 0); ab = b - a; l2 = np.maximum((ab ** 2).sum(1), 1e-12)
    def segd(p):
        t = np.clip(((p - a) * ab).sum(1) / l2, 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1).min()
    def inside(p):
        x, y = p; ins = False; j = len(uv) - 1
        for i in range(len(uv)):
            if (uv[i, 1] > y) != (uv[j, 1] > y) and x < (uv[j, 0] - uv[i, 0]) * (y - uv[i, 1]) / (uv[j, 1] - uv[i, 1] + 1e-15) + uv[i, 0]: ins = not ins
            j = i
        return ins
    g0 = max(0.03, rs * 0.5); spf = lambda d: min(rs + 0.45 * d, 0.3)
    cand = []
    for i, y in enumerate(np.arange(uv[:, 1].min(), uv[:, 1].max(), g0 * 0.866)):
        for x in np.arange(uv[:, 0].min() + (i % 2) * g0 / 2, uv[:, 0].max(), g0):
            if inside((x, y)):
                d = segd(np.array((x, y)))
                if d > 0.7 * spf(d): cand.append(((x, y), d))
    cand.sort(key=lambda t: t[1]); ip = []
    for p, d in cand:
        s_ = spf(d) * 0.95
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= s_ * s_ for q in ip): ip.append(p)
    out = delaunay_2d_cdt([Vector(p) for p in uv] + [Vector(p) for p in ip], [(i, (i + 1) % len(uv)) for i in range(len(uv))], [list(range(len(uv)))], 1, 1e-7)
    ov, of, ovo = out[0], out[2], out[3]
    if len(ov) != len(uv) + len(ip): continue
    vm = {}
    for k, p in enumerate(ov):
        src = ovo[k][0] if ovo[k] else None
        if src is not None and src < len(uv): vm[k] = loop[src]
        else:
            z = cf @ np.array([1, p.x, p.y, p.x * p.x, p.x * p.y, p.y * p.y]); nv = bm.verts.new(Vector(tuple(c + p.x * e1 + p.y * e2 + z * n))); nv[L] = -3; vm[k] = nv
    nref = Vector(tuple(n)); F -= set(fan); bmesh.ops.delete(bm, geom=[h], context='VERTS')
    for tri in of:
        try:
            nf = bm.faces.new([vm[k] for k in tri]); nf.normal_update()
            if nf.normal.dot(nref) < 0: nf.normal_flip()
            F.add(nf)
        except ValueError: pass
    done += 1
ng = [f for f in F if len(f.verts) > 3]
if ng:
    r = bmesh.ops.triangulate(bm, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY'); F -= set(ng); F |= set(r['faces'])
print('hubs retriangulated %d (of %d candidates); n-gons triangulated %d' % (done, len(hubs), len(ng)))
bm.verts.ensure_lookup_table()
B = bverts(F); PV = set(v for f in F for v in f.verts)
# 2) crease chain smoothing inside patch
cv = [v for v in PV if v[L] in crest and v not in B and not onp(v)]
cadj = {v: [e.other_vert(v) for e in v.link_edges if e.other_vert(v)[L] in crest and sharp(e)] for v in cv}
path = [v for v in cv if len(cadj[v]) == 2]
for it in range(60):
    nw = {}
    for v in path:
        m = (cadj[v][0].co + cadj[v][1].co) / 2; p = v.co + 0.5 * (m - v.co); ref = X0.get(v, v.co); d = p - ref
        cap = min(CMAX, 0.3 * min(e.calc_length() for e in v.link_edges))
        if d.length > cap: p = ref + d * (cap / max(d.length, 1e-12))
        nw[v] = p
    for v, p in nw.items(): v.co = p
cm = max([(v.co - X0[v]).length for v in path if v in X0] or [0])
# 3) free skin fairing
fixed = B | set(v for v in PV if onp(v)) | set(cv)
free = [v for v in PV if v not in fixed]
for it in range(300):
    for v in free:
        nb = [e.other_vert(v).co for e in v.link_edges]; v.co = sum(nb, Vector()) / len(nb)
lap = lambda v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) - v.co
for it in range(int(globals().get('BIT', 150))):
    Lv = {v: lap(v) for v in set(free) | set(w for v in free for e in v.link_edges for w in [e.other_vert(v)])}
    upd = {}
    for v in free:
        LL = sum((Lv[e.other_vert(v)] for e in v.link_edges), Vector()) / len(v.link_edges) - Lv[v]
        upd[v] = v.co - 0.08 * LL
    for v, p in upd.items(): v.co = p
bmesh.update_edit_mesh(D.data)
mv = [(v.co - X0[v]).length for v in X0 if v.is_valid] or [0]
print('patch faces now %d; free verts %d; crease path verts %d (max move %.4f); orig patch verts moved p95 %.3f max %.3f' % (len(F), len(free), len(path), cm, np.percentile(mv, 95), max(mv)))
print('fixed check: boundary/seat moved max %.6f' % max([(v.co - X0[v]).length for v in X0 if v.is_valid and (v in B0 or onp(v))] or [0]))
pickle.dump(dict(oids=sorted(set(v[L] for v in PV)), new=-3), open(SD + 'slope_done.pkl', 'wb'))
