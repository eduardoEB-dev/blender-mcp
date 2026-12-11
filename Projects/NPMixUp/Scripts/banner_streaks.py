"""Top gold streaks: recessed rim band along top edge of left + right banner wings (below interior by a ~0.9 mm step).
Returns list of (mask, level) chunks; level = low surface h of the band in that chunk."""
import numpy as np
from scipy import ndimage as nd
st, X0, Z0, NZ = 0.2, 74.0, 7.0, 755
RANGES = ((94.6, 121.0, 62.0), (183.6, 203.0, 62.0))   # x0, x1, zmin
def streaks(m, H, maxw=2.6, chunk=4.0):
    R_, C_ = np.indices(m.shape); x_ = X0 + C_ * st; z_ = Z0 + (NZ - 1 - R_) * st
    edt = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * st
    out = []
    for x0, x1, zmin in RANGES:
        sel = m & (x_ >= x0) & (x_ <= x1) & (z_ >= zmin)
        band = np.zeros_like(m)
        for c in np.unique(C_[sel]):
            rows = np.nonzero(sel[:, c])[0]
            if not len(rows): continue
            r = rows.min(); hb = np.median(H[r + 2:r + 5, c])
            for k in range(0, int(maxw / st) + 4):
                if H[r + k, c] > hb + 0.45: break
                band[r + k, c] = True
        band &= sel & (edt <= maxw)
        band = nd.binary_opening(band, iterations=1)
        lab, n = nd.label(band); keep = np.isin(lab, [i + 1 for i, s in enumerate(nd.sum(band, lab, range(1, n + 1))) if s * st * st > 1.0])
        for a in np.arange(x0, x1, chunk):
            cm = keep & (x_ >= a) & (x_ < a + chunk)
            if cm.sum() * st * st < 0.5: continue
            out.append((cm, float(np.percentile(H[cm & (edt > 0.5)], 10))))
    return out
