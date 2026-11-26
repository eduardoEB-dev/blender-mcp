# Build removal zone: main socket + exterior faces within contour offset r(theta) of mouth; never faces with a vert above ZP (lip/brim skin kept).
from common import *
from lib2 import pnormal
from scipy.spatial import cKDTree
import pickle
S, V, PL = load(); sock = S['sock']; sel = S['sel']
sidx = np.nonzero(sock)[0]; cs = comps(PL, list(sidx)); SM = set(cs[0]); print('socket comps', [len(c) for c in cs[:6]])
E = face_adj(PL, range(len(PL)))
mv = set()
for (a, b), fs in E.items():
    if len(fs) == 2 and ((fs[0] in SM) != (fs[1] in SM)): mv |= {a, b}
mv = np.array(sorted(mv)); c0 = V[mv].mean(0); kd = cKDTree(V[mv])
def theta(P): d = P - c0; return np.degrees(np.arctan2(d @ VV, d @ U))
TK = np.array([-180, -165, -150, -135, -120, -105, -90, -75, -60, -45, -30, -15, 0, 15, 30, 60, 90, 120, 135, 150, 165, 180])
RK = np.array([8.0, 8.0, 3.7, 5.7, 5.0, 6.6, 8.6, 7.4, 8.0, 6.6, 5.1, 5.3, 4.5, 5.4, 4.0, 4.0, 4.0, 7.7, 8.3, 8.5, 8.0, 8.0])
rof = lambda t: np.interp(t, TK, RK)
near = np.linalg.norm(V - c0, axis=1) < 60
D = np.full(len(V), 99.); D[near] = kd.query(V[near])[0]
th = theta(V); R = rof(th)
okv = near & (D <= R) & (V[:, 2] <= ZP + 0.005)
cand = [i for i, f in enumerate(PL) if near[f].all()]
ext = set(i for i in cand if i not in SM and okv[PL[i]].all())
Z = SM | ext
# keep component connected to socket
Z = set(max(comps(PL, list(Z)), key=len))
vf = defaultdict(list)
for i in cand:
    for x in PL[i]: vf[int(x)].append(i)
def loops_of(Z):
    cnt = defaultdict(int); dire = {}
    for i in Z:
        f = PL[i]
        for k in range(len(f)):
            a, b = int(f[k]), int(f[(k + 1) % len(f)]); key = (min(a, b), max(a, b)); cnt[key] += 1; dire[key] = (a, b)
    be = [dire[k] for k, c in cnt.items() if c == 1]; nxt = {}
    for a, b in be:
        if a in nxt: return None, [a]
        nxt[a] = b
    loops = []; used = set()
    for a, _ in be:
        if a in used: continue
        Lp = [a]; used.add(a); c = nxt[a]
        while c != a: Lp.append(c); used.add(c); c = nxt[c]
        loops.append(Lp)
    return loops, None
for it in range(200):
    lps, pin = loops_of(Z)
    if lps is not None and len(lps) == 1: break
    if lps is None:
        Z -= set(j for j in vf[pin[0]] if j not in SM) or set(vf[pin[0]]); Z = set(max(comps(PL, list(Z)), key=len)); continue
    main = max(lps, key=len)
    for lp in lps:
        if lp is main: continue
        hole = set(j for x in lp for j in vf[x] if j not in Z); q = list(hole); okb = True
        while q and okb:
            i = q.pop()
            if len(hole) > 400: okb = False; break
            for x in PL[i]:
                for j in vf[int(x)]:
                    if j not in Z and j not in hole: hole.add(j); q.append(j)
        hv = set(int(x) for i in hole for x in PL[i])
        if okb and all(V[x, 2] <= ZP + 0.005 for x in hv): Z |= hole; print('island filled', len(hole))
        else: Z -= set(j for x in lp for j in vf[x] if j not in SM); print('island carved', len(lp))
lps, _ = loops_of(Z); assert lps is not None and len(lps) == 1, 'zone not a disk'
L = np.array(lps[0]); zv = set(int(x) for i in Z for x in PL[i])
print('zone faces %d (socket %d, ext %d); boundary verts %d; boundary D p5 %.2f p50 %.2f max %.2f' % (len(Z), len(SM & Z), len(Z - SM), len(L), *np.percentile(D[L], [5, 50, 100])))
print('selection verts removed or on boundary: %d / %d' % (sum(1 for x in np.nonzero(sel)[0] if x in zv), sel.sum()))
print('boundary z range %.2f..%.2f; boundary verts above ZP: %d' % (V[L, 2].min(), V[L, 2].max(), (V[L, 2] > ZP + 0.005).sum()))
# boundary landmarks every ~30 deg
tb = theta(V[L])
for t0 in range(-180, 180, 30):
    k = np.nonzero((tb >= t0) & (tb < t0 + 30))[0]
    if len(k): j = k[len(k) // 2]; print('  th %4d n%3d  %s  D %.1f' % (t0, len(k), V[L[j]].round(2), D[L[j]]))
pickle.dump(dict(Z=np.array(sorted(Z)), L=L, c0=c0, mv=mv), open(SD + 'zone.pkl', 'wb'))
