import numpy as np, sys
r = dict(np.load(sys.argv[1])); F = r['F']
u, inv, c = np.unique(np.sort(F, 1), axis=0, return_inverse=True, return_counts=True)
keep = c[inv.ravel()] == 1; F = F[keep]
used = np.zeros(len(r['V']), bool); used[F.ravel()] = True; remap = np.cumsum(used) - 1
r['V'] = r['V'][used]; r['F'] = remap[F]
if 'pin' in r: r['pin'] = r['pin'][used]
E = np.sort(np.concatenate([r['F'][:, [0, 1]], r['F'][:, [1, 2]], r['F'][:, [2, 0]]]), 1); uu, cc = np.unique(E, axis=0, return_counts=True)
print('removed', (~keep).sum(), 'faces, loose verts', (~used).sum(), 'bad edges', (cc != 2).sum())
np.savez(sys.argv[2], **r)
