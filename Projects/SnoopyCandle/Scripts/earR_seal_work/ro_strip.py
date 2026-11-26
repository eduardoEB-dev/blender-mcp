# READ-ONLY: the kept floor-plane strip above the hat seat (faces with normal ~ seat axis, kept from original head) vs the cutter seat cap.
import bpy, bmesh, numpy as np
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
OUT = r'C:/Users/eduar/AppData/Local/Temp/claude/fdef9b944d65156b/195a5ec1-86e8-48aa-ae3b-fa86abba1486/scratchpad/r/'
NN = Vector((0.97491, 0.00208, 0.22257)).normalized()
S = bpy.data.objects['_TMP_Head_V5_EarRSealed'].data; O = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data
ko = KDTree(len(O.vertices))
for v in O.vertices: ko.insert(v.co, v.index)
ko.balance()
bm = bmesh.new(); bm.from_mesh(S); bm.faces.ensure_lookup_table(); bm.normal_update()
onO = np.array([ko.find(v.co)[2] < 1e-5 for v in bm.verts])
strip = [f for f in bm.faces if f.normal.dot(NN) > 0.999 and 495 < f.calc_center_median().x < 545 and -45 < f.calc_center_median().y < 40 and f.calc_center_median().z > 250]
print('floor-plane faces z>250 in sealed head: %d (kept %d) area %.1f mm2' % (len(strip), sum(all(onO[v.index] for v in f.verts) for f in strip), sum(f.calc_area() for f in strip)))
for f in sorted(strip, key=lambda f: -f.calc_area())[:8]:
    hs = [v.co.dot(NN) for v in f.verts]
    print('  face %d kept %s area %.2f h %.4f..%.4f z %.2f..%.2f y %.2f..%.2f' % (f.index, all(onO[v.index] for v in f.verts), f.calc_area(), min(hs), max(hs), min(v.co.z for v in f.verts), max(v.co.z for v in f.verts), min(v.co.y for v in f.verts), max(v.co.y for v in f.verts)))
K = bpy.data.objects['_TMP_CUT_EarR_v1'].data; BK = BVHTree.FromPolygons([v.co for v in K.vertices], [tuple(p.vertices) for p in K.polygons])
cap = [p for p in K.polygons if p.normal.dot(NN) < -0.999]
hc = [K.vertices[p.vertices[0]].co.dot(NN) for p in cap]
print('cutter seat-cap faces %d, h %.4f..%.4f, cap z range %.2f..%.2f' % (len(cap), min(hc), max(hc), min(K.vertices[i].co.z for p in cap for i in p.vertices), max(K.vertices[i].co.z for p in cap for i in p.vertices)))
# sample strip faces: is the point inside the cutter footprint (ray along -NN from h+0.5 hits cutter cap within 0.6)?
inn = 0; tot = 0; zs = []
for f in strip:
    vs = [v.co for v in f.verts]
    if len(vs) != 3: continue
    n = max(2, int(f.calc_area() ** 0.5 / 0.25))
    for a in range(n + 1):
        for b in range(n + 1 - a):
            q = vs[0] + (vs[1] - vs[0]) * (a / n) + (vs[2] - vs[0]) * (b / n); tot += 1
            h = BK.ray_cast(q + NN * 0.5, -NN, 0.6)
            if h[0] is not None and h[1].dot(NN) < -0.999: inn += 1; zs.append((q.z, q.y, (q - h[0]).dot(NN)))
zs = np.array(zs)
print('strip samples %d, under the cutter cap %d (%.0f%%) | z of covered part %.2f..%.2f, y %.2f..%.2f | strip-to-cap gap along axis p50 %.4f min %.4f max %.4f' % (
    tot, inn, 100 * inn / max(tot, 1), zs[:, 0].min(), zs[:, 0].max(), zs[:, 1].min(), zs[:, 1].max(), np.median(zs[:, 2]), zs[:, 2].min(), zs[:, 2].max()))
s0 = np.load(SD + 's0.npz'); cls = s0['cls']
# map strip faces -> original face index via centroid match, report class (1 visible 2 covered 3 inside 4 hat)
BO = BVHTree.FromPolygons([v.co for v in O.vertices], [tuple(p.vertices) for p in O.polygons])
print('strip faces orig class: ' + str(Counter(int(cls[BO.find_nearest(f.calc_center_median(), 1e-3)[2]]) for f in strip if BO.find_nearest(f.calc_center_median(), 1e-3)[2] is not None)))
# export hat (seated: zero translation) + ear for plots
g = bpy.data.objects['_TMP_Hat_GreenCurve']; Mg = g.matrix_world.copy(); Mg.translation = Vector((0, 0, 0)); me = g.data; me.calc_loop_triangles()
V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); Mg = np.array(Mg); V = V @ Mg[:3, :3].T + Mg[:3, 3]
T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); c = V[T].mean(1)
m = (c[:, 0] > 490) & (c[:, 0] < 560) & (c[:, 1] > -50) & (c[:, 1] < 45) & (c[:, 2] < 285)
np.savez_compressed(OUT + 'hat.npz', V=V, T=T[m]); print('hat GreenCurve live loc', tuple(round(x, 3) for x in g.location), 'exported seated tris', m.sum())
bm.free()
