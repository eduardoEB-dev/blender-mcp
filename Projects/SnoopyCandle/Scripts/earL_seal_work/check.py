# Offline checks on f1 state: integrity, triangle quality, plane continuation, dents, lip/brim untouched, dihedral vs clean ref band.
from common import *
from scipy.spatial import cKDTree
import pickle
from sbuild import load_state
fn = sys.argv[1] if len(sys.argv) > 1 else 'f1'
S, V, PL = load(); P = pickle.load(open(SD + fn + '_patch.pkl', 'rb')); V2, PL2 = load_state(SD + fn + '.npz')
Va = np.vstack([V, P['EBV'], P['NP']]); T = P['T']; L = P['L']; nV = len(V); nB = nV + len(P['EBV'])
# 1 integrity (whole mesh)
cnt = defaultdict(int); dire = defaultdict(int)
for f in PL2:
    for k in range(len(f)):
        a, b = int(f[k]), int(f[(k + 1) % len(f)]); cnt[(min(a, b), max(a, b))] += 1; dire[(a, b)] += 1
bad = sum(1 for c in cnt.values() if c != 2); wind = sum(1 for (a, b), c in dire.items() if c > 1 or (b, a) not in dire)
print('MESH edges %d nonmanifold/open %d winding-bad %d' % (len(cnt), bad, wind))
# 2 triangle quality
p = Va[T]
def angs(p):
    out = []
    for k in range(3):
        a = p[:, (k + 1) % 3] - p[:, k]; b = p[:, (k + 2) % 3] - p[:, k]
        out.append(np.degrees(np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-15), -1, 1))))
    return np.min(out, axis=0)
ma = angs(p); el = np.linalg.norm(p[:, 1] - p[:, 0], axis=1)
wk = np.argsort(ma)[:8]; print('worst slivers', [(round(ma[i], 2), Va[T[i]].mean(0).round(2).tolist()) for i in wk])
print('TRIS %d min angle p1 %.1f min %.2f; edge len p5 %.2f p50 %.2f p95 %.2f' % (len(T), np.percentile(ma, 1), ma.min(), *np.percentile(el, [5, 50, 95])))
# 3 plane: new verts near plane; dents next to old plane boundary
newz = P['NP'][:, 2]; onpl = np.abs(newz - ZP) < 1e-4
print('PLANE new verts on z=%.2f: %d; new verts above plane: %d (max %.4f)' % (ZP, onpl.sum(), (newz > ZP + 1e-4).sum(), newz.max() - ZP))
Lpl = set(int(x) for x in L if Va[x, 2] > ZP - 0.005)
adj = defaultdict(set)
for t in T:
    for k in range(3): adj[t[k]].add(t[(k + 1) % 3]); adj[t[k]].add(t[(k + 2) % 3])
dent = [ZP - Va[y, 2] for x in Lpl for y in adj[x] if y >= nB and Va[y, 2] < ZP - 1e-4]
# dents = plane-boundary verts whose new neighbour went below while the old plane continued outward: only count where old outside face is plane
print('PLANE-boundary new neighbours below plane: %d (these form the crease down the side); depth p50 %.3f' % (len(dent), np.median(dent) if dent else 0))
# 4 kept verts unchanged incl. lip/brim (z>ZP) - compose keeps originals by index order
Zs = set(P['Z'].tolist()); zv = set(int(x) for i in Zs for x in PL[i]); Lset = set(L.tolist())
kept = np.array([i for i in range(nV) if i not in zv or i in Lset])
c0 = Va[L].mean(0); loc = kept[np.linalg.norm(V[kept] - c0, axis=1) < 70]
kd = cKDTree(V2); dk = kd.query(V[loc])[0]
hi = loc[V[loc, 2] > ZP + 0.005]
print('KEPT local verts %d moved>1e-6: %d | lip/brim verts (z>ZP) %d, missing %d' % (len(loc), (dk > 1e-6).sum(), len(hi), (kd.query(V[hi])[0] > 1e-6).sum()))
# 5 dihedral: patch interior vs clean reference band (exterior, 8-14 mm from boundary, below plane)
def dihed(PLx, Vx, faces):
    E = defaultdict(list); N = {}
    for i in faces:
        f = PLx[i]; q = Vx[f]; n = np.cross(q, np.roll(q, -1, 0)).sum(0); N[i] = n / max(np.linalg.norm(n), 1e-15)
        for k in range(len(f)): a, b = int(f[k]), int(f[(k + 1) % len(f)]); E[(min(a, b), max(a, b))].append(i)
    out = []
    for e, fs in E.items():
        if len(fs) == 2: out.append((e, np.degrees(np.arccos(np.clip(N[fs[0]] @ N[fs[1]], -1, 1)))))
    return out
TT = [list(t) for t in T]; dp = dihed(TT, Va, range(len(TT)))
crease = np.array([d for (a, b), d in dp if abs(Va[a, 2] - ZP) < 1e-4 and abs(Va[b, 2] - ZP) < 1e-4])
inner = np.array([d for (a, b), d in dp if not (abs(Va[a, 2] - ZP) < 1e-4 and abs(Va[b, 2] - ZP) < 1e-4) and a >= nB and b >= nB])
kb = cKDTree(Va[L]); fcen = np.array([V[f].mean(0) for f in PL]); nearf = np.nonzero(np.linalg.norm(fcen - c0, axis=1) < 70)[0]
dfb = kb.query(fcen[nearf])[0]
for lo, hi_, lab in [(0.5, 6, 'ring 0.5-6'), (8, 14, 'ref 8-14')]:
    rf = [i for i, d in zip(nearf, dfb) if lo < d < hi_ and i not in Zs and fcen[i, 2] < ZP - 0.3]
    dr = np.array([d for e, d in dihed(PL, V, rf)])
    print('DIHEDRAL %-10s p50 %.2f p95 %.2f max %.1f (n %d)' % (lab, np.median(dr), np.percentile(dr, 95), dr.max(), len(dr)))
print('DIHEDRAL patch interior (side) p50 %.2f p95 %.2f max %.1f (n %d)' % (np.median(inner), np.percentile(inner, 95), inner.max(), len(inner)))
# stitch: dihedral across boundary edges (patch tri vs kept face)
Ebd = defaultdict(list)
for i, f in enumerate(PL2):
    for k in range(len(f)): a, b = int(f[k]), int(f[(k + 1) % len(f)]); Ebd[(min(a, b), max(a, b))].append(i)
remap = {}
kdV2 = cKDTree(V2); bidx = kdV2.query(Va[L])[1]
st = []; stz = []
for a, b in zip(bidx, np.roll(bidx, -1)):
    fs = Ebd[(min(a, b), max(a, b))]
    if len(fs) != 2: continue
    n = []
    for i in fs:
        q = V2[PL2[i]]; nn = np.cross(q, np.roll(q, -1, 0)).sum(0); n.append(nn / max(np.linalg.norm(nn), 1e-15))  # Newell
    st.append(np.degrees(np.arccos(np.clip(n[0] @ n[1], -1, 1)))); stz.append(V2[a, 2])
st = np.array(st); stz = np.array(stz); sb = stz < ZP - 0.005
print('STITCH boundary dihedral: side p50 %.1f p95 %.1f max %.1f (n %d) | plane-edge p50 %.1f p95 %.1f max %.1f (n %d)' % (np.median(st[sb]), np.percentile(st[sb], 95), st[sb].max(), sb.sum(), np.median(st[~sb]), np.percentile(st[~sb], 95), st[~sb].max(), (~sb).sum()))
np.savez(SD + fn + '_check.npz', st=st, stz=stz, stv=V2[bidx])
