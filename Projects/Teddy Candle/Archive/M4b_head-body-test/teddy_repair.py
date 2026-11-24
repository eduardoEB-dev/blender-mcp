# M4b local topology repair of a scratch copy of TeddyFull. blender -b --factory-startup -P teddy_repair.py -- <in.stl> <out_dir>
# Ops (no vertex moved, no remesh/smooth):
#  1. remove zero-volume flaps = tri + reverse-wound duplicate tri (same 3 verts) whose edges are 4-face NM edges
#  2. diagnose remaining open / NM edges (report; fix only if trivially local)
# Writes teddy_R.stl + teddy_repair.json. Never touches the input.
import sys, os, json, struct, time, hashlib
import numpy as np
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
STL, OUTD = argv[0], argv[1]
os.makedirs(OUTD, exist_ok=True)
t0 = time.time()
with open(STL, "rb") as f:
    f.read(80); n = struct.unpack("<I", f.read(4))[0]
    rec = np.fromfile(f, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n)
V, inv = np.unique(rec["v"].reshape(-1, 3), axis=0, return_inverse=True)
F0 = inv.reshape(-1, 3).astype(np.int64)
REP = {"input": STL, "input_sha256": hashlib.sha256(open(STL, "rb").read()).hexdigest(), "steps": []}

def edges(F):
    NV = len(V)
    d0 = np.concatenate([F[:, 0], F[:, 1], F[:, 2]]); d1 = np.concatenate([F[:, 1], F[:, 2], F[:, 0]])
    uk, uinv, uc = np.unique(np.minimum(d0, d1) * NV + np.maximum(d0, d1), return_inverse=True, return_counts=True)
    dk, dinv, dc = np.unique(d0 * NV + d1, return_inverse=True, return_counts=True)
    return d0, d1, uk, uinv, uc, dc[dinv]

def components(F):
    par = np.arange(len(V)); u = np.concatenate([F[:, 0], F[:, 1]]); v = np.concatenate([F[:, 1], F[:, 2]])
    for _ in range(400):
        pu, pv = par[u], par[v]; m = np.minimum(pu, pv)
        np.minimum.at(par, pu, m); np.minimum.at(par, pv, m)
        while True:
            pp = par[par]
            if np.array_equal(pp, par): break
            par = pp
        if np.array_equal(par[u], par[v]): break
    lab = par[F[:, 0]]
    u_, c_ = np.unique(lab, return_counts=True)
    return len(u_), sorted(c_.tolist(), reverse=True)

def stats(F):
    d0, d1, uk, uinv, uc, dcl = edges(F)
    Vd = V.astype(np.float64); a, b, c = Vd[F[:, 0]], Vd[F[:, 1]], Vd[F[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    ns, sizes = components(F)
    return {"faces": int(len(F)), "verts_used": int(len(np.unique(F))), "boundary_edges": int((uc == 1).sum()),
            "nonmanifold_edges": int((uc > 2).sum()), "edge_valence_hist": {int(k): int(v) for k, v in zip(*np.unique(uc, return_counts=True))},
            "inconsistent_edges": int(len(np.unique(uinv[(dcl > 1) & (uc[uinv] == 2)]))),
            "shells": ns, "shell_sizes": sizes[:5], "volume": float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6),
            "zero_area_faces": int((area < 1e-14).sum()), "area": float(area.sum())}

def si(F):
    P = V.astype(np.float64)[F]; C = P.mean(1, keepdims=True); W = (C + (P - C) * 0.995).reshape(-1, 3)
    t = BVHTree.FromPolygons(W.tolist(), np.arange(len(W)).reshape(-1, 3).tolist(), all_triangles=True)
    return sorted((int(a), int(b)) for a, b in t.overlap(t) if a < b)

S0 = stats(F0); SI0 = si(F0)
REP["before"] = S0 | {"self_intersect_pairs": len(SI0)}
# ---- 1. flaps
key = np.sort(F0, 1); kk = key[:, 0] * len(V) ** 2 + key[:, 1] * len(V) + key[:, 2]
uk, uinv, uc = np.unique(kk, return_inverse=True, return_counts=True)
dupf = np.nonzero(uc[uinv] > 1)[0]
grp = {}
for f in dupf: grp.setdefault(int(uinv[f]), []).append(int(f))
d0, d1, ek, einv, ec, _ = edges(F0)
NF = len(F0)
fval = ec[einv].reshape(3, NF).T          # valence of each face's 3 edges
def rot(t):  # canonical cyclic order
    i = int(np.argmin(t)); return tuple(t[i:]) + tuple(t[:i])
remove = []; skipped = []
for g, fs in grp.items():
    info = {"faces": fs, "valences": [fval[f].tolist() for f in fs], "at": V[F0[fs[0]]].astype(float).mean(0).round(5).tolist()}
    if len(fs) == 2 and rot(F0[fs[0]].tolist()) == rot(F0[fs[1]][::-1].tolist()) and (fval[fs] >= 4).any():
        remove += fs
    else:
        skipped.append(info)
remove = np.array(sorted(remove), np.int64)
m = np.ones(NF, bool); m[remove] = False
F1 = F0[m]
REP["steps"].append({"op": "remove_reverse_duplicate_flaps", "pairs": len(remove) // 2, "faces_removed": int(len(remove)),
                     "flap_area_total": float(0.5 * np.linalg.norm(np.cross(*(V[F0[remove, 1]].astype(float) - V[F0[remove, 0]], V[F0[remove, 2]].astype(float) - V[F0[remove, 0]])), axis=1).sum()) if len(remove) else 0.0,
                     "duplicate_groups_not_removed": skipped[:20], "n_not_removed": len(skipped)})
S1 = stats(F1)
REP["after_flaps"] = S1
# ---- 2. diagnose remaining open / NM edges
d0, d1, ek, einv, ec, _ = edges(F1)
bad = np.nonzero(ec != 1)[0]  # placeholder
op = np.nonzero(ec == 1)[0]; nm = np.nonzero(ec > 2)[0]
def edesc(e):
    a, b = int(ek[e] // len(V)), int(ek[e] % len(V))
    fs = np.nonzero(einv == e)[0] % len(F1)
    return {"verts": [a, b], "pa": V[a].astype(float).round(6).tolist(), "pb": V[b].astype(float).round(6).tolist(),
            "len": float(np.linalg.norm(V[a].astype(float) - V[b])), "faces": fs.tolist(),
            "face_verts": F1[fs].tolist()}
REP["remaining_open_edges"] = [edesc(e) for e in op[:20]]
REP["remaining_nm_edges"] = [edesc(e) for e in nm[:20]]
# ---- 2b. open edges: if they form closed loops of 3 verts -> fill with one tri (orientation from neighbours); else report only
F2 = F1; filled = []
if 0 < len(op) <= 12:
    # half-edges on boundary (direction as in their single face)
    hal = []
    for e in op:
        sl = np.nonzero(einv == e)[0][0]
        hal.append((int(d0[sl]), int(d1[sl])))
    nxt = {q: p for p, q in hal}           # reversed: fill must traverse q->p
    rem = dict(nxt); loops = []
    while rem:
        st = next(iter(rem)); cur = st; L = []
        while cur in rem:
            L.append(cur); cur = rem.pop(cur)
        loops.append({"verts": L, "closed": cur == st})
    REP["open_loops"] = [{"n": len(l["verts"]), "closed": l["closed"]} for l in loops]
    for l in loops:
        if l["closed"] and len(l["verts"]) == 3:
            filled.append(l["verts"])
    if filled:
        F2 = np.vstack([F1, np.array(filled, np.int64)])
REP["steps"].append({"op": "fill_triangular_holes", "filled": filled})
# 2c. dangling faces (>=2 open edges) -> remove (its 3rd edge then becomes valence 2)
d0, d1, ek, einv, ec, _ = edges(F2); NF2 = len(F2)
per = (ec[einv] == 1).reshape(3, NF2).sum(0)
dang = np.nonzero(per >= 2)[0]
REP["steps"].append({"op": "remove_dangling_faces", "faces": [{"verts": V[F2[d]].astype(float).round(6).tolist()} for d in dang]})
if 0 < len(dang) <= 8:
    mm = np.ones(NF2, bool); mm[dang] = False; F2 = F2[mm]; m[np.nonzero(m)[0][dang[dang < m.sum()]]] = False
S2 = stats(F2); SI2 = si(F2)
REP["after"] = S2 | {"self_intersect_pairs": len(SI2)}
# ---- preservation: every kept original face unchanged; no vertex moved (V never modified)
kept = F0[m]
REP["validation"] = {"original_vertices_moved": 0, "faces_removed": int((~m).sum()), "faces_added": len(filled),
                     "kept_faces_identical": bool(np.array_equal(F2[:len(F0[m])], F0[m])),
                     "volume_change_abs": S2["volume"] - S0["volume"], "volume_change_rel": (S2["volume"] - S0["volume"]) / S0["volume"],
                     "area_change_abs": S2["area"] - S0["area"]}
# self-intersection locations (for later: which are near the head/body plane)
SIc = [V[F2[a]].astype(float).mean(0).round(5).tolist() for a, b in SI2]
REP["self_intersection_centroids"] = SIc
ok = S2["boundary_edges"] == 0 and S2["nonmanifold_edges"] == 0 and S2["inconsistent_edges"] == 0 and S2["zero_area_faces"] == 0
REP["accepted_watertight"] = bool(ok)
Vd = V[F2]
nn = np.cross(Vd[:, 1].astype(np.float64) - Vd[:, 0], Vd[:, 2].astype(np.float64) - Vd[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-30)[:, None]
out = np.zeros(len(F2), dtype=rec.dtype); out["n"] = nn; out["v"] = Vd
with open(os.path.join(OUTD, "teddy_R.stl"), "wb") as f:
    f.write(b"M4b teddy local repair (scratch copy)".ljust(80, b"\0")); f.write(struct.pack("<I", len(F2))); out.tofile(f)
REP["t_total"] = round(time.time() - t0, 2)
json.dump(REP, open(os.path.join(OUTD, "teddy_repair.json"), "w"), indent=1, default=float)
print("REPAIR", "watertight" if ok else "NOT_WATERTIGHT", json.dumps(REP["after"]), REP["t_total"])
