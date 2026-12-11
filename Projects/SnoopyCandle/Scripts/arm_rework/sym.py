# READ-ONLY: how mirror-symmetric are the arms? mirror ArmL across x = c (figure centre), compare to ArmR
import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
from mathutils import Vector
from mathutils.bvhtree import BVHTree
L = C.world_bm(bpy.data.objects["V5_PlushArmL"]); R = C.world_bm(bpy.data.objects["V5_PlushArmR"])
PL = np.array([list(v.co) for v in L.verts]); PR = np.array([list(v.co) for v in R.verts])
tR = BVHTree.FromBMesh(R)
# best mirror plane x=c (also allow small y/z shift)
best = None
for c in np.arange(458, 468.01, 0.25):
    M = PL.copy(); M[:, 0] = 2 * c - M[:, 0]
    s = M[::20]; d = np.array([tR.find_nearest(Vector(p))[3] for p in s])
    if best is None or np.median(d) < best[1]: best = (c, np.median(d))
c = best[0]; M = PL.copy(); M[:, 0] = 2 * c - M[:, 0]
off = PR.mean(0) - M.mean(0)
for tag, shift in (("plane only", np.zeros(3)), ("plane+centroid shift", off)):
    d = np.array([tR.find_nearest(Vector(p + shift))[3] for p in M[::5]])
    print("SYM %s x=%.2f shift %s: dist p50 %.2f p95 %.2f max %.2f mm" % (tag, c, np.round(shift, 2), *np.percentile(d, [50, 95]), d.max()))
print("BBOX L", PL.min(0).round(1), PL.max(0).round(1), "R", PR.min(0).round(1), PR.max(0).round(1))
print("VOL L %.0f R %.0f" % (L.calc_volume(), R.calc_volume()))
