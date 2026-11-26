# READ-ONLY: intended right-ear fit from the cutter (result head = sealed - cutter) vs original socket, plus candidate R1G where needed.
import bpy, numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
NN = Vector((0.97491, 0.00208, 0.22257)).normalized()
def B(me, M=None): return BVHTree.FromPolygons([(M @ v.co) if M else v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0)); M3 = M.to_3x3()
BE = B(E.data, M); cy = np.mean([(M @ v.co).y for v in E.data.vertices])
O = bpy.data.objects['_TMP_Head_V5_EarLSealed']; BO = B(O.data)           # original right socket
Sd = bpy.data.objects['_TMP_Head_V5_EarRSealed']; BSd = B(Sd.data)
K = bpy.data.objects['_TMP_CUT_EarR_v1']; BK = B(K.data)
C = bpy.data.meshes['_TMP_TRY_R1G']; BC = B(C)
sock = np.load(SD + 's0.npz')['sock']
def reg(c): return 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < cy else 'back'))
# seat
lv = defaultdict(float)
for p in C.polygons:
    if p.normal.dot(NN) > 0.999 and 500 < p.center.x < 545 and -35 < p.center.y < 30 and 180 < p.center.z < 262: lv[round(p.center.dot(NN), 3)] += p.area
print('SEAT candidate floor levels (h:area) %s | original floor h 552.383-552.393 | ear levels 552.39 / 552.54' % sorted([(k, round(v, 1)) for k, v in lv.items() if v > 5]))
# walls: original socket face centres -> gap original vs candidate
rows = []
for i, p in enumerate(O.data.polygons):
    if not sock[i] or p.normal.dot(NN) > 0.995: continue
    c = p.center; h = BE.find_nearest(c, 1.0)
    if h[0] is None: continue
    q = BC.find_nearest(c, 1.0)
    if q[0] is None: continue
    he = BE.find_nearest(q[0], 1.0)
    if he[0] is None: continue
    rows.append((c.x, c.y, c.z, (c - h[0]).dot(h[1]), (q[0] - he[0]).dot(he[1])))
R = np.array(rows); rg = np.array([reg(Vector(r[:3])) for r in R])
for lab, k in (('UPPER walls (orig gap>0.10)', R[:, 3] > 0.10), ('LOWER walls (orig<0.05)', R[:, 3] < 0.05)):
    print('%-28s n %4d: orig p50 %.3f | candidate p5 %.3f p50 %.3f p95 %.3f' % (lab, k.sum(), np.median(R[k, 3]), np.percentile(R[k, 4], 5), np.median(R[k, 4]), np.percentile(R[k, 4], 95)))
for g in ('front', 'lower', 'back', 'top'):
    k = rg == g
    if k.any(): print('   wall %-5s n %4d orig p50 %.3f min %.3f | candidate p50 %.3f min %.3f' % (g, k.sum(), np.median(R[k, 3]), R[k, 3].min(), np.median(R[k, 4]), R[k, 4].min()))
# rim gap (candidate): edges between faces on cutter and faces not on cutter
import bmesh
bm = bmesh.new(); bm.from_mesh(C); bm.normal_update(); g = defaultdict(list)
oc = {f.index: BK.find_nearest(f.calc_center_median(), 2e-4)[0] is not None for f in bm.faces if 500 < f.calc_center_median().x < 545 and -48 < f.calc_center_median().y < 42}
for e in bm.edges:
    if len(e.link_faces) != 2: continue
    a, b = e.link_faces
    if a.index in oc and b.index in oc and oc[a.index] != oc[b.index]:
        c = (e.verts[0].co + e.verts[1].co) / 2; h = BE.find_nearest(c, 3.0)
        if h[0] is not None: g[reg(c)].append((c - h[0]).dot(h[1]))
print('RIM gap to ear (candidate, lining/skin edges): ' + ' | '.join('%s n %d p50 %.3f p95 %.3f' % (k, len(g[k]), np.median(g[k]), np.percentile(g[k], 95)) for k in ('front', 'lower', 'back', 'top') if g[k]))
bm.free()
# exposure, SAME method for original and candidate: ear face exposed if > 0.05 outside the head (nearest-normal, r 40); ear faces
# touching the original socket lining excluded for both
BL = BVHTree.FromPolygons([v.co for v in O.data.vertices], [tuple(p.vertices) for i, p in enumerate(O.data.polygons) if sock[i]])
ex = defaultdict(lambda: [0.0, 0.0])
for p in E.data.polygons:
    c = M @ p.center
    if BL.find_nearest(c, 1.0)[0] is not None: continue
    for j, Bh in enumerate((BO, BC)):
        co, n, i, d = Bh.find_nearest(c, 40.0)
        if (c - co).dot(n) > 0.05: ex[reg(c)][j] += p.area
print('EAR EXPOSED (outside old lining, same method) original -> candidate: ' + ' | '.join('%s %.0f -> %.0f' % (k, *ex[k]) for k in ('front', 'lower', 'back', 'top')))
# interference from the cutter (robust): ear surface samples outside the cutter while inside sealed head material (by >0.02)
bins = defaultdict(float); bo = defaultdict(float)
for p in E.data.polygons:
    vs = [M @ E.data.vertices[i].co for i in p.vertices]; n = max(2, int((p.area ** 0.5) / 0.3))
    for a in range(n + 1):
        for b in range(n + 1 - a):
            q = vs[0] + (vs[1] - vs[0]) * (a / n) + (vs[2] - vs[0]) * (b / n)
            s = BSd.find_nearest(q, 5.0)
            if s[0] is None or (q - s[0]).dot(s[1]) > -0.02: continue
            k = BK.find_nearest(q, 1.0); dk = max((q - k[0]).dot(k[1]), 0.0) if k[0] is not None else 0.0
            o = BO.find_nearest(q, 0.3); do = max(-(q - o[0]).dot(o[1]), 0.0) if o[0] is not None else 0.0
            bins[reg(q)] = max(bins[reg(q)], dk); bo[reg(q)] = max(bo[reg(q)], do)
print('SEATING overlap max by region (cutter-based) vs original socket: ' + ' | '.join('%s %.3f (orig %.3f)' % (k, bins[k], bo[k]) for k in ('front', 'lower', 'back', 'top')))
