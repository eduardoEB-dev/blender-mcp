# Live Blender, READ-ONLY: dump working head (_TMP_Head_V5_EarLSealed, world) + seated EarR copy (translation 220,0,0) + socket lining mask
# + approved patch / classes from scratchpad rpatch.pkl (face ids of the same head mesh) -> s0.npz
import bpy, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
SP = r'C:/Users/eduar/AppData/Local/Temp/claude/fdef9b944d65156b/fefd7d07-bd8d-4a15-a863-90fe15aa5561/scratchpad/'
H = bpy.data.objects['_TMP_Head_V5_EarLSealed']; E = bpy.data.objects['V5_PlushEarR']
assert len(H.data.vertices) == 346102
def wv(o, tx=None):
    m = o.data; co = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world, float)
    if tx is not None: M[:3, 3] = tx
    return co @ M[:3, :3].T + M[:3, 3]
V = wv(H); m = H.data
lt = np.zeros(len(m.polygons), int); m.polygons.foreach_get('loop_total', lt)
ls = np.zeros(len(m.polygons), int); m.polygons.foreach_get('loop_start', ls)
lv = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', lv)
pn = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('normal', pn); pn = pn.reshape(-1, 3)
pc = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('center', pc); pc = pc.reshape(-1, 3)
VE = wv(E, (220, 0, 0)); me = E.data; me.calc_loop_triangles()
TE = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', TE); TE = TE.reshape(-1, 3)
bv = BVHTree.FromPolygons([Vector(p) for p in VE], [tuple(t) for t in TE])
lo = VE.min(0) - 2; hi = VE.max(0) + 2
sock = np.zeros(len(pc), bool); edist = np.full(len(pc), 99.0)
for i in np.nonzero(np.all((pc > lo - 12) & (pc < hi + 12), 1))[0]:
    r = bv.find_nearest(Vector(pc[i]), 14.0)
    if r[0] is None: continue
    edist[i] = r[3]
    if r[3] < 0.6 and pn[i] @ np.array(r[1]) < -0.7: sock[i] = True
R = pickle.load(open(SP + 'rpatch.pkl', 'rb'))
patch = np.zeros(len(pc), bool); patch[R['patch']] = True
cls = np.zeros(len(pc), int)  # 0 other, 1 visible, 2 covered, 3 inside, 4 hat
for i, c in R['cls'].items(): cls[i] = {'visible': 1, 'covered': 2, 'inside': 3, 'hat': 4}[c]
np.savez_compressed(SD + 's0.npz', V=V, ls=ls, lt=lt, lv=lv, sock=sock, patch=patch, cls=cls, edist=edist, pn=pn, VE=VE, TE=TE)
print('dumped V %d F %d | sock %d | patch %d | cls counts %s' % (len(V), len(lt), sock.sum(), patch.sum(), np.bincount(cls).tolist()))
