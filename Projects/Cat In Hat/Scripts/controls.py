# Couch controls (ref Images/Couch.jpg): run after rigging.py (cuts couch slits + base cloud holes).
# v2 (2026-10-28): printed Ø2 rods broke (silk PLA, upright) -> all shafts = Ø1.75 filament (or 1/16" brass),
# cut by hand + glued into Ø2.4 holes (same fit as strings). Rod_* = preview only (Ref, NOT exported).
# Column: filament from cloud hole up, bent toward Cat (BEND point) into a blind hole in the wheel hub.
# Shifter / pedal rods: cloud hole -> knob / pedal pad socket. Pedal pads: slanted pad + vertical socket boss.
# Lever_R_Brass (linkage rod + 3 socket bosses) / Lever_L_Brass (1 boss): flat tongue into the couch crease slit,
# filament up from boss into knob. Blind holes that open on the bed (knobs, wheel hub) end in a 45° cone
# (no support inside). Cloud holes all Ø2.4 (column was Ø3.0, too loose); couch slits unchanged.
import bpy, bmesh, math
from mathutils import Vector, Matrix

exec(open(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Scripts\cloud_lib.py", encoding="utf-8").read())
FIL_R, HOLE_R = 0.875, 1.2               # Ø1.75 filament shaft (preview), Ø2.4 socket holes (fits 1.75 + glue, 1/16" brass)
KNOB_R = 2.2                              # ball knobs Ø4.4
KNOB_FLAT, KNOB_HOLE = 0.9, 1.2           # knob flat below center (bed ring 0.8 wide: 0.47 vanished in slicer), straight hole above flat (+ cone)
CONE_H = HOLE_R                           # 45° cone tip on bed-side blind holes
TONGUE_IN, TONGUE_T = 4.0, 1.8            # lever tongue depth into slit, thickness; bottom flattened
BOSS_R, BOSS_TOP = 2.0, 3.4               # lever socket bosses Ø4, top above crease
CTRL_Y = -32.0                            # cloud-pinned rods y: ~12.5 in front of seat edge -> leg room
PIN_D = 6.0                               # rod end depth into cloud hole (hole 0.5 deeper)
LEV_Y, CRZ = -21.7, 22.0                  # crease levers: rod y (in front of seat lip), crease z
BOSS_BACK = -19.7                         # boss back flat (seat lip at y -19.5 above the tongue)
COUCH_FRONT = -18.6                       # couch face at crease
PED_Z, PED_TILT, PED_T = 18.5, 40.0, 1.6  # pedal pad bottom z (on rod axis), face tilt (deg, toward Cat), pad thick
PED_BOSS_R, PED_BOSS_Z = 2.2, 16.3        # pedal socket boss Ø4.4, bottom z
PED_N = Vector((0, math.sin(math.radians(PED_TILT)), math.cos(math.radians(PED_TILT))))   # face normal: up + back
WHEEL_N = Vector((0, 0.866, 0.5))         # wheel faces Cat (+Y) + up; plane 30 deg from vertical (ref: near face-on)
WHEEL_R, WHEEL_TUBE, HUB_R, HUB_TOP = 6.5, 0.9, 2.2, 3.2   # hub boss Ø4.4, front face (horn cap) local z
HUB_FLAT, HUB_HOLE = -0.6, 1.8            # wheel flat print face (local z), straight hole depth above it (+ cone)
BEND = Vector((0, CTRL_Y, 40.3))          # column bend point (vertical -> wheel axis, 60°)
BEND_OUT = 2.5                            # straight filament from bend to hub face
ctl_c = coll("Controls"); ref = coll("Ref")
cuts = {}                                 # rod name -> (insert bottom, visible, insert top) (cut list)

def place(o, m):
    for v in o.data.vertices: v.co = m @ v.co
    o.data.update(); return o

def rod(name, p0, p1, r, seg=24):
    u = (p1 - p0)
    o = cyl(name, r, r, u.length, 0, ref, seg=seg)
    return place(o, Matrix.Translation(p0) @ u.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())

def fil(name, *pts, ins=(0, 0)):
    """Preview filament shaft through pts (polyline, bends get a ball). Ref only; logs cut length."""
    for i in range(len(pts) - 1): rod(name if i == 0 else f"{name}.{i}", pts[i], pts[i + 1], FIL_R)
    o = bpy.data.objects[name]
    for i in range(1, len(pts) - 1):                   # join bend segments into one preview object
        b = ball("_bend", pts[i], FIL_R); fuse(o, [b, bpy.data.objects[f"{name}.{i}"]])
    L = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
    cuts[name] = [ins[0], L - ins[0] - ins[1], ins[1]]
    return o

def ball(name, p, r):
    wipe(name)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    bmesh.ops.translate(bm, verts=bm.verts, vec=p)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); ref.objects.link(o); return o

def cone_hole(name, z0, depth, m=Matrix()):
    """Blind hole Ø2.4 from z0 - 1 up `depth`, then 45° cone tip (self-supporting when opening is on the bed)."""
    h = cyl(name, HOLE_R, HOLE_R, depth + 1, z0 - 1, ref, seg=24)
    fuse(h, [cyl("_tip", HOLE_R, 0.05, CONE_H, z0 + depth - 0.01, ref, seg=24)])
    return place(h, m)

def knob(name, c, kind='ball'):
    """Separate knob (own color print): flat bottom + blind cone-tip hole over shaft end. Returns shaft end z."""
    if kind == 'ball':
        o = ball(name, c, KNOB_R); ctl_c.objects.link(o); ref.objects.unlink(o); zf = c.z - KNOB_FLAT
    else:                                              # small round cap (ref: hand-brake lever top)
        o = cyl(name, 2.0, 2.0, 3.4, c.z - 1.6, ctl_c, seg=32); place(o, Matrix.Translation((c.x, c.y, 0)))
        zf = c.z - 1.6 + 0.01                          # top skin 0.8
    cut = box("_kflat", (10, 10, 10), (c.x, c.y, zf - 5), ref)
    boolean(o, cut, 'DIFFERENCE'); wipe("_kflat")
    h = cone_hole("_khole", zf, KNOB_HOLE, Matrix.Translation((c.x, c.y, 0)))
    boolean(o, h, 'DIFFERENCE'); wipe("_khole")
    return zf + KNOB_HOLE - 0.2                        # shaft stops 0.2 short of straight hole top

def fuse(target, pieces):
    for p in pieces:
        boolean(target, p, 'UNION'); wipe(p.name)
    return target

V = Vector
for o in [o for o in bpy.data.objects if o.name.startswith(("Controls_", "Column_", "Shifter_", "Wheel_", "Lever_", "Knob_", "Pedal", "Rod_"))]: wipe(o.name)
couch = bpy.data.objects["Couch_Red"]

# ---- cloud holes (column, shifter, pedal rods): vertical, PIN_D + 0.5 deep, radii as v1 printed ----
from mathutils.bvhtree import BVHTree
base = bpy.data.objects["BaseCloud"]
bvh = BVHTree.FromObject(base, bpy.context.evaluated_depsgraph_get())
def cloud_hole(x, y, hr):
    """Drills the vertical hole at (x, y) from the local cloud surface; returns shaft bottom point."""
    zs = bvh.ray_cast(V((x, y, 200)), V((0, 0, -1)))[0].z
    h = rod("_chole", V((x, y, zs - PIN_D - 0.5)), V((x, y, zs + 2)), hr)
    boolean(base, h, 'DIFFERENCE'); wipe("_chole")
    return V((x, y, zs - PIN_D))

# ---- steering wheel (built flat in local frame: normal +Z, flat side -Z on bed; hub boss = horn cap on front) ----
X = V((1, 0, 0)); Yl = WHEEL_N.cross(X)
hub_c = BEND + WHEEL_N * (BEND_OUT - HUB_FLAT)        # local origin: hub face BEND_OUT from bend
WM = Matrix.Translation(hub_c) @ Matrix((X, Yl, WHEEL_N)).transposed().to_4x4()
ring = revolve("Wheel_Brass", [(WHEEL_R + WHEEL_TUBE * math.cos(a), WHEEL_TUBE * math.sin(a))
                               for a in (2 * math.pi * k / 16 for k in range(16))], ctl_c, seg=64)
spokes = [cyl("_hub", HUB_R, HUB_R, HUB_TOP + 1.25, -1.25, ref, seg=32)]
for i, ang in enumerate((270, 30, 150)):            # one spoke up (local -Y = up the wheel), none toward column
    a = math.radians(ang); d = V((math.cos(a), math.sin(a), 0))
    spokes.append(rod(f"_spoke{i}", d * (HUB_R - 0.3), d * (WHEEL_R + 0.2), 0.7))
fuse(ring, spokes)
flat = box("_wflat", (40, 40, 10), (0, 0, HUB_FLAT - 5), ref)                  # flat print face
boolean(ring, flat, 'DIFFERENCE'); wipe("_wflat")
hole = cone_hole("_hubhole", HUB_FLAT, HUB_HOLE)                               # blind: opens on flat (bed) side
boolean(ring, hole, 'DIFFERENCE'); wipe("_hubhole")
place(ring, WM)
ring["print_up"] = tuple(WHEEL_N)                  # export: this axis -> +Z (flat side on bed)
col_bot = cloud_hole(0, CTRL_Y, HOLE_R)
fil("Rod_Column", col_bot, BEND, WM @ V((0, 0, HUB_FLAT + HUB_HOLE - 0.2)), ins=(PIN_D, HUB_HOLE - 0.2))

# ---- shifter ----
fil("Rod_Shifter", cloud_hole(-13.5, CTRL_Y - 1.5, HOLE_R),
    V((-13.5, CTRL_Y - 1.5, knob("Knob_Shifter_Silver", V((-13.5, CTRL_Y - 1.5, 39.2))))), ins=(PIN_D, KNOB_HOLE - 0.2))

# ---- pedals: slanted pad + vertical socket boss underneath (prints top face down, socket opens up) ----
RN = V((0, 0, 1)).rotation_difference(PED_N).to_matrix().to_4x4()
def slant_box(name, p, off, size):
    """Box in pedal frame (local Z = PED_N) whose bottom face is the plane at p + PED_N*off."""
    b = box(name, size, (0, 0, size[2] / 2), ref)
    return place(b, Matrix.Translation(p + PED_N * off) @ RN)
for nm, rn, x, kind in (("Pedal_Square_Brass", "Rod_PedalS", -5.5, 'sq'), ("Pedal_Round_Brass", "Rod_PedalR", 4.5, 'rd')):
    p = V((x, CTRL_Y, PED_Z))
    pad = box(nm, (5.0, 5.0, PED_T), (0, 0, PED_T / 2), ctl_c) if kind == 'sq' else cyl(nm, 3.0, 3.0, PED_T, 0, ctl_c, seg=40)
    if pad.users_collection[0] != ctl_c: ctl_c.objects.link(pad); ref.objects.unlink(pad)
    place(pad, Matrix.Translation(p) @ RN)
    bs = cyl("_pboss", PED_BOSS_R, PED_BOSS_R, PED_Z + 3 - PED_BOSS_Z, PED_BOSS_Z, ref, seg=32)
    place(bs, Matrix.Translation((x, CTRL_Y, 0)))
    top = slant_box("_pbtop", p, PED_T / 2, (20, 20, 10))                  # boss ends inside pad
    boolean(bs, top, 'DIFFERENCE'); wipe("_pbtop")
    fuse(pad, [bs])
    sk = cyl("_psock", HOLE_R, HOLE_R, 8, PED_BOSS_Z - 1, ref, seg=24)     # socket: vertical, ceiling parallel to pad
    place(sk, Matrix.Translation((x, CTRL_Y, 0)))
    top = slant_box("_pstop", p, PED_T - 0.6, (20, 20, 10))                # 0.6 top skin
    boolean(sk, top, 'DIFFERENCE'); wipe("_pstop")
    boolean(pad, sk, 'DIFFERENCE'); wipe("_psock")
    zc = PED_Z + (PED_T - 0.6) / PED_N.z - FIL_R * math.tan(math.radians(PED_TILT))   # ceiling low edge over shaft
    fil(rn, cloud_hole(x, CTRL_Y, HOLE_R), V((x, CTRL_Y, zc - 0.2)), ins=(PIN_D, zc - 0.2 - PED_BOSS_Z))
    pad["print_up"] = tuple(-PED_N)                                  # top face on bed, socket up

# ---- crease levers (tongue along +Y into couch slit; socket bosses on linkage, filament up into knobs) ----
def lever_part(name, link, span, xs, extras):
    o = rod(name, *link) if link else box(name, (0.1, 0.1, 0.1), (xs[0], LEV_Y, CRZ), ref)
    ctl_c.objects.link(o); ref.objects.unlink(o)
    y0, y1 = LEV_Y, COUCH_FRONT + TONGUE_IN                                 # tongue: rod line -> into slit
    pieces = [box("_tongue", (span[1] - span[0], y1 - y0, TONGUE_T), ((span[0] + span[1]) / 2, (y0 + y1) / 2, CRZ), ref)]
    for i, x in enumerate(xs):
        b = cyl(f"_boss{i}", BOSS_R, BOSS_R, BOSS_TOP + 1, CRZ - 1, ref, seg=32); place(b, Matrix.Translation((x, LEV_Y, 0)))
        pieces.append(b)
    fuse(o, pieces + extras)
    cut = box("_lflat", (80, 40, 10), (0, -15, CRZ - 0.6 - 5), ref)         # flat bottom for upright print
    boolean(o, cut, 'DIFFERENCE'); wipe("_lflat")
    cut = box("_lback", (80, 10, 10), (0, BOSS_BACK + 5, CRZ + TONGUE_T / 2 + 0.05 + 5), ref)   # clear seat lip
    boolean(o, cut, 'DIFFERENCE'); wipe("_lback")
    for x in xs:                                                           # sockets open up: 0.6 floor
        h = cyl("_lsock", HOLE_R, HOLE_R, BOSS_TOP + 1, CRZ, ref, seg=24); place(h, Matrix.Translation((x, LEV_Y, 0)))
        boolean(o, h, 'DIFFERENCE'); wipe("_lsock")
    return o

SPAN_R, SPAN_L = (5.0, 15.0), (-11.0, -8.0)  # tongue / slit x spans (clear of linkage end balls)
LEVERS = [("Rod_R1", 5.8, "Knob_R1_Silver", 34.2, 'ball'), ("Rod_R2", 9.6, "Knob_R2_Dark", 37.2, 'ball'),
          ("Rod_R3", 13.4, "Knob_R3_Silver", 41.0, 'cap'),              # hand brake (straight now, cap on top)
          ("Rod_L", -9.5, "Knob_L_Dark", 32.7, 'ball')]
for rn, x, kn, kz, kind in LEVERS:
    fil(rn, V((x, LEV_Y, CRZ + 0.2)), V((x, LEV_Y, knob(kn, V((x, LEV_Y, kz)), kind))), ins=(BOSS_TOP - 0.2, KNOB_HOLE - 0.2))
lever_part("Lever_R_Brass", (V((4.0, LEV_Y, CRZ)), V((16.8, LEV_Y, CRZ)), 1.0), SPAN_R, (5.8, 9.6, 13.4),
           [ball("_end", V((16.8, LEV_Y, CRZ)), 1.4), ball("_end0", V((4.0, LEV_Y, CRZ)), 1.2)])
lever_part("Lever_L_Brass", None, SPAN_L, (-9.5,), [])

# ---- couch: slits along the crease for lever tongues (tongue + CLR, 0.5 deeper; cut from outside) ----
zb, zt = CRZ - 0.6 - CLR, CRZ + TONGUE_T / 2 + CLR                          # tongue bottom is flattened
for i, (xa, xb) in enumerate((SPAN_R, SPAN_L)):
    y0, y1 = COUCH_FRONT - 3.0, COUCH_FRONT + TONGUE_IN + 0.5
    h = box(f"_slit{i}", (xb - xa + 2 * CLR, y1 - y0, zt - zb), ((xa + xb) / 2, (y0 + y1) / 2, (zb + zt) / 2), ref)
    boolean(couch, h, 'DIFFERENCE'); wipe(h.name)

print("base cloud pinches split", split_pinches(base)); check(base)
for o in [couch] + list(ctl_c.objects):
    split_pinches(o); check(o)
bend_r = 1.5                                                                 # column bend: arc shortens path
cuts["Rod_Column"][1] -= bend_r * (2 * math.tan(math.radians(30)) - math.radians(60))
for k, (a, v, b) in cuts.items(): print(f"{k:12s} insert {a:.1f} + visible {v:.1f} + insert {b:.1f} = cut {a + v + b:.1f} mm")
print(f"Rod_Column bend 60° at {(BEND - col_bot).length:.1f} mm from bottom end")
