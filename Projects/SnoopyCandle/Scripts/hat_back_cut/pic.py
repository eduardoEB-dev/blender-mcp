import bpy,sys,numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
col=dict(Hat=(.25,.13,.06),Cuff=(.85,.7,.45),Brim=(.35,.2,.1),Head=(.9,.9,.9),EarL=(.05,.05,.05),EarR=(.05,.05,.05)); O={}
for k in col:
    z=np.load("ok/"+k+".npz"); m=bpy.data.meshes.new(k); m.from_pydata(z["v"].tolist(),[],z["t"].tolist()); x=bpy.data.materials.new(k); x.diffuse_color=(*col[k],1); m.materials.append(x); O[k]=bpy.data.objects.new(k,m); S.collection.objects.link(O[k])
cd=bpy.data.cameras.new("c"); cd.type='ORTHO'; cam=bpy.data.objects.new("c",cd); S.collection.objects.link(cam); S.camera=cam; S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.color_type='MATERIAL'; sh.light='STUDIO'; sh.show_cavity=True; S.render.resolution_x=900; S.render.resolution_y=700; S.world=bpy.data.worlds.new("w"); S.world.color=(.6,.65,.7)
def shot(n,d,ks,tgt=(456,0,280),sc=180):
    for k in O: O[k].hide_render=k not in ks
    d=Vector(d).normalized(); cam.location=Vector(tgt)-d*500; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cd.ortho_scale=sc; S.render.filepath="//"+n; S.render.filepath=__import__("os").getcwd()+"/"+n; bpy.ops.render.render(write_still=True)
shot("p_hat_back.png",(.55,-.83,.35),["Hat"]); shot("p_cuff_under.png",(-.3,.6,.9),["Cuff"]); shot("p_asm_low.png",(.55,-.83,.45),list(col),(456,0,250),230)
