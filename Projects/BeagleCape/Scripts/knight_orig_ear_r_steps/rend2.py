import bpy, numpy as np, json, sys
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; S,HN=a[0],a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(HN); V,F=d['v'],d['t']
def mk(name,V,F,col):
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist()); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.color=col; return o
mk('h',V,F,(0.85,0.85,0.85,1))
ico=np.array([[0,0,1],[0,0,-1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0.]]); it=[[0,2,4],[0,4,3],[0,3,5],[0,5,2],[1,4,2],[1,3,4],[1,5,3],[1,2,5]]
def dots(P,col,name,r=0.45):
    VV=[];FF=[]
    for k,p in enumerate(P): VV+=list(ico*r+p); FF+=[[x+6*k for x in t] for t in it]
    mk(name,np.array(VV),np.array(FF),col)
dots(np.array(json.load(open(S+'/picks.json')))+[85,0,0],(1,0,0,1),'f')
dots(np.array(json.load(open(S+'/back.json')))+[85,0,0],(0,0.3,1,1),'b')
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='OBJECT'
sc.render.resolution_x=800; sc.render.resolution_y=800
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=50; cam.clip_end=1000; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
c=Vector((214,24,120))
for nm,dirn in [('side',(1,0,0)),('back',(0.3,1,0.1)),('diag',(1,0.8,0.3)),('front',(0.6,-1,0.2)),('top',(0.3,0.3,1))]:
    dv=Vector(dirn).normalized(); co.location=c+dv*200
    co.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=S+'/h_'+nm+'.png'; bpy.ops.render.render(write_still=True)
