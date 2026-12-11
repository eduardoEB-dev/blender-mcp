"""Split banner off NP_Body: prisms from Work/banner_prisms.json (source frame) -> tilt T -> booleans.
NP_Banner_Red / _Cream / _Yellow (face-up print parts), NP_Body loses banner (flat glue face at h 19.3)."""
import bpy, bmesh, json, math
from mathutils import Matrix
W = r"G:\Blender\blender-mcp\Projects\NPMixUp\Work"
J = json.load(open(W + r"\banner_prisms.json"))
src = bpy.data.objects["MixUpTrophy2 - Ind"]
R = Matrix.Rotation(math.radians(-math.degrees(math.atan(0.1475))), 4, "X")
zmin = 11.504215   # fixed: source frame = Trophy2 at old placement (~149.25, -10.21, 7.155); src object was moved 2026-12-09, do not read its matrix
T = Matrix.Translation((0, 0, -zmin)) @ R
def prism(name, polys, y0, y1):
    bm = bmesh.new()
    for p in polys:
        vf, vb = {}, {}
        def V(pt, y, d):
            k = (round(pt[0], 5), round(pt[1], 5))
            if k not in d: d[k] = bm.verts.new((pt[0], y, pt[1]))
            return d[k]
        for t in p["tris"]:
            a, b, c = t
            try: bm.faces.new((V(a, y0, vf), V(b, y0, vf), V(c, y0, vf)))
            except ValueError: pass
            try: bm.faces.new((V(c, y1, vb), V(b, y1, vb), V(a, y1, vb)))
            except ValueError: pass
        for ring in p["rings"]:
            n = len(ring)
            for i in range(n):
                a, b = ring[i], ring[(i + 1) % n]
                try: bm.faces.new((V(a, y0, vf), V(b, y0, vf), V(b, y1, vb), V(a, y1, vb)))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.transform(T)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    nm = sum(1 for e in me.edges if False)
    return o
def boolean(t, c, op):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name)
def dup(o, name):
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    c = o.copy(); c.data = o.data.copy(); c.name = name; bpy.context.scene.collection.objects.link(c)
    for md in list(c.modifiers): c.modifiers.remove(md)
    return c
def manifold_report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); f = len(b.faces); v = b.calc_volume(); b.free()
    return f"{o.name}: faces {f} nonmanifold {n} vol {v:.0f}"
for n in [o.name for o in bpy.data.objects if o.name.startswith("_cut")]: bpy.data.objects.remove(bpy.data.objects[n])
body0 = bpy.data.objects.get("NP_Body_prebanner") or dup(bpy.data.objects["NP_Body"], "NP_Body_prebanner")
body0.hide_set(True)
outline = prism("_cut_outline", J["outline"]["polys"], J["outline"]["y0"], J["outline"]["y1"])
print(manifold_report(outline)); assert "nonmanifold 0" in manifold_report(outline), "cutter not manifold"
banner = dup(body0, "NP_Banner"); boolean(banner, outline, "INTERSECT")
body = dup(body0, "NP_Body"); boolean(body, outline, "DIFFERENCE")
cols = {}
for cname, items in J["parts"].items():
    cs = [prism(f"_cut_{cname}_{it['id']}", it["polys"], it["y0"], it["y1"]) for it in items]
    bpy.ops.object.select_all(action="DESELECT")
    for c in cs: c.select_set(True)
    bpy.context.view_layer.objects.active = cs[0]; bpy.ops.object.join(); cut = cs[0]; cut.name = f"_cut_{cname}"
    part = dup(banner, f"NP_Banner_{cname.capitalize()}"); boolean(part, cut, "INTERSECT"); cols[cname] = (part, cut)
red = dup(banner, "NP_Banner_Red")
for cname, (part, cut) in cols.items(): boolean(red, cut, "DIFFERENCE")
for o in (banner, body, red, cols["cream"][0], cols["yellow"][0]): print(manifold_report(o))
for n in [o.name for o in bpy.data.objects if o.name.startswith("_cut")]: bpy.data.objects.remove(bpy.data.objects[n])
banner.hide_set(True)
