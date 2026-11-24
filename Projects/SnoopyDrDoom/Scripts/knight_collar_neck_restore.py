# Offline phase C: in body, replace head-side faces in ROI (neck wall, not upper cap) with pristine head-side faces.
import numpy as np, json, sys
from scipy.spatial import cKDTree
from collections import defaultdict
S = r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\146d35e6-28d9-40c2-ad90-75e4b2e9f495\scratchpad"
RMAX, ZMIN, ZMAX = 11.3, 85.0, 99.6
d = np.load(S + r"\body.npz"); p = np.load(S + r"\pristine.npz")
def polys(L, St, T): return [L[s:s + t] for s, t in zip(St, T)]
VO = d['VO']; PO = polys(d['LO'], d['SO'], d['TO']); VP = p['V']; PP = polys(p['L'], p['S'], p['T'])
NJ = json.load(open(r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_neck_seam.json"))
Lp = np.array(NJ['loop']); lc = Lp.mean(0); ln = np.linalg.svd(Lp - lc)[2][2]; ln *= np.sign(ln[2]); cx, cy = 201.95, 4.98
def cents(V, P): return np.array([V[q].mean(0) for q in P])
cO, cP = cents(VO, PO), cents(VP, PP)
def inroi(c): return (np.hypot(c[:, 0] - cx, c[:, 1] - cy) < RMAX) & (c[:, 2] > ZMIN) & (c[:, 2] < ZMAX)
rO, rP = inroi(cO), inroi(cP)
tl = cKDTree(Lp)
def flood(V, P, roi, seed_pred):
    dl, li = tl.query(V); isl = dl < 1e-4
    idx = np.where(roi)[0]; e = defaultdict(list)
    for i in idx:
        q = P[i]
        for a, b in zip(q, np.roll(q, -1)): e[(min(a, b), max(a, b))].append(i)
    adj = defaultdict(list)
    for (a, b), fs in e.items():
        if isl[a] and isl[b]: continue
        for x in fs:
            for y in fs:
                if x != y: adj[x].append(y)
    s0 = seed_pred(idx); out = {s0}; st = [s0]
    while st:
        x = st.pop()
        for y in adj[x]:
            if y not in out: out.add(y); st.append(y)
    return out, isl, li
radO = np.hypot(cO[:, 0] - cx, cO[:, 1] - cy); radP = np.hypot(cP[:, 0] - cx, cP[:, 1] - cy)
def seedO(idx):
    c = idx[(radO[idx] < 6.2)]; return int(c[np.argmax(cO[c, 2])])
def seedP(idx):
    c = idx[(radP[idx] < 6.2)]; return int(c[np.argmax(cP[c, 2])])
headO, islO, liO = flood(VO, PO, rO, seedO); headP, islP, liP = flood(VP, PP, rP, seedP)
print('head faces body', len(headO), 'pristine', len(headP))
# upper cap faces in body = head faces lying near cap plane inside loop -> keep; neck wall faces replaced
sdO = (VO - lc) @ ln
capO = {i for i in headO if np.all(np.abs(sdO[PO[i]]) < 0.3) and np.all(np.hypot(VO[PO[i]][:, 0] - cx, VO[PO[i]][:, 1] - cy) < 6.8) and abs(np.mean(sdO[PO[i]])) < 0.2 and np.all(np.hypot(VO[PO[i]][:, 0]-cx, VO[PO[i]][:, 1]-cy) <= np.max(np.hypot(Lp[:,0]-cx, Lp[:,1]-cy)) + 1e-3)}
# stricter: cap faces = head faces with no vertex above cap plane + 0.06 except loop verts
nearc = np.where(rO & (radO < 7.5))[0]
ce = lc + ln * 0.03
capO, _, _ = flood(VO, PO, rO & (radO < 7.5), lambda idx: int(nearc[np.argmin(np.linalg.norm(cO[nearc] - ce, axis=1))]))
assert not (capO & headO); print('cap faces', len(capO))
print('upper cap faces kept', len(capO))
upperL = {}
for i in capO:
    for v in PO[i]:
        if islO[v]: upperL[int(liO[v])] = int(v)
print('upper loop verts', len(upperL))
assert len(upperL) == len(Lp)
tO = cKDTree(VO); dd, ii = tO.query(VP)
newV = [tuple(v) for v in VO]; vm = {}
def vid(pv):
    if islP[pv]: return upperL[int(liP[pv])]
    if dd[pv] < 1e-4: return int(ii[pv])
    if pv not in vm: vm[pv] = len(newV); newV.append(tuple(VP[pv]))
    return vm[pv]
rm = headO - capO
newP = [list(map(int, q)) for i, q in enumerate(PO) if i not in rm]
for i in headP: newP.append([vid(int(v)) for v in PP[i]])
eu = defaultdict(int); de = defaultdict(int)
for q in newP:
    for a, b in zip(q, q[1:] + q[:1]): eu[(min(a, b), max(a, b))] += 1; de[(a, b)] += 1
cnt = defaultdict(int)
for v in eu.values(): cnt[v] += 1
print('edge use', dict(cnt), 'directed dups', sum(1 for v in de.values() if v > 1))
bad = [e for e, v in eu.items() if v != 2]
if bad: print('bad at', np.round(np.array([newV[a] for a, b in bad[:8]]), 2))
used = np.zeros(len(newV), bool)
for q in newP: used[q] = True
remap = -np.ones(len(newV), np.int64); remap[used] = np.arange(used.sum())
V2 = np.array(newV)[used]; P2 = [remap[q] for q in newP]
np.savez(S + r"\body2.npz", V=V2, L=np.concatenate(P2), T=np.array([len(q) for q in P2]))
print('body2', len(V2), len(P2), 'was', len(VO), len(PO))
