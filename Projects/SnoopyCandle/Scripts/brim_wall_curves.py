# Brim wall (2026-11-15): split ordered brim picks ring into top crease + underside line, resample, save rulings.
#   .venv python brim_wall_curves.py <out.npz> [N]
import sys; sys.path.insert(0, r"G:\Blender\blender-mcp\Projects\Workflows\Seam Cut")
import numpy as np, sc_core
out = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 400
Q = np.asarray(sc_core.order_picks(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Parts\Brim.md")['points'])
K = len(Q); iL = int(np.argmin(Q[:, 0])); iR = int(np.argmax(Q[:, 1]))     # tips: left-most, back-most (R end)
a1 = [(iL + k) % K for k in range((iR - iL) % K + 1)]; a2 = [(iR + k) % K for k in range((iL - iR) % K + 1)][::-1]
A1, A2 = Q[a1], Q[a2]                                                        # both L tip -> R tip
top, bot = (A1, A2) if A1[:, 2].mean() > A2[:, 2].mean() else (A2, A1)
def rs(C, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.linspace(0, s[-1], n)
    C = np.c_[[np.interp(t, s, C[:, j]) for j in range(3)]].T
    for _ in range(4): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4      # light smooth (pick jitter); slivers at wall edge are ~0 vol either way
    return C, s[-1]
T0, lt = rs(top, N); B0, lb = rs(bot, N)
# min-length monotone pairing (DTW) -> shortest wall, no skewed rulings
D = np.linalg.norm(T0[:, None] - B0[None], axis=2); C = np.full((N, N), np.inf); C[0, 0] = D[0, 0]
for i in range(N):
    for j in range(N):
        if i == j == 0: continue
        C[i, j] = D[i, j] + min(C[i-1, j] if i else np.inf, C[i, j-1] if j else np.inf, C[i-1, j-1] if i and j else np.inf)
i, j = N - 1, N - 1; path = [(i, j)]
while i or j:
    c = [(C[i-1, j-1], i-1, j-1) if i and j else (np.inf, 0, 0), (C[i-1, j], i-1, j) if i else (np.inf, 0, 0), (C[i, j-1], i, j-1) if j else (np.inf, 0, 0)]
    _, i, j = min(c); path.append((i, j))
path = path[::-1]; T = T0[[p[0] for p in path]]; B = B0[[p[1] for p in path]]
L = np.linalg.norm(B - T, axis=1)
np.savez(out, T=T, B=B)
print(f"tips L {Q[iL].round(1)} R {Q[iR].round(1)}; top {len(top)} picks {lt:.1f} mm z~{top[:,2].mean():.1f}, bottom {len(bot)} picks {lb:.1f} mm z~{bot[:,2].mean():.1f}; ruling len {L.min():.1f}..{L.max():.1f} median {np.median(L):.1f}")
