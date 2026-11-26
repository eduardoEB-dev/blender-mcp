from common import *

from scipy.spatial import cKDTree
import pickle
S, V, PL = load(); Zd = pickle.load(open(SD + 'zone.pkl', 'rb')); L = Zd['L']; Z = set(Zd['Z'].tolist()); c0 = V[L].mean(0)
zv = set(int(x) for i in Z for x in PL[i]); near = np.linalg.norm(V - c0, axis=1) < 60
cand = [i for i, f in enumerate(PL) if near[f].all()]
vn = np.zeros((len(V), 3))
for i in cand:
    n = pnormal(V, PL[i])
    for x in PL[i]: vn[x] += n
vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None]
kb = cKDTree(V[L]); nn_ = np.nonzero(near)[0]; dd = kb.query(V[nn_])[0]
sv = set(int(x) for i in np.nonzero(S['sock'])[0] for x in PL[i])
ring = np.array([x for x, d in zip(nn_, dd) if d < 6 and x not in zv and x not in sv and V[x, 2] < ZP - 0.05])
Q = np.r_[V[L], V[ring]]; NQ = np.r_[vn[L], vn[ring]]
best = None
for cx in np.arange(460, 545, 5):
    for cy in np.arange(-45, 40, 5):
        for cz in np.arange(160, 255, 5):
            C = np.array([cx, cy, cz]); d = Q - C; d /= np.linalg.norm(d, axis=1)[:, None]
            s = (np.percentile((d * NQ).sum(1), 0.5), (d * NQ).sum(1).min())
            if best is None or s > best[0]: best = (s, C)
print('best C', best[1], 'dot p0.5 %.3f min %.3f' % best[0], '| ring', len(ring))
badq = Q[((Q - best[1]) / np.linalg.norm(Q - best[1], axis=1)[:, None] * NQ).sum(1) < 0]; print('verts facing C:', len(badq), 'bbox', badq.min(0).round(1) if len(badq) else '', badq.max(0).round(1) if len(badq) else '')
C = best[1]; d = Q - C; d /= np.linalg.norm(d, axis=1)[:, None]; m = d.mean(0); m /= np.linalg.norm(m)
print('max angle dir to mean %.1f deg' % np.degrees(np.arccos((d @ m).min())))
np.save(SD + 'starC.npy', C); np.save(SD + 'ringvn.npy', vn)
