"""Deep ribbon, step 2 (HEADLESS, never touches the open blend): Work/ribbon_deep_{NAME}.json -> Work/ribbon_deep_{NAME}.npz (NP3_* meshes, ribbon frame, flat back y 0, front -y).
blender -b --factory-startup -P Scripts/ribbon_deep_build.py -- NAME"""
import bpy, bmesh, json, sys, numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
P = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; NAME = sys.argv[sys.argv.index("--") + 1]; J = json.load(open(P + f"ribbon_deep_{NAME}.json"))
bpy.ops.wm.read_factory_settings(use_empty=True); SUNK, TOP, SIDE, BOT = J["D"]
def S(x, z): return SUNK + TOP - SIDE * (abs(x) / 75) ** 3 - BOT * max((55 - z) / 45, 0) ** 2 - 5
def new(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def prism(name, polys, d0, d1, f0=None, f1=None):
    """f0 / f1(x, z, poly index) = extra height of the bottom / top"""
    bm = bmesh.new(); f0 = f0 or (lambda x, z, i: 0); f1 = f1 or f0
    for i, p in enumerate(polys):
        vt, vb = {}, {}
        def V(pt, top):
            dct = vt if top else vb; k = (round(pt[0], 5), round(pt[1], 5))
            if k not in dct: dct[k] = bm.verts.new((pt[0], -(d1 + f1(*pt, i) if top else d0 + f0(*pt, i)), pt[1]))
            return dct[k]
        for t in p["tris"]:
            for top, q in ((1, t), (0, t[::-1])):
                try: bm.faces.new([V(x, top) for x in q])
                except ValueError: pass
        for r in p["rings"]:
            for a, b in zip(r, r[1:] + r[:1]):
                try: bm.faces.new((V(a, 1), V(b, 1), V(b, 0), V(a, 0)))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); return new(name, bm)
def boolean(t, c, op):
    for q in (t, c):
        b = bmesh.new(); b.from_mesh(q.data); n = [tuple(round(x, 2) for x in e.verts[0].co) for e in b.edges if not e.is_manifold]; b.free()
        if n: print("  !! NONMANIFOLD INPUT", q.name, len(n), n[:4])
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"; bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT"); t.select_set(True); bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); seen = set(); n = 0; big = []
    b.verts.ensure_lookup_table()
    for v in b.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); c = 0
        while st:
            a = st.pop(); c += 1
            for e in a.link_edges:
                w = e.other_vert(a)
                if w.index not in seen: seen.add(w.index); st.append(w)
        big.append(c)
    print("PART", o.name, "tris", len(b.faces), "nonmanifold", sum(not e.is_manifold for e in b.edges), "vol", round(b.calc_volume()), "pieces", sorted(big)[::-1][:30], "dims", [round(d, 1) for d in o.dimensions]); b.free()
def field(name, L):
    """solid: free top surface (constrained Delaunay) + wall + flat back at y 0"""
    co, ed, fa, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in L["pts"]], L["edges"], [], 1, 1e-6)
    if len(co) != len(L["pts"]): print("  cdt", name, len(L["pts"]), "->", len(co))
    h = [np.mean([L["h"][k] for k in o]) if o else None for o in ov]
    miss = [i for i, q in enumerate(h) if q is None]
    if miss:
        A = np.array(L["pts"]); 
        for i in miss: h[i] = L["h"][int(np.argmin(((A - np.array(co[i])) ** 2).sum(1)))]
    bm = bmesh.new(); T = [bm.verts.new((p[0], -q, p[1])) for p, q in zip(co, h)]; B = {}
    tf = [bm.faces.new([T[i] for i in f]) for f in fa]; bm.edges.ensure_lookup_table(); bd = [e for e in bm.edges if len(e.link_faces) == 1]
    for e in bd:
        for v in e.verts:
            if v not in B: B[v] = bm.verts.new((v.co.x, 0, v.co.z))
    be = []
    for e in bd: a, b = e.verts; bm.faces.new((a, b, B[b], B[a])); be.append(bm.edges.get((B[a], B[b])))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=be)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    return new(name, bm)
def facet(name, F, off):
    bm = bmesh.new(); V = F["pts"]; n = len(V); B = [bm.verts.new((x, 0, z)) for x, z in V]; T = [bm.verts.new((x, -F["e"] - off, z)) for x, z in V]; A = bm.verts.new((F["c"][0], -F["a"] - off, F["c"][1])); bm.faces.new(B)
    for i in range(n): k = (i + 1) % n; bm.faces.new((B[i], B[k], T[k], T[i])); bm.faces.new((T[i], T[k], A))
    return new(name, bm)
def flatstar(name, F, off, top, ch):
    """flat star (FLAT ribbon): outline at apex - ch, mitred inset `top` at the apex height = 45 deg chamfer"""
    bm = bmesh.new(); V = F["pts"]; n = len(V); h = F["a"] + off; B = [bm.verts.new((x, 0, z)) for x, z in V]; E = [bm.verts.new((x, -(h - ch), z)) for x, z in V]; bm.faces.new(B)
    assert len(top) == n, (len(top), n)
    A, Tp = np.array(V), np.array(top); best = min(((np.linalg.norm(A - np.roll(Tp[::d], -k, 0), axis=1).sum(), d, k) for d in (1, -1) for k in range(n))); Tp = np.roll(Tp[::best[1]], -best[2], 0); T = [bm.verts.new((x, -h, z)) for x, z in Tp]; bm.faces.new(T); k0 = 0   # match each corner to its own inset corner
    for i in range(n): k = (i + 1) % n; bm.faces.new((B[i], B[k], E[k], E[i])); bm.faces.new((E[i], E[k], T[(k + k0) % n], T[(i + k0) % n]))
    return new(name, bm)
def rounded(name, steps, d0, f0, f1):
    o = prism(name, steps[0]["polys"], d0, steps[0]["h"], f0, f1)
    for k, s in enumerate(steps[1:]): boolean(o, prism("_t", s["polys"], d0 + .1, s["h"], f0, f1), "UNION")
    return o
red = field("NP3_Red", J["panel"]); report(red); bk = field("_back", J["back"]); report(bk); boolean(red, bk, "UNION"); report(red)
sw = lambda x, z, i: S(x, z); zero = lambda x, z, i: 0; parts = {}
for k, q in J["parts"].items():
    if k in ("rim", "border"):
        boolean(red, prism("_c", q["cut"], q["d0"], 60), "DIFFERENCE"); o = rounded("_p_" + k, q["steps"], q["d0"], zero, sw)
    else:
        boolean(red, prism("_c", q["polys"], q["d0"], 60, lambda x, z, i, F=q["off"]: F[i][0] + F[i][1] * x + F[i][2] * z, zero), "DIFFERENCE")
        from math import hypot
        cen = [np.mean(np.array(p["rings"][0]), 0) for p in q["polys"]]; box = [(np.min(p["rings"][0], 0), np.max(p["rings"][0], 0)) for p in q["polys"]]
        def own(p, box=box):                                     # inset step polygon -> its letter (smallest letter box around it)
            a = np.array(p["rings"][0]); lo, hi = a.min(0), a.max(0); c = [i for i, (l, h) in enumerate(box) if (lo >= l - .01).all() and (hi <= h + .01).all()]
            return min(c, key=lambda i: np.prod(box[i][1] - box[i][0]))
        o = None
        for n, s in enumerate(q["steps"]):
            ids = [own(p) for p in s["polys"]]; f = lambda x, z, i, F=q["off"], ids=ids: F[ids[i]][0] + F[ids[i]][1] * x + F[ids[i]][2] * z
            t = prism("_s", s["polys"], q["d0"] + (.1 if n else 0), s["h"], f)
            if o is None: o = t
            else: boolean(o, t, "UNION")
    parts[k] = o
pk = lambda: prism("_k", J["pocket"], -1, 80); boolean(red, pk(), "DIFFERENCE")
cream = parts["cream"]; cream.name = "NP3_Cream"; yel = parts["ytext"]; yel.name = "NP3_Yellow"
for k in ("rim", "border"): boolean(yel, parts[k], "UNION")
if J.get("gapfill"): boolean(red, prism("_g", J["gapfill"], -.01, J["gap_h"] + .01), "DIFFERENCE"); boolean(yel, prism("_g", J["gapfill"], 0, J["gap_h"]), "UNION")   # gold fills the star / swoosh channel
mk = (lambda n, q: flatstar(n, q["f"], q["off"], q["top"], q["ch"])) if J.get("flat") else (lambda n, q: facet(n, q["f"], q["off"])); st = mk("NP3_Stars", J["star"]); ss = mk("NP3_SmallStar", J["small"]); boolean(ss, pk(), "DIFFERENCE")
boolean(ss, rounded("_sw", J["small"]["sw"], 0, zero, sw), "UNION"); out = {}
for o in (red, cream, yel, st, ss):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); report(o)
    out[o.name + "_V"] = np.array([v.co[:] for v in o.data.vertices]); out[o.name + "_T"] = np.array([p.vertices[:] for p in o.data.polygons])
np.savez(P + f"ribbon_deep_{NAME}.npz", **out); print("SAVED", NAME)
