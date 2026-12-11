"""globe insert + machine with its pocket, headless: Work/s55_Globe.npz, Work/s55_MachineP.npz, both into Blender/NPMixUp_Size55.blend (one-piece Machine stays, hidden). blender -b --factory-startup -P Scripts/s55_globe.py"""
import bpy, bmesh, json, math, numpy as np
from mathutils.bvhtree import BVHTree
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; W = R + "Work/"; J = json.load(open(W + "s55_globe.json")); K = .55; BACK = -69 * K; FL = BACK - J["floor"]; m = np.load(W + "puzzle_map_Machine.npz"); C, Y = m["C"], m["Y"]; x0, z0, px = [float(m[k]) for k in ("x0", "z0", "px")]
bpy.ops.wm.open_mainfile(filepath=R + "Blender/NPMixUp_Size55.blend"); S = bpy.context.scene
for n in ("Globe", "MachineP"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
def make(n, f):
    q = np.load(W + f); me = bpy.data.meshes.new(n); me.from_pydata(q["V"].tolist(), [], q["T"].tolist()); [me.materials.append(bpy.data.materials[str(s)]) for s in q["names"]]; me.polygons.foreach_set("material_index", q["M"].astype("i4")); o = bpy.data.objects.new(n, me); S.collection.objects.link(o); return o, [str(s) for s in q["names"]]
def prism(polys, y0, y1, mat):
    b = bmesh.new()
    for p in polys:
        vs = {}
        def v(q, y):
            k = (round(q[0], 5), round(q[1], 5), y)
            if k not in vs: vs[k] = b.verts.new((q[0], y, q[1]))
            return vs[k]
        for t in p["tris"]: b.faces.new([v(q, y0) for q in t]); b.faces.new([v(q, y1) for q in t[::-1]])
        for r in p["rings"]:
            for c, e in zip(r, r[1:] + r[:1]): b.faces.new((v(c, y0), v(e, y0), v(e, y1), v(c, y1)))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); me = bpy.data.meshes.new("_c"); b.to_mesh(me); b.free(); me.materials.append(mat); o = bpy.data.objects.new("_c", me); S.collection.objects.link(o); return o
cut = bpy.data.materials.get("CUT") or bpy.data.materials.new("CUT")
def boolean(t, c, op): k = t.modifiers.new("b", "BOOLEAN"); k.operation = op; k.object = c; k.solver = "MANIFOLD"; k.material_mode = "TRANSFER"; bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=k.name); bpy.data.objects.remove(c)
def look(x, z): return C[np.clip(((z / K - z0) / px).round().astype(int), 0, C.shape[0] - 1), np.clip(((x / K - x0) / px).round().astype(int), 0, C.shape[1] - 1)]
def finish(o, nm, inside):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces[:]); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(b, dist=1e-6, edges=b.edges[:]); bmesh.ops.triangulate(b, faces=b.faces[:]); nmf = sum(not e.is_manifold for e in b.edges); vol = b.calc_volume()
    seen = set(); parts = []
    for v in b.verts:
        if v in seen: continue
        st = [v]; seen.add(v); c = 0
        while st:
            a = st.pop(); c += 1
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); st.append(w)
        parts.append(c)
    b.to_mesh(o.data); b.free(); me = o.data; V = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); T = np.empty(len(me.polygons) * 3, "i4"); me.polygons.foreach_get("vertices", T); T = T.reshape(-1, 3); M = np.empty(len(T), "i4"); me.polygons.foreach_get("material_index", M)
    slots = [x.name if x else "" for x in me.materials]; new = np.array([s == "CUT" for s in slots])[M]; lut = np.array([nm.index(s) if s in nm else 0 for s in slots]); M = lut[M]; a = V[T]; c = a.mean(1); n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; wall = new & (np.abs(n[:, 1]) < .5); G, N_, WH = nm.index("NP7_Globe"), nm.index("NP5_Rim"), nm.index("NP5_White")
    M[new] = G if inside else N_; i = np.flatnonzero(wall); p = c[i] - n[i] * .3; k = look(p[:, 0], p[:, 2])                         # colour just behind the wall
    if inside: M[M == N_] = WH; M[M == nm.index("NP5_Red")] = G                                                        # 3 colours only
    if inside: M[i[(k == WH) & (c[i, 1] < -71.7 * K + .1)]] = WH                                                        # rim white down to the navy ledge
    else: k = np.where((k < 0) | (k == G), N_, k); M[i] = k; M[M == G] = N_
    me.materials.clear(); [me.materials.append(bpy.data.materials[s]) for s in nm]; me.polygons.foreach_set("material_index", M); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); np.savez_compressed(W + f"s55_{o.name}.npz", V=V, T=T, M=M, names=np.array(nm))
    print("PART", o.name, "tris", len(T), "nonmanifold", nmf, "bodies", len(parts), sorted(parts)[:4], "cm3", round(vol / 1000, 2), "size", np.ptp(V, axis=0).round(2), {nm[j]: round(float(np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1)[M == j].sum() / 2), 1) for j in np.unique(M)}); return BVHTree.FromPolygons(V.tolist(), T.tolist()), V
g, nm = make("Globe", "s55_Machine_fine.npz"); boolean(g, prism(J["insert"], FL, -60, cut), "INTERSECT"); tg, Vg = finish(g, nm, True)
p, nm = make("MachineP", "s55_Machine.npz"); boolean(p, prism(J["pocket"], FL, -60, cut), "DIFFERENCE"); tp, Vp = finish(p, nm, False)
q = np.load(W + "s55_Globe.npz"); t = BVHTree.FromPolygons((q["V"] - np.array([0, .02, 0])).tolist(), q["T"].tolist()); print("crossings insert / machine", len(t.overlap(tp)))
d = [tp.find_nearest(v.tolist())[3] for v in Vg[Vg[:, 1] > FL - 1.0][::3] if abs(v[1] - FL) > .1]; print("tightest side gap", round(min(d), 3))
bpy.data.objects["Machine"].hide_set(True); bpy.data.objects["Machine"].hide_render = True; bpy.ops.wm.save_as_mainfile(filepath=R + "Blender/NPMixUp_Size55.blend", compress=True); print("SAVED")
