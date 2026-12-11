"""Ribbon (SVG route) in Blender, no export/save. Input Work/ribbon_svg.json (ribbon_svg.py).
Run: python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_ribbon_svg.py
Rounded front edges = stacked inset prisms (json "steps"), unioned with the Manifold solver. No bmesh bevel.
Makes NP3_Red (back + panel, inlay holes + star pocket cut), NP3_Cream, NP3_Yellow (rims + border + Magic Mix-Up), NP3_Stars, NP3_SmallStar (small star + swoosh).
Flat back y=0, front = -y. Placed at X0. Replaces old NP3_*; NP2_* hidden."""
import bpy, bmesh, json
from mathutils import Matrix
J = json.load(open("G:/Blender/blender-mcp/Projects/NPMixUp/Work/ribbon_svg.json"))
X0, Z0 = 900.0, 20.0
COL = {"NP3_Red": (0.78, 0.06, 0.18, 1), "NP3_Cream": (0.95, 0.9, 0.78, 1), "NP3_Yellow": (0.96, 0.77, 0.0, 1), "NP3_Stars": (1.0, 0.85, 0.1, 1), "NP3_SmallStar": (1.0, 0.8, 0.1, 1)}
LIFT = 0.1                                        # inner steps start a bit above the base: no coplanar bottoms in the unions
def prism(name, polys, d0, d1):
    bm = bmesh.new()
    for p in polys:
        vf, vb = {}, {}
        def V(pt, y, dct):
            k = (round(pt[0], 5), round(pt[1], 5))
            if k not in dct: dct[k] = bm.verts.new((pt[0], y, pt[1]))
            return dct[k]
        for a, b, c in p["tris"]:
            try: bm.faces.new((V(a, -d1, vf), V(b, -d1, vf), V(c, -d1, vf)))
            except ValueError: pass
            try: bm.faces.new((V(c, -d0, vb), V(b, -d0, vb), V(a, -d0, vb)))
            except ValueError: pass
        for ring in p["rings"]:
            n = len(ring)
            for i in range(n):
                a, b = ring[i], ring[(i + 1) % n]
                try: bm.faces.new((V(a, -d1, vf), V(b, -d1, vf), V(b, -d0, vb), V(a, -d0, vb)))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def boolean(t, c, op):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(c)
def rounded(name, steps, d0):
    """union of the stacked steps: step 0 from d0, the rest from d0 + LIFT"""
    o = prism(name, steps[0]["polys"], d0, steps[0]["h"])
    for k, s in enumerate(steps[1:]): boolean(o, prism(f"_t_{name}_{k}", s["polys"], d0 + LIFT, s["h"]), "UNION")
    return o
def facet_obj(name, F):
    """faceted star: 10-pt outline wall 0 -> e, then 10 triangles up to the apex a over the centre (ridges to tips)"""
    bm = bmesh.new(); V = F["pts"]; n = len(V)
    B = [bm.verts.new((x, 0.0, y)) for x, y in V]; T = [bm.verts.new((x, -F["e"], y)) for x, y in V]
    A = bm.verts.new((F["c"][0], -F["a"], F["c"][1]))
    bm.faces.new(B)
    for i in range(n): bm.faces.new((B[i], B[(i + 1) % n], T[(i + 1) % n], T[i])); bm.faces.new((T[i], T[(i + 1) % n], A))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); v = b.calc_volume(); f = len(b.faces); b.free()
    return f"PART {o.name}: faces {f} nonmanifold {n} vol {v:.0f} dims {tuple(round(d, 1) for d in o.dimensions)}"
for o in bpy.data.objects:
    if o.name.startswith("NP2_"): o.hide_set(True); o.hide_render = True
for o in [o for o in bpy.data.objects if o.name in COL or o.name.startswith("_t_")]: bpy.data.objects.remove(o)
r0, r1 = J["red"]
red = rounded("NP3_Red", r0["steps"], 0.0)
boolean(red, rounded("_t_panel", r1["steps"], 0.0), "UNION")
parts = {"cream": [], "yellow": []}
for it in J["inlays"]:
    if not it["polys"]: continue
    boolean(red, prism("_t_in_" + it["name"], it["polys"], it["d0"], 50.0), "DIFFERENCE")
    parts["cream" if it["name"] == "cream" else "yellow"].append(rounded("_t_part_" + it["name"], it["steps"], it["d0"]))
boolean(red, prism("_t_pocket", J["pocket"], -1.0, 50.0), "DIFFERENCE")
for key, name in (("cream", "NP3_Cream"), ("yellow", "NP3_Yellow")):
    first = parts[key][0]; first.name = name
    for o in parts[key][1:]: boolean(first, o, "UNION")
facet_obj("NP3_Stars", J["stars"]["facet"])
if J.get("small"):                                # small star (7.0) + its swoosh (6.0, lower): one gold piece, sits on the backing
    ss = facet_obj("NP3_SmallStar", J["small"]["star"]["facet"])
    boolean(ss, prism("_t_spocket", J["pocket"], -1.0, 50.0), "DIFFERENCE")     # clearance to the big star
    boolean(ss, rounded("_t_sswoosh", J["small"]["swoosh"]["steps"], 0.0), "UNION")
for n, col in COL.items():
    o = bpy.data.objects[n]; o.data.transform(Matrix.Translation((X0, 0, Z0))); o.color = col
    m = bpy.data.materials.get(n + "_mat") or bpy.data.materials.new(n + "_mat"); m.diffuse_color = col
    o.data.materials.clear(); o.data.materials.append(m)
    print(report(o))
print("BUILD DONE")
