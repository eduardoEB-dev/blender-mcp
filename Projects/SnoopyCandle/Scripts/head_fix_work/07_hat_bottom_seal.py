# HeadFix step 7: hat bottom -> smooth round onto plane Z + flat sealed bottom.
# Rerun-safe: restores _SC_Rest_Rebuild mesh from _SC_Rest_Rebuild_BEFORE_BOTTOM_SEAL if present.
import bpy, bmesh, numpy as np, math, builtins
_log=[]
LOG = r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/e5fe28c7-4ecf-4ac8-a0e4-149babb471d0/scratchpad/seal_log.txt"
def print(*a):
    _log.append(" ".join(map(str, a))); open(LOG, "w").write(chr(10).join(_log)); builtins.print(*a)
from mathutils import Vector
Z = 264.98076293945312
R = 3.0        # fillet radius at vertical walls (mm)
DIAG = False
N = 14         # profile segments
NAME = '_SC_Rest_Rebuild'; BK = NAME + '_BEFORE_BOTTOM_SEAL'
o = bpy.data.objects[NAME]; assert o.mode == 'OBJECT', o.mode
M = o.matrix_world; Mi = M.inverted(); S = M.to_3x3(); Si = Mi.to_3x3()
if BK in bpy.data.objects:
    o.data = bpy.data.objects[BK].data.copy(); o.data.name = NAME
else:
    bk = o.data.copy(); bk.name = BK
    bo = bpy.data.objects.new(BK, bk); bo.matrix_world = M.copy()
    for c in o.users_collection: c.objects.link(bo)
    bo.hide_set(True); bo.hide_render = True
bm = bmesh.new(); bm.from_mesh(o.data)
W = lambda v: M @ v.co
def fnz(f): return (S @ f.normal).normalized().z
nv0 = len(bm.verts)

# 1) delete ceiling sheet + slant rim: flood from inner-loop faces over down-facing faces below 266.3
bverts = {v for e in bm.edges if e.is_boundary for v in e.verts}
seed = [f for v in bverts if abs(W(v).z - Z) < 1e-3 for f in v.link_faces if fnz(f) < -0.3]
dele = set(); st = list(seed)
while st:
    f = st.pop()
    if f in dele: continue
    if fnz(f) > -0.3 or max(W(v).z for v in f.verts) > 266.3: continue
    dele.add(f)
    for e in f.edges:
        for g in e.link_faces:
            if g not in dele: st.append(g)
print('ceiling faces deleted', len(dele))
bmesh.ops.delete(bm, geom=list(dele), context='FACES')

# 2) delete near-vertical wall faces below Z+R
co = Mi @ Vector((0, 0, Z + R)); no = (Si.transposed() @ Vector((0, 0, 1))).normalized()
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-6)
wall = [f for f in bm.faces if abs(fnz(f)) < 0.75 and max(W(v).z for v in f.verts) < Z + R + 1e-3]
print('wall faces deleted', len(wall))
bmesh.ops.delete(bm, geom=wall, context='FACES')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')

# 3) boundary loops
bm.verts.ensure_lookup_table()
be = [e for e in bm.edges if e.is_boundary]
adj = {}
for e in be:
    a, b = e.verts; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
assert all(len(x) == 2 for x in adj.values()), 'non-simple boundary'
loops = []; seen = set()
for v0 in adj:
    if v0 in seen: continue
    lp = [v0]; seen.add(v0); prev = None; cur = v0
    while True:
        nx = [x for x in adj[cur] if x is not prev and x not in seen]
        if not nx: break
        prev, cur = cur, nx[0]; seen.add(cur); lp.append(cur)
    loops.append(lp)
loops.sort(key=len, reverse=True)
print('loops', [len(l) for l in loops])
for l in loops[1:]:
    if len(l) <= 12:
        ex = bm.faces.get(l)
        if ex is not None:  # isolated face -> drop it
            bmesh.ops.delete(bm, geom=[ex], context='FACES'); print('dropped isolated face')
        else: bm.faces.new(l)
loops = [l for l in loops if len(l) > 12]
if len(loops) != 1:
    for l in loops:
        Q=np.array([tuple(W(v)) for v in l]); print(len(l),'x %.1f..%.1f y %.1f..%.1f z %.2f..%.2f'%(Q[:,0].min(),Q[:,0].max(),Q[:,1].min(),Q[:,1].max(),Q[:,2].min(),Q[:,2].max()))
    raise ValueError('expected 1 boundary loop')
L = loops[0]; n = len(L)
P = np.array([tuple(W(v)) for v in L])
# orient CCW in xy
area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
if area < 0: L = L[::-1]; P = P[::-1]
# outward horizontal normal from smoothed loop tangent
def smooth(A, k):
    out = A.copy()
    for _ in range(k): out = (np.roll(out, 1, 0) + 2 * out + np.roll(out, -1, 0)) / 4
    return out
T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T[:, 2] = 0; T = smooth(T, 20)
T /= np.linalg.norm(T, axis=1)[:, None]
NH = np.c_[T[:, 1], -T[:, 0], np.zeros(n)]   # CCW -> right side = outward
# continuation direction: away from interior neighbours
C = np.zeros((n, 3))
Lset = set(L)
for i, v in enumerate(L):
    nb = [W(x) for e in v.link_edges for x in [e.other_vert(v)] if x not in Lset]
    if not nb: nb = [W(x) for f in v.link_faces for x in f.verts if x is not v]
    m = Vector(np.mean([tuple(q) for q in nb], axis=0))
    C[i] = tuple((W(v) - m).normalized())
C = smooth(C, 60); C /= np.linalg.norm(C, axis=1)[:, None]
H = P[:, 2] - Z
TH = np.degrees(np.arctan2(P[:, 1] - 2.69, P[:, 0] - 234.30))
for a in range(-180, 180, 10):
    m = (TH >= a) & (TH < a + 10)
    if m.any(): print('th %4d n%4d H %.2f..%.2f' % (a, m.sum(), H[m].min(), H[m].max()))
if DIAG: raise ValueError('diag stop')
tau = np.clip(np.sum(C * NH, 1), 0, 1)         # 0 = wall going down, 1 = surface heading outward
tau = smooth(tau, 400)
# user 2026-11-16: front-left corner (end wall meets slab, th -133..-119) must round INWARD like the walls -> tau 0 there, fade over 3 deg
THl = np.degrees(np.arctan2(P[:, 1] - 2.69, P[:, 0] - 234.30))
CORNER_L = (-133.0, -119.0)
fade = np.clip(np.maximum(CORNER_L[0] - THl, THl - CORNER_L[1]) / 3.0, 0, 1)
tau = tau * fade
# smooth jagged slab edge (front, tau>0.2): move boundary verts along loop, blend by tau
Ps = smooth(P, 30); wgt = np.clip((tau - 0.2) / 0.3, 0, 1)[:, None]
Pn = P * (1 - wgt) + Ps * wgt
print('edge smooth max move %.3f mm, n moved %d' % (np.linalg.norm(Pn - P, axis=1).max(), int((wgt[:, 0] > 0).sum())))
P = Pn
for v, p in zip(L, P): v.co = Mi @ Vector(tuple(p))
H = P[:, 2] - Z
Hs = smooth(H, 100)
# limit inset at tight convex corners (inset > local radius -> profiles cross -> folds)
Pq = smooth(P, 8)[:, :2]
d1 = np.roll(Pq, -1, 0) - Pq; ang = np.arctan2(d1[:, 1], d1[:, 0])
dang = (np.roll(ang, 0) - np.roll(ang, 1) + np.pi) % (2 * np.pi) - np.pi      # turn at vertex (CCW>0 = convex)
ds = 0.5 * (np.linalg.norm(d1, axis=1) + np.linalg.norm(np.roll(d1, 1, 0), axis=1))
kap = smooth(dang / np.maximum(ds, 1e-6), 6)
rad = np.where(kap > 1e-6, 1.0 / np.maximum(kap, 1e-6), 1e9)
lim = 0.8 * rad
for _ in range(3): lim = np.minimum(lim, np.minimum(np.roll(lim, 1), np.roll(lim, -1)) + 0.5 * ds)  # grow limit slowly away from corner
print('inset limited at %d verts (min lim %.2f)' % (int((lim < Hs).sum()), lim.min()))
c = -np.minimum(Hs * (1 - tau), lim)            # horizontal offset of end point (inward for walls)
E = P + NH * c[:, None]; E[:, 2] = Z
E = smooth(E, 15)
# never let the bottom point land outside the wall above it (user: corner must go INWARD, not outward)
outc = np.sum((E - P) * NH, 1); E = E - NH * np.clip(outc, 0, None)[:, None]; E[:, 2] = Z
# walls (tau 0): quarter round R onto plane. Shallow front slab edge (tau 1): NO roll, straight drop to plane (user).
kH = smooth(0.5523 * Hs, 20)
P1r = P + np.array([0, 0, -1.0]) * kH[:, None]  # round starts straight down (no outward bulge)
P2r = E + NH * kH[:, None]
P1l = P + (E - P) / 3; P2l = P + 2 * (E - P) / 3
tw = tau[:, None]
np.savez(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/e5fe28c7-4ecf-4ac8-a0e4-149babb471d0/scratchpad/seal_dump.npz', P=P, H=H, Hs=Hs, tau=tau, tau0=np.clip(np.sum(C * NH, 1), 0, 1), C=C, NH=NH, E=E)
P1 = P1r * (1 - tw) + P1l * tw
P2 = P2r * (1 - tw) + P2l * tw
ts = np.linspace(0, 1, N + 1)[1:]
rows = []
for t in ts:
    B = ((1 - t) ** 3) * P + 3 * ((1 - t) ** 2) * t * P1 + 3 * (1 - t) * t * t * P2 + (t ** 3) * E
    rows.append(B)
rows[-1][:, 2] = Z
# 4) build strip
prevrow = L
for j, B in enumerate(rows):
    newrow = [bm.verts.new(Mi @ Vector(tuple(p))) for p in B]
    for i in range(n):
        i2 = (i + 1) % n
        bm.faces.new((prevrow[i], prevrow[i2], newrow[i2], newrow[i])).smooth = True
    prevrow = newrow
bm.normal_update()
# 5) seal bottom
bot = [e for e in bm.edges if e.is_boundary]
f = bmesh.ops.holes_fill(bm, edges=bot, sides=0)['faces']
bmesh.ops.triangulate(bm, faces=f, quad_method='BEAUTY', ngon_method='BEAUTY')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
nb = sum(e.is_boundary for e in bm.edges); nm = sum(not e.is_manifold for e in bm.edges)
zmin = min(W(v).z for v in bm.verts)
bm.to_mesh(o.data); o.data.update()
print('verts', nv0, '->', len(bm.verts), 'loop', n, 'H %.2f..%.2f' % (H.min(), H.max()),
      'tau>0.5:', int((tau > 0.5).sum()), 'open', nb, 'nonmanifold', nm, 'zmin %.4f' % zmin)
