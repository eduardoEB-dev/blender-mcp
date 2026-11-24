"""Headless, never saved: show only the V5 core + temp red/blue/orange marker meshes, render close-ups."""
import math
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector

here = Path(__file__).parent
d = np.load(here / "scan_data.npz")
co, tri, P = d["co"], d["tri"], d["pairs"]
AX = Vector((462.9, -8.35, 0))
sc = bpy.context.scene
core = bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"]
for o in sc.objects:
    o.hide_render = o is not core

def marker(name, k, rgba):
    t = np.unique(P[P[:, 2] == k][:, :2])
    pts = co[tri[t]].reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts.tolist(), [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(t))])
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    mod = ob.modifiers.new("s", "SOLIDIFY"); mod.thickness = 0.12; mod.offset = 0
    mat = bpy.data.materials.new(name); mat.diffuse_color = rgba; ob.data.materials.append(mat)
    ob.color = rgba
marker("M_cross", 0, (0.9, 0.05, 0.05, 1)); marker("M_overlap", 1, (0.1, 0.35, 1, 1)); marker("M_ambig", 2, (1, 0.55, 0, 1))
gm = bpy.data.materials.new("grey"); gm.diffuse_color = (0.82, 0.82, 0.8, 1)

sc.render.engine = next(e for e in ("BLENDER_WORKBENCH",) )
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "OBJECT"; core.color = (0.8, 0.8, 0.78, 1)
sh.show_cavity = True
sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"

def shot(name, target, direction, scale):
    t = AX + Vector(target)
    cam.location = t + Vector(direction).normalized() * 300
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale
    sc.render.filepath = str(here / name)
    bpy.ops.render.render(write_still=True)

shot("04_render_overview_front.png", (0, 0, 180), (0, -1, 0.15), 200)
shot("05_render_chin_closeup.png", (0, -48, 176), (0, -1, 0.25), 45)
shot("06_render_chin_oblique.png", (0, -48, 176), (0.7, -1, -0.2), 45)
shot("07_render_side_negX_crease.png", (-53, -15, 172), (-1, -0.3, 0.1), 40)
shot("08_render_side_posX_crease.png", (52, -15, 172), (1, -0.3, 0.1), 40)
print("@@DONE@@")
