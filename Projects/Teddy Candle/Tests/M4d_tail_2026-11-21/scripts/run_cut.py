# M2 cut benchmark harness. blender -b --factory-startup -P run_cut.py -- <stl> <label> <variant> <spec.json> <require_closed 0|1> <outdir>
# spec.json: {"point":[..],"normal":[..],"pick":[..]}. Prototype loaded from a hash-checked scratch copy. Never saves a .blend.
import sys, os, json, time, math, hashlib, ctypes, traceback
sys.dont_write_bytecode = True
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
STL, LABEL, VAR, SPEC, RC, OUTD = argv[0], argv[1], argv[2], argv[3], argv[4] == "1", argv[5]
STEINER = not (len(argv) > 6 and argv[6] == "nosteiner")
EXTRA = json.loads(argv[7]) if len(argv) > 7 else {}      # extra run() kwargs, e.g. {"cap_points": 4000}
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "proto"))  # m3 working copy
import plane_cut as pc
import faulthandler
_FH = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stack_%s_%s.txt' % (argv[1], argv[2])), 'w')
faulthandler.dump_traceback_later(45, repeat=True, file=_FH)
os.makedirs(OUTD, exist_ok=True)
spec = json.load(open(SPEC))
tag = f"{LABEL}_{VAR}"
R = {"label": LABEL, "variant": VAR, "stl": STL, "stl_sha256": hashlib.sha256(open(STL, "rb").read()).hexdigest(),
     "prototype_sha256": hashlib.sha256(open(pc.__file__, "rb").read()).hexdigest(), "prototype_version": pc.VERSION,
     "plane": spec, "nudge_max": 0.0, "steiner": STEINER, "extra_kwargs": EXTRA, "require_closed": RC, "units": "normalized model units (Tripo, max dim ~1)"}

def peak_mem_mb():
    try:
        from ctypes import wintypes
        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                        ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
        k = ctypes.WinDLL("kernel32"); k.GetCurrentProcess.restype = wintypes.HANDLE
        f = k.K32GetProcessMemoryInfo; f.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]; f.restype = wintypes.BOOL
        c = PMC(); c.cb = ctypes.sizeof(PMC); f(k.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return round(c.PeakWorkingSetSize / 2**20, 1)
    except Exception as e:
        return f"n/a ({e})"

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
t0 = time.time()
bpy.ops.wm.stl_import(filepath=STL, use_mesh_validate=False)
src = bpy.context.selected_objects[0]; src.name = f"SRC_{LABEL}"
R["t_import"] = round(time.time() - t0, 2); R["mem_after_import_mb"] = peak_mem_mb()

def arrays(ob):
    me = ob.data; M = np.array(ob.matrix_world)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    co = co @ M[:3, :3].T + M[:3, 3]
    tl = np.empty(len(me.polygons)); me.polygons.foreach_get("loop_total", tl)
    if (tl != 3).any(): me.calc_loop_triangles(); F = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("vertices", F)
    else: F = np.empty(len(me.polygons) * 3, np.int64); me.polygons.foreach_get("vertices", F)
    return co, F.reshape(-1, 3)

def src_hash(ob):
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    pv = np.empty(len(me.polygons) * 3, np.int64); me.polygons.foreach_get("vertices", pv)
    return hashlib.sha256(co.tobytes() + pv.tobytes() + np.array(ob.matrix_world).tobytes()).hexdigest()

def topo(P, F):
    NV = len(P)
    d0 = np.concatenate([F[:, 0], F[:, 1], F[:, 2]]); d1 = np.concatenate([F[:, 1], F[:, 2], F[:, 0]])
    uk, uinv, uc = np.unique(np.minimum(d0, d1) * NV + np.maximum(d0, d1), return_inverse=True, return_counts=True)
    dk, dinv, dc = np.unique(d0 * NV + d1, return_inverse=True, return_counts=True)
    par = np.arange(NV); u = np.concatenate([F[:, 0], F[:, 1]]); v = np.concatenate([F[:, 1], F[:, 2]])
    for _ in range(400):
        pu, pv = par[u], par[v]; m = np.minimum(pu, pv)
        np.minimum.at(par, pu, m); np.minimum.at(par, pv, m)
        while True:
            pp = par[par]
            if np.array_equal(pp, par): break
            par = pp
        if np.array_equal(par[u], par[v]): break
    return {"boundary_edges": int((uc == 1).sum()), "nonmanifold_edges": int((uc > 2).sum()),
            "winding_errors": int(len(np.unique(uinv[(dc[dinv] > 1) & (uc[uinv] == 2)]))),
            "shells": int(len(np.unique(par[F[:, 0]])))}

def si_pairs(P, F, idx=None):
    idx = np.arange(len(F)) if idx is None else idx
    if len(idx) == 0: return []
    X = P[F[idx]]; C = X.mean(1, keepdims=True); W = (C + (X - C) * 0.995).reshape(-1, 3)
    t = BVHTree.FromPolygons(W.tolist(), np.arange(len(W)).reshape(-1, 3).tolist(), all_triangles=True)
    return [(int(idx[a]), int(idx[b])) for a, b in t.overlap(t) if a < b]

P0, F0 = arrays(src)
D = float(np.linalg.norm(P0.max(0) - P0.min(0)))
TOL = max(1e-6 * D, 1.5 * EXTRA.get("snap_rel", 2e-5) * D) if pc.VERSION != "0.1-prototype" else 1e-6 * D
n = np.array(spec["normal"], float); n /= np.linalg.norm(n); p0 = np.array(spec["point"], float)
R["source"] = topo(P0, F0) | {"verts": len(P0), "faces": len(F0)}
vol0 = float(np.einsum("ij,ij->i", P0[F0[:, 0]], np.cross(P0[F0[:, 1]], P0[F0[:, 2]])).sum() / 6)
R["source"]["volume"] = vol0
h_before = src_hash(src)
names = [f"{tag}_pos", f"{tag}_neg"]
print('IMPORT_DONE', R['t_import'], flush=True)
t1 = time.time()
try:
    rep = pc.run(object=src.name, plane={"point": spec["point"], "normal": spec["normal"]}, pick=spec["pick"],
                 names=names, nudge_max=0.0, require_closed=RC, steiner=STEINER, **EXTRA)
    R["outcome"] = "ok"; R["prototype_report"] = rep
except pc.CutRefused as e:
    R["outcome"] = "refused"; R["refusal_kind"] = getattr(e, "kind", None); R["refusal"] = str(e)
except Exception as e:
    R["outcome"] = "error"; R["error"] = traceback.format_exc()
R["t_cut"] = round(time.time() - t1, 2); R["peak_mem_mb"] = peak_mem_mb()
R["source_unchanged"] = src_hash(src) == h_before
R["objects_created"] = sorted(o.name for o in bpy.data.objects if o.name in names)

if R["outcome"] == "ok":
    t2 = time.time()
    parts = {nm: bpy.data.objects[nm] for nm in names}
    V = {}
    allP = []
    for nm, ob in parts.items():
        P, F = arrays(ob)
        st = topo(P, F)
        cr = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ar = 0.5 * np.linalg.norm(cr, axis=1)
        nrm = cr / np.maximum(2 * ar, 1e-30)[:, None]
        s = (P - p0) @ n
        on = np.abs(s) < TOL
        cap = np.nonzero(on[F].all(1) & (np.abs(nrm @ n) > 0.999))[0]
        # cap triangle angles
        X = P[F[cap]]
        L = np.stack([np.linalg.norm(X[:, 1] - X[:, 0], axis=1), np.linalg.norm(X[:, 2] - X[:, 1], axis=1), np.linalg.norm(X[:, 0] - X[:, 2], axis=1)], 1)
        def ang(a, b, c): return np.degrees(np.arccos(np.clip((a * a + b * b - c * c) / np.maximum(2 * a * b, 1e-300), -1, 1)))
        A = np.stack([ang(L[:, 0], L[:, 2], L[:, 1]), ang(L[:, 0], L[:, 1], L[:, 2]), ang(L[:, 1], L[:, 2], L[:, 0])], 1)
        mina = A.min(1)
        vol = float(np.einsum("ij,ij->i", P[F[:, 0]], np.cross(P[F[:, 1]], P[F[:, 2]])).sum() / 6)
        side = np.sign(((P[F[:, 0]] + P[F[:, 1]] + P[F[:, 2]]) / 3 - p0) @ n)
        cap_out = float(np.mean((nrm[cap] @ n) * (-1 if nm.endswith("_pos") else 1) > 0)) if len(cap) else None
        me_ = ob.data
        mi = np.empty(len(me_.polygons), np.int64); me_.polygons.foreach_get("material_index", mi)
        slots = [m.name if m else None for m in me_.materials]
        cut_slot = slots.index("Cut_Surface") if "Cut_Surface" in slots else None
        # polygons (not triangles) -> compare against cap triangle count via polygon list
        tl = np.empty(len(me_.polygons), np.int64); me_.polygons.foreach_get("loop_total", tl)
        mat_check = {"slots": slots, "cut_slot": cut_slot,
                     "faces_in_cut_slot": int((mi == cut_slot).sum()) if cut_slot is not None else 0,
                     "non_cut_faces_in_cut_slot": None}
        near_band = np.abs(s[F]).max(1) < 0.002 * D
        micro = int((near_band & (ar < 1e-9 * D * D)).sum())
        L3 = np.stack([np.linalg.norm(P[F[:, 1]] - P[F[:, 0]], axis=1), np.linalg.norm(P[F[:, 2]] - P[F[:, 1]], axis=1), np.linalg.norm(P[F[:, 0]] - P[F[:, 2]], axis=1)], 1)
        A3 = np.stack([ang(L3[:, 0], L3[:, 2], L3[:, 1]), ang(L3[:, 0], L3[:, 1], L3[:, 2]), ang(L3[:, 1], L3[:, 2], L3[:, 0])], 1).min(1)
        noncap_near = np.setdiff1d(np.nonzero(near_band)[0], cap)
        si = si_pairs(P, F)
        band = np.nonzero((np.abs(s[F]) < 0.01 * D).any(1))[0]
        si_band = si_pairs(P, F, band)
        V[nm] = {"verts": len(P), "faces": len(F), **st, "signed_volume": vol, "cap_faces": int(len(cap)),
                 "cap_area": float(ar[cap].sum()), "cap_normals_outward_frac": cap_out,
                 "cap_min_angle_deg": float(mina.min()) if len(cap) else None,
                 "cap_p5_angle_deg": float(np.percentile(mina, 5)) if len(cap) else None,
                 "cap_tris_lt_1deg": int((mina < 1).sum()), "cap_tris_lt_5deg": int((mina < 5).sum()),
                 "cap_min_area": float(ar[cap].min()) if len(cap) else None,
                 "faces_wrong_side": int((side[np.setdiff1d(np.arange(len(F)), cap)] * (1 if nm.endswith('_pos') else -1) < -0.5).sum()),
                 "self_intersections": len(si), "self_intersections_near_cut": len(si_band),
                 "materials": mat_check, "cap_max_off_plane": float(np.abs(s[F[cap]]).max()) if len(cap) else None,
                 "micro_tris_near_cut(area<1e-9*D^2)": micro,
                 "split_faces_near_cut_min_angle": float(A3[noncap_near].min()) if len(noncap_near) else None,
                 "split_faces_near_cut_lt_1deg": int((A3[noncap_near] < 1).sum())}
        allP.append(P)
    a, b = names
    # caps identical up to winding: compare sorted vertex triples per triangle
    def tri_set(ob):
        P, F = arrays(ob); s = (P - p0) @ n; on = np.abs(s) < TOL
        cr = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        cap = np.nonzero(on[F].all(1) & (np.abs((cr / np.maximum(np.linalg.norm(cr, axis=1), 1e-30)[:, None]) @ n) > 0.999))[0]
        X = np.round(P[F[cap]].astype(np.float32), 7)
        X = np.sort(X.view(np.dtype((np.void, 12))).reshape(len(cap), 3), axis=1)
        return set(X.view(np.dtype((np.void, 36))).reshape(-1).tolist())
    sa, sb = tri_set(parts[a]), tri_set(parts[b])
    Pall = np.vstack(allP).astype(np.float32)
    srcv = np.unique(P0.astype(np.float32), axis=0); outv = np.unique(Pall, axis=0)
    sv_set = srcv.view(np.dtype((np.void, 12))).reshape(-1); ov_set = outv.view(np.dtype((np.void, 12))).reshape(-1)
    missing = int((~np.isin(sv_set, ov_set)).sum())
    newv = outv[~np.isin(ov_set, sv_set)].astype(np.float64)
    off_plane = int((np.abs((newv - p0) @ n) > 1e-6 * D).sum())   # new verts are exact bisect points
    vsum = V[a]["signed_volume"] + V[b]["signed_volume"]
    R["validation"] = {"parts": V, "caps_identical": sa == sb and len(sa) > 0, "cap_tris_A": len(sa), "cap_tris_B": len(sb),
                       "original_verts_missing": missing, "new_verts": int(len(newv)), "new_verts_off_plane": off_plane,
                       "volume_parts_sum": vsum, "volume_rel_error": (vsum - vol0) / vol0,
                       "source_self_intersections": len(si_pairs(P0, F0)),
                       "watertight_both": all(V[x]["boundary_edges"] == 0 and V[x]["nonmanifold_edges"] == 0 for x in names),
                       "winding_ok_both": all(V[x]["winding_errors"] == 0 for x in names),
                       "printable_topology": all(V[x]["boundary_edges"] == 0 and V[x]["nonmanifold_edges"] == 0 and V[x]["winding_errors"] == 0 and V[x]["shells"] >= 1 for x in names)}
    # cap outline isoperimetric (from cap boundary edges of part A)
    R["t_validate"] = round(time.time() - t2, 2)
    # ---------- renders
    sc = bpy.context.scene
    try: sc.render.engine = "BLENDER_WORKBENCH"
    except TypeError as e: print(e)
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = True; sh.cavity_type = "WORLD"
    sc.render.resolution_x = sc.render.resolution_y = 700
    cam_d = bpy.data.cameras.new("cam"); cam_d.type = "ORTHO"; cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    src.color = (0.72, 0.72, 0.74, 1); parts[a].color = (0.85, 0.45, 0.35, 1); parts[b].color = (0.45, 0.6, 0.8, 1)
    ctr = (P0.min(0) + P0.max(0)) / 2
    def shot(name, d, center, size, show):
        for o in bpy.data.objects:
            if o.type == "MESH": o.hide_render = o.name not in show
        d = Vector(d).normalized(); cam.location = Vector(center) + d * D * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam_d.ortho_scale = size; cam_d.clip_end = D * 10
        sc.render.filepath = os.path.join(OUTD, f"{tag}_{name}.png"); bpy.ops.render.render(write_still=True)
    for vn, d in (("front", (0, -1, 0)), ("q34", (0.7, -0.7, 0.35))):
        shot(f"before_{vn}", d, ctr, D * 0.8, {src.name})
        shot(f"after_{vn}", d, ctr, D * 0.8, set(names))
    off = Vector(n * 0.12 * D)
    parts[a].location = parts[a].location + off
    for vn, d in (("front", (0, -1, 0)), ("q34", (0.7, -0.7, 0.35))):
        shot(f"exploded_{vn}", d, ctr + n * 0.06 * D, D * 0.95, set(names))
    parts[a].location = parts[a].location - off
    # cap close-up: cap faces of the neg part, wireframe
    Pb, Fb = arrays(parts[b]); s = (Pb - p0) @ n
    crb = np.cross(Pb[Fb[:, 1]] - Pb[Fb[:, 0]], Pb[Fb[:, 2]] - Pb[Fb[:, 0]])
    capb = np.nonzero((np.abs(s[Fb]) < TOL).all(1) & (np.abs((crb / np.maximum(np.linalg.norm(crb, axis=1), 1e-30)[:, None]) @ n) > 0.999))[0]
    cm = bpy.data.meshes.new("capw"); cm.from_pydata(Pb.tolist(), [], Fb[capb].tolist()); cm.validate()
    cw = bpy.data.objects.new("capw", cm); sc.collection.objects.link(cw); cw.color = (0.1, 0.1, 0.12, 1)
    wm = cw.modifiers.new("w", "WIREFRAME"); wm.thickness = D * 0.0004
    cw.location = Vector(n * D * 0.0005)
    cc = Pb[Fb[capb]].reshape(-1, 3); csz = float(np.ptp(cc, axis=0).max()) * 1.15
    shot("cap", tuple(n), cc.mean(0), csz, {parts[b].name, "capw"})
    # export parts for later fit work (scratch only)
    for nm, ob in parts.items():
        try:
            for o in bpy.data.objects: o.select_set(o is ob)
            bpy.ops.wm.stl_export(filepath=os.path.join(OUTD, f"{nm}.stl"), export_selected_objects=True)
        except Exception as e:
            R.setdefault("export_errors", []).append(str(e))
R["t_total"] = round(time.time() - t0, 2)
json.dump(R, open(os.path.join(OUTD, f"{tag}.json"), "w"), indent=1, default=lambda o: o if isinstance(o, (int, float, str)) else str(o))
print("CUT", tag, R["outcome"], R.get("refusal_kind"), R["t_cut"], "s")
