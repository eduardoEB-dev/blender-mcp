import sys, re, zipfile, numpy as np
from collections import Counter
z = zipfile.ZipFile(sys.argv[1]); s = z.read(sys.argv[2]).decode()
V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', s), float)
T = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', s), int)
print("verts", len(V), "tris", len(T))
# directed edges
d = np.concatenate([T[:, [0,1]], T[:, [1,2]], T[:, [2,0]]])
fid = np.tile(np.arange(len(T)), 3)
und = np.sort(d, 1)
key = und[:,0].astype(np.int64)*10**7 + und[:,1]
uk, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
bad = cnt[inv] != 2
print("edges !=2 faces:", (cnt != 2).sum(), "hist", Counter(cnt.tolist()))
# same-direction duplicates among manifold edges
dk = d[:,0].astype(np.int64)*10**7 + d[:,1]
_, dc = np.unique(dk, return_counts=True)
print("directed dup edges (flipped neighbors):", (dc > 1).sum())
# components via union-find on vertices
p = np.arange(len(V))
def f(a):
    while p[a] != a: p[a] = p[p[a]]; a = p[a]
    return a
for a, b in T[:, [0,1]].tolist() + T[:, [1,2]].tolist():
    ra, rb = f(a), f(b)
    if ra != rb: p[ra] = rb
root = np.array([f(i) for i in range(len(V))])
comp = root[T[:,0]]
cs = Counter(comp.tolist())
print("components", len(cs))
badf = np.unique(fid[bad])
dupset = set(dk[np.isin(dk, _[dc>1])].tolist())
flipf = np.unique(fid[np.isin(dk, list(dupset))]) if dupset else np.array([],int)
for name, fs in (("nonmanifold", badf), ("flipped", flipf)):
    cc = Counter(comp[fs].tolist())
    for c, n in cc.most_common(8):
        vs = V[np.unique(T[comp == c])]
        r = np.hypot(vs[:,0], vs[:,1])
        print(f" {name}: comp tris {cs[c]} bad faces {n} z {vs[:,2].min():.1f}..{vs[:,2].max():.1f} r {r.min():.2f}..{r.max():.2f} y {vs[:,1].min():.1f}..{vs[:,1].max():.1f}")
# signed volume per component
vol = np.einsum('ij,ij->i', V[T[:,0]], np.cross(V[T[:,1]], V[T[:,2]]))/6
neg = [(c, n) for c, n in cs.items() if vol[comp==c].sum() < 0]
print("negative-volume comps:", len(neg), [n for c,n in neg][:20])
