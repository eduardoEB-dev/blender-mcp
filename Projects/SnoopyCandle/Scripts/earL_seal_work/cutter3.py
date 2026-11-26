# Live Blender, in memory: replacement cutter _TMP_CUT_EarL_v3 from _TMP_CUT_EarL (seated-ear copy, bisect@322.20 + seat extrude @322.369).
# 1) wall clearance: offset wall verts along normal by the ORIGINAL socket's local wall gap (median of original socket wall faces within 1 mm),
#    only where that gap > 0.05 (clipped 0.25). Seat cap verts (h>=322.36) and verts above hat seat (z>ZP) fixed.
# 2) untangle self-crossings: edge flips (beautify) on crossing region, then small local Laplacian steps on crossing verts (fixed verts kept).
# V5_PlushEarL untouched. Hidden helper. NEVER saves.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized(); ZP = 259.62; HS = 322.369
K = bpy.data.objects['_TMP_CUT_EarL']; O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; E = bpy.data.objects['V5_PlushEarL']
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
sock = np.load(SD + 's0.npz')['sock']
# original socket wall faces + their gap to the seated ear
wc = []; wg = []
for p in O.data.polygons:
    if not sock[p.index] or p.normal.dot(N0) < -0.995: continue           # walls only (seat excluded)
    c = O.matrix_world @ p.center; h = TE.find_nearest(c, 1.0)
    if h[0] is None: continue
    wc.append(c); wg.append(max(0.0, (c - h[0]).dot(h[1])))
kw = KDTree(len(wc))
for i, c in enumerate(wc): kw.insert(c, i)
kw.balance(); wg = np.array(wg)
print('original socket wall faces %d; gap p50 %.3f; faces with gap>0.1: %d' % (len(wc), np.median(wg), (wg > 0.1).sum()))
def crossings(bm, collect=False):
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.faces.ensure_lookup_table(); Tb = BVHTree.FromBMesh(bm); n = 0; vs = set()
    for i, j in Tb.overlap(Tb):
        if i >= j: continue
        fi, fj = bm.faces[i], bm.faces[j]
        if set(fi.verts) & set(fj.verts): continue
        hit = False
        for fa, fb in ((fi, fj), (fj, fi)):
            tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]
            for k in range(3):
                a, b = va[k], va[(k + 1) % 3]; dd = b - a; L = dd.length
                if L < 1e-9: continue
                q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
                if q is not None and 1e-6 < (q - a).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = True; break
            if hit: break
        if hit: n += 1; vs |= set(fi.verts) | set(fj.verts)
    return (n, vs) if collect else n
bm = bmesh.new(); bm.from_mesh(K.data); bm.transform(K.matrix_world); bm.verts.ensure_lookup_table()
bm.normal_update()
X0 = {v: v.co.copy() for v in bm.verts}
fixed = set(v for v in bm.verts if v.co.dot(N0) >= HS - 0.01 or v.co.z > ZP)
print('START crossings %d; fixed verts (seat cap + above hat seat) %d' % (crossings(bm), len(fixed)))
# 1) wall offset
off = {}
for v in bm.verts:
    if v in fixed: continue
    near = kw.find_range(v.co, 1.0)
    if not near: continue
    g = float(np.median([wg[i] for (_, i, _) in near]))
    if g > 0.05: off[v] = min(g, 0.25)
# smooth the offset field over the mesh (2 passes) so it ramps instead of stepping
for it in range(3):
    nw = {}
    for v, g in off.items():
        ns = [off.get(e.other_vert(v), 0.0) for e in v.link_edges]; nw[v] = 0.5 * g + 0.5 * sum(ns) / len(ns)
    off = nw
for v, g in off.items(): v.co = v.co + v.normal * g
G = np.array(list(off.values())); print('WALL offset applied to %d verts: p50 %.3f p95 %.3f max %.3f' % (len(G), np.median(G), np.percentile(G, 95), G.max()))
print('after offset crossings %d' % crossings(bm))
# 2) untangle
for rnd in range(12):
    n, vs = crossings(bm, True)
    if n == 0: break
    reg = set(vs) | set(w for v in vs for e in v.link_edges for w in [e.other_vert(v)])
    fs = list(set(f for v in reg for f in v.link_faces))
    es = list(set(e for f in fs for e in f.edges if not (e.verts[0] in fixed and e.verts[1] in fixed)))
    bmesh.ops.beautify_fill(bm, faces=fs, edges=es)
    n2, vs2 = crossings(bm, True)
    mv = [v for v in vs2 if v not in fixed]
    for it in range(3):
        nw = {}
        for v in mv:
            ns = [e.other_vert(v).co for e in v.link_edges]; nw[v] = v.co + 0.5 * (sum(ns, Vector()) / len(ns) - v.co)
        for v, p in nw.items(): v.co = p
    print('round %d: crossings %d -> after flips %d -> after smoothing step %d' % (rnd, n, n2, crossings(bm)))
dev = [(v.co - X0[v]).length for v in bm.verts if v in X0]
nc = 0; seen = set()
for v in bm.verts:
    if v in seen: continue
    nc += 1; st = [v]; seen.add(v)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
lv = {}
for f in bm.faces:
    if f.normal.dot(N0) > 0.995: h = round(f.calc_center_median().dot(N0), 3); lv[h] = lv.get(h, 0) + f.calc_area()
print('CUTTER v3: verts %d shells %d nonmanifold %d open %d winding %d vol %.1f | seat +N faces %s | fixed moved max %.6f | all verts moved p95 %.3f max %.3f' % (
    len(bm.verts), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous),
    bm.calc_volume(signed=True), {k: round(v, 1) for k, v in lv.items() if v > 1}, max((v.co - X0[v]).length for v in fixed), np.percentile(dev, 95), max(dev)))
me = bpy.data.meshes.get('_TMP_CUT_EarL_v3') or bpy.data.meshes.new('_TMP_CUT_EarL_v3'); bm.to_mesh(me); bm.free()
o = bpy.data.objects.get('_TMP_CUT_EarL_v3') or bpy.data.objects.new('_TMP_CUT_EarL_v3', me); o.data = me
if o.name not in K.users_collection[0].objects: K.users_collection[0].objects.link(o)
o.matrix_world = __import__('mathutils').Matrix.Identity(4); o.display_type = 'WIRE'; o.hide_set(True)
print('EAR loc', tuple(E.matrix_world.translation), 'ear verts', len(E.data.vertices))
