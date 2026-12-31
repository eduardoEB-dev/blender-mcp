"""Gingerbread: 3MF -> raw STL (mm, object coords, NOT the 0.773 plate scale) + Work/gb_mesh.npz.
Run: python -I G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_extract.py [out_root]
out_root default = project folder. Prints dims; expect 71.15 x 21.90 x 90.55, 196549 verts, 393094 tris, 1 shell."""
import re, sys, zipfile, numpy as np
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
OUT = (sys.argv[1].rstrip("/\\") + "/") if len(sys.argv) > 1 else P
z = zipfile.ZipFile(P + "STL/Pan_di_Zenzero_definitivo.3mf")
s = z.read("3D/Objects/object_34.model").decode("utf-8")
V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', s), float)
F = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', s), np.int64)
a = V[F]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
rec = np.zeros(len(F), np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])); rec["n"] = n; rec["v"] = a.reshape(-1, 9)
open(OUT + "STL/Gingerbread_raw.stl", "wb").write(b"\0" * 80 + np.uint32(len(F)).tobytes() + rec.tobytes())
np.savez_compressed(OUT + "Work/gb_mesh.npz", v=V, f=F)
print("verts", len(V), "tris", len(F), "dims", np.ptp(V, axis=0).round(2), "zmin", V[:, 2].min().round(3))
