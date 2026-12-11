"""Extra yellow features (2026-12-09): top streaks (left/right wing top rim), bottom border band under Magic, lower swoosh behind stars.
extras(m, H, lab) -> (m_new, [(mask, level_h), ...]); swoosh level 19.0 = full thickness yellow."""
import numpy as np
from scipy import ndimage as nd
from banner_streaks import streaks, st, X0, Z0, NZ
def extras(m, H, lab):
    R_, C_ = np.indices(m.shape); x_ = X0 + C_ * st; z_ = Z0 + (NZ - 1 - R_) * st
    out = streaks(m, H)
    # lower swoosh: raised strip outside m, x 127-155, z 37-43
    s = (~m) & (x_ > 125) & (x_ < 156) & (z_ > 36.5) & (z_ < 43.5) & (H > 20.9)
    L, n = nd.label(s); sz = nd.sum(s, L, range(1, n + 1)); sw = L == (np.argmax(sz) + 1)
    sw = nd.binary_closing(sw, iterations=1); sw = nd.binary_dilation(sw, iterations=1) & (H > 19.6)
    m2 = m | sw
    out.append((sw, 19.6))
    # bottom border band: raised rim along panel bottom, x 106-146.5 (label 15 takes over after)
    band = np.zeros_like(m)
    for c in np.unique(C_[(x_ >= 106) & (x_ <= 150.0) & m]):
        rows = np.nonzero(m[:, c])[0]; r = rows.max()
        ref = [rr for rr in range(r - 25, r - 14) if lab[rr, c] == 0]
        if not ref: continue
        inner = np.median(H[ref, c]); started = False
        for k in range(0, 20):
            h = H[r - k, c]
            if h > inner + 0.35: band[r - k, c] = True; started = True
            elif started: break
            elif k > 6: break
    band = nd.binary_closing(band, structure=np.ones((1, 9), bool)) & m
    band = nd.binary_opening(band, iterations=1) & m
    for a in np.arange(106, 150.0, 4.0):
        cm = band & (x_ >= a) & (x_ < a + 4.0)
        if cm.sum() * st * st < 0.5: continue
        out.append((cm, float(np.percentile(H[cm], 15))))
    return m2, out
