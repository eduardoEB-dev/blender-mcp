# Live Blender READ-ONLY: compare sealed dup vs source head: deviation on replaced exterior skin by region, silhouette, self-overlap, contacts.
import bpy, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
A = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; B = bpy.data.objects['_TMP_Head_V5_EarLSealed']
def W(o):
    M = o.matrix_world; return [M @ v.co for v in o.data.vertices]
VA = W(A); VB = W(B)
TA = BVHTree.FromPolygons(VA, [tuple(p.vertices) for p in A.data.polygons]); TB = BVHTree.FromPolygons(VB, [tuple(p.vertices) for p in B.data.polygons])
P = pickle.load(open(SD + 'f1_patch.pkl', 'rb')); NP = P['NP']; C = Vector(P['C'].tolist())
S = np.load(SD + 's0.npz'); sock = S['sock']
# deviation of new verts from source exterior skin (only where nearest source face is not socket)
rows = []
for p in NP:
    q = Vector(p.tolist()); co, n, i, d = TA.find_nearest(q, 3.0)
    if co is None or sock[i]: continue
    rows.append((p[0], p[1], p[2], (q - co).dot(n)))
R = np.array(rows)
regions = {'lower-back #11-14 (x<400,z<210,y>-30)': (R[:, 0] < 400) & (R[:, 2] < 210) & (R[:, 1] > -30),
           'lower turn (z<215,y<-30)': (R[:, 2] < 215) & (R[:, 1] <= -30),
           'front (y<-35,z>=215)': (R[:, 1] < -35) & (R[:, 2] >= 215),
           'back (y>-10,z>=210)': (R[:, 1] > -10) & (R[:, 2] >= 210),
           'seat edge band (z>257)': R[:, 2] > 257}
print('new verts over source exterior skin: %d; signed dev (+out) p5 %.3f p50 %.3f p95 %.3f min %.3f max %.3f' % (len(R), *np.percentile(R[:, 3], [5, 50, 95]), R[:, 3].min(), R[:, 3].max()))
for k, m in regions.items():
    if m.sum(): print('  %-40s n %4d dev p5 %.3f p50 %.3f p95 %.3f |max| %.3f' % (k, m.sum(), *np.percentile(R[m, 3], [5, 50, 95]), np.abs(R[m, 3]).max()))
# silhouette
def bb(V): a = np.array([tuple(v) for v in V]); return a.min(0).round(3), a.max(0).round(3)
print('bbox source', bb(VA), '\nbbox sealed', bb(VB))
# self overlap: patch tris vs others within region
pts = set()
ov = TB.overlap(TB)
nv = len(B.data.vertices); polys = B.data.polygons
def shares(i, j): return bool(set(polys[i].vertices) & set(polys[j].vertices))
c0 = Vector((406, -22, 230)); bad = [(i, j) for i, j in ov if i < j and not shares(i, j) and (polys[i].center - c0).length < 60]
print('local self-overlap face pairs (not sharing verts, <60 mm of socket):', len(bad))
# contacts: head verts within 0.05 of mating parts (source vs sealed), within 70 mm of socket
for n in ['V5_HatRest', '_TMP_Hat_GreenCurve', 'V5_Brim', '_TMP_V5_EyeL_SmoothJoin']:
    o = bpy.data.objects[n]; Vo = W(o); T = BVHTree.FromPolygons(Vo, [tuple(p.vertices) for p in o.data.polygons])
    def st(V):
        c = 0; pen = 0
        for v in V:
            if (v - c0).length > 70: continue
            co, nr, i, d = T.find_nearest(v, 0.5)
            if co is None: continue
            if d < 0.05: c += 1
            if (v - co).dot(nr) < -1e-4: pen += 1
        return c, pen
    print('%-28s contacts<0.05 source %d sealed %d | head verts inside part: source %d sealed %d' % ((n,) + st(VA)[:1] + st(VB)[:1] + st(VA)[1:] + st(VB)[1:]))
# ear (parked) -> seated copy penetration by new skin
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
VE = [M @ v.co for v in E.data.vertices]; TE = BVHTree.FromPolygons(VE, [tuple(p.vertices) for p in E.data.polygons])
inside = sum(1 for p in NP if (lambda r: r[0] is not None and (Vector(p.tolist()) - r[0]).dot(r[1]) < 0)(TE.find_nearest(Vector(p.tolist()), 30)))
print('new patch verts inside seated ear volume (to be recut by Boolean): %d / %d' % (inside, len(NP)))
