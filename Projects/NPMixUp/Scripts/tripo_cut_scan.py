"""Read-only: front/back depth of Tripo_ElfGirl_Src (local mm, 0.5 grid) -> Work/tripo_elf_scan.npz + coverage of the front silhouette per cut plane y. Run via bx.py."""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o = bpy.data.objects["Tripo_ElfGirl_Src"]; b = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
G = .5; xs = np.arange(-73, 73, G); zs = np.arange(0, 150, G); F = np.full((len(zs), len(xs)), np.nan); B = F.copy()
for i, z in enumerate(zs):
    for j, x in enumerate(xs):
        h = b.ray_cast(Vector((x, -80, z)), Vector((0, 1, 0)))[0]
        if h is not None:
            F[i, j] = h.y; h = b.ray_cast(Vector((x, 80, z)), Vector((0, -1, 0)))[0]
            if h is not None: B[i, j] = h.y
np.savez_compressed("G:/Blender/blender-mcp/Projects/NPMixUp/Work/tripo_elf_scan.npz", F=F, B=B, G=G)
m = np.isfinite(F) & np.isfinite(B); k = 90.5 / 150
print("front y pct 0/5/50/95/100", np.percentile(F[m], [0, 5, 50, 95, 100]).round(1))
print("cut y | solid at cut % | front surface lost % | depth mm @trophy scale", k)
for c in range(-14, 22, 2): print(c, round(100 * ((F < c) & (B > c) & m).sum() / m.sum(), 1), round(100 * ((F >= c) & m).sum() / m.sum(), 1), round((c - F[m].min()) * k, 1))
n = o.data; co = np.empty(len(n.vertices) * 3, "f4"); n.vertices.foreach_get("co", co); h, e = np.histogram(co[1::3], bins=np.arange(-45, 45, .5)); t = np.argsort(-h)[:6]; print("vert-dense y planes (seam)", [(float(e[q]), int(h[q])) for q in t])
