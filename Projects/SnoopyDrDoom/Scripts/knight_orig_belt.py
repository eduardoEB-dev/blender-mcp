# Offline (blender -b -P file -- <dir>): Belt, Buckle, pouch Button off the body left by knight_orig_lower.py (body.npz, x 0).
# Top side same as knight_belt_seam_top.py: body keeps a plug, flat at mid plane, cone 3.2 inset out to skin at seam, belt = open ring.
# Buckle + button: knight_buckle_cut.py + knight_button_cut.py run as they are on the new belt.
# Out: upper.npz, belt.npz, buckle.npz, button.npz, dowel_buckle.npz (x 0).
import bpy, bmesh, json, math, sys, numpy as np
from mathutils import Vector, Matrix
ARGS = sys.argv[sys.argv.index('--') + 1:]; SP = ARGS[0] + '/'
A = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
D = json.load(open(A + "knight_belt.json")); Sm = json.load(open(A + "knight_belt_seam_top.json"))
st, sb = D['top'], D['bot']; c = D['c']; sc = bpy.context.scene; INSET = 3.2
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
ptop = lambda x, y: x * st[0] + y * st[1] + st[2]
pbot = lambda x, y: x * sb[0] + y * sb[1] + sb[2]
pmid = lambda x, y: (ptop(x, y) + pbot(x, y)) / 2
TH = np.array(Sm['th'])[::2]; H = np.array(Sm['h'])[::2]; RS = np.array(Sm['rf'])[::2]


def load(f, name):
    d = np.load(SP + f); m = bpy.data.meshes.new(name); m.from_pydata(d['V'].tolist(), [], d['T'].tolist()); m.update()
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o


def mk(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def bo(o, op, cu):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e)
    o.modifiers.remove(m); o.data = me; return len(me.polygons)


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


def zone():
    # belt outline + pouch box, tall enough for the seam and every tip
    O = np.array(D['outline'], float); rv = O - np.array(c); O = np.array(c) + rv * (1 + 1.5 / np.linalg.norm(rv, axis=1))[:, None]
    bm = bmesh.new(); Lo = [bm.verts.new((x, y, pbot(x, y) - 7)) for x, y in O]; Hi = [bm.verts.new((x, y, ptop(x, y) + 5)) for x, y in O]
    cl = bm.verts.new((c[0], c[1], pbot(*c) - 7)); ch = bm.verts.new((c[0], c[1], ptop(*c) + 5)); n = len(O)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((Lo[i], Lo[j], Hi[j], Hi[i])); bm.faces.new((cl, Lo[j], Lo[i])); bm.faces.new((ch, Hi[i], Hi[j]))
    z = mk('_z', bm)
    f = [x for x in D['feat'] if x['name'] == 'P'][0]; a = math.radians((f['a'] + f['b']) / 2); h = math.radians((f['b'] - f['a']) / 2)
    u = (math.cos(a), math.sin(a)); t = (-u[1], u[0]); w = f['rw'] * math.sin(h) + .6; bm = bmesh.new()
    xy = [(c[0] + u[0] * p + t[0] * q, c[1] + u[1] * p + t[1] * q) for p in (10, f['uf'] + 6) for q in (-w, w)]
    Tp = [bm.verts.new((x, y, ptop(x, y) + f['top'] + 2)) for x, y in xy]; Bo = [bm.verts.new((x, y, pbot(x, y) + f['bot'] - 1)) for x, y in xy]
    bm.faces.new([Tp[i] for i in (0, 1, 3, 2)]); bm.faces.new([Bo[i] for i in (2, 3, 1, 0)])
    for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
        bm.faces.new((Tp[i], Bo[i], Bo[j], Tp[j]))
    p = mk('_zp', bm); print('zone', bo(z, 'UNION', p)); return z


def groups(o):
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
    print(o.name, 'islands', [(len(g), [round(min(v.co[i] for v in g), 1) for i in range(3)], [round(max(v.co[i] for v in g), 1) for i in range(3)]) for g in gr[:7]], 'bad', sum(len(e.link_faces) != 2 for e in bm.edges))
    return bm, gr


def keep_main(o):
    bm, gr = groups(o)
    for g in gr[1:]:
        bmesh.ops.delete(bm, geom=g, context='VERTS')
    m = bpy.data.meshes.new(o.name); bm.to_mesh(m); bm.free(); o.data = m


def save(o, f):
    m = o.data; V_ = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V_); m.calc_loop_triangles()
    T_ = np.zeros(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', T_)
    np.savez(SP + f, V=V_.reshape(-1, 3), T=T_.reshape(-1, 3))


W = load('body.npz', 'W'); Z = zone(); Tg = topv('_tg', .1)
print('zone-top', bo(Z, 'DIFFERENCE', Tg))
B = bpy.data.objects.new('Belt', W.data.copy()); sc.collection.objects.link(B)
print('Belt', bo(B, 'INTERSECT', Z)); keep_main(B); save(B, 'belt_raw.npz')
X = bpy.data.objects.new('X', B.data.copy()); sc.collection.objects.link(X)
bm = bmesh.new(); bm.from_mesh(X.data); bm.normal_update()
for v in bm.verts:
    v.co += v.normal * .1
bm.to_mesh(X.data); bm.free()
U = bpy.data.objects.new('U', W.data.copy()); sc.collection.objects.link(U); print('Upper', bo(U, 'DIFFERENCE', X)); keep_main(U)
# buckle + button: the existing scripts on the new belt
bpy.data.collections.new('Parts'); sc.collection.children.link(bpy.data.collections['Parts'])
s = open(A + 'knight_buckle_cut.py', encoding='utf-8').read()
for a_, b_ in (("assert 'DoomSnoopy' in bpy.data.filepath\n", ""), ("assert len(B.data.vertices) == 45943\n", "")):
    assert a_ in s; s = s.replace(a_, b_)
exec(s, globals())
s = open(A + 'knight_button_cut.py', encoding='utf-8').read()
for a_, b_ in ((" and len(B.data.vertices)==EXPECT and 'DoomSnoopy' in bpy.data.filepath", ""), ("bpy.ops.wm.save_mainfile(); print('saved')\n", "")):
    assert a_ in s; s = s.replace(a_, b_)
exec(s, globals())
for n_, f_ in (('Belt', 'belt.npz'), ('Buckle', 'buckle.npz'), ('Button_Pouch', 'button.npz'), ('Dowel_Buckle', 'dowel_buckle.npz'), ('U', 'upper.npz')):
    o = bpy.data.objects[n_]; save(o, f_); print(n_, len(o.data.vertices), o.dimensions[:] if False else '')
