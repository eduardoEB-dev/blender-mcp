import bpy, numpy as np, sys
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
f=np.load(S+'/frame.npz'); n=Vector(f['n']); c=Vector(f['c'])
def mk(name,fn,col,off=(0,0,0),crop=None):
    d=np.load(S+'/'+fn); V,F=d['V'],d['F']
    if crop is not None:
        m=np.linalg.norm(V[F].mean(1)-crop,axis=1)<34; F=F[m]; u,inv=np.unique(F,return_inverse=True); V=V[u]; F=inv.reshape(-1,3)
    me=bpy.data.meshes.new(name); me.from_pydata((V+np.array(off)).tolist(),[],F.tolist()); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.color=col; return o
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='OBJECT'
sc.render.resolution_x=700; sc.render.resolution_y=700
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.clip_end=2000; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shoot(nm,dirn,scale,cen):
    dv=Vector(dirn).normalized(); co.location=cen+dv*300; cam.ortho_scale=scale
    co.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=S+'/'+nm+'.png'; bpy.ops.render.render(write_still=True)
E=mk('E','ear_fixed.npz',(0.25,0.25,0.28,1))
views=[('out',(0.95,0.22,0.23)),('back',(0.2,1,0.2)),('front',(0.4,-1,0.1)),('in',(-0.95,-0.22,-0.23)),('top',(0.2,0.3,1)),('bottom',(0.3,-0.2,-1))]
for nm,dv in views: shoot('F_ear_'+nm,dv,48,c)
E.hide_render=True
Bd=mk('B','body_final.npz',(0.85,0.85,0.85,1),crop=np.array(c))
for nm,dv in views[:4]+[('diag',(1,0.6,0.3))]: shoot('F_body_'+nm,dv,55,c)
E.hide_render=False; E.location=n*0
for nm,dv in [('asm_out',(0.95,0.22,0.23)),('asm_front',(0.4,-1,0.1))]: shoot('F_'+nm,dv,55,c)
