"""Body-split FEASIBILITY prototype (Claude, BODY_PLAN.md). Rough cutters, NOT production geometry.
Loads MASTER from Blender/Spitfire_Source.blend (read-only, appended), applies Manifold booleans:
  body = master - underbody slab(z<Z_CUT) - cockpit prism - 4 wheel wells - windshield box - roof-bundle box
  parts kept for preview: chassis = master ∩ slab, interior = master ∩ cockpit prism
Saves Blender/Spitfire_BodyProto_v001.blend + renders to Renders/2026-12-14_body-plan/, stats JSON to Data/b1_body_proto.json.
Run: blender -b --factory-startup --python b1_body_proto.py -- <ModelCar dir>
"""
import bpy, bmesh, sys, os, json, time
from mathutils import Vector
ROOT = sys.argv[sys.argv.index("--") + 1]
Z_CUT = 15.0
W = {"FL": (37.75, -68.96), "FR": (-37.75, -68.96), "RL": (38.7, 60.96), "RR": (-38.7, 60.96)}
R_TIRE, WELL_CLR = 21.0, 1.0
REN = os.path.join(ROOT, "Renders", "2026-12-14_body-plan"); os.makedirs(REN, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
with bpy.data.libraries.load(os.path.join(ROOT, "Blender", "Spitfire_Source.blend"), link=False) as (src, dst):
    dst.objects = ["MASTER_Spitfire_240"]
m = dst.objects[0]; sc.collection.objects.link(m); m.hide_select = False
def box(name, x0, x1, y0, y1, z0, z1):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    bm.to_mesh(me); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def cyl_x(name, cx, cy, cz, r, x0, x1):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=r, radius2=r, depth=abs(x1 - x0))
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(1.5707963, 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(((x0 + x1) / 2, cy, cz)))
    bm.to_mesh(me); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def boolean(target, cutter, op):
    md = target.modifiers.new("b", 'BOOLEAN'); md.object = cutter; md.operation = op; md.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target; t = time.time(); bpy.ops.object.modifier_apply(modifier="b"); return round(time.time() - t, 1)
def dup(o, name):
    c = o.copy(); c.data = o.data.copy(); c.name = c.data.name = name; sc.collection.objects.link(c); return c
cut = []
slab = box("CUT_slab", -60, 60, -130, 130, -5, Z_CUT); cut.append(slab)
cock = box("CUT_cockpit", -33.5, 33.5, -8, 44, 18, 95); cut.append(cock)
ws = box("CUT_windshield", -40, 40, -33, -3, 56.5, 95); cut.append(ws)
roof = box("CUT_roof", -30, 30, 44, 66, 53.5, 95); cut.append(roof)
wells = []
for k, (x, y) in W.items():
    sgn = 1 if x > 0 else -1; xi, xo = sgn * 29.0, sgn * 45.6
    wells.append(cyl_x("CUT_well_" + k, x, y, R_TIRE, R_TIRE + WELL_CLR, min(xi, xo), max(xi, xo)))
    wells.append(box("CUT_wellbox_" + k, min(xi, xo), max(xi, xo), y - R_TIRE - WELL_CLR, y + R_TIRE + WELL_CLR, -5, R_TIRE))
stats = {"Z_CUT": Z_CUT, "wheels": W, "R_tire": R_TIRE, "well_clearance": WELL_CLR, "times_s": {}}
chassis = dup(m, "PROTO_chassis_black"); stats["times_s"]["chassis"] = boolean(chassis, slab, 'INTERSECT')
interior = dup(m, "PROTO_interior_black"); stats["times_s"]["interior"] = boolean(interior, cock, 'INTERSECT')
body = dup(m, "PROTO_body_red")
for c in cut + wells:
    stats["times_s"][c.name] = boolean(body, c, 'DIFFERENCE')
for w in wells: stats["times_s"]["chassis_" + w.name] = boolean(chassis, w, 'DIFFERENCE')
def topo(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = {"tris": sum(len(f.verts) - 2 for f in bm.faces), "open": sum(1 for e in bm.edges if e.is_boundary),
         "nonmanifold": sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary),
         "volume_mm3": round(bm.calc_volume(signed=True), 1), "dims": [round(d, 2) for d in o.dimensions]}
    bm.free(); return r
for o in (body, chassis, interior): stats[o.name] = topo(o)
for c in cut + wells: c.hide_render = True; c.hide_set(True)
m.hide_render = True; m.hide_set(True)
mat = {"PROTO_body_red": (0.77, 0.1, 0.09, 1), "PROTO_chassis_black": (0.12, 0.12, 0.13, 1), "PROTO_interior_black": (0.2, 0.2, 0.22, 1)}
for o in (body, chassis, interior): o.color = mat[o.name]
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True
sc.render.resolution_x, sc.render.resolution_y = 1400, 900
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start, cd.clip_end = 1, 5000
views = {"threequarter_front": ((260, -300, 220), 'PERSP'), "side_left": ((600, 0, 35), 'ORTHO'), "bottom": ((0, 0, -600), 'ORTHO'), "threequarter_rear_low": ((-260, 280, 60), 'PERSP')}
def look(at):
    d = Vector((0, 0, 35)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
for name, (loc, typ) in views.items():
    cam.location = loc; cd.type = typ; cd.ortho_scale = 260; cd.lens = 60; look(None)
    if name == "bottom": cam.rotation_euler = (3.14159, 0, 0)
    sc.render.filepath = os.path.join(REN, f"proto_{name}.png"); bpy.ops.render.render(write_still=True)
# exploded view
body.location.z += 0; chassis.location.z -= 25; interior.location.z += 45
cam.location = (260, -300, 220); cd.type = 'PERSP'; look(None)
sc.render.filepath = os.path.join(REN, "proto_exploded.png"); bpy.ops.render.render(write_still=True)
chassis.location.z += 25; interior.location.z -= 45
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "Blender", "Spitfire_BodyProto_v001.blend"), compress=True)
json.dump(stats, open(os.path.join(ROOT, "Data", "b1_body_proto.json"), "w"), indent=1)
print("@@STATS", json.dumps(stats))
