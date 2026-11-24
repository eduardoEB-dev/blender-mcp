# Offline (blender -b -P file -- <dir>): Nose, Eye_R, Eye_L, Brow_L off upper.npz (x 0). Same crease data + schemes as knight_nose_cut.py + knight_eye_cut.py.
# Whole mesh is closed now, so eye + brow booleans run directly on it, no patch. Out: head.npz + one npz per part in face_parts.json.
import bpy, bmesh, json, math, sys, numpy as np
from mathutils import Vector, Matrix
ARGS = sys.argv[sys.argv.index('--') + 1:]; SP = ARGS[0] + '/'
A = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"; sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def load(f, name):
    d = np.load(SP + f); m = bpy.data.meshes.new(name); m.from_pydata(d['V'].tolist(), [], d['T'].tolist()); m.update()
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o


def bo(o, op, cu):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e)
    o.modifiers.remove(m); o.data = me; return len(me.polygons)


def report(o, keep=True):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); gr = []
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
    print(o.name, 'islands', [(len(g), [round(min(v.co[i] for v in g), 1) for i in range(3)], [round(max(v.co[i] for v in g), 1) for i in range(3)]) for g in gr[:5]], 'bad', sum(len(e.link_faces) != 2 for e in bm.edges))
    if keep:
        for g in gr[1:]:
            bmesh.ops.delete(bm, geom=g, context='VERTS')
        m = bpy.data.meshes.new(o.name); bm.to_mesh(m); o.data = m
    bm.free()


def save(o, f):
    m = o.data; V_ = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V_); V_ = V_.reshape(-1, 3)
    W_ = np.array(o.matrix_world); V_ = V_ @ W_[:3, :3].T + W_[:3, 3]; m.calc_loop_triangles()
    T_ = np.zeros(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', T_); np.savez(SP + f, V=V_, T=T_.reshape(-1, 3))


H = load('upper.npz', 'Head')
PARTS = {}
# nose: mesh cut on crease plane, flat back + seat, 2 x 3 mm keys
src = open(A + "knight_leg_cut.py", encoding="utf-8").read()
RMIN, RMAX = 4.5, 7.2; POCKET, KEY = 3.0, 2.7
src = src.replace("< 1e-7 for v in e.verts", "< 1e-4 for v in e.verts")   # coords are mm here, not 1 / 183.54
exec(src.split("TARGETS = globals()")[0], globals())
POCKET, KEY, DEPTH, KEY_L = 3.0, 2.7, 3.2, 6.2
J = json.load(open(SCRIPTS + "knight_nose.json")); c = np.array(J["c"]); R = np.array(J["R"])
KEYS_U = (2.9, -2.3); a = POCKET / 2
squares = [[(x + p, q) for p, q in ((-a, -a), (a, -a), (a, a), (-a, a))] for x in KEYS_U]
lb = cut(H, c, R, 0.0, (0.0, 0.0), squares)
m = bpy.data.meshes.new('Nose'); bmesh.ops.recalc_face_normals(lb, faces=lb.faces[:]); lb.to_mesh(m); lb.free()
N = bpy.data.objects.new('Nose', m); sc.collection.objects.link(N); report(N); save(N, 'p_Nose.npz'); PARTS['Clean_Nose'] = ['p_Nose.npz', 'black']
Rm = Matrix(R.T.tolist()).to_4x4(); assert Rm.determinant() > 0, 'frame flipped'
for k, x in enumerate(KEYS_U):
    kb = bmesh.new(); bmesh.ops.create_cube(kb, size=1)
    for v in kb.verts:
        v.co = Vector((v.co.x * KEY, v.co.y * KEY, v.co.z * KEY_L))
    me = bpy.data.meshes.new('k'); kb.to_mesh(me); kb.free(); g = bpy.data.objects.new('k', me); sc.collection.objects.link(g)
    g.matrix_world = Matrix.Translation(c + R.T @ np.array([x, 0, 0])) @ Rm; bpy.context.view_layer.update()
    save(g, f'p_KeyNose{k + 1}.npz'); PARTS[f'GlueKey_Clean_Nose{k + 1}'] = [f'p_KeyNose{k + 1}.npz', 'black']
report(H, False)

# eyes + brow: prism on crease, socket wall on crease, part inset 0.12, letter in back
esrc = open(A + "knight_eye_cut.py", encoding="utf-8").read().split('kw = bpy.data.objects["Knight_Work"]')[0]
for SIDE, JSON, NAME in (('r', 'knight_eye_r.json', 'Eye_R'), ('l', 'knight_eye_l.json', 'Eye_L'), ('l', 'knight_brow_l.json', 'Brow_L')):
    DRY = True
    exec(esrc, globals())
    PIN = J.get("inset_outline") or [tuple(p) for p in offset(OL, -INSET)]
    P0 = prism("_p0", [tuple(p) for p in PIN], FLOOR, TOP); P1 = prism("_p1", [tuple(p) for p in OL], FLOOR, TOP); LT = letter("_let")
    PB = prism("_br", [tuple(p) for p in BRIDGE], BFLOOR, TOP) if BRIDGE else None
    e = bpy.data.objects.new(NAME, H.data.copy()); sc.collection.objects.link(e)
    print(NAME, 'plug', bo(e, 'INTERSECT', P0), 'letter', bo(e, 'DIFFERENCE', LT)); report(e)
    print(' socket', bo(H, 'DIFFERENCE', P1), bo(H, 'DIFFERENCE', PB) if PB else '')
    save(e, f'p_{NAME}.npz'); PARTS['Clean_' + NAME] = [f'p_{NAME}.npz', 'black']
report(H); save(H, 'head.npz'); json.dump(PARTS, open(SP + 'face_parts.json', 'w')); print('parts', list(PARTS))
