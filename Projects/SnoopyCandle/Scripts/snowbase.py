# Optional snow base (one print, white): lumpy snow disc + body pocket (same as GrassBase) + snowball piles on both sides.
# Snow = heightfield capped under the body (mold fit, lifts out). Reuses grassbase.py helpers (retri_flat, apply_bool...). Rerun-safe (rebuilds SnowBase). GrassBase untouched.
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, noise, kdtree
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\grassbase.py", encoding="utf-8").read().split("old = bpy.data.objects.get")[0])

CROP = 40.0                      # trap-check height
RND = 7.0                        # rim round radius (soft snow edge)
MOUND, SCALE = 13.0, 26.0        # rolling drifts (0..MOUND above TOP), user: snow looked flat
AMP, SCALE1 = 1.8, 16.0          # gentle undulation (v3: user wants snow smooth, adds fuzzy skin in Bambu; balls unchanged)
AMP2, SCALE2 = 0.0, 2.6          # crust off
PILE_NOISE = (3.0, 10.0, 0.45)   # v2 snow used only to place balls, so the user-approved piles stay put
CAP_ERODE, CAP_CLR = 1.0, 0.4    # snow cap = lowest body surface in column (eroded), minus clearance
DRIFTS = []                      # (xy, ext, h) snow mounds under ball piles, set after piles are placed
BALL_R = (9.5, 12.5)
BALL_GAP = 2.0                   # ball to body/arms
SINK = 0.3                       # ball sunk into snow (fraction of r)
PILES = {-1: (2, 0), 1: (5, 2)}  # side: (bottom, top) balls; user photo: 1-2 balls left, pile right
SEED = 11
OFF = Vector((37.1, -5.3, 9.9))


def cap_map(step=0.5):
    # per column: lowest body/arm surface z (ray up from below). Snow stays under it (minus clearance), so the body
    # nests in the snow like a mold yet lifts straight out (nothing above any body point). No body = no cap.
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    for nm in ("Remix", "ArmL", "ArmR"):
        o = bpy.data.objects[nm]; me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bvh = BVHTree.FromBMesh(bm); bm.free()
    x0, y0 = -R - 2, CY - R - 2; n = int((2 * R + 4) / step) + 1
    C = np.full((n, n), 1e3); up = Vector((0, 0, 1))
    for i in range(n):
        for j in range(n):
            h = bvh.ray_cast(Vector((x0 + i * step, y0 + j * step, -1)), up, 200)
            if h[0] is not None: C[i, j] = h[0].z
    out = C.copy(); k = max(1, int(round(CAP_ERODE / step)))
    for dx in range(-k, k + 1):
        for dy in range(-k, k + 1):
            if dx * dx + dy * dy <= k * k: out = np.minimum(out, np.roll(np.roll(C, dx, 0), dy, 1))
    return np.minimum(out, 80.0) - CAP_CLR, x0, y0, step, n


CAP = cap_map()


def cap_at(x, y):                 # bilinear (nearest-cell gave stair-stepped pocket walls)
    C, x0, y0, s, n = CAP; u, v = (x - x0) / s, (y - y0) / s; i, j = int(u), int(v)
    if not (0 <= i < n - 1 and 0 <= j < n - 1): return 1e3
    fu, fv = u - i, v - j
    return (C[i, j] * (1 - fu) + C[i + 1, j] * fu) * (1 - fv) + (C[i, j + 1] * (1 - fu) + C[i + 1, j + 1] * fu) * fv


def soft_min(a, b, k=0.6):
    h = min(max(0.5 + 0.5 * (b - a) / k, 0.0), 1.0)
    return b + (a - b) * h - k * h * (1 - h)


def snow_h(x, y):
    p = Vector((x, y, 0))
    m = min(max(0.5 + 1.1 * noise.noise(p / SCALE + OFF), 0.0), 1.0); m = m * m * (3 - 2 * m)
    h = MOUND * m + AMP * noise.noise(p / SCALE1 - OFF) + AMP2 * noise.noise(p / SCALE2 + 2 * OFF)
    for c, ext, dh in DRIFTS:
        q = (p.xy - c).length / ext
        if q < 1: h = max(h, h * (1 - (1 - q * q) ** 2) + (dh + 0.3 * h) * (1 - q * q) ** 2)
    return soft_min(h, cap_at(x, y) - TOP)


def snow_disc():
    n, step = 900, 0.6
    prof = []                      # (r, zbase, noise weight)
    r = 1.0
    while r < R - RND:
        prof.append((r, TOP, 1.0)); r += step
    for i in range(1, 9):
        t = i / 8 * math.pi / 2
        prof.append((R - RND + RND * math.sin(t), TOP - RND + RND * math.cos(t), math.cos(t)))
    prof += [(R, BOTTOM + CHAMFER, 0.0), (R - CHAMFER, BOTTOM, 0.0)]
    bm = bmesh.new(); rings = []
    for i in range(n):
        a = 2 * math.pi * i / n; ca, sa = math.cos(a), math.sin(a)
        ring = []
        for r, z, w in prof:
            x, y = r * ca, CY + r * sa
            ring.append(bm.verts.new((x, y, z + w * snow_h(x, y))))
        rings.append(ring)
    m = len(prof)
    for i in range(n):
        for j in range(m - 1):
            bm.faces.new((rings[i][j], rings[(i + 1) % n][j], rings[(i + 1) % n][j + 1], rings[i][j + 1]))
    c = bm.verts.new((0, CY, TOP + snow_h(0, CY)))
    for i in range(n):
        bm.faces.new((c, rings[i][0], rings[(i + 1) % n][0]))
    bm.faces.new([rg[-1] for rg in reversed(rings)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    me = bpy.data.meshes.new("SnowBase"); bm.to_mesh(me); bm.free()
    return link(me, "SnowBase")


def body_tree():
    pts = np.vstack([world_verts(bpy.data.objects[nm]) for nm in ("Remix", "ArmL", "ArmR")])
    t = kdtree.KDTree(len(pts))
    for i, p in enumerate(pts): t.insert(p, i)
    t.balance(); return t


def free(c, r, tree, balls, k):
    if tree.find(c)[2] < r + BALL_GAP: return False
    if math.hypot(c.x, c.y - CY) > R - RND - r * 0.4: return False
    return all((c - b[0]).length >= k * (r + b[1]) for b in balls)


def ground_z(x, y, r):
    return TOP + snow_h(x, y) + r * (1 - SINK)


def pile(side, tree, rnd, balls, nb, nt):
    # anchor = beside the hip (y ~25), pushed out to the first free spot; pack 5 bottom balls toward it, 2 on top
    A = None
    for x in np.arange(55, 86, 1.0):
        c = Vector((side * x, 25, ground_z(side * x, 25, 11)))
        if free(c, 11, tree, [], 0): A = c; break
    assert A is not None, "no room for pile"
    bottom = []
    for _ in range(nb):
        cand = None
        for _ in range(4000):
            r = rnd.uniform(*BALL_R)
            x, y = A.x + rnd.uniform(-34, 34), A.y + rnd.uniform(-34, 34)
            c = Vector((x, y, ground_z(x, y, r)))
            if not free(c, r, tree, balls + bottom, 0.97): continue
            d = (c.xy - A.xy).length
            if cand is None or d < cand[2]: cand = (c, r, d)
        if cand: bottom.append((cand[0], cand[1]))
    top = []
    for _ in range(nt):
        cand = None
        n = len(bottom)
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n + 1):
                    sup = [bottom[i], bottom[j]] + ([bottom[k]] if k < n else [])
                    if any((a[0].xy - b[0].xy).length > 1.25 * (a[1] + b[1]) for a in sup for b in sup): continue
                    xy = sum((s[0].xy for s in sup), Vector((0, 0))) / len(sup)
                    r = rnd.uniform(BALL_R[0], BALL_R[1] - 0.5)
                    z = max(s[0].z + math.sqrt(max((0.85 * (r + s[1])) ** 2 - (xy - s[0].xy).length_squared, 0)) for s in sup)
                    c = Vector((xy.x, xy.y, z))
                    if not free(c, r, tree, balls + top, 0.97): continue
                    if any((c - s[0]).length < 0.8 * (r + s[1]) for s in bottom): continue
                    score = (len(sup) == 3) * 100 - z
                    if cand is None or score > cand[2]: cand = (c, r, score)
        if cand: top.append((cand[0], cand[1]))
    return bottom, top


def ball_mesh(c, r, seed):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=r)
    o = Vector((seed * 3.1, seed * 1.7, seed * 5.3))
    for v in bm.verts:
        d = v.co.normalized()
        v.co = c + d * (r + 0.35 * noise.noise(d * 2.2 + o) + 0.15 * noise.noise(d * 7 - o))
    me = bpy.data.meshes.new("_ball"); bm.to_mesh(me); bm.free(); return me


def drift(bottom):
    # snow mound under the pile (part of the heightfield): fills gaps between bottom balls, buries their undersides
    xy = sum((b[0].xy for b in bottom), Vector((0, 0))) / len(bottom)
    ext = max((b[0].xy - xy).length + b[1] for b in bottom) * 1.15
    return xy, ext, max(b[0].z for b in bottom) - TOP - min(b[1] for b in bottom) * 0.35



old = bpy.data.objects.get("SnowBase")
if old: drop(old)
tree = body_tree(); rnd = random.Random(SEED); balls = []
_smooth = (AMP, SCALE1, AMP2); AMP, SCALE1, AMP2 = PILE_NOISE
coll = bpy.data.collections.new("_balls"); bpy.context.scene.collection.children.link(coll)
for side, (nb, nt) in PILES.items():
    bot, top = pile(side, tree, rnd, balls, nb, nt)
    balls += bot + top
    print(f"pile {side}: {len(bot)} bottom, {len(top)} top: " + ", ".join(f"({c.x:.0f},{c.y:.0f},{c.z:.0f}) r{r:.1f}" for c, r in bot + top))
    DRIFTS.append(drift(bot))
AMP, SCALE1, AMP2 = _smooth
base = snow_disc()
for i, (c, r) in enumerate(balls):
    coll.objects.link(bpy.data.objects.new("_ball", ball_mesh(c, r, i)))
apply_bool(base, 'UNION', coll=coll)
for o in list(coll.objects): drop(o)
bpy.data.collections.remove(coll)
bpy.context.scene.collection.objects.unlink(base); bpy.data.collections["Parts"].objects.link(base)
base.color = (0.85, 0.9, 0.97, 1)

bm = bmesh.new(); bm.from_mesh(base.data)
seen, comps = set(), []
for v in bm.verts:
    if v.index in seen: continue
    comp, st = [v], [v]; seen.add(v.index)
    while st:
        for e in st.pop().link_edges:
            for w in e.verts:
                if w.index not in seen: seen.add(w.index); st.append(w); comp.append(w)
    comps.append(comp)
for c in sorted(comps, key=len)[:-1]:
    bmesh.ops.delete(bm, geom=c, context='VERTS')
bm.to_mesh(base.data)
nm = sum(1 for e in bm.edges if len(e.link_faces) != 2)
bm.normal_update()
ov = sum(f.calc_area() for f in bm.faces if f.normal.z < -0.72 and f.calc_center_median().z > BOTTOM + 0.5)
print(f"SnowBase comps {len(comps)} verts {len(bm.verts)} nonmanifold {nm} vol {bm.calc_volume(signed=True) / 1000:.1f} cm3 "
      f"overhang>44deg {ov:.0f} mm2 zmax {max(v.co.z for v in bm.verts):.1f}")
bm.free()
retri_flat(base, BOTTOM, False)
gb = bpy.data.objects.get("GrassBase")
if gb: gb.hide_set(True); gb.hide_viewport = True; gb.hide_render = True

# lift-out check: snow directly above any body/arm surface point (below CROP) would trap the body
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(base, dg)
trap = []
for nm in ("Remix", "ArmL", "ArmR"):
    for p in world_verts(bpy.data.objects[nm]):
        if p[2] < CROP:
            h = bvh.ray_cast(Vector(p) + Vector((0, 0, 0.05)), Vector((0, 0, 1)), 60)
            if h[0] is not None: trap.append((round(p[0]), round(p[1]), round(p[2], 1), round(h[0].z, 1)))
print(f"trap points {len(trap)}", trap[:15])
