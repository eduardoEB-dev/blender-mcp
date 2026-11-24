"""Snap-fit handle pins: rework both pivot holes in the cup + build new pin as separate object.

Handle end plate (PrevSTL/handle.stl): 2.29 web against the wall with 10.8 hole riding on the
cup's 10.16 pivot ring (protrudes to |x|=44.45); 13.0 x 4.06 counterbore outside (to |x|=48.26).
Pin can't pass through into the cup: the Cap's plug fills the lip there. So the barb
snaps into a groove inside the hole instead.

Cup hole (each side, axis along X at y=PIVOT_Y, z=PIVOT_Z):
  bore HOLE_D with CHAMFER lead-in at the ring face, groove GROOVE_D from depth
  GROOVE_AT to GROOVE_AT+GROOVE_W (barb catches its outer face).
Pin (object "HandlePin", placed on +X side; print 2):
  domed head HEAD_D x HEAD_T seated on the ring face (web gets 44.45-44.2=0.25 play),
  flush with handle outer face; slotted shaft SHAFT_D with barb BARB_D.

Run: blender -b <file.blend> --python handle_pin_fit.py   (saves in place)
"""
import bpy, bmesh, math, mathutils

OBJ = "New_Cup_NoFloats_Half"
PIVOT_Y, PIVOT_Z = 41.88, 111.76
RING_FACE = 44.45          # |x| of pivot ring face
WALL_IN = 36.83            # |x| of inner lip face

HOLE_D, CHAMFER = 6.6, 0.4
GROOVE_D, GROOVE_AT, GROOVE_W = 7.8, 5.0, 1.8

HEAD_D, HEAD_T, HEAD_FILLET = 12.4, 3.8, 0.8   # counterbore 13.0 deep to 48.26
SHAFT_D = 6.3
BARB_D, BARB_TIP_D, BARB_LEN = 7.4, 5.8, 1.5
SLOT_W, SLOT_LEN = 1.4, 5.5
SEG = 96


def revolve(bm, prof, seg=SEG):
    """prof: [(r, a)] along axis a, first/last r=0 (closed solid). returns verts rings."""
    inner = prof[1:-1]
    a0, a1 = prof[0][1], prof[-1][1]
    c0 = bm.verts.new((a0, 0, 0)); c1 = bm.verts.new((a1, 0, 0))
    rings = [[bm.verts.new((a, r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)))
              for r, a in inner] for k in range(seg)]
    for k in range(seg):
        A, B = rings[k], rings[(k + 1) % seg]
        for i in range(len(inner) - 1):
            bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        bm.faces.new((c0, B[0], A[0])); bm.faces.new((c1, A[-1], B[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def apply_bool(o, cutter, op):
    mod = o.modifiers.new("b", 'BOOLEAN'); mod.operation = op; mod.solver = 'EXACT'; mod.object = cutter
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old = o.data; o.modifiers.clear(); o.data = me; me.name = old.name; bpy.data.meshes.remove(old)


o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')

# --- hole cutter in local frame: axis +X = depth into wall from ring face (x' = RING_FACE - |x|)
rh, rg = HOLE_D / 2, GROOVE_D / 2
d_end = RING_FACE - WALL_IN + 0.5
prof = [(0, -2.0), (rh + CHAMFER + 2.0, -2.0), (rh + CHAMFER, 0.0), (rh, CHAMFER),
        (rh, GROOVE_AT), (rg, GROOVE_AT), (rg, GROOVE_AT + GROOVE_W - (rg - rh)),
        (rh, GROOVE_AT + GROOVE_W), (rh, d_end), (0, d_end)]       # groove deep side 45deg
bm = bmesh.new(); revolve(bm, prof)
side = bm.copy()
for b, sgn in ((bm, 1), (side, -1)):
    for v in b.verts:
        d, y, z = v.co
        v.co = (sgn * (RING_FACE - d), PIVOT_Y + y, PIVOT_Z + z)
    if sgn > 0: bmesh.ops.reverse_faces(b, faces=b.faces)   # x = FACE - d is a reflection
cme = bpy.data.meshes.new("PinHoles"); bm.to_mesh(cme)
tmp = bpy.data.meshes.new("tmp"); side.to_mesh(tmp)
bmj = bmesh.new(); bmj.from_mesh(cme); bmj.from_mesh(tmp); bmj.to_mesh(cme)
for b in (bm, side, bmj): b.free()
bpy.data.meshes.remove(tmp)
cutter = bpy.data.objects.new("PinHoles", cme); bpy.context.scene.collection.objects.link(cutter)
apply_bool(o, cutter, 'DIFFERENCE')
bpy.data.objects.remove(cutter); bpy.data.meshes.remove(cme)

# --- pin, local axis +X pointing into the cup, origin at ring face
head_under = 0.0                                     # seated on ring face
head_top = head_under - HEAD_T
catch = GROOVE_AT + 0.2                              # barb catch face just inside groove
tip = catch + BARB_LEN
rH, rSh, rB, rT = HEAD_D / 2, SHAFT_D / 2, BARB_D / 2, BARB_TIP_D / 2
f = HEAD_FILLET
prof = [(0, head_top)]
for i in range(1, 9):                                # domed/filleted head top edge
    a = math.pi / 2 * i / 8
    prof.append((rH - f + f * math.sin(a), head_top + f - f * math.cos(a)))
prof += [(rH, head_under), (rSh, head_under), (rSh, catch),
         (rB, catch), (rT, tip), (0, tip)]
bm = bmesh.new(); revolve(bm, prof)
pme = bpy.data.meshes.new("HandlePin"); bm.to_mesh(pme); bm.free()
pin = bpy.data.objects.new("HandlePin", pme); bpy.context.scene.collection.objects.link(pin)
# slot through barb end
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    v.co = (tip + 0.5 - (SLOT_LEN + 0.5) * (0.5 - v.co.x), v.co.y * SLOT_W, v.co.z * (BARB_D + 2))
sme = bpy.data.meshes.new("Slot"); bm.to_mesh(sme); bm.free()
slot = bpy.data.objects.new("Slot", sme); bpy.context.scene.collection.objects.link(slot)
apply_bool(pin, slot, 'DIFFERENCE')
bpy.data.objects.remove(slot); bpy.data.meshes.remove(sme)
for ob in list(bpy.data.objects):
    if ob.name.startswith("HandlePin") and ob is not pin: bpy.data.objects.remove(ob)
pin.name = "HandlePin"
# place on +X pivot: local +X (into cup) -> world -X
pin.data.transform(mathutils.Matrix.Translation((RING_FACE, PIVOT_Y, PIVOT_Z)) @
                   mathutils.Matrix.Rotation(math.pi, 4, 'Z'))
pin.data.update()

bm = bmesh.new(); bm.from_mesh(o.data)
print(f"PIN cup verts {len(o.data.vertices)} nonmanifold {sum(not e.is_manifold for e in bm.edges)}")
bm.free(); bm = bmesh.new(); bm.from_mesh(pin.data)
print(f"PIN pin nonmanifold {sum(not e.is_manifold for e in bm.edges)} vol {bm.calc_volume():.1f} "
      f"x {min(v.co.x for v in pin.data.vertices):.2f}..{max(v.co.x for v in pin.data.vertices):.2f} "
      f"head_under {RING_FACE - head_under:.2f} catch at x {RING_FACE - catch:.2f}")
bm.free()
bpy.ops.wm.save_mainfile()
print("PIN saved", bpy.data.filepath)
