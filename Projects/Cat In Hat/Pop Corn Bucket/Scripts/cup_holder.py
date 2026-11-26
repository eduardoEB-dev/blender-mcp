# Clip-on cup holder for the popcorn bucket (run inside Blender, CanInHatCouch.blend, after bucket.py exists).
# Bucket is NOT modified: its math is re-used from bucket.py (exec'd up to the build section only).
# Parts (collection CupHolder<TAG>, same scene offset as bucket):
#   CH_BandBot / CH_BandTop : C-snap bands (WRAP deg, open to -X) in seam 0 / seam 2 creases, each w/ tapered T-key at +X
#   CH_Holder               : cup ring + floor/foot on table + spine (tapered T-slot, open top), right side (+X)
# No plate under bucket; all 3 parts store inside the bucket.
# Install: snap bands on bucket, keys lined up -> slide holder DOWN over keys until foot hits table. Lift holder to remove.
import bpy, bmesh, math
from mathutils import Vector, Matrix

TAG = globals().get("PB_TAG", "")
_src = open(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\Scripts\bucket.py", encoding="utf-8").read()
exec(_src.split("\nc = coll(")[0])              # bucket constants + R(), dx(), Z0, bands ... (no geometry built)
SEAMS = [b for a, b in bands]                      # seam z: [Z0, seam1, ...]
PLATE_OBJ = "PopcornBucket" + TAG

# ---- parameters (mm) ----
CLR = 0.2            # band <-> bucket per side (snug)
T_BAND = 4.0         # min band thickness (radial)
WRAP = 270.0         # C-band wrap angle (open side -X); v2: 200 -> 270 (3/4 around, v1 top band slipped)
FLOOR_T = 3.0        # cup floor (holder foot on table, z 0..3); bucket also on table (no plate under bucket)
FOOT_LIP = 2.0       # foot rim past ring OD
SLOT_CLR = 0.2       # key <-> slot per side (seated)
TAPER = 1.5          # deg per side, key/slot wider at bottom
NECK_W, HEAD_W = 8.0, 16.0     # T-key widths (Y) at SPINE_TOP
NECK_L, HEAD_L = 4.0, 4.0      # T-key depths (X)
SPINE_W = 28.0
PAD_W = 24.0         # band arm width out to spine face
XJ = R_RIM + 0.4     # spine face x (clears brim)
# cup (Thing 3 cup, measured w/ bag): base 10 in around, 11 in around @1.5 in up, head 12 in around from 1.75 in up
CUP_D0, CUP_D1, CUP_H1 = 254 / math.pi, 279.4 / math.pi, 38.1
HEAD_R, HEAD_Z, CUP_H = 304.8 / math.pi / 2, 44.45, 177.8
RING_H, RING_WALL, RING_CLR = 40.0, 3.0, 0.8
RID0 = CUP_D0 + 2 * RING_CLR
RID1 = RID0 + (CUP_D1 - CUP_D0) * RING_H / CUP_H1
ROD0, ROD1 = RID0 + 2 * RING_WALL, RID1 + 2 * RING_WALL
DRAIN_D = 6.0
# v3 (2026-11-12): slot closed at top by a lip that hangs on the top band key (holder slid off keys when bucket lifted);
# ring wall raised to spine top all around (v3b) (flares outward, clears cup head), blends into spine
LIP_T, LIP_GAP = 2.5, 0.5      # lip thickness; gap over top-band key top when foot on table
WALL_FULL = True               # v3b: ring raised to SPINE_TOP all the way around (user); v3c: one smooth outer cone; False = back wall only
WALL_W0, WALL_W1 = 48.0, 28.0  # back-wall-only width (Y) at ring rim -> at top (= spine)
SHELL_T = 3.0                  # v3d: constant wall (radial), inside parallel to outside
WALL_CLR, WALL_T = 1.0, 2.5    # wall inner face vs cup head; wall thickness at head start (flare ~38deg from rim)

# band z ranges
BOT_Z = (Z0 - 1.0, Z0 + 8.0)
TOP_SEAM = 2                                       # v2: crease 3 (Ring4/Ring3); v1 seam 1 crease too shallow, band slid
TOP_Z = (SEAMS[TOP_SEAM] - 11.0, SEAMS[TOP_SEAM] + 3.0)
SLOT_BACK = XJ + NECK_L + HEAD_L + SLOT_CLR
if HEAD_Z + FLOOR_T - 1.5 - TOP_Z[0] >= 8.0:               # spine stays under cup head -> cup can sit close
    SPINE_TOP = HEAD_Z + FLOOR_T - 1.5
    D_SPINE = SLOT_BACK + 2.5 + RID1 / 2 + 0.5   # slot back vs widest bore (top)
else:                                             # spine taller than head start -> head must clear spine
    SPINE_TOP = TOP_Z[1]
    D_SPINE = SLOT_BACK + 2.5 + 2.0 + HEAD_R

def kw(w, z):
    """Key/slot width at height z: w at SPINE_TOP, wider going down (holder slides DOWN onto keys:
    thin key tops enter wide slot bottom, fit tightens as it seats)."""
    return w + 2 * math.tan(math.radians(TAPER)) * (SPINE_TOP - z)

def env_xmax(z0, z1):
    """Max bucket outer x (cup side) over z range, incl wobble/lean."""
    return max(R(z) + dx(z) for z in zsamples(z0, z1, 200))

D = max(D_SPINE,
        env_xmax(HEAD_Z + FLOOR_T, H) + HEAD_R + 4.0,      # cup head vs bucket
        R_RIM + 1.0 + ROD0 / 2 + FOOT_LIP)        # foot vs brim
D = math.ceil(D * 2) / 2

c = coll("CupHolder" + TAG)
for o in list(c.objects): wipe(o.name)
tmp = coll("_ch_tmp")

def mesh_obj(name, bm, col):
    wipe(name)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

def hexa(name, x0, x1, z0, z1, w0, w1, yc=0.0, col=None):
    """Box x0..x1, z0..z1, centered y=yc, width w0 at z0 -> w1 at z1."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, yc + s * (w0 if z == z0 else w1) / 2, z))
          for z in (z0, z1) for x, s in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, col or tmp)

def prism(name, pts, z0, z1, col=None):
    """Convex polygon (xy list, CCW) extruded z0..z1."""
    bm = bmesh.new()
    b = [bm.verts.new((x, y, z0)) for x, y in pts]; t = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(b[::-1]); bm.faces.new(t)
    n = len(pts)
    for i in range(n): bm.faces.new((b[i], b[(i + 1) % n], t[(i + 1) % n], t[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, col or tmp)

def sector(name, cx, r0, r1, z0, z1, a_deg, seg=128):
    """Annular sector around (cx, 0), angles -a/2..a/2."""
    bm = bmesh.new(); ring = []
    for k in range(seg + 1):
        a = math.radians(-a_deg / 2 + a_deg * k / seg)
        ring.append([bm.verts.new((cx + r * math.cos(a), r * math.sin(a), z)) for r, z in
                     ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    for k in range(seg):
        for j in range(4):
            bm.faces.new((ring[k][j], ring[k + 1][j], ring[k + 1][(j + 1) % 4], ring[k][(j + 1) % 4]))
    bm.faces.new(ring[0]); bm.faces.new(ring[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, tmp)

def cone_obj(name, r0, r1, z0, z1, cx=0.0, seg=128):
    o = cyl(name, r0, r1, z1 - z0, z0, tmp, seg=seg)
    o.data.transform(Matrix.Translation((cx, 0, 0))); return o

def envelope(grow):
    """Real bucket mesh inflated by `grow` along vertex normals (+ cavity filler so cuts never leave
    band bits inside the bucket). Mesh, not bucket.py math: printed mesh differs up to ~0.4 near seams."""
    bm = bmesh.new(); bm.from_mesh(bpy.data.objects[PLATE_OBJ].data)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * grow
    a = mesh_obj("_env", bm, tmp)
    prof = [(0, FLOOR)] + [(Ri(z) + 0.5, z) for z in zsamples(FLOOR, H + 2, 200)] + [(0, H + 2)]
    f = revolve("_env_fill", prof, tmp, closed=False, seg=128)
    for v in f.data.vertices: v.co.x += dx(v.co.z, 0.0)
    f.data.update()
    return [a, f]

def bool_(t, cut, op):
    boolean(t, cut, op)

def apply_all(o, cutters, op, keep=False):
    for cu in cutters:
        bool_(o, cu, op)
        if not keep: wipe(cu.name)

def key_parts(z0, z1, grow, x_from):
    """T-key (grow=0) or T-slot cutter (grow=SLOT_CLR) between z0..z1."""
    neck = hexa("_neck", x_from, XJ + NECK_L + 0.01, z0, z1, kw(NECK_W, z0) + 2 * grow, kw(NECK_W, z1) + 2 * grow)
    head = hexa("_head", XJ + NECK_L - grow, XJ + NECK_L + HEAD_L + grow, z0, z1,
                kw(HEAD_W, z0) + 2 * grow, kw(HEAD_W, z1) + 2 * grow)
    return [neck, head]

ENV = envelope(CLR)

# ---- bands ----
def band(name, z0, z1, key_top):
    zs = zsamples(z0, z1, 60)
    cx = dx(min(max(z0, Z0), z1))
    r_in = min(R(z) for z in zs if z >= Z0) - 6.0
    r_out = max(math.hypot(R(z) + CLR, 0) + abs(dx(z) - cx) for z in zs if z >= Z0) + T_BAND
    o = sector(name, cx, r_in, r_out, z0, z1, WRAP)
    pad = hexa("_pad", cx + r_out - 3.0, XJ - SLOT_CLR - 0.2, z0, z1, PAD_W, PAD_W)
    k = key_parts(z0, key_top, 0.0, XJ - SLOT_CLR - 1.0)
    apply_all(o, [pad] + k, 'UNION')
    for e in ENV: bool_(o, e, 'DIFFERENCE')
    o.users_collection[0].objects.unlink(o); c.objects.link(o)
    split_pinches(o); check(o)
    return o, r_out

bb, rb = band("CH%s_BandBot" % TAG, BOT_Z[0], BOT_Z[1], BOT_Z[1])
KEY_TOP = min(TOP_Z[1], SPINE_TOP - 0.5)
bt, rt = band("CH%s_BandTop" % TAG, TOP_Z[0], TOP_Z[1], KEY_TOP)

# ---- holder: foot (cup floor on table) + spine w/ T-slot + cup ring ----
def hull(P):
    P = sorted(set(P))
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return half(P) + half(P[::-1])
RC = ROD0 / 2 + FOOT_LIP
pts = hull([(round(D + RC * math.cos(2 * math.pi * k / 96), 4), round(RC * math.sin(2 * math.pi * k / 96), 4)) for k in range(96)]
           + [(XJ, -SPINE_W / 2), (XJ, SPINE_W / 2)])
holder = prism("CH%s_Holder" % TAG, pts, 0.0, FLOOR_T)
bm = bmesh.new(); bm.from_mesh(holder.data)               # 0.4 elephant-foot chamfer on bottom edge
bot = [e for e in bm.edges if all(abs(v.co.z) < 1e-6 for v in e.verts)]
bmesh.ops.bevel(bm, geom=bot, offset=0.4, segments=1, profile=0.5, affect='EDGES')
bm.to_mesh(holder.data); bm.free()
Z_RING = FLOOR_T + RING_H
spine = hexa("_spine", XJ, D, 0.0, min(SPINE_TOP, Z_RING), SPINE_W, SPINE_W)
parts = [spine]
LIP = SPINE_TOP > Z_RING
SLOT_TOP = KEY_TOP + LIP_GAP if LIP else SPINE_TOP + 5
if LIP:                                           # above ring: spine stays out of cup head zone, lip caps slot
    # v3e: WALL_FULL -> spine_up reaches into ring (inner cut trims it flush; v3d front face at D-50 left notches at z43-44.5)
    parts.append(hexa("_spine_up", XJ, D - HEAD_R - 1.5, Z_RING - 1.0, SLOT_TOP + LIP_T, SPINE_W, SPINE_W))
    if WALL_FULL:
        parts.append(hexa("_spine_in", XJ, D - 30.0, Z_RING - 1.0, SPINE_TOP, SPINE_W, SPINE_W))
    # back wall: cone shell around cup axis, ring rim -> SPINE_TOP, inner clears head by WALL_CLR, outer flares out
    ZH = HEAD_Z + FLOOR_T; ri = HEAD_R + WALL_CLR
    prof = [(RID1 / 2 + 0.6, Z_RING - 3.0), (ROD0 / 2 + (ROD1 - ROD0) / 2 * (Z_RING - 3.0) / Z_RING - 0.05, Z_RING - 3.0),
            (ROD1 / 2 - 0.05, Z_RING), (ri + WALL_T, ZH),
            (ri + WALL_T + math.tan(math.radians(8)) * (SPINE_TOP - ZH), SPINE_TOP), (ri, SPINE_TOP), (ri, ZH - 0.5),
            (RID1 / 2 + 0.6, Z_RING)]
    wall = revolve("_wall", prof, tmp, closed=True, seg=192)
    wall.data.transform(Matrix.Translation((D, 0, 0)))
    if WALL_FULL:                                 # v3c: one straight smooth outer cone foot -> top (no rim kink)
        wipe(wall.name)
        r_top = ROD0 / 2 + (ri + WALL_T - ROD0 / 2) * SPINE_TOP / ZH   # line through wall OD at head start
        ring = cone_obj("_ring", ROD0 / 2, r_top, 0.0, SPINE_TOP, cx=D, seg=192)
        rin = lambda z: ROD0 / 2 + (r_top - ROD0 / 2) * z / SPINE_TOP - SHELL_T   # v3d: inside parallel to outside
        head = cone_obj("_in_cut", rin(FLOOR_T), rin(SPINE_TOP + 1), FLOOR_T, SPINE_TOP + 1, cx=D, seg=192)
        # v3e: keep >= 1.5 wall behind slot (inner cone broke into slot head near top -> window into cup)
        apply_all(head, [hexa("_slotback", XJ - 5.0, SLOT_BACK + 1.5, FLOOR_T - 1.0, SPINE_TOP + 2.0, SPINE_W, SPINE_W)], 'DIFFERENCE')
    else:
        clip = hexa("_wclip", XJ, D - 20.0, Z_RING - 3.5, SPINE_TOP + 0.5, WALL_W0, WALL_W1)
        apply_all(wall, [clip], 'INTERSECT')
        parts.append(wall)
if not (LIP and WALL_FULL):
    ring = cone_obj("_ring", ROD0 / 2, ROD1 / 2, 0.0, Z_RING, cx=D); head = None
apply_all(holder, parts + [ring], 'UNION')
bore = cone_obj("_bore", RID0 / 2, RID0 / 2 + (RID1 - RID0) / 2 * (RING_H + 5) / RING_H, FLOOR_T, FLOOR_T + RING_H + 5, cx=D)
drain = cone_obj("_drain", DRAIN_D / 2, DRAIN_D / 2, -1.0, FLOOR_T + 1.0, cx=D, seg=32)
slot = key_parts(-1.0, SLOT_TOP, SLOT_CLR, XJ - 2.0)   # open bottom (through foot); top closed by lip (v3)
if head: wipe(bore.name)                          # v3d: inner cone replaces bore + head step
apply_all(holder, ([head] if head else [bore]) + [drain] + slot, 'DIFFERENCE')
holder.users_collection[0].objects.unlink(holder); c.objects.link(holder)
split_pinches(holder); check(holder)

for e in ENV: wipe(e.name)
for o in list(tmp.objects): wipe(o.name)
bpy.data.collections.remove(tmp)
for o in c.objects:
    o.location.x += OFFSET_X
    for f in o.data.polygons: f.use_smooth = False

print("TAG", TAG or "A1", "D", D, "XJ", round(XJ, 2), "SPINE_TOP", round(SPINE_TOP, 2), "bands", [round(z, 2) for z in BOT_Z + TOP_Z],
      "ring ID", round(RID0, 1), "->", round(RID1, 1), "OD", round(ROD0, 1), "->", round(ROD1, 1))
