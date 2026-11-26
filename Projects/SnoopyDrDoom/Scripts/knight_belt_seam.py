# Redo lower belt cut on real seam. Body_Lower = plug inside belt (flat at mid plane), slope out to skin at seam,
# no supports upside down. Belt keeps all its skin. Seam heights rel bottom plane in knight_belt_seam.json.
# Pouch stays on Belt via pouch box.
import bpy, bmesh, json, math
import numpy as np
from mathutils import Vector, Matrix
A = "G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
D = json.load(open(A + "knight_belt.json")); Sm = json.load(open(A + "knight_belt_seam.json"))
st, sb = D['top'], D['bot']; c = D['c']; sc = bpy.context.scene
ptop = lambda x, y: x * st[0] + y * st[1] + st[2]
pbot = lambda x, y: x * sb[0] + y * sb[1] + sb[2]
pmid = lambda x, y: (ptop(x, y) + pbot(x, y)) / 2
assert 'DoomSnoopy' in bpy.data.filepath
B = bpy.data.objects['Belt']; L = bpy.data.objects['Body_Lower']
if bpy.context.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
# always start from pre-seam meshes, rerun-safe
if 'Belt_preseam' in bpy.data.objects:
    B.data = bpy.data.objects['Belt_preseam'].data.copy(); L.data = bpy.data.objects['Body_Lower_preseam'].data.copy()
assert len(B.data.vertices) == 37148 and len(L.data.vertices) == 70279
for o, nm in ((B, 'Belt_preseam'), (L, 'Body_Lower_preseam')):
    if nm not in bpy.data.objects:
        k = bpy.data.objects.new(nm, o.data.copy()); o.users_collection[0].objects.link(k); k.hide_set(True); k.hide_render = True
INSET = 3.2
TH = np.array(Sm['th'])[::2]; H = np.array(Sm['h'])[::2]; RF = np.array(Sm['rf'])[::2]
k = np.exp(-.5 * (np.arange(-40, 41) / 16.) ** 2); k /= k.sum()
RS = np.convolve(np.r_[RF[-40:], RF, RF[:40]], k, 'same')[40:-40]   # smooth plug radius


def low(name, g):
    bm = bmesh.new(); n = len(TH); Rg = [[], [], [], []]
    for t, h, rf, rs in zip(TH, H, RF, RS):
        a = math.radians(float(t)); ca, sa = math.cos(a), math.sin(a)
        P = lambda r: (c[0] + r * ca, c[1] + r * sa)
        x, y = P(float(rs) - INSET + g); Rg[0].append(bm.verts.new((x, y, pmid(x, y) + g)))
        rq = float(rs) - .3   # smooth cone foot, just inside skin; horizontal run to skin at seam height
        x, y = P(rq + g); fx, fy = P(rq); z = pbot(fx, fy) + float(h)
        Rg[1].append(bm.verts.new((x, y, z)))
        x, y = P(42.0); Rg[2].append(bm.verts.new((x, y, z)))
        Rg[3].append(bm.verts.new((x, y, 18.0)))
    tc = bm.verts.new((c[0], c[1], pmid(*c) + g)); bc = bm.verts.new((c[0], c[1], 18.0))
    for i in range(n):
        j = (i + 1) % n
        for q in range(3):
            bm.faces.new((Rg[q][i], Rg[q + 1][i], Rg[q + 1][j], Rg[q][j]))
        bm.faces.new((tc, Rg[0][i], Rg[0][j])); bm.faces.new((bc, Rg[3][j], Rg[3][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def pbox(name, g):
    f = [x for x in D['feat'] if x['name'] == 'P'][0]
    a = math.radians((f['a'] + f['b']) / 2); h = math.radians((f['b'] - f['a']) / 2)
    u = (math.cos(a), math.sin(a)); t = (-u[1], u[0]); w = f['rw'] * math.sin(h) + g
    bm = bmesh.new()
    xy = [(c[0] + u[0] * p + t[0] * q, c[1] + u[1] * p + t[1] * q) for p in (f['ub'] - g, f['uf'] + 6) for q in (-w, w)]
    T = [bm.verts.new((x, y, pmid(x, y) - .5)) for x, y in xy]
    Bo = [bm.verts.new((x, y, pbot(x, y) + f['bot'] - g)) for x, y in xy]
    bm.faces.new([T[i] for i in (0, 1, 3, 2)]); bm.faces.new([Bo[i] for i in (2, 3, 1, 0)])
    for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
        bm.faces.new((T[i], Bo[i], Bo[j], T[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def bo(o, op, cu):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e)
    o.modifiers.remove(m); o.data = me


# W2 = Belt stretched slightly down (top plane fixed) so it overlaps Lower, then union
tmp = bpy.data.objects.new('_w', B.data.copy()); sc.collection.objects.link(tmp)
for v in tmp.data.vertices:
    d = ptop(v.co.x, v.co.y) - v.co.z
    if d > 0:
        v.co.z -= d * 0.0067
tmp.data.update(); bpy.context.view_layer.update()
bo(tmp, 'UNION', L)
# close old 0.1 notch slits: copies of Lower nudged 0.12 toward each slit, kept only inside the tip boxes
SH = 0.12
for f in D['feat']:
    if f['name'] == 'P':
        continue
    f = dict(f)
    if f['name'] == 'L1':
        f['b'] = -150.0
    a = math.radians((f['a'] + f['b']) / 2); h = math.radians((f['b'] - f['a']) / 2)
    u = (math.cos(a), math.sin(a)); t = (-u[1], u[0]); w = f['rw'] * math.sin(h) + .14
    bm = bmesh.new(); xy = [(c[0] + u[0] * p + t[0] * q, c[1] + u[1] * p + t[1] * q) for p in (f['ub'] - .14, f['uf'] + 1) for q in (-w, w)]
    Tp = [bm.verts.new((x, y, pmid(x, y))) for x, y in xy]; Bo = [bm.verts.new((x, y, pbot(x, y) + f['bot'] - .14)) for x, y in xy]
    bm.faces.new([Tp[i] for i in (0, 1, 3, 2)]); bm.faces.new([Bo[i] for i in (2, 3, 1, 0)])
    for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
        bm.faces.new((Tp[i], Bo[i], Bo[j], Tp[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('_tb'); bm.to_mesh(me); bm.free(); tb = bpy.data.objects.new('_tb', me); sc.collection.objects.link(tb)
    for dv in ((t[0] * SH, t[1] * SH, 0), (-t[0] * SH, -t[1] * SH, 0), (0, 0, SH)):
        fl = bpy.data.objects.new('_fl', L.data.copy()); sc.collection.objects.link(fl); fl.data.transform(Matrix.Translation(dv))
        bpy.context.view_layer.update(); bo(fl, 'INTERSECT', tb); bpy.context.view_layer.update(); bo(tmp, 'UNION', fl)
        bpy.data.objects.remove(fl, do_unlink=True)
    bpy.data.objects.remove(tb, do_unlink=True)
c1 = low('_low', 0); c2 = low('_lowg', .1); p1 = pbox('_pb', 0); p2 = pbox('_pbg', .1)
bpy.context.view_layer.update()
bo(c1, 'DIFFERENCE', p2); bo(c2, 'DIFFERENCE', p1); bpy.context.view_layer.update()
nl = bpy.data.objects.new('_nl', tmp.data.copy()); sc.collection.objects.link(nl)
nb_ = bpy.data.objects.new('_nb', tmp.data.copy()); sc.collection.objects.link(nb_)
bpy.context.view_layer.update()
bo(nl, 'INTERSECT', c1); bo(nb_, 'DIFFERENCE', c2)
print('W', len(tmp.data.vertices), 'cut', len(c1.data.vertices), len(c2.data.vertices))


def isl(o):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); gr = []
    for w in bm.verts:
        if w in seen:
            continue
        q = [w]; seen.add(w); g = [w]
        while q:
            a = q.pop()
            for e in a.link_edges:
                x = e.other_vert(a)
                if x not in seen:
                    seen.add(x); q.append(x); g.append(x)
        gr.append(g)
    gr.sort(key=len, reverse=True)
    print(o.name, 'islands', [len(g) for g in gr[:6]], 'nm', sum(not e.is_manifold for e in bm.edges))
    for g in gr[1:]:
        bmesh.ops.delete(bm, geom=g, context='VERTS')
    me = bpy.data.meshes.new(o.name); bm.to_mesh(me); bm.free(); o.data = me


isl(nl); isl(nb_)
B.data = nb_.data; L.data = nl.data
for x in (tmp, c1, c2, p1, p2, nl, nb_):
    bpy.data.objects.remove(x, do_unlink=True)
for m_ in list(bpy.data.meshes):
    if m_.users == 0:
        bpy.data.meshes.remove(m_)
print('Belt', len(B.data.vertices), 'Lower', len(L.data.vertices))
