# Offline phase A: Original_new = Original with collar zone (r < RMAX, ZMIN < z < ZMAX by face centroid) replaced by pristine
# (re-decimated) faces. Neck split kept: head-side pristine faces attach to Original's upper loop verts, collar-side to new lower
# duplicates, new lower cap (bulge -0.03 mm). Upper cap kept from Original.
import numpy as np, json, sys
from scipy.spatial import cKDTree
from collections import defaultdict
S = r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\146d35e6-28d9-40c2-ad90-75e4b2e9f495\scratchpad"
IN = sys.argv[1] if len(sys.argv) > 1 else S + r"\poly.npz"; OUT = sys.argv[2] if len(sys.argv) > 2 else S + r"\onew.npz"
RMAX, ZMIN, ZMAX = 11.3, 85.0, 99.6
d = np.load(IN); p = np.load(S + r"\pristine.npz")
def polys(L, St, T): return [L[s:s + t] for s, t in zip(St, T)]
VO = d['VO']; PO = polys(d['LO'], d['SO'], d['TO']); VP = p['V']; PP = polys(p['L'], p['S'], p['T'])
NJ = json.load(open(r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_neck_seam.json"))
Lp = np.array(NJ['loop']); lc = Lp.mean(0); ln = np.linalg.svd(Lp - lc)[2][2]; ln *= np.sign(ln[2])
cx, cy = 201.95, 4.98
def cents(V, P): return np.array([V[q].mean(0) for q in P])
cO, cP = cents(VO, PO), cents(VP, PP)
def inroi(c): return (np.hypot(c[:, 0] - cx, c[:, 1] - cy) < RMAX) & (c[:, 2] > ZMIN) & (c[:, 2] < ZMAX)
rO, rP = inroi(cO), inroi(cP)
# upper cap faces in Original
sdO = (VO - lc) @ ln; radO = np.hypot(VO[:, 0] - cx, VO[:, 1] - cy)
tl0 = cKDTree(Lp); dl0, _ = tl0.query(VO); isloopO = dl0 < 1e-4
near = np.where(rO & (np.hypot(cO[:, 0] - cx, cO[:, 1] - cy) < 7.5))[0]
eO = defaultdict(list)
for i in near:
    q = PO[i]
    for a, b in zip(q, np.roll(q, -1)): eO[(min(a, b), max(a, b))].append(i)
adjO = defaultdict(list)
for (a, b), fs in eO.items():
    if isloopO[a] and isloopO[b]: continue
    for x in fs:
        for y in fs:
            if x != y: adjO[x].append(y)
ce = lc + ln * 0.03
s0 = near[np.argmin(np.linalg.norm(cO[near] - ce, axis=1))]; print('cap seed', cO[s0].round(3), 'sd', round(float((cO[s0] - lc) @ ln), 3))
capset = {int(s0)}; st = [int(s0)]
while st:
    x = st.pop()
    for y in adjO[x]:
        if y not in capset: capset.add(y); st.append(y)
cap = np.zeros(len(PO), bool); cap[list(capset)] = True
print('upper cap faces', cap.sum(), 'max |sd|', np.abs(sdO[np.concatenate([PO[i] for i in capset])]).max().round(3), 'max r', radO[np.concatenate([PO[i] for i in capset])].max().round(2))
# loop verts in Original used by upper cap
capv = set(np.concatenate([PO[i] for i in np.where(cap)[0]]).tolist())
tl = cKDTree(Lp); dl, li = tl.query(VO)
upper = {}
for v in capv:
    if dl[v] < 1e-4: upper[int(li[v])] = v
print('upper loop verts found', len(upper), 'of', len(Lp)); assert len(upper) == len(Lp)
# pristine loop verts
dlp, lip = tl.query(VP); ploop = {int(i): int(lip[i]) for i in np.where(dlp < 1e-4)[0]}   # pristine vert -> loop index
print('pristine loop verts', len(ploop)); assert len(ploop) == len(Lp)
# pristine head side: flood within ROI from neck face, not crossing loop edges
edges = defaultdict(list)
for i in np.where(rP)[0]:
    q = PP[i]
    for a, b in zip(q, np.roll(q, -1)): edges[(min(a, b), max(a, b))].append(i)
adj = defaultdict(list)
for (a, b), fs in edges.items():
    if a in ploop and b in ploop: continue
    for x in fs:
        for y in fs:
            if x != y: adj[x].append(y)
radP = np.hypot(cP[:, 0] - cx, cP[:, 1] - cy)
cand = np.where(rP & (radP < 6.2) & (cP[:, 2] > 97.5))[0]; seed = int(cand[np.argmax(cP[cand, 2])]); print('seed', cP[seed].round(2))
head = {seed}; st = [seed]
while st:
    x = st.pop()
    for y in adj[x]:
        if y not in head: head.add(y); st.append(y)
print('pristine roi faces', rP.sum(), 'head side', len(head))
# vertex mapping pristine -> new
tO = cKDTree(VO); dd, ii = tO.query(VP)
newV = [tuple(v) for v in VO]; vm = {}; lower = {}
def vid(pv, headside):
    if pv in ploop:
        li_ = ploop[pv]
        if headside: return upper[li_]
        if li_ not in lower: lower[li_] = len(newV); newV.append(tuple(Lp[li_]))
        return lower[li_]
    if dd[pv] < 1e-4: return int(ii[pv])
    if pv not in vm: vm[pv] = len(newV); newV.append(tuple(VP[pv]))
    return vm[pv]
newP = [list(map(int, q)) for i, q in enumerate(PO) if not rO[i] or cap[i]]
for i in np.where(rP)[0]: newP.append([vid(int(v), i in head) for v in PP[i]])
assert len(lower) == len(Lp), len(lower)
# lower cap: rings to centroid, bulge -0.03 mm (into collar), winding opposite of collar faces at loop
seqv = [lower[k] for k in range(len(Lp))]
eu = defaultdict(list)
for fi, q in enumerate(newP):
    for a, b in zip(q, q[1:] + q[:1]): eu[(a, b)].append(fi)
# collar face uses edge (a,b) directed; cap must use (b,a). check direction of seq
a, b = seqv[0], seqv[1]
fwd = (a, b) in eu
if fwd: seqv = seqv[::-1]          # cap must run opposite to the existing face
K, B = 4, 0.03; cen = Lp.mean(0); rings = [seqv]; m = len(seqv)
for k in range(1, K):
    t = k / K; h = -B * (1 - (1 - t) ** 2); rr = []
    for v in seqv:
        newV.append(tuple(np.array(newV[v]) * (1 - t) + cen * t + ln * h)); rr.append(len(newV) - 1)
    rings.append(rr)
newV.append(tuple(cen - ln * B)); cv = len(newV) - 1
for k in range(K - 1):
    for i in range(m):
        j = (i + 1) % m; newP.append([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]])
for i in range(m): newP.append([rings[-1][i], rings[-1][(i + 1) % m], cv])
# check
eu = defaultdict(int)
for q in newP:
    for a, b in zip(q, q[1:] + q[:1]): eu[(min(a, b), max(a, b))] += 1
cnt = defaultdict(int)
for v in eu.values(): cnt[v] += 1
print('edge use', dict(cnt))
bad = [e for e, v in eu.items() if v != 2]
if bad:
    bv = np.array([newV[a] for a, b in bad]); print('bad edges at', np.round(bv[:10], 2))
# directed check: each directed edge once
de = defaultdict(int)
for q in newP:
    for a, b in zip(q, q[1:] + q[:1]): de[(a, b)] += 1
print('directed dup edges', sum(1 for v in de.values() if v > 1))
# lower cap direction check: cap normal should point toward -ln (down, into collar is +? collar is below cap -> outward of collar top = up)
used = np.zeros(len(newV), bool)
for q in newP: used[q] = True
remap = -np.ones(len(newV), np.int64); remap[used] = np.arange(used.sum())
V2 = np.array(newV)[used]; P2 = [remap[q] for q in newP]
np.savez(OUT, V=V2, L=np.concatenate(P2), T=np.array([len(q) for q in P2]))
print('new mesh', len(V2), 'verts', len(P2), 'faces; was', len(VO), len(PO))
