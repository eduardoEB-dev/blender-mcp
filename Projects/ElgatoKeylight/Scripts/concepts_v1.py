# Elgato Key Light (reg) grid: snap-on interface concepts. Headless:
# blender -b --factory-startup -P concepts_v1.py -- <grid_half.obj> <blend_out> <render_dir>
import bpy, bmesh, sys, math, os
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
GRID_OBJ, BLEND_OUT, RDIR = argv
os.makedirs(RDIR, exist_ok=True)

# ---- estimated Key Light dims (mm) - confirm w/ calipers ----
LW, LH, LR = 350.0, 250.0, 45.0     # outer w, h, corner radius
LD = 45.0                           # total depth
BEZ = 4.0                           # smooth front bezel depth before fins
FIN_T, FIN_P, FIN_D = 2.0, 7.0, 5.0 # fin thickness, pitch, gap depth
GW, GH = 320.0, 215.4               # grid stack outer (2 halves)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001

def mat(name, rgb, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m

M_LIGHT = mat('light_body', (0.03, 0.03, 0.035), 0.6)
M_DIFF = mat('diffuser', (1, 0.97, 0.92), 0.4, emit=3.0)
M_A = mat('print_orange', (0.9, 0.35, 0.05), 0.45)
M_B = mat('print_teal', (0.05, 0.55, 0.6), 0.45)
M_C = mat('print_purple', (0.45, 0.2, 0.75), 0.45)
M_GRID = mat('grid_gray', (0.18, 0.18, 0.2), 0.55)
M_MAG = mat('magnet', (0.8, 0.8, 0.82), 0.2, metal=1.0)

def rr_loop(w, h, r, n=16):
    r = max(min(r, w / 2 - 0.01, h / 2 - 0.01), 0.3)
    cs = [(w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)]
    pts = []
    for cx, cy, a0 in cs:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return pts

def obj_from_bm(bm, name, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.data.materials.append(m)
    return o

def ring(bm, w, h, r, t, z0, z1):
    """rounded-rect tube, outer w/h/r, wall t (t>=w/2 -> solid)."""
    out = rr_loop(w, h, r)
    if t <= 0:
        inn = None
    else:
        inn = rr_loop(w - 2*t, h - 2*t, r - t)
    def vs(loop, z): return [bm.verts.new((x, y, z)) for x, y in loop]
    o0, o1 = vs(out, z0), vs(out, z1)
    N = len(out)
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((o0[i], o0[j], o1[j], o1[i]))
    if inn is None:
        bm.faces.new(list(reversed(o0))); bm.faces.new(o1)
        return
    i0, i1 = vs(inn, z0), vs(inn, z1)
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((i0[j], i0[i], i1[i], i1[j]))
        bm.faces.new((o0[j], o0[i], i0[i], i0[j]))
        bm.faces.new((o1[i], o1[j], i1[j], i1[i]))

def perim(w, h, r, n=64):
    """dense samples: list of (s, point2, outward normal2)."""
    loop = rr_loop(w, h, r, n)
    res, s = [], 0.0
    N = len(loop)
    for i in range(N):
        a, b = Vector(loop[i]), Vector(loop[(i+1) % N])
        seg = (b - a); L = seg.length
        if L < 1e-6: continue
        t = seg / L; nrm = Vector((t.y, -t.x))
        res.append((s, a, nrm, t)); s += L
    return res, s

PER, PLEN = perim(LW, LH, LR)
def at(s):
    s %= PLEN
    for k in range(len(PER) - 1, -1, -1):
        if PER[k][0] <= s:
            s0, a, n, t = PER[k]
            return a + t * (s - s0), n, t
    return PER[0][1], PER[0][2], PER[0][3]

def box(bm, p, n, t, z0, z1, rin, rout, wt):
    """box spanning radial [rin,rout] (from perimeter, +out), tangent width wt."""
    vs = []
    for z in (z0, z1):
        for rr in (rin, rout):
            for k in (-wt/2, wt/2):
                q = p + n * rr + t * k
                vs.append(bm.verts.new((q.x, q.y, z)))
    bmesh.ops.convex_hull(bm, input=vs)

# ---------------- light ----------------
def build_light():
    bm = bmesh.new()
    ring(bm, LW, LH, LR, 0, -BEZ, 0)                       # front bezel
    ring(bm, LW-2*FIN_D, LH-2*FIN_D, LR-FIN_D, 0, -LD+3, -BEZ)  # core
    ring(bm, LW, LH, LR, 0, -LD, -LD+3)                    # back plate
    nf = int(PLEN // FIN_P)
    for i in range(nf):
        p, n, t = at(i * PLEN / nf)
        box(bm, p, n, t, -LD+3, -BEZ, -FIN_D-0.1, 0, FIN_T)
    # rear mount hump
    for x in (-40, 40):
        pass
    o = obj_from_bm(bm, 'KeyLight_est', M_LIGHT)
    bm = bmesh.new(); ring(bm, 60, 30, 8, 0, -LD-14, -LD)
    obj_from_bm(bm, 'KeyLight_mount', M_LIGHT)
    bm = bmesh.new(); ring(bm, LW-16, LH-16, LR-8, 0, -0.6, 0.15)
    obj_from_bm(bm, 'Diffuser', M_DIFF)
    return o, nf

LIGHT, NFIN = build_light()
def gap_s(i):  # arc pos of middle of fin gap i
    return (i + 0.5) * PLEN / NFIN

# ---------------- grid (2 imported halves) ----------------
def grid(name, z_back, col):
    objs = []
    for sx in (-1, 1):
        bpy.ops.wm.obj_import(filepath=GRID_OBJ, forward_axis='Y', up_axis='Z')
        g = bpy.context.selected_objects[0]
        g.name = f'{name}_{"L" if sx < 0 else "R"}'
        g.data.materials.clear(); g.data.materials.append(M_GRID)
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
        g.location = (sx * 80.0, 0, z_back + 13.0)
        g.rotation_euler.x = math.pi
        if sx > 0: g.rotation_euler.z = math.pi
        for c in g.users_collection: c.objects.unlink(g)
        col.objects.link(g); objs.append(g)
    return objs

def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c

def mv(o, c):
    for cc in o.users_collection: cc.objects.unlink(o)
    c.objects.link(o)

CLR = 0.4  # fit clearance

# ---------- A: Fin-Lock snap ring (Air-style, one unit pops on) ----------
def concept_A():
    c = coll('A_FinLockRing')
    bm = bmesh.new()
    W, H, R = LW + 2*CLR, LH + 2*CLR, LR + CLR
    ring(bm, W + 3.2, H + 3.2, R + 1.6, 1.6, -BEZ - 2, 0)          # skirt over bezel
    ring(bm, W + 3.2, H + 3.2, R + 1.6, (W - GW)/2 + 1.6 + 1.5, 0, 2)  # front lip
    ring(bm, GW + 3.2, GH + 3.2, 20, 1.6, 0, 30)                    # grid fence
    # 10 fingers into fin gaps
    nper = NFIN
    picks = [int(nper * f) for f in (0.03, 0.14, 0.25, 0.36, 0.47, 0.53, 0.64, 0.75, 0.86, 0.97)]
    picks = [int(nper * f) for f in (0.10, 0.20, 0.30, 0.40, 0.60, 0.70, 0.80, 0.90)]
    for i in picks:
        p, n, t = at(gap_s(i))
        box(bm, p, n, t, -BEZ - 14, -BEZ - 2, CLR, CLR + 1.8, 10)    # cantilever
        box(bm, p, n, t, -BEZ - 14, -BEZ - 9, -3.0, CLR + 0.1, 3.0)  # hook nub into gap
    o = obj_from_bm(bm, 'A_ring', M_A); mv(o, c)
    g = grid('A_grid', 0.0, c)
    # seam markers: 4 corner pieces (print split) -> thin dark cuts
    return c

# ---------- B: permanent ring + click-in grid ----------
def concept_B():
    c = coll('B_ClickGrid')
    bm = bmesh.new()
    W, H, R = LW + 2*CLR, LH + 2*CLR, LR + CLR
    ring(bm, W + 3.2, H + 3.2, R + 1.6, 1.6, -BEZ - 2, 0)
    ring(bm, W + 3.2, H + 3.2, R + 1.6, (W - GW)/2 + 1.6 + 1.5, 0, 2)
    for i in [int(NFIN * f) for f in (0.10, 0.20, 0.30, 0.40, 0.60, 0.70, 0.80, 0.90)]:
        p, n, t = at(gap_s(i))
        box(bm, p, n, t, -BEZ - 14, -BEZ - 2, CLR, CLR + 1.8, 10)
        box(bm, p, n, t, -BEZ - 14, -BEZ - 9, -3.0, CLR + 0.1, 3.0)
    # 4 latch sockets on lip
    for x, y in ((0, GH/2 + 5), (0, -GH/2 - 5), (GW/2 + 5, 0), (-GW/2 - 5, 0)):
        bm2 = None
        p = Vector((x, y)); n = Vector((0, 1 if y > 0 else -1)) if x == 0 else Vector((1 if x > 0 else -1, 0))
        t = Vector((n.y, -n.x))
        box(bm, p, n, t, 2, 8, -4, 4, 18)
    o = obj_from_bm(bm, 'B_ring', M_B); mv(o, c)
    g = grid('B_grid', 60.0, c)   # pulled forward 60mm (exploded)
    # latch tongues on grid
    bm = bmesh.new()
    for x, y in ((0, GH/2 + 1.6), (0, -GH/2 - 1.6), (GW/2 + 1.6, 0), (-GW/2 - 1.6, 0)):
        p = Vector((x, y)); n = Vector((0, 1 if y > 0 else -1)) if x == 0 else Vector((1 if x > 0 else -1, 0))
        t = Vector((n.y, -n.x))
        box(bm, p, n, t, 60, 75, -0.5, 1.4, 14)    # flex tongue
        box(bm, p, n, t, 60, 63, 1.4, 4.2, 14)     # barb
        box(bm, p, n, t, 72, 75, 1.4, 6.0, 14)     # thumb press
    o = obj_from_bm(bm, 'B_latches', M_B); mv(o, c)
    return c

# ---------- C: magnetic ----------
def concept_C():
    c = coll('C_Magnetic')
    bm = bmesh.new()
    W, H, R = LW + 2*CLR, LH + 2*CLR, LR + CLR
    ring(bm, W + 3.2, H + 3.2, R + 1.6, 1.6, -BEZ - 2, 0)
    ring(bm, W + 3.2, H + 3.2, R + 1.6, (W - GW)/2 + 1.6 + 1.5, 0, 3)
    for i in [int(NFIN * f) for f in (0.10, 0.20, 0.30, 0.40, 0.60, 0.70, 0.80, 0.90)]:
        p, n, t = at(gap_s(i))
        box(bm, p, n, t, -BEZ - 14, -BEZ - 2, CLR, CLR + 1.8, 10)
        box(bm, p, n, t, -BEZ - 14, -BEZ - 9, -3.0, CLR + 0.1, 3.0)
    o = obj_from_bm(bm, 'C_ring', M_C); mv(o, c)
    g = grid('C_grid', 50.0, c)
    bm = bmesh.new()
    mags = [(sx*(GW/2+6), sy*(GH/2-30)) for sx in (-1, 1) for sy in (-1, 1)] + \
           [(sx*80, sy*(GH/2+6)) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in mags:
        for z in (2.4, 50.0):
            r = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=3, radius2=3, depth=3,
                                      matrix=Matrix.Translation((x, y, z + 1.5)))
    o = obj_from_bm(bm, 'C_magnets', M_MAG); mv(o, c)
    # grid rim w/ magnet bosses
    bm = bmesh.new(); ring(bm, GW + 18, GH + 18, 22, 9, 50, 53)
    o = obj_from_bm(bm, 'C_grid_rim', M_C); mv(o, c)
    return c

CA, CB, CC = concept_A(), concept_B(), concept_C()

# section copy: light + A ring cut at a finger (x = finger pos on -y side)
CS = coll('S_Section')
fx = at(gap_s([int(NFIN * f) for f in (0.10, 0.20, 0.30, 0.40, 0.60, 0.70, 0.80, 0.90)][5]))[0].x
for src in [LIGHT, bpy.data.objects['Diffuser'], bpy.data.objects['A_ring']] + [o for o in CA.objects if o.name.startswith('A_grid')]:
    bm = bmesh.new(); bm.from_mesh(src.data); bm.transform(src.matrix_world)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(fx, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    try: bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    except Exception: pass
    o = obj_from_bm(bm, 'S_' + src.name, src.data.materials[0]); mv(o, CS)

# ---------------- render setup ----------------
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.32, 0.33, 0.36, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
for loc, e in (((400, -500, 600), 3.0e6), ((-600, 300, 200), 1.2e6), ((0, 600, -300), 1.0e6)):
    L = bpy.data.lights.new('L', 'POINT'); L.energy = e; L.shadow_soft_size = 150
    lo = bpy.data.objects.new('L', L); lo.location = loc; sc.collection.objects.link(lo)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
sc.camera = cam; cam.data.lens = 50; cam.data.clip_end = 10000

def look(loc, tgt=(0, 0, 0), lens=50):
    cam.location = loc; cam.data.lens = lens
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

ALL = {'A': CA, 'B': CB, 'C': CC, 'S': CS}
def show(key):
    for k, c in ALL.items():
        c.hide_render = (k != key); c.hide_viewport = (k != key)
    for n in ('KeyLight_est', 'KeyLight_mount', 'Diffuser'):
        bpy.data.objects[n].hide_render = (key == 'S')

# light is face-up (+Z front). Rotate world view: camera placements
shots = [
    ('A', 'A1_finlock_front', (520, -620, 520), (0, 0, -10), 45),
    ('A', 'A2_finlock_rear', (420, -520, -380), (0, -40, -20), 45),
    ('S', 'A3_finlock_section', (fx + 260, -LH/2 + 10, 10), (fx, -LH/2 + 10, -12), 60),
    ('B', 'B1_clickgrid_exploded', (560, -640, 620), (0, 0, 30), 45),
    ('C', 'C1_magnetic_exploded', (560, -640, 620), (0, 0, 30), 45),
]
for key, name, loc, tgt, lens in shots:
    show(key); look(loc, tgt, lens)
    sc.render.filepath = os.path.join(RDIR, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', sc.render.filepath)

show('A')
os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print('SAVED', BLEND_OUT)
