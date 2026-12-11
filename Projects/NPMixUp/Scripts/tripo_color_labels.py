"""Tripo elf: texture -> 7 filament label per triangle (baked shading removed). System Python, ~1-2 min.
In: Work/tripo_color_in.npz + tripo_tex.npy (tripo_color_dump.py). Out: Work/tripo_labels.npz (L per loop triangle, 1..8, 8 = rim ledge), preview png.
Seeds = confident texture colours; shadow / outline / highlight faces = filled by geodesic watershed (concave creases cost more -> colour borders land in the grooves).
2D zones are front-view px, 0.05 mm, origin world x 37.5 / z 179."""
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
W = "Work/"; OUT = "Renders/2026-12-09_elf-colours/"; GREEN, RED, HAIR, SKIN, WHITE, BLACK, GOLD, RIM = range(1, 9)
NAMES = ["", "Green", "Red", "HairBrown", "Skin", "White", "Black", "Gold", "Rim"]
PAL = np.array([[255, 0, 255], [20, 140, 50], [220, 20, 30], [130, 60, 25], [245, 190, 140], [245, 245, 245], [15, 15, 15], [245, 185, 20], [60, 60, 90]], "u1")
d = np.load(W + "tripo_color_in.npz"); V, T, UV = d["V"], d["T"], d["UV"]; X = np.load(W + "tripo_tex.npy"); h_, w_ = X.shape[:2]; n = len(T)
P = V[T]; cen = P.mean(1); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(N, axis=1) / 2; N /= 2 * A[:, None] + 1e-12
def tex(uv): return X[np.clip((uv[:, 1] * h_).astype(int), 0, h_ - 1), np.clip((uv[:, 0] * w_).astype(int), 0, w_ - 1)].astype("f4") / 255
C = tex(UV.mean(1)); mx, mn = C.max(1), C.min(1); s = (mx - mn) / (mx + 1e-9); r, g, b = C.T; dl = mx - mn + 1e-9
h = np.where(mx == r, ((g - b) / dl) % 6, np.where(mx == g, (b - r) / dl + 2, (r - g) / dl + 4)) * 60
px = (cen[:, 0] - 37.5) / .05; py = (179.0 - cen[:, 2]) / .05; dep = -69.0 - cen[:, 1]; back = cen[:, 1] > -69.02
f = np.load(W + "tripo_color_front.npz"); Hh, Ww = f["I"].shape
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
RIMD = 9.0   # the ledge climbs on the right side (arm, ear)
Zeye = [[(884, 738), (960, 735), (1060, 725), (1180, 800), (1180, 965), (1080, 985), (960, 985), (930, 900), (857, 900), (857, 780)], [(1325, 640), (1395, 580), (1440, 585), (1478, 612), (1498, 650), (1511, 700), (1513, 860), (1400, 875), (1325, 760)]]
Zbrow = [[(1288, 470), (1345, 466), (1385, 478), (1415, 505), (1436, 540), (1432, 562), (1290, 562)], [(972, 572), (1000, 568), (1027, 585), (1027, 628), (1005, 624), (985, 616), (968, 624)]]
Zmouth = [box(1245, 925, 1385, 1152)]; Zbell = [box(178, 798, 248, 948), box(210, 962, 280, 1012)]
Zcuff = [[(930, 1225), (1250, 1225), (1250, 1460), (930, 1460)], [(1390, 1160), (1720, 1160), (1720, 1410), (1390, 1410)]]
Zskin = [[(530, 935), (700, 930), (850, 990), (850, 1090), (905, 1080), (905, 1210), (700, 1215), (530, 1010)], [(1500, 720), (1620, 630), (1690, 630), (1690, 900), (1600, 1000), (1530, 860)],
         [(890, 1000), (1100, 1000), (1230, 1180), (1230, 1300), (960, 1245), (890, 1150)], [(1400, 900), (1670, 900), (1670, 1180), (1430, 1270), (1400, 1130)], (1305, 865, 62), [(1190, 1150), (1420, 1120), (1420, 1200), (1290, 1225), (1290, 1275), (1205, 1275)]]
Zgold = [(275, 886, 146), (1335, 1545, 69)]
dark = mx < .30; L = np.zeros(n, "i1")
def put(k, m): L[m & (L == 0)] = k
ze, zb, zm, zl, zc, zs, zg = (zone(*z) for z in (Zeye, Zbrow, Zmouth, Zbell, Zcuff, Zskin, Zgold))
put(BLACK, dark & (ze | zb | zm | zl) & (dep > 1.5))
put(WHITE, (s < .16) & (mx > .6) & (ze | zc) & (dep > 3))
put(GREEN, (h > 75) & (h < 170) & ~dark & (s > .25))
put(RED, ((h < 9) | (h > 340)) & (s > .72) & ~dark)
put(GOLD, zg & ~dark & (h > 12) & (h < 62) & front)
warm = (h >= 9) & (h < 45)
put(SKIN, warm & (s <= .62) & (mx > .62) & ~zc); put(SKIN, warm & ~dark & zs & front & (mx > .4))
nohair = (px > 1505) & (py > 665)      # right of the face = ear / ledge only
put(HAIR, warm & (s > .62) & (mx < .85) & ~dark & ~zs & ~zg & ~zc & ~nohair)
L = drop(L, {GREEN: 2, RED: 2, HAIR: 2.5, SKIN: 9, WHITE: 1.5, BLACK: .6, GOLD: 8})
deepg = dark & (mx > .10) & (s > .45) & (h > 75) & (h < 170); deeph = dark & (mx > .10) & (s > .6) & (h >= 12) & (h < 40) & ~nohair & ~zs & ~zg & ~(ze | zb | zm | zl)
Q = np.where(deepg, GREEN, np.where(deeph, HAIR, 0)).astype("i1"); Q[L != 0] = 0; Q = drop(Q, {GREEN: .6, HAIR: .6}); L = np.where(L == 0, Q, L)
# rim ledge: low dark strip round the outline
sil = np.array(Image.fromarray(f["I"] >= 0)); from scipy.ndimage import distance_transform_edt as edt, binary_closing, binary_fill_holes
sil = binary_fill_holes(binary_closing(sil, iterations=3)); ds = edt(sil) * .05; dsf = ds[np.clip(py.astype(int), 0, Hh - 1), np.clip(px.astype(int), 0, Ww - 1)]
rim = (mx < .22) & (((dep < 2.4) & (dsf < 1.5)) | ((dep < RIMD) & (dsf < np.where((px > 1600) & (py < 1000), 1.6, 1.15)) & ((px > 1600) | (py > 1700)))) & (dep > -2.1) & (L != BLACK); L[rim] = RIM; L[back] = RIM
L = drop(L, {RIM: 1.0}); seeds = L.copy()
# ---- watershed
cs = np.einsum("ij,ij->i", N[a], N[b_]); conc = np.einsum("ij,ij->i", N[a], cen[b_] - cen[a]) > 0; ang = np.arccos(np.clip(cs, -1, 1))
dc = np.linalg.norm(cen[a] - cen[b_], axis=1) + 1e-4; w = dc + np.where(conc, 1.2 * ang * .12, .1 * ang * .12)
G = coo_matrix((np.r_[w, w], (np.r_[a, b_], np.r_[b_, a])), (n, n)).tocsr()
def fill(L, no=-1):
    nb = np.zeros(n, bool); m = (L[a] > 0) != (L[b_] > 0); nb[a[m]] = 1; nb[b_[m]] = 1; keep = nb | (L == 0); ix = np.where(keep)[0]; sub = G[ix][:, ix]; l2 = L[ix]
    dist, _, so = dijkstra(sub, directed=False, indices=np.where((l2 > 0) & (l2 != no))[0], min_only=True, return_predecessors=True); ok = so >= 0; R = L.copy(); R[ix[ok]] = l2[so[ok]]
    print("unfilled", (R == 0).sum()); return R
L = fill(L)
L[(L == GOLD) & ~zone((275, 886, 149), (1335, 1545, 73))] = 0; L = fill(L, no=GOLD)      # gold never leaves the two balls
# ---- borders between solid parts: free a band, refill with strong creases -> border drops into the groove (painted eye / mouth borders stay)
rr = (mx < .22) & (dsf < 1.3) & (dep < RIMD) & (L != BLACK) & ((px > 1600) | (dep < 2.4)); L[rr] = RIM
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
L = drop(L, {GREEN: 2, RED: 2, HAIR: 2, SKIN: 2, WHITE: 1.5, BLACK: .6, GOLD: 5, RIM: 2}); L = fill(L)
np.savez_compressed(W + "tripo_labels.npz", L=L, seeds=seeds)
c = comps(L)
for k in range(1, 9): q = c[L == k]; u, cnt = np.unique(q, return_counts=True); ar = np.bincount(c, A)[u]; print(f"{NAMES[k]:10s} {A[L == k].sum():8.0f} mm2  islands {len(u)}", np.sort(ar)[::-1][:12].round(1))
I = f["I"]
for nm, l in (("seeds", seeds), ("labels", L)):
    im = np.full(I.shape + (3,), 200, "u1"); sh = .55 + .45 * np.clip(-N @ np.array([-.35, .8, -.45]) * -1, 0, 1); col = PAL[l] * sh[:, None] if nm == "labels" else PAL[l]
    im[I >= 0] = col[I[I >= 0]]; Image.fromarray(im).save(OUT + nm + ".png")
