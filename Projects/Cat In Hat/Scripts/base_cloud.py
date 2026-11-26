# Base cloud for Cat In Hat balloon (run inside Blender; units mm, 1 BU = 1 mm).
# Layout: couch centered at origin, front = -Y, back = +Y, bed = z0.
# Re-runnable: rebuilds Ref proxies + BaseCloud.
import bpy, bmesh, math, random
from mathutils import Vector

exec(open(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Scripts\cloud_lib.py", encoding="utf-8").read())
SEED = 7
MOUND_BACK = 18.0                  # rear mound top shift back (+Y), curved (replaces straight MOUND_TILT lean)

# ---- reference proxies ----
ref = coll("Ref")
couch = box("CouchProxy", (COUCH_W, COUCH_D, COUCH_H), (0, 0, COUCH_BOT + COUCH_H / 2), ref)
wipe("PlateProxy")                         # no controls plate: column/pedals/shifter pin into cloud holes (controls.py)
for n in ["BrimProxy"] + [f"Stripe{i+1}Proxy" for i in range(5)]: wipe(n)   # real hat built by hat.py
for o in (couch,):
    o.display_type = 'WIRE'; o.hide_render = False

# ---- puff cloud: overlapping spheres -> voxel remesh (crisp cumulus puffs) ----
random.seed(SEED)
wipe("BaseCloudMB"); wipe("BaseCloud")
cloud_c = coll("Clouds")
bm = bmesh.new()

def puff(x, y, z, r, sx=None, sy=None, sz=None):
    billow(bm, x, y, z, r, *((r * sx, r * sy, r * sz) if sx else ()))

CX, CY, RX, RY = 0.0, 8.0, 64.0, 54.0       # footprint ellipse: ~hat width, front + sides + back (<=180 bed)
LZ, LR = 0.75, 0.91                         # puffs around couch: z x0.75, r x0.91 (~-25% vol); rear mound + back corners keep
# solid core (no holes under couch)
puff(CX, CY, 6 * LZ, 1.0, RX - 6, RY - 6, 12 * LZ)
def cluster(x, y, z, r, n, el_max=75):
    """Small puffs on the upper half of a lobe -> cauliflower clumps (el_max keeps low lobes low)."""
    for i in range(n):
        az = random.uniform(0, 2 * math.pi); el = math.radians(random.uniform(10, el_max))
        d = r * random.uniform(0.55, 0.7)          # sunk in -> lobes, not pimples
        rr = r * random.uniform(0.5, 0.65)
        if i % 2 == 0:                             # every 2nd, bigger (same draws -> layout kept): fewer billows
            puff(x + d * math.cos(el) * math.cos(az), y + d * math.cos(el) * math.sin(az), z + d * math.sin(el), rr * 1.15)

# big lobes (deg, radial fraction, z, r, cluster n, cluster el_max): back corners tall,
# sides pushed out + low, front low -> couch + levers stay visible
for deg, f, z, r, cn, em in ((38, 0.70, 12, 20, 7, 75), (142, 0.70, 12, 20, 7, 75),
                             (0, 0.78, 7, 18, 5, 45), (180, 0.78, 7, 18, 5, 45),
                             (218, 0.76, 5, 15, 3, 40), (322, 0.76, 5, 15, 3, 40),
                             (270, 0.74, 3, 13, 3, 35), (250, 0.76, 3, 11, 2, 35), (292, 0.76, 3, 11, 2, 35)):
    deg += random.uniform(-6, 6); r += random.uniform(-1.5, 1.5)
    if not (30 < deg < 150): z, r = z * LZ, r * LR    # back corners (38/142) keep height
    x, y = CX + RX * f * math.cos(math.radians(deg)), CY + RY * f * math.sin(math.radians(deg))
    puff(x, y, z, r)
    cluster(x, y, z, r, cn, em)
# perimeter fill, varied sizes + heights
n = 26
for k in range(n):
    a = 2 * math.pi * (k + random.uniform(-0.48, 0.48)) / n          # uneven spacing
    r = random.uniform(8, 17)
    f = random.uniform(0.78, 0.9)
    if math.sin(a) < 0.2: r = random.uniform(8, 12)          # front half stays low
    zz = LZ * (random.uniform(4, 8) if math.sin(a) < 0.2 else random.uniform(6, 12))
    if k % 2 == 0: puff(CX + RX * f * math.cos(a), CY + RY * f * math.sin(a), zz, r * LR * 1.2)   # fewer, broader
# second ring hugging couch sides
hx, hy = COUCH_W / 2 + 7, COUCH_D / 2 + 7
n = 18
for k in range(n):
    a = 2 * math.pi * (k + random.uniform(-0.25, 0.25)) / n
    c, s_ = math.cos(a), math.sin(a)
    m = 1 / max(abs(c) / hx, abs(s_) / hy)      # point on rounded rect around couch
    hi = s_ > 0.5                                  # behind couch: taller
    puff(c * m, s_ * m, LZ * (random.uniform(15, 19) if hi else random.uniform(9, 11)),
         LR * (random.uniform(8, 11) if hi else random.uniform(6, 8)))
# rear mound rising behind couch to X1 (wide, tapering)
layers = [(22, 30, 13), (32, 24, 13), (42, 16, 13.5), (52, 10, 13.5), (NUB_TOP_Z - 9, 4, 12.5)]   # no taper -> column has no waist
for z, half, r in layers:
    cnt = max(1, int(half / 7) + 1)
    for k in range(cnt):
        t = 0 if cnt == 1 else k / (cnt - 1)
        x = NUB_POS.x - half + 2 * half * t + random.uniform(-2, 2)
        y = NUB_POS.y - 6 + (52 - z) * 0.08 + random.uniform(-3, 3)
        # curved lean: sweeps back fast low, goes vertical near top -> ')' column (bows away from couch)
        u = max(0.0, min(1.0, (z - MOUND_PIVOT_Z) / (NUB_TOP_Z - 9 - MOUND_PIVOT_Z)))
        lean = MOUND_BACK * math.sin(math.pi / 2 * u)
        puff(x, y + lean, z, r + random.uniform(-1, 1))
        puff(x + random.uniform(-4, 4), y + lean + random.uniform(4, 8), z - 4, r * 0.8)
# small surface puffs for cauliflower texture
for k in range(70):          # fewer, broader (every 3rd; same draws -> layout kept)
    a = random.uniform(0, 2 * math.pi); f = random.uniform(0.8, 0.9)
    zz = LZ * (random.uniform(3, 9) if math.sin(a) < 0.2 else random.uniform(4, 16)); rr = LR * random.uniform(7, 10)
    if k % 4 == 0: puff(CX + RX * f * math.cos(a), CY + RY * f * math.sin(a), zz, rr * 1.25)

me = bpy.data.meshes.new("BaseCloud"); bm.to_mesh(me); bm.free()
cloud = bpy.data.objects.new("BaseCloud", me); cloud_c.objects.link(cloud)
rm = cloud.modifiers.new("vox", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.5; rm.adaptivity = 0
bpy.context.view_layer.objects.active = cloud
bpy.ops.object.modifier_apply(modifier=rm.name)
sm = cloud.modifiers.new("sm", 'CORRECTIVE_SMOOTH'); sm.iterations = 3; sm.factor = 0.5
bpy.ops.object.modifier_apply(modifier=sm.name)
cumulus_finish(cloud)

# flat bottom
cut = box("_cutBottom", (400, 400, 100), (0, 0, -50), ref)
boolean(cloud, cut, 'DIFFERENCE')
# couch pocket (couch footprint + clearance, from pocket floor up)
pk = box("_cutPocket", (COUCH_W + 2 * CLR, COUCH_D + 2 * CLR, 100),
         (0, 0, COUCH_Z - POCKET + 50), ref)
# pocket floor = COUCH_Z - POCKET; couch rests there
boolean(cloud, pk, 'DIFFERENCE')
for n in ("_cutBottom", "_cutPocket"): wipe(n)

# X1 nub on rear mound peak, sunk 8mm; position stored on object for mid_cloud.py
peak = max((v.co for v in cloud.data.vertices if v.co.y > 25), key=lambda c: c.z)
NUB_POS = Vector((peak.x, peak.y, 0))
top = top_z(cloud, NUB_POS.xy)
nub = dnub("_nub", NUB_POS.xy, top - 8, NUB_H + 8)
boolean(cloud, nub, 'UNION'); wipe("_nub")
cloud["x1"] = (NUB_POS.x, NUB_POS.y, top + NUB_H)
print("X1 nub at", tuple(round(c, 1) for c in NUB_POS.xy), "top z", round(top + NUB_H, 2))
print("BaseCloud dims", tuple(round(x, 1) for x in cloud.dimensions), "verts", len(cloud.data.vertices))

# ---- checks ----
bm = bmesh.new(); bm.from_mesh(cloud.data)
nm = sum(1 for e in bm.edges if not e.is_manifold)
vol = bm.calc_volume()
bm.free()
for p in cloud.data.polygons: p.use_smooth = True
print("non-manifold edges", nm, "volume cm3", round(vol / 1000, 1))
