"""Relief heightfield piece: front raycast of Tripo src -> solid, flat back, snapped outline, texture colours.
Run: python -I hl.py <blend> relief_hf.py <Piece>   (config hf.json, placement place.json; saves blend)
Bow: back plane auto, depth squashed to cfg depth. Base: flat field (r < rim inner), flat back, pockets for pieces."""
import bpy, json, sys, os, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Scripts"; W = os.path.join(D, "..", "Work")
piece = sys.argv[sys.argv.index("--") + 2]
C = json.load(open(os.path.join(D, "hf.json")))[piece]; P = json.load(open(os.path.join(D, "place.json")))
src = bpy.data.objects[C["src"]]; me = src.data; st = C["step"]
bvh = BVHTree.FromObject(src, bpy.context.evaluated_depsgraph_get())
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
x0, z0 = co[:, 0].min() - 2 * st, co[:, 2].min() - 2 * st
NX = int((co[:, 0].max() + 2 * st - x0) / st) + 1; NZ = int((co[:, 2].max() + 2 * st - z0) / st) + 1
Y0 = float(co[:, 1].min()) - 5.0; DIR = Vector((0, 1, 0)); rc = bvh.ray_cast
def cast(x, z):
    loc, n, idx, d = rc(Vector((x, Y0, z)), DIR)
    return (loc.y, idx) if loc is not None else (None, -1)
H = np.full((NZ, NX), np.nan); F = np.full((NZ, NX), -1, np.int64)
for j in range(NZ):
    z = z0 + j * st
    for i in range(NX):
        y, f = cast(x0 + i * st, z)
        if f >= 0: H[j, i] = y; F[j, i] = f
M = F >= 0
# clean mask: drop pixels with < 2 of 4 neighbours, fill pixels with >= 3 (repeat)
def nb4(m):
    p = np.pad(m, 1); return p[:-2, 1:-1].astype(int) + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
for _ in range(4):
    n = nb4(M); M = (M & (n >= 2)) | (~M & (n >= 3))
for tr in C.get("trim", []):                     # cut away where another piece covers this one
    Q = np.load(os.path.join(W, f"{tr['piece']}_hf.npz")); ql = P[tr["piece"]]["loc"]; pl = P[piece]["loc"]; qm = Q["mask"]; qs = float(Q["step"])
    for _ in range(int(math.ceil(tr["clear"] / qs))): qm = qm | (nb4(qm) > 0)
    jj, ii = np.nonzero(M); qi = np.round((x0 + ii * st + pl[0] - ql[0] - Q["x0"]) / qs).astype(int); qj = np.round((z0 + jj * st + pl[2] - ql[2] - Q["z0"]) / qs).astype(int)
    ok = (qi >= 0) & (qi < qm.shape[1]) & (qj >= 0) & (qj < qm.shape[0]); cut = np.zeros(len(jj), bool); cut[ok] = qm[qj[ok], qi[ok]]
    M[jj[cut], ii[cut]] = False; print(f"@@ {piece}: trimmed {cut.sum() * st * st:.0f} mm2 under {tr['piece']}")
    for _ in range(4):
        n = nb4(M); M = M & (n >= 2)
holes = M & (F < 0)          # filled pixels: give them neighbour data
if holes.any():
    for j, i in zip(*np.nonzero(holes)):
        y, f = cast(x0 + i * st, z0 + j * st)
        if f < 0:
            win = H[max(j-1,0):j+2, max(i-1,0):i+2]; y = np.nanmean(win)
            f = F[max(j-1,0):j+2, max(i-1,0):i+2].max()
        H[j, i] = y; F[j, i] = f
# texture label per hit face: 1 navy, 2 gold
img = next(n.image for m in me.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
w, h = img.size; px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_start", ls)
fi = F[M]; fuv = (uv[ls[fi]] + uv[ls[fi] + 1] + uv[ls[fi] + 2]) / 3
col = px[np.clip((fuv[:, 1] % 1) * h, 0, h - 1).astype(int), np.clip((fuv[:, 0] % 1) * w, 0, w - 1).astype(int), :3]
NAMES = list(C["palette"]) if "palette" in C else ["NeonCity", "Gold"]
L = np.zeros((NZ, NX), np.int8)
if "palette" in C:                                   # k-means from the given start colours
    cen = np.array([C["palette"][n] for n in NAMES], float)
    for _ in range(8):
        lab = np.argmin(((col[:, None, :] - cen[None]) ** 2).sum(2), 1)
        cen = np.array([col[lab == k].mean(0) if (lab == k).any() else cen[k] for k in range(len(cen))])
    dist = ((col[:, None, :] - cen[None]) ** 2).sum(2); Lc = np.full((NZ, NX), -1); Lc[M] = lab
    def biggest(m):                                   # largest 4-connected part of m (min-label flooding)
        g = np.where(m, np.arange(m.size).reshape(m.shape), m.size)
        while True:
            p = np.pad(g, 1, constant_values=m.size); n = np.minimum.reduce([g, p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]); n = np.where(m, n, m.size)
            if (n == g).all(): break
            g = n
        u, c = np.unique(g[m], return_counts=True); return m & (g == u[np.argmax(c)])
    ban = np.zeros((M.sum(), len(NAMES)), bool); JJ, II = np.nonzero(M)
    for nm_ in C.get("main_only", []):
        k_ = NAMES.index(nm_); ban[:, k_] = ~biggest(Lc == k_)[JJ, II]
    for nm_, bx in C.get("box", {}).items():          # colour allowed only inside these boxes (fractions x0,x1,z0,z1)
        k_ = NAMES.index(nm_); fx = II / (NX - 1); fz = JJ / (NZ - 1); inb = np.zeros(len(II), bool)
        for fx0, fx1, fz0, fz1 in (bx if isinstance(bx[0], list) else [bx]): inb |= (fx >= fx0) & (fx <= fx1) & (fz >= fz0) & (fz <= fz1)
        ban[:, k_] |= ~inb
    lab = np.argmin(np.where(ban, np.inf, dist), 1); print(f"@@ {piece}: {(lab != Lc[M]).sum()} px moved to their 2nd colour (main_only / box)")
    L[M] = lab + 1; print(f"@@ {piece}: colour centres " + ", ".join(f"{n} {np.round(c, 2).tolist()}" for n, c in zip(NAMES, cen)))
else: L[M] = np.where(col[:, 0] - col[:, 2] > 0.1, 2, 1)
def box(a, k):
    r = k // 2; p = np.pad(a, r + 1).astype(np.float64).cumsum(0).cumsum(1)
    return p[k:, k:][:a.shape[0], :a.shape[1]] - p[:-k, k:][:a.shape[0], :a.shape[1]] - p[k:, :-k][:a.shape[0], :a.shape[1]] + p[:-k, :-k][:a.shape[0], :a.shape[1]]
k = C["maj"]; cnt = np.stack([box(L == q + 1, k) for q in range(len(NAMES))]); L[M] = cnt[:, M].argmax(0) + 1
print(f"@@ {piece}: grid {NX}x{NZ} step {st}, mask px {M.sum()}, " + ", ".join(f"{n} {(L == q + 1).sum() / M.sum() * 100:.1f} %" for q, n in enumerate(NAMES)))
if C.get("edge_px"):                                 # outline band: texture darkens at the edge -> copy colour from just inside
    dpx = np.zeros((NZ, NX), int); cur = M.copy(); k_ = 0
    while cur.any() and k_ <= C["edge_px"] + 1:
        k_ += 1; dpx[cur] = k_; cur = cur & (nb4(cur) == 4)
    for k_ in range(C["edge_px"], 0, -1):
        fixed = M & (dpx > k_); cnt = np.stack([box((L == q + 1) & fixed, 3) for q in range(len(NAMES))]); band = M & (dpx == k_) & (cnt.sum(0) > 0)
        L[band] = cnt[:, band].argmax(0) + 1
    print(f"@@ {piece}: outline band {C['edge_px']} px recoloured from inside")
ER = np.zeros((NZ, NX), bool)
if "erase" in C:                                     # flatten raised islands (e.g. dancer, stars) into the panel: box fractions x0,x1,z0,z1
    E = C["erase"]; bx_ = E["box"]; to_ = NAMES.index(E["to"]) + 1; fr_ = NAMES.index(E["frame"]) + 1
    FX = np.arange(NX)[None, :] / (NX - 1); FZ = np.arange(NZ)[:, None] / (NZ - 1)
    inb = (FX >= bx_[0]) & (FX <= bx_[1]) & (FZ >= bx_[2]) & (FZ <= bx_[3])
    frame = biggest((L == fr_) & M)
    for _ in range(2): frame = frame | (nb4(frame) > 0)
    cand = M & inb & (L != to_) & ~frame
    g = np.where(cand, np.arange(cand.size).reshape(cand.shape), cand.size)
    while True:                                      # connected parts of cand (min-label flooding)
        p = np.pad(g, 1, constant_values=cand.size); n = np.minimum.reduce([g, p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]); n = np.where(cand, n, cand.size)
        if (n == g).all(): break
        g = n
    fpad = frame | (nb4(frame) > 0); bad = np.unique(g[cand & fpad])             # parts touching the frame stay
    ER = cand & ~np.isin(g, bad)
    for an in E.get("all", []): ER |= cand & (L == NAMES.index(an) + 1)          # these colours go even if linked to the frame
    for _ in range(E.get("all_grow", 0)):                                         # + their non-panel rim (highlights next to them)
        ER |= (nb4(ER) > 0) & cand
    for _ in range(E.get("grow_px", 3)): ER = ER | ((nb4(ER) > 0) & M & inb & ~frame)   # include the wall foot
    for an in E.get("all", []):                                                  # same colours left on the frame wall: recolour only
        fw = M & inb & frame & (L == NAMES.index(an) + 1); L[fw] = fr_; print(f"@@ {piece}: {fw.sum()} {an} px on the frame wall -> {E['frame']}")
    ring = M & inb & ~ER & (L == to_)
    jj, ii = np.nonzero(ring); A = lambda x, z: np.stack([np.ones_like(x), x, z, x * x, x * z, z * z], 1)
    xs, zs = ii * st, jj * st; cf, *_ = np.linalg.lstsq(A(xs, zs), H[jj, ii], rcond=None)
    res = H[jj, ii] - A(xs, zs) @ cf; je, ie = np.nonzero(ER)
    H[je, ie] = A(ie * st, je * st) @ cf; L[ER] = to_
    print(f"@@ {piece}: erased {len(np.unique(g[ER & cand]))} islands, {ER.sum()} px ({ER.sum() * st * st:.0f} mm2) -> {E['to']} panel fit (resid std {res.std():.3f}), {len(bad)} frame-touching parts kept")
    if os.environ.get("PROBE"):                      # where the erased islands were (local mm): to place SVG inlays
        for u in np.unique(g[ER & cand]):
            jj_, ii_ = np.nonzero(cand & (g == u))
            if len(jj_) < 20: continue
            print(f"@@ island {u}: {len(jj_) * st * st:.1f} mm2, x {x0 + ii_.min() * st:.2f}..{x0 + ii_.max() * st:.2f}, z {z0 + jj_.min() * st:.2f}..{z0 + jj_.max() * st:.2f}")
        sys.exit(0)
for sn, sg in C.get("smooth", {}).items():           # remove wrinkles in one colour area, keep its overall shape
    sm = (L == NAMES.index(sn) + 1) & M; kb = int(sg / st) | 1; Hz = np.where(sm, H, 0.0); w = sm.astype(float)
    for _ in range(3): Hz = box(Hz, kb) / (kb * kb); w = box(w, kb) / (kb * kb)
    Hs = Hz[sm] / w[sm]; d = Hs - H[sm]; up = d > 0.25                       # point stands > 0.25 above the smooth panel = not panel (frame highlight)
    lim = np.abs(d) <= 0.25; hv = H[sm]; hv[lim] = Hs[lim]; H[sm] = hv
    if "raised_to" in C: lv = L[sm]; lv[up] = NAMES.index(C["raised_to"]) + 1; L[sm] = lv
    print(f"@@ {piece}: smoothed {sn} (box {kb} px x3) {lim.sum()} px, mean move {np.abs(d[lim]).mean():.3f}; {up.sum()} raised px -> {C.get('raised_to')}")
# vertices: grid points in mask, boundary ones snapped to true silhouette
J, I = np.nonzero(M); VX = x0 + I * st; VZ = z0 + J * st; VH = H[J, I].copy(); VL = L[J, I].copy(); VE = ER[J, I]
vid = np.full((NZ, NX), -1, np.int64); vid[J, I] = np.arange(len(J))
pm = np.pad(M, 1); nsn = 0
for v in np.nonzero(nb4(M)[J, I] < 4)[0]:
    j, i = J[v], I[v]; d = np.zeros(2)
    for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if not pm[j + 1 + dj, i + 1 + di]: d += (di, dj)
    if not d.any(): continue
    d /= np.linalg.norm(d); lo, hi, yb = 0.0, st, VH[v]
    y, f = cast(VX[v] + d[0] * hi, VZ[v] + d[1] * hi)
    if f >= 0: continue
    for _ in range(7):
        t = (lo + hi) / 2; y, f = cast(VX[v] + d[0] * t, VZ[v] + d[1] * t)
        if f >= 0: lo, yb = t, y
        else: hi = t
    VX[v] += d[0] * lo; VZ[v] += d[1] * lo; VH[v] = yb; nsn += 1
# piece transform of the front height
if "depth" in C:                                     # relief piece: squash to depth
    yback = float(np.nanpercentile(VH, 99.5)) + 0.2
    dd = np.clip(yback - VH, 0, None); kk = C["depth"] / dd.max(); gm = C.get("gamma", 1.0)
    VH = yback - (C["min_t"] + (C["depth"] - C["min_t"]) * (dd / dd.max()) ** gm)
    print(f"@@ {piece}: back plane y {yback:.2f}, src depth {dd.max():.2f} -> {C['depth']}, min {C['min_t']}, gamma {gm}")
else:                                                # base: flat field + pockets
    yback = C["back"]; yf = C["field_y"]
    xc = (co[:, 0].min() + co[:, 0].max()) / 2; zc = co[:, 2].min() + (co[:, 0].max() - co[:, 0].min()) / 2
    r = np.hypot(VX - xc, VZ - zc)
    sel = (VL == 2) & (r > 30) & (VZ < zc + 30); rin = float(np.percentile(r[sel], 1))
    VH = np.where(r < rin, yf, np.minimum(VH, yf)); VL[r < rin] = 1
    VH = np.minimum(VH, yback - 0.5)
    print(f"@@ Base: disc centre ({xc:.2f},{zc:.2f}), rim inner r {rin:.2f}, field y {yf}, back y {yback}")
    for pk in C.get("pockets", []):
        Q = np.load(os.path.join(W, f"{pk['piece']}_hf.npz")); loc = P[pk["piece"]]["loc"]
        qm = Q["mask"]; qs = float(Q["step"]); rr = int(math.ceil(pk["clear"] / qs))
        for _ in range(rr): qm = qm | (nb4(qm) > 0)
        qi = np.round((VX - loc[0] - Q["x0"]) / qs).astype(int); qj = np.round((VZ - loc[2] - Q["z0"]) / qs).astype(int)
        ok = (qi >= 0) & (qi < qm.shape[1]) & (qj >= 0) & (qj < qm.shape[0]); inp = np.zeros(len(VX), bool)
        inp[ok] = qm[qj[ok], qi[ok]]; yp = yf + pk["depth"]
        VH[inp] = np.maximum(VH[inp], yp); VL[inp] = 1
        P[pk["piece"]]["loc"][1] = round(yp - float(Q["yback"]), 4)
        print(f"@@ Base: pocket {pk['piece']} {inp.sum()} px, floor y {yp:.2f}, {pk['piece']} loc y -> {P[pk['piece']]['loc'][1]}")
    json.dump(P, open(os.path.join(D, "place.json"), "w"), indent=1)
if "inlay" in C:                                     # raised SVG art on the panel (after depth squash: height = real mm)
    import re
    IN = C["inlay"]; s_ = IN["mm_per_unit"]; layers = {}
    def svg_rings(path):                              # M/C/L/Q/Z -> list of point rings (svg units)
        def bz(p0, p1, p2, p3, n=8):
            t = np.linspace(0, 1, n + 1)[1:, None]; return list((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3)
        R = []
        for d_ in re.findall(r'\sd="([^"]+)"', open(path).read()):
            tk = re.findall(r'[MCLQZ]|-?[\d.]+(?:e-?\d+)?', d_); q = 0; ring = []; cur = None
            num = lambda q: np.array([float(tk[q]), float(tk[q + 1])])
            while q < len(tk):
                c_ = tk[q]; q += 1
                if c_ == "M":
                    if len(ring) > 2: R.append(np.array(ring))
                    cur = num(q); q += 2; ring = [cur]
                elif c_ == "C":
                    while q < len(tk) and tk[q] not in "MCLQZ": p_ = [num(q + 2 * k_) for k_ in range(3)]; q += 6; ring += bz(cur, *p_); cur = p_[2]
                elif c_ == "Q":
                    while q < len(tk) and tk[q] not in "MCLQZ": q1, q2 = num(q), num(q + 2); q += 4; ring += bz(cur, cur + 2 / 3 * (q1 - cur), q2 + 2 / 3 * (q1 - q2), q2); cur = q2
                elif c_ == "L":
                    while q < len(tk) and tk[q] not in "MCLQZ": cur = num(q); q += 2; ring.append(cur)
                elif c_ == "Z":
                    if len(ring) > 2: R.append(np.array(ring))
                    ring = []
            if len(ring) > 2: R.append(np.array(ring))
        return R
    for nm_, fn_ in IN["layers"].items(): layers[nm_] = svg_rings(os.path.join(D, fn_) if not os.path.isabs(fn_) else fn_)
    allp = np.concatenate([r for R in layers.values() for r in R]); uc = (allp.min(0) + allp.max(0)) / 2
    cx_ = IN.get("cx")
    if cx_ is None: jm, im = np.nonzero(M); cx_ = x0 + (im.min() + im.max()) / 2 * st     # piece centre
    zm_ = IN["z_mid"]; hgt = IN["height"]; inv_all = np.zeros(len(VX), bool)
    for nm_, R in layers.items():
        rings = [np.c_[cx_ + (r[:, 0] - uc[0]) * s_, zm_ - (r[:, 1] - uc[1]) * s_] for r in R]
        pts = np.concatenate(rings); bx0, bz0 = pts.min(0) - st; bx1, bz1 = pts.max(0) + st
        cand_ = np.nonzero((VX >= bx0) & (VX <= bx1) & (VZ >= bz0) & (VZ <= bz1) & ~inv_all)[0]
        px_, pz_ = VX[cand_][:, None], VZ[cand_][:, None]; odd = np.zeros(len(cand_), bool)
        for r in rings:                               # even-odd crossing test
            a1, a2 = r, np.roll(r, -1, 0); x1, z1, x2, z2 = a1[:, 0][None], a1[:, 1][None], a2[:, 0][None], a2[:, 1][None]
            cr = ((z1 > pz_) != (z2 > pz_)) & (px_ < (x2 - x1) * (pz_ - z1) / np.where(z2 == z1, 1e-12, z2 - z1) + x1)
            odd ^= (cr.sum(1) % 2).astype(bool)
        sel_ = cand_[odd]; VH[sel_] -= hgt; VL[sel_] = NAMES.index(nm_) + 1; inv_all[sel_] = True
        ing = np.zeros((NZ, NX), bool); ing[J[sel_], I[sel_]] = True        # edge verts (an outside 4-neighbour) -> nearest point on the outline
        edg = sel_[nb4(ing)[J[sel_], I[sel_]] < 4]
        A_ = np.concatenate(rings); B_ = np.concatenate([np.roll(r, -1, 0) for r in rings]); AB = B_ - A_; L2 = np.maximum((AB ** 2).sum(1), 1e-12)
        nsn_ = 0
        for k0 in range(0, len(edg), 500):
            e_ = edg[k0:k0 + 500]; Pp = np.c_[VX[e_], VZ[e_]]
            t_ = np.clip((((Pp[:, None] - A_[None]) * AB[None]).sum(2)) / L2[None], 0, 1); Q_ = A_[None] + t_[..., None] * AB[None]
            d2 = ((Q_ - Pp[:, None]) ** 2).sum(2); kk_ = d2.argmin(1); dm = np.sqrt(d2[np.arange(len(e_)), kk_]); ok_ = dm < 0.7 * st
            q_ = Q_[np.arange(len(e_)), kk_]; VX[e_[ok_]] = q_[ok_, 0]; VZ[e_[ok_]] = q_[ok_, 1]; nsn_ += ok_.sum()
        print(f"@@ {piece}: inlay {nm_} {len(sel_)} px ({len(sel_) * st * st:.1f} mm2), {nsn_}/{len(edg)} edge verts snapped to the outline, x {pts[:, 0].min():.2f}..{pts[:, 0].max():.2f}, z {pts[:, 1].min():.2f}..{pts[:, 1].max():.2f}, raised {hgt} mm")
    kg = np.zeros((NZ, NX), bool); kg[J[inv_all], I[inv_all]] = True          # keep_paint zone: inlay + margin (old hand paint must not leak in)
    for _ in range(int(round(IN.get("keep_grow", 1.0) / st))): kg = kg | (nb4(kg) > 0)
    VE = VE | inv_all | kg[J, I]
# triangles
T = []
a, b, c, d = vid[:-1, :-1], vid[:-1, 1:], vid[1:, 1:], vid[1:, :-1]   # a=(j,i) b=(j,i+1) c=(j+1,i+1) d=(j+1,i): CCW in x,z
A, B, Cc, Dd = (q.ravel() for q in (a, b, c, d)); ina = np.stack([A, B, Cc, Dd], 1) >= 0; cnt = ina.sum(1)
f4 = cnt == 4; T += [np.stack([A[f4], B[f4], Cc[f4]], 1), np.stack([A[f4], Cc[f4], Dd[f4]], 1)]
for miss, tri in ((0, (B, Cc, Dd)), (1, (A, Cc, Dd)), (2, (A, B, Dd)), (3, (A, B, Cc))):
    s = (cnt == 3) & ~ina[:, miss]; T.append(np.stack([t[s] for t in tri], 1))
T = np.concatenate(T); nV = len(VX)
sa = (VX[T[:, 1]] - VX[T[:, 0]]) * (VZ[T[:, 2]] - VZ[T[:, 0]]) - (VX[T[:, 2]] - VX[T[:, 0]]) * (VZ[T[:, 1]] - VZ[T[:, 0]])
print(f"@@ {piece}: top tris flipped/degenerate in x,z: {(sa <= 1e-9).sum()} of {len(T)}")
e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); key = np.minimum(e[:, 0], e[:, 1]) * nV + np.maximum(e[:, 0], e[:, 1])
u, inv, ec = np.unique(key, return_inverse=True, return_counts=True); bnd = ec[inv] == 1
BE = e[bnd]; BL = np.tile(np.arange(len(T)), 3)[bnd]
lt = VL[T]; TL = np.where(lt[:, 1] == lt[:, 2], lt[:, 1], lt[:, 0])          # 2-of-3 vote (else corner 0)
a3 = np.stack([VX, VH, VZ], 1)[T]; nr3 = np.cross(a3[:, 1] - a3[:, 0], a3[:, 2] - a3[:, 0])
fy = np.abs(nr3[:, 1]) / np.maximum(np.linalg.norm(nr3, axis=1), 1e-12); steep = fy < C.get("steep", 0.7)
TL = np.where(steep, VL[T[np.arange(len(T)), np.argmin(VH[T], 1)]], TL)      # steep wall = colour of its top (front-most) corner
if "field_y" in C: TL[np.abs(VH[T] - C["field_y"]).max(1) < 1e-6] = 1           # flat field always NeonCity
print(f"@@ {piece}: steep tris {steep.sum()} ({steep.mean()*100:.1f} %) coloured from their top edge")
# verts: top, back, (mid band)
V = [np.stack([VX, VH, VZ], 1), np.stack([VX, np.full(nV, yback), VZ], 1)]
Ft = [T, T[:, ::-1] + nV]; Fm = [TL, np.ones(len(T), int)]
bu, bv = BE[:, 0], BE[:, 1]
if C["band"] > 0:
    ym = np.minimum(np.maximum(yback - C["band"], VH + 0.05), yback - 0.05)
    V.append(np.stack([VX, ym, VZ], 1)); m0 = 2 * nV
    Ft += [np.stack([bv, bu, bu + m0], 1), np.stack([bv, bu + m0, bv + m0], 1),
           np.stack([bv + m0, bu + m0, bu + nV], 1), np.stack([bv + m0, bu + nV, bv + nV], 1)]
    Fm += [TL[BL], TL[BL], np.ones(len(BE), int), np.ones(len(BE), int)]
else:
    Ft += [np.stack([bv, bu, bu + nV], 1), np.stack([bv, bu + nV, bv + nV], 1)]; Fm += [TL[BL], TL[BL]]
V = np.concatenate(V); Ft = np.concatenate(Ft); Fm = np.concatenate(Fm) - 1   # 0 NeonCity, 1 Gold
# drop unused verts
used = np.zeros(len(V), bool); used[Ft.ravel()] = True; remap = np.cumsum(used) - 1; V = V[used]; Ft = remap[Ft]
np.savez_compressed(os.path.join(W, f"{piece}_hf.npz"), mask=M, x0=x0, z0=z0, step=st, yback=yback)
# blender object
old = bpy.data.objects.get(C["out"])
if old: bpy.data.objects.remove(old)
m = bpy.data.meshes.new(C["out"]); m.vertices.add(len(V)); m.vertices.foreach_set("co", V.ravel().astype(np.float32))
m.loops.add(Ft.size); m.loops.foreach_set("vertex_index", Ft.ravel().astype(np.int32))
m.polygons.add(len(Ft)); m.polygons.foreach_set("loop_start", np.arange(0, Ft.size, 3, dtype=np.int32))
m.update(calc_edges=True)
RGBA = {"NeonCity": (0.05, 0.1, 0.55, 1), "Gold": (0.95, 0.7, 0.1, 1), "White": (0.92, 0.9, 0.85, 1), "Red": (0.75, 0.05, 0.08, 1)}
for nm in NAMES:
    rgb = RGBA[nm]
    mt = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); mt.diffuse_color = rgb; m.materials.append(mt)
m.polygons.foreach_set("material_index", Fm.astype(np.int32))
kp = np.zeros(len(Ft), bool); kp[:len(T)] = VE[T].any(1)              # erased area: paint_from_3mf.py leaves it alone
m.attributes.new("keep_paint", "BOOLEAN", "FACE").data.foreach_set("value", kp)
o = bpy.data.objects.new(C["out"], m)
col = bpy.data.collections.get("Print") or bpy.data.collections.new("Print")
if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
col.objects.link(o); o.location = P.get(piece, {}).get("loc", (0, 0, 0))
src.hide_render = True; src.hide_set(True)
for pk in C.get("pockets", []):
    po = bpy.data.objects.get(json.load(open(os.path.join(D, "hf.json")))[pk["piece"]]["out"])
    if po: po.location = P[pk["piece"]]["loc"]
eidx = np.empty(len(m.loops), np.int64); m.loops.foreach_get("edge_index", eidx)
nm_e = int((np.bincount(eidx, minlength=len(m.edges)) != 2).sum())
dims = V.max(0) - V.min(0)
print(f"@@ {C['out']}: verts {len(V)}, tris {len(Ft)}, nonmanifold edges {nm_e}, snapped {nsn}, size {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} (x, depth, z)")
bpy.ops.wm.save_mainfile(compress=True); print("@@ saved")
