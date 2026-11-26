# READ-ONLY: top-surface z map near front-top corner (z of highest up-facing head face per 1mm cell); S = socket face, . = plane
from common import *
S, V, PL = load(); sock = S['sock']
from lib2 import pnormal
fc = np.array([V[f].mean(0) for f in PL])
k = np.nonzero((fc[:, 0] > 404) & (fc[:, 0] < 438) & (fc[:, 1] > -50) & (fc[:, 1] < -18) & (fc[:, 2] > 245))[0]
nz = np.array([pnormal(V, PL[i])[2] for i in k])
g = {}
for i, n in zip(k, nz):
    if n < 0.2 and not sock[i]: continue
    c = (int(np.floor(fc[i, 0])), int(np.floor(fc[i, 1])))
    if c not in g or fc[i, 2] > g[c][0]: g[c] = (fc[i, 2], sock[i])
print('y/x  ' + ''.join('%5d' % x for x in range(404, 438, 2)))
for y in range(-20, -50, -1):
    row = []
    for x in range(404, 438, 2):
        z = g.get((x, y))
        if z is None: row.append('    -')
        elif z[1]: row.append('    S')
        elif abs(z[0] - ZP) < 0.005: row.append('    .')
        else: row.append('%5.1f' % (z[0] - ZP))
    print('%4d ' % y + ''.join(row))
