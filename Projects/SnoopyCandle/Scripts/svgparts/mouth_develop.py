# V4 mouth (user 2026-11-04): unroll real 3D smile outline (outlines.json, skin level) into a flat strip outline that
# bends back into the groove. Chart uv is NOT isometric (7% long), so re-develop: centerline + skin normals -> arc length +
# signed geodesic curvature -> flat curve; each ring point keeps (s, w). Writes mouth_flat.json. Run with system python.
import numpy as np, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "outlines.json")))["Smile"][0]
P, D, UV = (np.array(R[k], float) for k in ("p", "dir", "uv"))


def smooth(a, s):                                              # odd-reflect pad keeps the ends in place
    h = int(4 * s); k = np.exp(-.5 * (np.arange(-h, h + 1) / s) ** 2); k /= k.sum()
    return np.stack([np.convolve(np.pad(a[:, i], h, mode="reflect", reflect_type="odd"), k, "valid") for i in range(a.shape[1])], 1)


us = np.arange(-47, 47.1, 1.0)                                 # bar only; T heads = straight run-out past the ends
near = [np.abs(UV[:, 0] - u) < 0.7 for u in us]
C = smooth(np.array([P[m].mean(0) for m in near]), 5)
N = smooth(np.array([D[m].mean(0) for m in near]), 5)
ext = 14
C = np.vstack([C[0] + (C[0] - C[6]) / 6 * np.arange(ext, 0, -1)[:, None], C, C[-1] + (C[-1] - C[-7]) / 6 * np.arange(1, ext + 1)[:, None]])
N = np.vstack([np.repeat(N[:1], ext, 0), N, np.repeat(N[-1:], ext, 0)]); N /= np.linalg.norm(N, axis=1, keepdims=True)
T = np.gradient(C, axis=0); ds = np.linalg.norm(T, axis=1); T /= ds[:, None]
N -= T * np.sum(N * T, 1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True)
B = np.cross(N, T)
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
kg = np.sum(np.gradient(T, axis=0) * B, 1) / ds                # signed geodesic curvature
th = np.r_[0, np.cumsum((kg[1:] + kg[:-1]) / 2 * np.diff(s))]; th -= th[len(th) // 2]
F = np.c_[np.r_[0, np.cumsum((np.cos(th[1:]) + np.cos(th[:-1])) / 2 * np.diff(s))],
          np.r_[0, np.cumsum((np.sin(th[1:]) + np.sin(th[:-1])) / 2 * np.diff(s))]]
Fn = np.c_[-np.sin(th), np.cos(th)]
out = []
for p in P:
    a, b = C[:-1], C[1:]; ab = b - a
    t = np.clip(np.sum((p - a) * ab, 1) / np.sum(ab * ab, 1), 0, 1)
    q = a + ab * t[:, None]; i = np.argmin(np.linalg.norm(p - q, axis=1)); tt = t[i]
    bv = B[i] * (1 - tt) + B[i + 1] * tt; w = (p - q[i]) @ bv
    out.append(F[i] * (1 - tt) + F[i + 1] * tt + (Fn[i] * (1 - tt) + Fn[i + 1] * tt) * w)
out = np.array(out); out -= (out.min(0) + out.max(0)) / 2
e3 = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum(); e2 = np.linalg.norm(np.roll(out, -1, 0) - out, axis=1).sum()
print(f"centerline {s[-1]:.1f}  perim 3D {e3:.1f} flat {e2:.1f}  flat size {np.ptp(out, axis=0).round(1)}")
json.dump({"p": out.tolist()}, open(os.path.join(HERE, "mouth_flat.json"), "w"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.figure(figsize=(9, 3)); plt.plot(*np.vstack([out, out[:1]]).T, lw=.7); plt.axis("equal"); plt.savefig(os.path.join(HERE, "mouth_flat.png"), dpi=110)
