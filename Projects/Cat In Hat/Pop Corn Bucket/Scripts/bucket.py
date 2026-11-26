# Popcorn bucket from the Cat In Hat balloon hat (run inside Blender, CanInHatCouch.blend).
# Same stripe look as hat.py (5 stripes, per-stripe bulge, alternating wobble, 2deg lean) on the OUTSIDE;
# inside = smooth leaned cone (no ring ridges, easy to clean) -> wall thicker where stripes bulge. Upright,
# open top, brim = solid flared foot on the bed. ONE piece (no ring joints) -> prints upright, no supports.
# Stripes meet on flat horizontal planes -> each layer is one color (AMS/manual swap = 5 changes).
# Objects: PopcornBucket (whole solid) + PB_* color bands (same seams) -> load as parts in Bambu Studio.
import bpy, bmesh, math

exec(open(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Scripts\cloud_lib.py", encoding="utf-8").read())

# size variant (set before exec): TAG "" = A1 mini (bed 180), "_X2D" = X2D (bed ~256)
TAG = globals().get("PB_TAG", "")
XY, H, OFFSET_X = {"": (1.22, 170.0, 400.0),        # top O~168 (6.6 in), H 6.7 in
                   "_X2D": (1.476, 190.0, 800.0)}[TAG]   # top O~203 (8 in), H 7.5 in
# XY = hat radii scale, H = total height, OFFSET_X = scene spot beside the figurine (mesh centered at origin)
W = 2.4                          # wall (6 lines @ 0.4)
FLOOR = 2.4                      # floor thickness
FIL = 5.0                        # 45deg chamfer inside floor/wall corner (easy to clean)
LEAN_DEG, WOBBLE, BULGE = HAT_LEAN_DEG, HAT_WOBBLE * XY, HAT_BULGE * XY
SEG = 256

# brim foot: hat brim plate top arc (seat -> 40deg rim), solid underneath, flat bottom
R_BOT = HAT_BOT_D / 2 * XY                         # wall outer radius at brim seat
R_RIM = BRIM_D / 2 * XY
RIM_T = BRIM_T * XY                                # rim edge height
Rb = (R_RIM - R_BOT) / math.sin(math.radians(BRIM_ARC))
Z0 = RIM_T + Rb * (1 - math.cos(math.radians(BRIM_ARC)))   # seat top = first stripe bottom
# stripes: hat stripes, top cap cut below its dome shoulder, squashed to fit H
HS = STRIPES[:-1] + [STRIPES[-1] - CAP_SH]
k = (H - Z0) / sum(HS)
BANDS = [h * k for h in HS]
R_TOP = (HAT_BOT_D + (HAT_TOP_D - HAT_BOT_D) * sum(HS) / sum(STRIPES)) / 2 * XY   # hat cone at cut height
NAMES = ["PB%s_%s" % (TAG, n) for n in ("Brim_White", "Ring5_Red", "Ring4_White", "Ring3_Red", "Ring2_White", "Ring1_Red")]
bands = [(0.0, Z0)]
for h in BANDS: bands.append((bands[-1][1], bands[-1][1] + h))

def stripe(z):
    """(index, t 0..1) of stripe containing z (z >= Z0)."""
    for i, (a, b) in enumerate(bands[1:]):
        if z <= b or i == len(BANDS) - 1: return i, (z - a) / (b - a)

def swell(z):
    """Per-stripe sine 0..1 (0 at seams; top stripe swells up to the rim)."""
    if z <= Z0: return 0.0
    i, t = stripe(z)
    return math.sin(math.pi * t) if i < len(BANDS) - 1 else math.sin(math.pi / 2 * t)

def cone(z):
    return R_BOT + (R_TOP - R_BOT) * max(z - Z0, 0.0) / (H - Z0)

def R(z):
    """Outer radius: straight cone + per-stripe bulge."""
    return cone(z) + BULGE * swell(z)

def Ri(z):
    """Inner radius: smooth cone, wall W at the seams (thinnest point; wobble < bulge so never thinner)."""
    return cone(z) - W

def dx(z, f=1.0):
    """Per-slice X shift: lean (pivot brim seat) + stripe wobble x f (f 1 outer surface -> 0 inner); foot stays round."""
    if z <= Z0: return 0.0
    i, _ = stripe(z)
    return f * WOBBLE * (-1 if i % 2 == 0 else 1) * swell(z) - math.tan(math.radians(LEAN_DEG)) * (z - Z0)

RIM_H = (BULGE + W) / 2                            # round rim: half-width of rim top (wall at rim = bulge + W)
ZR = H - RIM_H                                     # rim round top center height

def outer(z0, z1):
    return [(R(z), z) for z in zsamples(z0, z1, max(4, int((z1 - z0) / 1.0)))]

def inner(z1, z0):                                 # top -> down
    return [(Ri(z), z) for z in zsamples(z1, z0, max(4, int((z1 - z0) / 4.0)))]

def foot(z_top):
    """Axis -> floor -> rim -> brim arc up to wall (outer side), ends at (R_BOT, Z0)."""
    zc = Z0 - Rb
    arc = [(R_BOT + Rb * math.sin(a), zc + Rb * math.cos(a))
           for a in (math.radians(BRIM_ARC) * (1 - j / 24) for j in range(25))]
    return [(0, 0), (R_RIM - 0.4, 0), (R_RIM, 0.4), (R_RIM, RIM_T)] + arc[1:]   # 0.4 chamfer = no elephant foot

def floor_in(z_from):
    """Inner wall from z_from down to floor chamfer, floor top back to axis."""
    zf = FLOOR + FIL
    return inner(z_from, zf) + [(Ri(zf) - FIL, FLOOR), (0, FLOOR)]

def rim_top():
    """Round top: outer wall top -> semicircle -> inner rim top."""
    hw = (R(ZR) - Ri(ZR)) / 2
    return [(Ri(ZR) + hw + hw * math.cos(a), ZR + RIM_H * math.sin(a))
            for a in (math.pi * j / 16 for j in range(1, 16))]

def build(name, prof, closed, c):
    o = revolve(name, prof, c, closed=closed, seg=SEG)
    for v in o.data.vertices:                      # wobble fades outer -> inner surface (inside stays smooth)
        z, r = v.co.z, math.hypot(v.co.x, v.co.y)
        v.co.x += dx(z, min(max((r - Ri(z)) / max(R(z) - Ri(z), 1e-6), 0.0), 1.0))
    o.data.update()
    split_pinches(o); check(o)
    for f in o.data.polygons: f.use_smooth = False
    o.location.x = OFFSET_X
    return o

c = coll("PopcornBucket" + TAG)
for o in list(c.objects): wipe(o.name)

# whole bucket (single manifold solid)
whole = foot(Z0) + outer(Z0, ZR)[1:] + rim_top() + floor_in(ZR)
build("PopcornBucket" + TAG, whole, False, c)

# color bands (same profile split at stripe seams)
build(NAMES[0], foot(Z0) + floor_in(Z0), False, c)
for i, (a, b) in enumerate(bands[1:], 1):
    if i < len(bands) - 1:
        prof = outer(a, b) + inner(b, a)
    else:
        prof = outer(a, ZR) + rim_top() + inner(ZR, a)
    build(NAMES[i], prof, True, c)

bb = bpy.data.objects["PopcornBucket" + TAG]
xs = [v.co.x for v in bb.data.vertices]; ys = [v.co.y for v in bb.data.vertices]
print("bands z", [round(b, 1) for a, b in bands], "Z0", round(Z0, 2))
print("X span", round(min(xs), 1), round(max(xs), 1), "=", round(max(xs) - min(xs), 1),
      " Y", round(max(ys) - min(ys), 1), " top O", round(2 * R(H - 1), 1), " brim O", round(2 * R_RIM, 1))
