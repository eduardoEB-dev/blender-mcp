# Offline (blender -b -P file -- <dir> [margin]): cut lower body off whole Original_DogKnight on the real belt seam, belt stays on body.
# Same seam + plug as knight_belt_seam.py: plug flat at mid plane, cone 3.2 inset out to skin at seam, pouch stays on body, 0.1 gap in cavity.
# Cutter stops just past the skirt (old Body_Lower radial profile) so cape + hand are not touched.
# In: ob.npz (world, x+200), oldlow.npz. Out: lower_raw.npz, body_raw.npz (x 0).
import bpy, bmesh, json, math, sys, numpy as np
ARGS = sys.argv[sys.argv.index('--') + 1:]
SP = ARGS[0] + '/'; MARGIN = float(ARGS[1]) if len(ARGS) > 1 else 1.2
A = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
D = json.load(open(A + "knight_belt.json")); Sm = json.load(open(A + "knight_belt_seam.json"))
st, sb = D['top'], D['bot']; c = D['c']; sc = bpy.context.scene; INSET = 3.2
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
ptop = lambda x, y: x * st[0] + y * st[1] + st[2]
pbot = lambda x, y: x * sb[0] + y * sb[1] + sb[2]
pmid = lambda x, y: (ptop(x, y) + pbot(x, y)) / 2


def bad(bm):
    return [e for e in bm.edges if len(e.link_faces) != 2]


d = np.load(SP + 'ob.npz'); V = d['V'] - [200, 0, 0]; T = d['T']
bm = bmesh.new(); vs = [bm.verts.new(p) for p in V.tolist()]
for t in T.tolist():
    try:
        bm.faces.new([vs[i] for i in t])
    except ValueError:
        pass
print('start bad', len(bad(bm)))
for it in range(8):
    b = bad(bm)
    if not b:
        break
    fs = {f for e in b for v in e.verts for f in v.link_faces}
    for _ in range(it):
        fs |= {g for f in fs for v in f.verts for g in v.link_faces}
    bmesh.ops.delete(bm, geom=list(fs), context='FACES')
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    for e in [e for e in bm.edges if not e.link_faces]:
        bm.edges.remove(e)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
print('repaired bad', len(bad(bm)), 'verts', len(bm.verts))
assert not bad(bm)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('W'); bm.to_mesh(me); bm.free()
W = bpy.data.objects.new('W', me); sc.collection.objects.link(W)

# radial profile of the skirt
o = np.load(SP + 'oldlow.npz')['V']
a = np.degrees(np.arctan2(o[:, 1] - c[1], o[:, 0] - c[0])); r = np.hypot(o[:, 0] - c[0], o[:, 1] - c[1])
TH = np.array(Sm['th'])[::2]; H = np.array(Sm['h'])[::2]; RF = np.array(Sm['rf'])[::2]
bins = np.floor((a + 180) / 2).astype(int) % 180; rm = np.zeros(180); np.maximum.at(rm, bins, r)
rm_s = rm.copy()
for _ in range(2):
    rm_s = np.max([np.roll(rm_s, k) for k in (-1, 0, 1)], axis=0)
ROUT = np.interp((TH + 180) / 2, np.arange(180) + .5, rm_s, period=180) + MARGIN
k = np.exp(-.5 * (np.arange(-40, 41) / 16.) ** 2); k /= k.sum()
RS = np.convolve(np.r_[RF[-40:], RF, RF[:40]], k, 'same')[40:-40]


def mesh(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    ob = bpy.data.objects.new(name, m); sc.collection.objects.link(ob); return ob


def low(name, g):
    bm = bmesh.new(); n = len(TH); Rg = [[], [], [], []]
    for t, h, rs, ro in zip(TH, H, RS, ROUT):
        a_ = math.radians(float(t)); ca, sa = math.cos(a_), math.sin(a_)
        P = lambda r_: (c[0] + r_ * ca, c[1] + r_ * sa)
        x, y = P(float(rs) - INSET + g); Rg[0].append(bm.verts.new((x, y, pmid(x, y) + g)))
        rq = float(rs) - .3; x, y = P(rq + g); fx, fy = P(rq); z = pbot(fx, fy) + float(h)
        Rg[1].append(bm.verts.new((x, y, z)))
        x, y = P(max(float(ro), rq + 1)); Rg[2].append(bm.verts.new((x, y, z))); Rg[3].append(bm.verts.new((x, y, 18.0)))
    tc = bm.verts.new((c[0], c[1], pmid(*c) + g)); bc = bm.verts.new((c[0], c[1], 18.0))
    for i in range(n):
        j = (i + 1) % n
        for q in range(3):
            bm.faces.new((Rg[q][i], Rg[q + 1][i], Rg[q + 1][j], Rg[q][j]))
        bm.faces.new((tc, Rg[0][i], Rg[0][j])); bm.faces.new((bc, Rg[3][j], Rg[3][i]))
    return mesh(name, bm)


def pbox(name, g):
    f = [x for x in D['feat'] if x['name'] == 'P'][0]
    a_ = math.radians((f['a'] + f['b']) / 2); h = math.radians((f['b'] - f['a']) / 2)
    u = (math.cos(a_), math.sin(a_)); t = (-u[1], u[0]); w = f['rw'] * math.sin(h) + g; bm = bmesh.new()
    xy = [(c[0] + u[0] * p + t[0] * q, c[1] + u[1] * p + t[1] * q) for p in (f['ub'] - g, f['uf'] + 6) for q in (-w, w)]
    Tp = [bm.verts.new((x, y, pmid(x, y) - .5)) for x, y in xy]
    Bo = [bm.verts.new((x, y, pbot(x, y) + f['bot'] - g)) for x, y in xy]
    bm.faces.new([Tp[i] for i in (0, 1, 3, 2)]); bm.faces.new([Bo[i] for i in (2, 3, 1, 0)])
    for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
        bm.faces.new((Tp[i], Bo[i], Bo[j], Tp[j]))
    return mesh(name, bm)


def bo(o_, op, cu):
    m = o_.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    bpy.context.view_layer.update()
    e = o_.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = bpy.data.meshes.new_from_object(e)
    o_.modifiers.remove(m); o_.data = me_; return len(me_.polygons)


c1 = low('_c1', 0); c2 = low('_c2', .1); p1 = pbox('_p1', 0); p2 = pbox('_p2', .1)
print('c1-p2', bo(c1, 'DIFFERENCE', p2), 'c2-p1', bo(c2, 'DIFFERENCE', p1))
L = bpy.data.objects.new('L', W.data.copy()); sc.collection.objects.link(L)
B = bpy.data.objects.new('B', W.data.copy()); sc.collection.objects.link(B)
print('L', bo(L, 'INTERSECT', c1), 'B', bo(B, 'DIFFERENCE', c2))


def islands(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); seen = set(); gr = []
    for w in bm.verts:
        if w in seen:
            continue
        q = [w]; seen.add(w); g = [w]
        while q:
            a_ = q.pop()
            for e in a_.link_edges:
                x = e.other_vert(a_)
                if x not in seen:
                    seen.add(x); q.append(x); g.append(x)
        gr.append(g)
    gr.sort(key=len, reverse=True)
    print(ob.name, 'islands', [(len(g), [round(min(v.co[i] for v in g), 1) for i in range(3)], [round(max(v.co[i] for v in g), 1) for i in range(3)]) for g in gr[:8]], 'bad', len(bad(bm)))
    bm.free()


islands(L)


def keep_main(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); seen = set(); gr = []
    for w in bm.verts:
        if w in seen:
            continue
        q = [w]; seen.add(w); g = [w]
        while q:
            a_ = q.pop()
            for e in a_.link_edges:
                x = e.other_vert(a_)
                if x not in seen:
                    seen.add(x); q.append(x); g.append(x)
        gr.append(g)
    gr.sort(key=len, reverse=True)
    for g in gr[1:]:
        bmesh.ops.delete(bm, geom=g, context='VERTS')
    m = bpy.data.meshes.new(ob.name); bm.to_mesh(m); bm.free(); ob.data = m


keep_main(L)
save0 = None
m__ = L.data; V__ = np.zeros(len(m__.vertices) * 3); m__.vertices.foreach_get('co', V__); m__.calc_loop_triangles(); T__ = np.zeros(len(m__.loop_triangles) * 3, int); m__.loop_triangles.foreach_get('vertices', T__)
np.savez(SP + 'lower_main.npz', V=V__.reshape(-1, 3), T=T__.reshape(-1, 3))
if len(ARGS) > 2 and ARGS[2] == 'stop':
    sys.exit(0)
exec(open(A + 'knight_orig_lower_hand.py', encoding='utf-8').read())
# body cutter = the kept skirt piece grown 0.1, so only it leaves: slivers + bits beside the skirt stay on the body
X = bpy.data.objects.new('X', L.data.copy()); sc.collection.objects.link(X)
bm = bmesh.new(); bm.from_mesh(X.data); bm.normal_update()
for v in bm.verts:
    v.co += v.normal * .1
bm.to_mesh(X.data); bm.free()
B.data = W.data.copy(); print('B', bo(B, 'DIFFERENCE', X))
# dowels, same axes + sizes as knight_belt_dowels.py
from mathutils import Vector, Matrix
DEPTH = 5.0; DOWELS = [('Clean_Dowel_Belt1', (-6.0, 8.0), 6.0), ('Clean_Dowel_Belt2', (11.0, 1.0), 5.0)]
nt = Vector((-st[0], -st[1], 1)).normalized(); nb = Vector((-sb[0], -sb[1], 1)).normalized(); n = (nt + nb).normalized()
hit = lambda p, s: (s[0] * p.x + s[1] * p.y + s[2] - p.z) / (n.z - s[0] * n.x - s[1] * n.y)
out = {}
for nm, xy, dia in DOWELS:
    p = Vector((xy[0], xy[1], (ptop(*xy) + pbot(*xy)) / 2)); a_ = p + n * (hit(p, sb) - DEPTH); b_ = p + n * (hit(p, st) + DEPTH)
    mid = (a_ + b_) / 2; ln = (b_ - a_).length; R = Matrix.Translation(mid) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    seg = 48; bm = bmesh.new(); r_ = dia / 2 + .15
    A0 = [bm.verts.new((r_ * math.cos(2 * math.pi * i / seg), r_ * math.sin(2 * math.pi * i / seg), -ln / 2)) for i in range(seg)]
    C0 = [bm.verts.new((r_ * math.cos(2 * math.pi * i / seg), r_ * math.sin(2 * math.pi * i / seg), ln / 2)) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg; bm.faces.new((A0[i], A0[j], C0[j], C0[i]))
    bm.faces.new(A0[::-1]); bm.faces.new(C0)
    me_ = bpy.data.meshes.new('_h'); bm.to_mesh(me_); bm.free(); me_.transform(R); h_ = bpy.data.objects.new('_h', me_); sc.collection.objects.link(h_)
    print(nm, 'L', bo(L, 'DIFFERENCE', h_), 'B', bo(B, 'DIFFERENCE', h_))
    h = ln - .4; ch = .4; r = dia / 2; bm = bmesh.new()
    Rg = [[bm.verts.new((rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)] for rr, z in ((r - ch, -h / 2), (r, -h / 2 + ch), (r, h / 2 - ch), (r - ch, h / 2))]
    for j in range(3):
        for i in range(seg):
            k_ = (i + 1) % seg; bm.faces.new((Rg[j][i], Rg[j][k_], Rg[j + 1][k_], Rg[j + 1][i]))
    bm.faces.new(Rg[0][::-1]); bm.faces.new(Rg[3])
    me_ = bpy.data.meshes.new(nm); bm.to_mesh(me_); bm.free(); me_.transform(R); dw = bpy.data.objects.new(nm, me_); sc.collection.objects.link(dw)
    m = dw.data; V_ = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V_); F_ = [list(p_.vertices) for p_ in m.polygons]
    out[nm] = (V_.reshape(-1, 3).tolist(), F_); print(nm, 'dia', dia, 'len', round(h, 2))
json.dump(out, open(SP + 'dowels.json', 'w'))
islands(L); islands(B); keep_main(B); islands(B)


def save(ob, f):
    m = ob.data; V_ = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V_); m.calc_loop_triangles()
    T_ = np.zeros(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', T_)
    np.savez(SP + f, V=V_.reshape(-1, 3), T=T_.reshape(-1, 3))


save(L, 'lower.npz'); save(B, 'body.npz')
