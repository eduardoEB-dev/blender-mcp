"""Planar part separation (prototype, Blender 5.1.2). Pure bpy/bmesh/mathutils; no saves, no deps.

Cuts ONE named mesh object with a plane into two new objects with identical, outward-facing caps.
The source object and its mesh are never modified. Only the cross-section chosen by `pick`
(plus loops nested inside it, e.g. a hollow wall) is cut; other places where the plane crosses
the mesh are left untouched.

    import plane_cut
    r = plane_cut.run(object="Character", plane={"point": [0, 0, 71], "normal": [0, 0.17, 1]},
                      pick=[0, 0, 71], names=["Head", "Body"])
    r = plane_cut.run(object="Character", plane={"points": [p1, p2, p3]})

Returns a report dict. Raises CutRefused (nothing created) for unsupported geometry.
"""
import json
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils import geometry as G

VERSION = "0.2-m3b"
CUT_MATERIAL = "Cut_Surface"


class CutRefused(RuntimeError):
    """The cut was not made; nothing was created or changed. `kind` names the reason."""

    def __init__(self, msg, kind="refused"):
        super().__init__(msg)
        self.kind = kind


def _crossings(polys, owners):
    """Pairs of crossing segments between/within 2D polylines (grid-bucketed). -> [(point, same_loop)]"""
    segs = []
    for li, P in enumerate(polys):
        for i in range(len(P)):
            segs.append((P[i - 1], P[i], li, i))
    el = sorted((a - b).length for a, b, _, _ in segs)
    h = max(el[len(el) // 2] * 2, 1e-12)
    grid = {}
    for k, (a, b, _, _) in enumerate(segs):
        for gx in range(int(min(a.x, b.x) // h), int(max(a.x, b.x) // h) + 1):
            for gy in range(int(min(a.y, b.y) // h), int(max(a.y, b.y) // h) + 1):
                grid.setdefault((gx, gy), []).append(k)
    out, seen = [], set()
    for cell in grid.values():
        for i in range(len(cell)):
            for j in range(i + 1, len(cell)):
                k1, k2 = cell[i], cell[j]
                if (k1, k2) in seen:
                    continue
                seen.add((k1, k2))
                a, b, l1, i1 = segs[k1]
                c, d, l2, i2 = segs[k2]
                if l1 == l2 and (abs(i1 - i2) <= 1 or abs(i1 - i2) == len(polys[l1]) - 1):
                    continue
                x = G.intersect_line_line_2d(a, b, c, d)
                if x is not None:
                    out.append((x, l1 == l2))
    return out


# ----------------------------------------------------------------------------- session state
class _Session:
    def __enter__(self):
        vl = bpy.context.view_layer
        a = vl.objects.active
        self.active = a.name if a else None
        self.mode = a.mode if a else "OBJECT"
        self.sel = {o.name for o in vl.objects if o.select_get()}
        if a and a.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        return self

    def __exit__(self, *exc):
        vl = bpy.context.view_layer
        try:
            if vl.objects.active and vl.objects.active.mode != "OBJECT":
                bpy.ops.object.mode_set(mode="OBJECT")
            for o in vl.objects:
                want = o.name in self.sel
                if o.select_get() != want:
                    o.select_set(want)
            a = bpy.data.objects.get(self.active) if self.active else None
            vl.objects.active = a if a and a.name in vl.objects else None
            if self.mode != "OBJECT" and vl.objects.active:
                bpy.ops.object.mode_set(mode=self.mode)
        except Exception:
            pass
        return False


# ----------------------------------------------------------------------------- helpers
def _plane(plane):
    if not isinstance(plane, dict):
        raise CutRefused("plane must be {'point':[x,y,z],'normal':[x,y,z]} or {'points':[p1,p2,p3]}")
    if "points" in plane:
        p = [Vector(x) for x in plane["points"]]
        if len(p) != 3:
            raise CutRefused("three points are required")
        n = (p[1] - p[0]).cross(p[2] - p[0])
        span = max((p[1] - p[0]).length, (p[2] - p[0]).length, (p[2] - p[1]).length)
        if n.length <= 1e-9 * max(span, 1e-12) ** 2:
            raise CutRefused("the three points are collinear or coincident")
        return (p[0] + p[1] + p[2]) / 3, n.normalized()
    co, n = Vector(plane["point"]), Vector(plane["normal"])
    if n.length < 1e-12:
        raise CutRefused("normal has zero length")
    return co, n.normalized()


def _basis(n):
    u = n.orthogonal().normalized()
    return u, n.cross(u)          # u x w = n  -> CCW in (u, w) faces +n


def _area2(a, b, c):
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def _poly_area(P):
    return 0.5 * sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(len(P)))


def _inside(pt, P):
    x, y, c = pt.x, pt.y, False
    j = len(P) - 1
    for i in range(len(P)):
        xi, yi, xj, yj = P[i].x, P[i].y, P[j].x, P[j].y
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-300)))
    return (a + ab * t - p).length


def _poly_dist(p, P):
    return min(_seg_dist(p, P[i - 1], P[i]) for i in range(len(P)))


def _stats(bm):
    return {"verts": len(bm.verts), "faces": len(bm.faces),
            "boundary_edges": sum(1 for e in bm.edges if len(e.link_faces) == 1),
            "nonmanifold_edges": sum(1 for e in bm.edges if len(e.link_faces) > 2),
            "wire_edges": sum(1 for e in bm.edges if not e.link_faces)}


def _winding_errors(bm):
    bad = 0
    for e in bm.edges:
        if len(e.link_faces) == 2:
            f1, f2 = e.link_faces
            d1 = next(l for l in f1.loops if l.edge == e).vert
            d2 = next(l for l in f2.loops if l.edge == e).vert
            bad += d1 == d2          # both faces traverse the edge the same way
    return bad


def _islands(bm):
    lab, n = {}, 0
    for f in bm.faces:
        if f in lab:
            continue
        st = [f]
        lab[f] = n
        while st:
            c = st.pop()
            for e in c.edges:
                for g in e.link_faces:
                    if g not in lab:
                        lab[g] = n
                        st.append(g)
        n += 1
    return lab, n


def _np_topology(me, M=None):
    """Boundary / non-manifold / winding counts (+ signed world volume) from mesh arrays, no Python loops."""
    nl = len(me.loops)
    lv = np.empty(nl, np.int64); me.loops.foreach_get("vertex_index", lv)
    le = np.empty(nl, np.int64); me.loops.foreach_get("edge_index", le)
    ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_total", lt)
    poly = np.repeat(np.arange(len(lt)), lt)
    pos = np.arange(nl) - ls[poly]
    nxt = ls[poly] + (pos + 1) % lt[poly]
    use = np.bincount(le, minlength=len(me.edges))
    same = np.zeros(len(me.edges), np.int64)
    np.add.at(same, le, np.where(lv < lv[nxt], 1, -1))
    out = {"verts": len(me.vertices), "faces": len(me.polygons), "boundary_edges": int((use == 1).sum()),
           "nonmanifold_edges": int((use > 2).sum()), "wire_edges": int((use == 0).sum()),
           "winding_errors": int(((use == 2) & (np.abs(same) == 2)).sum())}
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    bad = np.nonzero((use == 1) | (use > 2))[0]
    if len(bad):
        ev = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ev)
        out["_first_bad_local"] = co[ev.reshape(-1, 2)[bad[0], 0]].tolist()
    if M is not None:
        A = np.array(M); Pw = co @ A[:3, :3].T + A[:3, 3]
        me.calc_loop_triangles()
        t = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
        out["signed_volume"] = float(np.einsum("ij,ij->i", Pw[t[:, 0]], np.cross(Pw[t[:, 1]], Pw[t[:, 2]])).sum() / 6)
    return out


def _steiner_points(polys, spacing):
    """Interior grid points: even-odd inside all loops and >= 0.6*spacing from every outline. Vectorised."""
    S = np.array([(P[i - 1].x, P[i - 1].y, P[i].x, P[i].y) for P in polys for i in range(len(P))], float)
    ax, ay, bx, by = S.T
    xs = np.arange(min(ax.min(), bx.min()) + spacing / 2, max(ax.max(), bx.max()), spacing)
    ys = np.arange(min(ay.min(), by.min()) + spacing / 2, max(ay.max(), by.max()), spacing)
    cand = []
    for y in ys:
        c = (ay > y) != (by > y)
        if not c.any():
            continue
        xc = np.sort(ax[c] + (y - ay[c]) * (bx[c] - ax[c]) / (by[c] - ay[c]))
        k = len(xc) - np.searchsorted(xc, xs, side="right")      # crossings strictly right of x (same rule as _inside)
        ins = xs[k % 2 == 1]
        if len(ins):
            cand.append(np.column_stack([ins, np.full(len(ins), y)]))
    if not cand:
        return []
    Q = np.vstack(cand)
    dx, dy = bx - ax, by - ay
    L2 = np.maximum(dx * dx + dy * dy, 1e-300)
    keep = np.zeros(len(Q), bool)
    for i0 in range(0, len(Q), 256):
        q = Q[i0:i0 + 256]
        t = np.clip(((q[:, None, 0] - ax) * dx + (q[:, None, 1] - ay) * dy) / L2, 0, 1)
        d2 = (ax + t * dx - q[:, None, 0]) ** 2 + (ay + t * dy - q[:, None, 1]) ** 2
        keep[i0:i0 + 256] = d2.min(1) > (0.6 * spacing) ** 2
    return [Vector((float(x), float(y))) for x, y in Q[keep]]


def _steiner_graded(polys, h0, H):
    """Graded interior points. Nested lattices (spacing h0, 2h0, 4h0 .. H, same origin, so a coarse point is
    always a fine-lattice node); level k keeps points whose outline distance lies in its band. Outline distance
    from a KD-tree of points resampled every h0/4 along the outline (error <= h0/8)."""
    from mathutils.kdtree import KDTree
    S = np.array([(P[i - 1].x, P[i - 1].y, P[i].x, P[i].y) for P in polys for i in range(len(P))], float)
    ax, ay, bx, by = S.T
    samp = []
    for x0, y0, x1, y1 in S:
        k = max(1, int(math.ceil(math.hypot(x1 - x0, y1 - y0) / (h0 / 4))))
        t = np.arange(k) / k
        samp.append(np.column_stack([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t]))
    samp = np.vstack(samp)
    kd = KDTree(len(samp))
    for i, (x, y) in enumerate(samp):
        kd.insert((x, y, 0.0), i)
    kd.balance()
    xmin, xmax = min(ax.min(), bx.min()), max(ax.max(), bx.max())
    ymin, ymax = min(ay.min(), by.min()), max(ay.max(), by.max())
    levels = []
    h = h0
    while h < H * 0.999:
        levels.append(h)
        h *= 2
    levels.append(h)
    out = []
    start = 0.6 * h0 + h0 / 8
    for li, h in enumerate(levels):
        last = li == len(levels) - 1
        end = float("inf") if last else start + 2 * h
        nx = np.arange(0, int((xmax - xmin) / h0) + 2, int(round(h / h0)))
        ny = np.arange(0, int((ymax - ymin) / h0) + 2, int(round(h / h0)))
        xs = xmin + h0 / 2 + nx * h0
        for j in ny:
            y = ymin + h0 / 2 + j * h0
            c = (ay > y) != (by > y)
            if not c.any():
                continue
            xc = np.sort(ax[c] + (y - ay[c]) * (bx[c] - ax[c]) / (by[c] - ay[c]))
            ins = xs[(len(xc) - np.searchsorted(xc, xs, side="right")) % 2 == 1]
            for x in ins:
                d = kd.find((float(x), float(y), 0.0))[2]
                if start <= d < end:
                    out.append(Vector((float(x), float(y))))
        start = end
    return out


# ----------------------------------------------------------------------------- loop extraction
def _extract_loops(bm, cut_edges, W, u, w, co):
    """Order cut edges into closed loops. Refuse open / branched / non-manifold loops."""
    adj = {}
    for e in cut_edges:
        nf = len(e.link_faces)
        if nf != 2:
            p = W(e.verts[0].co)
            kind = "open boundary (hole in the mesh)" if nf < 2 else "non-manifold edge (3+ faces)"
            raise CutRefused(f"{kind} on the cut line near {tuple(round(c, 3) for c in p)}; "
                             "repair the mesh there (blender-mesh-repair) or move the plane",
                             "open" if nf < 2 else "nonmanifold")
        for v in e.verts:
            adj.setdefault(v, []).append(e)
    bad = [v for v, es in adj.items() if len(es) != 2]
    if bad:
        p = W(bad[0].co)
        raise CutRefused(f"cut line is open or branched at {len(bad)} vertices, e.g. "
                         f"{tuple(round(c, 3) for c in p)} (faces lying in the plane, a touching/pinched "
                         "section, or an open shell); offset the plane slightly or repair the mesh", "branched")
    loops, seen = [], set()
    for e0 in cut_edges:
        if e0 in seen:
            continue
        v0 = e0.verts[0]
        order, e, v = [v0], e0, e0.verts[1]
        seen.add(e0)
        while v != v0:
            order.append(v)
            e = adj[v][0] if adj[v][0] != e else adj[v][1]
            seen.add(e)
            v = e.other_vert(v)
        P = [Vector(((W(x.co) - co).dot(u), (W(x.co) - co).dot(w))) for x in order]
        loops.append({"verts": order, "P": P, "area": _poly_area(P)})
    return loops


# ----------------------------------------------------------------------------- cap triangulation
def _cap(sel_loops, spacing, eps, h_fine=None):
    """CDT of the selected loops + interior grid; inside = even-odd over all loops. Validates."""
    V2, E, owner = [], [], []
    for li, L in enumerate(sel_loops):
        base = len(V2)
        V2 += L["P"]
        owner += [(li, k) for k in range(len(L["P"]))]
        n = len(L["P"])
        E += [(base + k, base + (k + 1) % n) for k in range(n)]
    polys = [L["P"] for L in sel_loops]
    nb = len(V2)
    # interior Steiner grid (keeps triangles well-shaped), clear of the loops
    xs = [p.x for p in V2]
    ys = [p.y for p in V2]
    if spacing > 0:
        if h_fine and spacing > 1.5 * h_fine:
            V2 += _steiner_graded(polys, h_fine, spacing)
        else:
            V2 += _steiner_points(polys, spacing)
    res = G.delaunay_2d_cdt(V2, E, [], 0, eps, True)
    vo, fo, vorig = res[0], res[2], res[3]
    if len(vo) != len(V2) or any(len(o) != 1 for o in vorig):
        xs_ = _crossings(polys, None)
        same = sum(1 for _, s_ in xs_ if s_)
        where = [tuple(round(c, 3) for c in x) for x, _ in xs_[:4]]
        if same and same == len(xs_):
            msg = (f"the outline crosses itself at {same} points (plane coords {where}): the mesh surface folds or "
                   "self-intersects where the plane cuts it, so no watertight cap can match it")
        elif xs_:
            msg = (f"outlines of different shells cross at {len(xs_) - same} points (plane coords {where}): intersecting "
                   "shells inside the cross-section")
        else:
            msg = "outline vertices coincide or touch (degenerate cross-section)"
        raise CutRefused(msg + "; repair the surface locally or move the plane", "outline_crossing")
    m = [o[0] for o in vorig]                       # output vert -> input vert
    # topological inside/outside: flood fill across non-constraint edges; parity flips across constraints;
    # the region touching the convex hull (non-constraint hull edges) is outside. No point-in-polygon on slivers.
    T = [tuple(m[i] for i in f) for f in fo]
    cons = {(min(a, b), max(a, b)) for a, b in E}
    e2t = {}
    for ti, (a, b, c) in enumerate(T):
        for x, y in ((a, b), (b, c), (c, a)):
            e2t.setdefault((min(x, y), max(x, y)), []).append(ti)
    region = [-1] * len(T)
    nreg = 0
    for t0 in range(len(T)):
        if region[t0] >= 0:
            continue
        stack = [t0]
        region[t0] = nreg
        while stack:
            t = stack.pop()
            a, b, c = T[t]
            for x, y in ((a, b), (b, c), (c, a)):
                k = (min(x, y), max(x, y))
                if k in cons:
                    continue
                for t2 in e2t[k]:
                    if region[t2] < 0:
                        region[t2] = nreg
                        stack.append(t2)
        nreg += 1
    radj = {}
    depth = {}
    for k, ts in e2t.items():
        if len(ts) == 1:            # convex-hull edge: outside beyond it
            r_ = region[ts[0]]
            d_ = 1 if k in cons else 0
            if depth.setdefault(r_, d_) != d_:
                raise CutRefused("cap regions are inconsistent at the outline hull", "outline_crossing")
        if k in cons and len(ts) == 2:
            r1, r2 = region[ts[0]], region[ts[1]]
            radj.setdefault(r1, set()).add(r2)
            radj.setdefault(r2, set()).add(r1)
    queue = list(depth)
    while queue:
        r_ = queue.pop(0)
        for r2 in radj.get(r_, ()):
            if r2 not in depth:
                depth[r2] = depth[r_] + 1
                queue.append(r2)
            elif (depth[r2] - depth[r_]) % 2 == 0:
                raise CutRefused("cap regions are inconsistent (outline parity conflict)", "outline_crossing")
    tris = []
    for ti, (a, b, c) in enumerate(T):
        if depth.get(region[ti], 0) % 2 == 1:
            if _area2(V2[a], V2[b], V2[c]) < 0:
                b, c = c, b
            tris.append((a, b, c))
    # ---- validation (never trust closed boundary edges alone)
    areas = [_area2(V2[a], V2[b], V2[c]) / 2 for a, b, c in tris]
    expect = sum(abs(L["area"]) * (1 if sum(_inside(L["P"][0], P) for P in polys if P is not L["P"]) % 2 == 0 else -1)
                 for L in sel_loops)
    edge_use = {}
    for a, b, c in tris:
        for x, y in ((a, b), (b, c), (c, a)):
            k = (min(x, y), max(x, y))
            edge_use[k] = edge_use.get(k, 0) + 1
    loop_edges = {(min(a, b), max(a, b)) for a, b in E}
    angles = []
    for a, b, c in tris:
        pa, pb, pc = V2[a], V2[b], V2[c]
        for p, q, r in ((pa, pb, pc), (pb, pc, pa), (pc, pa, pb)):
            v1, v2 = q - p, r - p
            if v1.length > 0 and v2.length > 0:
                angles.append(math.degrees(v1.angle(v2)))
    report = {"triangles": len(tris), "steiner_points": len(V2) - nb,
              "area": round(sum(areas), 9), "expected_area": round(expect, 9),
              "min_area": min(areas) if areas else 0,
              "folded_or_flipped": sum(1 for a in areas if a <= 0),
              "loop_edges_used_once": all(edge_use.get(k, 0) == 1 for k in loop_edges),
              "interior_edges_used_twice": all(v == 2 for k, v in edge_use.items() if k not in loop_edges),
              "min_angle_deg": round(min(angles), 2) if angles else None,
              "p5_angle_deg": round(sorted(angles)[len(angles) // 20], 2) if angles else None}
    ok = (report["folded_or_flipped"] == 0 and report["loop_edges_used_once"] and report["interior_edges_used_twice"]
          and abs(report["area"] - expect) <= 1e-6 * max(abs(expect), 1e-12) + 1e-12
          and report["min_area"] > 1e-12 * max(abs(expect), 1e-12))
    if not ok:
        raise CutRefused(f"cap triangulation failed validation: {report}")
    return V2, nb, owner, tris, report


# ----------------------------------------------------------------------------- perimeter roughness
def _roughness(loop, src_bm_world_faces, spacing):
    """Outline jaggedness of one loop (2D) relative to an arc-length moving average."""
    P = loop["P"]
    n = len(P)
    seg = [(P[(i + 1) % n] - P[i]).length for i in range(n)]
    L = sum(seg)
    s = [0.0]
    for x in seg[:-1]:
        s.append(s[-1] + x)
    win = max(L * 0.04, 3 * spacing)   # smoothing window: 4% of perimeter
    dev = []
    for i in range(n):
        acc, cnt = Vector(P[i]), 1
        for step in (1, -1):
            k, walked = i, 0.0
            while True:
                j = (k + step) % n
                walked += seg[k] if step == 1 else seg[j]
                if walked > win / 2 or j == i:
                    break
                acc += P[j]
                cnt += 1
                k = j
        dev.append((P[i] - acc / cnt).length)
    sm = sorted(dev)
    r_eq = L / (2 * math.pi)
    # high-frequency content: resample at uniform arc length, RMS second difference vs. a circle's (s^2 / r)
    N = 128
    step = L / N
    pts, k, acc_s = [], 0, 0.0
    for i in range(N):
        target = i * step
        while k < n - 1 and acc_s + seg[k] < target:
            acc_s += seg[k]
            k += 1
        t = (target - acc_s) / seg[k] if seg[k] > 0 else 0.0
        pts.append(P[k].lerp(P[(k + 1) % n], min(max(t, 0.0), 1.0)))
    lap = [(pts[i - 1] - pts[i] * 2 + pts[(i + 1) % N]).length for i in range(N)]
    hf = math.sqrt(sum(x * x for x in lap) / N) / (step * step / max(r_eq, 1e-12))
    turn = []
    for i in range(N):
        a1 = pts[i] - pts[i - 1]
        a2 = pts[(i + 1) % N] - pts[i]
        turn.append(a1.x * a2.y - a1.y * a2.x)
    sign_changes = sum(1 for i in range(N) if (turn[i] > 0) != (turn[i - 1] > 0)) / N
    return {"perimeter": round(L, 4), "vertices": n, "jag_max": round(sm[-1], 4),
            "jag_p95": round(sm[int(0.95 * (n - 1))], 4), "jag_mean": round(sum(dev) / n, 4),
            "jag_p95_rel_radius": round(sm[int(0.95 * (n - 1))] / max(r_eq, 1e-12), 4),
            "smoothing_window": round(win, 4), "assessed": n >= 12,
            "hf_ratio": round(hf, 2), "curvature_sign_changes": round(sign_changes, 3)}


def _surface_noise(bm, W, co, n, band):
    """Mean dihedral angle of edges within `band` of the plane vs. the rest of the shell (world)."""
    near, far = [], []
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        d = abs((W((e.verts[0].co + e.verts[1].co) / 2) - co).dot(n))
        a = e.calc_face_angle(0)
        (near if d <= band else far).append(a)
    f = lambda xs: round(math.degrees(sum(xs) / len(xs)), 3) if xs else None  # noqa: E731
    return {"band": round(band, 4), "dihedral_mean_near_deg": f(near), "dihedral_mean_elsewhere_deg": f(far)}


# ----------------------------------------------------------------------------- analysis
def _analyze(bm0, M, co, n, pick, diag, steiner, ambiguity_ratio, report, cap_points=8000, snap=None):
    """Find, select and cap the cross-section at plane (co, n). Raises CutRefused. Does not modify bm0."""
    W = lambda v: M @ v  # noqa: E731
    u, w = _basis(n)
    Mi = M.inverted()
    n_lu = M.to_3x3().transposed() @ n
    co_l = Mi @ co
    eps_w = snap if snap else 1e-7 * diag          # verts closer than this to the plane count as ON it (no new micro-edge)
    dist_l = eps_w / max(n_lu.length, 1e-300)
    sd = {v: (W(v.co) - co).dot(n) for v in bm0.verts}
    coplanar = [f for f in bm0.faces if all(abs(sd[v]) <= eps_w for v in f.verts)]
    if coplanar:
        raise CutRefused(f"{len(coplanar)} faces lie in the cut plane (e.g. near "
                         f"{tuple(round(c, 3) for c in W(coplanar[0].calc_center_median()))}); offset the plane slightly")
    cross = [f for f in bm0.faces if min(sd[v] for v in f.verts) < -eps_w and max(sd[v] for v in f.verts) > eps_w
             or (any(abs(sd[v]) <= eps_w for v in f.verts) and (min(sd[v] for v in f.verts) < -eps_w or max(sd[v] for v in f.verts) > eps_w))]
    if not cross:
        raise CutRefused("the plane does not cross the object")
    snapped = {v for f in cross for v in f.verts if 0 < abs(sd[v]) <= eps_w}
    report["snap"] = {"tolerance": eps_w, "vertices_treated_on_plane": len(snapped),
                      "max_off_plane": max((abs(sd[v]) for v in snapped), default=0.0)}
    # ---- pass 1: analysis copy, bisect every crossing face, read all loops
    bm1 = bm0.copy()
    bm1.faces.ensure_lookup_table()
    geom = list({x for i in (f.index for f in cross) for f2 in (bm1.faces[i],) for x in (f2, *f2.edges, *f2.verts)})
    first_err = CutRefused("no usable cross-section at the pick")
    r1 = bmesh.ops.bisect_plane(bm1, geom=geom, dist=dist_l, plane_co=co_l, plane_no=n_lu.normalized())
    cut1 = [e for e in r1["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    try:
        loops1 = _extract_loops(bm1, cut1, W, u, w, co)
    except CutRefused as e:
        # an unusable loop anywhere is only fatal if it is the one we cut; find loops leniently
        loops1 = None
        first_err = e
    if loops1 is None:
        # lenient pass: keep only well-formed loops, remember the bad region
        adj = {}
        for e in cut1:
            for v in e.verts:
                adj.setdefault(v, []).append(e)
        good_edges = []
        comp_seen = set()
        for e0 in cut1:
            if e0 in comp_seen:
                continue
            comp, st = [], [e0]
            comp_seen.add(e0)
            while st:
                x = st.pop()
                comp.append(x)
                for v in x.verts:
                    for y in adj[v]:
                        if y not in comp_seen:
                            comp_seen.add(y)
                            st.append(y)
            ok = all(len(adj[v]) == 2 for x in comp for v in x.verts) and all(len(x.link_faces) == 2 for x in comp)
            if ok:
                good_edges += comp
            else:
                pts = [Vector(((W(v.co) - co).dot(u), (W(v.co) - co).dot(w))) for x in comp for v in x.verts]
                report.setdefault("_bad_components", []).append(pts)
        loops1 = _extract_loops(bm1, good_edges, W, u, w, co) if good_edges else []
    isl0, _ = _islands(bm0)
    bm0.faces.ensure_lookup_table()
    M3it = M.to_3x3().inverted().transposed()
    for L in loops1:
        L["orig"] = {f[bm1.faces.layers.int["pc_orig"]] for v in L["verts"] for e in v.link_edges for f in e.link_faces}
        L["islands"] = {isl0[bm0.faces[i]] for i in L["orig"]}
        # material side: surface normals (projected into the plane) point away from the material
        acc, P, vs = 0.0, L["P"], L["verts"]
        sgn = 1.0 if L["area"] > 0 else -1.0
        for i in range(len(vs)):
            a, b = vs[i], vs[(i + 1) % len(vs)]
            e = next((x for x in a.link_edges if x.other_vert(a) is b), None)
            if e is None:
                continue
            f = max(e.link_faces, key=lambda q: (W(q.calc_center_median()) - co).dot(n))
            nw = (M3it @ f.normal)
            d = P[(i + 1) % len(P)] - P[i]
            out = Vector((d.y, -d.x)) * sgn
            acc += Vector((nw.dot(u), nw.dot(w))).dot(out)
        L["solid"] = acc > 0
    # ---- choose the cross-section: top-level loop containing the pick, else nearest (unambiguous)
    pk = Vector(((pick - co).dot(u), (pick - co).dot(w)))
    for L in loops1:
        L["parents"] = [M2 for M2 in loops1 if M2 is not L and _inside(L["P"][0], M2["P"])]
    top = [L for L in loops1 if not L["parents"]]
    bad = report.pop("_bad_components", [])
    cand = [L for L in top if _inside(pk, L["P"])]
    if cand:
        prim = cand[0]
        how = "pick inside outline"
    else:
        if not top:
            raise first_err
        ds = sorted(((_poly_dist(pk, L["P"]), i) for i, L in enumerate(top)))
        if len(ds) > 1 and ds[1][0] < ambiguity_ratio * ds[0][0]:
            raise CutRefused(f"ambiguous: pick is outside every cross-section and {ds[0][0]:.3g} / {ds[1][0]:.3g} "
                             "from the two nearest; move the pick inside the intended section")
        prim = top[ds[0][1]]
        how = f"nearest outline ({ds[0][0]:.3g} from pick)"
    # broken component near/inside the chosen section -> refuse
    d_prim = 0.0 if _inside(pk, prim["P"]) else _poly_dist(pk, prim["P"])
    ext = max((prim["P"][i] - prim["P"][j]).length for i, j in ((0, len(prim["P"]) // 2),)) or diag * 0.01
    for pts in bad:
        d_bad = min((p - pk).length for p in pts)
        if any(_inside(p, prim["P"]) for p in pts) or d_bad <= max(d_prim * ambiguity_ratio, ext):
            raise first_err
    sel = [prim] + [L for L in loops1 if prim in L["parents"]]
    for L in sel:
        depth = sum(1 for M2 in sel if M2 is not L and M2 in L["parents"])
        if L["solid"] != (depth % 2 == 0):
            if L is not prim and L["islands"] & prim["islands"]:
                raise CutRefused("the surface folds back across the plane inside the chosen section (same shell: "
                                 "self-intersecting or spiky surface at the cut); repair locally or move the plane",
                                 "outline_crossing")
            if L is prim:
                raise CutRefused("the chosen cross-section surface faces inward (inverted normals, or the pick is "
                                 "in a hollow); recalculate normals or move the pick", "inverted_normals")
            raise CutRefused("a solid shell is nested inside another solid at the cut (overlapping shells, e.g. a "
                             "collar, hair or clothing shell around the part); join/repair the shells or cut elsewhere",
                             "overlapping_solids")
    others = [L for L in loops1 if L not in sel]
    report["sections"] = {"loops_total": len(loops1), "selected_loops": len(sel), "how": how,
                          "uncut_crossings": len(others),
                          "broken_crossings_elsewhere": len(bad)}
    # intersecting shell test: CDT of selected + each overlapping other loop
    lo = Vector((min(p.x for p in prim["P"]), min(p.y for p in prim["P"])))
    hi = Vector((max(p.x for p in prim["P"]), max(p.y for p in prim["P"])))
    for L in others:
        if any(lo.x <= p.x <= hi.x and lo.y <= p.y <= hi.y for p in L["P"]) or any(_inside(p, L["P"]) for p in prim["P"][:1]):
            Vt = prim["P"] + L["P"]
            k = len(prim["P"])
            Et = [(i, (i + 1) % k) for i in range(k)] + [(k + i, k + (i + 1) % len(L["P"])) for i in range(len(L["P"]))]
            rr = G.delaunay_2d_cdt(Vt, Et, [], 0, 1e-12 * diag, True)
            if len(rr[0]) != len(Vt):
                if L["islands"] & prim["islands"]:
                    raise CutRefused("the surface folds back across the plane next to the chosen section (same shell: "
                                     "self-intersecting or spiky surface at the cut); repair locally or move the plane",
                                     "outline_crossing")
                raise CutRefused("another shell crosses the plane inside or through the chosen cross-section "
                                 "(intersecting shells); it would protrude into the other part. Join/repair the "
                                 "shells or move the plane", "intersecting_shells")
    spacing = 0.0
    h_fine = None
    if steiner:
        el = sorted((L["P"][i] - L["P"][i - 1]).length for L in sel for i in range(len(L["P"])))
        spacing = el[len(el) // 2] * 1.5
        h_fine = spacing
        area_ = abs(prim["area"]) - sum(abs(L["area"]) for L in sel if L is not prim)
        if cap_points and area_ > 0:
            spacing = max(spacing, math.sqrt(area_ / cap_points))   # bound the interior point count
    V2, nb, owner, tris, capr = _cap(sel, spacing, 1e-12 * diag, h_fine)
    capr["spacing"] = spacing
    capr["spacing_near_outline"] = h_fine
    report["cap"] = capr
    for L in sel:
        L.pop("verts", None)
    bm1.free()
    return {"sel": sel, "V2": V2, "nb": nb, "tris": tris, "spacing": spacing, "co": co, "co_l": co_l,
            "n_lu": n_lu, "dist_l": dist_l, "eps_w": eps_w, "u": u, "w": w}


# ----------------------------------------------------------------------------- main
def _clean_offsets(bm0, M, co0, n, pick, diag, steiner, ambiguity_ratio, limit=0.01, cap_points=8000, snap=None):
    """Report-only search: small plane offsets (fraction of model size) that give a valid section."""
    found = []
    for f in (0.0005, 0.001, 0.002, 0.004, 0.007, 0.01):
        if f > limit:
            break
        for sgn in (1, -1):
            off = sgn * f * diag
            try:
                _analyze(bm0, M, co0 + n * off, n, pick, diag, steiner, ambiguity_ratio, {"warnings": []}, cap_points, snap)
                found.append(round(off, 4))
            except CutRefused:
                pass
        if len(found) >= 3:
            break
    return found


def run(object=None, plane=None, pick=None, names=None, collection=None, hide_source=False,
        require_closed=True, steiner=True, ambiguity_ratio=1.5, nudge_max=0.0,
        cap_points=8000, snap_rel=2e-5, cap_material=True):  # noqa: A002
    import time as _t
    _t0 = _t.time()
    timing = {}
    if not object or not isinstance(object, str):
        raise CutRefused("an explicit target object name is required (object='Name')")
    src = bpy.data.objects.get(object)
    if src is None:
        raise CutRefused(f"object not found: {object!r}")
    if src.type != "MESH":
        raise CutRefused(f"{object!r} is a {src.type}, not a mesh")
    if src.library or src.data.library:
        raise CutRefused("linked (library) data cannot be cut")
    co, n = _plane(plane)
    co0 = co.copy()
    M = src.matrix_world.copy()
    if abs(M.to_3x3().determinant()) < 1e-18:
        raise CutRefused("object transform is singular (zero scale on an axis)")
    names = list(names or [f"{src.name}_A", f"{src.name}_B"])
    if len(names) != 2 or names[0] == names[1]:
        raise CutRefused("names must be two different names: [positive side, negative side]")
    taken = [x for x in names if x in bpy.data.objects]
    if taken:
        raise CutRefused(f"output names already exist: {taken}; choose other names")
    pick = Vector(pick) if pick is not None else co.copy()
    Mi = M.inverted()
    n_lu = M.to_3x3().transposed() @ n            # local plane normal (unnormalised): world dist = (v-co_l).n_lu
    co_l = Mi @ co
    W = lambda v: M @ v                          # noqa: E731
    u, w = _basis(n)

    with _Session():
        dg = bpy.context.evaluated_depsgraph_get()
        ev = src.evaluated_get(dg)
        tmp_me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        try:
            # ---- cheap input checks first (numpy): refuse before any expensive work
            st0 = _np_topology(tmp_me)
            where = st0.pop("_first_bad_local", None)
            where = tuple(round(c, 4) for c in (M @ Vector(where))) if where else None
            if require_closed and (st0["boundary_edges"] or st0["nonmanifold_edges"]):
                raise CutRefused(f"input mesh already has {st0['boundary_edges']} open and {st0['nonmanifold_edges']} "
                                 f"non-manifold edges (pre-existing, e.g. near {where}); parts could not be watertight. "
                                 "Repair locally first, or pass require_closed=False", "input_open")
            if st0["winding_errors"]:
                raise CutRefused(f"input mesh already has {st0['winding_errors']} inconsistent-winding edges (pre-existing "
                                 "flipped faces); the parts would fail the winding self-check. Fix the face winding "
                                 "locally first", "input_winding")
            timing["input_checks"] = round(_t.time() - _t0, 2)
            bm0 = bmesh.new()
            bm0.from_mesh(tmp_me)
        finally:
            bpy.data.meshes.remove(tmp_me)
        report = {"version": VERSION, "object": src.name, "modifiers_baked": [m.name for m in src.modifiers],
                  "plane": {"point": list(co), "normal": list(n)}, "pick": list(pick), "warnings": []}
        bb = [W(v.co) for v in bm0.verts]
        diag = (Vector([max(p[i] for p in bb) for i in range(3)]) - Vector([min(p[i] for p in bb) for i in range(3)])).length
        eps_w = 1e-7 * diag
        dist_l = eps_w / max(n_lu.length, 1e-300)
        report["input"] = st0
        snap = snap_rel * diag if snap_rel else None
        report["params"] = {"cap_points": cap_points, "snap_rel": snap_rel, "snap_abs": snap, "steiner": steiner,
                            "require_closed": require_closed, "nudge_max": nudge_max, "cap_material": cap_material}
        bm0.faces.index_update()
        lay = bm0.faces.layers.int.new("pc_orig")
        for f in bm0.faces:
            f[lay] = f.index
        offsets = [0.0]
        if nudge_max > 0:
            step = nudge_max / 6
            offsets += [k * step * sgn for k in range(1, 7) for sgn in (1, -1)]
        A, tried = None, []
        for off in offsets:
            rep_try = {"warnings": []}
            try:
                A = _analyze(bm0, M, co0 + n * off, n, pick, diag, steiner, ambiguity_ratio, rep_try, cap_points, snap)
                report.update({k: v for k, v in rep_try.items() if k != "warnings"})
                report["warnings"] += rep_try["warnings"]
                if off:
                    report["warnings"].append(f"plane nudged by {off:+.4g} along its normal (nudge_max={nudge_max})")
                report["plane_offset"] = off
                break
            except CutRefused as e:
                tried.append((off, e))
        if A is None:
            first = tried[0][1]
            sugg = _clean_offsets(bm0, M, co0, n, pick, diag, steiner, ambiguity_ratio, cap_points=cap_points, snap=snap) if first.kind in ("outline_crossing", "branched") else []
            if sugg:
                first.args = (first.args[0] + f" | nearby clean plane offsets along the normal: {sugg} (pass nudge_max to allow)",)
            raise first
        timing["analysis_and_cap"] = round(_t.time() - _t0, 2)
        co, co_l, n_lu, dist_l, eps_w = A["co"], A["co_l"], A["n_lu"], A["dist_l"], A["eps_w"]
        sel, V2, nb, tris, spacing = A["sel"], A["V2"], A["nb"], A["tris"], A["spacing"]
        report["plane"]["point"] = list(co)
        # ---- pass 2: real cut on a fresh copy, only the selected sections' faces
        sel_orig = set().union(*(L["orig"] for L in sel))
        bm2 = bm0.copy()
        bm2.faces.ensure_lookup_table()
        lay2 = bm2.faces.layers.int["pc_orig"]
        g2 = list({x for f in bm2.faces if f[lay2] in sel_orig for x in (f, *f.edges, *f.verts)})
        r2 = bmesh.ops.bisect_plane(bm2, geom=g2, dist=dist_l, plane_co=co_l, plane_no=n_lu.normalized())
        cut2 = [e for e in r2["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        loops2 = _extract_loops(bm2, cut2, W, u, w, co)
        # match pass-2 loops to selected pass-1 loops by 2D vertex positions
        from mathutils.kdtree import KDTree
        flat = [(v, p) for L in loops2 for v, p in zip(L["verts"], L["P"])]
        kd = KDTree(len(flat))
        for i, (v, p) in enumerate(flat):
            kd.insert((p.x, p.y, 0.0), i)
        kd.balance()
        bverts, used = [], set()
        for p in V2[:nb]:
            hit = kd.find((p.x, p.y, 0.0))
            if hit[0] is None or hit[2] > 100 * eps_w or hit[1] in used:
                raise CutRefused("internal: cut pass mismatch (degenerate geometry at the plane)")
            used.add(hit[1])
            bverts.append(flat[hit[1]][0])
        if len(loops2) != len(sel):
            raise CutRefused(f"internal: expected {len(sel)} cut loops, got {len(loops2)}")
        cutset = set(cut2)
        # ---- separate by flood fill across non-cut edges
        lab = {}
        nreg = 0
        for f in bm2.faces:
            if f in lab:
                continue
            st = [f]
            lab[f] = nreg
            while st:
                c = st.pop()
                for e in c.edges:
                    if e in cutset:
                        continue
                    for g in e.link_faces:
                        if g not in lab:
                            lab[g] = nreg
                            st.append(g)
            nreg += 1
        side = {}
        for e in cut2:
            for f in e.link_faces:
                s = 1 if (W(f.calc_center_median()) - co).dot(n) > 0 else -1
                if side.setdefault(lab[f], s) != s:
                    raise CutRefused("the chosen cross-section does not separate the part (the two sides are still "
                                     "connected elsewhere, e.g. an arm touching the head or a handle); cut the other "
                                     "connection first or choose another plane")
        # regions not touching the cut: whole islands -> side by area-weighted centroid; warn if they cross
        extra = {}
        for f, r_ in lab.items():
            if r_ in side:
                continue
            a = f.calc_area()
            d = (W(f.calc_center_median()) - co).dot(n)
            acc = extra.setdefault(r_, [0.0, 0.0, 0.0])
            acc[0] += a * d
            acc[1] += a * (d > 0)
            acc[2] += a * (d < 0)
        for r_, (m_, pos, neg) in extra.items():
            side[r_] = 1 if m_ > 0 else -1
            if min(pos, neg) > 0.01 * (pos + neg):
                report["warnings"].append(f"an uncut shell crosses the plane away from the cut (region {r_}); "
                                          f"kept whole on the {'positive' if m_ > 0 else 'negative'} side")
        report["regions"] = nreg
        # ---- closed-input policy for the shells being cut
        cut_shells = {lab[f] for e in cut2 for f in e.link_faces}
        st_in = report["input"]          # enforced up front (numpy); every face ends up in one of the parts
        if require_closed and (st_in["boundary_edges"] or st_in["nonmanifold_edges"]):
            # only the regions that will form the parts matter, but any open edge in them breaks watertightness
            bad_e = [e for e in bm2.edges if len(e.link_faces) != 2 and e.link_faces and lab[e.link_faces[0]] in set(side)]
            if bad_e:
                p = W(bad_e[0].verts[0].co)
                raise CutRefused(f"the mesh has {st_in['boundary_edges']} open and {st_in['nonmanifold_edges']} non-manifold "
                                 f"edges (e.g. near {tuple(round(c, 3) for c in p)}); parts would not be watertight. "
                                 "Repair first, or pass require_closed=False to cut anyway (parts reported open)")
        # ---- build the two parts on copies
        bm2.verts.index_update()
        bm2.faces.index_update()
        bidx = [v.index for v in bverts]
        outs, part_reports = [], []
        for s, nm in ((1, names[0]), (-1, names[1])):
            b = bm2.copy()
            b.faces.ensure_lookup_table()
            b.verts.ensure_lookup_table()
            cap_v = [b.verts[i] for i in bidx]
            if any((M @ cv.co - M @ bv.co).length > 0 for cv, bv in zip(cap_v, bverts)):
                raise CutRefused("internal: copy index alignment failed")
            kill = [b.faces[f.index] for f in bm2.faces if side[lab[f]] != s]
            bmesh.ops.delete(b, geom=kill, context="FACES")
            for p in V2[nb:]:
                cap_v.append(b.verts.new(Mi @ (co + u * p.x + w * p.y)))
            made = []
            cap_slot = max(len(src.data.materials), 1) if cap_material else None   # empty slot 0 kept if source has none
            for a_, b_, c_ in tris:
                tri = (cap_v[a_], cap_v[b_], cap_v[c_]) if s < 0 else (cap_v[a_], cap_v[c_], cap_v[b_])
                made.append(b.faces.new(tri))   # s>0: normal -n (outward for the + part)
                if cap_slot is not None:
                    made[-1].material_index = cap_slot
            loose = [v for v in b.verts if not v.link_faces]
            if loose:
                bmesh.ops.delete(b, geom=loose, context="VERTS")
            b.faces.layers.int.remove(b.faces.layers.int["pc_orig"])
            me = bpy.data.meshes.new(nm)
            b.to_mesh(me)
            b.free()
            pr = _np_topology(me, M)
            pr.pop("_first_bad_local", None)
            pr["cap_faces"] = len(made)
            for mat in src.data.materials:
                me.materials.append(mat)
            if cap_slot is not None:
                while len(me.materials) < cap_slot:
                    me.materials.append(None)
                cm = bpy.data.materials.get(CUT_MATERIAL)
                if cm is None:
                    cm = bpy.data.materials.new(CUT_MATERIAL)
                    cm.diffuse_color = (0.85, 0.25, 0.55, 1.0)
                    try:
                        bsdf = next((nd for nd in cm.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None) if cm.node_tree else None
                        if bsdf is not None:
                            bsdf.inputs["Base Color"].default_value = (0.85, 0.25, 0.55, 1.0)
                    except Exception:
                        pass
                me.materials.append(cm)
                pr["cap_material_slot"] = cap_slot
            ob = bpy.data.objects.new(nm, me)
            outs.append(ob)
            part_reports.append((nm, pr))
        # ---- self-check before anything is linked (rollback = delete the unlinked meshes/objects)
        timing["cut_and_parts"] = round(_t.time() - _t0, 2)
        bsrc = bm0.copy()
        bsrc.transform(M)
        v_src = bsrc.calc_volume(signed=True)
        bsrc.free()
        problems = []
        for nm, pr in part_reports:
            if require_closed and (pr["boundary_edges"] or pr["nonmanifold_edges"]):
                problems.append(f"{nm}: {pr['boundary_edges']} open / {pr['nonmanifold_edges']} non-manifold edges")
            if pr["winding_errors"]:
                problems.append(f"{nm}: {pr['winding_errors']} winding errors")
        src_closed = report["input"]["boundary_edges"] == 0 and report["input"]["nonmanifold_edges"] == 0
        psum = sum(pr["signed_volume"] for _, pr in part_reports)
        vol_err = (psum - v_src) / abs(v_src) if v_src else None
        report["volume_check"] = {"source": v_src, "parts_sum": psum, "relative_error": vol_err,
                                  "meaningful": src_closed}
        if src_closed and vol_err is not None and abs(vol_err) > 1e-6:
            problems.append(f"volume not conserved (relative error {vol_err:.2e})")
        if problems:
            for ob in outs:
                me = ob.data
                bpy.data.objects.remove(ob)
                bpy.data.meshes.remove(me)
            raise CutRefused("output self-check failed, nothing kept: " + "; ".join(problems), "self_check")
        # ---- outputs into their own collection; source untouched
        cname = collection or f"CUT_{src.name}"
        col = bpy.data.collections.get(cname)
        if col is None:
            col = bpy.data.collections.new(cname)
            parent = src.users_collection[0] if src.users_collection else bpy.context.scene.collection
            parent.children.link(col)
        cut_def = json.dumps({"version": VERSION, "source": src.name, "plane": report["plane"], "pick": report["pick"]})
        for ob in outs:
            col.objects.link(ob)
            if src.parent is not None:      # replicate the hierarchy exactly (sheared parent chains included)
                ob.parent = src.parent
                ob.parent_type = src.parent_type
                if src.parent_type == "BONE":
                    ob.parent_bone = src.parent_bone
                ob.matrix_parent_inverse = src.matrix_parent_inverse.copy()
                ob.matrix_basis = src.matrix_basis.copy()
            else:
                ob.matrix_world = M
            ob["part_cut"] = cut_def
        bpy.context.view_layer.update()
        scale_ = max(abs(x) for row in M for x in row) or 1.0
        for ob in outs:
            if max(abs(a - b) for ra, rb in zip(ob.matrix_world, M) for a, b in zip(ra, rb)) > 1e-6 * scale_:
                ob.data.transform(M)            # cannot express this transform: bake it into the mesh
                ob.parent = None
                ob.matrix_world = Matrix.Identity(4)
                report["warnings"].append(f"{ob.name}: transform could not be reproduced; baked into the mesh "
                                          "(object at identity, world geometry identical)")
        report["parts"] = dict(part_reports)
        report["collection"] = col.name
        # ---- perimeter roughness (outline of the primary loop) + surface noise near the cut
        report["perimeter"] = [_roughness(L, None, spacing or 1e-9) for L in sel]
        report["surface_noise"] = _surface_noise(bm0, W, co, n, band=3 * (spacing or diag * 0.01))
        sn = report["surface_noise"]
        ratio = (sn["dihedral_mean_near_deg"] / sn["dihedral_mean_elsewhere_deg"]
                 if sn["dihedral_mean_near_deg"] and sn["dihedral_mean_elsewhere_deg"] else None)
        assess = []
        for pr in report["perimeter"]:
            if not pr["assessed"]:
                assess.append("not assessed (outline has too few vertices: straight/faceted section)")
                continue
            hf = pr["hf_ratio"]                           # provisional thresholds (calibrate on real meshes)
            level = "jagged" if hf > 8 else ("irregular" if hf > 3 else "smooth")
            rtxt = f"{ratio:.2f}" if ratio else "n/a"
            assess.append(f"{level} outline (high-frequency ratio {hf} vs circle=1; curvature sign changes "
                          f"{pr['curvature_sign_changes']:.0%}; jag p95 {pr['jag_p95']} = {pr['jag_p95_rel_radius']:.1%} "
                          f"of equivalent radius; edge dihedral near the cut {rtxt}x elsewhere)")
        report["perimeter_assessment"] = {"per_loop": assess, "surface_roughness_ratio": ratio,
                                          "origin": "existing exterior surface: the cut adds vertices only on existing "
                                                    "edges and moves no original vertex; the cap passed validation; no "
                                                    "intersecting shells in the section"}
        # attribution: cut is faithful if every cut vertex lies on an original edge (bisect only adds verts there)
        report["attribution_note"] = ("bisect only inserts vertices on existing edges and moves no original vertex; "
                                      "outline jaggedness therefore comes from the existing surface, not the cut")
        timing["total"] = round(_t.time() - _t0, 2)
        report["timing"] = timing
        bm0.free()
        bm2.free()
        if hide_source:
            src.hide_set(True)
    return report
