# Resurface core: patch select, disk/annulus param, even CDT remesh, robust fairing, gates. Pure bpy/bmesh/numpy (no scipy).
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt


def world_bm(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.normal_update()
    return bm


def face_maxedge(f):
    return max(e.calc_length() for e in f.edges)


def by_index(it):
    return sorted(it, key=lambda x: x.index)


# ---------------- patch selection ----------------
def comps(faces):
    faces = set(faces); out = []
    for s in by_index(faces):
        if s not in faces: continue
        faces.discard(s); st = [s]; c = {s}
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g in faces:
                        faces.discard(g); c.add(g); st.append(g)
        out.append(c)
    return sorted(out, key=lambda c: (-len(c), min(f.index for f in c)))


def signed_dist_faces(bm, obj, pad):
    """signed distance (mm, <0 inside obj) of face centres near obj's bbox; dict face->d"""
    ob = world_bm(obj); t = BVHTree.FromBMesh(ob)
    co = np.array([list(v.co) for v in ob.verts]); lo = co.min(0) - pad; hi = co.max(0) + pad
    ob.free()
    out = {}
    for f in bm.faces:
        c = f.calc_center_median()
        if not (lo[0] <= c.x <= hi[0] and lo[1] <= c.y <= hi[1] and lo[2] <= c.z <= hi[2]): continue
        loc, n, i, d = t.find_nearest(c, pad)
        if loc is None: continue
        out[f] = d if (c - loc).dot(n) >= 0 else -d
    return out


def select_patch(bm, obj, spec, grow=1, max_tilt=0.0, protect=""):
    """spec: group:<vgroup> | coarse:<mm> | near:<object>:<seat_mm>:<width_mm>
    returns (patch faces, protected faces)"""
    parts = spec.split(":"); kind = parts[0]; prot = set()
    if kind == "group":
        vg = obj.vertex_groups.get(parts[1])
        if vg is None: raise RuntimeError("no vertex group " + parts[1])
        dl = bm.verts.layers.deform.active
        if dl is None: raise RuntimeError("no deform layer")
        inv = {v for v in bm.verts if vg.index in v[dl] and v[dl][vg.index] > 0.5}
        P = {f for f in bm.faces if all(v in inv for v in f.verts)}
    elif kind == "coarse":
        thr = float(parts[1])
        fine = [f for f in bm.faces if face_maxedge(f) < thr]
        F = comps(fine)[0] if fine else set()
        cs = comps([f for f in bm.faces if f not in F])
        if not cs: raise RuntimeError("nothing coarse")
        P = cs[0]
    elif kind == "near":
        mate = bpy.data.objects.get(parts[1])
        if mate is None: raise RuntimeError("no object " + parts[1])
        seat, width = float(parts[2]), float(parts[3])
        sd = signed_dist_faces(bm, mate, width + 2)
        prot = {f for f, d in sd.items() if abs(d) < seat}
        P = {f for f, d in sd.items() if d <= width and abs(d) >= seat}
        if not P: raise RuntimeError("nothing within %.2f mm of %s" % (width, parts[1]))
    elif kind == "zband":
        z0, z1 = float(parts[1]), float(parts[2])
        P = {f for f in bm.faces if z0 <= f.calc_center_median().z <= z1}
        if not P: raise RuntimeError("no faces with z in %g..%g" % (z0, z1))
    elif kind == "sphere":
        x, y, z, r = map(float, parts[1].split(","))
        c = Vector((x, y, z))
        P = {f for f in bm.faces if (f.calc_center_median() - c).length <= r}
        if not P: raise RuntimeError("no faces within %.2f mm of (%g,%g,%g)" % (r, x, y, z))
    elif kind == "seal":
        mate = bpy.data.objects.get(parts[1])
        if mate is None: raise RuntimeError("no object " + parts[1])
        width = float(parts[2])
        sd = signed_dist_faces(bm, mate, width + 2)
        P = {f for f, d in sd.items() if d <= width}
        if not P: raise RuntimeError("nothing within %.2f mm of %s" % (width, parts[1]))
        if max_tilt > 0:
            ring = [f for f, d in sd.items() if width - 3 < d <= width]
            nref = np.sum([list(f.normal * f.calc_area()) for f in ring], 0); nref /= max(np.linalg.norm(nref), 1e-12)
            ct = math.cos(math.radians(max_tilt))
            P = {f for f in P if sd[f] < 0.5 or float(np.dot(list(f.normal), nref)) >= ct}
    else:
        raise RuntimeError("bad patch spec " + spec)
    for item in [x for x in protect.split(",") if x]:
        pn, pmm = item.rsplit(":", 1); po = bpy.data.objects.get(pn)
        if po is None: raise RuntimeError("no protect object " + pn)
        sdp = signed_dist_faces(bm, po, float(pmm) + 2)
        pr = {f for f, d in sdp.items() if d < float(pmm)}
        prot = prot | pr; P = P - pr
    if not P: raise RuntimeError("empty patch")
    for _ in range(grow):
        P = P | {g for f in P for v in f.verts for g in v.link_faces if g not in prot}
    P = comps(P)[0]
    P = regularize(bm, P, prot)
    return P, prot


def _pinch_verts(P):
    cnt = {}
    for f in P:
        for e in f.edges:
            if sum(1 for g in e.link_faces if g in P) == 1:
                for v in e.verts: cnt[v] = cnt.get(v, 0) + 1
    return [v for v, c in cnt.items() if c > 2]


def regularize(bm, P, prot, it=30):
    """make the patch boundary simple: fill small enclosed islands, grow around pinch vertices
    (shrink there instead when growing would take protected faces); keep the largest component."""
    for _ in range(it):
        rest = comps([f for f in bm.faces if f not in P])
        for c in rest[1:]:
            if not (c & prot) and len(c) < max(500, 0.5 * len(P)): P = P | c
        pins = _pinch_verts(P)
        if not pins: break
        for v in by_index(pins):
            ring = set(v.link_faces)
            if ring & prot: P = P - ring
            else: P = P | ring
        P = comps(P)[0]
    return P


def boundary_loops(P):
    be = [e for f in P for e in f.edges if sum(1 for g in e.link_faces if g in P) == 1]
    be = sorted(set(be), key=lambda e: (min(v.index for v in e.verts), max(v.index for v in e.verts)))
    if not be: raise RuntimeError("patch has no boundary (closed)")
    adj = {}
    for e in be:
        a, b = e.verts
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    if any(len(x) != 2 for x in adj.values()):
        raise RuntimeError("boundary not simple (vertex with %d boundary edges)" % max(len(x) for x in adj.values()))
    adj = {k: by_index(x) for k, x in adj.items()}
    left = set(adj); loops = []
    while left:
        start = min(left, key=lambda v: v.index); loop = [start]; prev = None; cur = start
        while True:
            nx = adj[cur][0] if adj[cur][0] is not prev else adj[cur][1]
            if nx is start: break
            loop.append(nx); prev, cur = cur, nx
        left -= set(loop)
        e0 = next(e for e in be if set(e.verts) == {loop[0], loop[1]})
        f0 = next(g for g in e0.link_faces if g in P)
        fv = list(f0.verts); i = fv.index(loop[0])
        if fv[(i + 1) % len(fv)] is not loop[1]: loop = [loop[0]] + loop[1:][::-1]
        loops.append(loop)
    if len(loops) > 2: raise RuntimeError("boundary has %d loops (need 1 or 2)" % len(loops))
    plen = lambda L: sum((L[i].co - L[(i + 1) % len(L)].co).length for i in range(len(L)))
    loops.sort(key=plen, reverse=True)  # outer (longest) first
    return loops


def loop_crease(loop, deg=25.0, prot=()):
    """crease if most loop edges border protected faces (a seat), or median dihedral across the loop > deg"""
    if prot:
        np_ = 0; nt = 0
        for i in range(len(loop)):
            nb = loop[(i + 1) % len(loop)]
            e = next((e for e in loop[i].link_edges if e.other_vert(loop[i]) is nb), None)
            if e is None: continue
            nt += 1; np_ += any(f in prot for f in e.link_faces)
        if nt and np_ > nt / 2:
            return True, -1.0
    a = []
    for i in range(len(loop)):
        nb = loop[(i + 1) % len(loop)]
        e = next((e for e in loop[i].link_edges if e.other_vert(loop[i]) is nb), None)
        if e is None or len(e.link_faces) != 2: continue
        a.append(math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)))
    m = float(np.median(a)) if a else 0.0
    return m > deg, m


def smooth_crease_loop(loop, prot, iters=10):
    """Taubin-smooth a crease loop along itself and project back onto the protected (seat) surface.
    returns max move (mm)"""
    if iters <= 0 or not prot: return 0.0
    F = by_index(prot)
    tree = BVHTree.FromPolygons([v.co for f in F for v in f.verts], _tri_idx(F))
    X0 = np.array([list(v.co) for v in loop]); X = X0.copy()
    for _ in range(iters):
        for lam in (0.5, -0.53):
            X = X + lam * (0.5 * (np.roll(X, 1, 0) + np.roll(X, -1, 0)) - X)
        for i in range(len(X)):
            loc, n, k, d = tree.find_nearest(Vector(X[i]))
            if loc is not None: X[i] = list(loc)
    for v, p in zip(loop, X): v.co = Vector(p)
    return float(np.linalg.norm(X - X0, axis=1).max())


# ---------------- sparse helpers ----------------
def lap_edges(edges_idx, n):
    a = edges_idx[:, 0]; b = edges_idx[:, 1]
    deg = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
    return a, b, deg.astype(float)


def Lmul(x, a, b, deg):  # (D - A) x
    y = (deg[:, None] * x) if x.ndim == 2 else deg * x
    np.subtract.at(y, a, x[b]); np.subtract.at(y, b, x[a])
    return y


def cg(Aop, b, x0, it=4000, tol=1e-10):
    x = x0.copy(); r = b - Aop(x); p = r.copy(); rs = (r * r).sum()
    b2 = max((b * b).sum(), 1e-30)
    for _ in range(it):
        Ap = Aop(p); al = rs / max((p * Ap).sum(), 1e-30)
        x += al * p; r -= al * Ap; rn = (r * r).sum()
        if rn / b2 < tol: break
        p = r + (rn / rs) * p; rs = rn
    return x


# ---------------- parameterization (disk or annulus) ----------------
def tutte(P, loops):
    pv = by_index({v for f in P for v in f.verts}); idx = {v: i for i, v in enumerate(pv)}; n = len(pv)
    E = np.array(sorted({(min(idx[e.verts[0]], idx[e.verts[1]]), max(idx[e.verts[0]], idx[e.verts[1]]))
                         for f in P for e in f.edges}))
    a, b, deg = lap_edges(E, n)
    fixed = np.zeros(n, bool); uv = np.zeros((n, 2))
    plen = [sum((L[i].co - L[(i + 1) % len(L)].co).length for i in range(len(L))) for L in loops]
    rho = 1.0
    for li, L in enumerate(loops):
        seg = np.array([(L[i].co - L[(i + 1) % len(L)].co).length for i in range(len(L))])
        t = np.r_[0, np.cumsum(seg)[:-1]] / seg.sum() * 2 * np.pi
        if li == 0:
            r = 1.0; sgn = 1.0; t0 = 0.0
        else:
            rho = float(np.clip(plen[1] / plen[0], 0.3, 0.85)); r = rho; sgn = -1.0  # inner loop runs clockwise
            k = int(np.argmin([(v.co - loops[0][0].co).length for v in L])); t0 = t[k]  # align with outer start
        for k, v in enumerate(L):
            ang = sgn * (t[k] - t0)
            fixed[idx[v]] = True; uv[idx[v]] = (r * math.cos(ang), r * math.sin(ang))
    free = ~fixed

    def op(x):
        X = np.zeros((n, 2)); X[free] = x
        return Lmul(X, a, b, deg)[free]
    rhs = -Lmul(np.where(fixed[:, None], uv, 0), a, b, deg)[free]
    uv[free] = cg(op, rhs, np.zeros((free.sum(), 2)))
    return pv, idx, uv, rho


# ---------------- remesh ----------------
def tutte_sampler(P, pv, idx, uv):
    """returns (fn(c)->3D or None, scale mm per uv unit p99.5)"""
    tris = []
    for f in by_index(P):
        vs = [idx[v] for v in f.verts]
        for k in range(1, len(vs) - 1): tris.append((vs[0], vs[k], vs[k + 1]))
    tris = np.array(tris)
    co = np.array([list(v.co) for v in pv])
    bvh = BVHTree.FromPolygons([Vector((p[0], p[1], 0.0)) for p in uv], tris.tolist(), all_triangles=True)
    A3 = 0.5 * np.linalg.norm(np.cross(co[tris[:, 1]] - co[tris[:, 0]], co[tris[:, 2]] - co[tris[:, 0]]), axis=1)
    U = uv[tris]; Auv = 0.5 * np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0]) * (U[:, 1, 1] - U[:, 0, 1]))
    smax = np.percentile(np.sqrt(A3 / np.maximum(Auv, 1e-14)), 99.5)

    def fn(c):
        loc, nrm, fi, d = bvh.ray_cast(Vector((c[0], c[1], 1.0)), Vector((0, 0, -1)), 2.0)
        if fi is None: return None
        t = tris[fi]; p0, p1, p2 = uv[t[0]], uv[t[1]], uv[t[2]]
        m = np.array([[p1[0] - p0[0], p2[0] - p0[0]], [p1[1] - p0[1], p2[1] - p0[1]]])
        try: l1, l2 = np.linalg.solve(m, c - p0)
        except np.linalg.LinAlgError: return None
        return co[t[0]] * (1 - l1 - l2) + co[t[1]] * l1 + co[t[2]] * l2
    return fn, smax


def _arc(L):
    co = np.array([list(v.co) for v in L]); seg = np.linalg.norm(np.roll(co, -1, 0) - co, axis=1)
    s = np.r_[0, np.cumsum(seg)[:-1]]; tot = seg.sum()
    return co, s / tot, tot


def _at(co, s, q):
    """point at arc parameter q (0..1, periodic) on closed polyline co with params s"""
    q = np.mod(q, 1.0); ss = np.r_[s, 1.0]; cc = np.vstack([co, co[:1]])
    i = np.clip(np.searchsorted(ss, q, side="right") - 1, 0, len(s) - 1)
    t = ((q - ss[i]) / np.maximum(ss[i + 1] - ss[i], 1e-12))[..., None]
    return cc[i] * (1 - t) + cc[i + 1] * t


def loft_setup(P, loops):
    """annulus param from the two boundary loops only (ignores the patch's inner connectivity / tunnels).
    returns pv, idx, uv, rho, fn(c)->3D, scale"""
    A = loops[0]; B = loops[1]; B = [B[0]] + B[1:][::-1]  # same running direction as A
    ca, sa, la = _arc(A); cb, sb, lb = _arc(B)
    q = np.linspace(0, 1, 128, endpoint=False); pa = _at(ca, sa, q)
    offs = np.linspace(0, 1, 512, endpoint=False)
    cost = [np.linalg.norm(pa - _at(cb, sb, q + o), axis=1).sum() for o in offs]
    off = offs[int(np.argmin(cost))]
    w = float(np.mean(np.linalg.norm(pa - _at(cb, sb, q + off), axis=1)))
    rho = float(np.clip(1 - 2 * np.pi * w / la, 0.3, 0.95))
    pv = list(A) + list(B); idx = {v: i for i, v in enumerate(pv)}; uv = np.zeros((len(pv), 2))
    for i, v in enumerate(A): uv[idx[v]] = (math.cos(2 * np.pi * sa[i]), math.sin(2 * np.pi * sa[i]))
    for i, v in enumerate(B):
        ang = 2 * np.pi * (sb[i] - off); uv[idx[v]] = (rho * math.cos(ang), rho * math.sin(ang))
    # original patch surface for projection
    F = by_index(P)
    tree = BVHTree.FromPolygons([v.co for f in F for v in f.verts], _tri_idx(F))
    scale = max(la / (2 * np.pi), w / (1 - rho))

    def fn(c):
        r = math.hypot(c[0], c[1]); th = math.atan2(c[1], c[0]) / (2 * np.pi)
        t = (1 - r) / (1 - rho)
        if t < 0 or t > 1: return None
        X = _at(ca, sa, np.array([th]))[0] * (1 - t) + _at(cb, sb, np.array([th + off]))[0] * t
        loc, n, i, d = tree.find_nearest(Vector(X))
        return np.array(list(loc)) if loc is not None else X
    return pv, idx, uv, rho, fn, scale


def plane_setup(P, loop):
    """disk param by projecting the boundary loop onto its best-fit plane (works with tunnels inside the patch).
    sample() returns a first-guess point lifted from the plane by inverse-distance boundary heights."""
    co = np.array([list(v.co) for v in loop]); c0 = co.mean(0)
    u_, s_, vt = np.linalg.svd(co - c0); n = vt[2]
    # orient n along the outward normals just outside the patch
    out_n = np.sum([list(f.normal) for v in loop for f in v.link_faces if f not in P], 0)
    if np.dot(out_n, n) < 0: n = -n
    e1 = vt[0]; e2 = np.cross(n, e1)
    q = np.c_[(co - c0) @ e1, (co - c0) @ e2]; h = (co - c0) @ n
    # simple polygon check (no crossing segments)
    A_ = q; B_ = np.roll(q, -1, 0); m = len(q); bad = 0
    for i in range(m):
        p1, p2 = A_[i], B_[i]
        d1 = np.cross(p2 - p1, A_ - p1); d2 = np.cross(p2 - p1, B_ - p1)
        d3 = np.cross(B_ - A_, p1 - A_); d4 = np.cross(B_ - A_, p2 - A_)
        x = (d1 * d2 < 0) & (d3 * d4 < 0); x[[i, (i - 1) % m, (i + 1) % m]] = False; bad += x.sum()
    if bad: raise RuntimeError("boundary folds over when projected (%d crossings); use a smaller patch" % (bad // 2))
    R = np.hypot(q[:, 0], q[:, 1]).max() * 1.0001
    pv = list(loop); idx = {v: i for i, v in enumerate(pv)}; uv = q / R

    def fn(c):
        if not _inside_poly(np.array([c]), uv)[0]: return None
        d2 = ((uv - c) ** 2).sum(1) + 1e-12; w = 1 / d2 ** 1.5
        return c0 + R * (c[0] * e1 + c[1] * e2) + n * (w @ h) / w.sum()
    return pv, idx, uv, fn, R


def circle_setup(loop):
    """disk param from the boundary loop alone (arc length on the unit circle). First-guess interior points are
    inverse-distance blends of the boundary; only valid with a fill solve (fidelity 0), e.g. seal mode."""
    co, s_, tot = _arc(loop)
    uv = np.c_[np.cos(2 * np.pi * s_), np.sin(2 * np.pi * s_)]
    pv = list(loop); idx = {v: i for i, v in enumerate(pv)}

    def fn(c):
        if c[0] ** 2 + c[1] ** 2 >= 1: return None
        d2 = ((uv - c) ** 2).sum(1) + 1e-12; w = 1 / d2 ** 1.5
        return (w @ co) / w.sum()
    return pv, idx, uv, fn, tot / (2 * np.pi)


def remesh_points(sample, smax, loops, H, rho=1.0, seed=1):
    hs = max(H / smax / 2.2, 2 / math.sqrt(4e6))  # cap candidates at ~4M
    rng = np.random.default_rng(seed)
    g = np.arange(-1, 1 + hs, hs); GX, GY = np.meshgrid(g, g); C = np.c_[GX.ravel(), GY.ravel()]
    rr = np.hypot(C[:, 0], C[:, 1])
    C = C[(rr < 0.995) & (rr > (rho * 1.005 if rho < 1 else -1))]
    C = C + rng.uniform(-0.3 * hs, 0.3 * hs, C.shape)
    pts3 = []; ptsuv = []
    for c in C:
        X = sample(c)
        if X is None: continue
        pts3.append(X); ptsuv.append(c)
    pts3 = np.array(pts3); ptsuv = np.array(ptsuv)
    order = rng.permutation(len(pts3))
    cell = H * 0.8; grid = {}
    def key(p): return tuple((p // cell).astype(int))
    near = np.zeros(len(pts3), bool)
    for L in loops:
        bco = np.array([list(v.co) for v in L])
        for p in bco: grid.setdefault(key(p), []).append(p)
        A_ = bco; AB = np.roll(bco, -1, 0) - A_; L2 = np.maximum((AB ** 2).sum(1), 1e-12)
        for c0 in range(0, len(pts3), 500):
            Q = pts3[c0:c0 + 500]
            t = np.clip(((Q[:, None, :] - A_[None]) * AB[None]).sum(2) / L2[None], 0, 1)
            D = ((Q[:, None, :] - (A_[None] + t[..., None] * AB[None])) ** 2).sum(2).min(1)
            near[c0:c0 + 500] |= D < (0.6 * H) ** 2
    order = order[~near[order]]
    keep = []; r2 = (0.8 * H) ** 2
    for i in order:
        p = pts3[i]; k = key(p); ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                        if ((p - q) ** 2).sum() < r2: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok:
            grid.setdefault(k, []).append(p); keep.append(i)
    return ptsuv[keep], pts3[keep]


def _inside_poly(pts, poly):
    x, y = pts[:, 0][:, None], pts[:, 1][:, None]
    x1, y1 = poly[:, 0][None], poly[:, 1][None]; x2, y2 = np.roll(poly[:, 0], -1)[None], np.roll(poly[:, 1], -1)[None]
    cond = ((y1 <= y) & (y2 > y)) | ((y2 <= y) & (y1 > y))
    xi = x1 + (y - y1) * (x2 - x1) / np.where(y2 - y1 == 0, 1e-30, y2 - y1)
    return (cond & (x < xi)).sum(1) % 2 == 1


def rebuild(bm, P, loops, pv, idx, uv, nuv, n3):
    allb = [v for L in loops for v in L]; nb = len(allb)
    co2 = [Vector(uv[idx[v]]) for v in allb] + [Vector(p) for p in nuv]
    cons = []; o = 0
    for L in loops:
        cons += [(o + i, o + (i + 1) % len(L)) for i in range(len(L))]; o += len(L)
    vo, eo, fo, ovi, oei, ofi = delaunay_2d_cdt(co2, cons, [], 1, 1e-9, True)
    if len(loops) == 2:  # drop triangles inside the inner loop (hole)
        inner = np.array([uv[idx[v]] for v in loops[1]])
        cen = np.array([[sum(vo[k].x for k in f) / len(f), sum(vo[k].y for k in f) / len(f)] for f in fo])
        hole = _inside_poly(cen, inner)
        fo = [f for f, h in zip(fo, hole) if not h]
    vmap = {}; pos3 = {}
    used = {k for f in fo for k in f}
    for k in sorted(used):
        orig = [i for i in ovi[k] if i < len(co2)]
        if orig and orig[0] < nb: vmap[k] = allb[orig[0]]
        elif orig: pos3[k] = n3[orig[0] - nb]
        else: raise RuntimeError("CDT created an unmapped vertex")
    inner_v = {v for f in P for v in f.verts} - set(allb)
    bmesh.ops.delete(bm, geom=by_index(P), context='FACES_ONLY')
    for v in by_index(inner_v):
        if v.is_valid: bm.verts.remove(v)
    wire = [e for v in allb for e in v.link_edges if not e.link_faces]
    if wire: bmesh.ops.delete(bm, geom=list(set(wire)), context='EDGES')
    keep_faces = set(bm.faces)
    newverts = []
    for k in sorted(pos3):
        nv = bm.verts.new(Vector(pos3[k])); vmap[k] = nv; newverts.append(nv)
    newfaces = []; skip = [0, 0]
    for f in fo:
        vs = [vmap[k] for k in f]
        if len(set(vs)) < 3: skip[0] += 1; continue
        try: newfaces.append(bm.faces.new(vs))
        except ValueError: skip[1] += 1
    rebuild.stats = skip
    bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    nfs = set(newfaces); bad = 0; tot = 0
    for L in loops:
        for i in range(len(L)):
            a, b = L[i], L[(i + 1) % len(L)]
            e = bm.edges.get((a, b))
            if e is None: continue
            for f in e.link_faces:
                if f in nfs:
                    fv = list(f.verts); j = fv.index(a); tot += 1; bad += 0 if fv[(j + 1) % len(fv)] is b else 1
    if bad > tot / 2:
        for f in newfaces: f.normal_flip()
    inner_e = [e for e in {e for f in newfaces for e in f.edges} if len(e.link_faces) == 2 and all(g in nfs for g in e.link_faces)]
    bmesh.ops.beautify_fill(bm, faces=newfaces, edges=by_index(inner_e), use_restrict_tag=False, method='ANGLE')
    bm.faces.ensure_lookup_table()
    newfaces = [f for f in bm.faces if f not in keep_faces]
    return newverts, newfaces


def refine(bm, newverts, newfaces, lam, crease_loops=(), passes=2):
    """fair, then flip edges for better 3D angles and fair again (removes slivers after big moves)"""
    fair(bm, newverts, lam, crease_loops)
    for _ in range(passes - 1):
        nfs = set(f for f in newfaces if f.is_valid)
        ie = [e for e in {e for f in nfs for e in f.edges} if len(e.link_faces) == 2 and all(g in nfs for g in e.link_faces)]
        keep = set(bm.faces) - nfs
        bmesh.ops.beautify_fill(bm, faces=by_index(nfs), edges=by_index(ie), use_restrict_tag=False, method='ANGLE')
        bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.verts.index_update(); bm.faces.index_update(); bm.edges.index_update()
        newfaces = [f for f in bm.faces if f not in keep]
        relax(newverts, 6)
        fair(bm, newverts, lam, crease_loops)
    return newfaces


def relax(verts, iters=6, step=0.5):
    """tangential Laplacian relaxation: evens out triangles without moving the surface along its normal"""
    for _ in range(iters):
        new = []
        for v in verts:
            nb = [e.other_vert(v).co for e in v.link_edges]
            if not nb: new.append(v.co.copy()); continue
            c = sum(nb, Vector()) / len(nb); d = c - v.co; n = v.normal
            new.append(v.co + step * (d - n * d.dot(n)))
        for v, p in zip(verts, new): v.co = p


def fair(bm, newverts, lam, crease_loops=(), rings=3, robust=True, it=6000):
    """bi-Laplacian fairing of newverts with fidelity lam on a local system (free + rings).
    crease_loops: boundary loops whose outside neighbours are ignored (no slope continuity across an intentional crease).
    robust: re-weight fidelity so outliers (spikes) are not followed."""
    free_set = set(newverts)
    S = set(newverts); fr = set(newverts)
    for _ in range(rings):
        fr = {w for u in fr for e in u.link_edges for w in e.verts} - S; S |= fr
    Sl = by_index(S); li = {v: i for i, v in enumerate(Sl)}; n = len(Sl)
    cset = {v for L in crease_loops for v in L}
    patch_side = free_set | cset
    E = set()
    for v in Sl:
        for e in v.link_edges:
            a, b = e.verts
            if a not in li or b not in li: continue
            if (a in cset and b not in patch_side) or (b in cset and a not in patch_side): continue
            E.add((min(li[a], li[b]), max(li[a], li[b])))
    E = np.array(sorted(E))
    a, b, deg = lap_edges(E, n)
    X = np.array([list(v.co) for v in Sl]); T = X.copy()
    free = np.array([v in free_set for v in Sl])
    rows = free.copy(); rows[a[free[b]]] = True; rows[b[free[a]]] = True

    def L(Y): return Lmul(Y, a, b, deg)
    Xf = np.where(free[:, None], 0, X)
    Z = L(Xf); Z[~rows] = 0; base = -L(Z)[free]
    x = X[free].copy(); w = np.ones(free.sum())
    if lam <= 0: robust = False
    for rep in range(4 if robust else 1):
        def op(v, w=w):
            Y = np.zeros((n, 3)); Y[free] = v
            Z = L(Y); Z[~rows] = 0
            return L(Z)[free] + lam * w[:, None] * v
        x = cg(op, base + lam * w[:, None] * T[free], x, it=it, tol=1e-14)
        if not robust: break
        r = np.linalg.norm(x - T[free], axis=1); s = 1.4826 * np.median(r) + 1e-6
        w = np.minimum(1.0, 2.5 * s / np.maximum(r, 1e-12))
    for i, v in enumerate([v for v in Sl if v in free_set]):
        v.co = Vector(x[i])
    bm.normal_update()


# ---------------- metrics ----------------
def dihedral(e):
    return math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) if len(e.link_faces) == 2 else 0.0


def bump(verts, rings=2):
    """residual of vertex vs quadric fit of its k-ring (excl itself), in mm"""
    out = []
    for v in verts:
        S = {v}; fr = {v}
        for _ in range(rings):
            fr = {w for u in fr for e in u.link_edges for w in e.verts} - S; S |= fr
        S.discard(v)
        if len(S) < 7: continue
        nrm = np.array(list(v.normal))
        if np.linalg.norm(nrm) < 0.5: continue
        Q = np.array([list(w.co) for w in S]) - np.array(list(v.co))
        t1 = np.cross(nrm, [1, 0, 0] if abs(nrm[0]) < 0.9 else [0, 1, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(nrm, t1)
        x, y, z = Q @ t1, Q @ t2, Q @ nrm
        A = np.c_[np.ones_like(x), x, y, x * x, x * y, y * y]
        c = np.linalg.lstsq(A, z, rcond=None)[0]
        out.append(abs(c[0]))
    return np.array(out)


def pct(a, q): return float(np.percentile(a, q)) if len(a) else float("nan")


def _tri_idx(F):
    out = []; o = 0
    for f in F:
        k = len(f.verts); out.append(list(range(o, o + k))); o += k
    return out


def self_hits(bm, faces):
    """intersections between the given faces and any face near them (pairs sharing a vertex ignored)"""
    fs = by_index(set(faces))
    co = np.array([list(v.co) for f in fs for v in f.verts]); lo = co.min(0) - 2; hi = co.max(0) + 2
    near = [f for f in bm.faces if all(lo[i] <= f.calc_center_median()[i] <= hi[i] for i in range(3))]
    ta = BVHTree.FromPolygons([v.co for f in fs for v in f.verts], _tri_idx(fs))
    tb = BVHTree.FromPolygons([v.co for f in near for v in f.verts], _tri_idx(near))
    hits = set()
    for i, j in ta.overlap(tb):
        fa, fb = fs[i], near[j]
        if fa is fb or set(fa.verts) & set(fb.verts): continue
        hits.add((min(fa.index, fb.index), max(fa.index, fb.index)))
    return len(hits)


def min_angle(f):
    vs = [v.co for v in f.verts]; m = 180
    for k in range(len(vs)):
        a, b, c = vs[k - 1], vs[k], vs[(k + 1) % len(vs)]
        u, w = a - b, c - b
        if u.length < 1e-12 or w.length < 1e-12: return 0.0
        m = min(m, math.degrees(u.angle(w)))
    return m
