# HeadFix step 7: hat bottom -> smooth round onto plane Z + flat sealed bottom.
# Rerun-safe: restores _SC_Rest_Rebuild mesh from _SC_Rest_Rebuild_BEFORE_BOTTOM_SEAL if present.
import bpy, bmesh, numpy as np, math, builtins
_log=[]
LOG = r"G:/Blender/blender-mcp/scratch/seal_v2_log.txt"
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
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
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

np.savez('G:/Blender/blender-mcp/scratch/seal_v2_boundary.npz',P=P,C=C,NH=NH)
mesh=bpy.data.meshes.new('hat_seal_v2_prepared');bm.to_mesh(mesh);bm.free()
bo=bpy.data.objects.new('hat_seal_v2_prepared',mesh);bpy.context.collection.objects.link(bo);bo.matrix_world=M.copy();bo.hide_set(True);bo.hide_render=True
# Store ordered seam coordinates to map back to its vertices.
print('prepared only; live hat unchanged')
