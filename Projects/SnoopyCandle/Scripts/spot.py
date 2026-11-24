# V3 back spot: large organic black spot on Remix back -> pocket cut into body + separate glue-in inlay "Spot".
# Rerun-safe: Remix restored from hidden Remix_prespot each run.
# Inlay: flat back (print face down, no supports), top = back surface + PROUD (EDGE at rim, ramps over RAMP mm).
# Pocket floor = flat plane (fit to back) so the plug seats flat; depth >= RECESS everywhere.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

g = globals()
CX, CZ = g.get("CX", 0.0), g.get("CZ", 47.0)    # spot centre on back (x, z); user pts x -10..0, z 45..55
RU, RV = g.get("RU", 14.0), g.get("RV", 18.0)    # half-size along plane u (~x) / v (~up)
HARM = g.get("HARM", [(1, -0.05, -math.pi / 2)])   # (k, amp, phase): organic outline
CLR, RECESS, PROUD, EDGE, RAMP = 0.15, 1.5, 1.0, 0.35, 3.0
NR, NA = 24, 180

body = bpy.data.objects["Remix"]
bak = bpy.data.objects.get("Remix_prespot")
if bak is None:
    bak = body.copy(); bak.data = body.data.copy(); bak.name = "Remix_prespot"
    for c in body.users_collection: c.objects.link(bak)
    bak.hide_set(True); bak.hide_render = True
else:
    old = body.data; body.data = bak.data.copy(); bpy.data.meshes.remove(old)
for ob in [o for o in bpy.data.objects if o.name == "Spot" or o.name.startswith("_sp")]:
    bpy.data.meshes.remove(ob.data)
assert body.matrix_world.is_identity
bvh = BVHTree.FromObject(bak, bpy.context.evaluated_depsgraph_get())

# back plane: fit to surface around centre
pts = []
for x in np.arange(CX - RU, CX + RU + 0.1, 2):
    for z in np.arange(CZ - RV, CZ + RV + 0.1, 2):
        h = bvh.ray_cast(Vector((x, 200, z)), Vector((0, -1, 0)))[0]
        if h: pts.append(h)
P = np.array(pts); c0 = P.mean(0)
n = np.linalg.svd(P - c0)[2][2]
if n[1] < 0: n = -n                         # outward = +y (back)
N = Vector(n); U = (Vector((1, 0, 0)) - N * N.x).normalized(); V = N.cross(U)
if V.z < 0: V = -V
O = Vector(c0) + U * (CX - c0[0]); O = O + V * ((CZ - O.z) / V.z)
print("back normal", tuple(round(a, 3) for a in N), "origin", tuple(round(a, 2) for a in O))


def R(th, grow):
    r = 1 + sum(a * math.cos(k * th + p) for k, a, p in HARM)
    return r * RU + grow, r * RV + grow


def height(B):
    h = bvh.ray_cast(B + N * 60, -N)[0]
    return (h - B).dot(N)


def grid(grow):
    """rings[k][j] = (B, h, edge_dist); ring 0 = centre point."""
    rings = []
    for k in range(NR + 1):
        f = k / NR; ring = []
        for j in range(1 if k == 0 else NA):
            th = 2 * math.pi * j / NA; ru, rv = R(th, grow)
            B = O + U * (f * ru * math.cos(th)) + V * (f * rv * math.sin(th))
            ring.append((B, height(B), (1 - f) * min(ru, rv)))
        rings.append(ring)
    return rings


def solid(name, rings, top, bot):
    bm = bmesh.new()
    T = [[bm.verts.new(top(*p)) for p in r] for r in rings]
    Bo = [[bm.verts.new(bot(*p)) for p in r] for r in rings]
    for S, flip in ((T, False), (Bo, True)):
        c = S[0][0]
        for j in range(NA):
            f = (c, S[1][j], S[1][(j + 1) % NA]); bm.faces.new(f[::-1] if flip else f)
        for k in range(1, NR):
            for j in range(NA):
                f = (S[k][j], S[k + 1][j], S[k + 1][(j + 1) % NA], S[k][(j + 1) % NA]); bm.faces.new(f[::-1] if flip else f)
    for j in range(NA):
        bm.faces.new((T[NR][j], Bo[NR][j], Bo[NR][(j + 1) % NA], T[NR][(j + 1) % NA]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


cg = grid(CLR)
floor = min(h for r in cg for _, h, _ in r) - RECESS - CLR
ig = grid(0.0)
cut = solid("_spcut", cg, lambda B, h, d: B + N * (h + 4), lambda B, h, d: B + N * floor)


def ramp(d):
    t = min(1.0, d / RAMP); return EDGE + (PROUD - EDGE) * t * t * (3 - 2 * t)


spot = solid("Spot", ig, lambda B, h, d: B + N * (h + ramp(d)), lambda B, h, d: B + N * (floor + CLR))
hs = [h for r in ig for _, h, _ in r]
print(f"floor {floor:.2f}  pocket depth {min(hs) - floor:.2f}..{max(hs) - floor:.2f}  "
      f"inlay thick {min(hs) + EDGE - floor - CLR:.2f}..{max(hs) + PROUD - floor - CLR:.2f}")

mod = body.modifiers.new("spot", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = cut; mod.solver = "MANIFOLD"
newme = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
body.modifiers.remove(mod)
old = body.data; body.data = newme
if old.users == 0: bpy.data.meshes.remove(old)
bpy.data.meshes.remove(cut.data)

spot.color = (0.05, 0.05, 0.05, 1)
for c in spot.users_collection: c.objects.unlink(spot)
for c in body.users_collection: c.objects.link(spot)


def nm(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); r = sum(1 for e in bm.edges if not e.is_manifold), bm.calc_volume(); bm.free(); return r


print("Remix verts", len(body.data.vertices), "non-manifold", nm(body)[0])
b, v = nm(spot); d = spot.dimensions
print("Spot non-manifold", b, "vol cm3", round(v / 1000, 1), "dims", tuple(round(x, 1) for x in d))
