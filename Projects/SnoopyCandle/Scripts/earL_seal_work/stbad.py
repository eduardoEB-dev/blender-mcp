from common import *
D = np.load(SD + 'f1_check.npz'); st, stz, stv = D['st'], D['stz'], D['stv']
k = np.nonzero(st > 30)[0]
print('bad stitch edges', len(k))
for i in k: print('%6.1f' % st[i], stv[i].round(2))
