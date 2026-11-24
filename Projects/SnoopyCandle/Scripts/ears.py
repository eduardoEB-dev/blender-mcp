# Step 4: ears (black), shape only. Objects "EarR" (+X), "EarL" (mirror) in collection "Parts".
# Teardrop: loft of D-shaped sections along Z (flat inner face on head side, domed outer face),
# size curves = measured ref ear proportions (scaled HEAD_SCALE), own geometry. Keyed pegs = next step.
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

P = "Parts"
S = HEAD_SCALE
# (v, y_center, half_width, thickness) in ref units: v = height above head underside (ear hangs below: v < 0)
EAR = [(20.5, 128.3, 35.0, 20.2), (44.5, 123.5, 33.0, 19.0),
       (66.5, 119.5, 27.0, 15.8)]   # top: one smooth ogive cap (no shoulder)
V_BOT, V_TOP = -17.0, 101.0      # round teardrop bottom (~half-circle off widest row) / narrow rounded top
EAR_X = 47.9                     # inner face = head half-width at skull (Head bbox x)
FLAT = 2.2                       # outer dome exponent (>2 = fuller pillow)
EAR_LIFT = 20.0                  # ears raised: root tucked under bowl, top cut flat just below bowl
EAR_TOP_CLR = 0.3
EAR_X_MIN = 30.0                 # follow head down to here (back-top corner) but don't hood round skull back
EAR_PUSH = 7.0                   # upper ear pushed this far INTO head; exact head shape then carved out (below)
EAR_SPLAY = 0.12                 # hanging part splays outward (mm per mm below release), like Snoopy1 '( )'
Z_RELEASE, Z_BLEND = 202.0, 35.0 # below Z_RELEASE ear stops hugging and hangs straight down (gravity); push fades over Z_BLEND
EAR_CLR = 0.2                    # final ear-to-head clearance (head offset used as cutter)


def catmull(rows, v):
    vs = [r[0] for r in rows]
    if v <= vs[0]: return rows[0][1:]
    if v >= vs[-1]: return rows[-1][1:]
    i = max(k for k in range(len(vs) - 1) if vs[k] <= v)
    p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, len(rows) - 1)]
    t = (v - p1[0]) / (p2[0] - p1[0])
    return tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
                 for a, b, c, d in zip(p0[1:], p1[1:], p2[1:], p3[1:]))


def sec(v):
    yc, hw, th = catmull(EAR, v)
    k = 1.0
    if v < EAR[0][0]:
        k = math.sqrt(max(0.0, 1 - ((EAR[0][0] - v) / (EAR[0][0] - V_BOT)) ** 2))
    elif v > EAR[-1][0]:
        k = math.sqrt(max(0.0, 1 - ((v - EAR[-1][0]) / (V_TOP - EAR[-1][0])) ** 2))
    return yc, max(hw * k, 0.05), max(th * k ** 0.6, 0.3)


def boolean(target, cutter, op):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


for n in ("EarR", "EarL"):
    clear_obj(n)

# ---- head side-surface map: coarse grid of head x (cast from +X), filled below skull, blurred -> smooth bend field ----
_dg = bpy.context.evaluated_depsgraph_get()
_bvh = BVHTree.FromObject(bpy.data.objects["Head"], _dg)
GY0, GZ0, GSTEP, GNY, GNZ = -30.0, 130.0, 2.0, 51, 63          # y -30..70, z 130..254
grid = [[None] * GNZ for _ in range(GNY)]
for i in range(GNY):
    for k in range(GNZ):
        hit = _bvh.ray_cast(Vector((150, GY0 + i * GSTEP, GZ0 + k * GSTEP)), Vector((-1, 0, 0)))
        if hit[0] is not None and hit[0].x > NECK_R + 2:
            grid[i][k] = min(EAR_X, max(EAR_X_MIN, hit[0].x))
for i in range(GNY):
    col = grid[i]
    valid = [k for k in range(GNZ) if col[k] is not None]
    if not valid:
        grid[i] = [EAR_X] * GNZ; continue
    top = valid[-1]
    for k in range(top + 1, GNZ):                               # above head cut: continue inward curve (linear extrapolation)
        slope = col[top] - col[top - 1] if top >= 1 and col[top - 1] is not None else 0.0
        col[k] = max(EAR_X_MIN, col[top] + slope * (k - top))
    for k in range(top, -1, -1):                                # below skull: nearest valid row above (continuity)
        if col[k] is None:
            col[k] = col[k + 1]
for _ in range(5):                                              # box blur (smooth field)
    grid = [[sum(grid[min(max(i + di, 0), GNY - 1)][min(max(k + dk, 0), GNZ - 1)] for di in (-1, 0, 1) for dk in (-1, 0, 1)) / 9
             for k in range(GNZ)] for i in range(GNY)]


# widest head x below the release, per grid column -> hanging ear clears skull bulge (back of head widest lower down)
_kr = int((Z_RELEASE - GZ0) / GSTEP)
hold = [max(grid[i][:_kr + 1]) for i in range(GNY)]
HOLD_ALL = max(hold)                                           # hanging zone: one x across whole ear width (no twist)


def smooth01(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def push(z):
    return EAR_PUSH * smooth01((z - Z_RELEASE) / Z_BLEND)       # 0 (hanging) -> full push (hugging)


def field(y, z):
    fy = min(max((y - GY0) / GSTEP, 0), GNY - 1.001); fz = min(max((z - GZ0) / GSTEP, 0), GNZ - 1.001)
    i, k = int(fy), int(fz); ty, tz = fy - i, fz - k
    f = (grid[i][k] * (1 - ty) + grid[i + 1][k] * ty) * (1 - tz) + (grid[i][k + 1] * (1 - ty) + grid[i + 1][k + 1] * ty) * tz
    return f, hold[i] * (1 - ty) + hold[i + 1] * ty


def head_x(y, z):
    """Ear inner-face target x: hugs head (pushed in, carved) above release; below, vertical at widest head x below."""
    t = smooth01((z - Z_RELEASE) / Z_BLEND)
    f, h = field(y, z)
    f_rel, _ = field(y, max(z, Z_RELEASE))
    base = t * f + (1 - t) * (HOLD_ALL + EAR_SPLAY * max(Z_RELEASE - z, 0.0))
    return base + EAR_CLR - push(z)

NS, NV = 64, 120
vs = [V_BOT + (V_TOP - V_BOT) * (1 - math.cos(math.pi * i / NV)) / 2 for i in range(NV + 1)]
bm = bmesh.new()
rings = []
for v in vs[1:-1]:
    yc, hw, th = sec(v)
    z = HEAD_BOT_Z + v * S + EAR_LIFT
    ring = []
    for j in range(NS):                      # D-section: dome (outer) half + flat inner half
        a = 2 * math.pi * j / NS
        c, s = math.cos(a), math.sin(a)
        y = yc + hw * math.copysign(abs(c) ** (2 / FLAT), c)
        x = EAR_X + ((push(z) + th * abs(s) ** (2 / FLAT)) if s > 0 else 0.0)   # outer half offset by push (even layer) -> shape kept after carve
        ring.append(bm.verts.new((x, SKULL_Y + (y - 108.0) * S, z)))
    rings.append(ring)
for r0, r1 in zip(rings, rings[1:]):
    for j in range(NS):
        bm.faces.new((r0[j], r0[(j + 1) % NS], r1[(j + 1) % NS], r1[j]))
for ring, v in ((rings[0], vs[0]), (rings[-1], vs[-1])):
    yc, _, th = sec(v)
    pole = bm.verts.new((EAR_X + th * 0.3, SKULL_Y + (yc - 108.0) * S, HEAD_BOT_Z + v * S + EAR_LIFT))
    for j in range(NS):
        bm.faces.new((ring[j], ring[(j + 1) % NS], pole))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("EarR"); bm.to_mesh(me); bm.free()
ear = bpy.data.objects.new("EarR", me); bpy.context.scene.collection.objects.link(ear)

m = ear.modifiers.new("remesh", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.5
s = ear.modifiers.new("smooth", 'LAPLACIANSMOOTH'); s.iterations = 6; s.lambda_factor = 1.0; s.use_volume_preserve = True
bpy.context.view_layer.objects.active = ear
for n in ("remesh", "smooth"):
    bpy.ops.object.modifier_apply(modifier=n)
for v in ear.data.vertices:                                     # bend whole ear onto head curvature
    v.co.x -= EAR_X - head_x(v.co.y, v.co.z)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, BOWL_Z - EAR_TOP_CLR + 100))
cut = bpy.context.active_object; cut.scale = (400, 400, 200)
boolean(ear, cut, 'DIFFERENCE')   # flat top under bowl
# carve exact head surface (+ clearance): ear inner face hugs head all the way up to the bowl
hc = bpy.data.objects["Head"].copy(); hc.data = bpy.data.objects["Head"].data.copy(); hc.name = "head_cut"
bpy.context.scene.collection.objects.link(hc)
dm = hc.modifiers.new("grow", 'DISPLACE'); dm.strength = EAR_CLR; dm.mid_level = 0.0; dm.direction = 'NORMAL'
bpy.context.view_layer.objects.active = hc
bpy.ops.object.modifier_apply(modifier="grow")
boolean(ear, hc, 'DIFFERENCE')
bm = bmesh.new(); bm.from_mesh(ear.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
if bm.calc_volume(signed=True) < 0:                             # recalc can guess wrong on thin curved shell -> force outward
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(ear.data); bm.free()

# left ear = mirror across X
earL = ear.copy(); earL.data = ear.data.copy(); earL.name = "EarL"; earL.data.name = "EarL"
bpy.context.scene.collection.objects.link(earL)
bm = bmesh.new(); bm.from_mesh(earL.data)
for v in bm.verts:
    v.co.x = -v.co.x
bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(earL.data); bm.free()

link(ear, P, "black"); link(earL, P, "black")
for n in ("L_EarL", "L_EarR"):
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True); o.hide_render = True

for o in (ear, earL):
    bm = bmesh.new(); bm.from_mesh(o.data)
    Pv = [v.co for v in o.data.vertices]
    print(o.name, [round(min(p[i] for p in Pv), 1) for i in range(3)], [round(max(p[i] for p in Pv), 1) for i in range(3)],
          "nm", sum(1 for e in bm.edges if not e.is_manifold), "signed vol", round(bm.calc_volume(signed=True)))
    bm.free()
