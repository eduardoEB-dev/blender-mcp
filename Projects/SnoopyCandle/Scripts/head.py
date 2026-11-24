# Step 3: head base form (white). Object "Head" in collection "Parts".
# v2: loft of our own superellipse cross-sections along Y; size curves follow measured ref proportions
# (tall round skull dome at back, long rounded snout lower-front, flat underside over neck).
# -> voxel remesh + smooth -> flat top (bowl seat) / flat bottom (collar) -> keyed bowl peg.
# Details (neck socket, ear holes, nose recess, face grooves) = later steps.
import bpy, bmesh, math

P = "Parts"

# Profile table in "ref units": u = mm from snout tip toward back, w = height above head underside.
# (u, w_bot, w_top, half_width) - smoothed by Catmull-Rom; underside dips below 0 then is cut flat.
# v5: loft = snout + forehead only; ends (cap) inside the revolved bulb skull (SKULL below)
TABLE = [(40, 7.5, 82.5, 38.5), (56, 7.5, 89.5, 40.5), (64, 7.0, 96.5, 41.5), (72, 12.0, 106.5, 41.0),
         (80, 24.0, 113.5, 40.0)]
U_TIP, U_TAIL = 3.0, 124.0           # snout tip / loft tail (inside skull)
CAP_P = 2.3                          # cap roundness (>2 = fuller/blunter, bulbous snout)
U_NECK = 108.0                       # neck (spin axis) position along u
U_CAP0 = U_NECK                      # v6: snout full size back to neck axis (no waist at skull front), tail cap after
EXP = 2.4                            # superellipse exponent (>2 = fuller, rounder sections) - snout
EXP_TOP, EXP_BOT = 4.0, 2.4          # forehead: full shoulders up top
# skull = solid of revolution: back-view outline (bulb, from user's red trace) (z, half-width); depth = half-width x KY
BULB = [(140, 24.0), (150, 24.0), (160, 25.5), (168, 28.0), (176, 32.0), (184, 37.0), (194, 43.0), (206, 47.5),
        (216, 48.6), (226, 49.0), (238, 48.3), (250, 46.3), (258, 43.0), (266, 37.0)]


def bulb_r(z):
    zs = [r[0] for r in BULB]
    if z <= zs[0]: return BULB[0][1]
    if z >= zs[-1]: return BULB[-1][1]
    i = max(k for k in range(len(zs) - 1) if zs[k] <= z)
    p0, p1, p2, p3 = BULB[max(i - 1, 0)], BULB[i], BULB[i + 1], BULB[min(i + 2, len(BULB) - 1)]
    t = (z - p1[0]) / (p2[0] - p1[0])
    a, b, c, d = p0[1], p1[1], p2[1], p3[1]
    return 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)


CLOSE_R = 10.0                       # v6: snout->skull blend radius (morphological closing)
SNOUT_INSET, SNOUT_K = 1.5, 8.0      # v6: snout x kept inside bulb back-view outline (inset, smooth-min blend width)


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k / 4


def exps(u):
    t = min(max((u - 60.0) / 30.0, 0.0), 1.0); w = t * t * (3 - 2 * t)   # snout -> skull blend
    return EXP + (EXP_TOP - EXP) * w, EXP + (EXP_BOT - EXP) * w


def catmull(rows, u):
    us = [r[0] for r in rows]
    if u <= us[0]: return rows[0][1:]
    if u >= us[-1]: return rows[-1][1:]
    i = max(k for k in range(len(us) - 1) if us[k] <= u)
    p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, len(rows) - 1)]
    t = (u - p1[0]) / (p2[0] - p1[0])
    return tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
                 for a, b, c, d in zip(p0[1:], p1[1:], p2[1:], p3[1:]))


def section(u):
    """(zc, a, b): center height, half width, half height; caps shrink sections spherically past table ends."""
    wb, wt, a = catmull(TABLE, u)
    k = 1.0
    if u < TABLE[0][0]:
        k = max(0.0, 1 - ((TABLE[0][0] - u) / (TABLE[0][0] - U_TIP)) ** CAP_P) ** (1 / CAP_P)
    elif u > U_CAP0:
        k = max(0.0, 1 - ((u - U_CAP0) / (U_TAIL - U_CAP0)) ** 2) ** 0.5
    zc, b = (wb + wt) / 2, (wt - wb) / 2
    S = HEAD_SCALE
    return zc * S, max(a * k * S, 0.05), max(b * k * S, 0.05)


def boolean(target, cutter, op):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def box(name, x0, x1, y0, y1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o


SKD = [(140, 26.0), (150, 36.0), (160, 44.0), (170, 50.0), (180, 55.0), (190, 58.5), (200, 61.0), (210, 62.0),
       (226, 62.0), (240, 60.5), (250, 58.0), (258, 55.0), (266, 50.0)]   # narrow side-to-side low down, but still deep front-to-back


def sk_depth(z):
    zs = [r[0] for r in SKD]
    if z <= zs[0]: return SKD[0][1]
    if z >= zs[-1]: return SKD[-1][1]
    i = max(k for k in range(len(zs) - 1) if zs[k] <= z)
    p0, p1, p2, p3 = SKD[max(i - 1, 0)], SKD[i], SKD[i + 1], SKD[min(i + 2, len(SKD) - 1)]
    t = (z - p1[0]) / (p2[0] - p1[0])
    a, b, c, d = p0[1], p1[1], p2[1], p3[1]
    return 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)

clear_obj("Head")
# ---- loft: ring per u-step, superellipse sections; world y = SKULL_Y + (u - U_NECK) * S (snout toward -Y) ----
NS, NU = 96, 165
us = [U_TIP + (U_TAIL - U_TIP) * (1 - math.cos(math.pi * i / NU)) / 2 for i in range(NU + 1)]  # denser at caps
bm = bmesh.new()
rings = []
for u in us[1:-1]:
    zc, a, b = section(u)
    et, eb = exps(u)
    ring = []
    for j in range(NS):
        t = 2 * math.pi * j / NS
        c, s = math.cos(t), math.sin(t)
        n = et if s > 0 else eb
        x = a * math.copysign(abs(c) ** (2 / n), c)
        z = zc + b * math.copysign(abs(s) ** (2 / n), s)
        y = SKULL_Y + (u - U_NECK) * HEAD_SCALE
        x = math.copysign(smin(abs(x), bulb_r(HEAD_BOT_Z + z) - SNOUT_INSET, SNOUT_K), x)   # snout grows out of bulb (no side jowls)
        ring.append(bm.verts.new((x, y, HEAD_BOT_Z + z)))
    rings.append(ring)
for r0, r1 in zip(rings, rings[1:]):
    for j in range(NS):
        bm.faces.new((r0[j], r0[(j + 1) % NS], r1[(j + 1) % NS], r1[j]))
for ring, u in ((rings[0], us[0]), (rings[-1], us[-1])):   # pole caps
    zc, _, _ = section(u)
    pole = bm.verts.new((0, SKULL_Y + (u - U_NECK) * HEAD_SCALE, HEAD_BOT_Z + zc))
    for j in range(NS):
        bm.faces.new((ring[j], ring[(j + 1) % NS], pole))
# ---- skull: ellipse sections around neck axis: x half-width = BULB (back view bulb), y half-depth = SKD (side profile kept) ----
NSK = 96
zs_sk = [140.0 + i * 1.0 for i in range(0, 127)] + [267.0]
skr = []
for z in zs_sk[:-1]:
    rx, ry = bulb_r(z), sk_depth(z)
    skr.append([bm.verts.new((rx * math.cos(2 * math.pi * j / NSK), SKULL_Y + ry * math.sin(2 * math.pi * j / NSK), z)) for j in range(NSK)])
for r0, r1 in zip(skr, skr[1:]):
    for j in range(NSK):
        bm.faces.new((r0[j], r0[(j + 1) % NSK], r1[(j + 1) % NSK], r1[j]))
top_pole = bm.verts.new((0, SKULL_Y, zs_sk[-1])); bot_pole = bm.verts.new((0, SKULL_Y, zs_sk[0] - 1))
for j in range(NSK):
    bm.faces.new((skr[-1][j], skr[-1][(j + 1) % NSK], top_pole))
    bm.faces.new((skr[0][(j + 1) % NSK], skr[0][j], bot_pole))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("Head"); bm.to_mesh(me); bm.free()
head = bpy.data.objects.new("Head", me); bpy.context.scene.collection.objects.link(head)

# ---- v6 closing (grow R -> remesh -> shrink R): fills concave snout/skull junction with ~R fillet, convex form kept ----
bpy.context.view_layer.objects.active = head
for step in ("rm", +CLOSE_R, "rm", "sm", -CLOSE_R, "rm"):
    if step == "rm":
        m = head.modifiers.new("m", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.8
    elif step == "sm":
        m = head.modifiers.new("m", 'LAPLACIANSMOOTH'); m.iterations = 5; m.lambda_factor = 1.0; m.use_volume_preserve = True
    else:
        m = head.modifiers.new("m", 'DISPLACE'); m.strength = step; m.mid_level = 0.0; m.direction = 'NORMAL'
    bpy.ops.object.modifier_apply(modifier=m.name)

# ---- neck stub (visible neck above collar): joined, voxel remesh fuses it, smooth fillets into skull ----
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=NECK_R, depth=40, location=(0, SKULL_Y, HEAD_NECK_Z + 12))
neck = bpy.context.active_object
bpy.ops.object.select_all(action='DESELECT'); neck.select_set(True); head.select_set(True)
bpy.context.view_layer.objects.active = head
bpy.ops.object.join()

# ---- soften: voxel remesh + laplacian smooth ----
m = head.modifiers.new("remesh", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.7
s = head.modifiers.new("smooth", 'LAPLACIANSMOOTH'); s.iterations = 25; s.lambda_factor = 1.0; s.use_volume_preserve = True
bpy.context.view_layer.objects.active = head
for n in ("remesh", "smooth"):
    bpy.ops.object.modifier_apply(modifier=n)

# ---- flat top (bowl seat) + flat neck end (sits on collar) ----
boolean(head, box("top", -200, 200, -300, 300, HEAD_TOP_Z, 400), 'DIFFERENCE')
boolean(head, box("bot", -200, 200, -300, 300, -100, HEAD_NECK_Z), 'DIFFERENCE')

# ---- keyed dowel hole in head top (head prints flat-top-down): Ø(dowel+clr) x 10.5, 45° cone ceiling, key notch -Y ----
pr, Y = BOWL_PEG_R, SKULL_Y
hr, hh = pr + PEG_CLR, BOWL_PEG_H + 0.5
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=hr, depth=hh + 1, location=(0, Y, HEAD_TOP_Z - hh / 2 + 0.5))
hole = bpy.context.active_object
bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=hr, radius2=0, depth=hr, location=(0, Y, HEAD_TOP_Z - hh - hr / 2), rotation=(math.pi, 0, 0))
boolean(hole, bpy.context.active_object, 'UNION')
kw, kd = PEG_KEY_W / 2 + PEG_CLR, PEG_KEY_D + PEG_CLR
boolean(hole, box("key", -kw, kw, Y - hr - kd, Y - hr + 1, HEAD_TOP_Z - hh, HEAD_TOP_Z + 1), 'UNION')
boolean(head, hole, 'DIFFERENCE')

# ---- Dowel (separate part): Ø30 x 20 (10 into head + 10 into bowl), 0.8 chamfers, full-length key rib ----
clear_obj("Dowel")
ch = 0.8
prof = [(0, -BOWL_PEG_H), (pr - ch, -BOWL_PEG_H), (pr, -BOWL_PEG_H + ch), (pr, BOWL_PEG_H - ch), (pr - ch, BOWL_PEG_H), (0, BOWL_PEG_H)]
bmd = bmesh.new()
rings = [[bmd.verts.new((r * math.cos(2 * math.pi * i / 96), r * math.sin(2 * math.pi * i / 96), z)) for r, z in prof] for i in range(96)]
for i in range(96):
    A, B = rings[i], rings[(i + 1) % 96]
    for j in range(len(prof) - 1):
        bmd.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
bmesh.ops.remove_doubles(bmd, verts=bmd.verts, dist=1e-4)
bmesh.ops.recalc_face_normals(bmd, faces=bmd.faces)
med = bpy.data.meshes.new("Dowel"); bmd.to_mesh(med); bmd.free()
dowel = bpy.data.objects.new("Dowel", med); bpy.context.scene.collection.objects.link(dowel)
boolean(dowel, box("rib", -PEG_KEY_W / 2, PEG_KEY_W / 2, -pr - PEG_KEY_D, -pr + 1, -BOWL_PEG_H + ch, BOWL_PEG_H - ch), 'UNION')
dowel.location = (0, Y, HEAD_TOP_Z)
link(dowel, P, "white")

# cleanup: bake transforms, merge slivers, fill tiny boolean holes
bpy.ops.object.select_all(action='DESELECT'); head.select_set(True); bpy.context.view_layer.objects.active = head
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(head.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(head.data); bm.free()

link(head, P, "white")
for n in ("L_Skull", "L_Muzzle", "L_Neck"):
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True); o.hide_render = True

bm = bmesh.new(); bm.from_mesh(head.data)
P_ = [v.co for v in head.data.vertices]
top = [v for v in P_ if abs(v.z - HEAD_TOP_Z) < 0.01 and (abs(v.x) > hr + 4 or abs(v.y - Y) > hr + 4)]
print("Head bbox", [round(min(p[i] for p in P_), 1) for i in range(3)], [round(max(p[i] for p in P_), 1) for i in range(3)],
      "faces", len(bm.faces), "non-manifold", sum(1 for e in bm.edges if not e.is_manifold), "vol", round(bm.calc_volume()))
if top:
    print("flat top x", round(min(v.x for v in top), 1), round(max(v.x for v in top), 1), "y", round(min(v.y for v in top), 1), round(max(v.y for v in top), 1))
bm.free()
