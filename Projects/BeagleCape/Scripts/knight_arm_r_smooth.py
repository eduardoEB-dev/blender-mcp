# Offline (blender -b -P file -- <dir> <alpha>): smooth back of Clean_Arm_R + matching cape socket.
# In <dir>: armr.npz (Clean_Arm_R, x0 frame), orig.npz (Original_DogKnight, x0 frame, scale applied), cfit.npz (per-slice circle fits).
# Back wedge (theta 150-236 about smoothed slice centres c(d), seam frame, d 0..-21.5): radius = linear blend between the clean edge radii (ray cast), so it meets the original at both edges.
# Cape: next knight_arm_r_capevox.py (voxel fill + cutter), then knight_arm_r_cape.py.
import bpy, bmesh, sys, math, numpy as np
ARGS = sys.argv[sys.argv.index('--') + 1:]; SP = ARGS[0] + '/'; 
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
cR = np.array([-20.82, 21.74, 70.53]); n = np.array([.593, .12, .796]); n /= np.linalg.norm(n)
u = np.cross(n, [0, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(n, u)
W0, W1, D0, D1 = 150.0, 236.0, 0.8, -21.5

# smoothed slice centres c(d)
cf = np.load(SP + 'cfit.npz'); Dc, Fc = cf['D'], cf['F']
ok = (Dc > -6.0) | ((Dc < -8.0) & (Dc > -13.8)) | (Dc < -19.0)
dg = np.arange(2.0, -26.0, -.1); cx = np.interp(-dg, -Dc[ok], Fc[ok, 0]); cy = np.interp(-dg, -Dc[ok], Fc[ok, 1])
k = np.exp(-.5 * (np.arange(-30, 31) * .1 / 1.0) ** 2); k /= k.sum()
cx = np.convolve(np.pad(cx, 30, mode='edge'), k, 'valid'); cy = np.convolve(np.pad(cy, 30, mode='edge'), k, 'valid')
def cen(d):
    return np.c_[np.interp(-d, -dg, cx), np.interp(-d, -dg, cy)]

def frame(P):
    D = P - cR; return D @ n, np.c_[D @ u, D @ w]
def unframe(d, q):
    return cR + np.outer(d, n) + np.outer(q[:, 0], u) + np.outer(q[:, 1], w)

def mkobj(name, V, T):
    m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(V).tolist(), [], np.asarray(T).tolist()); m.update()
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
def load(f, name):
    d = np.load(SP + f); return mkobj(name, d['V'], d['T'])
def verts(o):
    V = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', V); return V.reshape(-1, 3)
def setverts(o, V):
    o.data.vertices.foreach_set('co', V.ravel()); o.data.update()
def dup(o, name):
    x = bpy.data.objects.new(name, o.data.copy()); sc.collection.objects.link(x); return x
def bo(o_, op, cu):
    m = o_.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cu; m.solver = 'MANIFOLD'
    bpy.context.view_layer.update(); e = o_.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = bpy.data.meshes.new_from_object(e)
    o_.modifiers.remove(m); o_.data = me_; return len(me_.polygons)
def grow(o, d, name):
    x = dup(o, name); bm = bmesh.new(); bm.from_mesh(x.data); bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * d
    bm.to_mesh(x.data); bm.free(); return x
def islands(o, keep_min=200, label=''):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); gr = []
    for s in bm.verts:
        if s in seen: continue
        q = [s]; seen.add(s); g = [s]
        while q:
            a = q.pop()
            for e in a.link_edges:
                x = e.other_vert(a)
                if x not in seen: seen.add(x); q.append(x); g.append(x)
        gr.append(g)
    gr.sort(key=len, reverse=True)
    drop = [v for g in gr[1:] if len(g) < keep_min for v in g]
    print(label, 'islands', [(len(g), [round(sum(v.co[i] for v in g) / len(g), 1) for i in range(3)]) for g in gr[:5]], 'dropped', len(drop), 'faces', len(bm.faces))
    if drop: bmesh.ops.delete(bm, geom=drop, context='VERTS')
    bad = sum(len(e.link_faces) != 2 for e in bm.edges)
    m = bpy.data.meshes.new(o.name); bm.to_mesh(m); bm.free(); o.data = m; return bad

A = load('armr.npz', 'A'); nA = len(A.data.vertices)

# radius map: ray cast inward from r 17 about c(d) gives outermost arm surface; back wedge radius = linear blend of the two clean edge radii
from mathutils.bvhtree import BVHTree
from mathutils import Vector
dA = np.load(SP + 'armr.npz'); bvh = BVHTree.FromPolygons(dA['V'].tolist(), dA['T'].tolist())
def edge_r(dd, t):
    cc = cen(np.array([dd]))[0]; dv = math.cos(t) * u + math.sin(t) * w; o = cR + dd * n + cc[0] * u + cc[1] * w + 17 * dv
    h = bvh.ray_cast(Vector(o), Vector(-dv), 17); return 17 - h[3] if h[0] else 0.0

def sector(name, ds, rout, rin, ta=None, tb=None):
    # closed annular sector solid, rings over d; rout(dd, t) outer radius, rin(dd) inner radius, about c(d)
    bm = bmesh.new(); rings = []; th = np.radians(np.linspace(W0 if ta is None else ta, W1 if tb is None else tb, 48))
    for dd in ds:
        cc = cen(np.array([dd]))[0]; ri = rin(dd); ro = rout(dd, th)
        pts = [cc + r_ * np.array([math.cos(t), math.sin(t)]) for t, r_ in zip(th, ro)] + [cc + ri * np.array([math.cos(t), math.sin(t)]) for t in th[::-1]]
        rings.append([bm.verts.new(unframe(np.array([dd]), np.array([p]))[0]) for p in pts])
    m_ = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(m_):
            k_ = (j + 1) % m_; bm.faces.new((rings[i][j], rings[i][k_], rings[i + 1][k_], rings[i + 1][j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

RIN = lambda dd: 6.4 if dd > -3.9 else 3.5   # clears key pockets near seam
t0, t1 = math.radians(W0), math.radians(W1)
def rz(dd, th):
    # inside the wedge: blend of edge radii; 1.5 deg past each edge + 0.2 below: own ray radius - 0.05 (hidden in the arm, so the union has no wall at the wedge planes)
    r0, r1 = edge_r(dd, t0), edge_r(dd, t1); f = (th - t0) / (t1 - t0); r = r0 + (r1 - r0) * f
    out = (th < t0) | (th > t1) | (dd < D1)
    for i in np.nonzero(out)[0]:
        e = edge_r(dd, th[i]); r[i] = e - .05 if e > RIN(dd) + .5 else r[i]
    return np.maximum(r, RIN(dd) + .3)
W = sector('W', np.arange(D0, D1 - 1e-6, -.1), lambda dd, th: np.full(len(th), 16.0), RIN)
Z = sector('Z', np.r_[0.0, np.arange(-.1, D1 - 1e-6, -.1), D1 - .1, D1 - .2], rz, lambda dd: RIN(dd) - .3, W0 - 1.5, W1 + 1.5)  # 0.3 deeper than cut: no coplanar inner wall
print('A-W', bo(A, 'DIFFERENCE', W)); print('A|Z', bo(A, 'UNION', Z))
badA = islands(A, keep_min=10**9, label='arm')
print('arm', nA, '->', len(A.data.vertices), 'bad', badA)
for o_, f in ((A, 'armr_new.npz'), (W, 'wedge.npz')):
    m = o_.data; m.calc_loop_triangles(); T = np.zeros(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', T)
    np.savez(SP + f, V=verts(o_), T=T.reshape(-1, 3))
bpy.ops.wm.save_as_mainfile(filepath=SP + 'armfix.blend')
