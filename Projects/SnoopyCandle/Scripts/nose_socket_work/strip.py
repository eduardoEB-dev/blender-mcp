# Hide overlapping old head; analyse strip above nose on NoseSealed: folds/overlaps/ridge at patch boundary, inside planned cut or visible skin.
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
def fr(p): p = np.array(p) - cen; return np.array([p @ u, p @ w, p @ n])
print("w (phi=+90) direction", w.round(3), "-> phi -90 is", "UP" if -w[2] > 0 else "DOWN")
bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"].hide_set(True)
S = bpy.data.objects["_TMP_Head_V5SmoothEyes_NoseSealed"]; S0 = bpy.data.objects["_TMP_Head_V5SmoothEyes_EyesMirrorClean"]
bm = bmesh.new(); bm.from_mesh(S.data); bm.normal_update()
B0 = bmesh.new(); B0.from_mesh(S0.data)
kd0 = KDTree(len(B0.verts))
for v in B0.verts: kd0.insert(v.co, v.index)
kd0.balance()
new = {v for v in bm.verts if kd0.find(v.co)[2] > 1e-6}
patch = {f for f in bm.faces if any(v in new for v in f.verts)}
# nose solid for inside test
N = bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]
NT = BVHTree.FromPolygons([N.matrix_world @ v.co for v in N.data.vertices], [tuple(p.vertices) for p in N.data.polygons])
def inside_nose(p):
    # also count nose pocket volume (cutter = nose with pockets capped): treat points with 0<=-z<=4.8 inside key footprint as inside
    c = fr(p)
    hit = NT.find_nearest(Vector(p))
    if hit[0] is None: return False
    return (Vector(p) - hit[0]).dot(hit[1]) < 0
# local faces upper half (phi in [-180,0]) within rho<24
rows = []
for e in bm.edges:
    if len(e.link_faces) != 2: continue
    c = (e.verts[0].co + e.verts[1].co) / 2; cc = fr(c); rho = math.hypot(cc[0], cc[1]); ph = math.degrees(math.atan2(cc[1], cc[0]))
    if rho > 26 or abs(cc[2]) > 9: continue
    a = math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
    if a > 10:
        kind = "seam" if (any(f in patch for f in e.link_faces) and not all(f in patch for f in e.link_faces)) else ("patch" if all(f in patch for f in e.link_faces) else "skin")
        rows.append((a, ph, rho, cc[2], kind, inside_nose(np.array(c)), tuple(np.array(c).round(2))))
rows.sort(key=lambda r: (round(r[1] / 10), r[2]))
print("edges >10 deg near nose (angle, phi, rho, z, kind, inside planned cut, world):")
import collections
cl = collections.defaultdict(list)
for r in rows: cl[(int(r[1] // 15) * 15, int(r[2] // 3) * 3, r[4])].append(r)
for k, rs in sorted(cl.items()):
    print("  phi[%4d..+15) rho[%2d..+3) %-5s n %3d maxdeg %5.1f  inside_cut %d/%d  e.g. %s" % (k[0], k[1], k[2], len(rs), max(r[0] for r in rs), sum(r[5] for r in rs), len(rs), rs[0][6]))
# overlapping faces (self-intersection) near nose
LF = [f for f in bm.faces if np.linalg.norm(fr(f.calc_center_median())[:2]) < 26 and abs(fr(f.calc_center_median())[2]) < 9]
LV = list({v for f in LF for v in f.verts}); ix = {v: i for i, v in enumerate(LV)}
T = BVHTree.FromPolygons([v.co.copy() for v in LV], [[ix[v] for v in f.verts] for f in LF])
cr = [(LF[i], LF[j]) for i, j in T.overlap(T) if i < j and not set(LF[i].verts) & set(LF[j].verts)]
print("crossing face pairs near nose:", len(cr))
for f1, f2 in cr[:15]:
    c = f1.calc_center_median(); cc = fr(c)
    print("   phi %5.0f rho %5.2f z %5.2f patch %s/%s inside_cut %s world %s" % (math.degrees(math.atan2(cc[1], cc[0])), math.hypot(cc[0], cc[1]), cc[2], f1 in patch, f2 in patch, inside_nose(np.array(c)), tuple(np.array(c).round(2))))
# patch boundary loop radius at top for reference
bl = [fr(v.co) for v in bm.verts if v in new and False]
print("visible heads near nose now:", [o.name for o in bpy.data.objects if o.type == 'MESH' and o.visible_get() and 'Head' in o.name])
bm.free(); B0.free()
