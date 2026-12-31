# Key Light (reg) fit-test clips v2: lip on front face + flex finger over the rim,
# nub hooks the BACK edge (Air-style). Variants sweep rim depth D.
# blender -b --factory-startup -P fit_clips_v2.py -- <out_dir> <blend_out> <render_png>
# Print coords: bed z=0 = front of lip; light face at z=LIP; light side at y=0, body y<0.
import bpy, bmesh, sys, os, math
from mathutils import Vector

out_dir, blend_out, render_png = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(out_dir, exist_ok=True)

LIP = 1.6       # lip thickness
LIP_IN = 6.0    # lip reach over face
CLR = 0.3       # finger -> rim side clearance
F_T = 1.8       # finger thickness
W = 14.0        # clip width
P = 2.2         # nub bite over back face
FIT = 0.2       # extra length so it snaps without crushing
DEPTHS = [16, 17, 18, 19, 20, 21, 22, 23]   # rim depth sweep (photo ~20; fin notch 9.5 front-back -> ~17.5)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001

def hull(bm, pts):
    bmesh.ops.convex_hull(bm, input=[bm.verts.new(p) for p in pts])

def box(bm, x0, x1, y0, y1, z0, z1):
    hull(bm, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])

def clip(D, n):
    bm = bmesh.new()
    zr = LIP + D + FIT                 # retention face (sits on light's back face)
    tip = zr + P + 1.0
    box(bm, 0, W, -LIP_IN, CLR + F_T, 0, LIP)                       # lip
    box(bm, 0, W, CLR, CLR + F_T, LIP - 0.01, tip)                  # finger
    # nub: flat retention face at zr, 45deg lead-in ramp toward tip
    hull(bm, [(x, y, z) for x in (0, W) for (y, z) in
              ((CLR + 0.01, zr), (CLR - P, zr), (CLR - P, zr + 0.8), (CLR + 0.01, zr + 0.8 + P))])
    # pull tab flaring outward at tip (thumb pries finger off)
    hull(bm, [(x, y, z) for x in (0, W) for (y, z) in
              ((CLR, tip - 0.01), (CLR + F_T, tip - 0.01), (CLR + F_T + 4, tip + 4), (CLR + 4 + 0.2, tip + 4 + 1.2))])
    me = bpy.data.meshes.new(f'clip{n}_rim{D}mm')
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o)
    # ID: raised number (rim depth mm) on outer finger face, reads upright from outside
    cu = bpy.data.curves.new(f'lbl{D}', 'FONT'); cu.body = str(D)
    cu.size = 7.0; cu.extrude = 0.35; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    t = bpy.data.objects.new(f'lbl{D}', cu); sc.collection.objects.link(t)
    t.rotation_euler = (math.pi / 2, 0, math.pi)
    t.location = (W / 2, CLR + F_T + 0.3, LIP + 2 + (zr - LIP - 2) / 2 - 1)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tm = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
    tm.transform(t.matrix_world)
    bpy.data.objects.remove(t, do_unlink=True)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.from_mesh(tm); bm.to_mesh(o.data); bm.free()
    bpy.data.meshes.remove(tm)
    return o

objs = []
for i, D in enumerate(DEPTHS):
    o = clip(D, i + 1)
    o.location = ((i % 4) * (W + 8), (i // 4) * (LIP_IN + 12), 0)
    objs.append(o)

for o in objs:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.wm.stl_export(filepath=os.path.join(out_dir, o.name + '.stl'), export_selected_objects=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.wm.stl_export(filepath=os.path.join(out_dir, 'FitClips_v2_all8.stl'), export_selected_objects=True)

m = bpy.data.materials.new('petg'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.9, 0.35, 0.05, 1)
for o in objs: o.data.materials.append(m)
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in eng else 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1400, 900
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.36, 0.4, 1)
L = bpy.data.lights.new('L', 'SUN'); L.energy = 4; lo = bpy.data.objects.new('L', L)
lo.rotation_euler = (0.7, 0.2, 0.8); sc.collection.objects.link(lo)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((W * 1.5 + 8, 6, 12))
cam.location = ctr + Vector((40, 140, 70))
cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = render_png
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
print('DONE', [o.name for o in objs])
