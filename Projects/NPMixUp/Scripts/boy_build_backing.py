"""ELF BOY variant (NP6_Backing, from Work/boy_backing.json; NP3_Backing kept). Generated from build_backing_final.py.
Final backing (2026-12-09, user pick S133): NP3_Backing (navy) from Work/backing.json variant FINAL, standing in the NP_Base slot
(slot is cut by build_base_v2.py). Moves the NP3_* ribbon parts into the backing indent. Removes the NPV_* preview copies.
Order: ribbon_svg.py -> backing.py -> bx build_base_v2.py -> bx build_ribbon_svg.py -> bx build_backing_final.py
Run: python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_backing_final.py"""
import bpy, bmesh, json
from mathutils import Vector
J = json.load(open("G:/Blender/blender-mcp/Projects/NPMixUp/Work/boy_backing.json"))
CX, ZT, YBACK = 112.75, 22.614, -65.0              # base centre x, base top z, backing back face y (world, = slot back wall + 0.2)
X0, Z0 = 900.0, 20.0                               # where build_ribbon_svg.py put the NP3_* parts
NAVY = (0.011, 0.023, 0.112, 1.0)
V_ = J["variants"]["FINAL"]; T, PD = J["T"], J["pocket_d"]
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
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def boolean(t, c, op):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); v = b.calc_volume(); b.free()
    return f"PART {o.name}: nonmanifold {n} vol {v:.0f} dims {tuple(round(d, 1) for d in o.dimensions)}"
for o in [o for o in bpy.data.objects if o.name.startswith("NPV_") or o.name.startswith("_tv_") or o.name == "NP6_Backing"]: bpy.data.objects.remove(o)
S = V_["steps"]; bk = prism("NP6_Backing", S[0]["polys"], 0.0, S[0]["h"])
for k, s in enumerate(S[1:]): boolean(bk, prism(f"_tv_{k}", s["polys"], 0.1, s["h"]), "UNION")
boolean(bk, prism("_tv_tab", V_["tab"], 0.0, T), "UNION")
boolean(bk, prism("_tv_pk", V_["pocket"], T - PD, T + 1.0), "DIFFERENCE")
bk.location = (CX, YBACK, ZT); bk.color = NAVY
m = bpy.data.materials.get("NP_Base_navy"); bk.data.materials.clear(); bk.data.materials.append(m)
print(report(bk))
for n in ("NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar"):
    o = bpy.data.objects[n]; o.scale = (1, 1, 1); o.location = (CX - X0, YBACK - (T - PD), ZT + V_["lift"] - Z0); o.hide_set(False)
print("BACKING DONE")

# Tripo elf: clip to ribbon, hide the old elf + backing
e = bpy.data.objects["NP6_Elf"]
for q in [q for q in e.modifiers if q.name == "RibbonClip"]: e.modifiers.remove(q)
q = e.modifiers.new("RibbonClip", "BOOLEAN"); q.operation = "DIFFERENCE"; q.object = bpy.data.objects["_ElfClip"]; q.solver = "MANIFOLD"
for o in bpy.data.objects:
    if o.name.startswith(("NP4_Elf_", "NP5_")) or o.name == "NP3_Backing": o.hide_set(True)
bpy.context.view_layer.update(); ev = e.evaluated_get(bpy.context.evaluated_depsgraph_get()); b = bmesh.new(); b.from_mesh(ev.to_mesh())
print("NP6_Elf clipped: tris", len(b.faces), "nonmanifold", sum(1 for x in b.edges if not x.is_manifold)); b.free(); ev.to_mesh_clear()
