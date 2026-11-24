import sys, struct, numpy as np
z0 = float(sys.argv[1])
for path in sys.argv[2:]:
    f = open(path, "rb"); f.read(80); m = struct.unpack("<I", f.read(4))[0]
    rec = np.fromfile(f, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=m)
    X = rec["v"].astype(float); D = float(np.linalg.norm(X.reshape(-1, 3).max(0) - X.reshape(-1, 3).min(0)))
    s = X[:, :, 2] - z0
    cr = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ar = 0.5 * np.linalg.norm(cr, axis=1)
    nz = np.abs(cr[:, 2]) / np.maximum(2 * ar, 1e-30)
    cap = (np.abs(s).max(1) < 4e-5) & (nz > 0.999)
    near = (np.abs(s).max(1) < 0.002) & ~cap
    sign = 1 if path.endswith("_pos.stl") else -1
    c = s.mean(1) * sign
    wrong = ~cap & (c < 0)
    L = np.stack([np.linalg.norm(X[:, 1] - X[:, 0], axis=1), np.linalg.norm(X[:, 2] - X[:, 1], axis=1), np.linalg.norm(X[:, 0] - X[:, 2], axis=1)], 1)
    Ls = np.sort(L, 1)
    mina = np.degrees(np.arccos(np.clip((Ls[:, 1]**2 + Ls[:, 2]**2 - Ls[:, 0]**2) / np.maximum(2 * Ls[:, 1] * Ls[:, 2], 1e-300), -1, 1)))
    print(path.split("/")[-2] + "/" + path.split("/")[-1], "| wrong-side faces", int(wrong.sum()), "max centroid depth %.2e" % (-c[wrong].min() if wrong.any() else 0),
          "| split faces near cut: n", int(near.sum()), "area<1e-9D2", int((near & (ar < 1e-9 * D * D)).sum()), "min area %.1e" % ar[near].min(),
          "<1deg", int((near & (mina < 1)).sum()), "min ang %.3f" % mina[near].min())
