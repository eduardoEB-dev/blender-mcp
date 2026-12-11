"""Tripo elf alone (textured + clay; front/oblique/side/back) + current elf alone from the same front/oblique -> Renders/2026-12-09_tripo-elf. Run via bx.py."""
import bpy, os
from mathutils import Vector
OUT = "G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_tripo-elf/"; os.makedirs(OUT, exist_ok=True)
S = bpy.context.scene; cam = bpy.data.objects["_rcam"]; sh = S.display.shading
prev = {o.name: o.hide_render for o in bpy.data.objects}; pc = (cam.matrix_world.copy(), cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera)
pr = (S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity)
S.camera = cam; S.render.engine = "BLENDER_WORKBENCH"; sh.light = "STUDIO"; sh.show_cavity = True; S.render.resolution_x = S.render.resolution_y = 1200
cam.data.type = "ORTHO"; cam.data.clip_end = 3000
V = {"front": (0, -1, 0), "oblique": (.6, -.75, .25), "side": (1, 0, 0), "back": (0, 1, 0)}
def shot(objs, views, col, tag):
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o not in objs
    P = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); ctr = (lo + hi) / 2
    cam.data.ortho_scale = (hi.z - lo.z) * 1.12; sh.color_type = col
    for v in views:
        d = Vector(V[v]).normalized(); cam.matrix_world = __import__("mathutils").Matrix.Translation(ctr + d * 600) @ (-d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        S.render.filepath = OUT + f"{tag}_{v}.png"; bpy.ops.render.render(write_still=True)
t = [bpy.data.objects["Tripo_ElfGirl_Src"]]; cur = [o for o in bpy.data.objects if o.name.startswith("NP4_Elf_") and o.visible_get()]
try:
    shot(t, V, "TEXTURE", "tripo_tex"); shot(t, V, "SINGLE", "tripo_clay"); shot(cur, ("front", "oblique"), "OBJECT", "current")
finally:
    for n, h in prev.items(): bpy.data.objects[n].hide_render = h
    cam.matrix_world, cam.data.type, cam.data.ortho_scale, cam.data.clip_end, S.camera = pc
    S.render.engine, S.render.filepath, S.render.resolution_x, S.render.resolution_y, sh.light, sh.color_type, sh.show_cavity = pr
print("RENDERED")
