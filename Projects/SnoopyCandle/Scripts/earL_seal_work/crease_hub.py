# Live Blender on _TMP_Head_V5_EarLSealed (rebuilt pre-cut preview): (1) fair free path-interior crease-chain verts along the chain
# (1D Laplacian), displacement clamped to CMAX from current; protected = hat-contact verts, seat-plane verts, chain branch/end verts.
# (2) retriangulate fan hubs (valence > HUBDEG, fan not touching protected verts) with constrained Delaunay inside the rim + interior points,
# heights from quadratic fit to rim + ring. (3) re-relax free strip skin (harmonic) around new crease. Keeps pre-step copy in memory. NEVER saves.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; CMAX = 0.05; HUBDEG = int(globals().get('HUBDEG', 20)); SP = 0.3
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']
bk = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_precrease')
if bk is None: bk = D.data.copy(); bk.name = '_TMP_Head_V5_EarLSealed_precrease'
R2 = pickle.load(open(SD + 'rebuild2.pkl', 'rb')); crest = set(R2['crest']); sv = set(R2['sv']); free0 = set(R2['free'].tolist())
def T(n):
    o = bpy.data.objects[n]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TH = T('V5_HatRest'); TG = T('_TMP_Hat_GreenCurve')
bm = bmesh.new(); bm.from_mesh(bk); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
OID = bm.verts.layers.int.new('oid')
for v in bm.verts: v[OID] = v.index
X0 = {v.index: v.co.copy() for v in bm.verts if v.index in sv}
hatv = set()
for v in bm.verts:
    if v.index in sv or any(v.index in sv for e in v.link_edges for v2 in [e.other_vert(v)]):
        for f in v.link_faces:
            c = f.calc_center_median()
            if TH.find_nearest(c, 0.05)[0] is not None or TG.find_nearest(c, 0.05)[0] is not None: hatv |= set(x.index for x in f.verts)
plane = set(v.index for v in bm.verts if v.index in sv and abs(v.co.z - ZP) < 1e-5)
prot = hatv | plane
# chain graph
cadj = {i: [] for i in crest}
for e in bm.edges:
    a, b = e.verts[0].index, e.verts[1].index
    if a in crest and b in crest and len(e.link_faces) == 2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) > 20:
        cadj[a].append(b); cadj[b].append(a)
pathv = [i for i in crest if len(cadj[i]) == 2 and i not in prot]
zig_prot = [i for i in crest if i in prot]
print('crest verts %d: path-interior free %d, branch/end %d, on protected verts %d' % (len(crest), len(pathv), sum(1 for i in crest if len(cadj[i]) != 2), len(zig_prot)))
# zigzag amplitude before: distance of vert to midpoint of chain neighbours
def zig(ids): return np.array([(bm.verts[i].co - (bm.verts[cadj[i][0]].co + bm.verts[cadj[i][1]].co) / 2).length for i in ids if len(cadj[i]) == 2])
z0 = zig([i for i in crest if len(cadj[i]) == 2]); zp = zig([i for i in zig_prot if len(cadj[i]) == 2])
print('chain zigzag (vert to neighbour-midpoint) before: p50 %.3f p95 %.3f max %.3f | on protected verts p95 %.3f max %.3f (n %d)' % (np.median(z0), np.percentile(z0, 95), z0.max(), np.percentile(zp, 95) if len(zp) else 0, zp.max() if len(zp) else 0, len(zp)))
for it in range(60):
    new = {}
    for i in pathv:
        v = bm.verts[i]; m = (bm.verts[cadj[i][0]].co + bm.verts[cadj[i][1]].co) / 2
        p = v.co + 0.5 * (m - v.co); dv = p - X0[i]
        cap = min(CMAX, 0.3 * min(e.calc_length() for e in v.link_edges))
        if dv.length > cap: p = X0[i] + dv * (cap / max(dv.length, 1e-12))
        new[i] = p
    for i, p in new.items(): bm.verts[i].co = p
z1 = zig([i for i in crest if len(cadj[i]) == 2]); cm = max((bm.verts[i].co - X0[i]).length for i in crest)
zl = [(round((bm.verts[i].co - (bm.verts[cadj[i][0]].co + bm.verts[cadj[i][1]].co) / 2).length, 3), tuple(round(x, 2) for x in bm.verts[i].co)) for i in zig_prot if len(cadj[i]) == 2]
print('zigzag left on PROTECTED verts (amp, world):', sorted(zl, reverse=True)[:8])
z1b = zig([i for i in pathv]); print('free path verts zigzag after p95 %.3f max %.3f' % (np.percentile(z1b, 95), z1b.max()))
print('chain zigzag after: p50 %.3f p95 %.3f max %.3f; max crest movement %.4f mm' % (np.median(z1), np.percentile(z1, 95), z1.max(), cm))
# hubs
hubs = sorted([v.index for v in bm.verts if v.index in sv and len(v.link_edges) > HUBDEG], key=lambda i: -len(bm.verts[i].link_edges))
done = []; skipped = []
byoid = {x[OID]: x for x in bm.verts}
for h in hubs:
    v = byoid.get(h)
    if v is None or not v.is_valid: continue
    fan = list(v.link_faces); rimv = set(x for f in fan for x in f.verts if x is not v)
    if any(x.index in prot for x in rimv) or h in prot: skipped.append((h, 'touches protected')); continue
    # ordered rim loop
    be = {}
    for f in fan:
        for e in f.edges:
            if v not in e.verts: be.setdefault(e.verts[0], []).append(e.verts[1]); be.setdefault(e.verts[1], []).append(e.verts[0])
    if any(len(n) != 2 for n in be.values()): skipped.append((h, 'rim not a simple loop')); continue
    loop = [next(iter(be))]; prev = None
    while True:
        nx = [w for w in be[loop[-1]] if w is not prev]
        if nx[0] is loop[0] and len(loop) > 2: break
        prev = loop[-1]; loop.append(nx[0])
        if len(loop) > len(be) + 1: break
    if len(loop) != len(be): skipped.append((h, 'loop order')); continue
    P = np.array([tuple(x.co) for x in loop]); c = P.mean(0); U_, S_, Wt = np.linalg.svd(P - c); n = Wt[2]
    if n @ np.array(tuple(v.normal)) < 0: n = -n
    e1 = Wt[0]; e2 = np.cross(n, e1)
    uv = [((p - c) @ e1, (p - c) @ e2) for p in P]
    # quadratic height fit on rim + one outer ring
    ring = set(rimv) | set(w for x in rimv for e in x.link_edges for w in [e.other_vert(x)] if w is not v)
    Q = np.array([tuple(x.co) for x in ring]) - c; xq, yq, zq = Q @ e1, Q @ e2, Q @ n
    cf, *_ = np.linalg.lstsq(np.c_[np.ones_like(xq), xq, yq, xq * xq, xq * yq, yq * yq], zq, rcond=None)
    # interior points
    xs = np.arange(min(a for a, b in uv), max(a for a, b in uv), SP); ys = np.arange(min(b for a, b in uv), max(b for a, b in uv), SP * 0.866)
    poly = np.array(uv)
    def inside(pt):
        x, y = pt; ins = False; j = len(poly) - 1
        for i in range(len(poly)):
            if (poly[i, 1] > y) != (poly[j, 1] > y) and x < (poly[j, 0] - poly[i, 0]) * (y - poly[i, 1]) / (poly[j, 1] - poly[i, 1] + 1e-15) + poly[i, 0]: ins = not ins
            j = i
        return ins
    def segd(pt):
        a = poly; b = np.roll(poly, -1, 0); ab = b - a; t = np.clip(((pt - a) * ab).sum(1) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1)
        return np.linalg.norm(pt - (a + t[:, None] * ab), axis=1).min()
    rs = np.median(np.linalg.norm(poly - np.roll(poly, -1, 0), axis=1)); g0 = max(0.04, rs * 0.5)
    xs = np.arange(min(a for a, b in uv), max(a for a, b in uv), g0); ys = np.arange(min(b for a, b in uv), max(b for a, b in uv), g0 * 0.866)
    cand = [(x + (k % 2) * g0 / 2, y) for k, y in enumerate(ys) for x in xs]
    cand = [(p, segd(np.array(p))) for p in cand if inside(p)]
    spf = lambda d: min(rs + 0.45 * d, SP)
    cand = [(p, d) for p, d in cand if d > 0.7 * spf(d)]; cand.sort(key=lambda t: t[1]); ip = []
    for p, d in cand:
        s_ = spf(d) * 0.95
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= s_ * s_ for q in ip): ip.append(p)
    out = delaunay_2d_cdt([Vector(p) for p in uv] + [Vector(p) for p in ip], [(i, (i + 1) % len(uv)) for i in range(len(uv))], [list(range(len(uv)))], 1, 1e-6)
    ov, oe, of, ovo = out[0], out[1], out[2], out[3]
    if len(ov) != len(uv) + len(ip): skipped.append((h, 'CDT added verts')); continue
    newv = {}
    for k, p in enumerate(ov):
        src = ovo[k][0] if ovo[k] else None
        if src is not None and src < len(uv): newv[k] = loop[src]
        else:
            x, y = p.x, p.y; z = cf @ np.array([1, x, y, x * x, x * y, y * y])
            nvv = bm.verts.new(Vector(tuple(c + x * e1 + y * e2 + z * n))); nvv[OID] = -1; newv[k] = nvv
    oldn = Vector(tuple(n)); hubco = v.co.copy()
    bmesh.ops.delete(bm, geom=[v], context='VERTS')
    nf = 0
    for tri in of:
        vs = [newv[k] for k in tri]
        try:
            f = bm.faces.new(vs); f.normal_update()
            if f.normal.dot(oldn) < 0: f.normal_flip()
            nf += 1
        except ValueError: pass
    done.append((h, len(loop), len(ip), nf, tuple(round(x, 2) for x in hubco)))
print('hubs > %d valence: %d; retriangulated %s; skipped %s' % (HUBDEG, len(hubs), done, skipped))
# re-relax free strip skin (harmonic) with new crease positions; new hub-fill verts have oid 0 default -> mark via set
newset = set(id(x) for h in done for x in [])
freeV = [x for x in bm.verts if (x[OID] in free0 and x[OID] not in crest and x[OID] not in prot)]
freeV += [x for x in bm.verts if x[OID] == -1]
for it in range(1500):
    for x in freeV:
        nb = [e.other_vert(x).co for e in x.link_edges]
        x.co = sum(nb, Vector()) / len(nb)
print('MESH nonmanifold %d open %d winding %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
pm = max((x.co - bk.vertices[x[OID]].co).length for x in bm.verts if x[OID] in prot); cmv = max((x.co - bk.vertices[x[OID]].co).length for x in bm.verts if x[OID] in crest)
print('protected verts max movement %.6f (n %d); crest max movement %.4f' % (pm, len(prot), cmv))
me = bpy.data.meshes.new('_TMP_Head_V5_EarLSealed_c'); bm.to_mesh(me); bm.free()
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
old = D.data; D.data = me
if old is not bk and old.users == 0: bpy.data.meshes.remove(old)
me.name = '_TMP_Head_V5_EarLSealed'
pickle.dump(dict(done=done, skipped=skipped, prot=sorted(prot), crest=sorted(crest), pathv=pathv), open(SD + 'crease_hub.pkl', 'wb'))
print('applied; pre-step copy in memory:', bk.name)
