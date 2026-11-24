# V3 (replaces stability_v3.py result): body restored from hidden Remix_V2, then tail only tilted down to touch bed.
# Run headless on Blender/SnoopyCandle_V3.blend:  blender -b SnoopyCandle_V3.blend -P tail_v3.py   (rerun-safe)
# Tail = rigid rotation about x (hinge at root) + small root drop, blended in over the root -> length,
# thickness, taper unchanged. Angle solved so lowest point = -FLAT, then clamped to bed -> tiny flat contact.
import bpy, numpy as np

ROOT_Y = 44.0                            # tail leaves butt (rear surface y 44.7 at z 28-36)
PIVOT_Z = 14.0                           # tail mid-height at root
BLEND_Y = (42.0, 54.0)                   # bend zone: 0 -> full rigid transform
MASK_X = (9.0, 14.0)                     # tail |x| <= 7.6; fade out before butt sides
DROP = 0.6                               # root lowered (mm)
FLAT = 0.25                              # sink below bed before clamp -> tiny flat patch
LAP = 4                                  # relax ring round flat patch (xy only on bed)

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def get(o):
    c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); return c.reshape(-1, 3)

body = bpy.data.objects["Remix"]; ref = bpy.data.objects["Remix_V2"]
assert body.mode == 'OBJECT'
old = get(ref); co = old.copy(); x, y, z = old.T

w = ss(*BLEND_Y, y) * (1 - ss(*MASK_X, np.abs(x)))

def apply(th):
    c, s = np.cos(th), np.sin(th)
    py, pz = y - ROOT_Y, z - PIVOT_Z
    ty = ROOT_Y + c * py + s * pz              # rotate tip down (about x through pivot)
    tz = PIVOT_Z + c * pz - s * py - DROP
    return y + w * (ty - y), z + w * (tz - z)

# solve angle: min tail z = -FLAT (bisection)
tail = w > 0.01
lo, hi = 0.0, np.radians(15)
for _ in range(50):
    th = (lo + hi) / 2
    if apply(th)[1][tail].min() > -FLAT: lo = th
    else: hi = th
ny, nz = apply(th)
co[:, 1], co[:, 2] = ny, nz
sunk = co[:, 2] < 0
co[sunk, 2] = 0.0

# relax 2 rings round flat patch (xy only for bed verts) -> no hard clamp edge
ed = np.empty(len(body.data.edges) * 2, int); body.data.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
act = sunk.copy()
for _ in range(3):
    a2 = act.copy(); a2[ed[act[ed[:, 0]], 1]] = True; a2[ed[act[ed[:, 1]], 0]] = True; act = a2
deg = np.maximum(np.bincount(ed.ravel(), minlength=len(co)), 1).astype(float)[:, None]
for _ in range(LAP):
    s = np.stack([np.bincount(ed[:, 0], co[ed[:, 1], k], len(co)) + np.bincount(ed[:, 1], co[ed[:, 0], k], len(co)) for k in range(3)], 1)
    nc = co + 0.5 * (s / deg - co); bed = co[:, 2] < 0.01
    co[act & ~bed] = nc[act & ~bed]; co[act & bed, :2] = nc[act & bed, :2]
co[:, 2] = np.maximum(co[:, 2], 0.0)
body.data.vertices.foreach_set("co", co.ravel()); body.data.update()

# report
mv = np.linalg.norm(co - old, axis=1)
print(f"tilt {np.degrees(th):.2f} deg, root drop {DROP}, flat patch verts {int(sunk.sum())}")
print("moved verts", int((mv > 1e-4).sum()), "max move", mv.max().round(2), "| outside tail mask (w=0) max move", mv[w == 0].max())
t = co[(co[:, 2] < 0.05) & (co[:, 1] > 45)]
print(f"tail contact y {t[:,1].min():.1f}..{t[:,1].max():.1f} x {t[:,0].min():.1f}..{t[:,0].max():.1f}")
print(f"tail tip y {old[:,1].max():.1f} -> {co[:,1].max():.1f}, tip z {old[np.argmax(old[:,1]),2]:.1f} -> {co[np.argmax(old[:,1]),2]:.1f}")
me = body.data; me.calc_loop_triangles()
tri = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
nrm = lambda c: np.cross(c[tri[:, 1]] - c[tri[:, 0]], c[tri[:, 2]] - c[tri[:, 0]])
print("flipped tris", int((np.einsum('ij,ij->i', nrm(co), nrm(old)) < 0).sum()))

bpy.ops.wm.save_mainfile()
print("saved", bpy.data.filepath)
