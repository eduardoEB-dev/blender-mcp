import bpy, sys, os, numpy as np, glob
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]; SP, OUT = argv[0], argv[1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
for nm, col in (("HB_R_pos", (0.85, 0.45, 0.35, 1)), ("HB_R_neg", (0.45, 0.6, 0.8, 1))):
    bpy.ops.wm.stl_import(filepath=os.path.join(SP, "cuts", nm + ".stl")); bpy.context.selected_objects[0].color = col
bpy.ops.wm.stl_import(filepath=os.path.join(SP, "in", "teddy_full.stl")); full = bpy.context.selected_objects[0]; full.name = "FULL"; full.color = (0.75, 0.75, 0.77, 1)
def curve(name, P, col, r):
    cd = bpy.data.curves.new(name, "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = r
    sp = cd.splines.new("POLY"); sp.points.add(len(P)); 
    for i, p in enumerate(list(P) + [P[0]]): sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new(name, cd); sc.collection.objects.link(ob); ob.color = col; return ob
loops = {"tripo_hb": np.load(os.path.join(SP, "tripo_hb_loop.npy"))}
for f in glob.glob(os.path.join(SP, "loop_*.npy")): loops[os.path.basename(f)[5:-4]] = np.load(f)
cols = {"tripo_hb": (1, 0.85, 0.1, 1), "tripo_part_5__0": (0.1, 0.9, 0.3, 1), "tripo_part_4__0": (0.1, 0.9, 0.3, 1), "tripo_part_8__0": (0.1, 0.9, 0.3, 1)}
for k, P in loops.items(): curve("L_" + k, P, cols.get(k, (0.9, 0.1, 0.1, 1)), 0.0018)
# planes for proposal
planes = [((0.0011, 0.0354, 0.5956), (0.002, -0.046, 0.999), 0.30), ((-0.0007, 0.2752, 0.1659), (0.004, -0.925, 0.381), 0.12),
          ((-0.2534, 0.0895, 0.9073), (0.929, -0.199, -0.311), 0.16), ((0.2522, 0.0916, 0.9034), (0.934, 0.191, 0.301), 0.16)]
mat = bpy.data.materials.new("pl")
for i, (p, n, s) in enumerate(planes):
    bpy.ops.mesh.primitive_plane_add(size=s, location=p); pl = bpy.context.object; pl.name = f"PL{i}"
    pl.rotation_euler = Vector(n).to_track_quat("Z", "Y").to_euler(); pl.color = (0.2, 0.9, 1.0, 1)
    w = pl.modifiers.new("w", "WIREFRAME"); w.thickness = 0.003
try: sc.render.engine = "BLENDER_WORKBENCH"
except TypeError as e: print(e)
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = True; sh.cavity_type = "WORLD"
sc.render.resolution_x = sc.render.resolution_y = 900
cd = bpy.data.cameras.new("cam"); cd.type = "ORTHO"; cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
def shot(name, d, c, size, show):
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE"): o.hide_render = not any(o.name.startswith(s) for s in show)
    d = Vector(d).normalized(); cam.location = Vector(c) + d * 4; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = size; cd.clip_end = 20; sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
neck = (0.0, 0.03, 0.596)
shot("neck_closeup_front_cut", (0.15, -1, 0.15), neck, 0.42, ["HB_R"])
shot("neck_closeup_front_cut_tripo", (0.15, -1, 0.15), neck, 0.42, ["HB_R", "L_tripo_hb"])
shot("neck_closeup_back_cut_tripo", (-0.3, 1, 0.2), neck, 0.42, ["HB_R", "L_tripo_hb"])
ctr = (0, 0.02, 0.5)
for vn, d in (("front", (0.25, -1, 0.3)), ("back", (-0.6, 1, 0.35)), ("side", (1, -0.1, 0.15))):
    shot("proposal_" + vn, d, ctr, 1.25, ["FULL", "L_", "PL"])
