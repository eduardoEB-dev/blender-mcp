# V3 foot-sole toe lines: 4 strokes per sole -> groove cut into Remix + separate black glue-in inlays.
# Rerun-safe: Remix restored from hidden Remix_prelines each run. Left foot built, right = mirror x.
# Inlay: flat bottom (print face down), top follows sole + PROUD dome. Groove floor = flat plane per stroke.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

g = globals()
W = g.get("W", 4.0)              # stroke width
CLR = g.get("CLR", 0.15)         # groove clearance per side + back gap
RECESS = g.get("RECESS", 1.5)    # min inlay depth into sole
PROUD = g.get("PROUD", 1.0)      # inlay crown above sole
EDGE = 0.35                      # inlay edge height above sole (dome PROUD..EDGE)
CX, CZ = g.get("CX", -35.0), g.get("CZ", 27.0)   # left sole centre (x, z)
# (u centre, v start, v end, bow) in sole plane, u = +x side, v = up; bow > 0 = outward
STROKES = g.get("STROKES", [(-12.0, -10.0, 12.0, 1.4), (-4.0, -14.0, 15.0, 0.6),
                            (4.0, -14.0, 15.0, 0.6), (12.0, -10.0, 12.0, 1.4)])
NT, NS = 64, 9

body = bpy.data.objects["Remix"]
bak = bpy.data.objects.get("Remix_prelines")
if bak is None:
    bak = body.copy(); bak.data = body.data.copy(); bak.name = "Remix_prelines"
    for c in body.users_collection: c.objects.link(bak)
    bak.hide_set(True); bak.hide_render = True
else:
    old = body.data; body.data = bak.data.copy(); bpy.data.meshes.remove(old)
for ob in [o for o in bpy.data.objects if o.name.startswith(("PawLine", "_pl"))]:
    bpy.data.meshes.remove(ob.data)

dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(bak, dg)          # world == local for Remix (identity matrix)
assert body.matrix_world.is_identity


def hit(p, d):
    h = bvh.ray_cast(p, d)
    return h[0]


# sole plane (left foot): fit to front surface
pts = []
for x in np.arange(CX - 15, CX + 15.1, 1.5):
    for z in np.arange(CZ - 17, CZ + 17.1, 1.5):
        h = hit(Vector((x, -150, z)), Vector((0, 1, 0)))
        if h: pts.append(h)
P = np.array(pts); c0 = P.mean(0)
n = np.linalg.svd(P - c0)[2][2]
if n[1] > 0: n = -n                         # outward = -y
N = Vector(n); U = (Vector((1, 0, 0)) - N * N.x).normalized(); V = N.cross(U)
if V.z < 0: V = -V
O = Vector(c0) + U * (CX - c0[0])
O = O + V * ((CZ - O.z) / V.z)
print("sole normal", tuple(round(a, 3) for a in N), "origin", tuple(round(a, 2) for a in O))


def height(B):
    h = hit(B + N * 30, -N)
    return (h - B).dot(N)


def stroke(u0, v0, v1, bow, widen, cutter):
    side = 1 if u0 > 0 else -1 if u0 < 0 else 0
    L = v1 - v0
    ts = [0.5 * (1 - math.cos(math.pi * i / (NT - 1))) for i in range(NT)]  # dense at tips
    def cen(t): return Vector((u0 + side * bow * math.sin(math.pi * t), v0 - widen + (L + 2 * widen) * t))
    secs = []
    for t in ts:
        c = cen(t); tg = (cen(min(t + 1e-3, 1)) - cen(max(t - 1e-3, 0))).normalized()
        nr = Vector((tg.y, -tg.x)); w = W / 2 * math.sin(math.pi * t) ** 0.5 + (widen if 0 < t < 1 else 0)
        row = []
        for j in range(NS):
            s = -1 + 2 * j / (NS - 1); p = c + nr * (s * w)
            B = O + U * p.x + V * p.y
            row.append((B, height(B), s))
        secs.append(row)
    return secs


def solid(name, rings_top_bot):
    bm = bmesh.new()
    rings = []
    for top, bot in rings_top_bot:
        rings.append([bm.verts.new(p) for p in top] + [bm.verts.new(p) for p in reversed(bot)])
    m = len(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(m):
            bm.faces.new((a[k], a[(k + 1) % m], b[(k + 1) % m], b[k]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def mirror(ob):
    me = ob.data
    for v in me.vertices: v.co.x = -v.co.x
    me.flip_normals(); me.update()


cutters, inlays = [], []
for i, (u0, v0, v1, bow) in enumerate(STROKES, 1):
    cs = stroke(u0, v0, v1, bow, CLR, True)
    floor = min(h for row in cs for _, h, _ in row) - RECESS - CLR
    ins = stroke(u0, v0, v1, bow, 0.0, False)
    cut = solid(f"_plc{i}", [([B + N * (h + 3) for B, h, s in row], [B + N * floor for B, h, s in row]) for row in cs])
    inl = solid(f"PawLineL{i}", [([B + N * (h + EDGE + (PROUD - EDGE) * math.sqrt(max(0, 1 - s * s))) for B, h, s in row],
                                  [B + N * (floor + CLR) for B, h, s in row]) for row in ins])
    print(f"stroke {i}: floor {floor:.2f}  inlay thick {max(h for r in ins for _, h, _ in r) + PROUD - floor - CLR:.2f}"
          f"..{min(h for r in ins for _, h, _ in r) + EDGE - floor - CLR:.2f}")
    cutters.append(cut); inlays.append(inl)
    for src, lst, nm in [(cut, cutters, f"_plcR{i}"), (inl, inlays, f"PawLineR{i}")]:
        dup = src.copy(); dup.data = src.data.copy(); dup.name = nm
        bpy.context.scene.collection.objects.link(dup); mirror(dup); lst.append(dup)

# one cutter object -> difference
bm = bmesh.new()
for c in cutters: bm.from_mesh(c.data)
me = bpy.data.meshes.new("_plcut"); bm.to_mesh(me); bm.free()
cut = bpy.data.objects.new("_plcut", me); bpy.context.scene.collection.objects.link(cut)
mod = body.modifiers.new("lines", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = cut; mod.solver = "MANIFOLD"
dg = bpy.context.evaluated_depsgraph_get()
newme = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
body.modifiers.remove(mod)
old = body.data; body.data = newme
if old.users == 0: bpy.data.meshes.remove(old)
for c in cutters + [cut]: bpy.data.meshes.remove(c.data)

blk = bpy.data.materials.get("Black")
cols = body.users_collection
for ob in inlays:
    ob.color = (0.05, 0.05, 0.05, 1)
    if blk: ob.data.materials.append(blk)
    for c in ob.users_collection: c.objects.unlink(ob)
    for c in cols: c.objects.link(ob)


def manifold(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bad = sum(1 for e in bm.edges if not e.is_manifold); bm.free(); return bad


print("Remix verts", len(body.data.vertices), "non-manifold", manifold(body))
for ob in inlays:
    xs = [v.co for v in ob.data.vertices]
    print(ob.name, "nm", manifold(ob), "vol", round(ob.data.calc_volume() if hasattr(ob.data, "calc_volume") else 0, 1),
          "x", round(min(p.x for p in xs), 1), round(max(p.x for p in xs), 1), "z", round(min(p.z for p in xs), 1), round(max(p.z for p in xs), 1))
