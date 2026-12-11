# READ-ONLY: arm faces vs distance to body (current V2 body, seat already cut to arm shape)
import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
ARM = sys.argv[sys.argv.index("--")+1]
a = bpy.data.objects[ARM]; ab = C.world_bm(a)
sd = C.signed_dist_faces(ab, bpy.data.objects["_TMP_Head_V5_EarLSealed"], 30)
d = np.array([sd.get(f, 99) for f in ab.faces]); A = np.array([f.calc_area() for f in ab.faces])
for lo, hi in [(-99, -0.05), (-0.05, 0.05), (0.05, 1), (1, 2), (2, 3), (3, 5), (5, 10), (10, 99)]:
    m = (d > lo) & (d <= hi); print("BAND %6g..%-4g faces %6d area %7.0f" % (lo, hi, m.sum(), A[m].sum()))
# block: flat faces near arm top with normal ~ horizontal & inward
Z = np.array([f.calc_center_median().z for f in ab.faces]); N = np.array([list(f.normal) for f in ab.faces])
top = Z > Z.max() - 12
flat_up = top & (np.abs(N[:, 2]) > 0.98)
print("ARM z %.1f..%.1f ; top-12mm faces %d ; flat horizontal faces there %d (d to body p50 %.2f max %.2f)" % (Z.min(), Z.max(), top.sum(), flat_up.sum(), np.median(d[flat_up]) if flat_up.any() else -1, d[flat_up].max() if flat_up.any() else -1))
