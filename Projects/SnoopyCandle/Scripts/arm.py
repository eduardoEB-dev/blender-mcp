# Remix step 2: arms hang straight down, close to body (refs: Images/Snoopy and Woodstock Candle Figurine.png,
# user's classic side-view drawing: straight arm, rounded mitten, 3 fingers, small thumb bump on back).
# Runs remix.py first (fresh import + head cut), then (both sides, right built + mirrored):
#  1) old arm removed: lofted cutter = everything outside belly line in arm zone + small boxes for hand-bottom leftovers
#  2) new straight arm: ellipse-section loft, round shoulder cap, round mitten, 2 finger grooves, thumb bump
#  -> voxel remesh (fuse) -> seam smoothing (grooves kept crisp).
import bmesh
from mathutils import Matrix
exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\remix.py", encoding="utf-8").read())

FOOT_GAP_Y = -45.0                  # foot is in front of this (gap between foot and hand) -> never cut
BELLY = [(38, 36.0), (50, 33.0), (62, 28.0), (74, 24.0), (86, 20.0), (95, 18.0)]   # body half-width without arm vs z
CUT_Z0, CUT_Z1, CUT_Y1 = 47.0, 90.0, 16.0   # old-arm cutter: above thigh top .. below collar, back edge
CUT_BOXES = [(22, 30, 47, 75, FOOT_GAP_Y + 2, -24.0),   # (|x|, z, y ranges) inner forearm vs belly front (~y -24)
             (43, 70, 34, 47.5, FOOT_GAP_Y + 2, 2.0)]   # hand bottom outside thigh side
THIGH_C, THIGH_R = (30.0, 30.0), 16.0   # thigh top as cylinder along y (|x|, z) -> round top/outer edge
THIGH_BOX = (34, 60, FOOT_GAP_Y + 2, 4, 30, 47.6)   # (|x|, y, z) region trimmed to that cylinder
ARM_R = [(86, 9.0), (72, 10.0), (60, 11.0), (50, 11.5)]   # (z, radius) shoulder -> mitten top (mitten bottom = hemisphere)
ARM_OUT = 1.0                       # arm center outside belly line (mostly embedded = close to body)
ARM_Y = -5.0                        # arm center y (front face ~ y -15)
ARM_FLAT = 0.85                     # section x/y ratio (flattened against body)
THUMB_R, THUMB_Z = 4.2, 49.0        # dewclaw bump on back of mitten
FINGER_DY, FINGER_W, FINGER_D, FINGER_L = 3.8, 1.6, 1.3, 13.0   # groove spacing / width / depth / length
VOXEL = 0.4
SMOOTH_IT = 15                      # seam softening passes
LEDGE_IT = 120                      # extra passes: thigh-top band where old forearm lay (round the cut ledge)


def smooth01(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def belly(z):
    if z <= BELLY[0][0]: return BELLY[0][1]
    if z >= BELLY[-1][0]: return BELLY[-1][1]
    for (z0, a), (z1, b) in zip(BELLY, BELLY[1:]):
        if z0 <= z <= z1:
            return a + (b - a) * (z - z0) / (z1 - z0)


def diff(target, cutter):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def mesh_obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def mirrored(ob):
    c = ob.copy(); c.data = ob.data.copy(); bpy.context.scene.collection.objects.link(c)
    c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); c.data.flip_normals()
    return c


o = bpy.data.objects["Remix"]

# 1) remove old arm (one boolean per cutter; joined overlapping cutters break EXACT)
bm = bmesh.new(); rings = []
for i in range(int((CUT_Z1 - CUT_Z0) / 2) + 1):
    z = CUT_Z0 + 2 * i; xb = belly(z) + 0.5
    rings.append([bm.verts.new(p) for p in ((xb, FOOT_GAP_Y + 2, z), (80, FOOT_GAP_Y + 2, z), (80, CUT_Y1, z), (xb, CUT_Y1, z))])
for r0, r1 in zip(rings, rings[1:]):
    for j in range(4):
        bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
cutR = mesh_obj("ArmCut", bm)
cutL = mirrored(cutR)
diff(o, cutR); diff(o, cutL)
for sx in (-1, 1):
    for x0, x1, z0, z1, y0, y1 in CUT_BOXES:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        cut = bpy.context.active_object; cut.scale = (x1 - x0, y1 - y0, z1 - z0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        diff(o, cut)
for sx in (-1, 1):                                                  # thigh top rounded (old forearm lay on it -> flat ledge)
    x0, x1, y0, y1, z0, z1 = THIGH_BOX
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    cut = bpy.context.active_object; cut.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=THIGH_R, depth=y1 - y0 + 10,
                                        location=(sx * THIGH_C[0], (y0 + y1) / 2, THIGH_C[1]), rotation=(math.pi / 2, 0, 0))
    diff(cut, bpy.context.active_object)
    diff(o, cut)


# 2) new arm (right), mirrored
rows = [(z, belly(z) + ARM_OUT, ARM_Y, r) for z, r in ARM_R]


def at(z):
    for (z0, *a), (z1, *b) in zip(rows, rows[1:]):
        if z1 <= z <= z0:
            t = (z0 - z) / (z0 - z1)
            return [p + (q - p) * t for p, q in zip(a, b)]
    return rows[0][1:] if z > rows[0][0] else rows[-1][1:]


zt, cxt, cyt, rt = rows[0]; zb, cxb, cyb, rb = rows[-1]
zs = [zt + rt * math.cos(math.pi / 2 * i / 10) for i in range(1, 10)]         # round shoulder cap (sinks into body)
zs += [zt - i * 1.0 for i in range(0, int(zt - zb))]
zs += [zb - rb * math.sin(math.pi / 2 * i / 12) for i in range(0, 12)]        # round mitten bottom
bm = bmesh.new(); rings = []
for z in zs:
    if z > zt:
        cx, cy, r = cxt, cyt, rt * math.sqrt(max(0.0, 1 - ((z - zt) / rt) ** 2))
    elif z < zb:
        cx, cy, r = cxb, cyb, rb * math.sqrt(max(0.0, 1 - ((zb - z) / rb) ** 2))
    else:
        cx, cy, r = at(z)
    rings.append([bm.verts.new((cx + ARM_FLAT * r * math.cos(2 * math.pi * j / 48), cy + r * math.sin(2 * math.pi * j / 48), z))
                  for j in range(48)])
for r0, r1 in zip(rings, rings[1:]):
    for j in range(48):
        bm.faces.new((r0[j], r0[(j + 1) % 48], r1[(j + 1) % 48], r1[j]))
top = bm.verts.new((cxt, cyt, zt + rt)); bot = bm.verts.new((cxb, cyb, zb - rb))
for j in range(48):
    bm.faces.new((rings[0][(j + 1) % 48], rings[0][j], top))
    bm.faces.new((rings[-1][j], rings[-1][(j + 1) % 48], bot))
arm = mesh_obj("ArmR", bm)
for dy in (-FINGER_DY, FINGER_DY):                                  # finger grooves, outer face (2 grooves = 3 fingers)
    xs = cxb + ARM_FLAT * rb * math.sqrt(max(0.0, 1 - (dy / rb) ** 2))
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=FINGER_W / 2, depth=FINGER_L,
                                        location=(xs + FINGER_W / 2 - FINGER_D, cyb + dy, zb - rb * 0.55 + FINGER_L / 2))
    diff(arm, bpy.context.active_object)
bpy.ops.mesh.primitive_uv_sphere_add(radius=THUMB_R, location=(cxb, cyb + rb * 0.9, THUMB_Z))   # thumb bump, back
thumb = bpy.context.active_object
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
parts = [arm, thumb]
parts += [mirrored(p_) for p_ in parts]

bpy.ops.object.select_all(action='DESELECT')
for p_ in parts: p_.select_set(True)
o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.join()
m = o.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = VOXEL       # fuse arms into body
bpy.ops.object.modifier_apply(modifier=m.name)

bm = bmesh.new(); bm.from_mesh(o.data)                                             # soften arm/body seam + cut edges
zv = [v for v in bm.verts if 36 < v.co.z < 95 and FOOT_GAP_Y + 3 < v.co.y < CUT_Y1 + 4 and abs(v.co.x) > 16
      and not (abs(v.co.x) > cxb and abs(v.co.y - cyb) < FINGER_DY + 3 and v.co.z < zb + 8)]   # keep finger grooves crisp
for _ in range(SMOOTH_IT):
    bmesh.ops.smooth_vert(bm, verts=zv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
lv = [v for v in zv if 38 < v.co.z < 54 and v.co.y < cyb - rb * 0.6]
for _ in range(LEDGE_IT):
    bmesh.ops.smooth_vert(bm, verts=lv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(o.data); bm.free()

bm = bmesh.new(); bm.from_mesh(o.data)
P = [v.co for v in o.data.vertices]
print("Remix bbox", [round(min(p[i] for p in P), 1) for i in range(3)], [round(max(p[i] for p in P), 1) for i in range(3)],
      "faces", len(bm.faces), "non-manifold", sum(1 for e in bm.edges if not e.is_manifold))
bm.free()
