from common import *
from lib2 import pnormal
from zone import seg_intersections
import pickle
S, V, PL = load(); Zd = pickle.load(open(SD + 'zone.pkl', 'rb')); L = Zd['L']; Z = set(Zd['Z'].tolist()); sel = S['sel']
zv = set(int(x) for i in Z for x in PL[i]); print('unzoned sel verts', V[[x for x in np.nonzero(sel)[0] if x not in zv]].round(2))
c0 = Zd['c0']; near = np.linalg.norm(V - c0, axis=1) < 60
cand = [i for i, f in enumerate(PL) if near[f].all()]
vn = np.zeros((len(V), 3))
for i in cand:
    n = pnormal(V, PL[i])
    for x in PL[i]: vn[x] += n
vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None]
# ring: exterior verts within 6mm of boundary, outside zone
from scipy.spatial import cKDTree
kb = cKDTree(V[L]); ring = np.array([x for x in np.nonzero(near)[0] if x not in zv and kb.query(V[x])[0] < 6])
NN = np.r_[vn[L], vn[ring]]
best = None
for az in np.arange(0, 360, 5):
    for el in np.arange(-80, 81, 5):
        a = np.array([np.cos(np.radians(el)) * np.cos(np.radians(az)), np.cos(np.radians(el)) * np.sin(np.radians(az)), np.sin(np.radians(el))])
        s = np.percentile(NN @ a, 1)
        if best is None or s > best[0]: best = (s, a)
a = best[1]; print('axis', a.round(3), 'p1 n.a %.3f min %.3f; -N0 p1 %.3f' % (best[0], (NN @ a).min(), np.percentile(NN @ -N0, 1)))
b1 = np.cross(a, [0, 0, 1]); b1 /= np.linalg.norm(b1); b2 = np.cross(a, b1)
P2 = np.c_[(V[L] - c0) @ b1, (V[L] - c0) @ b2]
print('loop crossings', seg_intersections(P2, list(range(len(L)))))
# zone interior faces facing away from a (those are inside the socket - fine, removed)
np.save(SD + 'axis.npy', np.vstack([a, b1, b2]))
