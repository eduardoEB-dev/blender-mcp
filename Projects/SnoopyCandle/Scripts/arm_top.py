# Remix step 7: arm shoulder cap (z 86-95) bulged out over collar (user sel x -25..-28, y -10..-4, z 89-92). User: no shoulder,
# top 25% of arm sinks smoothly into body (arm ends lower). Deform in place (arm.py rerun would wipe hand edits/patches):
#  arm-column verts outside body side get |x| pulled toward body side xb by f(z): 1 at Z_S -> 0 at Z_E (smoothstep),
#  xb = belly(z)+0.5 (old cutter face) below collar, collar ring (radius from sample behind arm) in collar band; column mask soft.
#  Then light Laplacian on moved band. Both sides.
import bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o = bpy.data.objects["Remix"]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT')
BELLY = [(38, 36.0), (50, 33.0), (62, 28.0), (74, 24.0), (86, 20.0), (95, 18.0)]
Z_S, Z_E = 70.0, 86.0                # taper span: top ~25% of arm (38.5..~92) sinks in, fully blended by collar bottom
ARM_Y, ARM_R, FLAT, MASK_PAD, MASK_FADE = -5.0, 10.5, 0.85, 1.5, 3.0
COL_Z0, COL_Z1, COL_BLEND = 88.0, 98.0, 2.0
SMOOTH_IT = 25

bm = bmesh.new(); bm.from_mesh(o.data); bvh = BVHTree.FromBMesh(bm); bm.free()
def ring_r(z):                                                       # collar/neck radius from side sample behind arm (y 8)
    h = bvh.ray_cast(Vector((-90, 8, z)), Vector((1, 0, 0))); return math.hypot(h[0].x, 8) if h[0] else None
zr = np.arange(COL_Z0 - 2, COL_Z1 + 2.1, 0.5); rr = np.array([ring_r(z) for z in zr])
bz = np.array([b[0] for b in BELLY]); bx = np.array([b[1] for b in BELLY])

me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ax, y, z = np.abs(co[:, 0]), co[:, 1], co[:, 2]
s01 = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1))
xb_low = np.interp(z, bz, bx) + 0.5
xb_col = np.sqrt(np.maximum(np.interp(z, zr, rr) ** 2 - y ** 2, 0))
tb = s01((z - (COL_Z0 - COL_BLEND)) / COL_BLEND)
xb = xb_low * (1 - tb) + xb_col * tb
cx = np.interp(z, bz, bx) + 1.0
dcol = np.hypot((ax - cx) / FLAT, y - ARM_Y)
m = s01((ARM_R + MASK_PAD - dcol) / MASK_FADE) * (z > Z_S - 1) * (z < COL_Z1)   # upper bound: without it head sides were flattened (fixed by head_restore.py)
f = 1 - s01((z - Z_S) / (Z_E - Z_S))
out = ax > xb
new_ax = np.where(out, xb + (ax - xb) * f, ax)
new_ax = ax + (new_ax - ax) * m
moved = np.abs(new_ax - ax) > 0.02
co[:, 0] = np.sign(co[:, 0]) * new_ax
print("moved", int(moved.sum()), "max", round(float(np.abs(new_ax - ax).max()), 2))

# light Laplacian on moved band (+ fade ring)
w = np.zeros(n); w[moved] = 1.0
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
for _ in range(4):                                                   # grow weight region a few rings (soft edge)
    g = np.zeros(n); np.maximum.at(g, ed[:, 0], w[ed[:, 1]]); np.maximum.at(g, ed[:, 1], w[ed[:, 0]]); w = np.maximum(w, g * 0.75)
act = np.nonzero(w > 0)[0]; e2 = ed[(w[ed[:, 0]] > 0) | (w[ed[:, 1]] > 0)]
deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(SMOOTH_IT):
    s = np.zeros_like(co); np.add.at(s, e2[:, 0], co[e2[:, 1]]); np.add.at(s, e2[:, 1], co[e2[:, 0]])
    co[act] += (0.5 * w[act])[:, None] * (s[act] / np.maximum(deg[act], 1)[:, None] - co[act])
me.vertices.foreach_set("co", co.ravel()); me.update()
bm = bmesh.new(); bm.from_mesh(me)
print("non-manifold", sum(1 for e in bm.edges if not e.is_manifold), "boundary", sum(1 for e in bm.edges if e.is_boundary)); bm.free()

# blend: biharmonic re-fair of shoulder zone (taper creases / pinch gone), collar kept (patch below collar bottom)
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\patch4.py", encoding="utf-8").read().split("o = bpy.data")[0])  # fair()
FAIR_Z0, FAIR_Z1, FAIR_PAD = 70.0, 88.0, 6.5
bm = bmesh.new(); bm.from_mesh(o.data)
for sx in (-1, 1):
    unk = []
    for v in bm.verts:
        ax_, zz = sx * v.co.x, v.co.z
        if ax_ < 12 or not (FAIR_Z0 < zz < FAIR_Z1): continue
        c_ = float(np.interp(zz, bz, bx)) + 1.0
        if math.hypot((ax_ - c_) / FLAT, v.co.y - ARM_Y) < ARM_R + FAIR_PAD: unk.append(v)
    print("fair side", sx, len(unk), "max move", round(fair(bm, unk), 2))
bm.normal_update(); bm.to_mesh(o.data); bm.free()

# pinch under collar at sides (old cutter top z ~90 met collar) -> small fair incl. collar bottom lip there
PZ0, PZ1 = 83.0, 90.5
bm = bmesh.new(); bm.from_mesh(o.data)
for sx in (-1, 1):
    unk = []
    for v in bm.verts:
        ax_, zz = sx * v.co.x, v.co.z
        if ax_ < 14 or not (PZ0 < zz < PZ1): continue
        c_ = float(np.interp(zz, bz, bx)) + 1.0
        if math.hypot((ax_ - c_) / FLAT, v.co.y - ARM_Y) < ARM_R + FAIR_PAD: unk.append(v)
    print("pinch side", sx, len(unk), "max move", round(fair(bm, unk), 2))
bm.normal_update(); bm.to_mesh(o.data); bm.free()
