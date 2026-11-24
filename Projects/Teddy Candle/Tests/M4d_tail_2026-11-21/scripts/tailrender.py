import bpy, numpy as np, os, dlib
from mathutils import Vector
OUT = r"D:\Blender\blender-mcp\Projects\Teddy Candle\Renders\2026-11-21_m4d-tail-test"
os.makedirs(OUT, exist_ok=True)
NS = dlib.NS

def setup():
    sc = bpy.data.scenes['M4d_TailReview']
    p, n = NS['tail_plane_exact']; n = Vector(n); p = Vector(p)
    def coll(name):
        c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
        if c.name not in sc.collection.children: sc.collection.children.link(c)
        return c
    cb = coll('M4d_Before_Tripo'); ce = coll('M4d_Exploded')
    for c in (cb, ce):
        for o in list(c.objects): bpy.data.objects.remove(o)
    def inst(name, src, c, off=Vector()):
        s = bpy.data.objects[src]; o = bpy.data.objects.new(name, s.data)
        o.matrix_basis = s.matrix_world.copy(); o.location = o.location + off; c.objects.link(o); return o
    E = n * 120
    inst('B_Tail', 'Tail', cb); inst('B_Body', 'Body', cb)
    inst('BX_Tail', 'Tail', ce, E); inst('AX_Tail', 'TailTest_Tail', ce, E)
    # material override
    m = bpy.data.materials.get('M4d_Grey') or bpy.data.materials.new('M4d_Grey'); m.use_nodes = True
    bs = next(nd for nd in m.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (0.62, 0.62, 0.64, 1); bs.inputs['Roughness'].default_value = 0.55
    sc.view_layers[0].material_override = m
    # engine
    ids = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    eng = next((e for e in ids if 'EEVEE' in e), ids[0])
    try: sc.render.engine = eng
    except TypeError as e: print(e)
    if not sc.world: sc.world = bpy.data.worlds.new('M4d_World')
    sc.world.use_nodes = True
    bg = next(nd for nd in sc.world.node_tree.nodes if nd.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.05, 0.05, 0.055, 1); bg.inputs['Strength'].default_value = 0.6
    sun = bpy.data.objects.get('M4d_Sun')
    if not sun:
        sun = bpy.data.objects.new('M4d_Sun', bpy.data.lights.new('M4d_Sun', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 4.0; sun.data.angle = np.radians(1.0)
    cam = bpy.data.objects.get('M4d_Cam')
    if not cam:
        cam = bpy.data.objects.new('M4d_Cam', bpy.data.cameras.new('M4d_Cam')); sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = 1; cam.data.clip_end = 20000
    sc.render.resolution_x, sc.render.resolution_y = 1200, 900
    return sc, p, n

def shot(sc, fname, show, center, view_dir, light_dir, scale):
    for o in sc.objects:
        if o.type == 'MESH': o.hide_render = o.name not in show
    cam = bpy.data.objects['M4d_Cam']; sun = bpy.data.objects['M4d_Sun']
    d = Vector(view_dir).normalized(); cam.location = Vector(center) + d * 3000
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = scale
    L = Vector(light_dir).normalized(); sun.rotation_euler = (-L).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, fname); sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True, scene=sc.name)
    return sc.render.filepath
