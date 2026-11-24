# Remix step 9: arm sinks into body 25% of its thickness along WHOLE length (user: "25% all the way down"); like ref photo the
# arm only emerges ~20% of collar->mitten distance below collar (fully buried z > TAPER_Z1), no shoulder; 3 fingers + thumb.
# Run on SnoopyCandle_prearm25 state (body "Remix" 0-87.4 with collar pockets).
#  1) old arm removed: cutter = old arm solid (arm.py params, +OLD_PAD) ∩ outside body side plane (belly+0.5), MANIFOLD
#  2) new arm: arm.py loft, center moved in D = SINK*2*FLAT*r, top taper buries it by TAPER_Z1, flat top inside body
#  3) join + voxel remesh, junction smoothing (grooves masked), body top xy-rounded (collar corner line), pockets re-cut
import bmesh, math, os
import numpy as np
from mathutils import Matrix
MAIN = r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle.blend"
assert os.path.normcase(bpy.data.filepath) == os.path.normcase(MAIN)
BELLY = [(38, 36.0), (50, 33.0), (62, 28.0), (74, 24.0), (86, 20.0), (95, 18.0)]
ARM_R = [(86, 9.0), (72, 10.0), (60, 11.0), (50, 11.5)]
ARM_OUT, ARM_Y, FLAT = 1.0, -5.0, 0.85
THUMB_R, THUMB_Z = 4.2, 49.0
FINGER_DY, FINGER_W, FINGER_D, FINGER_L = 3.8, 1.6, 1.3, 13.0
SINK = 0.25
TAPER_Z0, TAPER_Z1, TOP_Z = 66.0, 78.0, 84.0   # full arm below Z0 .. fully buried above Z1 (~20% of collar->mitten)
OLD_PAD = 0.7
MIT_CUT, MIT_CUT_Z0, MIT_CUT_Z1 = 5.0, 54.0, 62.0     # old mitten: cut this much deeper (hips wider than old mitten center -> shards)
SIDE_BAND, SIDE_Y = 3.0, 8.0                     # junction smoothing reaches flat-strip edges of old cut
VOXEL, SEAM_IT = 0.4, 40
Z_BOT, POCKET, POCKET_D, POCKET_X = 87.4, 6.0, 3.0, 9.0
TOP_Z0, TOP_IT = 76.0, 120
bz_, bx_ = np.array([b[0] for b in BELLY]), np.array([b[1] for b in BELLY])
az_, ar_ = np.array([a[0] for a in ARM_R[::-1]]), np.array([a[1] for a in ARM_R[::-1]])


def s01(t):
    c = min(max(t, 0.0), 1.0); return c * c * (3 - 2 * c)


def belly(z): return float(np.interp(z, bz_, bx_))
def rad(z): return float(np.interp(z, az_, ar_))


def mesh_obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def boolean(target, cutter, op, solver='MANIFOLD'):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = solver
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def mirrored(ob):
    c = ob.copy(); c.data = ob.data.copy(); bpy.context.scene.collection.objects.link(c)
    c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); c.data.flip_normals(); return c


def stats(ob):
    b = bmesh.new(); b.from_mesh(ob.data)
    r = (len(b.faces), sum(1 for e in b.edges if not e.is_manifold), round(b.calc_volume(signed=True))); b.free(); return r


def arm_solid(name, cx_fn, pad=0.0, top_flat=None, grooves=False):
    """arm.py loft (48-gon ellipse sections, x flat FLAT), center cx_fn(z, r); round shoulder cap unless top_flat; round mitten."""
    zt, rt = ARM_R[0]; zb, rb = ARM_R[-1]
    if top_flat is None:
        zs = [zt + rt * math.cos(math.pi / 2 * i / 10) for i in range(1, 10)] + [zt - i * 1.0 for i in range(0, int(zt - zb))]
    else:
        zs = [top_flat - i * 1.0 for i in range(0, int(top_flat - zb))]
    zs += [zb - rb * math.sin(math.pi / 2 * i / 12) for i in range(0, 12)]
    cxb = cx_fn(zb, rb); bm = bmesh.new(); rings = []
    for z in zs:
        if z > zt and top_flat is None:
            cx, r = cx_fn(zt, rt), rt * math.sqrt(max(0.0, 1 - ((z - zt) / rt) ** 2))
        elif z < zb:
            cx, r = cxb, rb * math.sqrt(max(0.0, 1 - ((zb - z) / rb) ** 2))
        else:
            r = rad(z); cx = cx_fn(z, r)
        r += pad
        rings.append([bm.verts.new((cx + FLAT * r * math.cos(2 * math.pi * j / 48), ARM_Y + r * math.sin(2 * math.pi * j / 48), z))
                      for j in range(48)])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(48): bm.faces.new((r0[j], r0[(j + 1) % 48], r1[(j + 1) % 48], r1[j]))
    ctop = sum(v.co.x for v in rings[0]) / 48
    top = bm.verts.new((ctop, ARM_Y, (zt + rt + pad) if top_flat is None else zs[0]))
    bot = bm.verts.new((cxb, ARM_Y, zb - rb - pad))
    for j in range(48):
        bm.faces.new((rings[0][(j + 1) % 48], rings[0][j], top)); bm.faces.new((rings[-1][j], rings[-1][(j + 1) % 48], bot))
    arm = mesh_obj(name, bm)
    if grooves:
        for dy in (-FINGER_DY, FINGER_DY):
            xs = cxb + FLAT * rb * math.sqrt(max(0.0, 1 - (dy / rb) ** 2))
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=FINGER_W / 2, depth=FINGER_L,
                                                location=(xs + FINGER_W / 2 - FINGER_D, ARM_Y + dy, zb - rb * 0.55 + FINGER_L / 2))
            boolean(arm, bpy.context.active_object, 'DIFFERENCE', 'EXACT')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=THUMB_R + pad, location=(cxb, ARM_Y + rb * 0.9, THUMB_Z))
    th_ = bpy.context.active_object; bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    boolean(arm, th_, 'UNION', 'EXACT')
    return arm


o = bpy.data.objects["Remix"]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT')
print("start", stats(o))

# 1) old arms out
old = arm_solid("OldArm", lambda z, r: belly(z) + ARM_OUT, pad=OLD_PAD)
bm = bmesh.new(); rings = []
for i in range(31):
    z = 26 + 2.5 * i; xb = belly(z) + 0.5 - MIT_CUT * (1 - s01((z - MIT_CUT_Z0) / (MIT_CUT_Z1 - MIT_CUT_Z0)))
    rings.append([bm.verts.new(p) for p in ((xb, -30, z), (90, -30, z), (90, 20, z), (xb, 20, z))])
for r0, r1 in zip(rings, rings[1:]):
    for j in range(4): bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
boolean(old, mesh_obj("Half", bm), 'INTERSECT', 'EXACT')
for c in (old, mirrored(old)):
    boolean(o, c, 'DIFFERENCE')
print("old arms removed", stats(o))


# 2) new arms
def cx_new(z, r):
    D = SINK * 2 * FLAT * r
    bury = FLAT * r + 1.0 - D
    return belly(z) + ARM_OUT - D - bury * s01((z - TAPER_Z0) / (TAPER_Z1 - TAPER_Z0))


new = arm_solid("ArmNew", cx_new, top_flat=TOP_Z, grooves=True)
parts = [new, mirrored(new)]
bpy.ops.object.select_all(action='DESELECT')
for p_ in parts: p_.select_set(True)
o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
m = o.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = VOXEL; bpy.ops.object.modifier_apply(modifier=m.name)
print("joined + remeshed", stats(o))

# 3) junction smoothing (band near body side plane in arm footprint; grooves masked, thumb soft)
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ax, y, z = np.abs(co[:, 0]), co[:, 1], co[:, 2]
xb = np.interp(z, bz_, bx_) + 0.5
r_ = np.interp(z, az_, ar_)
w = ((np.abs(y - ARM_Y) < r_ + SIDE_Y) & (z > 36) & (z < Z_BOT - 0.5) & (np.abs(ax - xb) < SIDE_BAND)).astype(float)
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
for _ in range(3):
    g = np.zeros(n); np.maximum.at(g, ed[:, 0], w[ed[:, 1]]); np.maximum.at(g, ed[:, 1], w[ed[:, 0]]); w = np.maximum(w, g * 0.7)
zb, rb = ARM_R[-1]; cxb = cx_new(zb, rb)
w[(ax > cxb) & (np.abs(y - ARM_Y) < FINGER_DY + 2.5) & (z < zb - rb * 0.55 + FINGER_L + 1.5)] = 0
w[np.sqrt((ax - cxb) ** 2 + (y - (ARM_Y + rb * 0.9)) ** 2 + (z - THUMB_Z) ** 2) < THUMB_R + 1.0] *= 0.3
w[z > Z_BOT - 0.3] = 0


def lap(wv, it, xy_only=False):
    act = np.nonzero(wv > 0)[0]; e2 = ed[(wv[ed[:, 0]] > 0) | (wv[ed[:, 1]] > 0)]
    deg = np.bincount(e2.ravel(), minlength=n).astype(float)
    for _ in range(it):
        s = np.zeros_like(co); np.add.at(s, e2[:, 0], co[e2[:, 1]]); np.add.at(s, e2[:, 1], co[e2[:, 0]])
        d = s[act] / np.maximum(deg[act], 1)[:, None] - co[act]
        if xy_only: d[:, 2] = 0
        co[act] += (0.5 * wv[act])[:, None] * d


lap(w, SEAM_IT)
# 4) body top rounded: xy-only Laplacian ramping up to top face (top face stays flat), cap interior/pockets fixed
t = np.clip((z - TOP_Z0) / (Z_BOT - TOP_Z0), 0, 1)
wt = np.where((z > TOP_Z0) & (z <= Z_BOT + 1e-3), t * t * (3 - 2 * t), 0.0)
wt[np.hypot(co[:, 0], co[:, 1]) < 15] = 0
lap(wt, TOP_IT, xy_only=True)
me.vertices.foreach_set("co", co.ravel()); me.update()

# pockets re-cut crisp
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * POCKET_X, 0, Z_BOT - POCKET_D / 2 + 0.5))
    c = bpy.context.active_object; c.scale = (POCKET, POCKET, POCKET_D + 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    boolean(o, c, 'DIFFERENCE')
P = np.array([v.co[:] for v in o.data.vertices])
print("final", stats(o), "bbox", P.min(0).round(1), P.max(0).round(1))
