# Smooth the socket-edge (wall-top) loop of EyeR along its length, th -170..-90, max move 0.2 mm.
# Wall 1-ring below the rim follows with half the local displacement. Output: rimmove.npz (idx, pos)
# usage: python rimsmooth.py [sigma_mm] [cap_mm]
import pickle, sys
from lib2 import *
from scipy.ndimage import gaussian_filter1d
SIG = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
CAP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
TA, TB, TF = -170., -90., 5.          # range + taper width (deg)
D, V, PL = load_head(apply_move=False); c0, ax, b1, b2, R = frame()
P = pickle.load(open(SD + 'patch_f.pkl', 'rb'))
L = P['L']; inn = P['innerB']
rim = np.array([int(v) for v, i in zip(L, inn) if i and v < len(V)])
th, rho, h, _ = polar(V, c0, ax, b1, b2, R)
arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[rim], axis=0), axis=1))]
# resample uniformly (0.02 mm), smooth each coord, sample back at each vert's arc
g = np.arange(0, arc[-1], 0.02)
S = np.stack([gaussian_filter1d(np.interp(g, arc, V[rim, k]), SIG / 0.02, mode='nearest') for k in range(3)], 1)
Sm = np.stack([np.interp(arc, g, S[:, k]) for k in range(3)], 1)
d = Sm - V[rim]
t = th[rim]
w = np.clip(np.minimum((t - TA) / TF, (TB - t) / TF), 0, 1); w = w * w * (3 - 2 * w)
d *= w[:, None]
nd = np.linalg.norm(d, axis=1); sc = np.minimum(1, CAP / np.maximum(nd, 1e-12)); d *= sc[:, None]
print('rim verts', len(rim), 'in range', (w > 0).sum(), 'moved: p50 %.3f p95 %.3f max %.3f, capped %d' % (
    np.median(nd[w > 0] * sc[w > 0]), np.percentile((nd * sc)[w > 0], 95), (nd * sc).max(), ((nd > CAP) & (w > 0)).sum()))
# wall top ring: kept non-zone faces touching rim verts; their other verts (not rim, not zone-interior) follow 0.5*avg
Zs = set(P['Z'].tolist()); rimset = set(rim.tolist()); dmap = {int(v): dv for v, dv in zip(rim, d)}
acc = defaultdict(list)
near = np.linalg.norm(V - c0, axis=1) < 22
for i, f in enumerate(PL):
    if i in Zs or not near[f].all(): continue
    fs = [int(x) for x in f]
    rs = [x for x in fs if x in rimset]
    if not rs: continue
    for x in fs:
        if x not in rimset:
            for r in rs: acc[x].append(dmap[r])
ring = {x: 0.5 * np.mean(v, axis=0) for x, v in acc.items()}
print('wall top ring verts', len(ring), 'move max %.3f' % max(np.linalg.norm(v) for v in ring.values()))
idx = np.array(list(dmap.keys()) + list(ring.keys()))
pos = np.array([V[k] + dmap[k] for k in dmap] + [V[k] + ring[k] for k in ring])
keep = np.linalg.norm(pos - V[idx], axis=1) > 1e-7
np.savez(SD + 'rimmove.npz', idx=idx[keep], pos=pos[keep])
# before/after wobble (same metric as before: resid vs 0.5mm smoothing)
for lab, X in (('before', V[rim]), ('after', V[rim] + d)):
    th2, rho2, h2, _ = polar(X, c0, ax, b1, b2, R)
    for q, nm in ((rho2, 'rho'), (h2, 'h')):
        qi = np.interp(g, arc, q); r = qi - gaussian_filter1d(qi, 25)
        ti = np.interp(g, arc, th2)
        for lo in (-170, -150, -130, -110):
            m = (ti >= lo) & (ti < lo + 20)
            if m.any(): print('%-6s %-3s th %4d..%4d wobble rms %.3f max %.3f' % (lab, nm, lo, lo + 20, np.sqrt((r[m] ** 2).mean()), np.abs(r[m]).max()))

# ---- eye guard: never move a vert from outside an eye part to inside it (bisect move length)
from wind import winding, tris_of
Mv = dict(np.load(SD + 'rimmove.npz')); idx, pos = Mv['idx'], Mv['pos'].copy()
for k in (3, 4):
    ev, ET = tris_of(D, k)
    w0 = winding(V[idx], ev, ET) > 0.5
    w1 = winding(pos, ev, ET) > 0.5
    bad = np.nonzero(w1 & ~w0)[0]
    print('guard part', k, 'verts that would enter:', len(bad))
    if len(bad):
        lo = np.zeros(len(bad)); hi = np.ones(len(bad)); dvec = pos[bad] - V[idx[bad]]
        for it in range(12):
            mid = (lo + hi) / 2
            ins = winding(V[idx[bad]] + mid[:, None] * dvec, ev, ET) > 0.5
            hi = np.where(ins, mid, hi); lo = np.where(ins, lo, mid)
        pos[bad] = V[idx[bad]] + (lo * 0.9)[:, None] * dvec
        print('   scaled moves: frac p50 %.2f min %.2f' % (np.median(lo), lo.min()))
np.savez(SD + 'rimmove.npz', idx=idx, pos=pos)
print('final moves max %.3f' % np.linalg.norm(pos - V[idx], axis=1).max())
