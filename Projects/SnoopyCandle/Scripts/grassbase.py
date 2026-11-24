# Optional grass base (green, one print): disc + blades + cookie-cutter pocket = body underside imprint.
# Body sits at z 0 = pocket floor, no guides, glue optional; body/stack unchanged, base is purely an add-on.
# Pocket = Remix below CROP offset out by CLR, floor clamped flat at z 0. Blades clear body via column height map.
# Dia 176 fits A1 mini; centred on body Y span (feet -71.7 .. tail 90.3). Rerun-safe (rebuilds GrassBase).
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, geometry, kdtree

R, CY = 88.0, 9.3
TOP, BOTTOM = 3.0, -5.0          # base top = pocket depth; 5 mm floor under pocket
FILLET, CHAMFER = 1.5, 0.6       # top edge round, bottom edge chamfer (elephant foot)
CLR = 0.3
CROP = 6.0                       # pocket cutter = body below this
BLADE_H = (10.0, 20.0)
BLADE_MIN_H = 7.0                # no blade if less room under body
BLADE_GAP = 2.0                  # blade to body
BLADE_W, BLADE_T = (6.0, 8.0), (2.6, 3.2)
SPACING = 7.0
TIP_A, TIP_B, TIP_H = 1.2, 1.0, 1.2   # rounded tip: dome half width, half thickness, height (user: no sharp spikes)
LEAN = 0.3                       # max tip offset / height (<= ~31 deg at tip, no supports)
RIM_KEEP = 1.8                   # blade tip to disc edge
SEED = 7


def link(me, name):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def drop(o):
    me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)


def apply_bool(target, op, tool=None, coll=None):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.solver = 'MANIFOLD'
    if coll: m.operand_type = 'COLLECTION'; m.collection = coll
    else: m.object = tool
    with bpy.context.temp_override(object=target, active_object=target):
        bpy.ops.object.modifier_apply(modifier="b")


def world_verts(o):
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    M = np.array(o.matrix_world); return v @ M[:3, :3].T + M[:3, 3]


def disc():
    n = 360                       # revolve profile (r, z), bottom + top capped by ngon
    prof = [(R - CHAMFER, BOTTOM), (R, BOTTOM + CHAMFER)]
    prof += [(R - FILLET + FILLET * math.cos(a), TOP - FILLET + FILLET * math.sin(a))
             for a in [i / 6 * math.pi / 2 for i in range(7)]]
    bm = bmesh.new(); rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rings.append([bm.verts.new((r * math.cos(a), CY + r * math.sin(a), z)) for r, z in prof])
    for i in range(n):
        for j in range(len(prof) - 1):
            bm.faces.new((rings[i][j], rings[(i + 1) % n][j], rings[(i + 1) % n][j + 1], rings[i][j + 1]))
    bm.faces.new([r[-1] for r in rings]); bm.faces.new([r[0] for r in reversed(rings)])
    me = bpy.data.meshes.new("GrassBase"); bm.to_mesh(me); bm.free()
    return link(me, "GrassBase")


def cutter():
    src = bpy.data.objects["Remix"]
    me = src.data.copy(); o = link(me, "_cut"); o.matrix_world = src.matrix_world
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:            # keep z -20 .. CROP
        v.co.x *= 400; v.co.y *= 400; v.co.z = CROP if v.co.z > 0 else -20
    boxme = bpy.data.meshes.new("_box"); bm.to_mesh(boxme); bm.free(); box = link(boxme, "_box")
    apply_bool(o, 'INTERSECT', box); drop(box)
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    new = [(v, v.co + v.normal * CLR) for v in bm.verts]
    for v, c in new:
        c.z = max(c.z, 0.0); v.co = c
    bm.to_mesh(me); bm.free()
    return o


def room_map(step=1.0):
    pts = np.vstack([world_verts(bpy.data.objects[n]) for n in ("Remix", "ArmL", "ArmR")])
    x0, y0 = -R - 8, CY - R - 8; n = int((2 * R + 16) / step)
    H = np.full((n, n), 1e3)
    ix = ((pts[:, 0] - x0) / step).astype(int); iy = ((pts[:, 1] - y0) / step).astype(int)
    ok = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n)
    np.minimum.at(H, (ix[ok], iy[ok]), pts[ok, 2])

    def dilate(a, r):
        out = a.copy(); k = int(r / step)
        for dx in range(-k, k + 1):
            for dy in range(-k, k + 1):
                if dx * dx + dy * dy <= k * k:
                    out = np.minimum(out, np.roll(np.roll(a, dx, 0), dy, 1))
        return out
    Hb, Ht = dilate(H, 4.0), dilate(H, 2.5)

    def at(a, x, y):
        i, j = int((x - x0) / step), int((y - y0) / step)
        return a[i, j] if 0 <= i < n and 0 <= j < n else 1e3
    return (lambda x, y: at(Hb, x, y)), (lambda x, y: at(Ht, x, y))


def blade_path(px, py, lx, ly, h, t):
    return px + lx * h * t * t, py + ly * h * t * t, TOP + h * t


def blade_bm(bm, px, py, h, w, th, lx, ly, ang):
    sides, rows, cap = 12, 9, 5
    ca, sa = math.cos(ang), math.sin(ang)
    tc = 1 - TIP_H / h
    rings = []
    for k in range(rows + cap - 1):
        if k < rows:
            q = k / (rows - 1); t, sc = q * tc, 1.0
        else:
            th_c = (k - rows + 1) / cap * math.pi / 2; q = 1.0; t, sc = tc + (1 - tc) * math.sin(th_c), math.cos(th_c)
        cx, cy, z = blade_path(px, py, lx, ly, h, t)
        a = sc * (TIP_A + (w / 2 - TIP_A) * (1 - q) ** 0.75 * (1 + 0.5 * q * (1 - q)))
        b = sc * (TIP_B + (th / 2 - TIP_B) * (1 - q) ** 0.7)
        ring = []
        for s in range(sides):
            u = 2 * math.pi * s / sides
            ex, ey = a * math.cos(u), b * math.sin(u)
            ring.append(bm.verts.new((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca, z)))
        rings.append(ring)
    root = [bm.verts.new((v.co.x, v.co.y, TOP - 1.0)) for v in rings[0]]       # sunk into disc
    for ra, rb in [(root, rings[0])] + list(zip(rings, rings[1:])):
        for s in range(sides):
            bm.faces.new((ra[s], ra[(s + 1) % sides], rb[(s + 1) % sides], rb[s]))
    tip = bm.verts.new(blade_path(px, py, lx, ly, h, 1.0))
    for s in range(sides):
        bm.faces.new((rings[-1][s], rings[-1][(s + 1) % sides], tip))
    bm.faces.new(list(reversed(root)))


def place_blades():
    rnd = random.Random(SEED); room, room_tip = room_map(); kept = []
    for _ in range(40000):
        r = (R - 3.4) * rnd.random() ** 0.3; a = rnd.random() * 2 * math.pi   # rim-biased
        px, py = r * math.cos(a), CY + r * math.sin(a)
        if any((px - q[0]) ** 2 + (py - q[1]) ** 2 < SPACING ** 2 for q in kept): continue
        h = min(rnd.uniform(*BLADE_H), room(px, py) - BLADE_GAP - TOP)
        l = rnd.uniform(0.12, LEAN); da = a + rnd.uniform(-1.1, 1.1); lx, ly = l * math.cos(da), l * math.sin(da)
        while h >= BLADE_MIN_H:
            path = [blade_path(px, py, lx, ly, h, t / 6) for t in range(7)]
            if all(room_tip(x, y) - BLADE_GAP > z and math.hypot(x, y - CY) <= R - RIM_KEEP for x, y, z in path):
                kept.append((px, py, h, rnd.uniform(*BLADE_W), rnd.uniform(*BLADE_T), lx, ly,
                             da + math.pi / 2 + rnd.uniform(-.5, .5)))
                break
            h *= 0.92
    return kept


def retri_flat(ob, z, up, step=6.0):
    # Replace big flat concave ngons by constrained Delaunay tris + grid points. safe_tri pokes them from the centroid,
    # which folds concave ngons over themselves (still manifold, but overlapping sheets; streaks in Bambu).
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
    flat = [f for f in bm.faces if all(abs(v.co.z - z) < 1e-3 for v in f.verts) and (f.normal.z > 0) == up]
    fs = set(flat); bnd = [e for f in flat for e in f.edges if sum(g in fs for g in e.link_faces) == 1]
    bnd = list(set(bnd)); vs = list({v for e in bnd for v in e.verts}); idx = {v: i for i, v in enumerate(vs)}
    pts = [v.co.xy.copy() for v in vs]; cons = [(idx[e.verts[0]], idx[e.verts[1]]) for e in bnd]
    tree = kdtree.KDTree(len(vs))
    for i, v in enumerate(vs): tree.insert((v.co.x, v.co.y, 0), i)
    tree.balance()
    lo = np.array([p for p in pts]).min(0); hi = np.array([p for p in pts]).max(0); row = 0
    y = lo[1]
    while y <= hi[1]:
        x = lo[0] + (step / 2 if row % 2 else 0)
        while x <= hi[0]:
            if tree.find((x, y, 0))[2] > step * 0.45: pts.append(Vector((x, y)))
            x += step
        y += step * 0.866; row += 1
    out, _, tris, orig, _, _ = geometry.delaunay_2d_cdt(pts, cons, [], 0, 1e-6, True)
    a = np.array([pts[i] for i, _ in cons]); b = np.array([pts[j] for _, j in cons])

    def inside(c):
        m = (a[:, 1] > c[1]) != (b[:, 1] > c[1])
        return (np.count_nonzero(c[0] < a[m, 0] + (b[m, 0] - a[m, 0]) * (c[1] - a[m, 1]) / (b[m, 1] - a[m, 1])) % 2) == 1
    keep = [t for t in tris if inside(sum((out[i] for i in t), Vector((0, 0))) / 3)]
    bad = sum(1 for o in orig if not o)
    vmap = {}

    def bv(i):
        if i not in vmap:
            o = orig[i][0]
            vmap[i] = vs[o] if o < len(vs) else bm.verts.new((out[i].x, out[i].y, z))
        return vmap[i]
    bmesh.ops.delete(bm, geom=flat, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    for t in keep:
        p, q, r = (out[i] for i in t)
        ccw = (q - p).cross(r - p) > 0
        bm.faces.new([bv(i) for i in (t if ccw == up else t[::-1])])
    bm.to_mesh(ob.data); nm = sum(1 for e in bm.edges if len(e.link_faces) != 2); bm.free()
    print(f"retri z {z}: {len(flat)} faces -> {len(keep)} tris, boundary {len(bnd)}, new-crossing verts {bad}, nonmanifold {nm}")


old = bpy.data.objects.get("GrassBase")
if old: drop(old)
base = disc(); cut = cutter()
blades = place_blades()
coll = bpy.data.collections.new("_blades"); bpy.context.scene.collection.children.link(coll)
for b in blades:
    bm = bmesh.new(); blade_bm(bm, *b); me = bpy.data.meshes.new("_bl"); bm.to_mesh(me); bm.free()
    coll.objects.link(bpy.data.objects.new("_bl", me))
apply_bool(base, 'UNION', coll=coll)
apply_bool(base, 'DIFFERENCE', cut)
for o in list(coll.objects): drop(o)
bpy.data.collections.remove(coll); drop(cut)

bpy.context.scene.collection.objects.unlink(base); bpy.data.collections["Parts"].objects.link(base)
base.color = (0.16, 0.55, 0.16, 1)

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
for c in sorted(comps, key=len)[:-1]:   # boolean slivers
    bmesh.ops.delete(bm, geom=c, context='VERTS')
bm.to_mesh(base.data); shells = 1
nm = sum(1 for e in bm.edges if len(e.link_faces) != 2)
print(f"GrassBase blades {len(blades)} verts {len(bm.verts)} nonmanifold {nm} shells {shells} vol {bm.calc_volume(signed=True) / 1000:.1f} cm3")
bm.free()

retri_flat(base, TOP, True); retri_flat(base, 0.0, True); retri_flat(base, BOTTOM, False)
