"""Backing preview (2026-12-09): variants A (confined) / B (overhang left) from Work/backing.json, each on a COPY of NP_Base
(slot cut in the copy only) with linked copies of the NP3_* ribbon parts. Real NP_Base untouched. Renders front + oblique.
Run: python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_backing.py"""
import bpy, bmesh, json
from mathutils import Vector, Matrix
J = json.load(open("G:/Blender/blender-mcp/Projects/NPMixUp/Work/backing.json"))
OUT = "G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_ribbon-v2"
CX, ZT = 112.75, 22.614                           # base centre x, base top z (world)
YBACK = -65.0                                     # backing back face y (front face = YBACK - T); slot centred on base top depth (-88..-48)
X0, Z0 = 900.0, 20.0                               # where build_ribbon_svg.py put the NP3_* parts
DX = {"S100": 250.0, "S133": 470.0}                      # preview positions (x offset from the real base)
NAVY = (0.011, 0.023, 0.112, 1.0)
T, PD = J["T"], J["pocket_d"]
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
def boxobj(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.transform(Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    bm.transform(Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def mat(o, col):
    o.color = col; m = bpy.data.materials.get("NP_Base_navy"); o.data.materials.clear(); o.data.materials.append(m)
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); b.free()
    return f"PART {o.name}: nonmanifold {n} dims {tuple(round(d, 1) for d in o.dimensions)}"
for o in [o for o in bpy.data.objects if o.name.startswith("NPV_") or o.name.startswith("_tv_")]: bpy.data.objects.remove(o)
base = bpy.data.objects["NP_Base"]; groups = {}
for v, V_ in J["variants"].items():
    dx, sh = DX[v], V_["shift"]; objs = []
    # base copy + slot
    bc = base.copy(); bc.data = base.data.copy(); bc.name = f"NPV_{v}_Base"; bpy.context.scene.collection.objects.link(bc)
    bc.location = base.location + Vector((dx, 0, 0)); bc.hide_set(False); bc.hide_render = False
    L = J["tab"]["L"] / 2 + 0.2; sx = CX + dx + sh
    cut = boxobj("_tv_slot", sx - L, sx + L, YBACK - T - 0.2, YBACK + 0.2, ZT - J["tab"]["H"] - 0.2, ZT + 1.0)
    boolean(bc, cut, "DIFFERENCE"); objs.append(bc)          # cutter is in world coords already
    # backing (local: x', -d, y') -> world
    S = V_["steps"]; bk = prism(f"NPV_{v}_Backing", S[0]["polys"], 0.0, S[0]["h"])
    for k, s in enumerate(S[1:]): boolean(bk, prism(f"_tv_{k}", s["polys"], 0.1, s["h"]), "UNION")
    boolean(bk, prism("_tv_tab", V_["tab"], 0.0, T), "UNION")
    boolean(bk, prism("_tv_pk", V_["pocket"], T - PD, T + 1.0), "DIFFERENCE")
    bk.location = (CX + dx, YBACK, ZT); mat(bk, NAVY); objs.append(bk); print(report(bk))
    # ribbon parts: linked copies, back face in the indent
    for n in ("NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar"):
        src = bpy.data.objects[n]; o = bpy.data.objects.new(f"NPV_{v}_{n[4:]}", src.data); o.color = src.color
        bpy.context.scene.collection.objects.link(o); sc = V_["scale"]; o.scale = (sc, 1.0, sc); o.location = (CX + dx + sh - sc * X0, YBACK - (T - PD), ZT + V_["lift"] - sc * Z0); objs.append(o)
    groups[v] = objs
# renders
S_ = bpy.context.scene; cam = bpy.data.objects["_rcam"]; prev = {x.name: x.hide_render for x in bpy.data.objects}
S_.render.engine = "BLENDER_WORKBENCH"; S_.display.shading.light = "STUDIO"; S_.display.shading.color_type = "OBJECT"
cam.data.type = "ORTHO"; S_.render.resolution_x, S_.render.resolution_y = 1400, 1100
for v, objs in groups.items():
    for x in bpy.data.objects:
        if x.type == "MESH": x.hide_render = x not in objs
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)]); ctr = (mn + mx) / 2
    for tag, d in (("front", Vector((0, -1, 0.12))), ("oblique", Vector((-0.55, -0.75, 0.35)))):
        d.normalize(); cam.data.ortho_scale = (mx.x - mn.x) * 1.25; cam.location = ctr + d * 400
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); S_.render.filepath = f"{OUT}/backing_{v}_{tag}.png"
        bpy.ops.render.render(write_still=True)
# exploded view: backing + ribbon lifted 25 mm so the slot and tab show
LIFT = 25.0
for v, objs in groups.items():
    up = [o for o in objs if not o.name.endswith("_Base")]
    for o in up: o.location.z += LIFT
    for x in bpy.data.objects:
        if x.type == "MESH": x.hide_render = x not in objs
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)]); ctr = (mn + mx) / 2
    d = Vector((-0.45, -0.7, 0.55)); d.normalize(); cam.data.ortho_scale = (mx.x - mn.x) * 1.25; cam.location = ctr + d * 400
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); S_.render.filepath = f"{OUT}/backing_{v}_exploded.png"; bpy.ops.render.render(write_still=True)
    for o in up: o.location.z -= LIFT
for n, h in prev.items():
    if n in bpy.data.objects: bpy.data.objects[n].hide_render = h
print("RENDERED", ", ".join(f"backing_{v}_front/oblique" for v in groups))
