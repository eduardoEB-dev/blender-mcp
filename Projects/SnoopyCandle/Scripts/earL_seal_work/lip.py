from common import *
S, V, PL = load(); sock = S['sock']
fc = np.array([V[f].mean(0) for f in PL])
k = np.nonzero((fc[:, 0] > 405) & (fc[:, 0] < 440) & (fc[:, 1] > -50) & (fc[:, 1] < -15) & (fc[:, 2] > ZP + 0.01))[0]
for c in comps(PL, list(k))[:6]:
    P = fc[c]; vs = np.unique(np.concatenate([PL[i] for i in c]))
    # does it touch socket faces?
    E = face_adj(PL, range(len(PL))) if False else None
    print('comp faces %d bb %s %s zmax %.2f' % (len(c), P.min(0).round(2), P.max(0).round(2), V[vs, 2].max()))
