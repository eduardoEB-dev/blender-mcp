import bpy, numpy as np, os
from mathutils import Vector
OUT = r"D:\Blender\blender-mcp\Projects\Teddy Candle\Renders\2026-11-21_m4c-fillparts-diag"
os.makedirs(OUT, exist_ok=True)

def bbox(objs):
    P = []
    for o in objs:
        P += [o.matrix_basis @ Vector(c) for c in o.bound_box]
    P = np.array(P); return P.min(0), P.max(0)

def show(sc, colls):
    for c in sc.collection.children:
        c.hide_render = c.name not in colls

def shot(fname, sc, colls, targets, direction, margin=1.15, hide=(), ortho=True, res=(1400,1050)):
    show(sc, colls)
    hidden = []
    for n in hide:
        o = bpy.data.objects.get(n)
        if o and not o.hide_render: o.hide_render = True; hidden.append(o)
    objs = [bpy.data.objects[t] for t in targets]
    lo, hi = bbox(objs); c = (lo+hi)/2; size = np.linalg.norm(hi-lo)
    cam = bpy.data.objects.get('M4c_Cam')
    if not cam:
        cam = bpy.data.objects.new('M4c_Cam', bpy.data.cameras.new('M4c_Cam'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera = cam
    d = Vector(direction).normalized()
    cam.location = Vector(c) + d*size*3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_end = size*10; cam.data.clip_start = size*0.01
    if ortho:
        cam.data.type = 'ORTHO'
        # ortho scale from projected extent
        right = (-d).cross(Vector((0,0,1)) if abs(d.z) < 0.99 else Vector((0,1,0))).normalized()
        up = right.cross(-d).normalized()
        P = []
        for o in objs: P += [o.matrix_basis @ Vector(k) for k in o.bound_box]
        xs = [ (p-Vector(c)).dot(right) for p in P]; ys = [(p-Vector(c)).dot(up) for p in P]
        w = max(xs)-min(xs); h = max(ys)-min(ys)
        cam.data.ortho_scale = max(w, h*res[0]/res[1])*margin
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(OUT, fname)
    sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True, scene=sc.name)
    for o in hidden: o.hide_render = False
    return sc.render.filepath
