# Middle cloud for Cat In Hat balloon (run inside Blender after base_cloud.py).
# Sits on base cloud X1 nub (socket), wraps brim back edge (glue groove), carries X2 nub for top cloud.
# Re-runnable: rebuilds MidCloud.
import bpy, bmesh, math, random
from mathutils import Vector

exec(open(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Scripts\cloud_lib.py", encoding="utf-8").read())
SEED = 11
GROOVE = 3.2                       # brim edge depth into cloud (1/8 in)
DR = BRIM_D / 2 - 58.5             # radial shift vs original 117 brim (puff radii below tuned for it)
X2_XY = Vector((-2.0, 68.0 + DR))  # X2 nub (top cloud) position
SOCKET_EXTRA = 0.5                 # socket deeper than nub

random.seed(SEED)
wipe("MidCloud")
base = bpy.data.objects["BaseCloud"]
X1_XY = Vector(base["x1"][:2]); x1_top = base["x1"][2]   # set by base_cloud.py
bm = bmesh.new()

def puff(x, y, z, r):
    billow(bm, x, y, z, r)

def polar(R, deg):
    a = math.radians(deg); return R * math.cos(a), R * math.sin(a)

# neck down onto base mound (hides X1 socket)
for dx, dy, dz, r in ((0, 1, -6, 10), (-1, 3, 2, 11.5), (6, 4, -2, 8), (-6, 3, 0, 8)):
    puff(X1_XY.x + dx, X1_XY.y + dy, x1_top + dz, r)
# column neck -> main body: gently curved, bowed back (+Y, away from couch), lumpy outline.
# Own RNG -> global random sequence (rest of cloud) unchanged.
COL_BOW = 6.0                      # back bow at mid-height (mound below already sweeps back)
crng = random.Random(5)
c0 = Vector((X1_XY.x, X1_XY.y + 2, x1_top + 2))
c2 = Vector((*polar(63 + DR, math.degrees(math.atan2(X1_XY.y, X1_XY.x))), 95))
c1 = (c0 + c2) / 2 + Vector((0, COL_BOW, -2))
N = 9
for k in range(1, N + 1):
    t = k / N
    p = (1 - t) ** 2 * c0 + 2 * (1 - t) * t * c1 + t * t * c2
    tan = (2 * (1 - t) * (c1 - c0) + 2 * t * (c2 - c1)).normalized()
    side = tan.cross(Vector((0, 0, 1))).normalized(); back = side.cross(tan).normalized()
    if back.y < 0: back = -back
    r = 12.0 + 2.0 * math.sin(math.pi * t) + (0.8 if k % 2 else -0.6)   # fuller mid -> convex outline
    puff(p.x, p.y, p.z, r)
    for s, w in ((1, 0.8), (-1, 0.8), (0, 1.0)):    # side + back lumps break up the tube outline
        d = (side * s * 0.75 + back * w * (0.6 if s else 0.8)).normalized() * r * crng.uniform(0.45, 0.6)
        puff(p.x + d.x, p.y + d.y, p.z + d.z + crng.uniform(-2, 2), r * crng.uniform(0.6, 0.72))
# ledge under brim back edge
for deg in (72, 81, 90, 99, 108):
    x, y = polar(54 + DR + random.uniform(-1, 1), deg)
    puff(x, y, brim_top_z(54 + DR) - BRIM_T - 7 + random.uniform(-1.5, 1), random.uniform(9, 10.5))   # top cut to plate underside
# main body behind brim edge
for deg in (62, 80, 98, 116):                      # few dominant masses (uneven size/height)
    x, y = polar(65 + DR + random.uniform(-3, 3), deg + random.uniform(-6, 6))
    puff(x, y, random.uniform(88, 100), random.uniform(14, 18))
for deg in (70, 90, 108):                          # medium billows on upper/outer side
    x, y = polar(72 + DR + random.uniform(-3, 3), deg + random.uniform(-8, 8))
    puff(x, y, random.uniform(98, 108), random.uniform(9, 12))
# upper lip over brim: v1 (dome rim) height -> X2 hump + top cloud unchanged; flat brim (rim 7.6 higher) still wrapped
for deg in range(66, 116, 12):
    x, y = polar(58 + DR + random.uniform(-1, 1), deg)
    puff(x, y, BRIM_RIM_Z_V1 + 5 + random.uniform(-1, 1), random.uniform(7.5, 9))
# hump carrying X2
puff(X2_XY.x, X2_XY.y, 110, 11)
puff(X2_XY.x + 7, X2_XY.y + 3, 106, 9.5)
# texture
for k in range(45):          # fewer, broader (every 3rd; same draws)
    x, y = polar(random.uniform(60, 72) + DR, random.uniform(55, 125))
    zz, rr = random.uniform(80, 112), random.uniform(7, 9)
    if k % 3 == 0: puff(x, y, zz, rr * 1.25)
# X2 pedestal: full puff centered under the nub (like base mound's top layer under X1) so the hump
# doesn't fall away under the nub base. Added last -> earlier puffs/random draws unchanged.
puff(X2_XY.x, X2_XY.y, 117, 12.5)

me = bpy.data.meshes.new("MidCloud"); bm.to_mesh(me); bm.free()
mid = bpy.data.objects.new("MidCloud", me); coll("Clouds").objects.link(mid)
remesh(mid)
cumulus_finish(mid)
ref = coll("Ref")

# seat on base cloud: conform to its surface (hidden seam)
boolean(mid, base, 'DIFFERENCE')
# X1 socket (nub + clearance, a bit deeper)
sock = dnub("_sock", X1_XY, x1_top - NUB_H - 2, NUB_H + 2 + SOCKET_EXTRA, grow=CLR)
boolean(mid, sock, 'DIFFERENCE'); wipe("_sock")
# brim groove: thin plate brim + clearance cut out; cloud over the rim limited to GROOVE inward
brim = lean(revolve("_brim", brim_prof(CLR), ref))
boolean(mid, brim, 'DIFFERENCE')
rl = BRIM_D / 2 - GROOVE
lip = lean(cyl("_lip", rl, rl, 200, brim_top_z(rl) - (0.0 if BRIM_FLAT else 0.5), ref))   # flat: start inside groove gap
boolean(mid, lip, 'DIFFERENCE', 'MANIFOLD' if BRIM_FLAT else 'EXACT')   # flat: exact solver wipes the cloud here
wipe("_brim"); wipe("_lip"); wipe("BrimNubProxy")

# X2 nub on pedestal peak, sunk 8mm (same as X1)
t2 = top_z(mid, X2_XY)
nub = dnub("_nub2", X2_XY, t2 - 8, NUB_H + 8)
boolean(mid, nub, 'UNION'); wipe("_nub2")
mid["x2"] = (X2_XY.x, X2_XY.y, t2 + NUB_H)
print("pinches split", split_pinches(mid))
print("X1 top", round(x1_top, 2), "X2 nub top z", round(t2 + NUB_H, 2), "at", tuple(X2_XY))
check(mid)
