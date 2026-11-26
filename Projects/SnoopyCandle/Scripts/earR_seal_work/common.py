import numpy as np, sys
from collections import defaultdict
sys.path.insert(0, 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work')
sys.path.insert(0, 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
SD = 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
N0 = np.array([0.97491, 0.00208, 0.22257]); N0 /= np.linalg.norm(N0)  # right-ear seat normal (out of head)
U = np.cross([0, 0, 1], N0); U /= np.linalg.norm(U); VV = np.cross(N0, U)
ZP = 259.62  # hat-seat plane
def load(fn='s0.npz'):
    S = np.load(SD + fn); lv = S['lv']; PL = [lv[s:s + t] for s, t in zip(S['ls'], S['lt'])]; return S, S['V'], PL
def face_adj(PL, idx):
    E = defaultdict(list)
    for i in idx:
        f = PL[i]
        for k in range(len(f)): a, b = int(f[k]), int(f[(k + 1) % len(f)]); E[(min(a, b), max(a, b))].append(i)
    return E
def comps(PL, idx):
    E = face_adj(PL, idx); nb = defaultdict(list)
    for fs in E.values():
        if len(fs) == 2: nb[fs[0]].append(fs[1]); nb[fs[1]].append(fs[0])
    seen = set(); out = []
    for s in idx:
        if s in seen: continue
        c = [s]; seen.add(s); st = [s]
        while st:
            x = st.pop()
            for y in nb[x]:
                if y not in seen: seen.add(y); st.append(y); c.append(y)
        out.append(c)
    return sorted(out, key=len, reverse=True)

# --- copied helpers (pnormal: under_eyeR_work/lib2; seg_intersections: under_eyeR_work/zone; save_state/compose: eyeR_perim_work/sbuild)
def pnormal(V,f):
    p=V[f]; c=p.mean(0); n=np.zeros(3)
    for k in range(len(f)): n+=np.cross(p[k]-c,p[(k+1)%len(f)]-c)
    return n/max(np.linalg.norm(n),1e-12)
def seg_intersections(P,loop):
    L=np.array(loop); A=P[L]; B=P[np.roll(L,-1)]; n=len(L); hits=0
    r=B-A
    for i in range(n):
        p=A[i]; ri=r[i]
        den=ri[0]*r[:,1]-ri[1]*r[:,0]; qp=A-p
        with np.errstate(divide='ignore',invalid='ignore'):
            t=(qp[:,0]*r[:,1]-qp[:,1]*r[:,0])/den; u=(qp[:,0]*ri[1]-qp[:,1]*ri[0])/den
        m=(np.abs(den)>1e-15)&(t>1e-9)&(t<1-1e-9)&(u>1e-9)&(u<1-1e-9)
        m[i]=False; m[(i+1)%n]=False; m[(i-1)%n]=False
        hits+=int(m.sum())
    return hits//2

def save_state(fn, V, PLs, **extra):
    lt = np.array([len(f) for f in PLs]); ls = np.r_[0, np.cumsum(lt)[:-1]]; lv = np.concatenate(PLs).astype(int)
    np.savez_compressed(fn, V=V, ls=ls, lt=lt, lv=lv, **extra)
def compose(V, PL, P):
    Zs = set(P['Z'].tolist()); V2 = np.vstack([V, P['EBV'], P['NP']])
    kept = [i for i in range(len(PL)) if i not in Zs]
    newPL = [np.asarray(PL[i]) for i in kept]
    # split kept faces along split edges
    E = defaultdict(list)
    for k, f in enumerate(newPL):
        for j in range(len(f)): a, b = int(f[j]), int(f[(j + 1) % len(f)]); E[(min(a, b), max(a, b))].append(k)
    rep = {}
    for (a, b), ids in P['splits'].items():
        ks = E[(min(a, b), max(a, b))]; assert len(ks) == 1, 'split edge owners %d' % len(ks)
        k = ks[0]; f = list(rep.get(k, newPL[k]))
        for j in range(len(f)):
            if f[j] == a and f[(j + 1) % len(f)] == b: f = f[:j + 1] + list(ids) + f[j + 1:]; break
            if f[j] == b and f[(j + 1) % len(f)] == a: f = f[:j + 1] + list(ids[::-1]) + f[j + 1:]; break
        else: raise RuntimeError('split edge not found')
        rep[k] = f
    out = []
    for k, f in enumerate(newPL):
        if k in rep:
            f = rep[k]
            # fan from the vertex opposite the split edge (original corners only)
            orig = [x for x in f if x < len(V)]
            if len(orig) == 3:
                ins = set(x for x in f if x >= len(V)); j = [q for q, x in enumerate(f) if x < len(V)]
                # find corner not adjacent to inserted verts
                for q in j:
                    if f[(q - 1) % len(f)] not in ins and f[(q + 1) % len(f)] not in ins: break
                f = f[q:] + f[:q]
                out += [np.array([f[0], f[m], f[m + 1]]) for m in range(1, len(f) - 1)]
            else: out.append(np.array(f))
        else: out.append(f)
    out += [np.asarray(t) for t in P['T']]
    # drop unused verts (removed zone interior), remap
    used = np.zeros(len(V2), bool)
    for f in out: used[f] = True
    remap = -np.ones(len(V2), int); remap[used] = np.arange(used.sum())
    return V2[used], [remap[f] for f in out], remap

