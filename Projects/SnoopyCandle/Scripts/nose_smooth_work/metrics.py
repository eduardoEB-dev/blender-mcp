# Surface metrics: dihedral by z band, deviation from original, silhouette, key clearance. Global: NEW
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)


def wbm(name):
    o = bpy.data.objects[name]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    bm.normal_update(); return bm


def dihed(bm):
    out = []
    for e in bm.edges:
        if len(e.link_faces) == 2:
            a = np.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
            c = (e.verts[0].co + e.verts[1].co) / 2
            out.append((float(np.array(c) @ n - d0), a, abs(float(np.array(e.verts[0].co) @ n - d0)) < 1e-4 and abs(float(np.array(e.verts[1].co) @ n - d0)) < 1e-4))
    return np.array(out)


for name in ["V5_PlushNose", NEW]:
    bm = wbm(name); D = dihed(bm)
    print(name)
    for a, b in [(-8, -4), (-4, -3), (-3, -2.6), (-2.6, -1.5), (-1.5, -0.3), (-0.3, -1e-4)]:
        m = (D[:, 0] > a) & (D[:, 0] <= b)
        print("  z(%5.1f,%5.1f] edges %4d dihedral p50 %5.1f p95 %5.1f max %5.1f" % (a, b, m.sum(), np.percentile(D[m, 1], 50), np.percentile(D[m, 1], 95), D[m, 1].max()))
    m = (np.abs(D[:, 0]) < 1e-4) & (D[:, 1] > 1) & (D[:, 2] > 0.5)
    print("  outline crease edges %d angle p5 %.1f p50 %.1f p95 %.1f" % (m.sum(), *np.percentile(D[m, 1], [5, 50, 95])) if m.any() else "")
    bm.free()
# deviation new -> original
bo = wbm("V5_PlushNose"); bn = wbm(NEW)
tree = BVHTree.FromBMesh(bo)
P = np.array([list(v.co) for v in bn.verts]); z = P @ n - d0
dev = np.array([tree.find_nearest(v.co)[3] for v in bn.verts])
for a, b in [(-30, -2.8), (-2.8, -1.5), (-1.5, -1e-4), (-1e-4, 1)]:
    m = (z > a) & (z <= b)
    print("dev to orig z(%g,%g]: n %d p95 %.3f max %.3f" % (a, b, m.sum(), np.percentile(dev[m], 95), dev[m].max()))
# silhouette: max extent along u,w and in front-view (proj along y) outline radius
for name, bm in [("orig", bo), ("new", bn)]:
    Q = np.array([list(v.co) for v in bm.verts])
    print(name, "bbox min", Q.min(0).round(3), "max", Q.max(0).round(3))
# key clearance: key verts inside new mesh?
for k in ["V5_GlueKey12", "V5_GlueKey13"]:
    ko = bpy.data.objects[k]; kb = bmesh.new(); kb.from_mesh(ko.data); kb.transform(ko.matrix_world)
    t2 = BVHTree.FromBMesh(kb); tn = BVHTree.FromBMesh(bn); to = BVHTree.FromBMesh(bo)
    print(k, "overlap pairs new", len(tn.overlap(t2)), "orig", len(to.overlap(t2)))
    kb.free()
tn = BVHTree.FromBMesh(bn)
print("self-overlap pairs new (incl adjacent)", len(tn.overlap(tn)))
