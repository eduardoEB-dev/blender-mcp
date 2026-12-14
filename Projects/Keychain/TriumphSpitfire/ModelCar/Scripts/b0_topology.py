"""Quick topology triage of the GLB (standalone numpy/scipy): open/non-manifold edges, shells, volumes.
Feeds BODY_PLAN.md boolean feasibility. Formal G1 = Qwen Q2 (qa_check). Usage: python -I b0_topology.py <ModelCar dir>
Writes Data/b0_topology.json. Frame: MASTER (mm, FRONT=-Y, +X car left, ground 0)."""
import sys, os, json, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT = sys.argv[1]
b = open(os.path.join(ROOT, "GLB", "Spitfire v1.glb"), "rb").read(); jl = struct.unpack("<I", b[12:16])[0]
j = json.loads(b[20:20 + jl]); b0 = 20 + jl + 8; pr = j["meshes"][0]["primitives"][0]
def acc(i, dt, n):
    a = j["accessors"][i]; bv = j["bufferViews"][a["bufferView"]]
    return np.frombuffer(b, dt, a["count"] * n, b0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0))
p = acc(pr["attributes"]["POSITION"], "<f4", 3).reshape(-1, 3).astype(float)
v = np.column_stack([240 * p[:, 0], -240 * p[:, 2], 240 * p[:, 1]])
ia = j["accessors"][pr["indices"]]; f = acc(pr["indices"], {5125: "<u4", 5123: "<u2"}[ia["componentType"]], 1).reshape(-1, 3).astype(np.int64)
# weld exact-duplicate positions (glTF splits verts by normal)
u, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); inv = inv.ravel(); F = inv[f]
nv = len(u)
e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
key = e[:, 0] * nv + e[:, 1]; _, cnt = np.unique(key, return_counts=True)
degen = int(((F[:, 0] == F[:, 1]) | (F[:, 1] == F[:, 2]) | (F[:, 0] == F[:, 2])).sum())
# shells by shared vertices
r = np.repeat(np.arange(len(F)), 3); g = coo_matrix((np.ones(len(r)), (r, F.ravel())), shape=(len(F), nv)).tocsr()
ncomp, lab = connected_components(g @ g.T if False else coo_matrix((np.ones(len(F)*2), (np.r_[F[:,0],F[:,1]], np.r_[F[:,1],F[:,2]])), shape=(nv, nv)), directed=False)
fl = lab[F[:, 0]]
a, bb, c = u[F[:, 0]], u[F[:, 1]], u[F[:, 2]]
vol6 = np.einsum("ij,ij->i", a, np.cross(bb, c))
shells = []
for k in np.argsort(-np.bincount(fl))[:15]:
    m = fl == k
    if not m.any(): continue
    pts = u[np.unique(F[m])]
    shells.append({"tris": int(m.sum()), "volume_mm3": round(float(vol6[m].sum() / 6), 1),
                   "bbox_min": np.round(pts.min(0), 2).tolist(), "bbox_max": np.round(pts.max(0), 2).tolist()})
res = {"welded_verts": int(nv), "split_verts_in_glb": int(len(v)), "tris": int(len(F)), "degenerate_tris": degen,
       "edges": int(len(cnt)), "open_edges(1 face)": int((cnt == 1).sum()), "manifold_edges(2)": int((cnt == 2).sum()),
       "nonmanifold_edges(>2)": int((cnt > 2).sum()), "shells": int(ncomp), "total_signed_volume_mm3": round(float(vol6.sum() / 6), 1),
       "largest_shells": shells}
json.dump(res, open(os.path.join(ROOT, "Data", "b0_topology.json"), "w"), indent=1)
print(json.dumps({k: res[k] for k in res if k != "largest_shells"}), "\n", json.dumps(shells[:8]))
