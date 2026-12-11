"""Trophy renders with the machine -> Renders/2026-12-09_machine/{PRE}{tag}.png. Optional line-1 globals: TAGS = "front,obl", WHO = "boy" / "girl", CT = "TEXTURE" / "MATERIAL", PRE. Run via bx.py."""
import bpy
from mathutils import Vector, Matrix
G = globals(); WHO = G.get("WHO", "boy"); TAGS = G.get("TAGS"); OUT = "G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_machine/" + G.get("PRE", "c_")
elf, bk = ("NP6_Elf", "NP7_Backing_Boy") if WHO == "boy" else ("NP5_Elf", "NP7_Backing_Girl"); keep = (elf, "NP7_Machine", "NP7_Cog")
S = bpy.context.scene; cam = bpy.data.objects["_rcam"]; sh = S.display.shading; show = [o for o in bpy.data.objects if o.name in keep + (bk, "NP_Base", "NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar")]
prev = {o.name: (o.hide_render, o.hide_get()) for o in bpy.data.objects}; pc = (cam.matrix_world.copy(), cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera)
pr = (S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity, S.view_settings.view_transform); mats = {}
VIEWS = (("x1", (146, -80, 104), 40, (-.1, -.75, -.6)), ("x2", (126, -78, 122), 50, (-.75, -.65, .1)), ("x3", (146, -80, 160), 44, (-.5, -.8, .3)), ("x4", (172, -80, 120), 46, (.6, -.75, -.2)))
for n_ in ("NP6_Elf",): HIDE = n_
S.camera = cam
try:
    S.render.engine = "BLENDER_WORKBENCH"; sh.light = "STUDIO"; sh.show_cavity = False; sh.color_type = G.get("CT", "MATERIAL"); S.render.resolution_x = S.render.resolution_y = 1100; cam.data.type = "ORTHO"; cam.data.clip_end = 3000
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o not in show or o.name in ('NP6_Elf', 'NP3_Red', 'NP3_Cream', 'NP3_Yellow')
    for o in show:
        o.hide_set(False)
        if o.name not in keep:
            for m in o.data.materials:
                if m: mats.setdefault(m.name, tuple(m.diffuse_color)); m.diffuse_color = o.color
    for tag, c, size, d in VIEWS:
        if TAGS and tag not in TAGS.split(","): continue
        d = Vector(d).normalized(); cam.data.ortho_scale = size; cam.matrix_world = Matrix.Translation(Vector(c) + d * 600) @ (-d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        S.render.filepath = OUT + (WHO + "_" if tag.startswith("trophy") else "") + tag + ".png"; bpy.ops.render.render(write_still=True)
finally:
    for n, c in mats.items(): bpy.data.materials[n].diffuse_color = c
    for n, (h, g) in prev.items(): bpy.data.objects[n].hide_render = h; bpy.data.objects[n].hide_set(g)
    cam.matrix_world, cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera = pc
    S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity, S.view_settings.view_transform = pr
print("RENDERED", WHO, [o.name for o in show])
