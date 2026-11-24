# Lay an object on a face: rotate its build item so a face normal (current plate frame) points down, keep plate XY
# center, drop to bed. "auto" = largest planar face cluster. Rotation is about the item, so all parts move together.
# python -I orient_objects.py <src.3mf> <dst.3mf> "<id>:auto;<id>:nx,ny,nz;..."
import zipfile, re, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tmf_common as tc
src, dst, spec = sys.argv[1], sys.argv[2], sys.argv[3]
z = zipfile.ZipFile(src); W = tc.world_parts(z)
main = z.read("3D/3dmodel.model").decode()

def largest_plane(v, t):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    cr = np.cross(b - a, c - a); ar = np.linalg.norm(cr, axis=1) / 2; n = cr / np.maximum(ar[:, None] * 2, 1e-12)
    key = np.c_[np.round(n * 40), np.round((n * a).sum(1) / 0.3)]          # ~1.4 deg / 0.3 mm plane bins
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    k = np.argmax(np.bincount(inv, ar)); m = inv == k
    nn = (n[m] * ar[m, None]).sum(0); return nn / np.linalg.norm(nn), ar[m].sum()

def to_down(n):
    d = np.array([0, 0, -1.0]); ax = np.cross(n, d); s, c = np.linalg.norm(ax), n @ d
    if s < 0.02: return np.eye(3) if c > 0 else np.diag([1.0, -1, -1])     # ~down already / clean flip about X
    k = ax / s; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K

for e in spec.split(";"):
    oid, nv = e.split(":")
    V = np.vstack([p[1] for p in W[oid]])
    if nv == "auto":
        v, t = W[oid][0][1], W[oid][0][2]; n, area = largest_plane(v, t)
    else:
        n = np.array([float(x) for x in nv.split(",")]); n /= np.linalg.norm(n); area = float("nan")
    R = to_down(n)
    m = re.search(r'<item objectid="%s"[^>]*?transform="([^"]+)"' % oid, main)
    M = tc._mat(m.group(1)); c0 = (V.min(0) + V.max(0)) / 2
    Vn = (V - M[:3, 3]) @ R.T                                                # rotate about item origin
    c1 = (Vn.min(0) + Vn.max(0)) / 2
    T = np.array([c0[0] - c1[0], c0[1] - c1[1], -Vn[:, 2].min()])
    L = R @ M[:3, :3]
    tr = " ".join(f"{x:.9g}" for x in list(L.T.reshape(-1)) + list(T))     # column -> 3mf row-vector order
    main = main.replace(m.group(0), m.group(0).replace(m.group(1), tr))
    print(f"[{oid}] face {n.round(3)} ({area:.0f} mm2) down -> ext {np.ptp(Vn, 0).round(1)}")
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.filename.endswith(".gcode") or i.filename.endswith(".gcode.md5"): continue
        o.writestr(i, main.encode() if i.filename == "3D/3dmodel.model" else z.read(i.filename))
print("written", dst)
