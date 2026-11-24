# Append logo STL into cup object mesh of a Bambu 3MF (one part, overlapping shells, like Grinch final).
# STL is in cup.stl coords; 3MF cup mesh is shifted by -source_offset_z.
# Run: python -I merge_3mf.py <in.3mf> <logo.stl> <out.3mf>
import sys, re, zipfile, numpy as np
SRC, STL, DST = sys.argv[1:4]
CUP_MODEL = "3D/Objects/object_21.model"
CUP_OBJ = "8"           # model_settings object id of cup
OFFSET_Z = 58.419998168945312

def read_stl(p):
    b = open(p, "rb").read(); n = int.from_bytes(b[80:84], "little")
    a = np.frombuffer(b, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("x", "<u2")]), count=n, offset=84)
    v, idx = np.unique(a["v"].reshape(-1, 3), axis=0, return_inverse=True)
    return v.astype(np.float64), idx.reshape(-1, 3)

v, t = read_stl(STL); v[:, 2] -= OFFSET_Z
zin = zipfile.ZipFile(SRC)
m = zin.read(CUP_MODEL).decode()
nv = m.count("<vertex "); nt0 = m.count("<triangle ")
zs = [float(z) for z in re.findall(r'<vertex [^>]*z="([-\d.e]+)"', m)]
print(f"cup verts {nv} tris {nt0}, z {min(zs):.2f}..{max(zs):.2f}; logo z {v[:,2].min():.2f}..{v[:,2].max():.2f}")
vx = "".join(f'     <vertex x="{a:.6g}" y="{b:.6g}" z="{c:.6g}"/>\n' for a, b, c in v)
tx = "".join(f'     <triangle v1="{a + nv}" v2="{b + nv}" v3="{c + nv}"/>\n' for a, b, c in t)
i = m.index("</vertices>"); i = m.rindex("\n", 0, i) + 1; m = m[:i] + vx + m[i:]
i = m.index("</triangles>"); i = m.rindex("\n", 0, i) + 1; m = m[:i] + tx + m[i:]
nt = nt0 + len(t)

cfg = zin.read("Metadata/model_settings.config").decode()
a = cfg.index(f'<object id="{CUP_OBJ}">'); b = cfg.index("</object>", a)
blk = re.sub(r'face_count="\d+"', f'face_count="{nt}"', cfg[a:b])
cfg = cfg[:a] + blk + cfg[b:]

with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as zout:
    for it in zin.infolist():
        data = m.encode() if it.filename == CUP_MODEL else cfg.encode() if it.filename == "Metadata/model_settings.config" else zin.read(it)
        zout.writestr(it, data, compress_type=zipfile.ZIP_DEFLATED)
print(f"wrote {DST}: cup tris {nt0} -> {nt}")
