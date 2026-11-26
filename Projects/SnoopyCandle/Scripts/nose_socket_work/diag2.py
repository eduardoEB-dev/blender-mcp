import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
def fr(p): p = np.array(p) - cen; return np.array([p @ u, p @ w, p @ n])
C3 = Vector(cen)
b = bmesh.new(); b.from_mesh(bpy.data.objects["_TMP_Head_V5SmoothEyes_NoseRecut"].data); b.normal_update()
def desc(f):
    L = sorted(e.calc_length() for e in f.edges); c = fr(f.calc_center_median())
    return "phi %4.0f rho %5.2f z %6.3f | %d sides edges %s | area %.2e | nbr-normal.n %s" % (math.degrees(math.atan2(c[1], c[0])), math.hypot(c[0], c[1]), c[2], len(L), [round(x, 4) for x in L], f.calc_area(),
        [round(float(np.array(g.normal) @ n), 3) for e in f.edges for g in e.link_faces if g is not f])
deg = [f for f in b.faces if (f.calc_center_median() - C3).length < 24 and f.calc_area() < 1e-6]
print("DEGENERATE", len(deg))
for f in deg: print(" D", desc(f))
LF = [f for f in b.faces if (f.calc_center_median() - C3).length < 24]
LV = list({v for f in LF for v in f.verts}); ix = {v: i for i, v in enumerate(LV)}
tr = BVHTree.FromPolygons([v.co.copy() for v in LV], [[ix[v] for v in f.verts] for f in LF])
for i, j in tr.overlap(tr):
    if i < j and not set(LF[i].verts) & set(LF[j].verts):
        print(" X1", desc(LF[i])); print(" X2", desc(LF[j]))
# folds in recut not present in sealed
bs = bmesh.new(); bs.from_mesh(bpy.data.objects["_TMP_Head_V5SmoothEyes_NoseSealed"].data); bs.normal_update()
def folds(bb):
    out = []
    for e in bb.edges:
        if len(e.link_faces) == 2 and (e.verts[0].co - C3).length < 24 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < -0.5:
            out.append(((e.verts[0].co + e.verts[1].co) / 2, e))
    return out
fs_ = folds(bs); fr_ = folds(b)
for c, e in fr_:
    if min((c - c2).length for c2, _ in fs_) > 1e-3:
        cc = fr(c); f1, f2 = e.link_faces
        print(" F new fold phi %4.0f rho %5.2f z %6.3f len %.4f areas %.2e %.2e q %.3f %.3f" % (math.degrees(math.atan2(cc[1], cc[0])), math.hypot(cc[0], cc[1]), cc[2], e.calc_length(), f1.calc_area(), f2.calc_area(),
              4*f1.calc_area()/(math.sqrt(3)*max(x.calc_length() for x in f1.edges)**2), 4*f2.calc_area()/(math.sqrt(3)*max(x.calc_length() for x in f2.edges)**2)))
