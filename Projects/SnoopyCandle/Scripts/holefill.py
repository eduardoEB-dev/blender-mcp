# Hole filling helpers (exec'd after snoopy_lib). Smooth patches for open boundary loops, no projection (3D-safe):
# loop -> concentric rings shrinking to centroid (quads + center fan) -> biharmonic fairing (min ||L x||^2,
# boundary + 2 outer rings of existing surface fixed) via numpy conjugate gradient -> tangent-continuous patch.
import bmesh, math
import numpy as np
from mathutils import Vector


def boundary_loops(bm):
    """Ordered vertex loops of all open boundaries."""
    bnd = {e for e in bm.edges if e.is_boundary}
    loops, used = [], set()
    for e0 in bnd:
        if e0 in used: continue
        used.add(e0); start, cur = e0.verts[0], e0.verts[1]; loop = [start]
        while cur is not start:
            loop.append(cur)
            nxt = [e for e in cur.link_edges if e in bnd and e not in used]
            if not nxt: break
            used.add(nxt[0]); cur = nxt[0].other_vert(cur)
        loops.append(loop)
    return loops


def loop_box(loop):
    P = [v.co for v in loop]
    return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]


def _cg(H, b, x0, iters=4000, tol=1e-7):
    x = x0.copy(); r = b - H(x); p = r.copy(); rs = (r * r).sum(0)
    for _ in range(iters):
        Hp = H(p); a = rs / np.maximum((p * Hp).sum(0), 1e-30)
        x += p * a; r -= Hp * a; rn = (r * r).sum(0)
        if np.all(np.sqrt(rn) < tol): break
        p = r + p * (rn / np.maximum(rs, 1e-30)); rs = rn
    return x


def fill_loop(bm, loop, spacing=0.5, rings=2):
    """Fill one ordered boundary loop with a faired patch. Returns new faces."""
    n = len(loop); B = [v.co.copy() for v in loop]
    c = sum(B, Vector()) / n
    R = sum((b - c).length for b in B) / n
    K = max(2, int(round(R / spacing)))
    def at_param(t):                                                # boundary point at fraction t of the loop
        f = (t % 1.0) * n; i = int(f); w = f - i
        return B[i % n].lerp(B[(i + 1) % n], w)
    ring_v = [loop]
    for k in range(1, K):                                           # graded rings: point count ~ circumference -> even spacing
        s = 1 - k / K; nk = max(6, int(round(n * s)))
        ring_v.append([bm.verts.new(c + (at_param(j / nk) - c) * s) for j in range(nk)])
    pole = bm.verts.new(c)
    faces = []
    for A, Bv in zip(ring_v, ring_v[1:]):                           # zipper triangle strip between rings of different counts
        a, b = len(A), len(Bv); i = j = 0
        while i < a or j < b:
            if j >= b or (i < a and (i + 1) / a <= (j + 1) / b):
                faces.append(bm.faces.new((A[i % a], A[(i + 1) % a], Bv[j % b]))); i += 1
            else:
                faces.append(bm.faces.new((A[i % a], Bv[(j + 1) % b], Bv[j % b]))); j += 1
    last = ring_v[-1]
    for i in range(len(last)):
        faces.append(bm.faces.new((last[i], last[(i + 1) % len(last)], pole)))
    # orientation vs neighbouring existing face across boundary edge loop[0]-loop[1]
    e = bm.edges.get((loop[0], loop[1]))
    g = [f for f in e.link_faces if f is not faces[0]][0]
    vs = list(g.verts); i = vs.index(loop[0])
    if vs[(i + 1) % len(vs)] is loop[1]:                            # neighbour runs 0->1, patch must run 1->0
        for f in faces: f.normal_flip()
    # biharmonic fairing
    unk = [v for r in ring_v[1:] for v in r] + [pole]
    uset = set(unk); fixed = list(loop); fset = set(loop); frontier = set(loop); ring1 = set()
    for k in range(rings):
        nxt = set()
        for v in frontier:
            for ed in v.link_edges:
                o2 = ed.other_vert(v)
                if o2 not in uset and o2 not in fset:
                    nxt.add(o2)
        if k == 0: ring1 = nxt
        fixed += list(nxt); fset |= nxt; frontier = nxt
    allv = unk + fixed; idx = {v: j for j, v in enumerate(allv)}; nu = len(unk)
    rows_v = unk + list(loop) + list(ring1)
    R_, C_, W_ = [], [], []
    for ri, v in enumerate(rows_v):
        nb = [ed.other_vert(v) for ed in v.link_edges]
        nb = [o2 for o2 in nb if o2 in idx]
        R_.append(ri); C_.append(idx[v]); W_.append(1.0)
        for o2 in nb:
            R_.append(ri); C_.append(idx[o2]); W_.append(-1.0 / len(nb))
    R_ = np.array(R_); C_ = np.array(C_); W_ = np.array(W_); nr = len(rows_v)
    mI = C_ < nu
    rI, cI, wI = R_[mI], C_[mI], W_[mI]; rF, cF, wF = R_[~mI], C_[~mI], W_[~mI]
    X = np.array([v.co[:] for v in allv])

    def L_I(x):                                                      # rows x 3
        return np.stack([np.bincount(rI, wI * x[cI, d], minlength=nr) for d in range(3)], 1)

    def LT_I(q):
        return np.stack([np.bincount(cI, wI * q[rI, d], minlength=nu) for d in range(3)], 1)
    bF = np.stack([np.bincount(rF, wF * X[cF, d], minlength=nr) for d in range(3)], 1)
    sol = _cg(lambda x: LT_I(L_I(x)), -LT_I(bF), X[:nu])
    for v, p in zip(unk, sol):
        v.co = Vector(p)
    return faces
