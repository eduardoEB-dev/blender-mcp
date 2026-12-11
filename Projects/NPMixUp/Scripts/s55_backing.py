"""55 % backings, meshes, headless: Work/s55_backing.json -> Work/s55_Backing_{Girl,Boy}.npz, into Blender/NPMixUp_Size55.blend with all other 55 % parts. blender -b --factory-startup -P Scripts/s55_backing.py"""
import bpy, bmesh, json, math, numpy as np, time
from mathutils.bvhtree import BVHTree
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; W = R + "Work/"; J = json.load(open(W + "s55_backing.json")); FRONT, FLOOR, BACK = J["y"]; NR, NH = J["nub"]
bpy.ops.wm.open_mainfile(filepath=R + "Blender/NPMixUp_Size55.blend"); S = bpy.context.scene
COL = {"NP5_Green": (.004, .254, .034), "NP5_Red": (.631, .007, .017), "NP5_HairBrown": (.195, .044, .009), "NP5_Skin": (.888, .503, .262), "NP5_White": (.913,) * 3, "NP5_Black": (.003,) * 3, "NP5_Gold": (.888, .456, .009), "NP5_Rim": (.011, .023, .112), "NP7_Globe": (.07, .028, .479), "Cream": (.95, .9, .78), "Navy": (.011, .023, .112), "Unused": (1, 0, 1)}
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL.get(n, (1, 0, 1)), 1); m.use_nodes = True
    for x in m.node_tree.nodes:
        if x.type == "BSDF_PRINCIPLED": x.inputs["Base Color"].default_value = m.diffuse_color; x.inputs["Roughness"].default_value = .45
    return m
def link(n, me): o = bpy.data.objects.new(n, me); S.collection.objects.link(o); return o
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
def boolean(t, c, op):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"; bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)
def nub(x, z, n=32):
    b = bmesh.new(); L = [[b.verts.new((x + r * math.cos(2 * math.pi * k / n), FLOOR - h, z + r * math.sin(2 * math.pi * k / n))) for k in range(n)] for r, h in ((NR, -.5), (NR, NH - .2), (NR - .2, NH))]; b.faces.new(L[0]); b.faces.new(L[-1])
    for A, B in zip(L, L[1:]):
        for k in range(n): b.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); me = bpy.data.meshes.new("_n"); b.to_mesh(me); b.free(); return link("_n", me)
for o in [o for o in bpy.data.objects if o.name != "NP_Base"]: bpy.data.objects.remove(o)
def arr(o): me = o.data; V = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", V); T = np.empty(len(me.polygons) * 3, "i4"); me.polygons.foreach_get("vertices", T); return V.reshape(-1, 3), T.reshape(-1, 3)
for b_, q in J["parts"].items():
    st = q["steps"]; o = prism(f"Backing_{b_}", st[0][1], BACK, st[0][0])
    for y, p in st[1:]: boolean(o, prism("_s", p, BACK - .5, y), "UNION")
    boolean(o, prism("_p", q["pocket"], FLOOR, FRONT - 1), "DIFFERENCE")
    for x, z in q["nubs"]: boolean(o, nub(x, z), "UNION")
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces[:]); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(b, dist=1e-6, edges=b.edges[:]); bmesh.ops.triangulate(b, faces=b.faces[:]); nm = sum(not e.is_manifold for e in b.edges); vol = b.calc_volume(); b.to_mesh(o.data); b.free()
    o.data.materials.clear(); o.data.materials.append(mat("Navy")); V, T = arr(o); np.savez(W + f"s55_Backing_{b_}.npz", V=V, T=T, M=np.zeros(len(T), "i4"), names=np.array(["Navy"])); print("PART", o.name, "tris", len(T), "nonmanifold", nm, "cm3", round(vol / 1000, 1), "size", np.ptp(V, axis=0).round(1))
PARTS = ["ElfGirl", "ElfBoy", "Machine", "Cog", "Ribbon_Red", "Ribbon_Cream", "Ribbon_Gold"]; tree = {}
for p in PARTS:
    q = np.load(W + f"s55_{p}.npz"); me = bpy.data.meshes.new(p); me.from_pydata(q["V"].tolist(), [], q["T"].tolist())
    for n in q["names"]: me.materials.append(mat(str(n)))
    me.polygons.foreach_set("material_index", q["M"].astype("i4")); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); link(p, me); tree[p] = BVHTree.FromPolygons(q["V"].tolist(), q["T"].tolist())
bs = bpy.data.objects["NP_Base"]; bm = bmesh.new(); bm.from_mesh(bs.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.transform(bs.matrix_world); tb = BVHTree.FromBMesh(bm); bm.free()
for b_ in J["parts"]:
    q = np.load(W + f"s55_Backing_{b_}.npz"); V = q["V"] + np.array([0, .02, 0]); t = BVHTree.FromPolygons(V.tolist(), q["T"].tolist())                  # 0.02 back: glued faces touch, that is wanted
    print("crossings, backing", b_, {p: len(t.overlap(tree[p])) for p in PARTS if p != ("ElfBoy" if b_ == "Girl" else "ElfGirl")}, "base", len(t.overlap(tb)))
print("crossings with the base", {p: len(tree[p].overlap(tb)) for p in PARTS})
for n in ("ElfBoy", "Backing_Boy"): bpy.data.objects[n].hide_set(True); bpy.data.objects[n].hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=R + "Blender/NPMixUp_Size55.blend", compress=True); print("SAVED")
