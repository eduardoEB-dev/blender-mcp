# Top cloud for Cat In Hat balloon (run inside Blender after mid_cloud.py).
# Drops onto mid cloud X2 nub (socket); X3 = glue pad conformed to back of white ring #4 (Stripe2Proxy).
# Re-runnable: rebuilds TopCloud.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

exec(open(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Scripts\cloud_lib.py", encoding="utf-8").read())
SEED = 23
SOCKET_EXTRA = 0.5
PAD_CLR = 0.15                     # glue gap between pad and hat wall

random.seed(SEED)
wipe("TopCloud")
mid = bpy.data.objects["MidCloud"]
X2_XY = Vector(mid["x2"][:2]); x2_top = mid["x2"][2]   # set by mid_cloud.py
# white ring #4 = Stripe2Proxy (2nd from bottom)
z4 = BRIM_Z + BRIM_H + STRIPES[0]; z4_top = z4 + STRIPES[1]
TOP_Z = z4 + 26                   # cloud top (shorter than full white ring)
bm = bmesh.new()

def puff(x, y, z, r):
    billow(bm, x, y, z, r)

def polar(R, deg):
    a = math.radians(deg); return R * math.cos(a), R * math.sin(a)

# seat over X2 (hides socket)
puff(X2_XY.x, X2_XY.y + 1, x2_top - 4, 10.5)
puff(X2_XY.x + 6, X2_XY.y + 3, x2_top + 2, 9)
puff(X2_XY.x - 6, X2_XY.y + 2, x2_top + 3, 8.5)
# body rising behind hat
for z in range(int(x2_top) + 8, int(TOP_Z) - 4, 12):   # few dominant masses, 2 per level, uneven
    for deg in (76, 104):
        x, y = polar(hat_R(z) + random.uniform(15, 20), deg + random.uniform(-9, 9))
        puff(x, y, z + random.uniform(-4, 4), random.uniform(13, 17))
for _ in range(6):                                       # medium billows on upper/outer side
    z = random.uniform(x2_top + 15, TOP_Z - 2)
    x, y = polar(hat_R(z) + random.uniform(20, 26), random.uniform(66, 114))
    puff(x, y, z, random.uniform(8, 11))
# X3 pad puffs pressed into white ring (cut back to wall below)
for z in (z4 + 7, z4 + 15, TOP_Z - 6):
    for deg in (82, 92, 102):
        x, y = polar(hat_R(z) + 4, deg + random.uniform(-3, 3))
        puff(x, y, z, random.uniform(8, 9.5))
# crown
for k in range(9):
    x, y = polar(hat_R(TOP_Z) + random.uniform(10, 20), random.uniform(64, 116))
    zz, rr = TOP_Z - random.uniform(0, 8), random.uniform(7, 10)
    if k % 2 == 0: puff(x, y, zz, rr * 1.3)              # broad puffy top contour
# texture
for k in range(50):          # fewer, broader (every 3rd; same draws)
    z = random.uniform(x2_top, TOP_Z)
    x, y = polar(hat_R(z) + random.uniform(16, 24), random.uniform(60, 120))
    rr = random.uniform(7, 9.5)
    if k % 3 == 0: puff(x, y, z, rr * 1.25)

me = bpy.data.meshes.new("TopCloud"); bm.to_mesh(me); bm.free()
top = bpy.data.objects.new("TopCloud", me); coll("Clouds").objects.link(top)
remesh(top)
cumulus_finish(top)
ref = coll("Ref")

# seat on mid cloud (conformed, hidden seam) + X2 socket
boolean(top, mid, 'DIFFERENCE')
sock = dnub("_sock", X2_XY, x2_top - NUB_H - 2, NUB_H + 2 + SOCKET_EXTRA, grow=CLR)
boolean(top, sock, 'DIFFERENCE'); wipe("_sock")
# X3 pad: conform to hat wall (+glue gap); stay off red ring #5 + brim, and ring #3 above
# one revolved cutter: bulged hat (+glue gap on white ring #4, +1mm elsewhere) + brim (+1mm)
prof = [(0, BRIM_Z - 1), (BRIM_D / 2 + 1, BRIM_Z - 1), (BRIM_D / 2 - 3, BRIM_Z + BRIM_H + 0.5)]
for z_ in zsamples(BRIM_Z + BRIM_H + 0.5, 300, 200):
    prof.append((hat_R(z_) + (PAD_CLR if z4 <= z_ <= z4_top else 1.0), z_))
prof.append((0, 300))
hc = lean(revolve("_hatcut", prof, ref, closed=False, seg=128))
boolean(top, hc, 'DIFFERENCE'); wipe("_hatcut")
# ring alignment nub (on white ring #4, built later) -> dimple in pad
zr = (z4 + TOP_Z) / 2
lean(hat_nub("RingNubProxy", zr, hat_R(zr))).display_type = 'WIRE'
dim = lean(hat_nub("_dimple", zr, hat_R(zr), grow=CLR))
boolean(top, dim, 'DIFFERENCE'); wipe("_dimple")

print("pinches split", split_pinches(top))
print("X2 top", round(x2_top, 2), "white ring z", z4, "-", z4_top)
check(top)
