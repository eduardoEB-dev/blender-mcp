"""Front ortho layers with alpha (world window x 20..240, z -5..215, 8 px/mm): ribbon + base, both elves, machine source (own window, local mm x -75..75, z 0..150). -> Work/machine_lay_*.png. Nothing in the scene is changed. Run via bx.py."""
import bpy
from mathutils import Vector, Matrix
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; S = bpy.context.scene; cam = bpy.data.objects["_rcam"]; sh = S.display.shading
prev = {o.name: (o.hide_render, o.hide_get(), o.hide_viewport) for o in bpy.data.objects}; pc = (cam.matrix_world.copy(), cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera)
pr = (S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity, S.render.film_transparent, S.render.image_settings.color_mode, S.view_settings.view_transform)
S.camera = cam; S.render.engine = "BLENDER_WORKBENCH"; sh.light = "STUDIO"; sh.show_cavity = True; S.render.film_transparent = True; S.render.image_settings.color_mode = "RGBA"; S.view_settings.view_transform = "Standard"
cam.data.type = "ORTHO"; cam.data.clip_end = 3000
def shot(names, cx, cz, size, px, col, out):
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o.name not in names
    for n in names: bpy.data.objects[n].hide_set(False)
    S.render.resolution_x = S.render.resolution_y = px; cam.data.ortho_scale = size; sh.color_type = col
    cam.matrix_world = Matrix.Translation((cx, -800, cz)) @ Vector((0, 1, 0)).to_track_quat("-Z", "Y").to_matrix().to_4x4(); S.render.filepath = W + out; bpy.ops.render.render(write_still=True)
try:
    front = [o.name for o in bpy.data.objects if o.type == "MESH" and o.name in ("NP3_Cream", "NP3_Red", "NP3_SmallStar", "NP3_Stars", "NP3_Yellow", "NP_Base", "NP_Frame", "NP_Plate", "NP_Text_Samson")]
    shot(front, 130, 105, 220, 1760, "MATERIAL", "machine_lay_front.png")
    for n in ("NP6_Elf", "NP5_Elf"): bpy.data.objects[n].modifiers["RibbonClip"].show_render = False      # unclipped, so the mockup can shift them
    shot(["NP6_Elf"], 130, 105, 220, 1760, "MATERIAL", "machine_lay_boy.png"); shot(["NP5_Elf"], 130, 105, 220, 1760, "MATERIAL", "machine_lay_girl.png")
    if "Tripo_Machine_Src" in bpy.data.objects: shot(["Tripo_Machine_Src"], bpy.data.objects["Tripo_Machine_Src"].matrix_world.translation.x, 75, 160, 1600, "TEXTURE", "machine_lay_src.png")
finally:
    for n in ("NP6_Elf", "NP5_Elf"): bpy.data.objects[n].modifiers["RibbonClip"].show_render = True
    for n, (h, g, v) in prev.items(): bpy.data.objects[n].hide_render = h; bpy.data.objects[n].hide_set(g)
    cam.matrix_world, cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera = pc
    S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity, S.render.film_transparent, S.render.image_settings.color_mode, S.view_settings.view_transform = pr
print("LAYERS", front)
