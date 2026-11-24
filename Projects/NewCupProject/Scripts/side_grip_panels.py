"""Side grip panels: apply mirror (full cup), cut 2 recessed panels at 3 & 9 o'clock.

Panel = 3mm-deep floor (inner outline) blended to outer wall (outer outline) with an
S-curve ramp -> triangular ramps at lower sides, arch along bottom. 5 ridges left
standing (top 0.1mm below wall, 45deg underside for printing). 45deg chamfer at top.

Cutter is a heightfield in cylinder surface coords (s = arc length at R_OUT, z),
built for -X side, mirrored to +X, one Exact boolean difference.
Angles in deg from front (spigot, -Y) going toward back (+Y).

Run: blender -b <file.blend> --python side_grip_panels.py   (saves in place)
"""
import bpy, bmesh, math
import numpy as np

OBJ = "New_Cup_NoFloats_Half"
CY = 41.91
R_OUT = 41.9
DEPTH = 0.875         # floor depth at the panel top
DEPTH_BOT = 2.0       # floor depth at the panel bottom (linear in between -> ledge at the bottom)
OVER = 0.2            # cutter starts this far outside wall (avoids coplanar faces)

Z_TOP = 106.6         # panel top = just under handle boss (bottom z 106.68); 45deg chamfer down from here
# inner outline (floor edge)
IN_FRONT_TOP, IN_FRONT_SLANT = 51.975, 11.0   # was 49.5, 9.0
IN_BACK_TOP, IN_BACK_SLANT = 146.025, 6.0     # was 148.5 (top width -5%)
IN_BOT_Z, IN_RC = 24.5, 16.0
# outer outline (where wall starts sinking)
OUT_FRONT_TOP, OUT_FRONT_SLANT = 50.475, 4.0  # was 48.0
OUT_BACK_TOP, OUT_BACK_SLANT = 147.525, 3.0   # was 150.0
OUT_BOT_Z, OUT_RC = 21.0, 14.0

RIDGES = 5
RIDGE_W = 2.0         # flat top height
RIDGE_TOP_DEPTH = 0.1 # ridge top below wall
RIDGE_UP_SLOPE = 3.0  # upper flank steepness (dz per depth)... depth per dz

GRID_S, GRID_Z = 0.2, 0.2

# texture: continuous honeycomb on panel floor - raised hex tiles, beveled edges meet in
# V-grooves (the honeycomb lines). clipped by ramp / ridges / top chamfer, no gaps.
TEXTURE = True
HEX_W = 2.6           # cell flat-to-flat width
HEX_H = 0.35          # tile height above floor (groove depth)
HEX_BEVEL = 0.45      # bevel width from cell edge to tile top (groove = 2x this at top)
HEX_POINTY_TOP = True # True: vertical cell sides; False: horizontal cell sides


def S(deg):
    return R_OUT * math.radians(deg)


def outline(front_top, front_slant, back_top, back_slant, bot_z, rc, n=24):
    """closed polygon (s,z): top extended above Z_TOP, slanted sides, filleted bottom corners."""
    zt = Z_TOP + 8
    tf, tb = math.tan(math.radians(front_slant)), math.tan(math.radians(back_slant))
    def fs(z): return S(front_top) + (Z_TOP - z) * tf
    def bs(z): return S(back_top) - (Z_TOP - z) * tb
    P = [np.array(p) for p in [(fs(zt), zt), (fs(bot_z), bot_z), (bs(bot_z), bot_z), (bs(zt), zt)]]
    def fillet(prev, c, nxt):
        a = prev - c; a /= np.linalg.norm(a)
        b = nxt - c; b /= np.linalg.norm(b)
        half = math.acos(np.clip(a @ b, -1, 1)) / 2
        t = rc / math.tan(half)
        ctr = c + (a + b) / np.linalg.norm(a + b) * (rc / math.sin(half))
        p0, p1 = c + a * t, c + b * t
        a0 = math.atan2(*(p0 - ctr)[::-1]); a1 = math.atan2(*(p1 - ctr)[::-1])
        if a1 - a0 > math.pi: a1 -= 2 * math.pi
        if a0 - a1 > math.pi: a1 += 2 * math.pi
        return [ctr + rc * np.array((math.cos(a0 + (a1 - a0) * i / n), math.sin(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pts = [P[0]] + fillet(P[0], P[1], P[2]) + fillet(P[1], P[2], P[3]) + [P[3]]
    return np.array(pts)


def signed_dist(px, poly):
    """+ inside, - outside. px (N,2), poly (M,2) closed implicitly."""
    a = poly; b = np.roll(poly, -1, axis=0)
    ab = b - a
    d2 = np.full(len(px), np.inf); inside = np.zeros(len(px), bool)
    for i in range(len(a)):
        ap = px - a[i]
        t = np.clip((ap @ ab[i]) / (ab[i] @ ab[i]), 0, 1)
        q = a[i] + t[:, None] * ab[i]
        d2 = np.minimum(d2, ((px - q) ** 2).sum(1))
        y0, y1 = a[i][1], b[i][1]
        cond = (y0 > px[:, 1]) != (y1 > px[:, 1])
        xint = a[i][0] + (px[:, 1] - y0) * (b[i][0] - a[i][0]) / (y1 - y0 + 1e-12)
        inside ^= cond & (px[:, 0] < xint)
    d = np.sqrt(d2)
    return np.where(inside, d, -d)


inner = outline(IN_FRONT_TOP, IN_FRONT_SLANT, IN_BACK_TOP, IN_BACK_SLANT, IN_BOT_Z, IN_RC)
outer = outline(OUT_FRONT_TOP, OUT_FRONT_SLANT, OUT_BACK_TOP, OUT_BACK_SLANT, OUT_BOT_Z, OUT_RC)

# grid
s0, s1 = outer[:, 0].min() - 3, outer[:, 0].max() + 3
z0, z1 = OUT_BOT_Z - 3, Z_TOP - 0.1   # stop below boss so cutter slab never touches it
ss = np.arange(s0, s1 + 1e-9, GRID_S); zs = np.arange(z0, z1 + 1e-9, GRID_Z)
SS, ZZ = np.meshgrid(ss, zs)            # rows = z, cols = s
P = np.stack([SS.ravel(), ZZ.ravel()], 1)

d_out = signed_dist(P, outer); d_in = signed_dist(P, inner)
t = np.where(d_in >= 0, 1.0, d_out / np.maximum(d_out - d_in, 1e-6))
t = np.clip(t, 0, 1)
E = t * t * (3 - 2 * t)                 # S-curve ramp
_zt = np.clip((Z_TOP - P[:, 1]) / (Z_TOP - IN_BOT_Z), 0, 1)
E_full = DEPTH + (DEPTH_BOT - DEPTH) * _zt + OVER   # per-point full depth
E = np.minimum(E, np.clip((Z_TOP - P[:, 1]) / E_full, 0, 1))   # 45deg top chamfer

# ridges: evenly spaced between inner bottom and top
e_rt = (RIDGE_TOP_DEPTH + OVER) / E_full
for i in range(1, RIDGES + 1):
    zc = IN_BOT_Z + (Z_TOP - IN_BOT_Z) * i / (RIDGES + 1)
    z = P[:, 1]
    up = np.clip(z - (zc + RIDGE_W / 2), 0, None) * RIDGE_UP_SLOPE / E_full
    dn = np.clip((zc - RIDGE_W / 2) - z, 0, None) / E_full          # 45deg underside
    E = np.minimum(E, e_rt + up + dn)
    print(f"GRIP ridge {i} z={zc:.2f}")

if TEXTURE:
    a = HEX_W / math.sqrt(3)                       # center-to-vertex
    x, y = P[:, 0], P[:, 1]
    if not HEX_POINTY_TOP: x, y = y, x
    # pointy-top axial coords -> cube round -> nearest cell center
    q = (math.sqrt(3) / 3 * x - y / 3) / a
    r = (2 / 3 * y) / a
    cx_, cz_ = q, r; cy_ = -q - r
    rx, ry, rz = np.round(cx_), np.round(cy_), np.round(cz_)
    dx, dy, dz = abs(rx - cx_), abs(ry - cy_), abs(rz - cz_)
    fx = (dx > dy) & (dx > dz); fz = ~fx & (dz >= dy)
    rx = np.where(fx, -ry - rz, rx); rz = np.where(fz, -rx - ry, rz)
    ux = x - a * math.sqrt(3) * (rx + rz / 2); uy = y - a * 1.5 * rz
    # distance to cell edge: edge normals at 0, 60, 120 deg (pointy-top)
    proj = np.maximum.reduce([abs(ux), abs(ux * 0.5 + uy * math.sqrt(3) / 2), abs(-ux * 0.5 + uy * math.sqrt(3) / 2)])
    d_edge = HEX_W / 2 - proj
    tile = np.clip(d_edge / HEX_BEVEL, 0, 1)
    E = np.minimum(E, 1 - (HEX_H / E_full) * tile)
    print(f"GRIP texture honeycomb W={HEX_W} H={HEX_H}")

# handle-pivot ring: keep panel away from it, top edge curves down around it (<=45deg)
BOSS_S, BOSS_Z, BOSS_R = S(90.0), 111.76, 5.08
BOSS_GAP, BOSS_RAMP = 0.3, 3.0
tb = np.clip((np.hypot(P[:, 0] - BOSS_S, P[:, 1] - BOSS_Z) - BOSS_R - BOSS_GAP) / BOSS_RAMP, 0, 1)
E = np.minimum(E, tb * tb * (3 - 2 * tb))

r_bot = (R_OUT + OVER - E * E_full).reshape(SS.shape)
r_top = R_OUT + OVER + 0.5

# build closed heightfield solid
nz, ns = SS.shape
bm = bmesh.new()
def to3(s, z, r):
    th = s / R_OUT
    return (-r * math.sin(th), CY - r * math.cos(th), z)
bot = [[bm.verts.new(to3(SS[j, i], ZZ[j, i], r_bot[j, i])) for i in range(ns)] for j in range(nz)]
top = [[bm.verts.new(to3(SS[j, i], ZZ[j, i], r_top)) for i in range(ns)] for j in range(nz)]
for j in range(nz - 1):
    for i in range(ns - 1):
        bm.faces.new((bot[j][i], bot[j + 1][i], bot[j + 1][i + 1], bot[j][i + 1]))
        bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
border = [(0, i) for i in range(ns)] + [(j, ns - 1) for j in range(1, nz)] + \
         [(nz - 1, i) for i in range(ns - 2, -1, -1)] + [(j, 0) for j in range(nz - 2, 0, -1)]
for k in range(len(border)):
    (ja, ia), (jb, ib) = border[k], border[(k + 1) % len(border)]
    bm.faces.new((bot[ja][ia], bot[jb][ib], top[jb][ib], top[ja][ia]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
# mirror copy for +X side
geom = bmesh.ops.duplicate(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces))
dup_v = [e for e in geom["geom"] if isinstance(e, bmesh.types.BMVert)]
for v in dup_v: v.co.x = -v.co.x
dup_f = [e for e in geom["geom"] if isinstance(e, bmesh.types.BMFace)]
bmesh.ops.reverse_faces(bm, faces=dup_f)
cme = bpy.data.meshes.new("GripCutter"); bm.to_mesh(cme); bm.free()
cutter = bpy.data.objects.new("GripCutter", cme)
bpy.context.scene.collection.objects.link(cutter)

# --- body: object mode, apply mirror
o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')
dg = bpy.context.evaluated_depsgraph_get()
def bake(ob):
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old = ob.data; ob.modifiers.clear(); ob.data = me; me.name = old.name
    bpy.data.meshes.remove(old)
if o.modifiers:
    bake(o)
bm = bmesh.new(); bm.from_mesh(o.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
nm = sum(1 for e in bm.edges if not e.is_manifold)
bm.to_mesh(o.data); bm.free()
print(f"GRIP full cup verts {len(o.data.vertices)} nonmanifold {nm}")

mod = o.modifiers.new("Grip", 'BOOLEAN')
mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cutter
bake(o)
bpy.data.objects.remove(cutter); bpy.data.meshes.remove(cme)

bm = bmesh.new(); bm.from_mesh(o.data)
nm = sum(1 for e in bm.edges if not e.is_manifold)
print(f"GRIP result verts {len(o.data.vertices)} faces {len(o.data.polygons)} nonmanifold {nm}")
bm.free()
bpy.ops.wm.save_mainfile()
print("GRIP saved", bpy.data.filepath)
