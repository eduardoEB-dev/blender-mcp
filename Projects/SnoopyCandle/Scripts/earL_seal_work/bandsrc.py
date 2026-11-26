# READ-ONLY: residual (local quad fit, r=2.5, normal-filtered) at BackProposal surface points on: precut, current dup, first recut
import bpy, numpy as np
from mathutils.kdtree import KDTree
BP = bpy.data.objects['_TMP_EarL_BackProposal'].data
pts = [v.co.copy() for v in BP.vertices]
def resid_mesh(me, label):
    V = np.array([tuple(v.co) for v in me.vertices]); N = np.array([tuple(v.normal) for v in me.vertices])
    loc = np.nonzero(np.linalg.norm(V - np.array((395, 2, 248)), axis=1) < 22)[0]; kd = KDTree(len(loc))
    for i in loc: kd.insert(V[i], i)
    kd.balance(); out = []
    for q in pts:
        co, i, d = kd.find(q)
        if d > 0.1: continue
        p = V[i]; n = N[i]; nb = [j for (_, j, _) in kd.find_range(p, 2.5) if N[j] @ n > 0.5]
        if len(nb) < 8: continue
        t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
        Q = V[nb] - p; x, y, z = Q @ t1, Q @ t2, Q @ n
        c, *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x, y, x * x, x * y, y * y], z, rcond=None); out.append(abs(c[0]))
    out = np.array(out); print('%-10s n %3d resid p50 %.3f p95 %.3f max %.3f' % (label, len(out), np.median(out), np.percentile(out, 95), out.max()))
resid_mesh(bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut'], 'precut'); resid_mesh(bpy.data.objects['_TMP_Head_V5_EarLSealed'].data, 'current'); resid_mesh(bpy.data.meshes['_TMP_Head_V5_EarLSealed_recut1'], 'recut1')
