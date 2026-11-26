# Live Blender (edit bmesh): re-fill fans around high-valence verts (>12) inside the slope patch, including hubs ON the lip crease:
# split each hub's fan into sides at sharp (>20 deg) incident edges; each side (>=5 faces) -> boundary loop (hub kept as a loop vertex) ->
# CDT with graded interior points, heights from quadratic fit of loop + ring. Then bilaplacian flow on the new interior verts only.
# Hub verts, crease verts, seat plane, patch boundary unchanged. NEVER saves.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; S = pickle.load(open(SD + 'slope.pkl', 'rb')); patch = set(S['oids']); c0 = Vector(S['c0'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.from_edit_mesh(D.data); L = bm.verts.layers.int['oid']
def sharp(e): return len(e.link_faces) == 2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) > 20
def inpatch(v): return (v.co - c0).length < 11 and (v[L] in patch or v[L] in (-3, -4))
hubs = [v for v in bm.verts if inpatch(v) and len(v.link_edges) > 12]
newv = []; report = []
for h in sorted(hubs, key=lambda v: -len(v.link_edges)):
    if not h.is_valid: continue
    faces = list(h.link_faces)
    if not all(all(inpatch(x) for x in f.verts) for f in faces): report.append((tuple(round(c, 2) for c in h.co), 'fan leaves patch')); continue
    # group faces into sides separated by sharp edges incident to h
    groups = []; left = set(faces)
    while left:
        f0 = left.pop(); g = {f0}; st = [f0]
        while st:
            f = st.pop()
            for e in f.edges:
                if h not in e.verts or sharp(e): continue
                for f2 in e.link_faces:
                    if f2 in left: left.discard(f2); g.add(f2); st.append(f2)
        groups.append(g)
    for g in groups:
        if len(g) < 5: continue
        cnt = {}
        for f in g:
            for e in f.edges: cnt[e] = cnt.get(e, 0) + 1
        be = [e for e in cnt if sum(1 for f in e.link_faces if f in g) == 1]
        adj = {}
        for e in be:
            a, b = e.verts; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
        if any(len(n) != 2 for n in adj.values()): report.append((tuple(round(c, 2) for c in h.co), 'side loop not simple')); continue
        if h not in adj: report.append((tuple(round(c, 2) for c in h.co), 'full fan (no crease at hub) - skipped')); continue
        loop = [h]; prev = None
        while True:
            nx = [w for w in adj[loop[-1]] if w is not prev]
            if nx[0] is h: break
            prev = loop[-1]; loop.append(nx[0])
            if len(loop) > len(adj): break
        if len(loop) != len(adj): report.append((tuple(round(c, 2) for c in h.co), 'loop order')); continue
        P = np.array([tuple(x.co) for x in loop]); c = P.mean(0); _, _, Wt = np.linalg.svd(P - c); n = Wt[2]
        nref = sum((f.normal for f in g), Vector()).normalized()
        if n @ np.array(tuple(nref)) < 0: n = -n
        e1 = Wt[0]; e2 = np.cross(n, e1); uv = np.array([((p - c) @ e1, (p - c) @ e2) for p in P])
        ring = set(loop) | set(w for x in loop for e in x.link_edges for w in [e.other_vert(x)] if all(f not in g for f in w.link_faces) or w in loop)
        Q = np.array([tuple(x.co) for x in ring]) - c; xq, yq, zq = Q @ e1, Q @ e2, Q @ n
        cf, *_ = np.linalg.lstsq(np.c_[np.ones_like(xq), xq, yq, xq * xq, xq * yq, yq * yq], zq, rcond=None)
        a = uv; b = np.roll(uv, -1, 0); ab = b - a; l2 = np.maximum((ab ** 2).sum(1), 1e-12); rs = np.median(np.sqrt(l2))
        def segd(p):
            t = np.clip(((p - a) * ab).sum(1) / l2, 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1).min()
        def inside(p):
            x, y = p; ins = False; j = len(uv) - 1
            for i in range(len(uv)):
                if (uv[i, 1] > y) != (uv[j, 1] > y) and x < (uv[j, 0] - uv[i, 0]) * (y - uv[i, 1]) / (uv[j, 1] - uv[i, 1] + 1e-15) + uv[i, 0]: ins = not ins
                j = i
            return ins
        g0 = max(0.03, rs * 0.5); spf = lambda d: min(rs + 0.45 * d, 0.3); cand = []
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
        if len(ov) != len(uv) + len(ip): report.append((tuple(round(c, 2) for c in h.co), 'CDT added verts')); continue
        vm = {}; nn = []
        for k, p in enumerate(ov):
            src = ovo[k][0] if ovo[k] else None
            if src is not None and src < len(uv): vm[k] = loop[src]
            else:
                z = cf @ np.array([1, p.x, p.y, p.x * p.x, p.x * p.y, p.y * p.y]); nv = bm.verts.new(Vector(tuple(c + p.x * e1 + p.y * e2 + z * n))); nv[L] = -4; vm[k] = nv; nn.append(nv)
        bmesh.ops.delete(bm, geom=list(g), context='FACES_ONLY')
        for tri in of:
            try:
                nf = bm.faces.new([vm[k] for k in tri]); nf.normal_update()
                if nf.normal.dot(nref) < 0: nf.normal_flip()
            except ValueError: pass
        newv += nn; report.append((tuple(round(c, 2) for c in h.co), 'side refilled: loop %d, faces %d -> %d' % (len(loop), len(g), len(of))))
# fair new verts (bilaplacian flow after harmonic init)
newv = [v for v in newv if v.is_valid]
for it in range(200):
    for v in newv:
        nb = [e.other_vert(v).co for e in v.link_edges]; v.co = sum(nb, Vector()) / len(nb)
lap = lambda v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) - v.co
for it in range(120):
    Lv = {v: lap(v) for v in set(newv) | set(w for v in newv for e in v.link_edges for w in [e.other_vert(v)])}
    upd = {v: v.co - 0.08 * (sum((Lv[e.other_vert(v)] for e in v.link_edges), Vector()) / len(v.link_edges) - Lv[v]) for v in newv}
    for v, p in upd.items(): v.co = p
bmesh.update_edit_mesh(D.data)
for r in report: print(' ', r)
print('new interior verts %d; MESH nonmanifold %d open %d winding %d' % (len(newv), sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
