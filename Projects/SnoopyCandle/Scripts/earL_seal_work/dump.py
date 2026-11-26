# Live Blender, READ-ONLY: dump head (world) + seated EarL copy (translation 220,0,0) + socket face mask + user selection -> s0.npz
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
H = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; E = bpy.data.objects['V5_PlushEarL']
def wv(o, tx=None):
    m = o.data; co = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world, float)
    if tx is not None: M[:3, 3] = tx
    return co @ M[:3, :3].T + M[:3, 3]
V = wv(H); m = H.data
lt = np.zeros(len(m.polygons), int); m.polygons.foreach_get('loop_total', lt)
ls = np.zeros(len(m.polygons), int); m.polygons.foreach_get('loop_start', ls)
lv = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', lv)
sel = np.zeros(len(m.vertices), bool); m.vertices.foreach_get('select', sel)
pn = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('normal', pn); pn = pn.reshape(-1, 3)
pc = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('center', pc); pc = pc.reshape(-1, 3)
VE = wv(E, (220, 0, 0)); me = E.data; me.calc_loop_triangles()
TE = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', TE); TE = TE.reshape(-1, 3)
bv = BVHTree.FromPolygons([Vector(p) for p in VE], [tuple(t) for t in TE])
sock = np.zeros(len(pc), bool)
for i in np.nonzero((pc[:, 0] < 440) & (pc[:, 2] > 175) & (pc[:, 1] < 15) & (pc[:, 1] > -75))[0]:
    r = bv.find_nearest(Vector(pc[i]), 0.6)
    if r[0] is not None and pn[i] @ np.array(r[1]) < -0.7: sock[i] = True
np.savez_compressed(SD + 's0.npz', V=V, ls=ls, lt=lt, lv=lv, sel=sel, sock=sock, VE=VE, TE=TE)
print('dumped', len(V), len(lt), 'sock', sock.sum(), 'sel', sel.sum())
