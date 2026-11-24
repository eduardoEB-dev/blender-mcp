# Offline (blender -b -P file -- <dir>): both arms off head.npz (x 0). Arm = own shape, cape stays intact, cape + body get a concave socket.
# Arm_L: hull cutter as knight_arm_l_steps (arm cylinder + half disc of seam circle, flat at seam plane).
# Arm_R: arm shape = old Arm_R voxel solid grown 0.7 (arm fused to cape, no clean cylinder there) + prism on the ring edge, Dia 16.7, flat at seam plane.
# Keys at old positions. Body cut 0.1 oversize. Out: torso.npz, arm_l.npz, arm_r.npz, arm_parts.json.
import bpy, bmesh, json, math, sys, numpy as np
from mathutils import Vector, Matrix
ARGS = sys.argv[sys.argv.index('--') + 1:]; SP = ARGS[0] + '/'
A_ = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"; sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
PK = json.load(open(A_ + 'knight_cut_picks.json')); KEYS = json.load(open(SP + 'armkeys.json'))


def load(f, name):
    d = np.load(SP + f); m = bpy.data.meshes.new(name); m.from_pydata(d['V'].tolist(), [], d['T'].tolist()); m.update()
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o


def mk(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o


def dup(o, name):
    x = bpy.data.objects.new(name, o.data.copy()); sc.collection.objects.link(x); return x


def bo(o_, op, cu):
    m = o_.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    bpy.context.view_layer.update(); e = o_.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = bpy.data.meshes.new_from_object(e)
    o_.modifiers.remove(m); o_.data = me_; return len(me_.polygons)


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


def split(o, name):
    # o keeps largest island; other islands over 200 verts move to a new object, smaller ones are thin slivers + go
    bm, gr = groups(o); rest = [g for g in gr[1:] if len(g) >= 200]; tp = None
    if rest:
        nb = bmesh.new(); mp = {}
        ss = {v for g in rest for v in g}
        for f in {f for v in ss for f in v.link_faces}:
            try:
                nb.faces.new([mp.setdefault(v, nb.verts.new(v.co)) for v in f.verts])
            except ValueError:
                pass
        tp = mk(name, nb)
    for g in gr[1:]:
        bmesh.ops.delete(bm, geom=g, context='VERTS')
    m = bpy.data.meshes.new(o.name); bm.to_mesh(m); bm.free(); o.data = m
    return tp


def grow(o, d, name):
    x = dup(o, name); bm = bmesh.new(); bm.from_mesh(x.data); bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * d
    bm.to_mesh(x.data); bm.free(); return x


def frame_mat(cw, R):
    M = Matrix(R.T.tolist()).to_4x4(); M.translation = Vector(cw); return M


def box(name, M, w, h0, h1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = M @ Vector((v.co.x * w, v.co.y * w, (v.co.z + .5) * (h1 - h0) + h0))
    return mk(name, bm)


def disc(name, M, r, h0, h1, seg=192):
    bm = bmesh.new(); a = [bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h0))) for i in range(seg)]
    b = [bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h1))) for i in range(seg)]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(seg):
        j = (i + 1) % seg; bm.faces.new((a[i], a[j], b[j], b[i]))
    return mk(name, bm)


def save(o, f):
    m = o.data; V_ = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V_); V_ = V_.reshape(-1, 3)
    W_ = np.array(o.matrix_world); V_ = V_ @ W_[:3, :3].T + W_[:3, 3]; m.calc_loop_triangles()
    T_ = np.zeros(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', T_); np.savez(SP + f, V=V_, T=T_.reshape(-1, 3))


def take_arm(S, T, name):
    # split on T exactly so the arm pieces share faces + union clean, body gets the 0.1 clearance after
    Ar = dup(S, name); print(name, 'A', bo(Ar, 'INTERSECT', T), 'S', bo(S, 'DIFFERENCE', T))
    tp = split(S, '_tp'); split(Ar, '_x')
    if tp:
        print(' rejoin', bo(Ar, 'UNION', tp)); split(Ar, '_x2')
    Tg = grow(T, .1, '_tg'); print(' clearance', bo(S, 'DIFFERENCE', Tg)); split(S, '_x3')
    return Ar


def keys_for(Ar, S, kn, off=None):
    out = {}
    for n in kn:
        Mk = Matrix(KEYS[n]['M'])
        if off is not None:
            Mk = Matrix.Translation(off(Mk.translation)) @ Mk
        ca = box('_ca', Mk, 4.0, -3.2, 2.0); cb = box('_cb', Mk, 4.0, -2.0, 3.2); bo(Ar, 'DIFFERENCE', ca); bo(S, 'DIFFERENCE', cb)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Mk @ Vector((v.co.x * 3.7, v.co.y * 3.7, v.co.z * 6.2))
        k = mk('GlueKey_Clean_' + n.split('GlueKey_')[1], bm); save(k, 'p_' + k.name + '.npz'); out[k.name] = 'p_' + k.name + '.npz'
    return out


S = load('head.npz', 'S'); PARTS = {}
# ---- Arm_L
P = np.array(PK['arm_l_circle']); c0 = P.mean(0); n = np.linalg.svd(P - c0)[2][2]; n = n if n @ (-c0 * [1, 1, 0]) > 0 else -n
u = np.cross(n, [0, 0, 1.]); u /= np.linalg.norm(u); R = np.stack([u, np.cross(n, u), n]); q = (P - c0) @ R.T
s_ = np.linalg.lstsq(np.c_[2 * q[:, 0], 2 * q[:, 1], np.ones(len(q))], (q[:, :2] ** 2).sum(1), rcond=None)[0]
r = (s_[2] + s_[0] ** 2 + s_[1] ** 2) ** .5; cw = c0 + R.T @ np.array([s_[0], s_[1], 0]); M = frame_mat(cw, R); print('L circle', cw.round(2), round(r, 2))
P2 = np.array(PK['arm_l_seam']); c2 = P2.mean(0); n2 = np.linalg.svd(P2 - c2)[2][2]; n2 = n2 if n2 @ (-c2 * [1, 1, 0]) > 0 else -n2
u2 = np.cross(n2, [0, 0, 1.]); u2 /= np.linalg.norm(u2); R2 = np.stack([u2, np.cross(n2, u2), n2]); Ca = c2 + R2.T @ np.array([-.2, -.8, 0]); M2 = frame_mat(Ca, R2)
RA, BD = 9.0, 8.0; seg = 96
pts = [M2 @ Vector((RA * math.cos(2 * math.pi * i / seg), RA * math.sin(2 * math.pi * i / seg), -3.0)) for i in range(seg)]
for i in range(seg):
    t = 2 * math.pi * i / seg; p = np.array(M2 @ Vector((RA * math.cos(t), RA * math.sin(t), 0))); d = -(p - cw) @ R[2] / (n2 @ R[2]); pts.append(Vector(p + n2 * d))
for h in (0.0, -BD):
    pts += [M @ Vector((r * math.cos(math.pi * i / seg), r * math.sin(math.pi * i / seg), h)) for i in range(seg + 1)]
bm = bmesh.new(); vv = [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=vv); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
TL = mk('_TL', bm); big = box('_big', M, 160.0, 0.0, 70.0); print('TL', bo(TL, 'DIFFERENCE', big))
AL = take_arm(S, TL, 'Arm_L')
PARTS.update(keys_for(AL, S, ('GlueKey_Arm_L1', 'GlueKey_Arm_L2')))
# ---- Arm_R
cR = np.array([-20.82, 21.74, 70.53]); nR = np.array([.593, .12, .796]); nR /= np.linalg.norm(nR); uR = np.cross(nR, [0, 0, 1.]); uR /= np.linalg.norm(uR); RR = np.stack([uR, np.cross(nR, uR), nR]); MR = frame_mat(cR, RR)
Oa = load('oldarmr.npz', '_Oa'); rm = Oa.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .2; rm.use_smooth_shade = False; bpy.context.view_layer.update()
Oa.data = bpy.data.meshes.new_from_object(Oa.evaluated_get(bpy.context.evaluated_depsgraph_get())); Oa.modifiers.clear()
TR = grow(Oa, .7, '_TR'); pr = disc('_pr', MR, 8.35, -6.0, .5); print('TR u', bo(TR, 'UNION', pr)); big = box('_big2', MR, 160.0, 0.0, 70.0); print('TR', bo(TR, 'DIFFERENCE', big))
AR = take_arm(S, TR, 'Arm_R')
PARTS.update(keys_for(AR, S, ('GlueKey_Arm_R1', 'GlueKey_Arm_R2'), off=lambda p: Vector(-nR * ((np.array(p) - cR) @ nR))))
# hem lip blade on the fist: everything inside the skirt's own radius goes, fist stops at that radius anyway
Lw = np.load(SP + 'lower.npz')['V']; cb_ = np.array([2.0, 3.0]); thl = np.degrees(np.arctan2(Lw[:, 1] - cb_[1], Lw[:, 0] - cb_[0])) % 360; rl = np.hypot(Lw[:, 0] - cb_[0], Lw[:, 1] - cb_[1])
Tq = np.linspace(150, 188, 39); RH = []
for t in Tq:
    m_ = (np.abs(thl - t) < 3) & (Lw[:, 2] > 33.5) & (Lw[:, 2] < 38.5); RH.append(rl[m_].max() + .15)
bm = bmesh.new(); Z0, Z1 = 28.0, 38.5
Q = [[bm.verts.new((cb_[0] + r_ * math.cos(math.radians(t)), cb_[1] + r_ * math.sin(math.radians(t)), z_)) for r_, z_ in ((18.0, Z0), (rh, Z0), (rh, Z1), (18.0, Z1))] for t, rh in zip(Tq, RH)]
for i in range(len(Tq) - 1):
    for j in range(4):
        k_ = (j + 1) % 4; bm.faces.new((Q[i][j], Q[i + 1][j], Q[i + 1][k_], Q[i][k_]))
bm.faces.new(Q[0][::-1]); bm.faces.new(Q[-1])
Bl = mk('_bl', bm); print('blade', bo(AR, 'DIFFERENCE', Bl))
split(S, '_y'); split(AL, '_y'); split(AR, '_y')
save(S, 'torso.npz'); save(AL, 'arm_l.npz'); save(AR, 'arm_r.npz'); json.dump(PARTS, open(SP + 'arm_parts.json', 'w')); print(list(PARTS))
for o, nm in ((AL, 'AL'), (AR, 'AR')):
    print(nm, [round(x, 1) for x in o.dimensions], len(o.data.vertices))
