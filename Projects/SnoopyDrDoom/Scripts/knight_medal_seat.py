# Offline: flat medal seat on body side, plane = Medal_R back (t = TPL along medal axis), stops at arm seat edge.
# argv: full.npz out.npz. Output format matches knight_mirror_apply.py.
import sys, numpy as np
from collections import defaultdict
from scipy.spatial import Delaunay
fn, out = sys.argv[1:3]
SIDE = sys.argv[3] if len(sys.argv) > 3 else 'R'
d = np.load(fn); P, F, FP = d['P'], d['F'], d['FP']
C = np.array([14.72, -15.80, 85.93]); n = np.array([-0.1238, -0.8982, 0.4218]); n /= np.linalg.norm(n)
if SIDE == 'L':   # mirrored spot, see knight_band_sym.npy. u flipped so +u is chest side on both
    C = np.array([-17.77, -6.9, 82.33]); n = np.array([-0.3821, -0.8183, 0.4293]); n /= np.linalg.norm(n)
a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(n, a); b = b if b[2] > 0 else -b
if SIDE == 'L': a = -a
T_HI = 6.0 if SIDE == 'L' else 3.0   # left roll stands proud of the plane, ear starts above this
TPL, R_CUT, R_FLAT, U_CUT, U_FLAT, T_LO, EDGE = -4.2, 9.6, 8.0, -2.85, -2.25, -6.6, 0.45  # recess floor, medal r 7.83
T_SHELF = -5.0                                  # shelf underside, Arm_L relieved to -5.15 under it
HOLES = [(1.8, 2.4, 3.3), (1.8, -2.4, 2.7)]     # u, v, dia: dowels 3.0 / 2.4, 0.15 clearance per side, inside medal face groove (r < 4.7)
HOLE_D = 3.4
uvt = lambda V: np.c_[(V - C) @ a, (V - C) @ b, (V - C) @ n]
q = uvt(P); cen = q[F].mean(1)
hit = (np.hypot(cen[:, 0], cen[:, 1]) < R_CUT) & (cen[:, 0] > U_CUT) & (cen[:, 2] > T_LO) & (cen[:, 2] < T_HI)
# keep only the main connected piece, socket walls can leave small islands
idx = np.where(hit)[0]; e2f = defaultdict(list)
for i in idx:
    f = F[i]
    for j in range(3): e2f[tuple(sorted((f[j], f[(j + 1) % 3])))].append(i)
seen = set(); best = []
for s0 in idx:
    if s0 in seen: continue
    st = [s0]; seen.add(s0); cur = []
    while st:
        i = st.pop(); cur.append(i); f = F[i]
        for j in range(3):
            for k in e2f[tuple(sorted((f[j], f[(j + 1) % 3])))]:
                if k not in seen: seen.add(k); st.append(k)
    if len(cur) > len(best): best = cur
print('cut pieces: main', len(best), 'of', len(idx))
polys = set(FP[np.array(best)].tolist()); inc = np.isin(FP, list(polys))
def bnd(keep):
    c_ = defaultdict(int); dr = {}
    for f in keep:
        for j in range(3):
            e = (f[j], f[(j + 1) % 3]); k = tuple(sorted(e)); c_[k] += 1; dr[k] = e
    return c_, dr
for it in range(40):
    c_, dr = bnd(F[~inc])
    cutE = {tuple(sorted((f[j], f[(j + 1) % 3]))) for f in F[inc] for j in range(3)}
    nxc = defaultdict(list)
    for k in cutE:
        if c_.get(k, 0) == 1: p_, q_ = dr[k]; nxc[p_].append(q_)
    add = set(); bset = set(nxc)
    for k, v in nxc.items():
        if len(v) > 1: add |= set(FP[(F == k).any(1) & ~inc].tolist())
    cand = np.where(~inc & np.isin(F, list(bset)).all(1))[0]
    for i in cand:
        f = F[i]
        if sum(f[(j + 1) % 3] in nxc.get(f[j], []) for j in range(3)) >= 2: add.add(FP[i])
    if not add: break
    polys |= add; inc = np.isin(FP, list(polys))
left = set(nxc); loops = []
while left:
    s = next(iter(left)); lp = [s]; left.discard(s); v = nxc[s][0]
    while v != s:
        lp.append(v); left.discard(v); v = nxc[v][0]
    loops.append(lp)
print('cut polys', len(polys), 'iters', it, 'loops', sorted(len(l) for l in loops))
if len(loops) > 1: print('loop sizes', [(len(l), q[l].mean(0).round(1).tolist()) for l in loops])
assert len(loops) == 1, 'more than one hole loop'
hole = loops[0]
# flat patch: disc segment outline + hex grid + hole rings. Convex outline, so Delaunay is fine.
th0 = np.arccos(U_FLAT / R_FLAT)
arc = np.linspace(-th0, th0, int(2 * th0 * R_FLAT / EDGE))
arc_pts = [(R_FLAT * np.cos(x), R_FLAT * np.sin(x)) for x in arc]
v_end = R_FLAT * np.sin(th0)
chord = np.linspace(v_end, -v_end, int(2 * v_end / EDGE) + 1)[1:-1]
chord_pts = [(U_FLAT, y) for y in chord]
Lq = np.array(arc_pts + chord_pts); na, nc = len(arc_pts), len(chord_pts)
rings = []; ring_pts = []
base = na + nc
for (hu, hv, hd) in HOLES:
    m_ = max(16, int(np.pi * hd / 0.3))
    pts = [(hu + hd / 2 * np.cos(x), hv + hd / 2 * np.sin(x)) for x in np.linspace(0, 2 * np.pi, m_, endpoint=False)]
    rings.append(list(range(base, base + m_))); base += m_; ring_pts += pts
g = []
for j, y in enumerate(np.arange(-R_FLAT, R_FLAT, EDGE * .866)):
    for x in np.arange(U_FLAT, R_FLAT, EDGE):
        g.append((x + (j % 2) * EDGE / 2, y))
g = np.array(g)
g = g[(np.hypot(g[:, 0], g[:, 1]) < R_FLAT - EDGE * .6) & (g[:, 0] > U_FLAT + EDGE * .6)]
for (hu, hv, hd) in HOLES:
    g = g[np.hypot(g[:, 0] - hu, g[:, 1] - hv) > hd / 2 + 0.3]
Q2 = np.r_[Lq, np.array(ring_pts), g]
Tri = Delaunay(Q2).simplices
e1_ = Q2[Tri[:, 1]] - Q2[Tri[:, 0]]; e2_ = Q2[Tri[:, 2]] - Q2[Tri[:, 0]]
Tri = Tri[np.abs(e1_[:, 0] * e2_[:, 1] - e1_[:, 1] * e2_[:, 0]) > 1e-5]
for r_idx in rings:   # ring is convex, so a triangle of 3 ring verts is inside the hole
    Tri = Tri[~np.isin(Tri, r_idx).all(1)]
S = C + np.outer(Q2[:, 0], a) + np.outer(Q2[:, 1], b) + TPL * n
def fix(t):
    p, q_, r = S[t]
    return t if np.cross(q_ - p, r - p) @ n > 0 else t[::-1]
FS = [list(fix(t)) for t in Tri]
Sl = [p for p in S]
# holes: wall + bottom
for r_idx, (hu, hv, hd) in zip(rings, HOLES):
    ax = C + hu * a + hv * b
    low = []
    for i in r_idx:
        low.append(len(Sl)); Sl.append(S[i] - HOLE_D * n)
    cb = len(Sl); Sl.append(ax + (TPL - HOLE_D) * n)
    m_ = len(r_idx)
    for k in range(m_):
        i, j_, li, lj = r_idx[k], r_idx[(k + 1) % m_], low[k], low[(k + 1) % m_]
        for t in ([i, li, lj], [i, lj, j_]):
            p, q_, r = [Sl[x] for x in t]
            FS.append(t if np.cross(q_ - p, r - p) @ (ax + (TPL - HOLE_D / 2) * n - (p + q_ + r) / 3) > 0 else t[::-1])
        t = [li, lj, cb]; p, q_, r = [Sl[x] for x in t]
        FS.append(t if np.cross(q_ - p, r - p) @ n > 0 else t[::-1])
# shelf edge: flat chord down to T_SHELF. Low row replaces chord in the stitch loop.
drop = (T_SHELF - TPL) * n
chord_top = [na - 1] + list(range(na, na + nc)) + [0]
low_row = []
for i in range(na, na + nc):
    low_row.append(len(Sl)); Sl.append(S[i] + drop)
wall = [[chord_top[0], low_row[0], chord_top[1]]]
for k in range(nc - 1):
    wall.append([chord_top[k + 1], low_row[k], low_row[k + 1]]); wall.append([chord_top[k + 1], low_row[k + 1], chord_top[k + 2]])
wall.append([chord_top[nc], low_row[nc - 1], chord_top[nc + 1]])
Sa = np.array(Sl)
# chord direction in FS decides wall sense: the edge must run opposite
fe = {(f[j], f[(j + 1) % 3]) for f in FS for j in range(3)}
if (chord_top[1], chord_top[0]) in fe: wall = [w[::-1] for w in wall]
FS += wall
fe = {(f[j], f[(j + 1) % 3]) for f in FS for j in range(3)}
# stitch loop = arc + low row, DP on total length
Ls = list(range(na)) + low_row; nl = len(Ls)
def sarea(pts):
    q2 = uvt(pts)[:, :2]
    return np.sum(q2[:, 0] * np.roll(q2[:, 1], -1) - np.roll(q2[:, 0], -1) * q2[:, 1])
H = list(hole); hrev = sarea(Sa[Ls]) * sarea(P[H]) < 0
if hrev: H = H[::-1]
dm = np.linalg.norm(Sa[Ls][:, None] - P[H][None], axis=2)
il, ih = np.unravel_index(np.argmin(dm), dm.shape)
L = Ls[il:] + Ls[:il]; H = H[ih:] + H[:ih]; nh = len(H)
L2 = Sa[L + [L[0]]]; H2 = P[H + [H[0]]]
D2 = np.linalg.norm(L2[:, None] - H2[None], axis=2)
C_ = np.full((nl + 1, nh + 1), np.inf); C_[0, 0] = 0; back = np.zeros((nl + 1, nh + 1), np.int8)
for i in range(nl + 1):
    for j in range(nh + 1):
        if i and C_[i - 1, j] + D2[i, j] < C_[i, j]: C_[i, j] = C_[i - 1, j] + D2[i, j]; back[i, j] = 1
        if j and C_[i, j - 1] + D2[i, j] < C_[i, j]: C_[i, j] = C_[i, j - 1] + D2[i, j]; back[i, j] = 2
nf_ = []; i, j = nl, nh
LV = lambda k: ('s', L[k % nl]); HV = lambda k: ('h', H[k % nh])
while i or j:
    if back[i, j] == 1: nf_.append((LV(i - 1), LV(i), HV(j))); i -= 1
    else: nf_.append((LV(i), HV(j), HV(j - 1))); j -= 1
if (L[0], L[1]) in fe: nf_ = [f[::-1] for f in nf_]   # edges must run opposite to the patch
enc = lambda t_: -(t_[1] + 1) if t_[0] == 's' else t_[1]
Fout = [[enc(t_) for t_ in f] for f in nf_]
Fall = np.r_[-(np.array(FS) + 1), np.array(Fout)]
# direction check on new faces: every new-new edge paired, opposite
de = defaultdict(int)
for f in Fall.tolist():
    for j in range(3): de[(f[j], f[(j + 1) % 3])] += 1
und = [e for e in de if (e[1], e[0]) not in de]
kept = {tuple(sorted(k)) for k, v in c_.items() if v == 1 and k in cutE}
print('flat verts', len(Sa), 'faces', len(Fall), 'strip', len(Fout), 'unpaired edges', len(und), 'hole loop', nh, 'dup', sum(v > 1 for v in de.values()))
S = Sa
np.savez(out, polys=np.array(sorted(polys)), V=S, F=Fall, hole=np.array(H))
