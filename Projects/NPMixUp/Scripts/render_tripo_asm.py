"""Assembly with the Tripo elf NP5_Elf (texture colours) -> Renders/2026-12-09_tripo-elf/asm_{tag}.png. Run via bx.py."""
import bpy
from mathutils import Vector, Matrix
OUT = "G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_tripo-elf/asm_"
S = bpy.context.scene; cam = bpy.data.objects["_rcam"]; sh = S.display.shading
show = [o for o in bpy.data.objects if o.name in ("NP5_Elf", "NP5_Backing", "NP_Base", "NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar")]
prev = {o.name: o.hide_render for o in bpy.data.objects}; pc = (cam.matrix_world.copy(), cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera)
pr = (S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity)
S.camera = cam; S.render.engine = "BLENDER_WORKBENCH"; sh.light = "STUDIO"; sh.show_cavity = True; sh.color_type = "TEXTURE"; S.render.resolution_x = S.render.resolution_y = 1400
cam.data.type = "ORTHO"; cam.data.clip_end = 3000
mats = {}
try:
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o not in show
    for o in show:                                   # texture mode shows material viewport colour on untextured parts -> use object colours there
        if o.name != "NP5_Elf":
            for m in o.data.materials:
                if m: mats.setdefault(m.name, tuple(m.diffuse_color)); m.diffuse_color = o.color
    VIEWS = (("front", (112, -70, 88), 190, (0, -1, 0)), ("oblique", (112, -70, 88), 190, (.55, -.75, .3)), ("side", (112, -70, 88), 190, (1, -.05, .05)),
                            ("close_front", (82, -75, 134), 100, (0, -1, 0)), ("close_oblique", (82, -75, 134), 100, (.6, -.7, .2)), ("close_left", (82, -75, 134), 100, (-.7, -.7, .1)), ("close_low", (85, -75, 112), 75, (.35, -.8, -.45)))
    ONLY = globals().get("ONLY"); VIEWS = globals().get("XVIEWS", ()) if ONLY == "x" else VIEWS; sh.color_type = globals().get("CT", "TEXTURE")
    for tag, c, size, d in VIEWS:
        d = Vector(d).normalized(); cam.data.ortho_scale = size; cam.matrix_world = Matrix.Translation(Vector(c) + d * 600) @ (-d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        S.render.filepath = OUT + tag + ".png"; bpy.ops.render.render(write_still=True)
finally:
    for n, c in mats.items(): bpy.data.materials[n].diffuse_color = c
    for n, h in prev.items(): bpy.data.objects[n].hide_render = h
    cam.matrix_world, cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera = pc
    S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity = pr
print("RENDERED", [o.name for o in show])
