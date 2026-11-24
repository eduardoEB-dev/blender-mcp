"""New snap cap + click bead in the cup opening. Cap is a separate object "Cap" seated on the cup.

Cup opening: r 36.83 from z 107.70 to 115.57, lip top flat at z 116.84 (outer r 41.91).
Bead (on cup): rounded ring BEAD_H proud of the opening wall, centered BEAD_Z.
Cap (revolved): rim sits on lip at z 116.84, plug PLUG_LEN deep (r PLUG_R, ~0.23 clearance)
with matching groove + lead-in chamfer, top plate TOP_T, raised top disc (BUMP_R x BUMP_H),
pull tab flush with top face at the back (+Y), straw hole moved to STRAW_ANG / STRAW_OFF.

Run: blender -b <file.blend> --python cap_fit.py   (saves in place)
"""
import bpy, bmesh, math, mathutils

OBJ = "New_Cup_NoFloats_Half"
CY = 41.91
R_OPEN, Z_LIP, R_OUT = 36.83, 116.84, 41.91
SEG = 360
CAP_R = 41.6            # cap outer radius: 0.3 clear of handle plates (flat at |x| = 41.91)

# retention: friction ribs on the cap plug against a slightly thicker cup rim (replaces snap bead/groove)
BEAD_Z, BEAD_H, BEAD_HW = Z_LIP - 2.0, 0.0, 1.0        # snap bead (0 = none)
OPEN_R = 36.63                                         # cup opening radius at the cap plug (orig 36.83: rim 0.2 thicker)
SLEEVE_Z0, SLEEVE_Z1 = 106.95, 115.3                   # thickened band (above the ledge .. below the mouth flare)
PLUG_LEN, PLUG_R, PLUG_WALL, LEAD = 9.64, 36.44, 2.0, 0.6   # plug 0.19 clear of OPEN_R
GROOVE_D, GROOVE_HW = 0.0, 1.2
RIB_ANGS = (30, 90, 150, 210, 270, 330)               # atan2(y-CY, x); avoids the pin bores at 0/180
RIB_PEAK, RIB_HW = OPEN_R + 0.06, 0.8                 # rib peak r (0.06 interference), half-width
RIB_Z0, RIB_Z1, RIB_RAMP = 107.5, 116.3, 1.0          # full-height ribs: span (covers fit zone 108.5-115.3), end ramp length
CAP_H, TOP_T, EDGE_R, SEAT_R = 13.36, 2.0, 2.0, 1.27  # body height above lip (11.0 -> 13.36: inside depth plug-bottom..top 21.0), top plate, edge rounds
NOTCH_ANG, NOTCH_W, NOTCH_H, NOTCH_D = 90.0, 8.0, 3.5, 3.0  # finger scoop at cap bottom edge: angle (90 = back), half-width, height, depth
BUMP_R, BUMP_H, BUMP_FILLET = 30.0, 0.0, 0.8           # raised top disc (0 = flat top; needs support when printed top-down)
LINE_Z, LINE_HW, LINE_D = 2.9, 0.4, 0.4                # decorative V-groove on side wall: depth below top, half-width, depth
PULL_TAB = False                                       # removed: too fragile
TAB_W, TAB_OUT, TAB_T, TAB_RC = 10.0, 6.0, 2.0, 3.0
STRAW_D, STRAW_OFF, STRAW_ANG = 9.5, 13.0, 225.0       # angle: atan2(y-CY, x) in degrees; 90 = back. off 13 = over 202 can-end opening (orig 14.15)
CAP_ONLY = True                                        # skip cup sleeve/bead/bore booleans (already applied to the cup)


def revolve(name, prof, seg=SEG):
    """closed (r, z) loop revolved around the cup axis; r==0 points collapse onto the axis."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-6:
            rings.append([bm.verts.new((0, CY, z))])
        else:
            rings.append([bm.verts.new((r * math.sin(2 * math.pi * k / seg), CY - r * math.cos(2 * math.pi * k / seg), z))
                          for k in range(seg)])
    n = len(rings)
    for i in range(n):
        A, B = rings[i], rings[(i + 1) % n]
        if len(A) == 1 and len(B) == 1: continue
        for k in range(seg):
            k1 = (k + 1) % seg
            if len(A) == 1: bm.faces.new((A[0], B[k1], B[k]))
            elif len(B) == 1: bm.faces.new((A[k], A[k1], B[0]))
            else: bm.faces.new((A[k], A[k1], B[k1], B[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def boolean(target, tool, op):
    md = target.modifiers.new("b", 'BOOLEAN'); md.operation = op; md.solver = 'EXACT'; md.object = tool
    nm = bpy.data.meshes.new_from_object(target.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old = target.data; target.modifiers.clear(); target.data = nm; nm.name = old.name
    bpy.data.meshes.remove(old)
    me = tool.data; bpy.data.objects.remove(tool); bpy.data.meshes.remove(me)


def bump(z, zc, hw):   # smooth 0..1..0 cosine bump
    t = (z - zc) / hw
    return 0.5 + 0.5 * math.cos(math.pi * t) if abs(t) < 1 else 0.0


def arc(c, rad, a0, a1, n):
    return [(c[0] + rad * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + rad * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


cup = bpy.data.objects[OBJ]
if cup.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = cup
    bpy.ops.object.mode_set(mode='OBJECT')
for ob in list(bpy.data.objects):
    if ob.name.startswith("Cap"): bpy.data.objects.remove(ob)

# --- thicker rim: sleeve inside the opening (r OPEN_R), 45deg lead-in at the top into the mouth flare
if not CAP_ONLY and OPEN_R < R_OPEN - 1e-6:
    t = R_OPEN + 0.12 - OPEN_R
    boolean(cup, revolve("Sleeve", [(R_OPEN + 0.12, SLEEVE_Z0), (R_OPEN + 0.12, SLEEVE_Z1 + t),
                                     (OPEN_R, SLEEVE_Z1), (OPEN_R, SLEEVE_Z0)]), 'UNION')

# --- bead on cup opening wall
N = 40
prof = [(R_OPEN + 0.4, BEAD_Z - BEAD_HW - 0.01)]
prof += [(R_OPEN - BEAD_H * bump(z, BEAD_Z, BEAD_HW), z)
         for z in (BEAD_Z - BEAD_HW + 2 * BEAD_HW * i / N for i in range(N + 1))]
prof += [(R_OPEN + 0.4, BEAD_Z + BEAD_HW + 0.01)]
if not CAP_ONLY and BEAD_H > 0:
    boolean(cup, revolve("Bead", prof), 'UNION')
# keep the handle-pin bores open where the bead crosses them (bore r 3.3 on X axis at pivot)
if not CAP_ONLY:
    bm = bmesh.new()
    for sgn in (1, -1):
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=3.3, radius2=3.3, depth=3.0)
        vs = g["verts"]
        bmesh.ops.rotate(bm, verts=vs, cent=(0, 0, 0), matrix=mathutils.Matrix.Rotation(math.pi / 2, 3, 'Y'))
        bmesh.ops.translate(bm, verts=vs, vec=(sgn * 36.5, 41.88, 111.76))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bme = bpy.data.meshes.new("BeadGap"); bm.to_mesh(bme); bm.free()
    gap = bpy.data.objects.new("BeadGap", bme); bpy.context.scene.collection.objects.link(gap)
    boolean(cup, gap, 'DIFFERENCE')

# --- cap profile (r, z), loop: top center -> top -> outer -> seat -> plug -> cavity -> back to axis
Z_T = Z_LIP + CAP_H
z_pb = Z_LIP - PLUG_LEN
r_in = PLUG_R - PLUG_WALL
P = [(0.0, Z_T + BUMP_H)]
if BUMP_H > 0:
    P += arc((BUMP_R - BUMP_FILLET, Z_T + BUMP_H - BUMP_FILLET), BUMP_FILLET, 90, 0, 8)[1:]
    P += [(BUMP_R, Z_T)]
P += arc((CAP_R - EDGE_R, Z_T - EDGE_R), EDGE_R, 90, 0, 16)
if LINE_D > 0:
    lz = Z_T - LINE_Z
    P += [(CAP_R, lz + LINE_HW), (CAP_R - LINE_D, lz), (CAP_R, lz - LINE_HW)]
P += arc((CAP_R - SEAT_R, Z_LIP + SEAT_R), SEAT_R, 0, -90, 10)
gz0, gz1 = BEAD_Z + GROOVE_HW, BEAD_Z - GROOVE_HW
P += [(PLUG_R, Z_LIP)]
P += [(PLUG_R - GROOVE_D * bump(z, BEAD_Z, GROOVE_HW), z)
      for z in (gz0 - (gz0 - gz1) * i / N for i in range(N + 1))]
P += [(PLUG_R, z_pb + LEAD), (PLUG_R - LEAD, z_pb), (r_in, z_pb), (r_in, Z_T - TOP_T), (0.0, Z_T - TOP_T)]
cap = revolve("Cap", P)

# --- friction ribs on the plug: full-height ribs (elliptical section) along the whole fit zone,
# cosine ramps at both ends so the cap slides on smoothly
NZ, NU = 60, 24
r0 = PLUG_R - 0.3                                     # section center (buried 0.3 inside the plug)
for ang in RIB_ANGS:
    a = math.radians(ang)
    rot = mathutils.Matrix.Rotation(a - math.pi / 2, 3, 'Z')
    c0 = mathutils.Vector((r0 * math.cos(a), CY + r0 * math.sin(a), 0))
    bm = bmesh.new(); rings = []
    for j in range(NZ + 1):
        z = RIB_Z0 + (RIB_Z1 - RIB_Z0) * j / NZ
        e = min(z - RIB_Z0, RIB_Z1 - z) / RIB_RAMP
        sc = 0.5 - 0.5 * math.cos(math.pi * min(max(e, 0.0), 1.0))
        ra = 0.25 + (RIB_PEAK - r0 - 0.25) * sc           # radial semi-axis: peak buried at ends
        rings.append([bm.verts.new(rot @ mathutils.Vector((RIB_HW * math.cos(2 * math.pi * k / NU),
                                                            ra * math.sin(2 * math.pi * k / NU), 0)) + c0 + mathutils.Vector((0, 0, z)))
                      for k in range(NU)])
    for j in range(NZ):
        for k in range(NU):
            bm.faces.new((rings[j][k], rings[j][(k + 1) % NU], rings[j + 1][(k + 1) % NU], rings[j + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rm = bpy.data.meshes.new("CapRib"); bm.to_mesh(rm); bm.free()
    rib = bpy.data.objects.new("CapRib", rm); bpy.context.scene.collection.objects.link(rib)
    boolean(cap, rib, 'UNION')

# --- pull tab at the back (+Y), flush with the top face
if PULL_TAB:
    bm = bmesh.new()
    o2 = [(-TAB_W / 2, CAP_R - 3)]
    o2 += arc((-TAB_W / 2 + TAB_RC, R_OUT + TAB_OUT - TAB_RC), TAB_RC, 180, 90, 8)
    o2 += arc((TAB_W / 2 - TAB_RC, R_OUT + TAB_OUT - TAB_RC), TAB_RC, 90, 0, 8)
    o2 += [(TAB_W / 2, CAP_R - 3)]
    vs = [bm.verts.new((x, CY + y, Z_T - TAB_T)) for x, y in o2]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert): v.co.z = Z_T
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tm = bpy.data.meshes.new("CapTab"); bm.to_mesh(tm); bm.free()
    tab = bpy.data.objects.new("CapTab", tm); bpy.context.scene.collection.objects.link(tab)
    boolean(cap, tab, 'UNION')

# --- straw hole
a = math.radians(STRAW_ANG)
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=STRAW_D / 2, radius2=STRAW_D / 2, depth=TOP_T + BUMP_H + 4)
bmesh.ops.translate(bm, verts=bm.verts, vec=(STRAW_OFF * math.cos(a), CY + STRAW_OFF * math.sin(a), Z_T))
sm = bpy.data.meshes.new("CapStraw"); bm.to_mesh(sm); bm.free()
straw = bpy.data.objects.new("CapStraw", sm); bpy.context.scene.collection.objects.link(straw)
boolean(cap, straw, 'DIFFERENCE')
# --- finger scoop: ellipsoid dish cut into the cap's bottom outer edge (pull from the back)
a = math.radians(NOTCH_ANG)
bm = bmesh.new()
g = bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1.0)
for v in bm.verts:
    v.co = mathutils.Vector((v.co.x * NOTCH_W, v.co.y * NOTCH_D, v.co.z * NOTCH_H))
rot = mathutils.Matrix.Rotation(a - math.pi / 2, 3, 'Z')            # local +Y -> radial outward
for v in bm.verts:
    v.co = rot @ v.co + mathutils.Vector((CAP_R * math.cos(a), CY + CAP_R * math.sin(a), Z_LIP))
nm_ = bpy.data.meshes.new("CapNotch"); bm.to_mesh(nm_); bm.free()
notch = bpy.data.objects.new("CapNotch", nm_); bpy.context.scene.collection.objects.link(notch)
boolean(cap, notch, 'DIFFERENCE')
cap.name = "Cap"; cap.data.name = "Cap"

# --- checks
for ob in (cup, cap):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    print(f"CAP {ob.name} verts {len(ob.data.vertices)} nonmanifold {sum(not e.is_manifold for e in bm.edges)}"
          + (f" vol {bm.calc_volume():.0f}" if ob is cap else ""))
    bm.free()
print(f"CAP top z {Z_T:.2f} (+bump {Z_T + BUMP_H:.2f}), plug bottom z {z_pb:.2f}, "
      f"plug clearance {OPEN_R - PLUG_R:.2f}, rib interference {RIB_PEAK - OPEN_R:.2f} radial")
bpy.ops.wm.save_mainfile()
print("CAP saved", bpy.data.filepath)
