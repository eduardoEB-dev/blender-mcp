# Fill open boundary loops with a tangent-continuous (biharmonic) patch.
# Polar ring grid from loop to centre, so outer mesh stays untouched and watertight.
import bmesh, numpy as np

def boundary_loops(bm, min_edges=3):
    seen, loops = set(), []
    for e0 in bm.edges:
        if len(e0.link_faces) != 1 or e0 in seen:
            continue
        lp, e, ok = [], e0, True
        while True:
            seen.add(e)
            l = e.link_loops[0]
            lp.append(l.vert)
            v = l.edge.other_vert(l.vert)
            nxt = [x for x in v.link_edges if len(x.link_faces) == 1 and x is not e and x.link_loops[0].vert is v]
            if len(nxt) != 1:
                ok = False
                break
            e = nxt[0]
            if e is e0:
                break
        if ok and len(lp) >= min_edges:
            loops.append(lp)
    return loops

def fill(bm, lp, edge_len):
    N = len(lp)
    B = np.array([list(v.co) for v in lp])
    per = np.linalg.norm(np.roll(B, -1, 0) - B, axis=1).sum()
    K = max(2, int(per / (2 * np.pi) / edge_len))
    cen = B.mean(0)
    rings = [lp]
    for k in range(1, K):
        t = k / K
        rings.append([bm.verts.new((1 - t) * B[i] + t * cen) for i in range(N)])
    c = bm.verts.new(cen)
    new = []
    # existing face runs lp[i] -> lp[i+1], so new faces run the other way
    for r in range(K - 1):
        a, b = rings[r], rings[r + 1]
        for i in range(N):
            j = (i + 1) % N
            new.append(bm.faces.new((a[j], a[i], b[i])))
            new.append(bm.faces.new((a[j], b[i], b[j])))
    last = rings[-1]
    for i in range(N):
        new.append(bm.faces.new((last[(i + 1) % N], last[i], c)))
    inner = [v for r in rings[1:] for v in r] + [c]
    return inner, new

def solve(inner, lp):
    # L^2 x = 0: inner free; loop + one outside ring fixed for tangent match
    idx = {v: i for i, v in enumerate(inner)}
    n = len(inner)
    outer = {}
    def oid(v):
        return outer.setdefault(v, len(outer))
    for v in lp:
        oid(v)
    for v in lp:
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in idx:
                oid(w)
    m = len(outer)
    def nb(v):
        return [e.other_vert(v) for e in v.link_edges]
    # uniform Laplacian over inner + loop rows
    rows = list(inner) + list(lp)
    gid = lambda v: idx[v] if v in idx else (n + outer[v] if v in outer else -1)
    L = np.zeros((len(rows), n + m))
    for r, v in enumerate(rows):
        ns = [w for w in nb(v) if gid(w) >= 0]
        L[r, gid(v)] = -1.0
        for w in ns:
            L[r, gid(w)] += 1.0 / len(ns)
    A = L[:, :n]
    F = L[:, n:]
    X0 = np.array([list(v.co) for v in outer])
    x = np.linalg.lstsq(A, -F @ X0, rcond=None)[0]
    for v, p in zip(inner, x):
        v.co = p.tolist()

def patch(bm, select, edge_len=0.5):
    # select(loop_points_Nx3) -> bool
    out = []
    for lp in boundary_loops(bm):
        B = np.array([list(v.co) for v in lp])
        if not select(B):
            continue
        inner, new = fill(bm, lp, edge_len)
        solve(inner, lp)
        out.append((len(lp), len(inner), len(new)))
    bm.normal_update()
    return out

def inflate(bm, inner, lift):
    # Push patch out along smoothed normals by a clamped bump: 0 height + 0 slope at its edge.
    idx = {v: i for i, v in enumerate(inner)}
    n = len(inner)
    loop = {e.other_vert(v) for v in inner for e in v.link_edges} - set(inner)
    rows = list(inner) + list(loop)
    A = np.zeros((len(rows), n))
    for r, v in enumerate(rows):
        ns = [e.other_vert(v) for e in v.link_edges]
        if v in idx:
            A[r, idx[v]] = -1.0
        for w in ns:
            if w in idx:
                A[r, idx[w]] += 1.0 / len(ns)
    phi = np.linalg.solve(A.T @ A + 1e-9 * np.eye(n), np.ones(n))
    phi = phi / phi.max()
    bm.normal_update()
    N = np.array([list(v.normal) for v in inner])
    adj = A[:n].copy()
    np.fill_diagonal(adj, 0)
    for _ in range(30):
        N = 0.5 * N + 0.5 * adj @ N / np.maximum(adj.sum(1, keepdims=True), 1e-6)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    P = np.array([list(v.co) for v in inner]) + lift * phi[:, None] * N
    for v, p in zip(inner, P):
        v.co = p.tolist()
    bm.normal_update()
    return float(lift * phi.max())

def fair_region(bm, picks, radius):
    # Refair verts near picks (surface region via mesh walk), rim stays fixed for tangent match.
    from mathutils.kdtree import KDTree
    picks = np.asarray(picks, float)
    kd = KDTree(len(bm.verts))
    bm.verts.ensure_lookup_table()
    for i, v in enumerate(bm.verts):
        kd.insert(v.co, i)
    kd.balance()
    seeds = {bm.verts[kd.find(p.tolist())[1]] for p in picks}
    near = lambda v: np.min(np.linalg.norm(picks - np.array(list(v.co)), axis=1)) < radius
    region, st = set(seeds), list(seeds)
    while st:
        v = st.pop()
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in region and near(w):
                region.add(w)
                st.append(w)
    inner = list(region)
    idx = {v: i for i, v in enumerate(inner)}
    n = len(inner)
    r1 = {e.other_vert(v) for v in inner for e in v.link_edges} - region
    r2 = {e.other_vert(v) for v in r1 for e in v.link_edges} - region - r1
    fix = list(r1) + list(r2)
    fid = {v: i for i, v in enumerate(fix)}
    rows = inner + list(r1)
    L = np.zeros((len(rows), n + len(fix)))
    for r, v in enumerate(rows):
        ns = [e.other_vert(v) for e in v.link_edges]
        L[r, idx[v] if v in idx else n + fid[v]] -= 1.0
        for w in ns:
            L[r, idx[w] if w in idx else n + fid[w]] += 1.0 / len(ns)
    x = np.linalg.lstsq(L[:, :n], -L[:, n:] @ np.array([list(v.co) for v in fix]), rcond=None)[0]
    old = np.array([list(v.co) for v in inner])
    for v, p in zip(inner, x):
        v.co = p.tolist()
    bm.normal_update()
    return n, float(np.linalg.norm(x - old, axis=1).max())

def fair_height(bm, picks, radius, band, unit=1.0, guard=None):
    # unit = mm per mesh unit: the fit smoothing is in mm, so it must run in mm.
    # guard = (centre, radius, fade) in mesh units: verts inside stay put, fading back in over fade.
    # Replace a crease: fit thin-plate surface to good surface in the band around picks,
    # move verts only along the region normal, blend to zero across the band.
    from mathutils.kdtree import KDTree
    picks = np.asarray(picks, float)
    kd = KDTree(len(bm.verts))
    bm.verts.ensure_lookup_table()
    for i, v in enumerate(bm.verts):
        kd.insert(v.co, i)
    kd.balance()
    seeds = {bm.verts[kd.find(p.tolist())[1]] for p in picks}
    dist = lambda v: np.min(np.linalg.norm(picks - np.array(list(v.co)), axis=1))
    D = {v: dist(v) for v in seeds}
    st = list(seeds)
    R = radius + band
    while st:
        v = st.pop()
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in D:
                d = dist(w)
                if d < R:
                    D[w] = d
                    st.append(w)
    vs = list(D)
    P = np.array([list(v.co) for v in vs])
    d = np.array([D[v] for v in vs])
    c = P.mean(0)
    n = np.linalg.svd(P - c)[2][2]
    if n @ np.array(list(vs[0].normal)) < 0:
        n = -n
    a = np.cross(n, [0, 0, 1.0]); a /= np.linalg.norm(a)
    b = np.cross(n, a)
    Q = P - c
    u, w, h = (Q @ a) * unit, (Q @ b) * unit, (Q @ n) * unit
    gf = np.ones(len(P))
    if guard:
        gf = np.clip((np.linalg.norm(P - np.asarray(guard[0]), axis=1) - guard[1]) / guard[2], 0, 1)
    s = np.where((d >= radius) & (gf >= 1))[0]
    if len(s) > 500:
        s = s[np.linspace(0, len(s) - 1, 500).astype(int)]
    def U(r2):
        return 0.5 * r2 * np.log(r2 + 1e-12)
    pu = np.c_[u[s], w[s]]
    K = U(((pu[:, None] - pu[None]) ** 2).sum(-1)) + 0.02 * np.eye(len(s))
    B = np.c_[np.ones(len(s)), pu]
    M = np.block([[K, B], [B.T, np.zeros((3, 3))]])
    sol = np.linalg.solve(M, np.r_[h[s], np.zeros(3)])
    q = np.c_[u, w]
    fit = U(((q[:, None] - pu[None]) ** 2).sum(-1)) @ sol[:-3] + np.c_[np.ones(len(q)), q] @ sol[-3:]
    t = np.clip((R - d) / band, 0, 1)
    wt = t * t * (3 - 2 * t)
    dh = wt * gf * (fit - h)
    new = P + dh[:, None] * n / unit
    for v, p in zip(vs, new):
        v.co = p.tolist()
    bm.normal_update()
    return len(vs), float(np.abs(dh).max())

def patch_arc(bm, start, end, via, edge_len):
    # Fill only part of a hole: boundary arc start -> end, closed by a straight chord.
    # via = a point on the arc you want, picks which of the two arcs.
    # Remaining hole keeps its edge, now running along the chord.
    best = None
    for lp in boundary_loops(bm):
        B = np.array([list(v.co) for v in lp])
        d = np.linalg.norm(B - np.asarray(start), axis=1).min()
        if best is None or d < best[0]:
            best = (d, lp, B)
    _, lp, B = best
    a = int(np.argmin(np.linalg.norm(B - np.asarray(start), axis=1)))
    b = int(np.argmin(np.linalg.norm(B - np.asarray(end), axis=1)))
    c = int(np.argmin(np.linalg.norm(B - np.asarray(via), axis=1)))
    N = len(lp)
    if (c - a) % N > (b - a) % N:
        a, b = b, a
    arc = [lp[(a + i) % N] for i in range((b - a) % N + 1)]
    inner, new = fill(bm, arc, edge_len)
    solve(inner, arc)
    bm.normal_update()
    return len(arc), len(inner), len(new)

def cyl_refit(bm, inner, rings=2, unit=1.0):
    # Lay patch onto a cylinder-like surface (curved one way, straight the other) fit to
    # the real surface around it. Its edge stays put via a smooth correction, so no overshoot.
    S = set(inner)
    front = {e.other_vert(v) for v in inner for e in v.link_edges} - S
    rim = set(front)
    seen = set(front)
    for _ in range(rings):
        front = {e.other_vert(v) for v in front for e in v.link_edges} - S - seen
        seen |= front
    pts = list(seen)
    P = np.array([list(v.co) for v in pts]) * unit
    c = P.mean(0)
    _, _, vt = np.linalg.svd(P - c)
    a, b, n = vt
    Q = P - c
    u, w, h = Q @ a, Q @ b, Q @ n
    best = None
    for deg in range(0, 180, 3):
        t_ = np.radians(deg)
        s = np.cos(t_) * u + np.sin(t_) * w
        t = -np.sin(t_) * u + np.cos(t_) * w
        A = np.c_[np.ones(len(u)), s, t, t * t]
        k = np.ones(len(u), bool)
        for _ in range(4):
            co = np.linalg.lstsq(A[k], h[k], rcond=None)[0]
            e = np.abs(A @ co - h)
            k = e < max(0.1, np.percentile(e, 85))
        rms = float(e[k].std())
        if best is None or rms < best[0]:
            best = (rms, deg, co)
    rms, deg, co = best
    t_ = np.radians(deg)
    F = lambda U, W: np.c_[np.ones(len(U)), np.cos(t_) * U + np.sin(t_) * W, -np.sin(t_) * U + np.cos(t_) * W,
                           (-np.sin(t_) * U + np.cos(t_) * W) ** 2] @ co
    # harmonic correction of the edge mismatch
    idx = {v: i for i, v in enumerate(inner)}
    N = len(inner)
    rim = list(rim)
    rid = {v: i for i, v in enumerate(rim)}
    R = np.array([list(v.co) for v in rim]) * unit - c
    dr = R @ n - F(R @ a, R @ b)
    L = np.zeros((N, N)); g = np.zeros(N)
    for v, i in idx.items():
        ns = [e.other_vert(v) for e in v.link_edges]
        L[i, i] = 1.0
        for w_ in ns:
            if w_ in idx:
                L[i, idx[w_]] -= 1.0 / len(ns)
            elif w_ in rid:
                g[i] += dr[rid[w_]] / len(ns)
    delta = np.linalg.solve(L, g)
    I = np.array([list(v.co) for v in inner]) * unit - c
    U, W, H = I @ a, I @ b, I @ n
    Hn = F(U, W) + delta
    new = (c + np.outer(U, a) + np.outer(W, b) + np.outer(Hn, n)) / unit
    for v, p in zip(inner, new):
        v.co = p.tolist()
    bm.normal_update()
    return dict(deg=deg, rms=round(rms, 3), curv=round(float(co[3]), 4), moved=round(float(np.abs(Hn - H).max()), 2),
                edge_max=round(float(np.abs(dr).max()), 2))
