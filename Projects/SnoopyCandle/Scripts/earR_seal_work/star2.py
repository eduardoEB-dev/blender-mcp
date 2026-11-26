from common import *
from scipy.spatial import cKDTree
import pickle
ZLO = 177.0
S, V, PL = load(); Zd = pickle.load(open(SD + 'zone.pkl', 'rb')); L = Zd['L']; Z = set(Zd['Z'].tolist())
sock = S['sock']; zv = set(int(x) for i in Z for x in PL[i]); c0 = V[L].mean(0)
near = np.linalg.norm(V - c0, axis=1) < 70
cand = [i for i, f in enumerate(PL) if near[f].all() and i not in Z and not sock[i]]
vn = np.zeros((len(V), 3)); cnt = np.zeros(len(V))
for i in cand:
    n = pnormal(V, PL[i])
    for x in PL[i]: vn[x] += n; cnt[x] += 1
vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None]
sv = set(int(x) for i in np.nonzero(sock)[0] for x in PL[i])
Lc = np.array([x for x in L if cnt[x] > 0])
kb = cKDTree(V[L]); nn_ = np.nonzero(near)[0]; dd = kb.query(V[nn_])[0]
ring = np.array([x for x, d in zip(nn_, dd) if d < 6 and x not in zv and x not in sv and V[x, 2] < ZP - 0.05 and V[x, 2] > ZLO and cnt[x] > 0])
print('boundary verts %d (with clean normals %d, on socket faces %d); ring %d' % (len(L), len(Lc), sum(1 for x in L if x in sv), len(ring)))
Q = np.r_[V[Lc], V[ring]]; NQ = np.r_[vn[Lc], vn[ring]]
best = None
for cx in np.arange(440, 545, 4):
    for cy in np.arange(-45, 40, 4):
        for cz in np.arange(150, 255, 4):
            C = np.array([cx, cy, cz]); d = Q - C; d /= np.linalg.norm(d, axis=1)[:, None]
            dots = (d * NQ).sum(1); s = (np.percentile(dots, 0.5), dots.min())
            if best is None or s > best[0]: best = (s, C)
C = best[1]; d = Q - C; d /= np.linalg.norm(d, axis=1)[:, None]; dots = (d * NQ).sum(1)
print('best C', C, 'dot p0.5 %.3f min %.3f' % best[0])
bad = Q[dots < 0.05]; print('verts with n.d < 0.05: %d' % len(bad))
if len(bad):
    from collections import Counter
    print('  cells (4 mm):', Counter(tuple((p // 4 * 4 + 2).astype(int)) for p in bad).most_common(10))
m = d.mean(0); m /= np.linalg.norm(m); print('max angle dir to mean %.1f deg' % np.degrees(np.arccos((d @ m).min())))
# boundary loop as seen from C (spherical spread) + where boundary runs
print('boundary z hist', np.histogram(V[L, 2], [170, 185, 200, 215, 230, 245, 255, 260])[0].tolist(), 'x range %.1f..%.1f' % (V[L, 0].min(), V[L, 0].max()))
np.save(SD + 'starC.npy', C); np.save(SD + 'ringvn.npy', vn)
