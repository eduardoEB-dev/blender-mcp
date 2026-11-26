# Right-ear removal zone (offline): socket lining component + approved visible patch + ear-covered/inside faces near the ear (<= COV mm),
# never faces with a vert above ZP (hat-seat / flat-top skin kept), never hat-hidden faces. Forced to one disk (islands filled/carved).
from common import *
import pickle
COV = float(dict(a.split('=') for a in sys.argv[1:]).get('COV', 13.0)) if __name__ == '__main__' else 13.0
S, V, PL = load(); sock = S['sock']; patch = S['patch']; cls = S['cls']; ed = S['edist']
sidx = np.nonzero(sock)[0]; cs = comps(PL, list(sidx)); SM = set(cs[0]); print('socket comps', [len(c) for c in cs[:6]])
lowv = V[:, 2] <= ZP + 0.005
def ok(i): return lowv[PL[i]].all() and cls[i] != 4
ext = set(i for i in np.nonzero(patch)[0] if ok(i)) | set(i for i in np.nonzero(((cls == 2) | (cls == 3)) & (ed <= COV))[0] if ok(i))
Z = set(i for i in SM if lowv[PL[i]].all()) | ext
Z = set(max(comps(PL, list(Z)), key=len))
near = np.linalg.norm(V - S['VE'].mean(0), axis=1) < 80
cand = [i for i, f in enumerate(PL) if near[f].all()]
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
for it in range(300):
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
            if len(hole) > 600: okb = False; break
            for x in PL[i]:
                for j in vf[int(x)]:
                    if j not in Z and j not in hole: hole.add(j); q.append(j)
        hv = set(int(x) for i in hole for x in PL[i])
        if okb and all(V[x, 2] <= ZP + 0.005 for x in hv): Z |= hole; print('island filled', len(hole))
        else: Z -= set(j for x in lp for j in vf[x] if j not in SM); print('island carved', len(lp))
lps, _ = loops_of(Z); assert lps is not None and len(lps) == 1, 'zone not a disk'
L = np.array(lps[0]); zv = set(int(x) for i in Z for x in PL[i])
Dv = np.full(len(V), 99.0)
from scipy.spatial import cKDTree
kE = cKDTree(S['VE']); Dv[L] = kE.query(V[L])[0]
print('zone faces %d (socket %d, patch %d, covered/inside %d); boundary verts %d; boundary dist-to-ear-verts p5 %.2f p50 %.2f max %.2f' % (
    len(Z), len(SM & Z), len(Z & set(np.nonzero(patch)[0])), len(Z & set(np.nonzero((cls == 2) | (cls == 3))[0])), len(L), *np.percentile(Dv[L], [5, 50, 100])))
print('boundary z range %.2f..%.2f; boundary verts on/above ZP: %d' % (V[L, 2].min(), V[L, 2].max(), (V[L, 2] > ZP - 0.005).sum()))
pm = set(np.nonzero(patch)[0]); print('approved patch faces NOT in zone: %d (above ZP or hat or disconnected)' % len(pm - Z))
pickle.dump(dict(Z=np.array(sorted(Z)), L=L, SM=np.array(sorted(SM))), open(SD + 'zone.pkl', 'wb'))
