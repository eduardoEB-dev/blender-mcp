"""Tripo elf: texture -> 7 filament label per triangle (baked shading removed). System Python, ~1-2 min.
In: Work/boy_color_in.npz + boy_tex.npy (boy_color_dump.py). Out: Work/boy_labels.npz (L per loop triangle, 1..8, 8 = rim ledge), preview png.
Seeds = confident texture colours; shadow / outline / highlight faces = filled by geodesic watershed (concave creases cost more -> colour borders land in the grooves).
2D zones are front-view px, 0.05 mm, origin world x 37.5 / z 179."""
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
W = "Work/"; OUT = "Renders/2026-12-09_elf-boy/"; GREEN, RED, HAIR, SKIN, WHITE, BLACK, GOLD, RIM = range(1, 9)
NAMES = ["", "Green", "Red", "HairBrown", "Skin", "White", "Black", "Gold", "Rim"]
PAL = np.array([[255, 0, 255], [20, 140, 50], [220, 20, 30], [130, 60, 25], [245, 190, 140], [245, 245, 245], [15, 15, 15], [245, 185, 20], [60, 60, 90]], "u1")
d = np.load(W + "boy_color_in.npz"); V, T, UV = d["V"], d["T"], d["UV"]; X = np.load(W + "boy_tex.npy"); h_, w_ = X.shape[:2]; n = len(T)
P = V[T]; cen = P.mean(1); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(N, axis=1) / 2; N /= 2 * A[:, None] + 1e-12
def tex(uv): return X[np.clip((uv[:, 1] * h_).astype(int), 0, h_ - 1), np.clip((uv[:, 0] * w_).astype(int), 0, w_ - 1)].astype("f4") / 255
C = tex(UV.mean(1)); mx, mn = C.max(1), C.min(1); s = (mx - mn) / (mx + 1e-9); r, g, b = C.T; dl = mx - mn + 1e-9
h = np.where(mx == r, ((g - b) / dl) % 6, np.where(mx == g, (b - r) / dl + 2, (r - g) / dl + 4)) * 60
px = (cen[:, 0] - 37.5) / .05; py = (179.0 - cen[:, 2]) / .05; dep = -69.0 - cen[:, 1]; back = cen[:, 1] > -69.02
f = np.load(W + "boy_color_front.npz"); Hh, Ww = f["I"].shape
def zone(*polys):
    im = Image.new("1", (Ww, Hh)); q = ImageDraw.Draw(im)
    for p in polys:
        if len(p) == 3: q.ellipse([p[0] - p[2], p[1] - p[2], p[0] + p[2], p[1] + p[2]], fill=1)
        else: q.polygon(p, fill=1)
    m = np.array(im); return m[np.clip(py.astype(int), 0, Hh - 1), np.clip(px.astype(int), 0, Ww - 1)]
box = lambda a, b, c, e: [(a, b), (c, b), (c, e), (a, e)]
front = N[:, 1] < 0.2
# ---- edges of the face graph
E = np.sort(T[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1); key = E[:, 0].astype("i8") * len(V) + E[:, 1]; fi = np.repeat(np.arange(n), 3)
o = np.argsort(key, kind="stable"); same = key[o][1:] == key[o][:-1]; a, b_ = fi[o][:-1][same], fi[o][1:][same]; el = np.linalg.norm(V[E[o][:-1][same][:, 0]] - V[E[o][:-1][same][:, 1]], axis=1)
def comps(L):
    m = L[a] == L[b_]; return connected_components(csr_matrix((np.ones(m.sum(), "i1"), (a[m], b_[m])), (n, n)), directed=False)[1]
def drop(L, area):                                                       # area: {label: min mm2}
    c = comps(L); ar = np.bincount(c, A)[c]
    for k, v in area.items(): L[(L == k) & (ar < v)] = 0
    return L
S = coo_matrix((np.r_[A[b_], A[a], A], (np.r_[a, b_, np.arange(n)], np.r_[b_, a, np.arange(n)])), (n, n)).tocsr(); S.data /= np.repeat(np.asarray(S.sum(1)).ravel(), np.diff(S.indptr)) + 1e-12
# ---- seeds
# BOY zones (front px). No sticker ledge on the boy: RIM = back only.
Zeye = [[(898, 738), (1000, 735), (1075, 790), (1102, 900), (1100, 1008), (960, 1008), (898, 900)], [(1288, 650), (1400, 645), (1436, 700), (1454, 790), (1454, 908), (1345, 908), (1312, 850), (1288, 780)]]
Zbrow = [[(768, 765), (772, 690), (800, 625), (850, 580), (945, 578), (945, 640), (860, 650), (810, 765)], [(1272, 505), (1330, 500), (1380, 525), (1412, 612), (1385, 614), (1340, 572), (1272, 568)]]
Zmouth = [box(1155, 975, 1310, 1222)]; Zbell = []
Zcuff = [[(718, 1390), (790, 1253), (850, 1280), (1000, 1350), (1015, 1332), (1062, 1368), (1032, 1518), (955, 1510)], [(1290, 1308), (1340, 1278), (1360, 1314), (1420, 1308), (1522, 1268), (1528, 1232), (1580, 1228), (1608, 1250), (1648, 1350), (1625, 1395), (1400, 1474), (1335, 1474), (1302, 1400)]]
Zskin = [[(257, 990), (267, 960), (298, 925), (340, 902), (450, 874), (600, 898), (680, 948), (720, 1015), (745, 1190), (640, 1255), (520, 1255), (370, 1170)],                                    # left ear
         [(1486, 765), (1505, 700), (1600, 622), (1650, 612), (1715, 645), (1715, 750), (1655, 950), (1590, 1000), (1520, 950), (1500, 850)],                              # right ear
         [(745, 1040), (800, 985), (800, 780), (900, 745), (1110, 745), (1290, 770), (1310, 900), (1440, 905), (1490, 880), (1520, 940), (1625, 1040), (1605, 1200), (1520, 1268), (1420, 1312),
          (1350, 1314), (1325, 1250), (1200, 1284), (1055, 1284), (1040, 1350), (1000, 1352), (850, 1282), (790, 1252), (738, 1180)]]                                     # face + hands
Zgold = [(180, 857, 173), (1182, 1602, 76)]
dark = mx < .30; L = np.zeros(n, "i1")
def put(k, m): L[m & (L == 0)] = k
ze, zb, zm, zl, zc, zs, zg = (zone(*z) for z in (Zeye, Zbrow, Zmouth, Zbell, Zcuff, Zskin, Zgold))
put(BLACK, dark & (ze | zb | zm | zl) & (dep > 5))
put(WHITE, (s < .16) & (mx > .6) & (ze | zc) & (dep > 3)); put(WHITE, (s < .30) & (mx > .45) & zc & (dep > 3))
put(GREEN, (h > 75) & (h < 170) & ~dark & (s > .25))
put(RED, ((h < 9) | (h > 340)) & (s > .72) & ~dark)
put(GOLD, zg & ~zs & ~dark & (h > 12) & (h < 62) & (dep > .5))
warm = (h >= 9) & (h < 45)
put(SKIN, warm & (s <= .62) & (mx > .62) & ~zc); put(SKIN, warm & ~dark & zs & front & (mx > .4))
nohair = ((px > 1500) & (py > 600)) | (py > 1010)      # right of the face = ear / ledge only
put(HAIR, warm & (s > .62) & (mx < .85) & ~dark & ~zs & ~zg & ~zc & ~nohair)
L = drop(L, {GREEN: 2, RED: 2, HAIR: 2.5, SKIN: 9, WHITE: 1.5, BLACK: .6, GOLD: 8})
deepg = dark & (mx > .10) & (s > .45) & (h > 75) & (h < 170); deeph = dark & (mx > .10) & (s > .6) & (h >= 12) & (h < 40) & ~nohair & ~zs & ~zg & ~(ze | zb | zm | zl)
Q = np.where(deepg, GREEN, np.where(deeph, HAIR, 0)).astype("i1"); Q[L != 0] = 0; Q = drop(Q, {GREEN: .6, HAIR: .6}); L = np.where(L == 0, Q, L)
sil = np.array(Image.fromarray(f["I"] >= 0)); from scipy.ndimage import distance_transform_edt as edt, binary_closing, binary_fill_holes
L[back] = RIM; seeds = L.copy()
# ---- watershed
cs = np.einsum("ij,ij->i", N[a], N[b_]); conc = np.einsum("ij,ij->i", N[a], cen[b_] - cen[a]) > 0; ang = np.arccos(np.clip(cs, -1, 1))
dc = np.linalg.norm(cen[a] - cen[b_], axis=1) + 1e-4; w = dc + np.where(conc, 1.2 * ang * .12, .1 * ang * .12)
G = coo_matrix((np.r_[w, w], (np.r_[a, b_], np.r_[b_, a])), (n, n)).tocsr()
def fill(L, no=-1):
    nb = np.zeros(n, bool); m = (L[a] > 0) != (L[b_] > 0); nb[a[m]] = 1; nb[b_[m]] = 1; keep = nb | (L == 0); ix = np.where(keep)[0]; sub = G[ix][:, ix]; l2 = L[ix]
    dist, _, so = dijkstra(sub, directed=False, indices=np.where((l2 > 0) & (l2 != no))[0], min_only=True, return_predecessors=True); ok = so >= 0; R = L.copy(); R[ix[ok]] = l2[so[ok]]
    print("unfilled", (R == 0).sum()); return R
L = fill(L)
L[(L == GOLD) & ~zone((180, 857, 177), (1182, 1602, 79))] = 0; L = fill(L, no=GOLD)      # gold never leaves the two balls
# ---- borders between solid parts: free a band, refill with strong creases -> border drops into the groove (painted eye / mouth borders stay)
BAND, HARD = .55, (GREEN, RED, HAIR, SKIN, GOLD, WHITE, RIM)
m = (L[a] != L[b_]) & np.isin(L[a], HARD) & np.isin(L[b_], HARD) & ~ze[a]; bd = np.unique(np.r_[a[m], b_[m]])
Gd = coo_matrix((np.r_[dc, dc], (np.r_[a, b_], np.r_[b_, a])), (n, n)).tocsr()
hs = ((L[a] == HAIR) & (L[b_] == SKIN)) | ((L[a] == SKIN) & (L[b_] == HAIR))     # baked hair shadow on skin is wide -> wider band, freed on the hair + skin side
hb = np.unique(np.r_[a[hs], b_[hs]])
fr2 = (dijkstra(Gd, directed=False, indices=hb, min_only=True, limit=1.3) < 1.3) & np.isin(L, (HAIR, SKIN)) & ~ze
near = dijkstra(Gd, directed=False, indices=bd, min_only=True, limit=BAND) < BAND; L[near & np.isin(L, HARD) & ~ze & ~zm] = 0; L[fr2] = 0
Ns = N * A[:, None]
for _ in range(6): Ns = S @ Ns
Ns /= np.linalg.norm(Ns, axis=1)[:, None] + 1e-12; a2 = np.arccos(np.clip(np.einsum("ij,ij->i", Ns[a], Ns[b_]), -1, 1)); c2 = np.einsum("ij,ij->i", Ns[a] - Ns[b_], cen[b_] - cen[a]) > 0   # smoothed normals: only real grooves cost
w2 = dc * .1 + np.where(c2, 1.0 * a2, 0); G = coo_matrix((np.r_[w2, w2], (np.r_[a, b_], np.r_[b_, a])), (n, n)).tocsr(); L = fill(L, no=BLACK); L = drop(L, {GREEN: 8, HAIR: 3, SKIN: 6, RED: 8, RIM: 4}); L = fill(L)
m = ((L[a] == BLACK) != (L[b_] == BLACK)) & (ze | zb | zm | zl)[a]; bd = np.unique(np.r_[a[m], b_[m]])          # painted features: snap to the sharpest bend (groove or lip) within reach
for zz, bw in ((ze | zb | zl, .28), (zm, .6)):
    q = dijkstra(Gd, directed=False, indices=bd, min_only=True, limit=bw) < bw; L[q & zz] = 0
w3 = dc * .15 + a2; G = coo_matrix((np.r_[w3, w3], (np.r_[a, b_], np.r_[b_, a])), (n, n)).tocsr(); L = fill(L)
# ---- smooth borders: area-weighted vote over ~0.35 mm, then small islands out
for _ in range(2):
    M = np.zeros((n, 9), "f4"); M[np.arange(n), L] = 1
    for _ in range(20): M = S @ M
    L = M.argmax(1).astype("i1")
L = drop(L, {GREEN: 2, RED: 2, HAIR: 2, SKIN: 2, WHITE: 1.5, BLACK: .6, GOLD: 5}); L[L == RIM] = 0; L = fill(L); L[back] = RIM
# ---- leaks onto the face skin (baked shadow corners): faces in the box lying on the local skin surface (quadratic fit of the skin around it) -> SKIN
for x0_, y0_, x1_, y1_, tol in ((1240, 505, 1284, 566, .10), (1262, 462, 1300, 498, .10), (690, 950, 752, 1012, .30)):
    q = (px > x0_) & (px < x1_) & (py > y0_) & (py < y1_) & front; big = (px > x0_ - 45) & (px < x1_ + 45) & (py > y0_ - 45) & (py < y1_ + 45) & front & (L == SKIN) & (dep > 4)
    u_, v_ = (px - (x0_ + x1_) / 2) / 50, (py - (y0_ + y1_) / 2) / 50; M = np.c_[np.ones(n), u_, v_, u_ * u_, u_ * v_, v_ * v_]; ok = big.copy()
    for _ in range(8): k_ = np.linalg.lstsq(M[ok], dep[ok], rcond=None)[0]; e_ = dep - M @ k_; ok = big & (np.abs(e_) < max(.12, 1.2 * np.median(np.abs(e_[ok]))))
    t_ = q & np.isin(L, (HAIR, BLACK)) & (np.abs(e_) < tol); print("leak", (x0_, y0_), "fit on", ok.sum(), "relabel mm2", A[t_].sum().round(2)); L[t_] = SKIN
    lk = (L[a] != L[b_]) & q[a] & q[b_]; nb_ = dijkstra(Gd, directed=False, indices=np.unique(np.r_[a[lk], b_[lk]]), min_only=True, limit=.3) < .3; L[nb_ & q & np.isin(L, (HAIR, BLACK, SKIN))] = 0   # snap the new border into the groove
L[(px > 695) & (px < 728) & (py > 972) & (py < 1005) & front & (L == HAIR)] = SKIN      # fold between face and left ear
L = fill(L, no=RIM); L = drop(L, {GREEN: 2, RED: 2, HAIR: 2, SKIN: 2, WHITE: 1.5, BLACK: 3, GOLD: 5}); L = fill(L, no=RIM); M = np.zeros((n, 9), "f4"); M[np.arange(n), L] = 1
for _ in range(8): M = S @ M
L = M.argmax(1).astype("i1"); L[L == RIM] = 0; L = fill(L); L[back] = RIM
xl, zl = (cen[:, 0] - 38) / .60333 - 70.618, (cen[:, 2] - 88) / .60333; ear = (zl > 62) & (zl < 101) & (xl > np.where(zl > 90.5, 52.6, np.interp(zl, [60, 72, 79, 84, 89], [54.2, 54, 53, 51.6, 50.6])))      # right ear (source mm): all skin, hair colour bled over its top edge (2026-12-10)
L[ear & (L == HAIR) & ~back] = SKIN
np.savez_compressed(W + "boy_labels.npz", L=L, seeds=seeds)
c = comps(L)
for k in range(1, 9): q = c[L == k]; u, cnt = np.unique(q, return_counts=True); ar = np.bincount(c, A)[u]; print(f"{NAMES[k]:10s} {A[L == k].sum():8.0f} mm2  islands {len(u)}", np.sort(ar)[::-1][:12].round(1))
I = f["I"]
for nm, l in (("seeds", seeds), ("labels", L)):
    im = np.full(I.shape + (3,), 200, "u1"); sh = .55 + .45 * np.clip(-N @ np.array([-.35, .8, -.45]) * -1, 0, 1); col = PAL[l] * sh[:, None] if nm == "labels" else PAL[l]
    im[I >= 0] = col[I[I >= 0]]; Image.fromarray(im).save(OUT + nm + ".png")

for k in (BLACK, HAIR, RED, WHITE, SKIN):                                  # where are the small islands
    for q in np.unique(c[L == k]):
        m = c == q; ar = A[m].sum()
        if ar < 60: print(NAMES[k], round(ar, 1), "px", px[m].mean().round(), py[m].mean().round(), "dep", dep[m].mean().round(1), "front", round(100 * np.isin(np.where(m)[0], I[I >= 0]).mean()))
