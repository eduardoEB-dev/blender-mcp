"""Machine: texture -> filament label per triangle (baked shading removed). System Python, ~1-2 min. Same method as boy_color_labels.py.
In: Work/machine_color_in.npz + machine_tex.npy. Out: Work/machine_labels.npz (L per loop triangle: 1 Green 2 Red 3 Globe (silk Neon City, user 2026-12-09) 5 White 6 Black 7 Gold 8 Rim = navy ledge + back), previews seeds.png / labels.png.
2D zones = front-view px, 0.05 mm, origin world x = machine_cx - 53.7 / z 198 (moves with the machine)."""
import numpy as np, sys, json
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
W = "Work/"; OUT = "Renders/2026-12-09_machine/"; GREEN, RED, GLOBE, NONE, WHITE, BLACK, GOLD, RIM = range(1, 9)
NAMES = ["", "Green", "Red", "Globe", "-", "White", "Black", "Gold", "Rim"]
PAL = np.array([[255, 0, 255], [20, 140, 50], [220, 20, 30], [110, 60, 220], [0, 255, 255], [245, 245, 245], [15, 15, 15], [245, 185, 20], [20, 35, 90]], "u1")
d = np.load(W + "machine_color_in.npz"); V, T, UV = d["V"], d["T"], d["UV"]; X = np.load(W + "machine_tex.npy"); h_, w_ = X.shape[:2]; n = len(T)
P = V[T]; cen = P.mean(1); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(N, axis=1) / 2; N /= 2 * A[:, None] + 1e-12
def tex(uv): return X[np.clip((uv[:, 1] * h_).astype(int), 0, h_ - 1), np.clip((uv[:, 0] * w_).astype(int), 0, w_ - 1)].astype("f4") / 255
C = tex(UV.mean(1)); mx, mn = C.max(1), C.min(1); s = (mx - mn) / (mx + 1e-9); r, g, b = C.T; dl = mx - mn + 1e-9
h = np.where(mx == r, ((g - b) / dl) % 6, np.where(mx == g, (b - r) / dl + 2, (r - g) / dl + 4)) * 60
px = (cen[:, 0] - float(np.load(W + "machine_color_front.npz")["x0"])) / .05; py = (198.0 - cen[:, 2]) / .05; dep = -69.0 - cen[:, 1]; back = cen[:, 1] > -69.02
f = np.load(W + "machine_color_front.npz"); Hh, Ww = f["I"].shape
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
D_ = lambda pts: [tuple(q * 1.1688 for q in p) for p in pts]                # zones read off the preview shown at 1848 px wide
disp = lambda *c: [tuple(q * 1.1688 for q in t) for t in c]; zdome = zone(*disp((985, 846, 374))) & (dep > 3.6) & (dep < 9.5); zglobe = zdome & zone(*disp((985, 846, 352))); zgauge = zone((1605, 1604, 204)) & (dep > 11.5)
zstar = zglobe & zone(*disp((993, 583, 31), (1225, 701, 27), (985, 767, 31), (751, 794, 31), (850, 810, 24)), D_([(960, 685), (1240, 685), (1240, 875), (800, 875)])); zring = zdome & ~zone(*disp((985, 846, 337)))
ztick = zgauge & zone(*disp((1381, 1235, 34), (1288, 1266, 34), (1471, 1267, 34), (1244, 1359, 34), (1508, 1360, 34), (1470, 1456, 34))); zcrack = zone(D_([(985, 1030), (922, 1122), (995, 1190), (893, 1308), (970, 1385), (922, 1455), (982, 1455), (1037, 1385), (972, 1310), (1067, 1195), (997, 1120), (1060, 1030)]))
zcloud = zone(D_([(0, 0), (640, 0), (640, 260), (600, 400), (700, 500), (700, 600), (640, 760), (0, 600)]), D_([(1500, 1230), (1500, 1150), (1530, 1080), (1520, 980), (1600, 860), (1848, 860), (1848, 1200), (1570, 1240)])); zred = zone(D_([(1330, 470), (1640, 470), (1560, 960), (1230, 900)]), (893, 1919, 112)) | zgauge
J_ = json.load(open("Scripts/placement.json")); xl, zl = (cen[:, 0] - J_["machine_cx"]) / J_["machine_k"], (cen[:, 2] - J_["machine_z0"]) / J_["machine_k"]      # source mm
zcloud &= ~((np.abs(xl + 37) < 13.3) & (zl < 87.1 + J_["hook_up"] + np.sqrt(np.clip(12.9 ** 2 - (xl + 37) ** 2, 0, None))))      # top of the loop pipe is not cloud
wall = d["MI"] == 1; dark = mx < .30; L = np.zeros(n, "i1")
def put(k, m): L[m & (L == 0) & ~wall] = k
L[(dep < 2.95) & (N[:, 1] < -.5)] = RIM; L[P[:, :, 1].min(1) > -71.9] = RIM                     # ledge top + everything in the pocket
put(BLACK, ((mx < .22) & ztick) | ((mx < .045) & zcrack & (dep > 10.5) & (dep < 12.3) & front)); put(GLOBE, zglobe & (h > 195) & (h < 275) & (s > .3) & front)
put(WHITE, (s < .28) & (mx > .55) & (zcloud | zstar | zring | zgauge) & (dep > 2.95))
put(GREEN, (h > 75) & (h < 170) & (g > .06) & (s > .3) & ~zdome & ~zcloud & ~zgauge); put(RED, ((h < 12) | (h > 340)) & (s > .7) & (mx > .35) & zred)
put(GOLD, (h > 22) & (h < 64) & (s > .45) & (mx > .45) & ~zcloud & ~zgauge)
L = drop(L, {GREEN: 1.5, RED: 2, WHITE: .8, BLACK: .6, GOLD: 1.0, GLOBE: .5}); L[back] = RIM; seeds = L.copy()
# ---- watershed
cs = np.einsum("ij,ij->i", N[a], N[b_]); conc = np.einsum("ij,ij->i", N[a], cen[b_] - cen[a]) > 0; ang = np.arccos(np.clip(cs, -1, 1))
dc = np.linalg.norm(cen[a] - cen[b_], axis=1) + 1e-4; w = dc + np.where(conc, 1.2 * ang * .12, .1 * ang * .12)
G = coo_matrix((np.r_[w, w], (np.r_[a, b_], np.r_[b_, a])), (n, n)).tocsr()
def fill(L, no=-1):
    nb = np.zeros(n, bool); m = (L[a] > 0) != (L[b_] > 0); nb[a[m]] = 1; nb[b_[m]] = 1; keep = nb | (L == 0); ix = np.where(keep)[0]; sub = G[ix][:, ix]; l2 = L[ix]
    dist, _, so = dijkstra(sub, directed=False, indices=np.where((l2 > 0) & (l2 != no))[0], min_only=True, return_predecessors=True); ok = so >= 0; R = L.copy(); R[ix[ok]] = l2[so[ok]]
    print("unfilled", (R == 0).sum()); return R
L = fill(L); L[((L == RIM) & (dep > 3.3) & ~back & ~wall) | ((L == GLOBE) & ~zone(*disp((985, 846, 356))))] = 0; L = fill(L, no=RIM); q = (L == GLOBE) & ~zone(*disp((985, 846, 356))); L[q] = 0; L = fill(L, no=GLOBE)
zp = zglobe | zgauge                                                   # painted / finely raised details: borders stay where the texture has them
BAND = .5
Gd = coo_matrix((np.r_[dc, dc], (np.r_[a, b_], np.r_[b_, a])), (n, n)).tocsr(); m = (L[a] != L[b_]) & ~zp[a] & ~zp[b_]; bd = np.unique(np.r_[a[m], b_[m]])
near = dijkstra(Gd, directed=False, indices=bd, min_only=True, limit=BAND) < BAND; L[near & ~zp & ~back] = 0
Ns = N * A[:, None]
for _ in range(6): Ns = S @ Ns
Ns /= np.linalg.norm(Ns, axis=1)[:, None] + 1e-12; a2 = np.arccos(np.clip(np.einsum("ij,ij->i", Ns[a], Ns[b_]), -1, 1)); c2 = np.einsum("ij,ij->i", Ns[a] - Ns[b_], cen[b_] - cen[a]) > 0
w2 = dc * .1 + np.where(c2, 1.0 * a2, 0); G = coo_matrix((np.r_[w2, w2], (np.r_[a, b_], np.r_[b_, a])), (n, n)).tocsr(); L = fill(L)
for it in (20, 8):                                                        # smooth borders, finer inside globe + gauge
    M = np.zeros((n, 9), "f4"); M[np.arange(n), L] = 1
    for q in range(it):
        M = S @ M
        if q == 5: L5 = M.argmax(1).astype("i1")
    L = np.where(zp, L5, M.argmax(1)).astype("i1")
L = drop(L, {GREEN: 2, RED: 2, WHITE: 1.0, BLACK: .8, GOLD: 1.2, GLOBE: 1.0, RIM: 2}); L = fill(L); L[back] = RIM
# ---- geometric fixes
L[(((L == RED) & (xl < -24) & (zl > 38)) | ((L == GREEN) & (xl < -30.5) & (zl < 58.5))) & ~back] = GOLD      # red loop pipe is cut away (machine_outline.py): its last bits on the cut walls = gold
L[zone((893, 1919, 114)) & (L == GOLD)] = RED                                # red button: baked reflection made its side gold
x_, y_ = [], []                                                         # globe / white ring border: read from the texture along rays round (1165, 1002), then one smooth curve r(angle)
for t in np.arange(40, 179, 1.0):
    for R_ in range(380, 434):
        u_, v_ = int(1165 + R_ * np.cos(np.radians(t))), int(1002 - R_ * np.sin(np.radians(t))); q = f["I"][v_ - 1:v_ + 2, u_ - 1:u_ + 2]; q = q[q >= 0]
        if len(q) > 2 and np.median(C[q, 0]) > .78 and np.median(s[q]) < .2: x_.append(t / 90 - 1); y_.append(R_); break
x_, y_ = np.array(x_), np.array(y_, float); ok = np.ones(len(x_), bool)
for _ in range(6): k_ = np.polyfit(x_[ok], y_[ok], 4); e_ = np.abs(np.polyval(k_, x_) - y_); ok = e_ < max(2.5, 2.5 * np.median(e_[ok]))
rr_ = np.hypot(px - 1165, py - 1002); th_ = np.degrees(np.arctan2(1002 - py, px - 1165)); R_ = np.polyval(k_, np.clip(np.where(th_ < -90, 180, th_), 40, 178) / 90 - 1)
print("globe / ring border r at 178..45 deg", [round(float(np.polyval(k_, t / 90 - 1))) for t in (178, 160, 140, 120, 100, 80, 60, 45)], "points", ok.sum(), "residual px", np.median(e_[ok]).round(2))
q = zdome & np.isin(L, (WHITE, GLOBE)) & (rr_ > R_ - 22); L[q] = np.where(rr_[q] < R_[q], GLOBE, WHITE)
L[(L == BLACK) & zcrack & (dep > 11.95)] = 0; L = fill(L, no=BLACK); L[zcrack & front & (dep > 10.5) & (dep < 11.75) & (N[:, 1] < -.8) & (mx < .1)] = BLACK     # crack: black = floor only
M = np.zeros((n, 9), "f4"); M[np.arange(n), L] = 1
for _ in range(5): M = S @ M
L = M.argmax(1).astype("i1"); L[wall & ((-69 - P[:, :, 1].min(1)) > 3.3)] = 0; L = fill(L, no=RIM); L = drop(L, {GREEN: 2, RED: 2, WHITE: 1.0, BLACK: .8, GOLD: 1.2, GLOBE: 1.0}); L = fill(L); L[back] = RIM      # cut walls: colour of the part, not navy stripes
hk = np.hypot(xl + 37, zl - 89.2); reg = (xl < -22.3) & (zl > 8) & np.where(zl < 89.2, (xl < -30.8) | (hk < 14.3), hk < 14.3) & ~back & (L == RIM)      # no ledge round the hook + lower pipe (machine_outline.py noledge): walls there = colour of the part, not navy stripes
L[reg] = GOLD; L[reg & (xl > -34) & (zl > 58.5) & (zl < 63.5)] = GREEN
np.savez_compressed(W + "machine_labels.npz", L=L, seeds=seeds)
c = comps(L)
for k in range(1, 9):
    q = c[L == k]
    if len(q): u, cnt = np.unique(q, return_counts=True); ar = np.bincount(c, A)[u]; print(f"{NAMES[k]:8s} {A[L == k].sum():8.0f} mm2  islands {len(u)}", np.sort(ar)[::-1][:24].round(1))
I = f["I"]
for nm, l in (("seeds", seeds), ("labels", L)):
    im = np.full(I.shape + (3,), 200, "u1"); sh = .55 + .45 * np.clip(-N @ np.array([-.35, .8, -.45]) * -1, 0, 1); col = PAL[l] * sh[:, None] if nm == "labels" else PAL[l]
    im[I >= 0] = col[I[I >= 0]]; Image.fromarray(im).save(OUT + nm + ".png")
for k in range(1, 9):                                                     # where are the small islands
    for q in np.unique(c[L == k]):
        m = c == q; ar = A[m].sum()
        if ar < 12: print(NAMES[k], round(ar, 1), "px", px[m].mean().round(), py[m].mean().round(), "dep", dep[m].mean().round(1))
