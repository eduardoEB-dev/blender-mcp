"""Colour-split elf on the trophy (material colours) -> Renders/2026-12-09_elf-colours/c_{tag}.png. Run via bx.py. TAGS = comma list at the top limits the views."""
import bpy
from mathutils import Vector, Matrix
OUT = "G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_elf-colours/c_"
S = bpy.context.scene; cam = bpy.data.objects["_rcam"]; sh = S.display.shading
show = [o for o in bpy.data.objects if o.name in ("NP5_Elf", "NP5_Backing", "NP_Base", "NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar")]
prev = {o.name: o.hide_render for o in bpy.data.objects}; pc = (cam.matrix_world.copy(), cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera)
pr = (S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity); mats = {}
W = lambda x, z: (37.5 + x * .05, -75, 179 - z * .05)
VIEWS = (("trophy", (112, -70, 88), 190, (0, -1, 0)), ("trophy_obl", (112, -70, 88), 190, (.55, -.75, .3)), ("front", (82, -75, 134), 96, (0, -1, 0)), ("left", (82, -75, 134), 100, (-.7, -.7, .1)), ("right", (82, -75, 134), 100, (.8, -.6, .1)), ("top", (82, -75, 134), 100, (0, -.6, .8)),
         ("face", W(1200, 780), 36, (0, -1, 0)), ("bell", W(420, 820), 36, (0, -1, 0)), ("collar", W(1200, 1330), 36, (0, -1, 0)), ("hair", W(450, 1400), 45, (0, -1, 0)), ("earR", W(1560, 850), 30, (.5, -.85, 0)), ("fringe", W(1000, 560), 30, (0, -.9, -.4)))
TAGS = globals().get("TAGS"); S.camera = cam
try:
    S.render.engine = "BLENDER_WORKBENCH"; sh.light = "STUDIO"; sh.show_cavity = False; sh.color_type = "MATERIAL"; S.render.resolution_x = S.render.resolution_y = 1100; cam.data.type = "ORTHO"; cam.data.clip_end = 3000
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o not in show
    for o in show:
        if o.name != "NP5_Elf":
            for m in o.data.materials:
                if m: mats.setdefault(m.name, tuple(m.diffuse_color)); m.diffuse_color = o.color
    for tag, c, size, d in VIEWS:
        if TAGS and tag not in TAGS.split(","): continue
        d = Vector(d).normalized(); cam.data.ortho_scale = size; cam.matrix_world = Matrix.Translation(Vector(c) + d * 600) @ (-d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        S.render.filepath = OUT + tag + ".png"; bpy.ops.render.render(write_still=True)
finally:
    for n, c in mats.items(): bpy.data.materials[n].diffuse_color = c
    for n, h in prev.items(): bpy.data.objects[n].hide_render = h
    cam.matrix_world, cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera = pc
    S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity = pr
print("RENDERED")
