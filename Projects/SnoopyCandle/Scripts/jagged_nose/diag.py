# READ-ONLY nose diagnosis. Prints stats in nose frame (back plane z=0, dome z<0).
import bpy, bmesh, numpy as np, sys, math
from mathutils import Vector
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
NAME = "_TMP_V5_PlushNose_BackSmooth"
o = bpy.data.objects[NAME]
print("OBJ", NAME, "loc", tuple(round(x, 3) for x in o.location), "faces", len(o.data.polygons), "verts", len(o.data.vertices))
bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.normal_update()
P = np.array([list(v.co) for v in bm.verts]) - cen
X, Y, Z = P @ u, P @ w, P @ n
print("FRAME z %.2f..%.2f  x %.2f..%.2f y %.2f..%.2f" % (Z.min(), Z.max(), X.min(), X.max(), Y.min(), Y.max()))
print("NM", sum(1 for e in bm.edges if not e.is_manifold), "vol", round(bm.calc_volume(signed=True), 1))
el = np.array([e.calc_length() for e in bm.edges]); ez = np.array([((e.verts[0].co + e.verts[1].co) / 2 - Vector(cen)).dot(Vector(n)) for e in bm.edges])
for a, b in [(-30, -8), (-8, -5), (-5, -3.6), (-3.6, -1e-3)]:
    m = (ez > a) & (ez <= b)
    if m.any(): print("EDGE z(%g,%g] n %d len p5 %.2f p50 %.2f p95 %.2f" % (a, b, m.sum(), *np.percentile(el[m], [5, 50, 95])))
D = []
for e in bm.edges:
    if len(e.link_faces) == 2:
        D.append((((e.verts[0].co + e.verts[1].co) / 2 - Vector(cen)).dot(Vector(n)), math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))))
D = np.array(D)
for a, b in [(-30, -8), (-8, -5), (-5, -3.6), (-3.6, -2.6), (-2.6, -0.3)]:
    m = (D[:, 0] > a) & (D[:, 0] <= b)
    if m.any(): print("DIH z(%g,%g] n %d p50 %.1f p95 %.1f max %.1f" % (a, b, m.sum(), *np.percentile(D[m, 1], [50, 95]), D[m, 1].max()))
# graph test: rho vs z per phi sector (does max rho occur below base z=-3.6?)
R = np.hypot(X, Y); PH = np.arctan2(Y, X)
dome = Z < -3.6
worst = []
for t in np.linspace(-np.pi, np.pi, 36, endpoint=False):
    m = dome & (np.abs(np.angle(np.exp(1j * (PH - t)))) < np.pi / 36)
    if m.sum() < 5: continue
    i = np.argmax(R[m]); worst.append((t, R[m][i], Z[m][i]))
worst = np.array(worst)
print("RHOMAX in dome: z at max-rho p50 %.2f min %.2f max %.2f ; rho at base ring vs max: see" % (np.median(worst[:, 2]), worst[:, 2].min(), worst[:, 2].max()))
base = (Z > -3.8) & (Z < -3.4)
print("BASE rho %.2f..%.2f ; dome rho max %.2f" % (R[base].min(), R[base].max(), R[dome].max()))
# head contact: nearest head distance for dome verts
from mathutils.bvhtree import BVHTree
for hn in ["_TMP_Head_V5_EarLSealed", "_TMP_Head_V5SmoothEyes_NoseRelief"]:
    h = bpy.data.objects[hn]; hb = bmesh.new(); hb.from_mesh(h.data); hb.transform(h.matrix_world)
    t = BVHTree.FromBMesh(hb)
    d = np.array([t.find_nearest(v.co)[3] for v in bm.verts])
    for a, b in [(-30, -3.6), (-3.6, -1e-3), (-1e-3, 1)]:
        m = (Z > a) & (Z <= b)
        print("HEAD %s z(%g,%g] dist min %.3f p5 %.3f n<0.3 %d" % (hn[-14:], a, b, d[m].min(), np.percentile(d[m], 5), (d[m] < 0.3).sum()))
    hb.free()
