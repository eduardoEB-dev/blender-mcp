import numpy as np, sys
from scipy.spatial import cKDTree
d = np.load('Clean_Head.npz'); V = d['V']; F = d['F']; pin = np.load(sys.argv[2] if len(sys.argv) > 2 else 'pin_final.npy')
r = np.load(sys.argv[1]); V2 = r['V']; F2 = r['F']
dd, j = cKDTree(V2).query(V); print('pinned verts moved', (pin & (dd > 1e-4)).sum())
PF = F[pin[F].all(1)]; S = set(map(tuple, np.sort(F2, 1)))
miss = np.array([tuple(np.sort(j[f])) not in S for f in PF]); print('pinned faces missing', miss.sum(), 'of', len(PF))
E = np.sort(np.concatenate([F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 0]]]), 1)
u, c = np.unique(E, axis=0, return_counts=True); b = u[c != 2]; print('bad edges', len(b), V2[b].mean(1)[:5].round(1).tolist())
