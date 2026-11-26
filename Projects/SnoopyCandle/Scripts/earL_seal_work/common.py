import numpy as np, sys
from collections import defaultdict
sys.path.insert(0, 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work')
sys.path.insert(0, 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
SD = 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
N0 = np.array([0.9117, 0.3618, -0.1949]); N0 /= np.linalg.norm(N0)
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
