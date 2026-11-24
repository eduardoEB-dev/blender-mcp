# Snap verts to 1e-3 mm, drop collapsed tris + paired duplicate tris (fins left by float32 weld) from a binary STL in place. args: stl paths. System python.
import numpy as np, struct, sys
for f in sys.argv[1:]:
    b = open(f, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
    dt = np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]); a = np.frombuffer(b, dt, n, 84)
    a = a.copy(); a["v"] = np.round(a["v"], 3)
    _, inv = np.unique(a["v"].reshape(-1, 3), axis=0, return_inverse=True)
    k = np.sort(inv.reshape(-1, 3), axis=1)
    _, ti, c = np.unique(k, axis=0, return_inverse=True, return_counts=True)
    keep = (c[ti] == 1) & (k[:, 0] != k[:, 1]) & (k[:, 1] != k[:, 2])
    open(f, "wb").write(b[:80] + struct.pack("<I", int(keep.sum())) + a[keep].tobytes())
    print(f, "removed", int((~keep).sum()), "tris")
