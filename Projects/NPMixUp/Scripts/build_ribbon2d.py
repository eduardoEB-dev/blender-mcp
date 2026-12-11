"""From-scratch ribbon in Blender (no export): Work/ribbon2d_prisms.json (ribbon2d_prisms.py) ->
NP2_Red (base ∪ curl ∪ panel − inlay pockets − star pocket), NP2_Cream, NP2_Yellow (rim+border+text), NP2_Stars (own piece).
Upright: x right, z up, front -y, back plane y=0; placed at X0 beside NP_Ribbon."""
import bpy, bmesh, json
from mathutils import Matrix
J = json.load(open(r"G:\Blender\blender-mcp\Projects\NPMixUp\Work\ribbon2d_prisms.json"))
X0, Z0 = 760.0, 20.0
COL = {"NP2_Red": (0.78, 0.06, 0.18, 1), "NP2_Cream": (0.95, 0.9, 0.78, 1), "NP2_Yellow": (0.96, 0.77, 0.0, 1), "NP2_Stars": (1.0, 0.85, 0.1, 1)}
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
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); v = b.calc_volume(); f = len(b.faces); b.free()
    return f"{o.name}: faces {f} nonmanifold {n} vol {v:.0f}"
tmp = []
red = prism("NP2_Red", J["red"][0]["polys"], 0.0, J["red"][0]["d"])
for it in J["red"][1:]:
    c = prism("_t_" + it["name"], it["polys"], 0.0, it["d"]); boolean(red, c, "UNION"); tmp.append(c)
yel = None
for it in J["inlays"]:
    c = prism("_t_in_" + it["name"], it["polys"], it["d0"], 50.0); boolean(red, c, "DIFFERENCE"); tmp.append(c)
    part = prism("_t_part_" + it["name"], it["polys"], it["d0"], it["d1"])
    if it["name"] == "cream": part.name = "NP2_Cream"
    elif yel is None: yel = part; yel.name = "NP2_Yellow"
    else: boolean(yel, part, "UNION"); tmp.append(part)
pk = prism("_t_pocket", J["pocket"], -1.0, 50.0); boolean(red, pk, "DIFFERENCE"); tmp.append(pk)
stars = prism("NP2_Stars", J["stars"]["polys"], 0.0, J["stars"]["d"])
for c in tmp:
    if c.name in bpy.data.objects: bpy.data.objects.remove(c)
for n, col in COL.items():
    o = bpy.data.objects[n]; o.data.transform(Matrix.Translation((X0, 0, Z0))); o.color = col
    m = bpy.data.materials.get(n + "_mat") or bpy.data.materials.new(n + "_mat"); m.diffuse_color = col
    o.data.materials.clear(); o.data.materials.append(m)
    print(report(o), "dims", tuple(round(d, 1) for d in o.dimensions))
