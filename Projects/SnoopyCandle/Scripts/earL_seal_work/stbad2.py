from common import *
from lib2 import pnormal
import pickle
S, V, PL = load(); P = pickle.load(open(SD + 'f1_patch.pkl', 'rb')); Z = set(P['Z'].tolist()); sock = S['sock']
Va = np.vstack([V, P['EBV'], P['NP']]); L = P['L']
E = face_adj(PL, range(len(PL)))
for tgt in [(424.0, -28.0, 259.62), (417.85, -22.0, 259.62), (413.69, -33.21, 256.88), (399.85, 0.5, 259.62)]:
    t = np.array(tgt); j = np.argmin(np.linalg.norm(Va[L] - t, axis=1)); a = L[j]; b = L[(j + 1) % len(L)]
    a0, b0 = (a, b)
    print('== near', tgt, 'bnd verts', a, b, Va[a].round(3), Va[b].round(3))
    for key in [(min(a, b), max(a, b))]:
        for i in E.get(key, []):
            print('   face', i, 'zone' if i in Z else 'KEPT', 'sock' if sock[i] else '', 'n', pnormal(V, PL[i]).round(3), 'z', V[PL[i], 2].round(3))
    # kept faces around vertex a
    fa = [i for (x, y), fs in E.items() if a in (x, y) for i in fs]
    for i in sorted(set(fa)):
        if i not in Z: print('   kept@a', i, pnormal(V, PL[i]).round(3), V[PL[i]].round(2).tolist())
