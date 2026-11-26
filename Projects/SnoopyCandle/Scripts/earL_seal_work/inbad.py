from common import *
import pickle
S, V, PL = load(); P = pickle.load(open(SD + 'f1_patch.pkl', 'rb'))
Va = np.vstack([V, P['EBV'], P['NP']]); T = P['T']; nB = len(V) + len(P['EBV'])
n = np.cross(Va[T[:, 1]] - Va[T[:, 0]], Va[T[:, 2]] - Va[T[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]
E = defaultdict(list)
for i, t in enumerate(T):
    for k in range(3): a, b = t[k], t[(k + 1) % 3]; E[(min(a, b), max(a, b))].append(i)
rows = []
for (a, b), fs in E.items():
    if len(fs) != 2: continue
    d = np.degrees(np.arccos(np.clip(n[fs[0]] @ n[fs[1]], -1, 1)))
    onp = (abs(Va[a, 2] - ZP) < 1e-4) + (abs(Va[b, 2] - ZP) < 1e-4)
    rows.append((d, onp, *((Va[a] + Va[b]) / 2)))
R = np.array(rows)
for lab, k in [('no plane vert', R[:, 1] == 0), ('1 plane vert', R[:, 1] == 1)]:
    print('%-14s n %5d p50 %.2f p95 %.2f p99 %.2f max %.1f' % (lab, k.sum(), np.median(R[k, 0]), *np.percentile(R[k, 0], [95, 99]), R[k, 0].max()))
k = (R[:, 1] == 0) & (R[:, 0] > 10)
print('no-plane edges >10 deg:', k.sum())
for r in R[k][np.argsort(-R[k, 0])][:15]: print('  %.1f' % r[0], r[2:].round(2))
