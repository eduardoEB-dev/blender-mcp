# Seam Cut math (host side, workflow venv: numpy scipy scikit-image pyamg). See Project.md.
# picks -> ordered ring -> seam on mesh edges -> piece/rest skin -> harmonic field -> smooth cutter mesh.
import re, json, math, collections, time
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.spatial import cKDTree

ROW = re.compile(r'^\| (\d+) \| ([-\d.]+) \| ([-\d.]+) \| ([-\d.]+) \|(.*)\|\s*$', re.M)
BATCH = re.compile(r'^Batch (\d+): #(\d+)-(\d+)', re.M)
STRAY_MM = 3.0


# ---------------- picks notes file ----------------
RAW = re.compile(r'\[\s*\[.*?\]\s*\]', re.S)


def read_picks(path):
    """Two formats. Table: '| n | x | y | z | note |' rows + 'Batch k: #a-b' lines.
    Raw (user's own file / pick_to_file.py): every '[[x,y,z], ...]' block = one batch, numbered 1.. in file order."""
    txt = open(path, encoding='utf-8').read()
    rows = {int(m.group(1)): (np.array([float(m.group(i)) for i in (2, 3, 4)]), m.group(5).strip()) for m in ROW.finditer(txt)}
    if rows:
        batches = sorted((int(m.group(2)), int(m.group(3))) for m in BATCH.finditer(txt))
        covered = set(i for a, b in batches for i in range(a, b + 1))
        run = []                                     # rows no batch line names -> own batch(es)
        for i in sorted(rows) + [None]:
            if i is not None and i not in covered and (not run or i == run[-1] + 1): run.append(i); continue
            if run: batches.append((run[0], run[-1])); run = []
            if i is not None and i not in covered: run = [i]
        return txt, rows, sorted(batches)
    batches, k = [], 1
    for m in RAW.finditer(txt):
        pts = json.loads(m.group(0))
        for p in pts: rows[k] = (np.array(p, float), ''); k += 1
        batches.append((k - len(pts), k - 1))
    return txt, rows, batches


def add_batch(path, coords):
    import os
    if not os.path.exists(path) or not open(path, encoding='utf-8').read().strip():
        open(path, 'w', encoding='utf-8').write(
            "# Seam picks\n\nPicks in world coords (getCoords.py), in batches. Notes column: 'stray' = left out.\n\n"
            "## Coords\n\n| # | x | y | z | Note |\n|---|---|---|---|---|\n\n## Batches\n\n")
    txt, rows, batches = read_picks(path)
    P = np.asarray(coords, float); n0 = max(rows) + 1 if rows else 1
    new = []
    for i, p in enumerate(P):
        d = np.delete(np.linalg.norm(P - p, axis=1), i).min() if len(P) > 1 else 0
        note = 'stray? %.1f mm off' % d if d > STRAY_MM else ''
        new.append('| %d | %.4f | %.4f | %.4f | %s |' % (n0 + i, *p, note))
    gap = None
    if rows:
        allp = np.array([r[0] for r in rows.values()]); gap = float(np.linalg.norm(allp - P[0], axis=1).min())
        gap = round(min(gap, float(min(np.linalg.norm(allp - q, axis=1).min() for q in P))), 2)
    lines = txt.split('\n')
    last_row = max((i for i, l in enumerate(lines) if ROW.match(l + '\n') or l.startswith('|---')), default=None)
    lines[last_row + 1:last_row + 1] = new
    k = len(batches) + 1
    lo, hi = P.min(0).round(1), P.max(0).round(1)
    lines.append('Batch %d: #%d-%d, %d pts, x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f, nearest old pick %s mm.'
                 % (k, n0, n0 + len(P) - 1, len(P), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], gap))
    open(path, 'w', encoding='utf-8').write('\n'.join(lines).rstrip('\n') + '\n')
    return dict(batch=k, first=n0, last=n0 + len(P) - 1, strays=[n0 + i for i, l in enumerate(new) if 'stray' in l], nearest_old=gap)


def _open_path(D, s):
    n = len(D); o = [s]; left = set(range(n)) - {s}
    while left:
        k = min(left, key=lambda j: D[o[-1], j]); o.append(k); left.remove(k)
    return o


def _two_opt_ring(D, o):
    n = len(o); imp = True
    while imp:
        imp = False
        for i in range(1, n - 1):
            a, b = o[i - 1], o[i]
            for j in range(i + 1, n):
                c, e = o[j], o[(j + 1) % n]
                if D[a, c] + D[b, e] < D[a, b] + D[c, e] - 1e-9:
                    o[i:j + 1] = o[i:j + 1][::-1]; b = o[i]; imp = True
    return o


def order_picks(path, drop=()):
    """Ring order of picks. Per batch nearest-neighbour from previous end, then 2-opt on whole ring.
    Strays = 'stray' in notes or listed in drop, plus points whose both ring neighbours are > STRAY_MM away."""
    _, rows, batches = read_picks(path)
    skip = set(drop) | {k for k, (_, note) in rows.items() if 'stray' in note.lower()}
    seq = []; last = None
    for a, b in batches:
        ids = [i for i in range(a, b + 1) if i in rows and i not in skip]
        if not ids: continue
        P = np.array([rows[i][0] for i in ids]); D = np.linalg.norm(P[:, None] - P[None], axis=2)
        s = 0 if last is None else int(np.argmin(np.linalg.norm(P - last, axis=1)))
        o = _open_path(D, s); seq += [ids[k] for k in o]; last = P[o[-1]]
    auto = []
    for _ in range(5):
        Q = np.array([rows[i][0] for i in seq]); D = np.linalg.norm(Q[:, None] - Q[None], axis=2)
        o = _two_opt_ring(D, list(range(len(seq)))); seq = [seq[k] for k in o]
        Q = Q[o]; st = np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1); prev = np.roll(st, 1)
        bad = [seq[i] for i in range(len(seq)) if st[i] > STRAY_MM and prev[i] > STRAY_MM]
        if not bad: break
        auto += bad; seq = [s for s in seq if s not in bad]
    Q = np.array([rows[i][0] for i in seq]); st = np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1)
    big = np.argsort(st)[::-1][:5]
    return dict(seq=seq, skipped=sorted(skip), auto_strays=auto, ring_mm=round(float(st.sum()), 1),
                gaps=[(seq[i], seq[(i + 1) % len(seq)], round(float(st[i]), 2)) for i in big if st[i] > 2.0],
                points=Q)


def closed_loop(Q, link=3.0):
    """True if picks form one ring: one component at `link`, and still one after removing any 5 mm chunk (8 spots)."""
    def comps(P):
        if len(P) == 0: return 0
        G = cKDTree(P).sparse_distance_matrix(cKDTree(P), link); return connected_components(G, directed=False)[0]
    if comps(Q) != 1: return False
    for c in Q[np.linspace(0, len(Q) - 1, 8).astype(int)]:
        if comps(Q[np.linalg.norm(Q - c, axis=1) > 5]) != 1: return False
    return True


# ---------------- mesh ----------------
def load_mesh(npz):
    d = np.load(npz); V = d['V']; lt = d['loop_total']; vi = d['vi']
    st = np.r_[0, np.cumsum(lt)[:-1]]; tri = []
    for k in range(3, lt.max() + 1):
        sel = np.where(lt == k)[0]
        for j in range(1, k - 1): tri.append(np.c_[vi[st[sel]], vi[st[sel] + j], vi[st[sel] + j + 1]])
    return V, np.vstack(tri)


def trace_seam(V, F, Q):
    """Concave-weighted Dijkstra through ordered picks -> closed vertex loop; split skin into 2 face regions."""
    E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; fidx = np.tile(np.arange(len(F)), 3)
    key = np.sort(E, 1); o = np.lexsort((key[:, 1], key[:, 0])); ks = key[o]; fo = fidx[o]
    same = np.all(ks[1:] == ks[:-1], 1); ea = ks[:-1][same]; f1 = fo[:-1][same]; f2 = fo[1:][same]
    T = V[F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    fc = T.mean(1)
    ang = np.arccos(np.clip((fn[f1] * fn[f2]).sum(1), -1, 1)); concave = ((fc[f2] - fc[f1]) * fn[f1]).sum(1) > 0
    cv = np.where(concave, np.clip(ang / np.radians(50), 0, 1), 0)
    w = np.linalg.norm(V[ea[:, 0]] - V[ea[:, 1]], axis=1) * (1 - 0.85 * cv) + 1e-6
    n = len(V); G = sp.coo_matrix((w, (ea[:, 0], ea[:, 1])), shape=(n, n)).tocsr(); G = G.maximum(G.T)
    _, sn = cKDTree(V).query(Q); snap = list(dict.fromkeys(sn.tolist()))
    path = [snap[0]]
    for a, b in zip(snap, snap[1:] + snap[:1]):
        _, pred = dijkstra(G, indices=a, return_predecessors=True, limit=25); seg = [b]
        while seg[-1] != a:
            if pred[seg[-1]] < 0: raise ValueError('no mesh path between picks near %s' % V[a].round(2))
            seg.append(pred[seg[-1]])
        path += seg[::-1][1:]
    path = path[:-1]
    while True:   # cut out back-tracks / small loops, keep the long way round
        pos, hit = {}, None
        for i, v in enumerate(path):
            if v in pos: hit = (pos[v], i); break
            pos[v] = i
        if hit is None: break
        i, j = hit; path = path[:i] + path[j:] if (j - i) <= len(path) - (j - i) else path[i:j]
    emap = {tuple(e): i for i, e in enumerate(ea)}
    ids = np.array([emap[tuple(sorted((path[i], path[(i + 1) % len(path)])))] for i in range(len(path))])
    blocked = np.zeros(len(ea), bool); blocked[ids] = True
    A = sp.coo_matrix((np.ones((~blocked).sum()), (f1[~blocked], f2[~blocked])), shape=(len(F), len(F)))
    nc, lab = connected_components(A, directed=False)
    length = float(sum(np.linalg.norm(V[path[i]] - V[path[(i + 1) % len(path)]]) for i in range(len(path))))
    area = 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    cnt = collections.Counter(lab.tolist())
    regions = [dict(label=int(k), faces=int(c), area=round(float(area[lab == k].sum()), 1)) for k, c in cnt.most_common(4)]
    return dict(path=np.array(path), lab=lab, regions=regions, components=int(nc), loop_verts=len(path),
                loop_mm=round(length, 1), concave_frac=round(float(concave[ids].mean()), 3),
                mean_bend_deg=round(float(np.degrees(ang[ids]).mean()), 1))


# ---------------- fields ----------------
def _samples(T, step=0.15):
    area = 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    n = np.maximum(1, np.ceil(area / step ** 2)).astype(int); rep = np.repeat(np.arange(len(T)), n)
    r = np.random.default_rng(0); u = r.random(len(rep)); v = r.random(len(rep)); f = u + v > 1; u[f] = 1 - u[f]; v[f] = 1 - v[f]
    t = T[rep]; return t[:, 0] + u[:, None] * (t[:, 1] - t[:, 0]) + v[:, None] * (t[:, 2] - t[:, 0])


def _parity(Tq, lo, h, sh, ax):
    u, v = [i for i in range(3) if i != ax]; nu, nv, nw = sh[u], sh[v], sh[ax]
    i0 = np.ceil((Tq[:, :, u].min(1) - lo[u]) / h).astype(int); i1 = np.floor((Tq[:, :, u].max(1) - lo[u]) / h).astype(int)
    j0 = np.ceil((Tq[:, :, v].min(1) - lo[v]) / h).astype(int); j1 = np.floor((Tq[:, :, v].max(1) - lo[v]) / h).astype(int)
    keep = (i1 >= i0) & (j1 >= j0) & (i1 >= 0) & (j1 >= 0) & (i0 < nu) & (j0 < nv)
    cols, zz = [], []
    for t in np.where(keep)[0]:
        a, b, c = Tq[t][:, [u, v, ax]]
        gi = np.arange(max(i0[t], 0), min(i1[t], nu - 1) + 1); gj = np.arange(max(j0[t], 0), min(j1[t], nv - 1) + 1)
        GI, GJ = np.meshgrid(gi, gj, indexing='ij'); px = lo[u] + h * GI.ravel() + 1.7e-6; py = lo[v] + h * GJ.ravel() + 2.9e-6
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-14: continue
        l1 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / den
        l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den; l3 = 1 - l1 - l2
        m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        if m.any(): cols.append((GI.ravel() * nv + GJ.ravel())[m]); zz.append((l1 * a[2] + l2 * b[2] + l3 * c[2])[m])
    out = np.zeros((nu, nv, nw), bool)
    if cols:
        cols = np.concatenate(cols); zz = np.concatenate(zz); o = np.lexsort((zz, cols)); cols = cols[o]; zz = zz[o]
        st = np.r_[0, np.where(np.diff(cols))[0] + 1, len(cols)]
        for i in range(len(st) - 1):
            z = zz[st[i]:st[i + 1]]
            if len(z) % 2: continue
            gi, gj = divmod(cols[st[i]], nv)
            for k in range(0, len(z), 2):
                k0 = int(np.ceil((z[k] - lo[ax]) / h)); k1 = int(np.floor((z[k + 1] - lo[ax]) / h))
                if k1 >= k0: out[gi, gj, max(k0, 0):min(k1, nw - 1) + 1] = True
    return np.moveaxis(out, [0, 1, 2], [u, v, ax])


def build_cutter(V, F, piece_mask, h=0.3, level=0.3, pad=8.0, smooth_iter=60, log=print):
    """Harmonic split: u=1 on piece skin, 0 on rest, Laplace in the solid. Cutter = {u > level} (+ air near piece),
    marching cubes, Taubin smoothed, largest component. Returns v, f and stats."""
    import pyamg
    from skimage import measure
    from scipy import ndimage
    t0 = time.time()
    Tq = V[F]; PV = V[np.unique(F[piece_mask])]
    lo = PV.min(0) - pad; hi = PV.max(0) + pad
    sh = tuple((np.ceil((hi - lo) / h).astype(int) + 1).tolist())
    log('grid %s = %.1f M cells, voxel %.2f' % (sh, np.prod(sh) / 1e6, h))
    votes = sum(_parity(Tq, lo, h, sh, ax).astype(np.int8) for ax in range(3)); ins = votes >= 2
    cen = Tq.mean(1); near = np.all((cen > lo - 40) & (cen < hi + 40), 1)
    SA = _samples(Tq[piece_mask]); SB = _samples(Tq[~piece_mask & near])
    xs = [lo[i] + h * np.arange(sh[i]) for i in range(3)]
    G = np.stack(np.meshgrid(*xs, indexing='ij'), -1).reshape(-1, 3)
    dA = cKDTree(SA).query(G, workers=-1)[0].reshape(sh); dB = cKDTree(SB).query(G, workers=-1)[0].reshape(sh)
    del G
    log('inside + distances %.0f s' % (time.time() - t0))
    U = np.where(ins, np.nan, (dA < dB).astype(np.float64))
    unk = ins.copy()
    for ax in range(3):
        for side in (0, -1):
            sl = [slice(None)] * 3; sl[ax] = side; sl = tuple(sl)
            tmp = U[sl]; tmp[ins[sl]] = 0.0; U[sl] = tmp; unk[sl] = False
    idx = -np.ones(sh, np.int64); n = int(unk.sum()); idx[unk] = np.arange(n)
    I = np.argwhere(unk); me = idx[unk]; rows, cols = [], []; b = np.zeros(n)
    for ax in range(3):
        for dd in (-1, 1):
            J = I.copy(); J[:, ax] += dd; nb = idx[J[:, 0], J[:, 1], J[:, 2]]; isu = nb >= 0
            rows.append(me[isu]); cols.append(nb[isu]); np.add.at(b, me[~isu], U[J[~isu, 0], J[~isu, 1], J[~isu, 2]])
    r = np.concatenate(rows); c = np.concatenate(cols)
    A = sp.csr_matrix((np.r_[np.full(n, 6.0), -np.ones(len(r))], (np.r_[np.arange(n), r], np.r_[np.arange(n), c])), shape=(n, n))
    x = pyamg.smoothed_aggregation_solver(A, symmetry='symmetric').solve(b, tol=1e-8, accel='cg'); U[unk] = x
    log('harmonic solve %d unknowns, %.0f s' % (n, time.time() - t0))
    lab, nl = ndimage.label(ins & (U > level)); cnt = np.bincount(lab.ravel()); cnt[0] = 0
    vox_vol = float(cnt.max() * h ** 3)
    R = lab == cnt.argmax(); bd = ndimage.binary_dilation(R) & ins & ~R
    wall = np.percentile(dB[bd], [1, 5, 50]).round(2).tolist() if bd.any() else None
    Fd = np.where(ins, U, dB / (dA + dB + 1e-9))
    v, fa, _, _ = measure.marching_cubes(np.pad(Fd, 1, constant_values=0.0), level, spacing=(h, h, h))
    v = v - h + lo; nvv = len(v)
    E = np.r_[fa[:, [0, 1]], fa[:, [1, 2]], fa[:, [2, 0]]]
    _, cl = connected_components(sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(nvv, nvv)), directed=False)
    keep = cl == np.bincount(cl).argmax(); remap = -np.ones(nvv, int); remap[keep] = np.arange(keep.sum())
    v = v[keep]; fa = remap[fa[keep[fa[:, 0]]]]
    E = np.unique(np.sort(np.r_[fa[:, [0, 1]], fa[:, [1, 2]], fa[:, [2, 0]]], 1), axis=0); m = len(v)
    Adj = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(m, m)).tocsr()
    deg = np.asarray(Adj.sum(1)).ravel()[:, None]
    for _ in range(smooth_iter):
        for lam in (0.5, -0.53): v = v + lam * (Adj @ v / deg - v)
    T = v[fa]
    if np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() < 0: fa = fa[:, ::-1]
    log('cutter %d tris, total %.0f s' % (len(fa), time.time() - t0))
    return v, fa, dict(voxel=h, level=level, piece_vol_est=round(vox_vol), rest_wall_mm_p1_p5_p50=wall)
