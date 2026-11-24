# Shared constants + helpers for Staff scripts (exec'd by each part script). Units mm.
# Layout: dowel axis = Z, z0 = bottom cap tip (floor), front = -Y, wings on +/-X, wing backs face +Y.
import bpy, bmesh, math
from mathutils import Vector, Matrix

IN = 25.4
OVERALL_H = 30 * IN                 # nominal floor -> top (connector placement was set from this; ball now 4 lower)
DOWEL_D = 0.625 * IN                # 15.875
DOWEL_CLR = 0.175                   # per side -> socket Ø16.225
SOCK_R = DOWEL_D / 2 + DOWEL_CLR
CONN_R = 1.75 * IN / 2              # center ball Ø44.45
TOP_BALL_D = 1.25 * IN              # top ball (TBD)
CONN_TOP = 30.0                     # connector ring top face, rel. to CONN_Z (top ball sits here); neck shortened 4
CONN_PIN_H = 6.0                    # locating pin into top ball
CONN_PIN_R = 4.0
CONN_BOT = -45.0                    # connector bottom face rel. CONN_Z (snake heads at lower neck)
LOW_RING_R, LOW_RING_H = 17.0, 5.0  # ring under center ball
LOW_NECK_R = 11.0                   # lower neck (wall 2.9 around socket)
NECK_R = 7.0                        # shaft between center ball and ring
RING_R = 9.0                        # ring under top ball = top ball foot radius
_bR = TOP_BALL_D / 2                # top ball foot: 45° cone RING_R -> sphere 45° point; sink = foot height above pole
BALL_SINK = _bR * (1 - math.cos(math.radians(45))) - (_bR * math.sin(math.radians(45)) - RING_R)
CONN_Z = OVERALL_H - TOP_BALL_D + BALL_SINK - 34.0   # connector ball center height (fixed; from original CONN_TOP 34)
TOP_Z = CONN_Z + CONN_TOP + TOP_BALL_D - BALL_SINK  # top of top ball
SOCK_TOP = 4.0                      # dowel stops here (rel. CONN_Z); cone ceiling above
CAP_H = 2.5 * IN                    # bottom cap height (tip z0 -> top collar)
CAP_SOCK_BOT = 33.5                 # cap socket floor (dowel bottom end), depth = CAP_H - this

# wing slot (half dovetail, opens at top). Wing back = +Y face flat (bed side)
SLOT_CLR = 0.2
TAB_BACK_Y = 3.5                    # wing back plane
TAB_NECK_Y = -3.5                   # tab front face at neck
TAB_HEAD_Y = -6.5                   # tab front face at head (inside ball)
TAB_IN_X = 12.0                     # tab inner end (|x|)
TAB_HEAD_X = 15.0                   # head -> 45° taper -> neck
TAB_NECK_X = 18.0
SLOT_FLOOR = -12.0                  # slot bottom stop rel. CONN_Z

# wing side interface: round arm peg into horizontal socket in ball side
ARM_Z = 9.0                         # socket / peg axis height rel CONN_Z (arm centerline at ball)
ARM_PEG_R, ARM_SOCK_R = 3.5, 3.7    # peg Ø7, socket Ø7.4 (+teardrop top)
ARM_SOCK_X0, ARM_PEG_X0 = 12.0, 12.3   # socket bottom |x|, peg tip |x|
ARM_GAP = 0.2                       # arm end ↔ ball surface

GOLD = (0.85, 0.65, 0.2, 1)
PURPLE = (0.45, 0.15, 0.7, 1)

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
        if d and d.users == 0: bpy.data.meshes.remove(d)

def link(name, bm, c, color=GOLD):
    wipe(name)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o); o.color = color
    return o

def revolve(prof, seg=128, z0=0.0):
    """Lathe profile [(r,z),...] (ends may lie on axis r=0) around Z -> closed bmesh."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z + z0))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z + z0))
                            for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1: continue
        if len(a) == 1: [bm.faces.new((a[0], b[(i + 1) % seg], b[i])) for i in range(seg)]
        elif len(b) == 1: [bm.faces.new((a[i], a[(i + 1) % seg], b[0])) for i in range(seg)]
        else: [bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i])) for i in range(seg)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def prism(poly, z0, z1):
    """Extrude XY polygon between z0..z1 -> closed bmesh."""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in poly]; hi = [bm.verts.new((x, y, z1)) for x, y in poly]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    n = len(poly)
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def prism_x(poly_yz, x0, x1):
    """Extrude YZ polygon along X between x0..x1 -> closed bmesh."""
    bm = bmesh.new()
    lo = [bm.verts.new((x0, y, z)) for y, z in poly_yz]; hi = [bm.verts.new((x1, y, z)) for y, z in poly_yz]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    n = len(poly_yz)
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def boolean(target, cutter, op='DIFFERENCE'):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)

def arc(r, a0, a1, n, zc=0.0):
    """Sphere profile points, polar angle a0..a1 (deg from +Z)."""
    return [(r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), zc + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]

def check(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bad = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(); bb = [o.matrix_world @ Vector(v) for v in o.bound_box]; bm.free()
    lo = [min(v[i] for v in bb) for i in range(3)]; hi = [max(v[i] for v in bb) for i in range(3)]
    return f"{o.name}: nonmanifold={bad} vol={vol/1000:.1f}cm3 size={[round(h-l,1) for l,h in zip(lo,hi)]} z=[{lo[2]:.1f},{hi[2]:.1f}]"

def conn_outer_prof():
    """Connector outer lathe profile [(r, z rel CONN_Z)], top axis -> bottom face outer edge."""
    R = CONN_R
    a_top = math.degrees(math.asin(NECK_R / R))            # ball meets top shaft
    a_band = math.degrees(math.acos(1.9 / R))               # equator band edge
    prof = [(0, CONN_TOP + CONN_PIN_H), (CONN_PIN_R - 0.5, CONN_TOP + CONN_PIN_H), (CONN_PIN_R, CONN_TOP + CONN_PIN_H - 0.5),
            (CONN_PIN_R, CONN_TOP),                         # pin -> top ball
            (RING_R - 0.3, CONN_TOP), (RING_R, CONN_TOP - 0.3), (RING_R, CONN_TOP - 3.0),      # ring under top ball
            (NECK_R, CONN_TOP - 3.0 - (RING_R - NECK_R))]                                     # 45° underside -> shaft
    p0, p1, p2, p3 = (NECK_R, CONN_TOP - 5.0), (NECK_R, 17.0), (R, 15.0), (R, 0.0)
    bez = [tuple((1-t)**3 * a + 3*(1-t)**2*t * b + 3*(1-t)*t**2 * c_ + t**3 * d for a, b, c_, d in zip(p0, p1, p2, p3))
           for t in (i / 40 for i in range(41))]
    prof += [p for p in bez if p[1] > 1.9][1:]              # upper body: gradual flare ring -> equator (no shaft)
    prof += [(R + 0.7, 1.2), (R + 0.7, -1.2)]               # equator band
    prof += arc(R, 180 - a_band, 135, 18)                   # lower ball to 45° point
    z45 = prof[-1][1]
    prof += [(LOW_RING_R, z45), (LOW_RING_R, z45 - LOW_RING_H)]                       # ring under ball
    bez = [tuple((1-t)**3 * a + 3*(1-t)**2*t * b + 3*(1-t)*t**2 * c_ + t**3 * d for a, b, c_, d in zip(p0, p1, p2, p3))
           for p0, p1, p2, p3 in [((LOW_RING_R, z45 - LOW_RING_H), (LOW_RING_R - 2.0, z45 - LOW_RING_H - 2.0),
                                   (LOW_NECK_R, z45 - LOW_RING_H - 5.5), (LOW_NECK_R, z45 - LOW_RING_H - 11.5))]
           for t in (i / 24 for i in range(1, 25))]
    prof += bez                                             # neck: 45° start -> vertical (print-safe concave curve)
    prof += [(LOW_NECK_R + 0.8 * (1 - math.cos(math.radians(90 * i / 8))), CONN_BOT + 6.0 - 1.5 * math.sin(math.radians(90 * i / 8)))
             for i in range(9)]                             # straight neck (snakes here) -> curve out +0.8
    prof += [(LOW_NECK_R + 0.8, CONN_BOT + 0.4), (LOW_NECK_R + 0.4, CONN_BOT)]   # bottom ring band ~4.5 tall
    return prof
