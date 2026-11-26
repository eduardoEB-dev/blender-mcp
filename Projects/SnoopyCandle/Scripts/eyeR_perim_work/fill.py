# Fill EyeR opening + damaged rim band with a smooth closed surface fitted to the intact skin.
# usage: python fill.py <in_state> <out_state> [RO=3.0] [RLMIN=0.5] [SMOOTH=1.0]
import sys, pickle
from sbuild import *
kw = dict(a.split('=') for a in sys.argv[3:]); RO = float(kw.get('RO', 3.0)); RLMIN = float(kw.get('RLMIN', 0.5)); SMOOTH = float(kw.get('SMOOTH', 1.0))
fin, fout = sys.argv[1], sys.argv[2]
D = load_parts(); V, PL = load_state(SD + fin); c0, ax, b1, b2, R = frame()
th, rho, h, _ = polar(V, c0, ax, b1, b2, R)
Vm = V.copy(); Vm[:, 0] = 2 * XM - Vm[:, 0]; _, rhoL, _, _ = polar(Vm, c0, ax, b1, b2, R)
near = np.linalg.norm(V - c0, axis=1) < 32
kdL = eye_samples(D, (1, 2)); kdN = eye_samples(D, (5,))
edL = np.full(len(V), 99.); edN = np.full(len(V), 99.)
edL[near] = kdL.query(V[near])[0]; edN[near] = kdN.query(V[near])[0]
okv = near & (rho < RO) & (h > -16) & (h < 12) & (rhoL > RLMIN) & (edL > 0.15) & (edN > 1.0)
cand = [i for i, f in enumerate(PL) if near[f].all()]
zc = set(i for i in cand if okv[PL[i]].all())
vf = defaultdict(list)
for i in cand:
    for x in PL[i]: vf[int(x)].append(i)
E = edges_of(PL, zc); nbr = defaultdict(list)
for fs in E.values():
    if len(fs) == 2: nbr[fs[0]].append(fs[1]); nbr[fs[1]].append(fs[0])
seed = min(zc, key=lambda i: rho[PL[i]].mean())   # deep in the pocket
Z = {seed}; st = [seed]
while st:
    i = st.pop()
    for j in nbr[i]:
        if j not in Z: Z.add(j); st.append(j)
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
for it in range(60):
    lps, pin = loops_of(Z)
    if lps is not None and len(lps) == 1: break
    if lps is None:
        # pinch vertex: drop zone faces around it
        Z -= set(j for v in pin for j in vf[v]);
        comps = []  # keep component containing seed-ish
        EZ = edges_of(PL, Z); nb2 = defaultdict(list)
        for fs in EZ.values():
            if len(fs) == 2: nb2[fs[0]].append(fs[1]); nb2[fs[1]].append(fs[0])
        s0 = min(Z, key=lambda i: rho[PL[i]].mean()); keep = {s0}; q = [s0]
        while q:
            x = q.pop()
            for y in nb2[x]:
                if y not in keep: keep.add(y); q.append(y)
        Z = keep; continue
    main = max(lps, key=len)
    for lp in lps:
        if lp is main: continue
        hole = set(j for x in lp for j in vf[x] if j not in Z); q = list(hole); okb = True
        while q:
            i = q.pop()
            if not near[PL[i]].all() or rho[PL[i]].max() > RO + 2: okb = False; break
            for x in PL[i]:
                for j in vf[int(x)]:
                    if j not in Z and j not in hole: hole.add(j); q.append(j)
        if okb: Z |= hole; print('island hole filled', len(hole))
        else:  # open it to the outside: drop the zone faces around it
            Z -= set(j for x in lp for j in vf[x]); print('island carved', len(lp))
lps, _ = loops_of(Z); assert lps is not None and len(lps) == 1, 'zone not a disk'
L = np.array(lps[0]); Z = np.array(sorted(Z)); Zs = set(Z.tolist())
zv = set(int(x) for i in Z for x in PL[i])
print('zone faces %d, removed-vertex region: rho max %.2f, boundary verts %d, boundary rho p5 %.2f p50 %.2f' % (len(Z), rho[list(zv)].max(), len(L), *np.percentile(rho[L], [5, 50])))
Yall = V - c0; P2all = np.c_[Yall @ b1, Yall @ b2]
P2 = P2all[L]
from zone import seg_intersections
cr = seg_intersections(P2, list(range(len(L)))); print('loop crossings', cr); assert cr == 0
# graded interior points
from matplotlib.path import Path
path = Path(np.r_[P2, P2[:1]])
A_ = P2; B_ = np.roll(P2, -1, 0)
def segdist(Q):
    d = np.full(len(Q), 1e9); ab = B_ - A_; l2 = np.maximum((ab ** 2).sum(1), 1e-12)
    for s0 in range(0, len(Q), 400):
        q = Q[s0:s0 + 400]; t = np.clip(((q[:, None, :] - A_[None]) * ab[None]).sum(2) / l2[None], 0, 1)
        d[s0:s0 + 400] = np.linalg.norm(q[:, None, :] - (A_[None] + t[..., None] * ab[None]), axis=2).min(1)
    return d
blen = np.linalg.norm(B_ - A_, axis=1); s_b = max(0.25, np.median(blen))
spf = lambda d: np.minimum(s_b + 0.22 * d, 0.8)
g0 = 0.12; xs = np.arange(P2[:, 0].min(), P2[:, 0].max(), g0); ys = np.arange(P2[:, 1].min(), P2[:, 1].max(), g0 * 0.866)
G = np.array([(x + (k % 2) * g0 / 2, y) for k, y in enumerate(ys) for x in xs]); G = G[path.contains_points(G)]
dG = segdist(G); G = G[dG > 0.5 * spf(dG)]; dG = dG[dG > 0.5 * spf(dG)]
order = np.argsort(dG); acc = []; cell = defaultdict(list); CS = 0.8
for k in order:
    p = G[k]; s = spf(dG[k]) * 0.95; cx, cy = int(p[0] // CS), int(p[1] // CS); ok = True
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for q in cell[(cx + i, cy + j)]:
                if (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 < s * s: ok = False; break
            if not ok: break
        if not ok: break
    if ok: acc.append(p); cell[(cx, cy)].append(p)
IP = np.array(acc); print('interior pts', len(IP), 'boundary spacing %.3f' % s_b)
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
assert not miss; assert len(set(S.ravel())) == len(X)
L = np.array(Bid); nb_ = len(L); Vb = np.array([pos3(i) for i in L]); hb = (Vb - c0) @ ax
# fit ring: intact skin outside the zone
cnt_n = np.zeros((len(V), 3))
for i in cand:
    n = pnormal(V, PL[i])
    for x in PL[i]: cnt_n[x] += n
vn = cnt_n / np.maximum(np.linalg.norm(cnt_n, axis=1), 1e-12)[:, None]
ring = near & (rho > RO) & (rho < RO + 5) & (rhoL > 1.2) & (edN > 1.0) & (np.abs(h) < 12) & (vn @ ax > 0.3)
ring[list(zv)] = False; ring[L[L < len(V)]] = False; ri = np.nonzero(ring)[0]
Xfit = np.r_[np.array(BP), P2all[ri]]; Hfit = np.r_[hb, h[ri]]
rbf = RBFInterpolator(Xfit, Hfit, kernel='thin_plate_spline', smoothing=SMOOTH)
res_b = hb - rbf(np.array(BP)); hi = rbf(IP)
Ad = defaultdict(set)
for t3 in S:
    for k in range(3): a, b = t3[k], t3[(k + 1) % 3]; Ad[a].add(b); Ad[b].add(a)
ni = len(IP); M = lil_matrix((ni, ni)); rhs = np.zeros(ni)
for k in range(ni):
    nbk = list(Ad[nb_ + k]); M[k, k] = len(nbk)
    for j in nbk:
        if j >= nb_: M[k, j - nb_] -= 1
        else: rhs[k] += res_b[j]
corr = spsolve(M.tocsr(), rhs); hi = hi + corr
print('ring samples %d; boundary residual p95 %.3f max %.3f; harmonic corr max %.3f' % (len(ri), np.percentile(np.abs(res_b), 95), np.abs(res_b).max(), np.abs(corr).max()))
NP = c0 + np.outer(IP[:, 0], b1) + np.outer(IP[:, 1], b2) + np.outer(hi, ax)
gi = np.r_[L, len(V) + len(EBV) + np.arange(ni)]; Tn = gi[S]
a, b = L[0], L[1]; ok = None
for t3 in Tn:
    for k in range(3):
        if t3[k] == a and t3[(k + 1) % 3] == b: ok = True
        if t3[k] == b and t3[(k + 1) % 3] == a: ok = False
if not ok: Tn = Tn[:, ::-1]
P = dict(Z=Z, NP=NP, EBV=np.array(EBV).reshape(-1, 3), T=Tn, L=L, innerB=np.zeros(nb_, bool), splits=dict(splits), nV=len(V), ax=ax)
P = flips(V, P)
pickle.dump(P, open(SD + fout.replace('.npz', '_patch.pkl'), 'wb'))
V2, PL2, remap = compose(V, PL, P)
S_ = np.load(SD + fin); oid = S_['oid']; oid2 = np.full(len(V2), -1); km = remap[:len(V)] >= 0; oid2[remap[:len(V)][km]] = oid[km]
save_state(SD + fout, V2, PL2, oid=oid2)
print('STATE', fout, len(V2), len(PL2), 'removed faces', len(Z), 'new tris', len(Tn))
