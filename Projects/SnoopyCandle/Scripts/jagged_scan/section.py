# READ-ONLY: horizontal section of torso + arm at given z, near arm front edge; print polyline samples
import bpy, bmesh, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
z = float(sys.argv[sys.argv.index("--")+1]); x0, x1, y0, y1 = map(float, sys.argv[sys.argv.index("--")+2:sys.argv.index("--")+6])
def sect(name):
    o = bpy.data.objects[name]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    pts = [v.co.copy() for v in r["geom_cut"] if isinstance(v, bmesh.types.BMVert)]
    return [(p.x, p.y) for p in pts if x0 <= p.x <= x1 and y0 <= p.y <= y1]
for nm in ["V5_PlushArmL", "_TMP_Head_V5_EarLSealed"]:
    P = np.array(sect(nm)); print(nm, len(P))
    if len(P):
        o = np.argsort(P[:, 0])
        for p in P[o][::max(1, len(P) // 40)]: print("  %s %.2f %.2f" % (nm[:6], p[0], p[1]))
