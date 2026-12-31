"""Merged elf faces: black + eye white = straight-down inlays (own parts, .9 mm deep) instead of paint, so no black runs under the beige (grey shadows, photo 2026-12-16).
After s55_split_plates.py:  python -I Scripts/s55_face_inlay.py   (2D, then calls headless Blender on itself) -> Work/s55_Sm*Face{,Wh,Bk}.npz, plan parts updated"""
import sys, json, subprocess, numpy as np
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; W = R + "Work/"; K = .55; DEEP = .9
try: import bpy
except ImportError: bpy = None
if bpy is None:
    import shapely
    from shapely.geometry import Polygon
    from scipy import ndimage as nd
    import contourpy
    def polys(mask, px, x0, z0):
        g = nd.gaussian_filter(np.pad(mask, 2).astype(float), 1.0); n = g.shape; X = (x0 + (np.arange(n[1]) - 2) * px) * K; Z = (z0 + (np.arange(n[0]) - 2) * px) * K
        out = shapely.Polygon()
        for r in contourpy.contour_generator(X, Z, g).lines(.5):
            if len(r) > 3: out = out.symmetric_difference(Polygon(r).buffer(0))
        return out
    J = {}
    for e in ("ElfGirl", "ElfBoy"):
        q = np.load(W + f"puzzle_map_{e}.npz"); N = [str(v) for v in q["names"]]; C = q["C"]; px, x0, z0 = [float(q[k]) for k in ("px", "x0", "z0")]
        own = np.load(W + f"split55_near_{e}.npz")["Face"]
        V = np.load(W + f"s55_Sm{e[3:]}Face.npz"); lo, hi = V["V"].min(0) / K, V["V"].max(0) / K; zz, xx = np.indices(C.shape); xx = x0 + xx * px; zz = z0 + zz * px
        mx, mz = {"ElfGirl": (90.4, 121.2), "ElfBoy": (86.6, 117.7)}[e]; box = (xx > lo[0]) & (xx < hi[0]) & (zz > lo[2] + 18) & (zz < hi[2])
        L, n = nd.label((C == N.index("NP5_Black")) & box); m = L[(np.hypot(xx - mx, zz - mz) < 1.5) & (L > 0)]; eye = (L > 0) & (L != np.bincount(m).argmax()); bk = L > 0          # mouth black = inlay too (user 2026-12-16, burlywood skin)
        L, n = nd.label((C == N.index("NP5_White")) & box); near = nd.binary_dilation(eye, iterations=3); wh = np.isin(L, np.setdiff1d(np.unique(L[near]), 0))
        wh |= (C == N.index("NP5_Red")) & (np.hypot(xx - mx, zz - mz) < 7) & nd.binary_fill_holes(nd.binary_closing(bk | (C == N.index("NP5_Red")), iterations=3)) & (own >= 0)      # tongue, printed white
        B, H = polys(bk, px, x0, z0), polys(wh, px, x0, z0); H = H.buffer(.1).intersection(polys(bk | wh, px, x0, z0))
        for c, G in (("Bk", B), ("Wh", H)):
            G = G.simplify(.004).buffer(0); out = []
            for p in (G.geoms if hasattr(G, "geoms") else [G]):
                if p.geom_type != "Polygon" or p.area < .02: continue
                p = shapely.set_precision(p, 1e-4)
                for p in (p.geoms if hasattr(p, "geoms") else [p]):
                    t = shapely.constrained_delaunay_triangles(p); out.append({"tris": [list(map(list, u.exterior.coords[:3])) for u in t.geoms], "rings": [list(map(list, r.coords[:-1])) for r in [p.exterior, *p.interiors]]})
            J[f"Sm{e[3:]}Face{c}"] = out; print(e, c, len(out), "shapes, mm2", round(G.area, 2))
    json.dump(J, open(W + "s55_face_inlay.json", "w"))
    r = subprocess.run(["C:/Program Files/Blender Foundation/Blender 5.1/blender.exe", "-b", "--factory-startup", "-P", __file__], capture_output=True, text=True); print("\n".join(l for l in (r.stdout + r.stderr).splitlines() if l.startswith(("INLAY", "Trace", "  File")) or "Error" in l))
    if "INLAY DONE" not in r.stdout: sys.exit("FAIL blender")
    import os, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from s55_unpinch import fix
    for k in J:                                                   # weld + split pinched edges
        q = np.load(W + f"s55_{k}.npz"); V, i = np.unique(q["V"].round(5), axis=0, return_inverse=True); T = i.reshape(-1)[q["T"]]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; V, T = fix(V, T)
        c = collections.Counter(tuple(sorted(x)) for t in T.tolist() for x in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))); print(k, "edges not shared by 2:", sum(v != 2 for v in c.values())); np.savez(W + f"s55_{k}.npz", V=V, T=T, M=np.zeros(len(T), int), names=q["names"])
    P = json.load(open(W + "s55_split_plans.json"))
    for k in ("SmGirlFace", "SmBoyFace"): P["parts"][k] = [k, k + "Wh", k + "Bk"]       # later part wins where they overlap
    json.dump(P, open(W + "s55_split_plans.json", "w"))
else:
    import bmesh
    J = json.load(open(W + "s55_face_inlay.json")); bpy.ops.wm.read_factory_settings(use_empty=True)
    def obj(n, V, T): me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o
    def boo(t, c, op): m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"; bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name)
    def prism(P, a, b):
        B = bmesh.new()
        for p in P:
            d = {}
            def v(q, y):
                k = (round(q[0], 4), round(q[1], 4), y)
                if k not in d: d[k] = B.verts.new((q[0], y, q[1]))
                return d[k]
            for t in p["tris"]: B.faces.new([v(q, a) for q in t]); B.faces.new([v(q, b) for q in t[::-1]])
            for r in p["rings"]:
                for c, e in zip(r, r[1:] + r[:1]): B.faces.new((v(c, a), v(e, a), v(e, b), v(c, b)))
        bmesh.ops.recalc_face_normals(B, faces=B.faces[:]); bmesh.ops.triangulate(B, faces=B.faces[:]); print("INLAY prism nonmanifold", sum(not e.is_manifold for e in B.edges)); me = bpy.data.meshes.new("p"); B.to_mesh(me); B.free(); o = bpy.data.objects.new("p", me); bpy.context.scene.collection.objects.link(o); return o
    for k in ("SmGirlFace", "SmBoyFace"):
        q = np.load(W + f"s55_{k}.npz"); V, T, M, N = q["V"], q["T"], q["M"].copy(), [str(v) for v in q["names"]]; c = V[T].mean(1); low = V[:, 2].min()
        for s, col in (("Wh", "NP5_White"), ("Bk", "NP5_Black")):
            o = prism(J[k + s], -60.0, -30.0); f = obj("f", V, T); boo(o, f, "INTERSECT"); g = obj("g", V + [0, DEEP, 0], T); boo(o, g, "DIFFERENCE")
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces[:]); nm = sum(not e.is_manifold for e in b.edges); vol = b.calc_volume(); b.to_mesh(o.data); b.free()
            v = np.array([p.co[:] for p in o.data.vertices]); t = np.array([p.vertices[:] for p in o.data.polygons]); print("INLAY", k + s, len(t), "tris nonmanifold", nm, "mm3", round(vol, 2), v.min(0).round(2), v.max(0).round(2))
            np.savez(W + f"s55_{k}{s}.npz", V=v, T=t, M=np.zeros(len(t), int), names=np.array([col]))
        # paint on the face: only the cuffs stay white (tongue + eye white = inlays)
        mo = np.hypot(c[:, 0] / .55 - {"SmGirlFace": 90.4, "SmBoyFace": 86.6}[k], (c[:, 2] / .55 - {"SmGirlFace": 120.8, "SmBoyFace": 117.5}[k]) * .75) < 5.5
        M[M == N.index("NP5_Black")] = 0; w = (M == N.index("NP5_White")) & (mo | (c[:, 2] > low + 12.2)); M[w] = 0; print("INLAY", k, "eye white paint off", w.sum()); np.savez(W + f"s55_{k}.npz", V=V, T=T, M=M, names=q["names"])
    print("INLAY DONE")
