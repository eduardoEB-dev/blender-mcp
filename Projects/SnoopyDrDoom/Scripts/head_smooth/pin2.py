import numpy as np, json, re, sys
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
R = float(sys.argv[1])
d = np.load('Clean_Head.npz'); H = d['V']; F = d['F']; n = len(H)
c = np.load('contact.npy')
neck = (H[:, 2] < 170.5) & (np.linalg.norm(H[:, :2] - [201.5, -154.0], axis=1) < 7.5)
txt = open(r'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Smooth/Head.md').read()
groups = [np.array(json.loads(m.group(0))) for m in re.finditer(r'\[\[.*?\]\]', txt, re.S)]
names = ['nose', 'L eye+brow', 'R brow', 'R eye']
t = cKDTree(H); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
pin = c | neck
for nm, g in zip(names, groups):
    ring = np.zeros(n, bool)
    for idx in t.query_ball_point(g, R): ring[idx] = True
    k = ~(ring[E[:, 0]] | ring[E[:, 1]]); e = E[k]
    nc, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
    cnt = np.bincount(l[~ring], minlength=nc); big = np.argmax(cnt)
    enc = (~ring) & (l != big) & (cnt[l] < 5000)
    print('%-11s ring %4d enclosed %5d' % (nm, ring.sum(), enc.sum()))
    pin |= ring | enc
U = np.array(json.load(open('userpts.json'))) + [float(H[:, 0].max() - H[:, 0].min()) + 10, 0, 0]
old = np.load('pin_final.npy')
print('pinned', pin.sum(), '(was %d)' % old.sum(), 'new-only', (pin & ~old).sum(), 'dropped', (old & ~pin).sum())
_, iu = t.query(U); print('user nose pts: nearest orig vert pinned', pin[iu].sum(), 'of', len(U))
np.save('pin_v2.npy', pin | old)
