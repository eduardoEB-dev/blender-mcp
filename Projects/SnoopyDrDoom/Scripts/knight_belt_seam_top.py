# Redo top belt cut on real seam. Top body gets plug (flat at mid plane), slope out to skin at seam. Belt becomes open ring.
# Tabs of tunic skin on Belt go back to top body, belt rim left on top body goes to Belt, old 0.1 notch slits closed + smoothed.
# Backups Belt_pretop + Ref_pretop (rerun-safe). Knight_Work not touched. Run after knight_belt_seam.py.
import bpy, bmesh, json, math
import numpy as np
from mathutils import Vector, Matrix
A = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
D = json.load(open(A + "knight_belt.json")); Sm = json.load(open(A + "knight_belt_seam_top.json"))
st, sb = D['top'], D['bot']; c = D['c']; sc = bpy.context.scene
ptop = lambda x, y: x * st[0] + y * st[1] + st[2]
pbot = lambda x, y: x * sb[0] + y * sb[1] + sb[2]
pmid = lambda x, y: (ptop(x, y) + pbot(x, y)) / 2
assert 'DoomSnoopy' in bpy.data.filepath
if bpy.context.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
B = bpy.data.objects['Belt']; R = bpy.data.objects['Ref_DogKnight']
for o, nm in ((B, 'Belt_pretop'), (R, 'Ref_pretop')):
    k = bpy.data.objects.get(nm)
    if k:
        o.data = k.data.copy()
    else:
        k = bpy.data.objects.new(nm, o.data.copy()); k.matrix_world = o.matrix_world
        o.users_collection[0].objects.link(k); k.hide_set(True); k.hide_render = True
assert len(B.data.vertices) == 42622 and len(R.data.vertices) == 691860
INSET = 3.2
TH = np.array(Sm['th'])[::2]; H = np.array(Sm['h'])[::2]; RS = np.array(Sm['rf'])[::2]


def bo(o, op, cu):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e)
    o.modifiers.remove(m); o.data = me


def mk(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def topv(name, g):
    bm = bmesh.new(); n = len(TH); Rg = [[], [], [], []]
    for t, h, rs in zip(TH, H, RS):
        a = math.radians(float(t)); ca, sa = math.cos(a), math.sin(a); P = lambda r: (c[0] + r * ca, c[1] + r * sa)
        x, y = P(float(rs) - INSET + g); Rg[0].append(bm.verts.new((x, y, pmid(x, y) - g)))
        rq = float(rs) - .3; x, y = P(rq + g); fx, fy = P(rq); z = ptop(fx, fy) + float(h)
        Rg[1].append(bm.verts.new((x, y, z)))
        x, y = P(42.0); Rg[2].append(bm.verts.new((x, y, z))); Rg[3].append(bm.verts.new((x, y, 90.0)))
    tc = bm.verts.new((c[0], c[1], pmid(*c) - g)); bc = bm.verts.new((c[0], c[1], 90.0))
    for i in range(n):
        j = (i + 1) % n
        for q in range(3):
            bm.faces.new((Rg[q][i], Rg[q + 1][i], Rg[q + 1][j], Rg[q][j]))
        bm.faces.new((tc, Rg[0][i], Rg[0][j])); bm.faces.new((bc, Rg[3][j], Rg[3][i]))
    return mk(name, bm)


def tipbox(f, g):
    a = math.radians((f['a'] + f['b']) / 2); h = math.radians((f['b'] - f['a']) / 2)
    u = (math.cos(a), math.sin(a)); t = (-u[1], u[0]); w = f['rw'] * math.sin(h) + g
    bm = bmesh.new(); xy = [(c[0] + u[0] * p + t[0] * q, c[1] + u[1] * p + t[1] * q) for p in (f['ub'] - g, f['uf'] + 1) for q in (-w, w)]
    Tp = [bm.verts.new((x, y, ptop(x, y) + f['top'] + g)) for x, y in xy]; Bo = [bm.verts.new((x, y, pmid(x, y))) for x, y in xy]
    bm.faces.new([Tp[i] for i in (0, 1, 3, 2)]); bm.faces.new([Bo[i] for i in (2, 3, 1, 0)])
    for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
        bm.faces.new((Tp[i], Bo[i], Bo[j], Tp[j]))
    return mk('_tb', bm), t


def band(ids):
    # rim left on top body: prism over ptop up to seam for one run of angles (open arc, closed ends)
    bm = bmesh.new(); O = []
    for i in ids:
        a = math.radians(float(TH[i])); ca, sa = math.cos(a), math.sin(a); P = lambda r: (c[0] + r * ca, c[1] + r * sa)
        rq = float(RS[i]) - .3; ri, ro = rq, float(np.hypot(*(np.array(D['outline'])[int(((TH[i] + 180) / 3) % 120)] - np.array(c))))
        ro = max(ro, rq + 1.5); h = float(H[i])
        (xi, yi), (xo, yo) = P(ri), P(ro); fx, fy = P(rq)
        O.append([bm.verts.new((xi, yi, ptop(xi, yi) - .2)), bm.verts.new((xo, yo, ptop(xo, yo) - .2)),
                  bm.verts.new((xo, yo, ptop(fx, fy) + h)), bm.verts.new((xi, yi, ptop(fx, fy) + h))])
    for a_, b_ in zip(O[:-1], O[1:]):
        for k in range(4):
            l = (k + 1) % 4; bm.faces.new((a_[k], a_[l], b_[l], b_[k]))
    bm.faces.new(O[0]); bm.faces.new(O[-1][::-1])
    return mk('_band', bm)


cut = topv('_top', 0); gap = topv('_topg', .1); bpy.context.view_layer.update()
# plug + tabs from Belt
plug = bpy.data.objects.new('_plug', B.data.copy()); sc.collection.objects.link(plug); bpy.context.view_layer.update()
bo(plug, 'INTERSECT', cut)
plug.data.transform(Matrix.Translation(Vector((-st[0], -st[1], 1)).normalized() * .05))
print('plug', len(plug.data.vertices))
# rim on top body -> Belt, runs of base angles with seam above the old plane
tips = [(-164, -151.5), (-133.2, -88.6), (-74.4, -62.2), (-22.2, 18), (104, 116.6)]
mask = (H > .06) & ~np.any([(TH >= a) & (TH <= b) for a, b in tips], axis=0)
runs = []; i = 0; n = len(TH)
while i < n:
    if mask[i]:
        j = i
        while j + 1 < n and mask[j + 1]:
            j += 1
        if j - i >= 6:
            runs.append((i, j))
        i = j + 1
    else:
        i += 1
print('rim runs', [(float(TH[a]), float(TH[b])) for a, b in runs])
rims = []
for a, b in runs:
    bd = band(range(a, b + 1)); bpy.context.view_layer.update()
    rp = bpy.data.objects.new('_rim', R.data.copy()); rp.matrix_world = R.matrix_world; sc.collection.objects.link(rp); bpy.context.view_layer.update()
    bo(rp, 'INTERSECT', bd); bo(R, 'DIFFERENCE', bd); bpy.data.objects.remove(bd, do_unlink=True)
    me = rp.data; me.transform(rp.matrix_world); rp.matrix_world = Matrix.Identity(4)
    me.transform(Matrix.Translation(Vector((-st[0], -st[1], 1)).normalized() * -.05)); rims.append(rp)
bpy.context.view_layer.update()
bo(B, 'DIFFERENCE', gap)
for rp in rims:
    bpy.context.view_layer.update(); bo(B, 'UNION', rp); bpy.data.objects.remove(rp, do_unlink=True)
# close notch slits on top body
SH = 0.12; fills = []
for f in D['feat']:
    tb, t = tipbox(f, .14)
    for dv in (Vector((t[0] * SH, t[1] * SH, 0)), Vector((-t[0] * SH, -t[1] * SH, 0)), Vector((0, 0, -SH))):
        fl = bpy.data.objects.new('_fl', R.data.copy()); fl.matrix_world = Matrix.Translation(dv) @ R.matrix_world
        sc.collection.objects.link(fl); bpy.context.view_layer.update(); bo(fl, 'INTERSECT', tb)
        fills.append(fl)
    bpy.data.objects.remove(tb, do_unlink=True)
bpy.context.view_layer.update(); bo(R, 'UNION', plug)
for fl in fills:
    bpy.context.view_layer.update(); bo(R, 'UNION', fl); bpy.data.objects.remove(fl, do_unlink=True)


def isl(o):
    me = o.data; n = len(me.vertices); e = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    p = np.arange(n)
    while True:
        q = np.minimum(p[e[:, 0]], p[e[:, 1]]); np.minimum.at(p, e[:, 0], q); np.minimum.at(p, e[:, 1], q); p2 = p[p]
        if (p2 == p).all() and (p[e[:, 0]] == p[e[:, 1]]).all():
            break
        p = p2
    u, cn = np.unique(p, return_counts=True); o_ = np.argsort(-cn); print(o.name, 'islands', cn[o_][:6].tolist())
    if len(u) > 1:
        keep = p == u[o_[0]]; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(~keep)[0].tolist()], context='VERTS')
        me2 = bpy.data.meshes.new(o.name); bm.to_mesh(me2); bm.free(); o.data = me2


isl(B); isl(R)
# smooth top skin over old notch outlines, above seam only
TH2 = TH; bm = bmesh.new(); bm.from_mesh(R.data); Mw = R.matrix_world; sel = []
for v in bm.verts:
    p = Mw @ v.co
    if not 58 < p.z < 72:
        continue
    th = math.degrees(math.atan2(p.y - c[1], p.x - c[0])); h = p.z - ptop(p.x, p.y)
    if h < float(np.interp(th, TH, H)) + .08:
        continue
    for f in D['feat']:
        if f['name'] == 'P':
            continue
        a = math.radians((f['a'] + f['b']) / 2); s = math.radians((f['b'] - f['a']) / 2)
        ux, uy = math.cos(a), math.sin(a); tt = -(p.x - c[0]) * uy + (p.y - c[1]) * ux
        if (p.x - c[0]) * ux + (p.y - c[1]) * uy > 15 and abs(tt) < f['rw'] * math.sin(s) + .9 and h < f['top'] + .8:
            sel.append(v); break
print('smooth', len(sel))
for _ in range(25):
    bmesh.ops.smooth_vert(bm, verts=sel, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(R.data); bm.free(); R.data.update()
for n_ in ('_top', '_topg', '_plug'):
    bpy.data.objects.remove(bpy.data.objects[n_], do_unlink=True)
for m_ in list(bpy.data.meshes):
    if m_.users == 0:
        bpy.data.meshes.remove(m_)
print('Belt', len(B.data.vertices), 'Ref', len(R.data.vertices))
