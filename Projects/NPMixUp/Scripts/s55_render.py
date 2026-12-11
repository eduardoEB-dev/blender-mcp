"""renders the assembled 55 % trophy (girl, boy) from the real print meshes, headless, read only -> Renders/2026-12-10_size55/"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; K = .55; bpy.ops.wm.open_mainfile(filepath=R + "Blender/NPMixUp_Size55.blend"); S = bpy.context.scene; OB = bpy.data.objects
def mat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .45; return m
n = Vector((0, -.989, .149)).normalized(); x = Vector((1, 0, 0)); y = n.cross(x); base = OB["NP_Base"]; base.data.materials.clear(); base.data.materials.append(bpy.data.materials["Navy"])
C = Vector((62.01, -49.23, 6.91)) - n * .82; PM = Matrix.Translation(C) @ Matrix((x, y, n)).transposed().to_4x4()
for f, c in (("Frame", (.77, .51, .138)), ("Plate", (.93, .79, .73)), ("Text_Olivia", (.011, .023, .112)), ("Text_Samson", (.011, .023, .112))):
    bpy.ops.wm.stl_import(filepath=R + f"STL/Size55/NamePlates/NamePlate55_{f}.stl"); o = bpy.context.object; o.name = f; o.data.materials.clear(); o.data.materials.append(mat(f, c)); o.matrix_world = PM
z0 = -4.1859 * K; fl = bpy.data.meshes.new("f"); fl.from_pydata([(-2000, -2000, z0), (2000, -2000, z0), (2000, 600, z0), (-2000, 600, z0)], [], [(0, 1, 2, 3)]); fl.materials.append(mat("fl", (.55, .55, .56))); S.collection.objects.link(bpy.data.objects.new("f", fl))
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.75, .78, .82, 1); bg.inputs[1].default_value = .55
for rot, e, a in (((48, 0, -28), 2.6, 12), ((65, 0, 45), .8, 30)): l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = math.radians(a); o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(r) for r in rot]; S.collection.objects.link(o)
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); S.collection.objects.link(cam); S.camera = cam; cd.clip_end = 5000; S.render.engine = "CYCLES"; S.cycles.samples = 96; S.cycles.use_denoising = True; S.view_settings.view_transform = "Standard"
p = bpy.context.preferences.addons["cycles"].preferences
try: p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; S.cycles.device = "GPU"
except Exception as e: print(e)
def shot(name, loc, tgt, lens, res): S.render.resolution_x, S.render.resolution_y = res; d = Vector(tgt) - Vector(loc); cam.matrix_world = Matrix.Translation(loc) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4(); cd.lens = lens; S.render.filepath = R + "Renders/2026-12-10_size55/" + name + ".png"; bpy.ops.render.render(write_still=True)
for who, off, nm in (("girl", "Boy", "Text_Olivia"), ("boy", "Girl", "Text_Samson")):
    for o in OB:
        if o.type == "MESH": h = off in o.name or (o.name.startswith("Text_") and o.name != nm); o.hide_set(h); o.hide_render = h
    shot(who + "_front", (64, -620, 60), (64, -40, 53), 135, (1500, 1600)); shot(who + "_angle", (230, -470, 190), (62, -40, 50), 115, (1500, 1600))
print("DONE")
