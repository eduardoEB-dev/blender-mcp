"""Ribbon.glb -> Work/ribbon_glb_hf.npz: front height map H (mm from the flat back, 0 = outside), RES mm/px, in the SVG ribbon frame (x right, z up), bbox-fitted to Work/ribbon_silhouette.wkt.
Run: python -I Scripts/ribbon_glb_heightmap.py"""
import json, struct, numpy as np
from shapely import wkt
from PIL import Image
P = "G:/Blender/blender-mcp/Projects/NPMixUp"; RES = 0.1; PAD = 20
f = open(P + "/TripoExports/Ribbon/Ribbon.glb", "rb").read(); n = struct.unpack("<I", f[12:16])[0]; J = json.loads(f[20:20 + n]); B = f[28 + n:]
def acc(i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    dt = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    return np.frombuffer(B, dt, a["count"] * k, o).reshape(-1, k)
print("nodes", [{k: v for k, v in q.items() if k != "name"} for q in J["nodes"]], "prims", [len(m["primitives"]) for m in J["meshes"]])
pr = J["meshes"][0]["primitives"][0]; V = acc(pr["attributes"]["POSITION"]).astype(float); T = acc(pr["indices"]).reshape(-1, 3)
print("V", len(V), "T", len(T), "min", V.min(0), "max", V.max(0))
b = wkt.loads(open(P + "/Work/ribbon_silhouette.wkt").read()).bounds; print("ours", b)
ax = np.argsort(-np.ptp(V, axis=0)); print("axes wide/high/deep", ax)
W = b[2] - b[0]; Hh = b[3] - b[1]; lo, hi = V.min(0), V.max(0); KZ = W / (hi[0] - lo[0])        # depth scaled like the width
X = (V[:, 0] - lo[0]) / (hi[0] - lo[0]) * W + b[0]; Z = (V[:, 1] - lo[1]) / (hi[1] - lo[1]) * Hh + b[1]; D = (V[:, 2] - lo[2]) * KZ
w, h = int(W / RES) + 2 * PAD, int(Hh / RES) + 2 * PAD; x0, z0 = b[0] - PAD * RES, b[1] - PAD * RES
H = np.full((h, w), -1.0); rng = np.random.default_rng(0); A, Bb, C = [np.c_[X, Z, D][T[:, i]] for i in range(3)]
size = np.maximum.reduce([np.abs(A - Bb).max(1), np.abs(Bb - C).max(1), np.abs(A - C).max(1)]); print("edge mm: median", np.median(size), "max", size.max())
for k in range(24):                                                              # splat random points on every tri, keep the front-most
    u = rng.random((len(T), 2)); m = u.sum(1) > 1; u[m] = 1 - u[m]
    if k == 0: u[:] = 1 / 3
    q = A + u[:, :1] * (Bb - A) + u[:, 1:] * (C - A)
    np.maximum.at(H, (np.floor((q[:, 1] - z0) / RES).astype(int), np.floor((q[:, 0] - x0) / RES).astype(int)), q[:, 2])
np.savez_compressed(P + "/Work/ribbon_glb_hf.npz", H=H.astype("f4"), x0=x0, z0=z0, res=RES)
print("H", H.shape, "range", H.max(), "inside px", (H >= 0).sum())
O = P + "/Renders/2026-12-10_ribbon-update/"
Image.fromarray((np.clip(H / H.max(), 0, 1) * 255).astype("u1")[::-1]).save(O + "glb_height.png")
gy, gx = np.gradient(H, RES); nn = np.dstack([-gx, -gy, np.ones_like(gx)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); L = np.array([-.5, .6, .62]); L /= np.linalg.norm(L)
Image.fromarray((np.clip(nn @ L, 0, 1) * 220 + 25).astype("u1")[::-1]).save(O + "glb_shade.png")
for zc in (68, 55, 40, 25, 12):
    r = H[int((zc - z0) / RES)]; print("z", zc, " ".join(f"{r[int((x - x0) / RES)]:.1f}" for x in np.arange(-74, 76, 4)))
