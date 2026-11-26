# Feather the lower-EyeR ripple (user 52-vert locator) into the cheek on the sealed state. Moves verts along ax only.
# usage: python feather.py <in_state> <out_state> [CORE=0.8 TAPER=2.5 SMOOTH=2.0]
import sys
from sbuild import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
kw = dict(a.split('=') for a in sys.argv[3:]); CORE = float(kw.get('CORE', 0.8)); TAPER = float(kw.get('TAPER', 2.5)); SMOOTH = float(kw.get('SMOOTH', 2.0))
fin, fout = sys.argv[1], sys.argv[2]
D = load_parts(); c0, ax, b1, b2, R = frame()
V, PL = load_state(SD + fin); oid = np.load(SD + fin)['oid']
Sel = np.load(SD + 'sel52.npz'); assert np.allclose(V[Sel['idx']], Sel['co'])
th, rho, h, _ = polar(V, c0, ax, b1, b2, R); Y = V - c0; P2 = np.c_[Y @ b1, Y @ b2]
near = np.linalg.norm(Y, axis=1) < 30
# region: lower EyeR exterior, front layer
reg = near & (rho > -0.2) & (rho < 9) & (th > -175) & (th < -55) & (h > -8)
# protect: verts touching eye parts / nose (none expected on the sealed skin) and EyeL
kd = eye_samples(D, (1, 2, 3, 4, 5)); ed = np.full(len(V), 99.); ed[reg] = kd.query(V[reg])[0]
from scipy.spatial import cKDTree
kdS = cKDTree(P2[Sel['idx']]); dsel = np.full(len(V), 99.); dsel[reg] = kdS.query(P2[reg])[0]
core = reg & (dsel < CORE)
w = np.clip(1 - (dsel - CORE) / TAPER, 0, 1); w = w * w * (3 - 2 * w); w[~reg] = 0; w[core] = 1
fitm = reg & (dsel > CORE) & (dsel < CORE + TAPER + 4) & (ed > 0.3)
rbf = RBFInterpolator(P2[fitm], h[fitm], kernel='thin_plate_spline', smoothing=SMOOTH, neighbors=300)
mv = w > 0
hf = rbf(P2[mv]); dh = w[mv] * (hf - h[mv])
mvp = ed[mv] > 0.3; dh[~mvp] = 0
V2 = V.copy(); V2[np.nonzero(mv)[0]] += np.outer(dh, ax)
print('moved verts %d (core %d), |dh| p50 %.3f p95 %.3f max %.3f; fit samples %d' % ((np.abs(dh) > 1e-6).sum(), core.sum(), np.median(np.abs(dh)), np.percentile(np.abs(dh), 95), np.abs(dh).max(), fitm.sum()))
# ripple metric: residual from a strongly smoothed fit over the whole region, before/after
def resid(VV):
    hh = (VV - c0) @ ax; m = reg & (ed > 0.3)
    r2 = RBFInterpolator(P2[m], hh[m], kernel='thin_plate_spline', smoothing=20.0, neighbors=300)
    out = np.zeros(len(VV)); out[m] = hh[m] - r2(P2[m]); return out, m
r0, m0 = resid(V); r1, _ = resid(V2)
band = m0 & (dsel < CORE + 0.5)
ringb = m0 & (dsel > CORE + TAPER) & (dsel < CORE + TAPER + 3)
print('ripple residual in located band: before rms %.3f max %.3f -> after rms %.3f max %.3f | ref cheek ring rms %.3f' % (
    np.sqrt((r0[band] ** 2).mean()), np.abs(r0[band]).max(), np.sqrt((r1[band] ** 2).mean()), np.abs(r1[band]).max(), np.sqrt((r1[ringb] ** 2).mean())))
# dihedral before/after in band
def dih(VV):
    F = [i for i, f in enumerate(PL) if (w[f] > 0).any() and len(f) == 3]
    N = {i: np.cross(VV[PL[i][1]] - VV[PL[i][0]], VV[PL[i][2]] - VV[PL[i][0]]) for i in F}
    for i in F: N[i] /= max(np.linalg.norm(N[i]), 1e-12)
    E = edges_of(PL, F); a = [np.degrees(np.arccos(np.clip(N[x] @ N[y], -1, 1))) for x, y in (fs for fs in E.values() if len(fs) == 2)]
    nax = min(N[i] @ ax for i in F)
    return np.percentile(a, 95), max(a), nax
print('feather area dihedral p95/max/min n.ax: before %.1f / %.1f / %.2f  after %.1f / %.1f / %.2f' % (dih(V) + dih(V2)))
# eye/nose distance: moved verts must not enter any part
for k in (3, 4, 5):
    Vk, Tk = tri_mesh(D, k); Q = V2[mv]; wi = winding(Q, Vk, Tk, chunk=2000) > 0.5; w0 = winding(V[mv], Vk, Tk, chunk=2000) > 0.5
    print('part %d: moved verts inside before %d after %d' % (k, w0.sum(), wi.sum()))
S_ = np.load(SD + fin); np.savez_compressed(SD + fout, V=V2, ls=S_['ls'], lt=S_['lt'], lv=S_['lv'], oid=S_['oid'])
# map
F = [i for i, f in enumerate(PL) if reg[f].all() and rho[f].max() < 8 and len(f) == 3]
fig, axs = plt.subplots(1, 2, figsize=(22, 9))
for a_, rr, t in [(axs[0], r0, 'before'), (axs[1], r1, 'after')]:
    pc = PolyCollection([np.c_[th[PL[i]], rho[PL[i]]] for i in F], array=np.array([rr[PL[i]].mean() for i in F]), cmap='RdBu_r', edgecolors='k', linewidths=0.1); pc.set_clim(-0.25, 0.25)
    a_.add_collection(pc); plt.colorbar(pc, ax=a_); a_.plot(th[Sel['idx']], rho[Sel['idx']], 'g.', ms=4)
    a_.set_xlim(-175, -55); a_.set_ylim(-0.3, 8); a_.set_title('residual vs smooth fit (mm), %s' % t)
plt.tight_layout(); plt.savefig(SD + 'feather_map.png', dpi=50)
