# Key Light (reg) full-ring v1 CORNER COUPON v2 (R57) (top-right corner).
# Face plate covers whole bezel (outer edge -> diffuser edge), sleeve down the side,
# 6 flex tabs w/ teeth hooking behind the 1/8" face rim into the notches.
# Teeth phase sweep (notch positions unknown): IDs 1-2 top edge, 3-4 side edge,
# 2nd of each pair shifted +P/2 (3.15) vs fin pitch 6.3. User reports which IDs click in.
# Mid of every side = solid 1/4" mount block -> keep clear. Side blocks ~3.5" from corners (unsure).
# blender -b --factory-startup -P corner_coupon_v1.py -- <stl_out> <blend_out> <render_png>
# Light coords: z=0 bezel front face, z<0 into light. r = outward offset from light outline.
import bpy, bmesh, sys, os, math
from mathutils import Vector

stl_out, blend_out, render_png = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(os.path.dirname(stl_out), exist_ok=True)

W, H = 351.0, 252.4          # light front outline (13 13/16 x 9 15/16)
R = 57.0                     # v2: coupon v1 R68 rode out (strip 1.6-4.8); bracket1/2 arcs + bezel 15.6 -> R55-57
A, B = W / 2, H / 2
BEZEL = 15.9                 # 5/8" outer edge -> diffuser
CLR = 0.3                    # sleeve inner clearance
WALL = 2.2                   # sleeve / tab thickness
PLATE = 2.0                  # face plate thickness
RIM = 3.2                    # face rim before notches (1/8")
SLEEVE = 14.5                # sleeve depth (rim 3.2 + notch 11.1)
T_D = 4.0                    # tooth reach into notch (notch 6.35 at front)
T_W = 1.6                    # tooth width (gap ~4.8): catch band 3.2 -> 2 phases cover pitch
T_PLAY = 0.2                 # tooth front face behind rim
SLIT = 1.0

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001

# --- path: top-right quadrant, s=0 at top centre going clockwise -------------
L1 = A - R; LA = math.pi * R / 2; L2 = B - R
def frame(s):
    """point on outline + outward normal at arc length s (may run past quadrant on straights)"""
    if s <= L1:
        return Vector((s, B)), Vector((0, 1))
    if s <= L1 + LA:
        t = (s - L1) / R
        n = Vector((math.sin(t), math.cos(t)))
        return Vector((L1, L2)) + n * R, n
    y = L2 - (s - L1 - LA)
    return Vector((A, y)), Vector((1, 0))

def s_top(x): return x
def s_side(y): return L1 + LA + (L2 - y)

def samples(s0, s1):
    ss = {s0, s1}
    for k in range(65):
        v = L1 + LA * k / 64
        if s0 < v < s1: ss.add(v)
    return sorted(ss)

def sweep(bm, s0, s1, prof):
    """prof: convex (r,z) loop. Closed solid swept along path."""
    rings = []
    for s in samples(s0, s1):
        p, n = frame(s)
        rings.append([bm.verts.new((p.x + n.x * r, p.y + n.y * r, z)) for r, z in prof])
    m = len(prof)
    for a, b in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])

def mk(name, fn):
    bm = bmesh.new(); fn(bm)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

def boolean(base, other, op):
    m = base.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.solver = 'EXACT'; m.object = other
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(other, do_unlink=True)

S0, S1 = s_top(12.0), s_side(12.0)      # coupon extent
ro, ri = CLR + WALL, CLR

body = mk('Coupon', lambda bm: sweep(bm, S0, S1,      # sleeve + face plate, one L profile
    [(ri, -SLEEVE), (ro, -SLEEVE), (ro, PLATE), (-BEZEL, PLATE), (-BEZEL, 0), (ri, 0)]))

# tabs: (s_root, s_end, id). tooth at s_end - 2.5. phase step 2.1 between consecutive.
P = 6.3
tx_top = [40.0, 40.0 + 4 * P + P / 2]          # x of teeth, top edge (run between mid block and ~3.5" block)
ty_side = [52.0, 52.0 - 4 * P - P / 2]         # y of teeth, side edge
tabs = []
for i, x in enumerate(tx_top):
    se = s_top(x) + 2.5; tabs.append((se - 24.0, se, i + 1, s_top(x)))
for i, y in enumerate(ty_side):
    se = s_side(y) + 2.5; tabs.append((se - 24.0, se, i + 3, s_side(y)))
Z_TOP = -1.2
for sr, se, _, _ in tabs:
    sl = mk('slitA', lambda bm: sweep(bm, sr, se + SLIT, [(ri - 0.5, Z_TOP), (ro + 0.5, Z_TOP), (ro + 0.5, Z_TOP + SLIT), (ri - 0.5, Z_TOP + SLIT)]))
    boolean(body, sl, 'DIFFERENCE')
    sl = mk('slitB', lambda bm: sweep(bm, se, se + SLIT, [(ri - 0.5, -SLEEVE - 1), (ro + 0.5, -SLEEVE - 1), (ro + 0.5, Z_TOP + 0.5), (ri - 0.5, Z_TOP + 0.5)]))
    boolean(body, sl, 'DIFFERENCE')

zf = -RIM - T_PLAY
for sr, se, n, st in tabs:
    th = mk('tooth', lambda bm: sweep(bm, st - T_W / 2, st + T_W / 2,
        [(ri + 0.6, zf), (ri + 0.6, zf - 6.5), (-T_D, zf - 1.8), (-T_D, zf)]))
    boolean(body, th, 'UNION')
    # pull grip ridge on outside at free end
    gr = mk('grip', lambda bm: sweep(bm, se - 3.0, se - 0.5, [(ro - 0.1, -SLEEVE + 0.4), (ro + 1.6, -SLEEVE + 0.4), (ro + 1.6, -SLEEVE + 4), (ro - 0.1, -SLEEVE + 4)]))
    boolean(body, gr, 'UNION')
    # raised ID number on outer face, mid tab
    p, nrm = frame((sr + se) / 2 - 2)
    cu = bpy.data.curves.new(f'id{n}', 'FONT'); cu.body = str(n)
    cu.size = 6.0; cu.extrude = 0.3; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    t = bpy.data.objects.new(f'id{n}', cu); sc.collection.objects.link(t)
    ang = math.atan2(nrm.y, nrm.x)
    t.rotation_euler = (math.pi / 2, 0, ang + math.pi / 2)
    t.location = (p.x + nrm.x * (ro + 0.15), p.y + nrm.y * (ro + 0.15), -7.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tm = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); tm.transform(t.matrix_world)
    bpy.data.objects.remove(t, do_unlink=True)
    to = bpy.data.objects.new('txt', tm); sc.collection.objects.link(to)
    boolean(body, to, 'UNION')
def nm(tag):
    bm = bmesh.new(); bm.from_mesh(body.data)
    print('NM', tag, sum(1 for e in bm.edges if not e.is_manifold)); bm.free()
nm('final')

# print orientation: face plate on bed
body.data.transform(__import__('mathutils').Matrix.Diagonal((1, -1, -1, 1)))
body.data.transform(__import__('mathutils').Matrix.Translation((0, 0, PLATE)))
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.wm.stl_export(filepath=stl_out, export_selected_objects=True)
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print('BBOX', [round(min(v[i] for v in bb), 1) for i in range(3)], [round(max(v[i] for v in bb), 1) for i in range(3)])
print('TEETH top x', [round(x, 1) for x in tx_top], 'side y', [round(y, 1) for y in ty_side])

# render preview (flip back to light orientation, view from outside corner)
body.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -PLATE)))
body.data.transform(__import__('mathutils').Matrix.Diagonal((1, -1, -1, 1)))
m = bpy.data.materials.new('petg'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.9, 0.35, 0.05, 1)
body.data.materials.append(m)
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in eng else 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.36, 0.4, 1)
L = bpy.data.lights.new('L', 'SUN'); L.energy = 4; lo = bpy.data.objects.new('L', L)
lo.rotation_euler = (0.9, 0.3, 0.8); sc.collection.objects.link(lo)
cam = bpy.data.cameras.new('c'); cam.lens = 40; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
co.location = (A + 140, B + 160, -150)
d = Vector((A - 40, B - 40, -6)) - co.location
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
sc.render.filepath = render_png
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
