# Section rebuild around EyeR on an evolving mesh state (adapted from under_eyeR_work/build.py, flips.py, fixpen.py).
# usage: python sbuild.py <in_state.npz> <out_state.npz> <section>
#   state npz: V (n,3) world, ls/lt/lv polys.  Never touches Blender.
import sys, pickle, bisect
from plib import *
from scipy.spatial import Delaunay, cKDTree
from scipy.interpolate import RBFInterpolator
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from matplotlib.path import Path
sys.path.insert(0, 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from zone import seg_intersections
from wind import winding

XM = 462.94  # mirror plane between eyes
# section configs: TC centre theta, half-range HW (core), THF fade, RO outer rho (core), seed n.ax min
SECT = {
    'bridge': dict(TC=165., HW=45., THF=10., RO=4.5, NAX=0.25, RLMIN=0.6, SMOOTH=0.5),
    'upper':  dict(TC=80., HW=40., THF=10., RO=4.0, NAX=0.4, RLMIN=0.6, SMOOTH=0.5),
    'outer':  dict(TC=0., HW=45., THF=10., RO=3.0, NAX=0.4, RLMIN=0.6, SMOOTH=0.5),
    'lower':  dict(TC=-95., HW=55., THF=10., RO=3.5, NAX=0.4, RLMIN=0.6, SMOOTH=0.5),
}

def load_state(fn):
    S = np.load(fn); V = S['V']; lv = S['lv']; PLs = [lv[s:s + t] for s, t in zip(S['ls'], S['lt'])]; return V, PLs
def save_state(fn, V, PLs, **extra):
    lt = np.array([len(f) for f in PLs]); ls = np.r_[0, np.cumsum(lt)[:-1]]; lv = np.concatenate(PLs).astype(int)
    np.savez_compressed(fn, V=V, ls=ls, lt=lt, lv=lv, **extra)
def wrap(t): return (t + 180.) % 360. - 180.

def eye_samples(D, ks):
    out = []
    for k in ks:
        Vk, Tk = tri_mesh(D, k)
        out += [Vk, Vk[Tk].mean(1), (Vk[Tk[:, 0]] + Vk[Tk[:, 1]]) / 2, (Vk[Tk[:, 1]] + Vk[Tk[:, 2]]) / 2, (Vk[Tk[:, 2]] + Vk[Tk[:, 0]]) / 2]
    return cKDTree(np.vstack(out))

def build(V, PL, cfg, D, log=print):
    TC, HW, THF, RO = cfg['TC'], cfg['HW'], cfg['THF'], cfg['RO']
    c0, ax, b1, b2, R = frame()
    th, rho, h, _ = polar(V, c0, ax, b1, b2, R); tr = wrap(th - TC)
    Vm = V.copy(); Vm[:, 0] = 2 * XM - Vm[:, 0]; _, rhoL, _, _ = polar(Vm, c0, ax, b1, b2, R)
    near = np.linalg.norm(V - c0, axis=1) < 30
    kdR = eye_samples(D, (3, 4)); kdL = eye_samples(D, (1, 2))
    edR = np.full(len(V), 99.); edL = np.full(len(V), 99.)
    edR[near] = kdR.query(V[near])[0]; edL[near] = kdL.query(V[near])[0]
    cand = [i for i, f in enumerate(PL) if near[f].all()]
    N = {i: pnormal(V, PL[i]) for i in cand}
    def rov_f(t):
        a = np.abs(t); s = np.clip((HW + THF - a) / THF, 0, 1); s = s * s * (3 - 2 * s)
        return np.where(a < HW + THF, 0.4 + (RO - 0.4) * s, -9)
    rov = rov_f(tr)
    okv = (rho < rov) & (rho > -0.3) & (np.abs(h) < 12) & (rhoL > cfg['RLMIN']) & (edL > 0.15)
    wall = set(i for i in cand if abs(N[i] @ ax) < 0.5 and rho[PL[i]].max() < 0.6)
    ci = [i for i in cand if okv[PL[i]].all() and i not in wall and edR[PL[i]].max() > 0.15]
    E = edges_of(PL, ci); nbr = defaultdict(list)
    for fs in E.values():
        if len(fs) == 2: nbr[fs[0]].append(fs[1]); nbr[fs[1]].append(fs[0])
    seed = [i for i in ci if N[i] @ ax > cfg['NAX'] and 1.0 < rho[PL[i]].mean() < rov[PL[i]].mean() - 0.3]
    Z = set(seed); st = list(seed)
    while st:
        i = st.pop()
        for j in nbr[i]:
            if j not in Z: Z.add(j); st.append(j)
    vf = defaultdict(list)
    for i in cand:
        for x in PL[i]: vf[int(x)].append(i)
    nabs = 0
    for it in range(10):
        add = set()
        for i in cand:
            if i in Z: continue
            f = PL[i]
            if not any(j in Z for x in f for j in vf[int(x)]): continue
            for x in f:
                others = [j for j in vf[int(x)] if j != i]
                if others and all(j in Z for j in others) and edR[int(x)] > 0.15 and edL[int(x)] > 0.15 and near[int(x)]:
                    add.add(i); break
        if not add: break
        Z |= add; nabs += len(add)
    Z -= set(cfg.get('EXCL', []))
    def components(Z):
        EZ = edges_of(PL, Z); nb2 = defaultdict(list)
        for fs in EZ.values():
            if len(fs) == 2: nb2[fs[0]].append(fs[1]); nb2[fs[1]].append(fs[0])
        comps = []; seen = set()
        for s in Z:
            if s in seen: continue
            c = [s]; seen.add(s); q = [s]
            while q:
                x = q.pop()
                for y in nb2[x]:
                    if y not in seen: seen.add(y); c.append(y); q.append(y)
            comps.append(c)
        return comps
    ndrop = 0
    for it in range(30):
        EZ = edges_of(PL, Z); be = [e for e, fs in EZ.items() if len(fs) == 1]
        deg = defaultdict(int)
        for a, b in be: deg[a] += 1; deg[b] += 1
        pin = set(v for v, dg in deg.items() if dg != 2)
        if not pin: break
        rm = [i for i in Z if any(int(v) in pin for v in PL[i])]; Z -= set(rm); ndrop += len(rm)
        big = max(components(Z), key=len); ndrop += len(Z) - len(big); Z = set(big)
    def loops_of(Z):
        cnt = defaultdict(int); dire = {}
        for i in Z:
            f = PL[i]
            for k in range(len(f)):
                a, b = int(f[k]), int(f[(k + 1) % len(f)]); key = (min(a, b), max(a, b)); cnt[key] += 1; dire[key] = (a, b)
        be = [dire[k] for k, c in cnt.items() if c == 1]; nxt = {a: b for a, b in be}
        assert len(nxt) == len(be)
        loops = []; used = set()
        for a, _ in be:
            if a in used: continue
            Lp = [a]; used.add(a); c = nxt[a]
            while c != a: Lp.append(c); used.add(c); c = nxt[c]
            loops.append(Lp)
        return loops
    loops = loops_of(Z)
    if len(loops) > 1:
        main = max(loops, key=len); add = []
        for lp in loops:
            if lp is main: continue
            ls_ = set(lp); add += [i for i in cand if i not in Z and set(int(x) for x in PL[i]) <= ls_]
        Z |= set(add); loops = loops_of(Z)
    for it2 in range(12):
        if len(loops) == 1: break
        main = max(loops, key=len); hv = set(x for lp in loops if lp is not main for x in lp)
        ring = set(j for x in hv for j in vf[x] if j in Z)
        ring |= set(j for i in ring for x in PL[i] for j in vf[int(x)] if j in Z)
        Z -= ring; ndrop += len(ring)
        for it in range(30):
            EZ = edges_of(PL, Z); be = [e for e, fs in EZ.items() if len(fs) == 1]
            deg = defaultdict(int)
            for a_, b_ in be: deg[a_] += 1; deg[b_] += 1
            pin = set(v_ for v_, dg in deg.items() if dg != 2)
            if not pin: break
            rm = [i for i in Z if any(int(v_) in pin for v_ in PL[i])]; Z -= set(rm); ndrop += len(rm)
            big = max(components(Z), key=len); ndrop += len(Z) - len(big); Z = set(big)
        loops = loops_of(Z)
        log('carved island ring %d faces -> loops %s' % (len(ring), [len(l) for l in loops]))
    log('zone faces %d (absorbed %d, dropped for pinch %d), loops %s' % (len(Z), nabs, ndrop, [len(l) for l in loops]))
    assert len(loops) == 1, 'zone not a disk'
    Z = np.array(sorted(Z)); L = np.array(loops[0]); Zs = set(Z.tolist())
    allE = edges_of(PL, cand)
    inner = np.zeros(len(L), bool)
    for k in range(len(L)):
        a, b = L[k], L[(k + 1) % len(L)]; fs = [f for f in allE[(min(a, b), max(a, b))] if f not in Zs]
        inner[k] = any((f in wall) or rho[PL[f]].max() < 0.6 for f in fs)
    dif = np.diff(np.r_[inner[-1], inner].astype(int)); starts = np.nonzero(dif == 1)[0]; lens = []
    for s in starts:
        l = 0
        while inner[(s + l) % len(L)] and l < len(L): l += 1
        lens.append(l)
    s = starts[int(np.argmax(lens))]; L = np.roll(L, -s); nin = max(lens)
    log('inner runs %s' % sorted(lens, reverse=True)[:6])
    tg = np.linspace(-180, 180, 3601); Rg = Rof(tg + TC, R)
    Ug = np.r_[0, np.cumsum(0.5 * (Rg[1:] + Rg[:-1]) * np.radians(np.diff(tg)))]
    U = lambda t: np.interp(t, tg, Ug); Uinv = lambda u: np.interp(u, Ug, tg)
    u = U(tr[L]); v = rho[L].copy()
    iu = u[:nin + 1]; sgn = np.sign(iu[-1] - iu[0])
    x = sgn * iu; n_ = len(x); tails = []; tidx = []; prev = [-1] * n_
    for k in range(n_):
        j = bisect.bisect_left(tails, x[k])
        if j == len(tails): tails.append(x[k]); tidx.append(k)
        else: tails[j] = x[k]; tidx[j] = k
        prev[k] = tidx[j - 1] if j > 0 else -1
    keep = []; k = tidx[-1]
    while k != -1: keep.append(k); k = prev[k]
    keep = keep[::-1]
    if keep[0] != 0: keep = [0] + [q for q in keep if sgn * (iu[q] - iu[0]) > 0]
    if keep[-1] != n_ - 1: keep = [q for q in keep if sgn * (iu[n_ - 1] - iu[q]) > 0] + [n_ - 1]
    Pin = V[L[:nin + 1]]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pin, axis=0), axis=1))]
    iu2 = np.interp(arc, arc[keep], iu[keep])
    log('inner run: u shifted max %.3f mm (%d of %d)' % (np.abs(iu2 - iu).max(), (np.abs(iu2 - iu) > 1e-6).sum(), nin + 1))
    u[:nin + 1] = iu2
    P2 = np.c_[u, v]
    cr = seg_intersections(P2, list(range(len(L))))
    if cr:
        A_ = P2; B_ = np.roll(P2, -1, 0); bad = set()
        def _d(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        for i in range(len(P2)):
            for j in range(i + 2, len(P2)):
                if i == 0 and j == len(P2) - 1: continue
                if _d(A_[i], B_[i], A_[j]) * _d(A_[i], B_[i], B_[j]) < 0 and _d(A_[j], B_[j], A_[i]) * _d(A_[j], B_[j], B_[i]) < 0:
                    bad |= {L[i], L[(i + 1) % len(L)], L[j], L[(j + 1) % len(L)]}
        rmf = [i for i in Z if any(int(x) in bad for x in PL[i])]
        log('param loop crossings %d -> exclude %d faces and retry' % (cr, len(rmf)))
        return dict(RETRY=rmf)
    S0, G, SMAX = 0.15, 0.28, 0.9
    sp = lambda t: np.minimum(S0 + G * t, SMAX)
    ug = P2[:nin + 1][np.argsort(P2[:nin + 1, 0])]
    def env(uq, w=0.35):
        out = np.empty(len(uq))
        for k, x in enumerate(uq):
            m = np.abs(ug[:, 0] - x) < w; out[k] = ug[m, 1].max() if m.any() else np.interp(x, ug[:, 0], ug[:, 1])
        return out
    path = Path(np.r_[P2, P2[:1]])
    A = P2; B = np.roll(P2, -1, 0)
    def segdist(Q):
        d = np.full(len(Q), 1e9)
        for s0 in range(0, len(A), 200):
            a = A[s0:s0 + 200]; b = B[s0:s0 + 200]; ab = b - a; l2 = np.maximum((ab ** 2).sum(1), 1e-12)
            t = np.clip(((Q[:, None, :] - a[None]) * ab[None]).sum(2) / l2[None], 0, 1)
            p = a[None] + t[..., None] * ab[None]; d = np.minimum(d, np.linalg.norm(Q[:, None, :] - p, axis=2).min(1))
        return d
    umin, umax = P2[:, 0].min(), P2[:, 0].max(); pts = []; t = S0; row = 0; vmax = P2[:, 1].max()
    while t < vmax + 0.5:
        s_ = sp(t); us = np.arange(umin, umax, s_) + (row % 2) * s_ / 2; row += 1
        Q = np.c_[us, env(us) + t]; Q = Q[path.contains_points(Q)]
        if len(Q):
            Q = Q[segdist(Q) > 0.6 * s_]
            if pts and len(Q):
                dd, _ = cKDTree(np.vstack(pts)).query(Q); Q = Q[dd > 0.7 * s_]
            if len(Q): pts.append(Q)
        t += s_ * 0.866
    IP = np.vstack(pts)
    Bid = list(L.tolist()); BP = [p for p in P2]; Bin = [k <= nin for k in range(len(L))]
    EBV = []; splits = defaultdict(list)
    def pos3(i): return V[i] if i < len(V) else EBV[i - len(V)]
    for it in range(14):
        P2b = np.array(BP); nb_ = len(P2b); pathb = Path(np.r_[P2b, P2b[:1]])
        X = np.vstack([P2b, IP]); S = Delaunay(X).simplices
        S = S[pathb.contains_points(X[S].mean(1))]
        es = set()
        for t3 in S:
            for k in range(3): a_, b_ = t3[k], t3[(k + 1) % 3]; es.add((min(a_, b_), max(a_, b_)))
        miss = [k for k in range(nb_) if (min(k, (k + 1) % nb_), max(k, (k + 1) % nb_)) not in es]
        if not miss: break
        rm = np.zeros(len(IP), bool)
        for k in miss:
            p, q = BP[k], BP[(k + 1) % nb_]; mid = (p + q) / 2; r = np.linalg.norm(p - q) / 2
            rm |= np.linalg.norm(IP - mid, axis=1) < r * 1.3 + 0.02
        if rm.any(): IP = IP[~rm]; continue
        for k in sorted(miss, reverse=True):
            ia, ib = Bid[k], Bid[(k + 1) % nb_]
            m3 = (pos3(ia) + pos3(ib)) / 2; nid = len(V) + len(EBV); EBV.append(m3)
            splits[(ia, ib)].append(nid)
            Bid.insert(k + 1, nid); BP.insert(k + 1, (BP[k] + BP[(k + 1) % nb_]) / 2); Bin.insert(k + 1, Bin[k])
    assert not miss, 'boundary recovery failed'
    P2 = np.array(BP); L = np.array(Bid); innerB = np.array(Bin); nb_ = len(L)
    assert len(set(S.ravel())) == len(X), 'unused pts'
    ti = Uinv(IP[:, 0]) + TC; ri = Rof(ti, R) + IP[:, 1]; xi = ri * np.cos(np.radians(ti)); yi = ri * np.sin(np.radians(ti))
    Vb = np.array([pos3(i) for i in L]); Yb = Vb - c0; hb = Yb @ ax
    Y = V - c0; xv, yv = Y @ b1, Y @ b2
    # clean ring for the fit: outside zone, front-facing, not on EyeL socket, not rough
    zv = set(int(x) for i in Z for x in PL[i])
    ring = near & (rho > 0.6) & (rho < rov.clip(0) + 4.0) & (np.abs(tr) < HW + THF + 20) & (np.abs(h) < 12) & (rhoL > 1.0)
    ring[list(zv)] = False; ring[L[L < len(V)]] = False
    vn = np.zeros((len(V), 3))
    for i in cand:
        for x in PL[i]: vn[x] += N[i]
    vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None]
    ring &= (vn @ ax > 0.3)
    ri_ = np.nonzero(ring)[0]
    rbf = RBFInterpolator(np.r_[np.c_[Yb @ b1, Yb @ b2], np.c_[xv[ri_], yv[ri_]]], np.r_[hb, h[ri_]], kernel='thin_plate_spline', smoothing=cfg['SMOOTH'])
    hi = rbf(np.c_[xi, yi]); res_b = hb - rbf(np.c_[Yb @ b1, Yb @ b2])
    log('ring samples %d; fit residual at boundary inner p95 %.3f max %.3f | outer p95 %.3f max %.3f' % (len(ri_),
        np.percentile(np.abs(res_b[innerB]), 95), np.abs(res_b[innerB]).max(), np.percentile(np.abs(res_b[~innerB]), 95), np.abs(res_b[~innerB]).max()))
    Ad = defaultdict(set)
    for t3 in S:
        for k in range(3): a, b = t3[k], t3[(k + 1) % 3]; Ad[a].add(b); Ad[b].add(a)
    ni = len(IP); M = lil_matrix((ni, ni)); rhs = np.zeros(ni)
    for k in range(ni):
        g = nb_ + k; nbk = list(Ad[g]); M[k, k] = len(nbk)
        for j in nbk:
            if j >= nb_: M[k, j - nb_] -= 1
            else: rhs[k] += res_b[j]
    corr = spsolve(M.tocsr(), rhs); hi2 = hi + corr
    NP = c0 + np.outer(xi, b1) + np.outer(yi, b2) + np.outer(hi2, ax)
    gi = np.r_[L, len(V) + len(EBV) + np.arange(ni)]
    Tn = gi[S]
    a, b = L[0], L[1]; ok = None
    for t3 in Tn:
        for k in range(3):
            if t3[k] == a and t3[(k + 1) % 3] == b: ok = True
            if t3[k] == b and t3[(k + 1) % 3] == a: ok = False
    if not ok: Tn = Tn[:, ::-1]
    EBV = np.array(EBV).reshape(-1, 3)
    log('boundary verts %d (split %d), interior pts %d, tris %d, harmonic corr max %.3f' % (nb_, len(EBV), ni, len(Tn), np.abs(corr).max()))
    return dict(Z=Z, NP=NP, EBV=EBV, T=Tn, L=L, innerB=innerB, splits=dict(splits), nV=len(V), ax=ax)

def flips(V, P, log=print):
    ax = P['ax']; V2 = np.vstack([V, P['EBV'], P['NP']]); T = [list(t) for t in P['T']]; L = P['L']
    bset = set((min(a, b), max(a, b)) for a, b in zip(L, np.roll(L, -1)))
    def nrm(t):
        n = np.cross(V2[t[1]] - V2[t[0]], V2[t[2]] - V2[t[0]]); l = np.linalg.norm(n); return n / l if l > 1e-14 else n * 0
    def minang(t):
        p = V2[list(t)]; ang = []
        for k in range(3):
            a = p[(k + 1) % 3] - p[k]; b = p[(k + 2) % 3] - p[k]
            ang.append(np.degrees(np.arccos(np.clip(a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-15), -1, 1))))
        return min(ang)
    def score(t): return (min(nrm(t) @ ax, 0.1), minang(t))
    nflip = 0
    for sweep in range(400):
        E = defaultdict(list)
        for i, t in enumerate(T):
            for k in range(3): a, b = t[k], t[(k + 1) % 3]; E[(min(a, b), max(a, b))].append(i)
        changed = 0; touched = set()
        for e, fs in E.items():
            if len(fs) != 2 or e in bset: continue
            i, j = fs
            if i in touched or j in touched: continue
            ti, tj = T[i], T[j]; a, b = e
            c = [x for x in ti if x not in e][0]; d = [x for x in tj if x not in e][0]
            k = ti.index(a)
            if ti[(k + 1) % 3] == b: n1 = [c, a, d]; n2 = [c, d, b]
            else: n1 = [c, d, a]; n2 = [c, b, d]
            if (min(c, d), max(c, d)) in E: continue
            s_old = min(score(ti), score(tj)); s_new = min(score(n1), score(n2))
            if s_new[0] > s_old[0] + 1e-6 or (abs(s_new[0] - s_old[0]) < 1e-6 and s_new[0] >= 0.1 and s_new[1] > s_old[1] + 1.0):
                T[i] = n1; T[j] = n2; changed += 1; nflip += 1; touched |= {i, j}
        if not changed: break
    T = np.array(T)
    nB = len(V) + len(P['EBV'])
    for it in range(200):
        nn = np.array([nrm(t) for t in T]); bad = np.nonzero(nn @ ax < 0.05)[0]
        if not len(bad): break
        adj = defaultdict(set)
        for t in T:
            for k in range(3): adj[t[k]].add(t[(k + 1) % 3]); adj[t[k]].add(t[(k + 2) % 3])
        mv = set(x for i in bad for x in T[i] if x >= nB)
        if not mv: mv = set(y for i in bad for x in T[i] for y in adj[x] if y >= nB)
        if not mv: break
        for x in mv: V2[x] = 0.5 * V2[x] + 0.5 * np.mean([V2[y] for y in adj[x]], axis=0)
    nn = np.array([nrm(t) for t in T]); ma = np.array([minang(t) for t in T])
    log('flips %d; n.ax<0.05 left %d; min angle p5 %.1f min %.2f' % (nflip, (nn @ ax < 0.05).sum(), np.percentile(ma, 5), ma.min()))
    P['T'] = T; P['NP'] = V2[nB:]; return P

def compose(V, PL, P):
    Zs = set(P['Z'].tolist()); V2 = np.vstack([V, P['EBV'], P['NP']])
    kept = [i for i in range(len(PL)) if i not in Zs]
    newPL = [np.asarray(PL[i]) for i in kept]
    # split kept faces along split edges
    E = defaultdict(list)
    for k, f in enumerate(newPL):
        for j in range(len(f)): a, b = int(f[j]), int(f[(j + 1) % len(f)]); E[(min(a, b), max(a, b))].append(k)
    rep = {}
    for (a, b), ids in P['splits'].items():
        ks = E[(min(a, b), max(a, b))]; assert len(ks) == 1, 'split edge owners %d' % len(ks)
        k = ks[0]; f = list(rep.get(k, newPL[k]))
        for j in range(len(f)):
            if f[j] == a and f[(j + 1) % len(f)] == b: f = f[:j + 1] + list(ids) + f[j + 1:]; break
            if f[j] == b and f[(j + 1) % len(f)] == a: f = f[:j + 1] + list(ids[::-1]) + f[j + 1:]; break
        else: raise RuntimeError('split edge not found')
        rep[k] = f
    out = []
    for k, f in enumerate(newPL):
        if k in rep:
            f = rep[k]
            # fan from the vertex opposite the split edge (original corners only)
            orig = [x for x in f if x < len(V)]
            if len(orig) == 3:
                ins = set(x for x in f if x >= len(V)); j = [q for q, x in enumerate(f) if x < len(V)]
                # find corner not adjacent to inserted verts
                for q in j:
                    if f[(q - 1) % len(f)] not in ins and f[(q + 1) % len(f)] not in ins: break
                f = f[q:] + f[:q]
                out += [np.array([f[0], f[m], f[m + 1]]) for m in range(1, len(f) - 1)]
            else: out.append(np.array(f))
        else: out.append(f)
    out += [np.asarray(t) for t in P['T']]
    # drop unused verts (removed zone interior), remap
    used = np.zeros(len(V2), bool)
    for f in out: used[f] = True
    remap = -np.ones(len(V2), int); remap[used] = np.arange(used.sum())
    return V2[used], [remap[f] for f in out], remap

def fixpen(V, PL, P, D, log=print):
    # push patch verts down along ax where EyeR join/dome verts become newly inside head
    Zs = set(P['Z'].tolist()); ax = P['ax']
    TB = np.array([(f[0], f[j], f[j + 1]) for f in PL for j in range(1, len(f) - 1)])
    TK = np.array([(f[0], f[j], f[j + 1]) for i, f in enumerate(PL) if i not in Zs for j in range(1, len(f) - 1)])
    TR = np.vstack([TK, P['T']])
    NP = P['NP'].copy(); kdN = cKDTree(NP)
    for k in (3, 4, 1, 2):
        ev = D['v%d' % k]; d, _ = kdN.query(ev); Q = ev[d < 2.0]
        if not len(Q): continue
        w0 = winding(Q, V, TB, chunk=1500) > 0.5
        for it in range(25):
            V2 = np.vstack([V, P['EBV'].reshape(-1, 3), NP]); bad = (winding(Q, V2, TR, chunk=1500) > 0.5) & ~w0
            if not bad.any(): break
            for e in Q[bad]:
                for j in kdN.query_ball_point(e, 0.7): NP[j] -= ax * 0.03 * (1 - np.linalg.norm(NP[j] - e) / 0.7)
        log('fixpen part %d: eye verts tested %d, newly inside after fix %d' % (k, len(Q), bad.sum() if len(Q) else 0))
    log('fixpen patch verts lowered %d max %.3f' % ((np.linalg.norm(NP - P['NP'], axis=1) > 1e-6).sum(), np.linalg.norm(NP - P['NP'], axis=1).max()))
    P['NP'] = NP; return P

if __name__ == '__main__':
    fin, fout, sec = sys.argv[1], sys.argv[2], sys.argv[3]
    D = load_parts(); V, PL = load_state(SD + fin); cfg = dict(SECT[sec])
    for kv in sys.argv[4:]:
        k_, v_ = kv.split('='); cfg[k_] = float(v_)
    print('SECTION', sec, cfg)
    for _ in range(10):
        P = build(V, PL, cfg, D)
        if 'RETRY' not in P: break
        cfg['EXCL'] = list(cfg.get('EXCL', [])) + list(P['RETRY'])
    P = flips(V, P); P = fixpen(V, PL, P, D)
    pickle.dump(P, open(SD + fout.replace('.npz', '_patch.pkl'), 'wb'))
    V2, PL2, remap = compose(V, PL, P)
    # bookkeeping: original-vertex id per state vert (for later checks)
    S = np.load(SD + fin); oid = S['oid'] if 'oid' in S else np.arange(len(V))
    oid2 = np.full(len(V2), -1); keepmask = remap[:len(V)] >= 0; oid2[remap[:len(V)][keepmask]] = oid[keepmask]
    save_state(SD + fout, V2, PL2, oid=oid2)
    print('STATE', fout, 'verts', len(V2), 'faces', len(PL2))
