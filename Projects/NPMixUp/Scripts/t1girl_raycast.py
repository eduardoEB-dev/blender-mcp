"""Trophy1 girl (user's Bambu cut, 'MixUpTrophy1 - Ind (reduced)2') -> front height map Work/t1girl_depth.npz (2026-12-09).
Rays from the front (-y) toward +y on a 0.1 mm x/z grid; value = y of first hit (nan = miss). Run via bx.py."""
import bpy, numpy as np, time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
t0 = time.time()
o = bpy.data.objects["MixUpTrophy1 - Ind (reduced)2"]
dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(o, dg)
mw = o.matrix_world; G = 0.1
pts = [mw @ Vector(c) for c in o.bound_box]
x0, x1 = min(p.x for p in pts) - 1, max(p.x for p in pts) + 1; z0, z1 = min(p.z for p in pts) - 1, max(p.z for p in pts) + 1
y0 = min(p.y for p in pts) - 5
xs = np.arange(x0, x1, G); zs = np.arange(z0, z1, G)
Y = np.full((len(zs), len(xs)), np.nan)
d = Vector((0, 1, 0)); inv = mw.inverted(); dl = (inv.to_3x3() @ d).normalized()
for i, z in enumerate(zs):
    for j, x in enumerate(xs):
        hit = bvh.ray_cast(inv @ Vector((x, y0, z)), dl)
        if hit[0] is not None: Y[i, j] = (mw @ hit[0]).y
np.savez_compressed("G:/Blender/blender-mcp/Projects/NPMixUp/Work/t1girl_depth.npz", Y=Y, x0=x0, z0=z0, G=G)
print("RAYCAST", Y.shape, "hits", int(np.isfinite(Y).sum()), f"y {np.nanmin(Y):.1f}..{np.nanmax(Y):.1f}", f"{time.time() - t0:.0f}s")
