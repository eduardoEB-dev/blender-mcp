import bpy, bmesh, math, numpy as np, pickle
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
new = pickle.load(open(SD + 'verify_new.pkl', 'rb'))['new']
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; bm = bmesh.new(); bm.from_mesh(D.data); bm.faces.ensure_lookup_table(); bm.normal_update()
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons]); cy = np.mean([(M @ v.co).y for v in E.data.vertices])
def sdE(p):
    co, n, i, d = BE.find_nearest(p, 40.0); return (p - co).dot(n)
onp = lambda v: abs(v.co.z - 259.62) < 1e-4
c0 = Vector((518.0, 19.5, 257.8))
print('RED fold visible-ish faces (new, centre >0.15 from ear, within 2.5 mm):')
for f in bm.faces:
    c = f.calc_center_median()
    if (c - c0).length > 2.5 or not any(new[v.index] for v in f.verts) or sdE(c) < 0.15: continue
    nb = [(round(math.degrees(f.normal.angle(g.normal, 0)), 1), 'plane' if all(onp(v) for v in g.verts) else ('new' if any(new[v.index] for v in g.verts) else 'kept')) for e in f.edges for g in e.link_faces if g is not f]
    print('  %s n %s z-normal %.2f touches plane %s | neighbours %s' % (tuple(round(x, 2) for x in c), tuple(round(x, 2) for x in f.normal), f.normal.z, any(onp(v) for v in f.verts), nb))
# original seat-edge crease nearby (kept faces with a plane vertex, side faces, x 510-530 back y>10)
Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed']; b2 = bmesh.new(); b2.from_mesh(Sx.data); b2.normal_update(); cr = []
for e in b2.edges:
    if len(e.link_faces) != 2: continue
    a, b = e.link_faces; c = (e.verts[0].co + e.verts[1].co) / 2
    if not (505 < c.x < 535 and 5 < c.y < 35 and 255 < c.z < 259.63): continue
    pa = all(abs(v.co.z - 259.62) < 1e-4 for v in a.verts); pb = all(abs(v.co.z - 259.62) < 1e-4 for v in b.verts)
    if pa != pb and abs(c.z - 259.62) < 1e-4: cr.append(math.degrees(a.normal.angle(b.normal, 0)))
cr = np.array(cr); print('ORIGINAL seat-plane edge crease near back-top (side skin vs plane): n %d p5 %.1f p50 %.1f p95 %.1f' % (len(cr), np.percentile(cr, 5), np.median(cr), np.percentile(cr, 95)) if len(cr) else 'no seat edge edges found')
b2.free()
# exposure: ear faces NOT adjacent to old socket lining; buried = inside head envelope (nearest-normal, r 40)
O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; MO = O.matrix_world
BO = BVHTree.FromPolygons([MO @ v.co for v in O.data.vertices], [tuple(p.vertices) for p in O.data.polygons])
S0 = np.load(SD + 's0.npz'); sock = S0['sock']
BK = BVHTree.FromPolygons([v.co for v in Sx.data.vertices], [tuple(p.vertices) for i, p in enumerate(Sx.data.polygons) if sock[i]])
BD = BVHTree.FromBMesh(bm)
def reg(c): return 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < cy else 'back'))
ex = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]); nb = []
for p in E.data.polygons:
    c = M @ p.center
    if BK.find_nearest(c, 1.0)[0] is not None: continue
    s = []
    for B in (BO, BD):
        co, n, i, d = B.find_nearest(c, 40.0); s.append((c - co).dot(n))
    g = ex[reg(c)]; g[0] += p.area * (s[0] > 0.05); g[1] += p.area * (s[1] > 0.05); g[2] += p.area * (s[0] > 0.05 and s[1] <= 0.05)
    g[3] += p.area * (s[0] <= 0.05 and s[1] > 0.05)
    if s[0] > 0.05 and s[1] <= 0.05: nb.append((p.area, tuple(round(x, 1) for x in c), round(s[0], 2), round(s[1], 3)))
print('EAR exposure outside old socket lining (exposed = >0.05 outside head; post-cut unchanged since cut is inside ear+clearance):')
for k in ('front', 'lower', 'back', 'top'): print('   %-5s original %.0f | sealed %.0f | newly hidden %.1f | newly exposed %.1f mm2' % (k, *ex[k]))
nbb = [x for x in nb if reg(Vector(x[1])) == 'back']
if nbb:
    P = np.array([x[1] for x in nbb]); print('  newly hidden back ear faces %d bbox %s..%s; their original gap p50 %.2f max %.2f' % (len(nbb), P.min(0), P.max(0), np.median([x[2] for x in nbb]), max(x[2] for x in nbb)))
bm.free()
