"""Both trophy backings with the machine: NP7_Backing_Boy / NP7_Backing_Girl (Work/{boy,girl}_machine_backing.json), same build as boy_build_backing.py. Old NP5 / NP6 / NP3 backings kept, hidden. Machine gets the live RibbonClip.
Shows the boy trophy; girl = hide NP6_Elf + NP7_Backing_Boy, show NP5_Elf + NP7_Backing_Girl. Run via bx.py."""
import bpy, bmesh, json
from mathutils import Vector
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
for who, NAME in (("boy", "NP7_Backing_Boy"), ("girl", "NP7_Backing_Girl")):
    J = json.load(open("G:/Blender/blender-mcp/Projects/NPMixUp/Work/" + who + "_machine_backing.json"))
    CX, ZT, YBACK = 112.75, 22.614, -65.0              # base centre x, base top z, backing back face y (world, = slot back wall + 0.2)
    X0, Z0 = 900.0, 20.0                               # where build_ribbon_svg.py put the NP3_* parts
    NAVY = (0.011, 0.023, 0.112, 1.0)
    V_ = J["variants"]["FINAL"]; T, PD = J["T"], J["pocket_d"]
    for o in [o for o in bpy.data.objects if o.name.startswith("NPV_") or o.name.startswith("_tv_") or o.name == NAME]: bpy.data.objects.remove(o)
    S = V_["steps"]; bk = prism(NAME, S[0]["polys"], 0.0, S[0]["h"])
    for k, s in enumerate(S[1:]): boolean(bk, prism(f"_tv_{k}", s["polys"], 0.1, s["h"]), "UNION")
    boolean(bk, prism("_tv_tab", V_["tab"], 0.0, T), "UNION")
    boolean(bk, prism("_tv_pk", V_["pocket"], T - PD, T + 1.0), "DIFFERENCE")
    bk.location = (CX, YBACK, ZT); bk.color = NAVY
    m = bpy.data.materials.get("NP_Base_navy"); bk.data.materials.clear(); bk.data.materials.append(m)
    print(report(bk))
    for n in ("NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar"):
        o = bpy.data.objects[n]; o.scale = (1, 1, 1); o.location = (CX - X0, YBACK - (T - PD), ZT + V_["lift"] - Z0); o.hide_set(False)



e = bpy.data.objects["NP7_Machine"]
for q in [q for q in e.modifiers if q.name == "RibbonClip"]: e.modifiers.remove(q)
q = e.modifiers.new("RibbonClip", "BOOLEAN"); q.operation = "DIFFERENCE"; q.object = bpy.data.objects["_ElfClip"]; q.solver = "MANIFOLD"
for n in ("NP5_Backing", "NP6_Backing", "NP3_Backing", "NP5_Elf", "NP7_Backing_Girl", "Tripo_Machine_Src"):
    if n in bpy.data.objects: bpy.data.objects[n].hide_set(True)
for n in ("NP6_Elf", "NP7_Backing_Boy", "NP7_Machine"): bpy.data.objects[n].hide_set(False)
bpy.context.view_layer.update(); ev = e.evaluated_get(bpy.context.evaluated_depsgraph_get()); b = bmesh.new(); b.from_mesh(ev.to_mesh())
print("NP7_Machine clipped: tris", len(b.faces), "nonmanifold", sum(1 for x in b.edges if not x.is_manifold)); b.free(); ev.to_mesh_clear()
