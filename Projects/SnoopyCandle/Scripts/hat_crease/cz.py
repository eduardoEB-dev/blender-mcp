# crease views: -- outprefix part=npz...
import bpy,sys,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
COL=dict(hat=(.6,.72,.6,1),brim=(.9,.6,.25,1),cuff=(.8,.72,.55,1),orig=(.75,.75,.78,1),head=(.75,.75,.8,1))
for s in a[1:]:
    k,f=s.split("="); d=np.load(f); c,t=d["c"],d["t"]; t=t[(np.linalg.norm(c[t].mean(1)-[421,-43,272],axis=1)<20)]; u,i=np.unique(t,return_inverse=True); m=bpy.data.meshes.new(k); m.from_pydata(c[u].tolist(),[],i.reshape(-1,3).tolist()); o=bpy.data.objects.new(k,m); o.color=COL[k]; S.collection.objects.link(o)
S.render.engine='BLENDER_WORKBENCH'; S.world=bpy.data.worlds.new("w"); sh=S.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; S.render.resolution_x=600; S.render.resolution_y=900
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000
for n,dr in dict(f=(-.1,-1,-.1),r=(.5,-1,-.1),l=(-.4,-1,-.5)).items():
    dr=Vector(dr).normalized(); cam.data.ortho_scale=9; cam.location=Vector((421,-46,271.5))+dr*100; cam.rotation_euler=dr.to_track_quat('Z','Y').to_euler(); S.render.filepath=f"{out}_{n}.png"; bpy.ops.render.render(write_still=True)
