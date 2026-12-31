# Key Light (reg) snap fit-test clips. Headless:
# blender -b --factory-startup -P fit_clips_v1.py -- <out_dir> <blend_out> <render_png>
# Print coords: bed z=0 = front face of lip. Light face sits on lip at z=LIP.
# Light side surface at y=0, light body y<0. Clip pushes on from the front:
# light edge enters from +z, ramps past nub, nub drops into a fin gap.
import bpy, bmesh, sys, os, math
from mathutils import Vector

out_dir, blend_out, render_png = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(out_dir, exist_ok=True)

LIP = 1.6      # lip thickness (front)
LIP_IN = 5.0   # lip reach over face
CLR = 0.3      # gap skirt/finger -> light side
SK_T = 2.0     # skirt wall
SK_D = 5.0     # skirt depth behind face (stiff part)
W = 16.0       # clip width (x)
F_W = 6.0      # finger width
SLOT = 1.0     # slot each side of finger
F_T = 1.2      # finger thickness (flex)
NUB_W = 1.8    # nub width (x) - must fit a fin gap
VARIANTS = [(d, p) for p in (1.5, 2.5) for d in (10, 14, 18)]  # nub depth from face, nub protrusion

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001

def hull(bm, pts):
    vs = [bm.verts.new(p) for p in pts]
    bmesh.ops.convex_hull(bm, input=vs)

def box(bm, x0, x1, y0, y1, z0, z1):
    hull(bm, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])

def clip(d, p, ox, oy, n=1):
    bm = bmesh.new()
    zf = LIP + d                       # nub retention face (toward front)
    tip = zf + p + 2.5                 # finger tip
    fx0, fx1 = (W - F_W) / 2, (W + F_W) / 2
    # lip (front), spans inward over face + out to skirt outer
    box(bm, 0, W, -LIP_IN, CLR + SK_T, 0, LIP)
    # skirt either side of finger slots (full depth to tip for stiffness/guide)
    box(bm, 0, fx0 - SLOT, CLR, CLR + SK_T, LIP - 0.01, tip)
    box(bm, fx1 + SLOT, W, CLR, CLR + SK_T, LIP - 0.01, tip)
    # skirt bridge behind face (solid short band across finger width, outer side only)
    # finger: rooted at lip, flexes outward (+y)
    box(bm, fx0, fx1, CLR, CLR + F_T, LIP - 0.01, tip)
    # nub: flat retention face at zf, 45deg ramp toward tip
    cx = W / 2
    hull(bm, [(x, y, z) for x in (cx - NUB_W/2, cx + NUB_W/2) for (y, z) in
              ((CLR + 0.01, zf), (CLR - p, zf), (CLR - p, zf + 0.6), (CLR + 0.01, zf + 0.6 + p))])
    # ID bumps on outer skirt face: n bumps = variant number
    for k in range(n):
        x = 1.0 + k * 1.2
        box(bm, x, x + 0.7, CLR + SK_T - 0.01, CLR + SK_T + 0.6, LIP + 1.5, LIP + 4.5)
    me = bpy.data.meshes.new(f'clip{n}_d{d}_p{p}')
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o)
    o.location = (ox, oy, 0)
    # label: depth code as raised text on outer skirt face
    bpy.ops.object.text_add(location=(ox + 1.2, oy + CLR + SK_T, LIP + 1.0))
    t = bpy.context.object; t.data.body = f'{d}/{p:g}'; t.data.size = 3.2
    t.data.extrude = 0.25; t.rotation_euler = (math.pi/2, 0, 0)
    t.location.y += 0.24; t.location.z = LIP + 0.6
    t.rotation_euler = (math.pi/2, -math.pi/2, 0)
    t.location.x = ox + 0.0
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.object.convert(target='MESH') if False else None
    return o, t

objs = []
for i, (d, p) in enumerate(VARIANTS):
    ox = (i % 3) * (W + 8)
    oy = (i // 3) * (LIP_IN + CLR + SK_T + 10)
    objs.append(clip(d, p, ox, oy, i + 1))

# drop text labels (too fiddly vertical); name order on plate instead
for o, t in objs:
    bpy.data.objects.remove(t, do_unlink=True)

# export each + combined
for o, _ in objs:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.wm.stl_export(filepath=os.path.join(out_dir, o.name.replace('.', '_') + '.stl'),
                          export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.wm.stl_export(filepath=os.path.join(out_dir, 'FitClips_all6.stl'),
                      export_selected_objects=True, global_scale=1.0)

# preview render
m = bpy.data.materials.new('petg'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.9, 0.35, 0.05, 1)
for o, _ in objs: o.data.materials.append(m)
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1400, 900
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.36, 0.4, 1)
L = bpy.data.lights.new('L', 'SUN'); L.energy = 4; lo = bpy.data.objects.new('L', L)
lo.rotation_euler = (0.7, 0.2, 0.8); sc.collection.objects.link(lo)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((W * 1.5 + 8, 10, 8))
cam.location = ctr + Vector((70, -110, 90))
cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 50
sc.render.filepath = render_png
bpy.ops.render.render(write_still=True)
os.makedirs(os.path.dirname(blend_out), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
print('DONE', [o.name for o, _ in objs])
