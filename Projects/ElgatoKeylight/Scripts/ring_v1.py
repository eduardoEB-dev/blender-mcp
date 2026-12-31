# Key Light (reg) FULL RING v1: 4 corner pieces, in-plane dovetails in face plate, push together along z.
# Based on corner_coupon_v2 (R57 confirmed, teeth confirmed). NEW: sleeve straight 6/16" (9.5) from front,
# then slopes inward SLOPE deg (light sides taper toward back, all 4 sides).
# Grid = separate insert later (ring is final part).
# blender -b --factory-startup -P ring_v1.py -- <stl_dir> <blend_out> <render_dir>
# Light coords: z=0 bezel front face, z<0 into light. r = outward offset from light outline.
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

stl_dir, blend_out, render_dir = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(stl_dir, exist_ok=True); os.makedirs(render_dir, exist_ok=True)

W, H = 351.0, 252.4
R = 57.0
A, B = W / 2, H / 2
BEZEL = 15.9
CLR, WALL, PLATE = 0.3, 2.2, 2.0
RIM, SLEEVE = 3.2, 14.5
K = 9.5                      # straight part from front (6/16")
SLOPE = 12.0                 # deg inward after K (est; taper 4-5.5/side, photo ~15)
TS = math.tan(math.radians(SLOPE))
T_D, T_W, T_PLAY, SLIT = 4.0, 1.6, 0.2, 1.0
DT_C, DT_NECK, DT_HEAD, DT_LEN, DT_CLR = -BEZEL / 2, 5.0, 8.0, 6.0, 0.15

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001

L1 = A - R; LA = math.pi * R / 2; L2 = B - R
SE = L1 + LA + L2            # side joint (y=0)
def frame(s):
    if s <= L1:
        return Vector((s, B)), Vector((0, 1))
    if s <= L1 + LA:
        t = (s - L1) / R
        n = Vector((math.sin(t), math.cos(t)))
        return Vector((L1, L2)) + n * R, n
    return Vector((A, L2 - (s - L1 - LA))), Vector((1, 0))
def s_top(x): return x
def s_side(y): return L1 + LA + (L2 - y)

def samples(s0, s1):
    ss = {s0, s1}
    for k in range(97):
        v = L1 + LA * k / 96
        if s0 < v < s1: ss.add(v)
    return sorted(ss)

def sweep(bm, s0, s1, prof):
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

def prism(bm, xy, z0, z1):
    lo = [bm.verts.new((x, y, z0)) for x, y in xy]
    hi = [bm.verts.new((x, y, z1)) for x, y in xy]
    n = len(xy)
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))

def mk(name, fn):
    bm = bmesh.new(); fn(bm)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

def boolean(base, other, op, solver='MANIFOLD'):
    m = base.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.solver = solver; m.object = other
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(other, do_unlink=True)

def off(z):                  # inward shift of sleeve at depth z
    return max(0.0, (-K - z)) * TS
ri, ro = CLR, CLR + WALL

def dovetail_sr(sign, grow):
    """(s_rel, r) trapezoid: neck at s_rel=0, head at s_rel=sign*DT_LEN."""
    hn, hh = DT_NECK / 2 + grow, DT_HEAD / 2 + grow
    e = 0.5 * sign            # small overlap back into piece / past head
    return [(-e, DT_C - hn), (sign * (DT_LEN + (grow and 0.3)), DT_C - hh),
            (sign * (DT_LEN + (grow and 0.3)), DT_C + hh), (-e, DT_C + hn)]

def top_xy(pts):  return [(s, B + r) for s, r in pts]          # joint at x=0
def side_xy(pts): return [(A + r, -s) for s, r in pts]         # joint at y=0, s_rel=+ means y<0

def quad(name, top_j, side_j):
    body = mk(name, lambda bm: sweep(bm, 0.0, SE,
        [(ri - off(-SLEEVE), -SLEEVE), (ro - off(-SLEEVE), -SLEEVE), (ro, -K), (ro, PLATE),
         (-BEZEL, PLATE), (-BEZEL, 0), (ri, 0), (ri, -K)]))
    # dovetails: tongue sticks past joint into neighbour; groove cut into this piece
    for j, conv, sgn in ((top_j, top_xy, -1), (side_j, side_xy, +1)):
        if j == 'T':
            pts = conv(dovetail_sr(sgn, 0.0))
            if conv is side_xy: pts = pts[::-1]
            t = mk('tg', lambda bm: prism(bm, pts, 0.0, PLATE)); boolean(body, t, 'UNION', 'MANIFOLD')  # EXACT drops body on coplanar faces
        else:
            pts = conv(dovetail_sr(-sgn, DT_CLR))
            if conv is side_xy: pts = pts[::-1]
            g = mk('gv', lambda bm: prism(bm, pts, -1.0, PLATE + 1.0)); boolean(body, g, 'DIFFERENCE')
    P = 6.3
    tabs = []
    for x in (40.0, 40.0 + 4 * P + P / 2):
        se = s_top(x) + 2.5; tabs.append((se - 24.0, se, s_top(x)))
    for y in (52.0, 52.0 - 4 * P - P / 2):
        se = s_side(y) + 2.5; tabs.append((se - 24.0, se, s_side(y)))
    Z_TOP = -1.2
    for sr, se, _ in tabs:
        sl = mk('slA', lambda bm: sweep(bm, sr, se + SLIT, [(ri - 0.5, Z_TOP), (ro + 0.5, Z_TOP), (ro + 0.5, Z_TOP + SLIT), (ri - 0.5, Z_TOP + SLIT)]))
        boolean(body, sl, 'DIFFERENCE')
        sl = mk('slB', lambda bm: sweep(bm, se, se + SLIT, [(ri - 2.0, -SLEEVE - 1), (ro + 0.5, -SLEEVE - 1), (ro + 0.5, Z_TOP + 0.5), (ri - 2.0, Z_TOP + 0.5)]))
        boolean(body, sl, 'DIFFERENCE')
    zf = -RIM - T_PLAY
    zl, zh = -SLEEVE + 0.4, -SLEEVE + 4.0
    for sr, se, st in tabs:
        th = mk('tooth', lambda bm: sweep(bm, st - T_W / 2, st + T_W / 2,
            [(ri + 0.6 - off(zf - 6.5), zf - 6.5), (-T_D, zf - 1.8), (-T_D, zf), (ri + 0.6, zf)]))
        boolean(body, th, 'UNION')
        gr = mk('grip', lambda bm: sweep(bm, se - 3.0, se - 0.5,
            [(ro - 0.3 - off(zl), zl), (ro + 1.6 - off(zl), zl), (ro + 1.6 - off(zh), zh), (ro - 0.3 - off(zh), zh)]))
        boolean(body, gr, 'UNION')
    return body

def nm(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    n = sum(1 for e in bm.edges if not e.is_manifold); bm.free(); return n

# TR(top T, side G), TL = mirror-x of (G,T), BL = rot180 of (T,G), BR = mirror-y of (G,T)
parts = []
for name, tj, sj, sx, sy in (('TR', 'T', 'G', 1, 1), ('TL', 'G', 'T', -1, 1),
                             ('BL', 'T', 'G', -1, -1), ('BR', 'G', 'T', 1, -1)):
    o = quad('Ring_v1_' + name, tj, sj)
    o.data.transform(Matrix.Diagonal((sx, sy, 1, 1)))
    if sx * sy < 0: o.data.flip_normals()
    parts.append(o)

for o in parts:
    # export print orientation: face plate on bed
    me = o.data
    me.transform(Matrix.Diagonal((1, -1, -1, 1))); me.transform(Matrix.Translation((0, 0, PLATE)))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.wm.stl_export(filepath=os.path.join(stl_dir, o.name + '.stl'), export_selected_objects=True)
    bb = [v.co for v in o.data.vertices]
    lo = [min(v[i] for v in bb) for i in range(3)]; hi = [max(v[i] for v in bb) for i in range(3)]
    print('PART', o.name, 'NM', nm(o), 'SIZE', [round(hi[i] - lo[i], 1) for i in range(3)])
    me.transform(Matrix.Translation((0, 0, -PLATE))); me.transform(Matrix.Diagonal((1, -1, -1, 1)))

# renders
mat = bpy.data.materials.new('petg'); mat.use_nodes = True
mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.9, 0.35, 0.05, 1)
mat2 = bpy.data.materials.new('petg2'); mat2.use_nodes = True
mat2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.15, 0.45, 0.85, 1)
for i, o in enumerate(parts): o.data.materials.append(mat if i % 2 == 0 else mat2)
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in eng else 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.36, 0.4, 1)
L = bpy.data.lights.new('L', 'SUN'); L.energy = 4; lo_ = bpy.data.objects.new('L', L)
lo_.rotation_euler = (0.9, 0.3, 0.8); sc.collection.objects.link(lo_)
cam = bpy.data.cameras.new('c'); cam.lens = 40; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
sc.camera = co
def shot(loc, tgt, fn, lens=40):
    cam.lens = lens; co.location = Vector(loc)
    co.rotation_euler = (Vector(tgt) - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(render_dir, fn); bpy.ops.render.render(write_still=True)
shot((120, -260, 420), (0, 0, -5), 'R1_ring_v1_front.png')
shot((A + 120, B + 140, -140), (A - 40, B - 40, -6), 'R2_ring_v1_corner_back.png')
shot((A + 40, -40, -60), (A, 0, -6), 'R3_ring_v1_side_slope.png', 60)
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
