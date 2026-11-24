import bpy, numpy as np, sys, math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; files=a[0].split(','); out=a[1]; spots=eval(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'
sc.display.shading.color_type='SINGLE'; sc.render.resolution_x=sc.render.resolution_y=700
for i,f in enumerate(files):
    d=np.load(f); v,t=d['v'],d['t']
    me=bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel().astype(np.float32))
    me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
    me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32)); me.update()
    o=bpy.data.objects.new('o%d'%i,me); sc.collection.objects.link(o); o.location.x=i*1000
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'
for k,(c,dv,sz) in enumerate(spots):
    for i in range(len(files)):
        dv_=Vector(dv).normalized(); cam.location=Vector(c)+Vector((i*1000,0,0))+dv_*60; cam.data.ortho_scale=sz; cam.data.clip_end=500
        cam.rotation_euler=(-dv_).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{out}_{k}_{i}.png'; bpy.ops.render.render(write_still=True)
