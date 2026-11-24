"""Soften both handle pivot rings: curved (trumpet) entry into the pin hole + rounded outer
face edge, so the ring reads as a rounded dome instead of a flat-faced cylinder.
Ring OD (10.16, handle bearing) and face plane (|x| = 44.45, pin head seat) unchanged.
Run after handle_pin_fit.py.

Run: blender -b <file.blend> --python pivot_round.py   (saves in place)
"""
import bpy, bmesh, math

OBJ = "New_Cup_NoFloats_Half"
PIVOT_Y, PIVOT_Z = 41.88, 111.76
FACE = 44.45
HOLE_R, RING_R = 3.3, 5.08
R_IN, R_OUT_EDGE = 0.8, 0.5        # entry round, outer edge round
SEG = 128


def arc(c, rad, a0, a1, n=12):
    return [(c[0] + rad * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + rad * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# cutter profile (r, u) with u = |x|: material above the rounded face is removed
prof = [(HOLE_R - 0.1, FACE - R_IN - 0.05)]
prof += arc((HOLE_R + R_IN, FACE - R_IN), R_IN, 180, 90)
prof += arc((RING_R - R_OUT_EDGE, FACE - R_OUT_EDGE), R_OUT_EDGE, 90, 0)
prof += [(RING_R + 0.4, FACE - R_OUT_EDGE), (RING_R + 0.4, FACE + 1.0), (HOLE_R - 0.1, FACE + 1.0)]

# bottom of ring: original flat 55deg bevel -> progressive convex curve (side profile).
# (u, w): u = |x|, w = depth below pivot axis. Quadratic Bezier: leaves the face going
# straight down (vertical tangent) at w = W_F, meets ring bottom (OD) at 45deg -> no support.
W_F = 1.6
F, W = (FACE, W_F), (42.454, RING_R)
C = (FACE, W[1] - (FACE - W[0]))                   # tangent intersection (45deg line from W)
assert C[1] > W_F, "W_F must be above the control point"
curve = [((1 - t) ** 2 * F[0] + 2 * t * (1 - t) * C[0] + t * t * W[0],
          (1 - t) ** 2 * F[1] + 2 * t * (1 - t) * C[1] + t * t * W[1]) for t in (i / 32 for i in range(33))]
ang = [math.degrees(math.atan2(abs(curve[i + 1][1] - curve[i][1]), abs(curve[i + 1][0] - curve[i][0])))
       for i in range(32)]
print(f"PIVOT bottom curve slope from horizontal: {min(ang):.0f}..{max(ang):.0f} deg")
bevel = curve + [(W[0], RING_R + 1.5), (FACE + 1.5, RING_R + 1.5), (FACE + 1.5, W_F)]

def make_obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    ob = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(ob)
    return ob


def ring_annulus(name, r0, r1, u0, u1):
    bm = bmesh.new()
    prof_a = [(r0, u0), (r1, u0), (r1, u1), (r0, u1)]
    for s in (1, -1):
        rings = [[bm.verts.new((s * u, PIVOT_Y + r * math.cos(2 * math.pi * k / SEG), PIVOT_Z + r * math.sin(2 * math.pi * k / SEG)))
                  for k in range(SEG)] for r, u in prof_a]
        for i in range(4):
            A_, B_ = rings[i], rings[(i + 1) % 4]
            for k in range(SEG):
                bm.faces.new((A_[k], A_[(k + 1) % SEG], B_[(k + 1) % SEG], B_[k]))
    return make_obj(name, bm)


# fill: restore full ring (slightly inset -> no coplanar faces), then cut the new bottom curve
fill_ring = ring_annulus("PivotFill", HOLE_R + 0.05, RING_R - 0.01, 41.0, FACE - 0.01)
bm = bmesh.new()
for s in (1, -1):
    vs = [bm.verts.new((s * u, PIVOT_Y - 6.5, PIVOT_Z - w)) for u, w in bevel]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert): v.co.y = PIVOT_Y + 6.5
cut_bevel = make_obj("PivotBevel", bm)

bm = bmesh.new()                                   # cutter 2: rounded face + hole entry
for s in (1, -1):
    rings = [[bm.verts.new((s * u, PIVOT_Y + r * math.cos(2 * math.pi * k / SEG), PIVOT_Z + r * math.sin(2 * math.pi * k / SEG)))
              for k in range(SEG)] for r, u in prof]
    n = len(rings)
    for i in range(n):
        A_, B_ = rings[i], rings[(i + 1) % n]
        for k in range(SEG):
            bm.faces.new((A_[k], A_[(k + 1) % SEG], B_[(k + 1) % SEG], B_[k]))
cut_round = make_obj("PivotRound", bm)

o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')
for cutter, op in ((fill_ring, 'UNION'), (cut_bevel, 'DIFFERENCE'), (cut_round, 'DIFFERENCE')):
    nv = len(o.data.vertices)
    md = o.modifiers.new("b", 'BOOLEAN'); md.operation = op; md.solver = 'EXACT'; md.object = cutter
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    assert len(me.vertices) > 0.9 * nv, f"boolean with {cutter.name} lost geometry ({nv} -> {len(me.vertices)})"
    old = o.data; o.modifiers.clear(); o.data = me; me.name = old.name; bpy.data.meshes.remove(old)
    cm = cutter.data; bpy.data.objects.remove(cutter); bpy.data.meshes.remove(cm)

bm = bmesh.new(); bm.from_mesh(o.data)
print(f"PIVOT cup verts {len(o.data.vertices)} nonmanifold {sum(not e.is_manifold for e in bm.edges)}")
bm.free()
bpy.ops.wm.save_mainfile()
print("PIVOT saved", bpy.data.filepath)
