"""Ribbon v2 in Blender (no export). Input Work/ribbon_v2.json (ribbon_v2.py). Run: python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_ribbon_v2.py
Makes NP3_Red (back 3.0 + panel 5.0, pockets cut), NP3_Cream (The Great / North Pole), NP3_Yellow (rims + border + Magic Mix-Up), NP3_Stars (own piece).
Every part: front edges bevelled (widths in json "bevel"), flat back y=0, front = -y. Placed at X0 (beside NP2_*). Old NP2_* hidden, not deleted."""
import bpy, bmesh, json
from mathutils import Matrix
J = json.load(open("G:/Blender/blender-mcp/Projects/NPMixUp/Work/ribbon_v2.json"))
BEV = J["bevel"]
X0, Z0 = 900.0, 20.0
SEG = 6                                   # bevel segments (round look)
COL = {"NP3_Red": (0.78, 0.06, 0.18, 1), "NP3_Cream": (0.95, 0.9, 0.78, 1), "NP3_Yellow": (0.96, 0.77, 0.0, 1), "NP3_Stars": (1.0, 0.85, 0.1, 1)}
def bevel_front(bm, y, w, clamp=True):
    """dissolve the triangulated front into n-gons, bevel the front outline edges, re-triangulate"""
    on = lambda v: abs(v.co.y - y) < 1e-4
    front = [f for f in bm.faces if all(on(v) for v in f.verts)]
    bmesh.ops.dissolve_faces(bm, faces=front, use_verts=False)
    bm.normal_update()
    edges = [e for e in bm.edges if on(e.verts[0]) and on(e.verts[1]) and len(e.link_faces) == 2
             and any(abs(f.normal.y) < 0.5 for f in e.link_faces)]
    bmesh.ops.bevel(bm, geom=edges, offset=w, offset_type="OFFSET", profile_type="SUPERELLIPSE", segments=SEG, profile=0.5,
                    affect="EDGES", clamp_overlap=clamp)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
def prism(name, polys, d0, d1, bev=0.0, clamp=True):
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
    if bev > 0: bevel_front(bm, -d1, bev, clamp); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def boolean(t, c, op):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name)
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); v = b.calc_volume(); f = len(b.faces); b.free()
    return f"PART {o.name}: faces {f} nonmanifold {n} vol {v:.0f} dims {tuple(round(d, 1) for d in o.dimensions)}"
for o in bpy.data.objects:
    if o.name.startswith("NP2_"): o.hide_set(True); o.hide_render = True
for n in list(COL) + [o.name for o in bpy.data.objects if o.name.startswith("_t_")]:
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
tmp = []
r0, r1 = J["red"]
red = prism("NP3_Red", r0["polys"], 0.0, r0["d"], BEV["back"], clamp=False)   # clamp on = bevel shrinks to ~0.03 mm
c = prism("_t_panel", r1["polys"], 0.0, r1["d"], BEV["panel"], clamp=False); boolean(red, c, "UNION"); tmp.append(c)
parts = {"cream": [], "yellow": []}
for it in J["inlays"]:
    if not it["polys"]: continue
    c = prism("_t_in_" + it["name"], it["polys"], it["d0"], 50.0); boolean(red, c, "DIFFERENCE"); tmp.append(c)
    parts["cream" if it["name"] == "cream" else "yellow"].append(prism("_t_part_" + it["name"], it["polys"], it["d0"], it["d1"], BEV[it["name"]]))
pk = prism("_t_pocket", J["pocket"], -1.0, 50.0); boolean(red, pk, "DIFFERENCE"); tmp.append(pk)
for key, name in (("cream", "NP3_Cream"), ("yellow", "NP3_Yellow")):
    first = parts[key][0]; first.name = name
    for o in parts[key][1:]: boolean(first, o, "UNION"); tmp.append(o)
prism("NP3_Stars", J["stars"]["polys"], 0.0, J["stars"]["d"], BEV["stars"])
for o in tmp:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
for n, col in COL.items():
    o = bpy.data.objects[n]; o.data.transform(Matrix.Translation((X0, 0, Z0))); o.color = col
    m = bpy.data.materials.get(n + "_mat") or bpy.data.materials.new(n + "_mat"); m.diffuse_color = col
    o.data.materials.clear(); o.data.materials.append(m)
    print(report(o))
print("BUILD DONE")
