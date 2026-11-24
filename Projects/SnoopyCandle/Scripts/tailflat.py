# Lower tail rigidly + flat at bed (user 2026-11-01: squash version REJECTED - "don't modify it, just lower"):
# tail shape unchanged, moved down DROP (faded in over TAIL_Y at root only), part below bed clipped to z 0 (flat strip).
# Runs on joined Remix (after tailjoin.py). Rerun-safe from Remix_pretailflat. Globals: DROP
import bpy, numpy as np
DROP = globals().get("DROP", 1.5)
TAIL_Y = (46.0, 56.0); TAIL_X = (10.0, 14.0)
ob = bpy.data.objects["Remix"]; assert ob.mode == 'OBJECT'; bk = bpy.data.objects.get("Remix_pretailflat")
if bk is None:
    bk = bpy.data.objects.new("Remix_pretailflat", ob.data.copy()); bpy.context.scene.collection.objects.link(bk)
    bk.matrix_world = ob.matrix_world.copy(); bk.hide_set(True); bk.hide_render = True
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
me = ob.data; n = len(me.vertices); co = np.empty(n * 3); bk.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
if len(bk.data.vertices) != n:                                # backup from older topology -> restore mesh
    ob.data = bk.data.copy(); ob.data.name = "Remix"; me = ob.data
x, y, z = co.copy().T
w = ss(*TAIL_Y, y) * (1 - ss(*TAIL_X, np.abs(x)))
co[:, 2] = z - w * DROP
co[:, 2] = np.where(w > 0, np.maximum(co[:, 2], 0.0), co[:, 2])   # clip below bed -> flat
me.vertices.foreach_set("co", co.ravel()); me.update()
# report: flat tail contact + drop
import bmesh
b = bmesh.new(); b.from_mesh(me); A = 0; ys = []
for f in b.faces:
    c = f.calc_center_median()
    if c.y > 46 and c.z < 0.05 and f.normal.z < -0.99: A += f.calc_area(); ys.append(c.y)
nm = sum(1 for e in b.edges if not e.is_manifold); b.free()
print(f"drop {DROP}  tail flat contact {A:.0f} mm2  y[{min(ys):.1f},{max(ys):.1f}]  max drop {(z - co[:, 2]).max():.2f} mm  nonmanifold {nm}")

# underside root -> bed: old profile S-curved (gentle, steep at y 48-53, then flat) -> user green line: steep at root
# easing onto bed. Per x column target = z1 + (z0 - z1) * (1 - t)^SWEEP_P over SWEEP_Y; down-only (adds material).
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SWEEP_Y = globals().get("SWEEP_Y", (40.0, 54.0)); SWEEP_P = globals().get("SWEEP_P", 1.5); SWEEP_X = (4.0, 7.0)
b = bmesh.new(); b.from_mesh(me); bv = BVHTree.FromBMesh(b)
up = lambda x, y: (lambda h: h[0].z if h[0] else np.nan)(bv.ray_cast(Vector((x, y, -5)), Vector((0, 0, 1))))
gx = np.arange(-SWEEP_X[1], SWEEP_X[1] + 1e-6, 0.5); gy = np.arange(SWEEP_Y[0], SWEEP_Y[1] + 1e-6, 0.5); D = np.zeros((len(gy), len(gx)))
for i, xx in enumerate(gx):
    zz = np.array([up(xx, yy) for yy in gy])
    if np.isnan(zz).any(): continue
    t = (gy - gy[0]) / (gy[-1] - gy[0]); tgt = zz[-1] + (zz[0] - zz[-1]) * (1 - t) ** SWEEP_P
    D[:, i] = np.minimum(tgt - zz, 0)
for _ in range(3):
    P = np.pad(D, 1, mode='edge'); D = (4 * D + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 8
mx = 0
for v in b.verts:
    vx, vy, vz = v.co
    if not (gx[0] < vx < gx[-1] and gy[0] < vy < gy[-1]) or vz > 12 or v.normal.z > -0.15: continue
    fy = (vy - gy[0]) / 0.5; fx = (vx - gx[0]) / 0.5; j, i = min(int(fy), len(gy) - 2), min(int(fx), len(gx) - 2); a_, b_ = fx - i, fy - j
    d = (D[j, i] * (1 - a_) + D[j, i + 1] * a_) * (1 - b_) + (D[j + 1, i] * (1 - a_) + D[j + 1, i + 1] * a_) * b_
    d *= ss(0.15, 0.5, -v.normal.z) * (1 - ss(*SWEEP_X, abs(vx)))
    if d < 0: v.co.z = max(v.co.z + d, 0.0); mx = max(mx, -d)
nm = sum(1 for e in b.edges if not e.is_manifold); b.to_mesh(me); b.free(); me.update()
print(f"underside sweep: max fill {mx:.2f} mm, nonmanifold {nm}")
