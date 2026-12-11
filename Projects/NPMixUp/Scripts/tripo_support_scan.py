"""Read-only: open gaps of NP5_Elf (ribbon-clipped) when printed on its back. 0.4 mm grid rays along +y -> Work/tripo_gaps.npz. Run via bx.py."""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o = bpy.data.objects["NP5_Elf"]; dg = bpy.context.evaluated_depsgraph_get(); b = BVHTree.FromObject(o, dg); mi = o.matrix_world.inverted(); mw = o.matrix_world
G = .4; xs = np.arange(37, 127, G); zs = np.arange(87, 180, G); R = []
dl = (mi.to_3x3() @ Vector((0, 1, 0))).normalized()
for z in zs:
    for x in xs:
        p = mi @ Vector((x, -95, z)); h = []
        while len(h) < 24:
            q = b.ray_cast(p, dl)
            if q[0] is None: break
            h.append((mw @ q[0]).y); p = q[0] + dl * 1e-3
        ent = h[0::2]; ex = h[1::2]
        for k, e in enumerate(ex):                    # solid ends at e; below it: next solid or the bed (y -69)
            nx = ent[k + 1] if k + 1 < len(ent) else -69.0
            if nx - e > .05: R.append((x, z, e, nx, 0 if k + 1 < len(ent) else 1))
R = np.array(R); np.savez("G:/Blender/blender-mcp/Projects/NPMixUp/Work/tripo_gaps.npz", R=R, G=G); print("gap cells", len(R))
