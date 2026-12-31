"""BOY icing step 1 (headless Blender): measure each limb round its own axis, for the all-round icing (v2, user option a).
Run: blender -b --factory-startup -P G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_ice_scan.py [-- out_root]
In : Work/gb_mesh.npz (raw mesh). Out: Work/gb_ice_scan.npz (per limb: radius grid R[theta, t], axis c0/d/e1/e2, grids).
Print mm (raw x 0.773, feet on z 0 = same coords as gb_boy.py). Limb axis = line through the bbox middles of slices across
the limb. theta 0 = front (-y), e2 = d x e1. Rays go OUT from the axis (never hit the other leg / the body)."""
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = (argv[0].rstrip("/\\") + "/") if argv else P
K, DT, DTH = 0.773, 0.08, 1.5                      # t step mm, theta step deg
# icing windows, RAW mm (same as gb_svg v1): arms along x, legs along z. Mirrored for R.
LIMBS = {"arm_L": ("x", (-29.0, -21.8), (-16.5, 0.5)), "arm_R": ("x", (21.8, 29.0), (-16.5, 0.5)),
         "leg_L": ("z", (-22.5, -4.5), (-44.0, -31.5)), "leg_R": ("z", (4.5, 22.5), (-44.0, -31.5))}
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(OUT + "Work/gb_mesh.npz"); V = d["v"] * K; ZOFF = float(-V[:, 2].min()); V[:, 2] += ZOFF
tree = BVHTree.FromPolygons(V.tolist(), d["f"].tolist())
out = {}
for name, (ax, xw, zw) in LIMBS.items():
    xw = np.array(xw) * K; zw = np.array(zw) * K + ZOFF; cs = []
    if ax == "x":
        for x in np.arange(xw[0] - 2, xw[1] + 2, 0.5):
            m = (np.abs(V[:, 0] - x) < 0.25) & (V[:, 2] > zw[0] - 4) & (V[:, 2] < zw[1] + 4)
            if m.sum() > 20: cs.append([x, (V[m, 1].min() + V[m, 1].max()) / 2, (V[m, 2].min() + V[m, 2].max()) / 2])
    else:
        for z in np.arange(zw[0] - 2, zw[1] + 2, 0.5):
            m = (np.abs(V[:, 2] - z) < 0.25) & (V[:, 0] > xw[0] - 3) & (V[:, 0] < xw[1] + 3)
            if m.sum() > 20: cs.append([(V[m, 0].min() + V[m, 0].max()) / 2, (V[m, 1].min() + V[m, 1].max()) / 2, z])
    cs = np.array(cs); c0 = cs.mean(0); dv = np.linalg.svd(cs - c0)[2][0]
    if dv[{"x": 0, "z": 2}[ax]] < 0: dv = -dv
    e1 = np.array([0, -1.0, 0]); e1 -= e1.dot(dv) * dv; e1 /= np.linalg.norm(e1); e2 = np.cross(dv, e1)
    tt = (cs - c0) @ dv; ts = np.arange(tt.min() + 0.5, tt.max() - 0.5, DT); th = np.radians(np.arange(0, 360, DTH))
    R = np.full((len(th), len(ts)), np.nan)
    for i, a in enumerate(th):
        dirv = Vector(np.cos(a) * e1 + np.sin(a) * e2)
        for j, t in enumerate(ts):
            o = Vector(c0 + t * dv); h = tree.ray_cast(o, dirv, 30.0)
            if h[0] is not None: R[i, j] = (h[0] - o).length
    miss = int(np.isnan(R).sum()); R = np.where(np.isnan(R), np.nanmedian(R), R)
    for k, v in dict(R=R, ts=ts, th=th, c0=c0, d=dv, e1=e1, e2=e2).items(): out[f"{name}_{k}"] = v
    print(f"scan {name}: axis {np.round(dv, 3)} centre {np.round(c0, 2)} t {ts[0]:.1f}..{ts[-1]:.1f} grid {R.shape} miss {miss}")
np.savez_compressed(OUT + "Work/gb_ice_scan.npz", limbs=np.array(list(LIMBS)), **out)
print("ICE SCAN limbs", len(LIMBS))
