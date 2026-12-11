"""Elf Girl relief in Blender (no export / save). Input Work/elf_svg.json (elf_svg.py).
Run: python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_elf_svg.py
Each region = stacked inset prisms (rounded front edge) from its d0 up to h, grooves cut from its top; regions unioned per colour
-> NP4_Elf_<Colour>; everything below each region's d0 = NP4_Elf_Core (one part). Flat back y=0, front = -y. Placed at X0 beside the scene."""
import bpy, bmesh, json, time
from mathutils import Matrix
t0 = time.time()
J = json.load(open("G:/Blender/blender-mcp/Projects/NPMixUp/Work/elf_svg.json"))
X0, Z0 = 1100.0, 20.0
LIFT = 0.1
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
    o = prism(name, steps[0]["polys"], d0, steps[0]["h"])
    for k, s in enumerate(steps[1:]): boolean(o, prism(f"_t_{name}_{k}", s["polys"], d0 + LIFT, s["h"]), "UNION")
    return o
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); v = b.calc_volume(); f = len(b.faces); b.free()
    return f"PART {o.name}: faces {f} nonmanifold {n} vol {v:.0f} dims {tuple(round(d, 1) for d in o.dimensions)}"
for o in [o for o in bpy.data.objects if o.name.startswith(("NP4_Elf", "_t_"))]: bpy.data.objects.remove(o)
by_col, hexes = {}, {}
for r in J["regions"]:
    if not r["steps"]: continue
    o = rounded("_t_r_" + r["name"], r["steps"], r["d0"])
    if r["grooves"]: boolean(o, prism("_t_g_" + r["name"], r["grooves"], r["h"] - J["groove_d"], 50.0), "DIFFERENCE")
    by_col.setdefault(r["color"], []).append(o); hexes[r["color"]] = r["hex"]
out = []
for col, objs in by_col.items():
    first = objs[0]; first.name = "NP4_Elf_" + col
    for o in objs[1:]: boolean(first, o, "UNION")
    out.append(first)
core = None
for r in J["regions"]:
    if r["d0"] <= 0.05: continue
    c = prism("_t_c_" + r["name"], r["polys"], 0.0, r["d0"])
    if core is None: core = c; core.name = "NP4_Elf_Core"
    else: boolean(core, c, "UNION")
hexes["Core"] = hexes.get("Green", "#4F8213"); out.append(core)
for o in out:
    col = o.name.replace("NP4_Elf_", ""); hx = hexes[col]
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4          # hex is sRGB, Workbench colour is linear
    rgba = tuple(lin(int(hx[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1.0,)
    if col == "Core": rgba = (0.03, 0.08, 0.01, 1)
    o.data.transform(Matrix.Translation((X0, 0, Z0))); o.color = rgba
    m = bpy.data.materials.get(o.name + "_mat") or bpy.data.materials.new(o.name + "_mat"); m.diffuse_color = rgba
    o.data.materials.clear(); o.data.materials.append(m)
    print(report(o))
print(f"BUILD DONE {time.time() - t0:.0f}s")
