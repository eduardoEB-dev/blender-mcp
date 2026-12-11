"""Workbench close-up of the placed elf (2026-12-09): env ELF_CLOSE = "x,z,size[,tag]" (world mm) -> Renders/2026-12-09_elf-girl/close_<tag>_{front,oblique}.png. Run via bx.py.
Default: whole elf."""
import bpy, os
from mathutils import Vector
S = bpy.context.scene; cam = bpy.data.objects["_rcam"]
show = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and (o.name.startswith(("NP4_Elf_", "NP3_")) or o.name == "NP_Base")]
prev = {o.name: o.hide_render for o in bpy.data.objects}
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = o not in show
S.render.engine = "BLENDER_WORKBENCH"; S.display.shading.light = "STUDIO"; S.display.shading.color_type = "OBJECT"; S.display.shading.show_cavity = True
x, z, size, *tag = (CLOSE := globals().get("CLOSE", "81,133,95,elf")).split(","); tag = tag[0] if tag else "elf"
ctr = Vector((float(x), -73.0, float(z))); cam.data.type = "ORTHO"; S.render.resolution_x = S.render.resolution_y = 1400
for t, d in (("front", Vector((0, -1, 0))), ("oblique", Vector((0.55, -0.75, 0.3)))):
    d.normalize(); cam.data.ortho_scale = float(size); cam.location = ctr + d * 600
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    S.render.filepath = f"G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_elf-girl/close_{tag}_{t}.png"; bpy.ops.render.render(write_still=True)
for n, h in prev.items(): bpy.data.objects[n].hide_render = h
print("RENDERED close", tag)
