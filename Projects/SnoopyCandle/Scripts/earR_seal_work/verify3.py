import bpy, bmesh, math, numpy as np, pickle
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
new = pickle.load(open(SD + 'verify_new.pkl', 'rb'))['new']; cls = pickle.load(open(SD + 'verify2_cls.pkl', 'rb'))['cls']
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; bm = bmesh.new(); bm.from_mesh(D.data); bm.faces.ensure_lookup_table(); bm.normal_update()
Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed']; BS = BVHTree.FromPolygons([v.co for v in Sx.data.vertices], [tuple(p.vertices) for p in Sx.data.polygons])
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
vis = [i for i in cls if cls[i] == 'visible']
rows = []
for i in vis:
    f = bm.faces[i]; a = max([math.degrees(f.normal.angle(g.normal, 0)) for e in f.edges for g in e.link_faces if g is not f] or [0])
    if a > 3.9:
        c = f.calc_center_median(); bnd = any(not any(new[v.index] for v in g.verts) for e in f.edges for g in e.link_faces if g is not f)
        rows.append((a, tuple(round(x, 1) for x in c), round(BE.find_nearest(c, 40)[3], 2), 'boundary' if bnd else 'interior', round(f.calc_area(), 3)))
rows.sort(reverse=True)
print('visible new faces > 3.9 deg: %d' % len(rows))
for r in rows[:30]: print('  %.1f deg at %s, %.2f mm from ear, %s, area %.3f' % r)
print('cells (2 mm):', Counter(tuple(int(x // 2 * 2 + 1) for x in r[1]) for r in rows).most_common(10))
# big outward displacement at back
big = []
for v in bm.verts:
    if not new[v.index]: continue
    if not any(cls.get(f.index) == 'visible' for f in v.link_faces): continue
    co, n, i, d = BS.find_nearest(v.co, 10.0)
    if co is not None and (v.co - co).dot(n) > 1.0: big.append((round((v.co - co).dot(n), 2), tuple(round(x, 1) for x in v.co), round(BE.find_nearest(v.co, 40)[3], 2)))
big.sort(reverse=True); print('visible new verts moved OUT > 1.0 mm: %d; top %s' % (len(big), big[:8]))
if big:
    P = np.array([b[1] for b in big]); print('  bbox %s..%s, dist to ear p50 %.2f max %.2f' % (P.min(0), P.max(0), np.median([b[2] for b in big]), max(b[2] for b in big)))
bm.free()
