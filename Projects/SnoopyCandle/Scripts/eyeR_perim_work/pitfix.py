# Local rebuild of the bridge pit (EyeL-side crest edge, x~461.5) in a crest-aligned frame.
# usage: python pitfix.py <in_state> <out_state> [X0 X1 S0 S1]
import sys, pickle
from sbuild import *
fin, fout = sys.argv[1], sys.argv[2]
X0, X1, S0_, S1_ = [float(a) for a in sys.argv[3:7]] if len(sys.argv) > 6 else (-1.6, 1.6, -4.2, 3.8)
SP = 0.35
D = load_parts(); V, PL = load_state(SD + fin)
F0 = np.load(SD + 'pitframe.npz'); cen, n0, x_, s_ = F0['cen'], F0['n0'], F0['x_'], F0['s_']
def design(P): x, s = P.T; return np.c_[np.ones(len(x)), x, s, x * x, x * s, s * s]
Y = V - cen; X2 = np.c_[Y @ x_, Y @ s_]; H = Y @ n0
near = np.linalg.norm(Y, axis=1) < 8
cand = [i for i, f in enumerate(PL) if near[f].all()]
N = {i: pnormal(V, PL[i]) for i in cand}
AR = {i: np.linalg.norm(np.cross(V[PL[i][1]] - V[PL[i][0]], V[PL[i][2]] - V[PL[i][0]])) / 2 if len(PL[i]) == 3 else 1 for i in cand}
# crest fit from face samples (crest top, outside the damaged band)
bw = np.array([[a, b, 1 - a - b] for a in np.linspace(0.05, 0.9, 6) for b in np.linspace(0.05, 0.9, 6) if a + b < 0.95])
Spts = np.vstack([bw @ V[PL[i]] for i in cand if len(PL[i]) == 3 and N[i] @ n0 > 0.9]) - cen
SX = np.c_[Spts @ x_, Spts @ s_]; SH = Spts @ n0
sm = (SX[:, 0] > 0.4) & (SX[:, 0] < 2.7) & (np.abs(SX[:, 1]) < 5.5) & (SH > -1.5)
for it in range(4):
    cf, *_ = np.linalg.lstsq(design(SX[sm]), SH[sm], rcond=None); rs = SH - design(SX) @ cf
    sd = np.std(rs[sm]); sm &= np.abs(rs) < 2.5 * sd + 0.02
fit = lambda P: design(P) @ cf
print('crest fit sd %.3f n %d' % (np.std(rs[sm]), sm.sum()))
res = H - fit(X2)
inreg = (X2[:, 0] > X0) & (X2[:, 0] < X1) & (X2[:, 1] > S0_) & (X2[:, 1] < S1_)
okv = inreg & (res > float(__import__('os').environ.get('PF_RES', '-0.15')))
kdL = eye_samples(D, (1, 2)); kdR = eye_samples(D, (3, 4))
edL = np.full(len(V), 99.); edR = np.full(len(V), 99.)
edL[near] = kdL.query(V[near])[0]; edR[near] = kdR.query(V[near])[0]
zc = [i for i in cand if okv[PL[i]].all() and (N[i] @ n0 > 0.3 or AR[i] < 0.01) and edL[PL[i]].max() > 0.05 and edR[PL[i]].max() > 0.05]
E = edges_of(PL, zc); nbr = defaultdict(list)
for fs in E.values():
    if len(fs) == 2: nbr[fs[0]].append(fs[1]); nbr[fs[1]].append(fs[0])
seed = min(zc, key=lambda i: np.linalg.norm(X2[PL[i]].mean(0) - np.array([0.3, -0.5])))
Z = {seed}; st = [seed]
while st:
    i = st.pop()
    for j in nbr[i]:
        if j not in Z: Z.add(j); st.append(j)
# fill enclosed holes (pits) with any faces fully surrounded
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
        if a in nxt: return None
        nxt[a] = b
    loops = []; used = set()
    for a, _ in be:
        if a in used: continue
        Lp = [a]; used.add(a); c = nxt[a]
        while c != a: Lp.append(c); used.add(c); c = nxt[c]
        loops.append(Lp)
    return loops
for it in range(40):
    lps = loops_of(Z)
    if lps is not None and len(lps) == 1: break
    if lps is None:  # pinch: drop faces at pinch verts
        cnt = defaultdict(int)
        for i in Z:
            f = PL[i]
            for k in range(len(f)): a, b = int(f[k]), int(f[(k + 1) % len(f)]); cnt[(min(a, b), max(a, b))] += 1
        deg = defaultdict(int)
        for (a, b), c in cnt.items():
            if c == 1: deg[a] += 1; deg[b] += 1
        pin = [v for v, d in deg.items() if d > 2]
        # prefer absorbing the faces around the pinch vertex (fills slits) when they are in region
        add = [j for v in pin for j in vf[v] if j not in Z and okv[PL[j]].all()]
        if add: Z |= set(add)
        else: Z -= set(j for v in pin for j in vf[v])
        continue
    main = max(lps, key=len)
    for lp in lps:
        if lp is main: continue
        ls_ = set(lp); hole = set(j for x in lp for j in vf[x] if j not in Z)
        st = list(hole); okb = True
        while st:
            i = st.pop()
            if not inreg[PL[i]].all(): okb = False; break
            for x in PL[i]:
                for j in vf[int(x)]:
                    if j not in Z and j not in hole: hole.add(j); st.append(j)
        print('hole %d verts -> %s (%d faces)' % (len(lp), 'filled' if okb else 'unbounded', len(hole)))
        if okb: Z |= hole
        else: raise SystemExit('unbounded hole')
lps = loops_of(Z); assert lps is not None and len(lps) == 1
L = np.array(lps[0]); Z = np.array(sorted(Z))
print('zone faces %d, boundary verts %d, removed verts H range %.2f..%.2f' % (len(Z), len(L), res[list(set(int(x) for i in Z for x in PL[i]))].min(), res[list(set(int(x) for i in Z for x in PL[i]))].max()))
P2 = X2[L]
from zone import seg_intersections
cr = seg_intersections(P2, list(range(len(L)))); print('loop crossings', cr)
if cr:
    def _d(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    Bq = np.roll(P2, -1, 0)
    for i in range(len(P2)):
        for j in range(i + 2, len(P2)):
            if i == 0 and j == len(P2) - 1: continue
            if _d(P2[i], Bq[i], P2[j]) * _d(P2[i], Bq[i], Bq[j]) < 0 and _d(P2[j], Bq[j], P2[i]) * _d(P2[j], Bq[j], Bq[i]) < 0:
                print('cross', i, j, np.round(P2[i], 3), np.round(Bq[i], 3), np.round(P2[j], 3), np.round(Bq[j], 3), 'res', np.round(res[[L[i], L[(i+1)%len(L)], L[j], L[(j+1)%len(L)]]], 3))
    raise SystemExit
# boundary classification: wall-top (adjacent kept face steep) vs crest
Zs = set(Z.tolist()); allE = edges_of(PL, cand)
wallb = np.zeros(len(L), bool)
for k in range(len(L)):
    a, b = L[k], L[(k + 1) % len(L)]
    wallb[k] = any(N[f] @ n0 < 0.3 for f in allE[(min(a, b), max(a, b))] if f not in Zs)
# interior points: hex grid
from matplotlib.path import Path
path = Path(np.r_[P2, P2[:1]])
g = []
for r_, sv in enumerate(np.arange(P2[:, 1].min(), P2[:, 1].max(), SP * 0.866)):
    xs = np.arange(P2[:, 0].min(), P2[:, 0].max(), SP) + (r_ % 2) * SP / 2; g.append(np.c_[xs, np.full(len(xs), sv)])
IP = np.vstack(g); IP = IP[path.contains_points(IP)]
A_ = P2; B_ = np.roll(P2, -1, 0)
def segdist(Q):
    ab = B_ - A_; l2 = np.maximum((ab ** 2).sum(1), 1e-12)
    t = np.clip(((Q[:, None, :] - A_[None]) * ab[None]).sum(2) / l2[None], 0, 1)
    return np.linalg.norm(Q[:, None, :] - (A_[None] + t[..., None] * ab[None]), axis=2).min(1)
IP = IP[segdist(IP) > 0.6 * SP]
Bid = list(L.tolist()); BP = [p for p in P2]; EBV = []; splits = defaultdict(list)
def pos3(i): return V[i] if i < len(V) else EBV[i - len(V)]
for it in range(14):
    P2b = np.array(BP); nb_ = len(P2b); pathb = Path(np.r_[P2b, P2b[:1]])
    X = np.vstack([P2b, IP]); S = Delaunay(X).simplices; S = S[pathb.contains_points(X[S].mean(1))]
    es = set((min(t3[k], t3[(k + 1) % 3]), max(t3[k], t3[(k + 1) % 3])) for t3 in S for k in range(3))
    miss = [k for k in range(nb_) if (min(k, (k + 1) % nb_), max(k, (k + 1) % nb_)) not in es]
    if not miss: break
    rm = np.zeros(len(IP), bool)
    for k in miss:
        p, q = BP[k], BP[(k + 1) % nb_]; rm |= np.linalg.norm(IP - (p + q) / 2, axis=1) < np.linalg.norm(p - q) / 2 * 1.3 + 0.02
    if rm.any(): IP = IP[~rm]; continue
    for k in sorted(miss, reverse=True):
        ia, ib = Bid[k], Bid[(k + 1) % nb_]; nid = len(V) + len(EBV); EBV.append((pos3(ia) + pos3(ib)) / 2)
        splits[(ia, ib)].append(nid); Bid.insert(k + 1, nid); BP.insert(k + 1, (BP[k] + BP[(k + 1) % nb_]) / 2)
assert not miss
assert len(set(S.ravel())) == len(X)
L = np.array(Bid); nb_ = len(L); Vb = np.array([pos3(i) for i in L])
hb = (Vb - cen) @ n0; res_b = hb - fit(np.array(BP))
Ad = defaultdict(set)
for t3 in S:
    for k in range(3): a, b = t3[k], t3[(k + 1) % 3]; Ad[a].add(b); Ad[b].add(a)
ni = len(IP); M = lil_matrix((ni, ni)); rhs = np.zeros(ni)
for k in range(ni):
    nbk = list(Ad[nb_ + k]); M[k, k] = len(nbk)
    for j in nbk:
        if j >= nb_: M[k, j - nb_] -= 1
        else: rhs[k] += res_b[j]
corr = spsolve(M.tocsr(), rhs); hi = fit(IP) + corr
print('boundary residual vs crest fit: p50 %.3f max %.3f (wall-top edges %d)' % (np.median(np.abs(res_b)), np.abs(res_b).max(), wallb.sum()))
NP = cen + np.outer(IP[:, 0], x_) + np.outer(IP[:, 1], s_) + np.outer(hi, n0)
gi = np.r_[L, len(V) + len(EBV) + np.arange(ni)]; Tn = gi[S]
a, b = L[0], L[1]; ok = None
for t3 in Tn:
    for k in range(3):
        if t3[k] == a and t3[(k + 1) % 3] == b: ok = True
        if t3[k] == b and t3[(k + 1) % 3] == a: ok = False
if not ok: Tn = Tn[:, ::-1]
P = dict(Z=Z, NP=NP, EBV=np.array(EBV).reshape(-1, 3), T=Tn, L=L, innerB=np.zeros(nb_, bool), splits=dict(splits), nV=len(V), ax=n0)
print('new verts %d (+%d split), tris %d, removed faces %d' % (ni, len(EBV), len(Tn), len(Z)))
P = flips(V, P); P = fixpen(V, PL, P, D)
pickle.dump(P, open(SD + fout.replace('.npz', '_patch.pkl'), 'wb'))
V2, PL2, remap = compose(V, PL, P)
S_ = np.load(SD + fin); oid = S_['oid']; oid2 = np.full(len(V2), -1); km = remap[:len(V)] >= 0; oid2[remap[:len(V)][km]] = oid[km]
save_state(SD + fout, V2, PL2, oid=oid2)
dev = np.abs((NP - cen) @ n0 - fit(np.c_[(NP - cen) @ x_, (NP - cen) @ s_]))
print('STATE', fout, len(V2), len(PL2), '| new verts vs crest fit: p95 %.3f max %.3f' % (np.percentile(dev, 95), dev.max()))
