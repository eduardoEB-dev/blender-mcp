# Step 2 of knight_arm_r_smooth (system python + scikit-image): voxel cape fill + socket cutter in the back wedge.
# In <dir>: orig.npz, armr.npz (old arm), armr_new.npz, wedge.npz. Out: cape_fill.npz, cape_cut.npz (x0 frame).
# fill = wedge & old arm (+0.1 gap) & over 0.15 off new arm & not cape, kept where touching cape, grown 0.2 into cape only.
# close = pockets between cape and hull narrower than ~2.4 filled (wedge, within 1.6 of hull), so cape inner face = smooth 0.2 offset of hull.
# cut = smooth iso surface 0.2 off convex hulls of new arm (shoulder..sleeve, cuff) (distance field), boolean-intersected with wedge in Blender.
import numpy as np, sys
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
SP = sys.argv[1] + '/'; H = 0.1
Wd = np.load(SP + 'wedge.npz'); lo = Wd['V'].min(0) - 1.0; hi = Wd['V'].max(0) + 1.0
lo += np.array([.0173, .0291, .0037]); shape = np.ceil((hi - lo) / H).astype(int); print('grid', shape, lo.round(2))

def vox(f):
    d = np.load(SP + f); V, T = d['V'], d['T']; P = V[T]; acc = np.zeros(shape, np.int32)
    x0 = np.ceil((P[:, :, 0].min(1) - lo[0]) / H).astype(int); x1 = np.floor((P[:, :, 0].max(1) - lo[0]) / H).astype(int)
    y0 = np.ceil((P[:, :, 1].min(1) - lo[1]) / H).astype(int); y1 = np.floor((P[:, :, 1].max(1) - lo[1]) / H).astype(int)
    keep = (x1 >= max(0, 0)) & (x0 < shape[0]) & (y1 >= 0) & (y0 < shape[1]) & (x1 >= x0) & (y1 >= y0)
    for t in np.nonzero(keep)[0]:
        a, b, c = P[t]
        xs = np.arange(max(x0[t], 0), min(x1[t], shape[0] - 1) + 1); ys = np.arange(max(y0[t], 0), min(y1[t], shape[1] - 1) + 1)
        if not len(xs) or not len(ys): continue
        X, Y = np.meshgrid(lo[0] + xs * H, lo[1] + ys * H, indexing='ij')
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12: continue
        l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / den; l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / den; l3 = 1 - l1 - l2
        m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        if not m.any(): continue
        Z = l1 * a[2] + l2 * b[2] + l3 * c[2]; zi = np.ceil((Z[m] - lo[2]) / H).astype(int); xi, yi = np.meshgrid(xs, ys, indexing='ij')
        ok = zi < shape[2]; np.add.at(acc, (xi[m][ok], yi[m][ok], np.clip(zi[ok], 0, None)), 1)
    return (np.cumsum(acc, 2) % 2).astype(bool)

from scipy.spatial import ConvexHull
cR = np.array([-20.82, 21.74, 70.53]); nR = np.array([.593, .12, .796]); nR /= np.linalg.norm(nR)
Va = np.load(SP + 'armr_new.npz')['V']; da = (Va - cR) @ nR
def hull(lo_, hi_, f):
    Ph = Va[(da > lo_) & (da < hi_)]; hh = ConvexHull(Ph); tri = hh.simplices.copy(); c0 = Ph.mean(0)
    for i, t in enumerate(tri):
        if np.cross(Ph[t[1]] - Ph[t[0]], Ph[t[2]] - Ph[t[0]]) @ (Ph[t[0]] - c0) < 0: tri[i] = t[[0, 2, 1]]
    np.savez(SP + f, V=Ph, T=tri)
hull(-13.5, 0.5, 'hull1.npz'); hull(-21.6, -13.7, 'hull2.npz')  # shoulder disc..sleeve, cuff: separate so sleeve back stays on the envelope
Wv = vox('wedge.npz'); Hv = vox('hull1.npz') | vox('hull2.npz'); Ov = vox('orig.npz'); Ao = vox('armr.npz'); An = vox('armr_new.npz')
print('vox', Hv.sum(), Wv.sum(), Ov.sum(), Ao.sum(), An.sum())
Hv |= An  # hull = convex envelopes of new arm d 0.5..-13.5 + -13.7..-21.6 (as Arm_L hull cutter): cape socket follows it, not the arm's grooves
sdn = ndi.distance_transform_edt(~Hv) * H - ndi.distance_transform_edt(Hv) * H
np.savez_compressed(SP + 'sdh.npz', sd=sdn.astype(np.float32), lo=lo, H=H)
sdo = ndi.distance_transform_edt(~Ao) * H - ndi.distance_transform_edt(Ao) * H
# lumps: old arm + old 0.1 gap, beyond hull + 0.15; then grown 0.2 into cape only, so it fuses inside cape, never into air
fill = Wv & (sdo < 0.1) & (sdn > 0.15) & ~Ov
fill = ndi.binary_opening(fill, ndi.generate_binary_structure(3, 1))
lab, nl = ndi.label(fill); touch = np.unique(lab[ndi.binary_dilation(Ov, iterations=2) & fill]); touch = touch[touch > 0]
sizes = ndi.sum(fill, lab, touch); print('fill comps', nl, 'touching cape', len(touch), sorted(sizes.astype(int))[-8:])
fill = np.isin(lab, touch); fill = fill | (ndi.binary_dilation(fill, iterations=2) & Ov & Wv)
# smooth cape inner face: close (cape + lumps + hull grown 0.2) by r 1.2, keep new stuff only in wedge within 1.6 of hull -> ragged pockets next to arm filled
X = Ov | fill | (sdn < 0.2); RC = 1.2
dil = ndi.distance_transform_edt(~X) * H <= RC; clo = ndi.distance_transform_edt(dil) * H > RC; del dil
add = clo & ~X & Wv & (sdn < 1.6); add = add | (ndi.binary_dilation(add, iterations=2) & (Ov | fill)); print('closing adds', int(add.sum()))
fill = fill | add; del clo, X
def mc(field, level, f):
    v, t, _, _ = marching_cubes(np.pad(field, 1, constant_values=field.min() if level > field.min() else 0), level)
    v = (v - 1) * H + lo; np.savez(SP + f, V=v, T=t[:, ::-1]); print(f, len(v), len(t))
mc(ndi.gaussian_filter(fill.astype(np.float32), 1.5), .5, 'cape_fill.npz')
# cutter: inside where sdn < 0.2 (0.2 gap in wedge, deeper than old 0.1 socket so no coincident faces) -> field = 0.1 - sdn, level 0, pad with negative
cut = 0.2037 - ndi.gaussian_filter(sdn, 2.0)
cut = np.pad(cut, 1, constant_values=-1.0)  # off-grid level: edt values hit 0.1 exactly
v, t, _, _ = marching_cubes(cut, 0.0); v = (v - 1) * H + lo; np.savez(SP + 'cape_cut.npz', V=v, T=t[:, ::-1]); print('cut', len(v), len(t))
