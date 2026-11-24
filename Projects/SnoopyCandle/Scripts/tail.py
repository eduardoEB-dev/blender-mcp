# Split tail off body (Remix) AT THE JUNCTION -> 'Tail' + square glue key 'GlueKey11' (6x6 pocket each side).
# Junction ring = where tail leaves butt (rear depth map vs per-row butt fit a*x^2+b from |x|>=10). Flat face = plane through
# top junction + mid-side junction (z ZMID; +SINK deeper): upper/side rim = junction ring (seam on crease) -> shallow flat
# socket in body; low root (grazes cleft fill) cut a few mm back on tail underside (bed side, hidden; avoids thin skin).
# tail gets matching boss + flat base (prints standing on it). Cutter = ring (projected along tail axis) extruded along
# tail axis = insertion direction; key along it too. Rerun-safe from hidden Remix_pretail (rerun squash.py -> delete Remix_pretail first).
# Globals: SINK, DIL, DIL_LOW, ZMID, POCKET, POCKET_D
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SINK = globals().get("SINK", 0.2); DIL = globals().get("DIL", 0.2); PRISM = 70.0
DIL_LOW = globals().get("DIL_LOW", 1.0); ZMID = globals().get("ZMID", 12.0)
POCKET = globals().get("POCKET", 6.0); POCKET_D = globals().get("POCKET_D", 5.0); KEY_CLR = 0.15

src = bpy.data.objects["Remix"]; assert src.mode == 'OBJECT'
bak = bpy.data.objects.get("Remix_pretail")
if not bak:
    bak = src.copy(); bak.data = src.data.copy(); bak.name = bak.data.name = "Remix_pretail"
    for c in src.users_collection: c.objects.link(bak)
    bak.hide_set(True); bak.hide_render = True
else:
    old = src.data; src.data = bak.data.copy(); bpy.data.meshes.remove(old)
src.data.name = "Remix"
for n in ("Tail", "GlueKey11"): clear_obj(n)

# ---- PRE-SPLIT underside shaping on src (body+tail still one) -> seam lands inside one smooth surface ----
# 1) centre valley between butt lobes (y PRE_HULL_Y): per-row lower convex hull of underside z(x), |x| <= HULL_RX
# 2) arch across joint: per x column Hermite from body (ARCH_Y[0]) to tail (ARCH_Y[1]) matching values + slopes (old
#    profile peaked at the cut edge -> notch). Both down-only (add material), pure -z, faded at x edges / y start.
def ss(e0, e1, x): t_ = np.clip((x - e0) / (e1 - e0), 0, 1); return t_ * t_ * (3 - 2 * t_)
def blur(M, k=3):
    for _ in range(k):
        P = np.pad(M, 1, mode='edge'); M = (4 * M + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 8
    return M
def field_apply(ob, gx_, gy_, F, wfun):
    b = bmesh.new(); b.from_mesh(ob.data); mx = 0
    for v in b.verts:
        x, y, z = v.co
        if not (gx_[0] < x < gx_[-1] and gy_[0] < y < gy_[-1]) or z > 16 or v.normal.z > -0.15: continue
        fy = (y - gy_[0]) / (gy_[1] - gy_[0]); fx = (x - gx_[0]) / (gx_[1] - gx_[0]); j, i = int(fy), int(fx)
        j = min(j, len(gy_) - 2); i = min(i, len(gx_) - 2); a_, b_ = fx - i, fy - j
        d = (F[j, i] * (1 - a_) + F[j, i + 1] * a_) * (1 - b_) + (F[j + 1, i] * (1 - a_) + F[j + 1, i + 1] * a_) * b_
        d *= ss(0.15, 0.5, -v.normal.z) * wfun(x, y)
        if d < 0: v.co.z += d; mx = max(mx, -d)
    b.to_mesh(ob.data); b.free(); ob.data.update(); return mx
def rays_up(ob):
    b = bmesh.new(); b.from_mesh(ob.data); t_ = BVHTree.FromBMesh(b); b.free()
    return lambda x, y: (lambda h: h[0].z if h[0] else np.nan)(t_.ray_cast(Vector((x, y, -5)), Vector((0, 0, 1))))
def lower_hull(x, z):
    st = []
    for i in range(len(x)):
        while len(st) >= 2 and (x[st[-1]] - x[st[-2]]) * (z[i] - z[st[-2]]) - (z[st[-1]] - z[st[-2]]) * (x[i] - x[st[-2]]) <= 0: st.pop()
        st.append(i)
    return np.interp(x, x[st], z[st])
HULL_RX = globals().get("HULL_RX", 14.0); PRE_HULL_Y = globals().get("PRE_HULL_Y", (20.0, 25.0, 34.0))
ARCH_Y = globals().get("ARCH_Y", (30.0, 42.0)); ARCH_X = globals().get("ARCH_X", (5.0, 7.5))
PRE = globals().get("PRE", False)                            # user reverted pre-split arch (2026-11-01)
RAMP = globals().get("RAMP", False)                          # tried + reverted by user (2026-11-01)
up = rays_up(src); hx = np.arange(-HULL_RX, HULL_RX + 1e-6, 0.5); hy = np.arange(PRE_HULL_Y[0], PRE_HULL_Y[2] + 1e-6, 0.5)
HD = np.zeros((len(hy), len(hx)))
for j, y in enumerate(hy if PRE else []):
    zz = np.array([up(x, y) for x in hx])
    if not np.isnan(zz).any(): HD[j] = np.minimum(lower_hull(hx, zz) - zz, 0) * ss(PRE_HULL_Y[0], PRE_HULL_Y[1], y)
m1 = 0 if not PRE else field_apply(src, hx, hy, blur(HD), lambda x, y: 1 - ss(PRE_HULL_Y[2] - 1.5, PRE_HULL_Y[2], y))
up = rays_up(src); ax_ = np.arange(-ARCH_X[1], ARCH_X[1] + 1e-6, 0.5); ay = np.arange(ARCH_Y[0], ARCH_Y[1] + 1e-6, 0.5)
AD = np.zeros((len(ay), len(ax_)))
for i, x in enumerate(ax_ if (PRE or RAMP) else []):
    z0, z1 = up(x, ARCH_Y[0]), up(x, ARCH_Y[1])
    if np.isnan([z0, z1]).any(): continue
    s0 = up(x, ARCH_Y[0]) - up(x, ARCH_Y[0] - 1); s1 = up(x, ARCH_Y[1] + 1) - up(x, ARCH_Y[1]); L = ARCH_Y[1] - ARCH_Y[0]
    t_ = (ay - ARCH_Y[0]) / L
    h = (2*t_**3 - 3*t_**2 + 1) * z0 + (t_**3 - 2*t_**2 + t_) * s0 * L + (-2*t_**3 + 3*t_**2) * z1 + (t_**3 - t_**2) * s1 * L
    if RAMP: h = z0 + (z1 - z0) * t_                             # straight chord
    zz = np.array([up(x, y) for y in ay]); AD[:, i] = np.where(np.isnan(zz), 0, np.minimum(h - zz, 0))
m2 = 0 if not (PRE or RAMP) else field_apply(src, ax_, ay, blur(AD, 4), lambda x, y: 1 - ss(*ARCH_X, abs(x)))
print(f"pre-split: valley fill {m1:.2f} mm, joint {'ramp' if RAMP else 'arch'} {m2:.2f} mm")


def boolean(target, cut, op):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=m.name)


def box(center, rot, size):
    bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.active_object
    c.matrix_world = Matrix.Translation(center) @ rot @ Matrix.Diagonal((*size, 1)); return c


# ---- junction ring from rear depth map ----
bvh = BVHTree.FromObject(bak, bpy.context.evaluated_depsgraph_get())
xs = np.arange(-16, 16 + 1e-6, 0.5); J = []
for z in np.arange(0.25, 30, 0.5):
    Y = np.array([(lambda h: h[0].y if h[0] else np.nan)(bvh.ray_cast(Vector((x, 150, z)), Vector((0, -1, 0)))) for x in xs])
    side = np.abs(xs) >= 10; c = np.polyfit(xs[side] ** 2, Y[side], 1); ref = c[0] * xs ** 2 + c[1]
    k = np.nonzero((Y > ref + 0.4) & (np.abs(xs) < 10))[0]
    if len(k): J += [(xs[j], ref[j], z) for j in (k.min() - 1, k.max() + 1)]
J = np.array(J); hi = J[np.argmax(J[:, 2])]; mid = J[np.abs(J[:, 2] - ZMID) < 0.3].mean(0)
LOW_PT = globals().get("LOW_PT", None)                       # tried (34.95, 8.62) from user lines: not converged
if LOW_PT: mid = np.array((0.0, LOW_PT[0], LOW_PT[1]))
slope = (hi[1] - mid[1]) / (hi[2] - mid[2])                  # y = hi.y + slope (z - hi.z)
n = Vector((0, 1, -slope)).normalized()                       # plane normal, toward tail
p0 = Vector((0, hi[1], hi[2])) - n * SINK
dev = np.array([(Vector(q) - p0).dot(n) for q in J])          # < 0: ring in front of plane (low root)
# tail axis (insertion dir): centre line of |x|<9 slices y 50-76
co = np.empty(len(bak.data.vertices) * 3); bak.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); cl = []
for y0 in np.arange(50, 77, 2):
    m = (np.abs(co[:, 1] - y0) < 1) & (np.abs(co[:, 0]) < 9) & (co[:, 2] < 30); cl.append((y0, (co[m, 2].min() + co[m, 2].max()) / 2))
cl = np.array(cl); ax = Vector((0, 1, np.polyfit(cl[:, 0], cl[:, 1], 1)[0])).normalized()
u = n.cross(Vector((1, 0, 0))).normalized(); xa = Vector((1, 0, 0))
rot = Matrix((xa, u, n)).transposed().to_4x4()                # local x, y=u (along slope), z=n
print(f"slope {slope:.3f} (face {np.degrees(np.arccos(-n.z)):.0f} deg from down)  ring {len(J)} pts  socket depth max {dev.max():.1f}  ring in front below z {J[dev < 0][:, 2].max() if (dev < 0).any() else 0:.1f}")

# ring projected on plane along ax -> convex hull (2D) dilated
PJ = [Vector(q) - ax * ((Vector(q) - p0).dot(n) / ax.dot(n)) for q in J]
P2 = np.array([((q - p0).dot(xa), (q - p0).dot(u)) for q in PJ])
def hull(p):
    p = p[np.lexsort((p[:, 1], p[:, 0]))]; H = []
    for seq in (p, p[::-1]):
        L = []
        for q in seq:
            while len(L) >= 2 and np.cross(L[-1] - L[-2], q - L[-2]) <= 0: L.pop()
            L.append(q)
        H += L[:-1]
    return np.array(H)
cen = P2.mean(0); P2 = P2 + np.where(dev < 0, DIL_LOW, DIL)[:, None] * (P2 - cen) / np.linalg.norm(P2 - cen, axis=1)[:, None]
# user-drawn lower rim (2026-11-01, +x side; mirrored): green = body cut line, yellow = straight tail cut at bottom tip
USER_RIM = [(2.96, 33.74, 7.68), (3.66, 34.41, 8.09), (4.96, 34.48, 8.43), (6.24, 34.80, 8.70), (7.07, 34.83, 8.81),
            (8.74, 34.93, 9.00), (9.15, 35.30, 9.49), (9.14, 35.51, 9.68), (7.13, 36.43, 10.40), (5.87, 35.95, 9.67),
            (1.17, 35.47, 7.66), (1.75, 35.57, 7.85), (2.44, 34.70, 7.88), (3.05, 34.06, 7.82), (4.08, 34.06, 8.08)]
USER_RIM_ZMAX = globals().get("USER_RIM_ZMAX", 10.5)
UR = [Vector((sx * q[0], q[1], q[2])) for q in USER_RIM for sx in (1, -1)]
UR2 = np.array([((q - ax * ((q - p0).dot(n) / ax.dot(n)) - p0).dot(xa), (q - ax * ((q - p0).dot(n) / ax.dot(n)) - p0).dot(u)) for q in UR])
if globals().get("USE_USER_RIM", False): P2 = np.vstack([P2[~((J[:, 2] < USER_RIM_ZMAX) & (np.abs(J[:, 0]) < 9.5))], UR2])   # tried, not converged

Hp = hull(P2)

def prism(name):
    bm = bmesh.new()
    lo_ = [bm.verts.new(p0 + xa * a + u * b) for a, b in Hp]; hi_ = [bm.verts.new(p0 + xa * a + u * b + ax * PRISM) for a, b in Hp]
    bm.faces.new(lo_[::-1]); bm.faces.new(hi_)
    for i in range(len(Hp)): j = (i + 1) % len(Hp); bm.faces.new((lo_[i], lo_[j], hi_[j], hi_[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

cut = prism("_cut")
tail = src.copy(); tail.data = src.data.copy(); tail.name = tail.data.name = "Tail"
for c in src.users_collection: c.objects.link(tail)
boolean(tail, cut, 'INTERSECT'); boolean(src, cut, 'DIFFERENCE')

# body face = tail base outline: extrude tail base loop forward (-ax) EXT into body + union, re-cut -> no ledge where the
# low root (in front of plane) left the tail base bigger than the body face
EXT = globals().get("EXT", 0.0)                               # 0 = off (face already = base outline)
bm = bmesh.new(); bm.from_mesh(tail.data)
cap = {f for f in bm.faces if f.normal.dot(n) < -0.999 and abs((f.calc_center_median() - p0).dot(n)) < 0.05}
bnd = [e for e in {e for f in cap for e in f.edges} if sum(1 for f in e.link_faces if f in cap) == 1]
nxt = {}
for e in bnd: a_, b_ = e.verts; nxt.setdefault(a_, []).append(b_); nxt.setdefault(b_, []).append(a_)
loop = [bnd[0].verts[0]]; prev = None
while True:
    cur = loop[-1]; nb = [w for w in nxt[cur] if w is not prev]
    if not nb or nb[0] is loop[0]: break
    prev = cur; loop.append(nb[0])
ring = [v.co.copy() for v in loop]; bm.free()
print(f"base loop {len(ring)} / {len(bnd)} boundary edges")
if EXT > 0:
  eb = bmesh.new()
  r0 = [eb.verts.new(q + ax * 1.0) for q in ring]; r1 = [eb.verts.new(q - ax * EXT) for q in ring]
  eb.faces.new(r0); eb.faces.new(r1[::-1])
  for i in range(len(ring)): j = (i + 1) % len(ring); eb.faces.new((r0[i], r1[i], r1[j], r0[j]))
  bmesh.ops.recalc_face_normals(eb, faces=eb.faces[:])
  em = bpy.data.meshes.new("_ext"); eb.to_mesh(em); eb.free()
  ext = bpy.data.objects.new("_ext", em); bpy.context.scene.collection.objects.link(ext)
  boolean(src, ext, 'UNION'); bpy.data.objects.remove(ext, do_unlink=True); bpy.data.meshes.remove(em)
  boolean(src, cut, 'DIFFERENCE')
bpy.data.objects.remove(cut, do_unlink=True)

# base centroid -> key
bm = bmesh.new(); bm.from_mesh(tail.data); A = 0; C = Vector()
for f in bm.faces:
    if f.normal.dot(n) < -0.999 and abs((f.calc_center_median() - p0).dot(n)) < 0.05:
        a = f.calc_area(); A += a; C += f.calc_center_median() * a
bm.free(); C /= A
print(f"base area {A:.0f} mm2 centre {tuple(round(v, 1) for v in C)}")
krot = ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
# key centre: slide C in-plane (x, u) to maximise min wall round pocket on body + tail (centroid sat too low -> broke out)
bv0 = BVHTree.FromObject(bak, bpy.context.evaluated_depsgraph_get())   # uncut outer skin (no joint face)
K3 = krot.to_3x3(); kx, ky, kz = K3.col[0], K3.col[1], K3.col[2]
box_pts = [kx * a_ + ky * b_ + kz * c_ for a_ in (-POCKET / 2, 0, POCKET / 2) for b_ in (-POCKET / 2, 0, POCKET / 2)
           for c_ in np.linspace(-POCKET_D, POCKET_D, 11) if (abs(a_) == POCKET / 2 or abs(b_) == POCKET / 2 or abs(c_) == POCKET_D)]
def wall(c): return min(bv0.find_nearest(c + q)[3] for q in box_pts)
best = max(((wall(C + xa * dx + u * du), dx, du) for dx in np.arange(-1, 1.01, 0.5) for du in np.arange(-6, 2.01, 0.5)), key=lambda t: t[0])
print(f"key: centroid wall {wall(C):.2f} -> moved dx {best[1]:+.1f} du {best[2]:+.1f}, min wall {best[0]:.2f} mm")
C = C + xa * best[1] + u * best[2]
for ob in (src, tail):
    c = box(C, krot, (POCKET, POCKET, 2 * POCKET_D)); boolean(ob, c, 'DIFFERENCE'); bpy.data.objects.remove(c, do_unlink=True)
g = box(C, krot, (POCKET - 2 * KEY_CLR, POCKET - 2 * KEY_CLR, 2 * POCKET_D - 0.2))
bpy.ops.object.select_all(action='DESELECT'); g.select_set(True); bpy.context.view_layer.objects.active = g
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
kc = bpy.data.collections.get("Parts") or src.users_collection[0]
g.name = g.data.name = "GlueKey11"; link(g, kc.name, "black"); g.hide_set(True)
tail["print_up"] = tuple(n)                                   # export: n -> +z (flat base on bed)

for ob in (src, tail):
    b = bmesh.new(); b.from_mesh(ob.data); nm = sum(1 for e in b.edges if not e.is_manifold)
    isl = 0; seen = set()
    for v0 in b.verts:
        if v0.index in seen: continue
        isl += 1; st = [v0]; seen.add(v0.index)
        while st:
            q = st.pop()
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen: seen.add(w.index); st.append(w)
    print(f"{ob.name}: verts {len(b.verts)} pieces {isl} nonmanifold {nm} vol {b.calc_volume(signed=True) / 1000:.2f} cm3"); b.free()

# ---- fair underside root -> bed contact (old tail_v3 hinge left plateau y 46-49 + S-bend to y 60) ----
# per x column: underside z(y) from rays; cubic Hermite from KINK_Y[0] to KINK_Y[1] matching end values + slopes (one-way
# slope change, no S); offset applied to down-facing tail verts (weight by -normal.z), faded at the y ends.
KINK_Y = (42.0, 68.0)
tb = bmesh.new(); tb.from_mesh(tail.data); tbvh = BVHTree.FromBMesh(tb)
gx = np.arange(-8, 8 + 1e-6, 0.5); gy = np.arange(KINK_Y[0] - 1, KINK_Y[1] + 1 + 1e-6, 0.5); D = np.zeros((len(gx), len(gy)))
for i, x in enumerate(gx):
    zz = np.array([(lambda h: h[0].z if h[0] else np.nan)(tbvh.ray_cast(Vector((x, y, -5)), Vector((0, 0, 1)))) for y in gy])
    if np.isnan(zz).any(): continue
    a, b_ = 2, len(gy) - 3                                   # indices of KINK_Y ends
    L = gy[b_] - gy[a]; m0 = (zz[a + 1] - zz[a - 1]) / 1.0 * L; m1 = (zz[b_ + 1] - zz[b_ - 1]) / 1.0 * L
    t_ = np.clip((gy - gy[a]) / L, 0, 1)
    h = (2 * t_**3 - 3 * t_**2 + 1) * zz[a] + (t_**3 - 2 * t_**2 + t_) * m0 + (-2 * t_**3 + 3 * t_**2) * zz[b_] + (t_**3 - t_**2) * m1
    D[i] = np.where((gy > KINK_Y[0]) & (gy < KINK_Y[1]), h - zz, 0)
def ss(e0, e1, x): t_ = np.clip((x - e0) / (e1 - e0), 0, 1); return t_ * t_ * (3 - 2 * t_)
for _ in range(4):                                            # light blur (nearest-cell lookup gave 0.5 mm 'bricks')
    P = np.pad(D, 1, mode='edge'); D = (4 * D + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 8
def bilerp(x, y):
    fx = np.clip((x - gx[0]) / 0.5, 0, len(gx) - 1.001); fy = np.clip((y - gy[0]) / 0.5, 0, len(gy) - 1.001)
    i, j = int(fx), int(fy); u_, v_ = fx - i, fy - j
    return (D[i, j] * (1 - u_) + D[i + 1, j] * u_) * (1 - v_) + (D[i, j + 1] * (1 - u_) + D[i + 1, j + 1] * u_) * v_
mv = 0
for v in tb.verts:
    x, y, z = v.co
    if not (KINK_Y[0] < y < KINK_Y[1] and abs(x) < 8): continue
    w = ss(0.15, 0.6, -v.normal.z) * ss(KINK_Y[0], KINK_Y[0] + 1.0, y) * (1 - ss(KINK_Y[1] - 1.0, KINK_Y[1], y))
    if w > 0: d = w * bilerp(x, y); v.co.z = max(v.co.z + d, 0.0); mv = max(mv, abs(d))
tb.to_mesh(tail.data); tb.free(); tail.data.update()
print(f"underside fair: max move {mv:.2f} mm")

# ---- body: fill centreline valley of underside toward tail (user example: strip ~1-1.3 mm below at x 0, y 29-33) ----
# per y row: lower convex hull of underside z(x) over |x| <= HULL_RX (bridges valley -> rounded across), faded in over
# HULL_Y[0..1], up to HULL_Y[2] (joint face starts ~y 35.5). Down-only; verts near joint move in-plane (stay off tail).
HULL_RX = globals().get("HULL_RX", 14.0); HULL_Y = globals().get("HULL_Y", (20.0, 25.0, 35.2)); HH = 0.5
HULL_POST = globals().get("HULL_POST", True)
dvec = Vector((0, 0, -1)) - n * (-n.z); dvec.normalize()
def ss(e0, e1, x): t_ = np.clip((x - e0) / (e1 - e0), 0, 1); return t_ * t_ * (3 - 2 * t_)
hb = bmesh.new(); hb.from_mesh(src.data); hbv = BVHTree.FromBMesh(hb)
hx = np.arange(-HULL_RX, HULL_RX + 1e-6, HH); hy = np.arange(HULL_Y[0], HULL_Y[2] + 1e-6, HH); HD = np.zeros((len(hy), len(hx)))
def lower_hull(x, z):
    st = []
    for i in range(len(x)):
        while len(st) >= 2 and (x[st[-1]] - x[st[-2]]) * (z[i] - z[st[-2]]) - (z[st[-1]] - z[st[-2]]) * (x[i] - x[st[-2]]) <= 0: st.pop()
        st.append(i)
    return np.interp(x, x[st], z[st])
for j, y in enumerate(hy):
    zz = np.array([(lambda h: h[0].z if h[0] else np.nan)(hbv.ray_cast(Vector((x, y, -5)), Vector((0, 0, 1)))) for x in hx])
    if np.isnan(zz).any(): continue
    HD[j] = np.minimum(lower_hull(hx, zz) - zz, 0) * ss(HULL_Y[0], HULL_Y[1], y)
for _ in range(3):
    P = np.pad(HD, 1, mode='edge'); HD = (4 * HD + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 8
def hlerp(x, y):
    fy = np.clip((y - hy[0]) / HH, 0, len(hy) - 1.001); fx = np.clip((x - hx[0]) / HH, 0, len(hx) - 1.001)
    j, i = int(fy), int(fx); a_, b_ = fx - i, fy - j
    return (HD[j, i] * (1 - a_) + HD[j, i + 1] * a_) * (1 - b_) + (HD[j + 1, i] * (1 - a_) + HD[j + 1, i + 1] * a_) * b_
hm = 0
for v in hb.verts:
    x, y, z = v.co
    if not HULL_POST or abs(x) > HULL_RX or not (HULL_Y[0] < y < HULL_Y[2]) or z > 14 or v.normal.z > -0.15: continue
    d = hlerp(x, y) * ss(0.15, 0.5, -v.normal.z)
    if d >= 0: continue
    k = ss(-3.0, -1.0, (v.co - p0).dot(n))                     # near joint plane -> in-plane move
    mvec = (Vector((0, 0, -1)) * (1 - k) + dvec * (1 / -dvec.z) * k)
    v.co += mvec * (-d); hm = max(hm, -d)
hb.to_mesh(src.data); hb.free(); src.data.update()
print(f"body underside hull fill: max drop {hm:.2f} mm")

# ---- body: fill underside channel in front of joint (old root crease y ~31-35 rose above cut edge = ledge) ----
# per x column: Hermite from body underside at FILL_Y0 (value+slope) to tail base bottom edge, level (slope 0) at the
# cut -> underside runs flat into the joint edge. Verts only move DOWN (add), along in-plane dir (stay on own side of joint plane).
FILL_Y0 = globals().get("FILL_Y0", 29.5); FILL_X = (6.0, 8.0); FILL = globals().get("FILL", True)
dvec = Vector((0, 0, -1)) - n * (-n.z); dvec.normalize()     # -z projected into joint plane
bbm = bmesh.new(); bbm.from_mesh(src.data); bbv = BVHTree.FromBMesh(bbm)
tbm = bmesh.new(); tbm.from_mesh(tail.data); tbv = BVHTree.FromBMesh(tbm)
up = lambda bv, x, y: (lambda h: h[0].z if h[0] else None)(bv.ray_cast(Vector((x, y, -5)), Vector((0, 0, 1))))
cols = {}
for x in np.arange(-FILL_X[1], FILL_X[1] + 1e-6, 0.5):
    ye = next((y for y in np.arange(33, 41, 0.05) if up(tbv, x, y) is not None), None)
    if ye is None: continue
    ze, se = up(tbv, x, ye + 0.1), 0.0
    z0, s0 = up(bbv, x, FILL_Y0), up(bbv, x, FILL_Y0) - up(bbv, x, FILL_Y0 - 1)
    cols[round(x, 1)] = (ye, ze, se, z0, s0)
def fill_target(x, y):
    c = cols.get(round(round(x * 2) / 2, 1))
    if c is None: return None
    ye, ze, se, z0, s0 = c; L = ye - FILL_Y0
    if not (FILL_Y0 < y < ye): return None
    t_ = (y - FILL_Y0) / L
    return (2*t_**3 - 3*t_**2 + 1) * z0 + (t_**3 - 2*t_**2 + t_) * s0 * L + (-2*t_**3 + 3*t_**2) * ze + (t_**3 - t_**2) * se * L
mv = 0
for v in bbm.verts:
    x, y, z = v.co
    if not FILL or abs(x) > FILL_X[1] or not (FILL_Y0 < y < 41) or z > 14 or v.normal.z > -0.15: continue
    T = fill_target(x, y)
    if T is None or T >= z: continue
    w = ss(0.15, 0.5, -v.normal.z) * (1 - ss(*FILL_X, abs(x)))
    s_ = w * (z - T) / -dvec.z; v.co += dvec * s_; mv = max(mv, w * (z - T))
bbm.to_mesh(src.data); bbm.free(); tbm.free(); src.data.update()
print(f"body underside fill: {len(cols)} cols, max drop {mv:.2f} mm")
