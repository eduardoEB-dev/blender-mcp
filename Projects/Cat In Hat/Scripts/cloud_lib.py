# Shared constants + helpers for Cat In Hat cloud scripts (exec'd by base_cloud.py / mid_cloud.py).
# Units mm. Layout: couch centered at origin, front = -Y, back = +Y, bed = z0.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

# ---- layout constants (see Project.md) ----
COUCH_SCALE = 1.3                               # couch designed at 50x30x32, scaled (room for Cat + kid figures)
COUCH_W, COUCH_D, COUCH_H = 50.0 * COUCH_SCALE, 30.0 * COUCH_SCALE, 32.0 * COUCH_SCALE
COUCH_Z = 11.25           # pocket top (couch bottom = COUCH_Z - POCKET); was 14, lowered 25% w/ clouds
POCKET = 3.0              # couch pocket depth into cloud
CLR = 0.2                 # fit clearance per side
COUCH_BOT = COUCH_Z - POCKET                    # couch bottom = pocket floor (z 11)
HAT_RAISE = 22.0                                # hat lifted so brim rim sits at mid cloud top (more couch->brim room)
BRIM_Z, BRIM_H, BRIM_D = 88.0 + HAT_RAISE, 16.0, 130.0
STRIPES = [41, 41, 45, 45, 57]                  # bottom -> top
HAT_BOT_D, HAT_TOP_D = 88.0, 136.0
NUB_D, NUB_H, NUB_FLAT = 10.0, 8.0, 1.0         # X1 nub (D-flat)
NUB_POS = Vector((4.0, 42.0, 0.0))              # z set from cloud top
NUB_TOP_Z = 62.0                                # target mound top under nub
MOUND_TILT = 8.0                                # deg, rear mound leans back (+Y)
MOUND_PIVOT_Z = 18.0                            # tilt starts here

def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c

def wipe(name):
    o = bpy.data.objects.get(name)
    if o:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d and d.users == 0:
            (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.metaballs).remove(d)

def box(name, size, center, c):
    wipe(name)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(center)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o); return o

def cyl(name, r1, r2, h, z0, c, seg=96):
    wipe(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, z0 + h / 2))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o); return o

def boolean(target, cutter, op, solver='EXACT'):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = solver
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)


def remesh(o, voxel=0.5):
    rm = o.modifiers.new("vox", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = voxel; rm.adaptivity = 0
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=rm.name)
    sm = o.modifiers.new("sm", 'CORRECTIVE_SMOOTH'); sm.iterations = 3; sm.factor = 0.5
    bpy.ops.object.modifier_apply(modifier=sm.name)

SOFT = 7.0               # cloud crease fillet radius (mm)
# cumulus billows: each puff = random ellipsoid (volume ~ sphere), own RNG -> layout RNG untouched
BILLOW_RNG = random.Random(4242)
UNDUL_SIZE, UNDUL_DEPTH = 16.0, 0.6       # low-freq surface undulation (noise size, depth mm)

def billow(bm, x, y, z, r, sx=None, sy=None, sz=None):
    """Ellipsoid billow: stretched + rotated about Z (broad, slightly flattened) unless scales given."""
    g = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    if sx is None:
        a, b, c = BILLOW_RNG.uniform(0.9, 1.35), BILLOW_RNG.uniform(0.85, 1.2), BILLOW_RNG.uniform(0.72, 1.0)
        k = (a * b * c) ** (-1 / 3)
        sx, sy, sz = r * a * k, r * b * k, r * c * k
    t = BILLOW_RNG.uniform(0, 2 * math.pi); ct, st = math.cos(t), math.sin(t)
    for v in g['verts']:
        px, py, pz = v.co.x * sx, v.co.y * sy, v.co.z * sz
        v.co = Vector((x + px * ct - py * st, y + px * st + py * ct, z + pz))

def undulate(o, size=UNDUL_SIZE, depth=UNDUL_DEPTH):
    """Subtle low-frequency surface undulation (Perlin clouds displace along normals)."""
    tex = bpy.data.textures.get("CloudNoise") or bpy.data.textures.new("CloudNoise", 'CLOUDS')
    tex.noise_scale = size; tex.noise_depth = 1; tex.noise_basis = 'ORIGINAL_PERLIN'
    m = o.modifiers.new("u", 'DISPLACE'); m.texture = tex; m.texture_coords = 'GLOBAL'
    m.direction = 'NORMAL'; m.strength = depth; m.mid_level = 0.5
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)

def cumulus_finish(o):
    """After puff union remesh: soften (big fillets merge billows into masses), then gentle undulation."""
    soften(o, OPEN_D, order=(-1, 1)); soften(o); undulate(o); remesh(o)
    m = o.modifiers.new("lap", 'SMOOTH'); m.factor = 0.5; m.iterations = 8   # iron out valley crinkles
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)

OPEN_D = 3.5             # cloud opening radius: rounds off convex bumps smaller than this

def soften(o, d=SOFT, voxel=0.5, order=(1, -1)):
    """Morphological closing (order 1,-1): grow d, remesh, shrink d -> creases between puffs fill w/ ~d fillets.
    Opening (order -1,1): shrink then grow -> small convex bumps rounded away, broad masses stay."""
    bpy.context.view_layer.objects.active = o
    for s in (d * order[0], d * order[1]):
        m = o.modifiers.new("d", 'DISPLACE'); m.direction = 'NORMAL'; m.strength = s; m.mid_level = 0.0
        bpy.ops.object.modifier_apply(modifier=m.name)
        remesh(o, voxel)

def dnub(name, xy, z0, h, grow=0.0):
    """Vertical D-flat nub (flat on -Y side) at xy from z0 up h; grow = clearance per side (sockets)."""
    r = NUB_D / 2 + grow
    o = cyl(name, r, r, h, z0, coll("Ref"), seg=64)
    flat = box("_flat", (2 * r, 2 * r, h + 2), (0, -r + NUB_FLAT - r, z0 + h / 2), coll("Ref"))
    boolean(o, flat, 'DIFFERENCE'); wipe("_flat")
    o.location = (xy[0], xy[1], 0)
    bpy.context.view_layer.objects.active = o
    o.select_set(True); bpy.ops.object.transform_apply(location=True); o.select_set(False)
    return o

def top_z(o, xy, rad=NUB_D / 2):
    return max((v.co.z for v in o.data.vertices
                if (Vector((v.co.x, v.co.y)) - Vector(xy)).length < rad), default=None)

def check(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume(); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    print(o.name, "dims", tuple(round(x, 1) for x in o.dimensions), "non-manifold", nm,
          "volume cm3", round(vol / 1000, 1))

def split_pinches(o):
    """Boolean cleanup: weld slivers, fill tiny holes, split pinch edges (4 faces) so mesh is manifold."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=8)
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    bad = [e for e in bm.edges if len(e.link_faces) > 2]
    if bad: bmesh.ops.split_edges(bm, edges=bad)
    bm.to_mesh(o.data); bm.free()
    return len(bad)

# ---- hat alignment nubs (on brim edge + white ring, point +Y = hat slide-in direction) ----
HNUB_R1, HNUB_R2, HNUB_L, HNUB_EMBED = 2.5, 1.8, 2.0, 1.0   # base r, tip r, protrusion, sunk into hat

def hat_nub(name, z, r_surf, grow=0.0):
    """Tapered nub along +Y at x=0, base on hat surface radius r_surf at height z.
    grow > 0 -> dimple cutter (clearance per side + extra depth)."""
    y0 = r_surf - HNUB_EMBED; y1 = r_surf + HNUB_L + grow * 1.5
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=HNUB_R1 + grow, radius2=HNUB_R2 + grow,
                          depth=y1 - y0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, 'X'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, (y0 + y1) / 2, z))
    wipe(name)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll("Ref").objects.link(o)
    return o

# ---- hat outer profile (shared by hat.py + cloud cuts) ----
HAT_BULGE = 3.0          # each stripe curves out this much at mid-height (0 at seams)
CAP_SH = 20.0            # top cap shoulder height

def hat_r(z):
    """Straight cone through the seams."""
    return HAT_BOT_D / 2 + (HAT_TOP_D - HAT_BOT_D) / 2 * (z - BRIM_Z - BRIM_H) / sum(STRIPES)

def hat_R(z):
    """Outer radius incl. per-stripe bulge; top cap swells into its shoulder (valid below shoulder)."""
    z0 = BRIM_Z + BRIM_H
    for i, h in enumerate(STRIPES):
        if z0 <= z <= z0 + h:
            if i < len(STRIPES) - 1:
                return hat_r(z) + HAT_BULGE * math.sin(math.pi * (z - z0) / h)
            t = min(1.0, (z - z0) / (h - CAP_SH))
            return hat_r(z) + HAT_BULGE * math.sin(math.pi / 2 * t)
        z0 += h
    return hat_r(z)

def zsamples(z0, z1, n=24):
    return [z0 + (z1 - z0) * k / n for k in range(n + 1)]

def revolve(name, prof, c, closed=True, seg=192):
    """Spin (r, z) profile around Z. Open profiles must start/end on the axis (r=0)."""
    wipe(name)
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    if closed: es.append(bm.edges.new((vs[-1], vs[0])))
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi,
                   steps=seg, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    return o

# ---- brim: thin upside-down dinner plate (flat seat under hat, arc down to thin rim) ----
BRIM_SEAT_R = 44.0       # flat seat radius (= hat bottom radius); arc starts here
BRIM_ARC = 40.0          # rim arc end angle (deg); edge at BRIM_D/2
BRIM_FLAT = True         # v2 (2026-10-28): flat brim, prints upside down (top on bed: no supports, no layer steps)
BRIM_T = 3.4 if BRIM_FLAT else 3.0               # plate thickness (flat: room for bead groove over string holes)
BRIM_CH_TOP, BRIM_CH_BOT = 0.4, 1.2              # flat brim rim chamfers: top (bed side), underside
BRIM_TOP = BRIM_Z + BRIM_H                       # seat top z (hat sits here)
_brim_Rb = (BRIM_D / 2 - BRIM_SEAT_R) / math.sin(math.radians(BRIM_ARC))
_brim_zc = BRIM_TOP - _brim_Rb
BRIM_RIM_Z_V1 = _brim_zc + _brim_Rb * math.cos(math.radians(BRIM_ARC))   # dome brim rim top (v1); mid cloud lip keeps it

def brim_prof(grow=0.0, r_in=1.0, n=20):
    """Closed (r, z) loop of the plate grown by `grow` (for cutters). Starts at inner top corner."""
    if BRIM_FLAT:
        R, t, b = BRIM_D / 2 + grow, BRIM_TOP + grow, BRIM_TOP - BRIM_T - grow
        return [(r_in, t), (R - BRIM_CH_TOP, t), (R, t - BRIM_CH_TOP), (R, b + BRIM_CH_BOT), (R - BRIM_CH_BOT, b), (r_in, b)]
    pe =math.radians(BRIM_ARC) + grow / _brim_Rb      # grow the rim edge face too
    top = [(r_in, BRIM_TOP + grow)] + [(BRIM_SEAT_R + (_brim_Rb + grow) * math.sin(pe * k / n),
                                        _brim_zc + (_brim_Rb + grow) * math.cos(pe * k / n)) for k in range(n + 1)]
    rb = _brim_Rb - BRIM_T - grow
    bot = [(BRIM_SEAT_R + rb * math.sin(pe * k / n), _brim_zc + rb * math.cos(pe * k / n)) for k in range(n, -1, -1)]
    return top + bot + [(r_in, BRIM_TOP - BRIM_T - grow)]

def brim_top_z(r):
    if r <= BRIM_SEAT_R or BRIM_FLAT: return BRIM_TOP
    return _brim_zc + math.sqrt(max(0.0, _brim_Rb ** 2 - (r - BRIM_SEAT_R) ** 2))

# ---- hat lean: slight Pisa lean, top toward -X (viewer's left from front), pivot at brim seat ----
HAT_LEAN_DEG = 2.0

# stripe wobble (ref movie hat): each stripe swells more on one side, less on the other, alternating
# sides stripe to stripe (bottom red 5 wide -X/left from front, white 4 +X, red 3 -X, white 2 +X, cap -X).
# Per-slice X shift, 0 at seams -> joints/clearances unchanged.
HAT_WOBBLE = 2.0         # max shift (mm) at stripe mid: wide side bulge HAT_BULGE + this, narrow side - this

def wobble_dx(z):
    z0 = BRIM_TOP
    for i, h in enumerate(STRIPES):
        w = -1.0 if i % 2 == 0 else 1.0
        if z <= z0 + h or i == len(STRIPES) - 1:
            if z <= z0: return 0.0
            if i < len(STRIPES) - 1:
                return HAT_WOBBLE * w * math.sin(math.pi * (z - z0) / h)
            return HAT_WOBBLE * w * math.sin(math.pi / 2 * min(1.0, (z - z0) / (h - CAP_SH)))
        z0 += h
    return 0.0

def lean(o):
    """Shear mesh in X by height (each horizontal slice shifts) + stripe wobble -> fits/clearances unchanged."""
    k = math.tan(math.radians(HAT_LEAN_DEG))
    for v in o.data.vertices:
        v.co.x += wobble_dx(v.co.z) - k * (v.co.z - BRIM_TOP)
    o.data.update()
    return o
