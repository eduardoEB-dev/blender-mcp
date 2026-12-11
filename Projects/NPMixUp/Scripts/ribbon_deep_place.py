"""Deep ribbon, step 3 (bx, open blend): Work/ribbon_deep_{NAME}.npz -> mesh of the NP3_* objects (names, place, colours kept). First run keeps the old flat ones as NP3flat_* (hidden). SAVE = save the blend. Line-1 globals: NAME, SAVE"""
import bpy, numpy as np, math
from mathutils import Vector
G = globals(); NAME = G.get("NAME", "d15"); X0, Z0 = 900.0, 20.0; Q = np.load("G:/Blender/blender-mcp/Projects/NPMixUp/Work/ribbon_deep_" + NAME + ".npz")
for n in ("NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar"):
    o = bpy.data.objects[n]; f = "NP3flat" + n[3:]
    if f not in bpy.data.objects:
        b = o.copy(); b.data = o.data.copy(); b.name = f; bpy.context.scene.collection.objects.link(b); b.hide_render = True; b.hide_set(True)
    me = bpy.data.meshes.new(n); me.from_pydata((Q[n + "_V"] + (X0, 0, Z0)).tolist(), [], Q[n + "_T"].tolist()); me.validate()
    for m in o.data.materials: me.materials.append(m)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35)) if n not in ("NP3_Stars",) else me.shade_flat()
    old = o.data; o.data = me
    if old.users == 0: bpy.data.meshes.remove(old)
bpy.context.view_layer.update()
for n in ("NP3_Red", "NP3_Cream", "NP3_Yellow", "NP3_Stars", "NP3_SmallStar"):
    o = bpy.data.objects[n]; c = [o.matrix_world @ Vector(v) for v in o.bound_box]; print(n, len(o.data.polygons), [(round(min(p[i] for p in c), 1), round(max(p[i] for p in c), 1)) for i in range(3)])
if G.get("SAVE"): bpy.ops.wm.save_mainfile(); print("SAVED BLEND")
