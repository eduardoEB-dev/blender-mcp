"""Trophy renders with the machine -> Renders/2026-12-09_machine/{PRE}{tag}.png. Optional line-1 globals: TAGS = "front,obl", WHO = "boy" / "girl", DIR = renders subfolder, CT = "TEXTURE" / "MATERIAL", PRE. Run via bx.py."""
import bpy
from mathutils import Vector, Matrix
G = globals(); WHO = G.get("WHO", "boy"); TAGS = G.get("TAGS"); OUT = "G:/Blender/blender-mcp/Projects/NPMixUp/Renders/" + G.get("DIR", "2026-12-09_machine") + "/" + G.get("PRE", "c_")
elf, bk = ("NP6_Elf", "NP7_Backing_Boy") if WHO == "boy" else ("NP5_Elf", "NP7_Backing_Girl"); keep = (elf, "NP7_Machine", "NP7_Cog")
S = bpy.context.scene; cam = bpy.data.objects["_rcam"]; sh = S.display.shading; show = [o for o in bpy.data.objects if o.name in keep + (bk, "NP_Base", "NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar")]
prev = {o.name: (o.hide_render, o.hide_get()) for o in bpy.data.objects}; pc = (cam.matrix_world.copy(), cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera)
pr = (S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity, S.view_settings.view_transform); mats = {}
VIEWS = (("trophy", (118, -70, 98), 215, (0, -1, 0)), ("trophy_obl", (118, -70, 98), 215, (.55, -.75, .3)), ("trophy_oblL", (118, -70, 98), 215, (-.55, -.75, .3)), ("front", (147, -75, 142), 118, (0, -1, 0)), ("left", (147, -75, 142), 118, (-.7, -.7, .1)), ("right", (147, -75, 142), 118, (.8, -.6, .1)), ("top", (147, -75, 142), 118, (0, -.6, .8)),
         ("globe", (146, -75, 161), 46, (0, -1, 0)), ("gauge", (174, -75, 125), 40, (0, -1, 0)), ("buttons", (146, -75, 108), 56, (0, -1, 0)), ("cloud", (116, -75, 176), 52, (0, -1, 0)), ("chimney", (182, -75, 175), 56, (0, -1, 0)), ("crack", (148, -75, 131), 40, (0, -1, 0)), ("pipe", (118, -75, 140), 56, (0, -1, 0)), ("bolts", (145, -75, 183), 44, (0, -1, 0)), ("puffs", (190, -75, 142), 34, (0, -1, 0)), ("low", (150, -75, 125), 80, (-.2, -.7, -.6)))
S.camera = cam
try:
    S.render.engine = "BLENDER_WORKBENCH"; sh.light = "STUDIO"; sh.show_cavity = False; sh.color_type = G.get("CT", "MATERIAL"); S.render.resolution_x = S.render.resolution_y = 1100; cam.data.type = "ORTHO"; cam.data.clip_end = 3000
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o not in show
    for o in show:
        o.hide_set(False)
        if o.name not in keep:
            for m in o.data.materials:
                if m: mats.setdefault(m.name, tuple(m.diffuse_color)); m.diffuse_color = o.color
    for tag, c, size, d in G.get("XV", VIEWS):
        if TAGS and tag not in TAGS.split(","): continue
        d = Vector(d).normalized(); cam.data.ortho_scale = size; cam.matrix_world = Matrix.Translation(Vector(c) + d * 600) @ (-d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        S.render.filepath = OUT + (WHO + "_" if tag.startswith("trophy") else "") + tag + ".png"; bpy.ops.render.render(write_still=True)
finally:
    for n, c in mats.items(): bpy.data.materials[n].diffuse_color = c
    for n, (h, g) in prev.items(): bpy.data.objects[n].hide_render = h; bpy.data.objects[n].hide_set(g)
    cam.matrix_world, cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera = pc
    S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity, S.view_settings.view_transform = pr
print("RENDERED", WHO, [o.name for o in show])
