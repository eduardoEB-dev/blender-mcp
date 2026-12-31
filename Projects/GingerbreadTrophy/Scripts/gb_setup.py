"""Gingerbread: new blend from the raw STL + 4 review renders. Headless:
"C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_setup.py -- [out_root]
-> Blender/GingerbreadTrophy.blend (object GB_Raw: feet on z 0, centred x, front = -Y, raw mm, scale 1)
-> Renders/2026-12-14_review/raw_{front,back,side,oblique}.png. Prints GB_Raw dims (expect 71.15 x 21.90 x 90.55)."""
import bpy, sys, math
from mathutils import Vector
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = (argv[0].rstrip("/\\") + "/") if argv else P
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=OUT + "STL/Gingerbread_raw.stl")
o = bpy.context.selected_objects[0]; o.name = o.data.name = "GB_Raw"
bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
lo = Vector([min(c[i] for c in bb) for i in range(3)]); hi = Vector([max(c[i] for c in bb) for i in range(3)])
o.data.transform(__import__("mathutils").Matrix.Translation(Vector((-(lo.x + hi.x) / 2, 0, -lo.z))))
o.data.update(); o.data.shade_flat() if hasattr(o.data, "shade_flat") else None
print("GB_Raw dims", tuple(round(d, 2) for d in o.dimensions))
sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 900, 1100
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "SINGLE"; sc.display.shading.single_color = (0.75, 0.45, 0.2)
sc.display.shading.show_cavity = True
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 105
for name, loc in [("front", (0, -200, 45)), ("back", (0, 200, 45)), ("side", (200, 0, 45)), ("oblique", (-140, -160, 110))]:
    cam.location = loc; d = Vector((0, 0, 45)) - Vector(loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = OUT + f"Renders/2026-12-14_review/raw_{name}.png"; bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(cam)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "Blender/GingerbreadTrophy.blend")
print("saved", OUT + "Blender/GingerbreadTrophy.blend")
