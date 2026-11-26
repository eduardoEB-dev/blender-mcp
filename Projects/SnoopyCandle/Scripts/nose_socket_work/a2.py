import bpy, numpy as np, bmesh
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
H = bpy.data.objects["_TMP_Head_V5SmoothEyes_EyesMirrorClean"]
bm = bmesh.new(); bm.from_mesh(H.data)
def fr(p): p = np.array(p) - cen; return p @ u, p @ w, p @ n
keys = []
for k in ["V5_GlueKey12", "V5_GlueKey13"]:
    o = bpy.data.objects[k]; Q = np.array([o.matrix_world @ v.co for v in o.data.vertices]) - cen
    keys.append(((Q @ u).min(), (Q @ u).max(), (Q @ w).min(), (Q @ w).max()))
print("keys", np.round(keys, 3))
for ki, (a, b, c, d) in enumerate(keys):
    fs = []
    for f in bm.faces:
        cc = fr(f.calc_center_median())
        if a - 1 < cc[0] < b + 1 and c - 1 < cc[1] < d + 1 and -0.05 < cc[2] < 6:
            fs.append(f)
    vs = set(v for f in fs for v in f.verts)
    VV = np.array([fr(v.co) for v in vs])
    print("key", ki, "faces", len(fs), "verts", len(vs))
    zs = np.unique(VV[:, 2].round(3)); print("  vert z levels", zs[:20])
    inner = VV[VV[:, 2] > 0.01]
    print("  pocket x", inner[:, 0].min().round(3), inner[:, 0].max().round(3), "y", inner[:, 1].min().round(3), inner[:, 1].max().round(3))
    for f in fs:
        nn = float(np.array(f.normal) @ n); cc = fr(f.calc_center_median())
        if abs(cc[2]) < 0.01: print("   z0 face normal.n %.2f area %.2f c (%.2f,%.2f) nverts %d" % (nn, f.calc_area(), cc[0], cc[1], len(f.verts)))
    # are rim edges manifold?
    print("  nonmanifold edges in region", sum(1 for f in fs for e in f.edges if not e.is_manifold))
