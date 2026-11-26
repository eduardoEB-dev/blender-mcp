import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
B = np.load('band.npz'); V = B['V']; T = B['T']; kept = B['kept']; hit = B['hit']; X = B['X']
NN = np.array([0.97491, 0.00208, 0.22257]); NN /= np.linalg.norm(NN)
P = V[T]; c = P.mean(1); h = c @ NN
m = (c[:, 0] > 503) & (c[:, 0] < 522) & (c[:, 2] > 252) & (c[:, 2] < 267) & (c[:, 1] > -26) & (c[:, 1] < 28)
fig, ax = plt.subplots(figsize=(13, 7.5))
def poly(mask, fc, ec, lw, lab, z):
    pc = PolyCollection(P[mask][:, :, [1, 2]], facecolors=fc, edgecolors=ec, linewidths=lw, zorder=z, label=lab); ax.add_collection(pc)
floor = np.abs(h - 552.388) < 0.01
poly(m & ~kept & ~hit, '#cfe3f7', '#7aa6d1', 0.3, 'NEW fill (seal)', 1)
poly(m & kept & ~hit & ~floor, '#e6e6e6', '#9a9a9a', 0.3, 'KEPT original', 1)
poly(m & kept & floor, '#ffe08a', '#c79a00', 0.6, 'KEPT floor-plane strip (h 552.384-552.389)', 2)
poly(m & ~kept & hit, '#f7b267', '#c46a00', 0.5, 'NEW fill hit by cutter', 3)
poly(m & kept & hit, '#e63946', '#7a0010', 0.8, 'KEPT face hit by cutter', 4)
for z, s in ((259.50, 'seal top edge z 259.50 (34 mm)'), (259.62, 'hat seat z 259.62'), (260.62, 'cutter crop cap z 260.62'), (264.98, 'brim underside z 264.98')):
    ax.axhline(z, color='k', lw=0.8, ls='--'); ax.text(-25.5, z + 0.12, s, fontsize=8)

import pickle
G = pickle.load(open('ngons.pkl', 'rb')); HIT = {154733, 154740, 154736, 154701, 154718, 154703}
for vs, kp, nrm, idx in G:
    q = np.array(vs)[:, [1, 2]]; fl = abs(np.dot(nrm, NN)) > 0.999
    fc = '#ffe08a' if (kp and fl) else ('#e6e6e6' if kp else '#cfe3f7'); ec = '#7a0010' if idx in HIT else ('#c79a00' if fl else '#9a9a9a')
    ax.add_patch(plt.Polygon(q, closed=True, fc=fc, ec=ec, lw=1.6 if idx in HIT else 0.4, alpha=0.75 if fl else 0.6, zorder=5 if idx in HIT else 2))
ax.text(-12, 262.3, 'kept floor-plane strip faces 154740 / 154736 / 154733 (h 552.384-552.389, z 259.50-264.98; red outline = cutter touches)', fontsize=8, color='#7a0010')
if len(X): ax.plot(X[:, 1], X[:, 2], '.', color='k', ms=3, label='R1G new crossings (488)', zorder=6)
ax.set_xlim(-26, 28); ax.set_ylim(252, 267); ax.set_aspect('equal'); ax.set_xlabel('world y (mm)'); ax.set_ylabel('world z (mm)')
ax.set_title('Right-ear seal top band, viewed from +x (ear side), faces with centre x 503-522. Sealed head _TMP_Head_V5_EarRSealed', fontsize=10)
ax.legend(fontsize=8, loc='lower right'); fig.tight_layout(); fig.savefig('band_map.png', dpi=115)
# micro section: h offset (um) vs z at y=0 band: kept strip vs cutter cap
L = np.load('loc.npz')
fig, ax = plt.subplots(figsize=(7, 6))
for k, col in (('sealed', 'tab:blue'), ('cutter', 'tab:green'), ('orig', 'tab:orange')):
    VV = L[k + '_V']; TT = L[k + '_T']; PP = VV[TT]; d = PP[:, :, 1]
    s = np.nonzero((d.min(1) < 0) & (d.max(1) > 0))[0]
    for i in s:
        p = PP[i]; dd = d[i]; pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (dd[a] < 0) != (dd[b] < 0): t = dd[a] / (dd[a] - dd[b]); pts.append(p[a] + (p[b] - p[a]) * t)
        if len(pts) != 2: continue
        pts = np.array(pts); hh = (pts @ NN - 552.388) * 1000
        if pts[:, 2].max() < 259.3 or pts[:, 2].min() > 261.2 or np.abs(hh).max() > 40 or pts[:, 0].min() < 500 or pts[:, 0].max() > 515: continue
        ax.plot(hh, pts[:, 2], color=col, lw=2.5 if k == 'cutter' else 1.5, ls='-' if k != 'orig' else ':')
for k, col in (('sealed head (kept strip)', 'tab:blue'), ('cutter seat cap h=552.388', 'tab:green'), ('original head', 'tab:orange')): ax.plot([], [], color=col, label=k)
ax.axhline(260.62, color='k', ls='--', lw=.8); ax.axhline(259.62, color='k', ls='--', lw=.8); ax.axhline(259.50, color='gray', ls=':', lw=.8)
ax.set_xlabel('offset along seat axis from h=552.388 (micrometres)'); ax.set_ylabel('world z (mm)'); ax.set_xlim(-30, 30); ax.set_ylim(259.3, 261.2); ax.grid(alpha=.3)
ax.set_title('Section y=0, magnified 1000x across the seat plane:\nkept floor strip vs cutter seat cap (z 259.50-260.62)', fontsize=10); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig('strip_um.png', dpi=115)
