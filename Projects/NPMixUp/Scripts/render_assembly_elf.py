"""Workbench renders of assembly + placed elf (2026-12-09) -> Renders/2026-12-09_elf-girl/asm_elf_{front,oblique}.png. Run via bx.py."""
import bpy
from mathutils import Vector
S = bpy.context.scene; cam = bpy.data.objects["_rcam"]
show = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and (o.name.startswith(("NP4_Elf_", "NP3_")) or o.name == "NP_Base")]
prev = {o.name: o.hide_render for o in bpy.data.objects}
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = o not in show
S.render.engine = "BLENDER_WORKBENCH"; S.display.shading.light = "STUDIO"; S.display.shading.color_type = "OBJECT"; S.display.shading.show_cavity = True
dg = bpy.context.evaluated_depsgraph_get()
pts = [o.matrix_world @ Vector(c) for o in show for c in o.bound_box]
mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)]); ctr = (mn + mx) / 2
cam.data.type = "ORTHO"; S.render.resolution_x = S.render.resolution_y = 1400
for tag, d in (("front", Vector((0, -1, 0))), ("oblique", Vector((0.55, -0.75, 0.3)))):
    d.normalize(); cam.data.ortho_scale = max(mx.x - mn.x, mx.z - mn.z) * 1.08; cam.location = ctr + d * 600
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    S.render.filepath = f"G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_elf-girl/asm_elf_{tag}.png"; bpy.ops.render.render(write_still=True)
for n, h in prev.items(): bpy.data.objects[n].hide_render = h
print("RENDERED", [o.name for o in show])
