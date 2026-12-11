"""Print versions, HEADLESS (never touches the open blend): Work/print_src_*.npz -> Work/print_{Part}.npz (V world, T, M, names) + Blender/NPMixUp_Print.blend.
Holes in the backs (cone roof = no supports), nubs on the backing pocket floors, ribbon gold fused, elves + machine reduced with the colour borders locked.
blender -b --factory-startup -P Scripts/print_build.py"""
import bpy, bmesh, json, math, numpy as np
from mathutils.bvhtree import BVHTree
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; W = R + "Work/"; N = json.load(open(W + "print_nubs.json")); BACK = -69.0
NUB_R, NUB_H, HOLE_R, HOLE_STR = 2.0, 1.0, 2.25, 1.3                 # nub d4 x 1; hole d4.5, straight 1.3, then 45 deg roof
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.length_unit = "MILLIMETERS"
COL = {"NP5_Green": (.004, .254, .034), "NP5_Red": (.631, .007, .017), "NP5_HairBrown": (.195, .044, .009), "NP5_Skin": (.888, .503, .262), "NP5_White": (.913,) * 3, "NP5_Black": (.003,) * 3, "NP5_Gold": (.888, .456, .009), "NP5_Rim": (.011, .023, .112), "NP7_Globe": (.07, .028, .479), "Cream": (.95, .9, .78), "Navy": (.011, .023, .112)}
def mat(n):
    n = n or "Unused"; m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL.get(n, (1, 0, 1)), 1); return m
def link(n, me): o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o
def make(n, V, T, M=None, names=()):
    me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist())
    for q in names: me.materials.append(mat(q))
    if M is not None: me.polygons.foreach_set("material_index", M.astype("i4"))
    o = link(n, me); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-7 if "Cog" in o.name else 1e-5); ("Cog" in o.name or bmesh.ops.dissolve_degenerate(b, dist=1e-6, edges=b.edges[:])); b.to_mesh(me); b.free(); return o
def load(part, src, names=None):
    q = np.load(W + f"print_src_{src}.npz"); return make(part, q["V"], q["T"], q["M"], names or [str(s) for s in q["names"]])
def boolean(t, c, op):
    if not len(c.data.materials): c.data.materials.append(t.data.materials[0])        # else Blender adds an empty slot
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"; bpy.context.view_layer.objects.active = t; n0 = len(t.data.polygons); bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)
def lathe(n, x, z, prof, seg=48):
    """prof = [(r, height above the back)], closed with discs / apex"""
    b = bmesh.new(); L = [[b.verts.new((x + r * math.cos(2 * math.pi * k / seg), BACK - h, z + r * math.sin(2 * math.pi * k / seg))) for k in range(seg)] for r, h in prof]
    b.faces.new(L[0]); b.faces.new(L[-1])
    for A, B in zip(L, L[1:]):
        for k in range(seg): b.faces.new((A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); return link(n, me)
HOLE = [(HOLE_R + .3, -1), (HOLE_R + .3, 0), (HOLE_R, .3), (HOLE_R, HOLE_STR), (.3, HOLE_STR + HOLE_R - .3)]
def holes(o, part):
    for x, z in N[part]: boolean(o, lathe("_h", x, z, HOLE), "DIFFERENCE")
def unflap(o):
    """two zero-area tris lying on each other (cog, hole rim on a cut line) -> out"""
    b = bmesh.new(); b.from_mesh(o.data); bad = {f for e in b.edges if len(e.link_faces) > 2 for f in e.link_faces if f.calc_area() < 1e-6}
    if len(bad) == 2: bmesh.ops.delete(b, geom=list(bad), context="FACES"); b.to_mesh(o.data); print("  removed flap", o.name)
    b.free()
def tri(o):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces[:]); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-7 if "Cog" in o.name else 1e-5); ("Cog" in o.name or bmesh.ops.dissolve_degenerate(b, dist=1e-6, edges=b.edges[:])); bmesh.ops.triangulate(b, faces=b.faces[:]); b.to_mesh(o.data); b.free()
def arr(o):
    me = o.data; V = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", V); T = np.empty(len(me.polygons) * 3, "i4"); me.polygons.foreach_get("vertices", T); M = np.empty(len(me.polygons), "i4"); me.polygons.foreach_get("material_index", M); return V.reshape(-1, 3), T.reshape(-1, 3), M
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); nm = sum(not e.is_manifold for e in b.edges); seen = set(); pc = []
    for v in b.verts:
        if v in seen: continue
        st = [v]; seen.add(v); c = 0
        while st:
            a = st.pop(); c += 1
            for e in a.link_edges:
                w = e.other_vert(a)
                if w not in seen: seen.add(w); st.append(w)
        pc.append(c)
    print("PART", o.name, "tris", len(b.faces), "nonmanifold", nm, "vol cm3", round(b.calc_volume() / 1000, 1), "pieces", len(pc), sorted(pc)[:3] if len(pc) > 1 else "", "dims", [round(d, 1) for d in o.dimensions]); b.free()
def recolour(o, a, to):
    nm = [m.name for m in o.data.materials]; V, T, M = arr(o); ia, ib = nm.index(a), nm.index(to); M[M == ia] = ib; o.data.polygons.foreach_set("material_index", M); o.data.update()
def hole_colour(o, part, to):
    V, T, M = arr(o); nm = [m.name for m in o.data.materials]; c = V[T].mean(1)
    for x, z in N[part]: M[(np.hypot(c[:, 0] - x, c[:, 2] - z) < HOLE_R + .35) & (c[:, 1] > BACK - HOLE_STR - HOLE_R - .1)] = nm.index(to)
    o.data.polygons.foreach_set("material_index", M); o.data.update()
def reduce(o, target):
    """collapse away from colour borders, sharp flat back kept"""
    V, T, M = arr(o); n = len(V); mn = np.full(n, 99); mx = np.full(n, -1); np.minimum.at(mn, T.ravel(), np.repeat(M, 3)); np.maximum.at(mx, T.ravel(), np.repeat(M, 3)); lock = (mn != mx)
    g = o.vertex_groups.new(name="free"); g.add(np.flatnonzero(~lock).tolist(), 1.0, "REPLACE"); m = o.modifiers.new("d", "DECIMATE"); m.ratio = target / len(T); m.vertex_group = "free"; m.vertex_group_factor = 1000; m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name); o.vertex_groups.clear(); tri(o); V2, T2, M2 = arr(o)
    def area(V, T, M): a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2; return np.bincount(M, a, minlength=9).round().astype(int).tolist()
    bv = BVHTree.FromPolygons(V.tolist(), T.tolist()); s = np.random.default_rng(0).choice(len(V2), min(60000, len(V2)), replace=False); d = np.array([bv.find_nearest(p)[3] for p in V2[s].tolist()])
    bv2 = BVHTree.FromPolygons(V2.tolist(), T2.tolist()); s = np.random.default_rng(0).choice(len(V), 60000, replace=False); d2 = np.array([bv2.find_nearest(p)[3] for p in V[s].tolist()])
    print("  reduce", o.name, len(T), "->", len(T2), "locked verts", int(lock.sum()), "moved p99 / max", d2.__array__().round(4)[np.argsort(d2)[int(.99 * len(d2))]], round(float(max(d.max(), d2.max())), 3), "area per colour", area(V, T, M), "->", area(V2, T2, M2))
done = []
def finish(o, names=None):
    unflap(o)
    report(o); V, T, M = arr(o); np.savez(W + f"print_{o.name}.npz", V=V, T=T, M=M, names=np.array([m.name for m in o.data.materials])); done.append(o)
for part, src, tgt in (("ElfGirl", "NP5_Elf", 420000), ("ElfBoy", "NP6_Elf", 420000), ("Machine", "NP7_Machine", 420000), ("Cog", "NP7_Cog", 0)):
    o = load(part, src); holes(o, part); tri(o); back = "NP5_Gold" if part == "Cog" else "NP5_Rim"; hole_colour(o, part, back)
    if part.startswith("Elf"): recolour(o, "NP5_Rim", "NP5_Green")                  # navy there = only the glued back, never seen -> one filament less
    if tgt: reduce(o, tgt)
    finish(o)
J = json.load(open(W + "print_filler.json"))
def prism(n, polys, y0, y1):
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
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); return link(n, me)
red = load("Ribbon_Red", "NP3_Red", ["NP5_Red"]); holes(red, "Ribbon"); boolean(red, prism("_f", J["polys"], -60, -100), "DIFFERENCE"); tri(red); finish(red)
cream = load("Ribbon_Cream", "NP3_Cream", ["Cream"]); tri(cream); finish(cream)
gold = load("Ribbon_Gold", "NP3_Yellow", ["NP5_Gold"])
for s in ("NP3_Stars", "NP3_SmallStar"): boolean(gold, load("_s", s, ["NP5_Gold"]), "UNION")
boolean(gold, prism("_f", J["polys"], BACK, BACK - J["h"]), "UNION"); tri(gold); finish(gold)
for part, src, elf in (("Backing_Girl", "NP7_Backing_Girl", "ElfGirl"), ("Backing_Boy", "NP7_Backing_Boy", "ElfBoy")):
    o = load(part, src, ["Navy"])
    for q in (elf, "Machine", "Cog", "Ribbon"):
        for x, z in N[q]: boolean(o, lathe("_n", x, z, [(NUB_R, -1), (NUB_R, NUB_H - .3), (NUB_R - .3, NUB_H)]), "UNION")
    tri(o); finish(o)
for o in done:
    for m in o.data.materials: m.use_fake_user = False
    if o.name.startswith("Ribbon") or o.name in ("ElfGirl", "ElfBoy", "Machine", "Cog"): o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(40))
for n in ("ElfBoy", "Backing_Boy"): bpy.data.objects[n].hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=R + "Blender/NPMixUp_Print.blend", compress=True); print("SAVED NPMixUp_Print.blend")
