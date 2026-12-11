"""Render NP4_Elf_* (front, oblique, side, close) -> Renders/2026-12-09_elf-girl/. Workbench, cheap. Run via bx.py."""
import bpy
from mathutils import Vector
S = bpy.context.scene; cam = bpy.data.objects["_rcam"]
show = [o for o in bpy.data.objects if o.name.startswith("NP4_Elf")]
prev = {x.name: x.hide_render for x in bpy.data.objects}
for x in bpy.data.objects:
    if x.type == "MESH": x.hide_render = x not in show
S.render.engine = "BLENDER_WORKBENCH"; S.display.shading.light = "STUDIO"; S.display.shading.color_type = "OBJECT"; S.display.shading.show_cavity = False
pts = [o.matrix_world @ Vector(c) for o in show for c in o.bound_box]
mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)]); ctr = (mn + mx) / 2
cam.data.type = "ORTHO"; D = "G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_elf-girl/"
for tag, d, c, sc, res in (("front", Vector((0, -1, 0)), ctr, 75, (1400, 1400)), ("oblique", Vector((0.55, -0.7, 0.45)), ctr, 80, (1400, 1400)),
                           ("side", Vector((1, -0.15, 0.1)), ctr, 75, (1400, 1400)), ("close", Vector((0.35, -0.85, 0.4)), Vector((ctr.x + 12, ctr.y, ctr.z + 2)), 34, (1400, 1400))):
    d.normalize(); cam.data.ortho_scale = sc; cam.location = c + d * 300; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    S.render.resolution_x, S.render.resolution_y = res
    S.render.filepath = D + f"elf3d_{tag}.png"; bpy.ops.render.render(write_still=True)
for n, h in prev.items(): bpy.data.objects[n].hide_render = h
print("RENDERED elf3d_front/oblique/side/close.png")
