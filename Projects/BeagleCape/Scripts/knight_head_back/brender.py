# blender -b --python brender.py -- name1.npz [name2.npz ...] out_prefix
import bpy, numpy as np, sys, math
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]; files=argv[:-1]; out=argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='SINGLE'
sc.display.shading.single_color=(0.85,0.85,0.85); sc.display.shading.show_cavity=False
sc.render.resolution_x=900; sc.render.resolution_y=900
cols=[(0.85,0.85,0.85,1),(0.95,0.45,0.35,1),(0.4,0.6,0.9,1)]
objs=[]
for i,f in enumerate(files):
    d=np.load(f); v,t=d['v'],d['t']
    me=bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel().astype(np.float32))
    me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
    me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32))
    me.update(); o=bpy.data.objects.new('o%d'%i,me); sc.collection.objects.link(o); objs.append(o)
    if 'mask' in d:
        mat=bpy.data.materials.new('a'); mat.diffuse_color=cols[1]; mat2=bpy.data.materials.new('b'); mat2.diffuse_color=cols[0]
        me.materials.append(mat2); me.materials.append(mat); me.polygons.foreach_set('material_index',d['mask'].astype(np.int32))
        sc.display.shading.color_type='MATERIAL'
allv=np.concatenate([np.load(f)['v'] for f in files]); c=(allv.min(0)+allv.max(0))/2; r=np.linalg.norm(allv.max(0)-allv.min(0))/2
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=r*2.05; cam.data.clip_end=r*20
views=eval(open(out+'_views.txt').read()) if False else None
dirs={'pX':(1,0,0),'nX':(-1,0,0),'pY':(0,1,0),'nY':(0,-1,0),'top':(0,0,1),'bot':(0,0,-1),'bk1':(0.7,0.7,0.3),'bk2':(-0.7,0.7,0.3),'bk3':(0,0.6,0.8)}
extra=[a for a in sys.argv if a.startswith('dir=')]
for k,dv in dirs.items():
    dv=Vector(dv); cam.location=Vector(c)+dv*r*5
    cam.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler() if abs(dv.z)<0.9 else ((0,0,0) if dv.z>0 else (math.pi,0,0))
    sc.render.filepath=f'{out}_{k}.png'; bpy.ops.render.render(write_still=True)
