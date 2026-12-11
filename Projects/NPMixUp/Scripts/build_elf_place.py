"""Place the domed elf NP4_Elf_* on the assembly (2026-12-09), NON-destructive: object transform + live Boolean (ribbon clip).
Mesh data stays at the build spot (x 1100, z 20); object matrix = place @ scale @ un-offset. Back sunk POCKET into the backing.
Clip = ribbon silhouette (+0.3) prism (Work/elf_place.json from elf_place.py) -> elf goes BEHIND the ribbon (Trophy 2 style).
Run: python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_elf_place.py"""
import bpy, bmesh, json
from mathutils import Matrix

BACK_Y, POCKET = -71.0, 2.0                        # backing front face y (world), elf back sunk this deep
BX, BZ = 1100.2, 20.2                              # elf build-spot min x / min z (mesh data)
J = json.load(open("G:/Blender/blender-mcp/Projects/NPMixUp/Work/elf_place.json"))
S, XL, ZB = J["S"], J["XL"], J["ZB"]               # placement lives in elf_place.py
def prism(name, polys, y0, y1):
    bm = bmesh.new()
    for p in polys:
        vf, vb = {}, {}
        def V(pt, y, d):
            k = (round(pt[0], 5), round(pt[1], 5))
            if k not in d: d[k] = bm.verts.new((pt[0], y, pt[1]))
            return d[k]
        for a, b, c in p["tris"]:
            try: bm.faces.new((V(a, y1, vf), V(b, y1, vf), V(c, y1, vf)))
            except ValueError: pass
            try: bm.faces.new((V(c, y0, vb), V(b, y0, vb), V(a, y0, vb)))
            except ValueError: pass
        for ring in p["rings"]:
            for i in range(len(ring)):
                a, b = ring[i], ring[(i + 1) % len(ring)]
                try: bm.faces.new((V(a, y1, vf), V(b, y1, vf), V(b, y0, vb), V(a, y0, vb)))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
clip = prism("_ElfClip", J["clip"], -60.0, -95.0); clip.hide_set(True); clip.hide_render = True; clip.display_type = "WIRE"
M = Matrix.Translation((XL, BACK_Y + POCKET, ZB)) @ Matrix.Diagonal((S, 1, S, 1)) @ Matrix.Translation((-BX, 0, -BZ))
for o in [o for o in bpy.data.objects if o.name.startswith("NP4_Elf_")]:
    o.matrix_world = M
    for m in [m for m in o.modifiers if m.name == "RibbonClip"]: o.modifiers.remove(m)
    m = o.modifiers.new("RibbonClip", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = clip; m.solver = "MANIFOLD"
    o.hide_set(False)
bb = [o.matrix_world @ __import__("mathutils").Vector(c) for o in bpy.data.objects if o.name.startswith("NP4_Elf_") for c in o.bound_box]
print("PLACED elf x %.1f..%.1f z %.1f..%.1f y %.1f..%.1f" % (min(p.x for p in bb), max(p.x for p in bb), min(p.z for p in bb), max(p.z for p in bb), min(p.y for p in bb), max(p.y for p in bb)))
