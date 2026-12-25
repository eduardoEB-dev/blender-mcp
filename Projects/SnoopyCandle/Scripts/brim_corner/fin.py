import bpy,sys,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; out,n=a; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
for k in (["orig"] if n=="orig" else ["head","hat","brim","cuff","earL"]):
    d=np.load(("n/" if n=="orig" else n+"/")+k+".npz"); c,t=d["c"],d["t"]; q=c[t].mean(1); t=t[(np.linalg.norm(q-[425,-35,272],axis=1)<75)]; u,i=np.unique(t,return_inverse=True); m=bpy.data.meshes.new(k); m.from_pydata(c[u].tolist(),[],i.reshape(-1,3).tolist()); o=bpy.data.objects.new(k,m); S.collection.objects.link(o)
S.render.engine='BLENDER_WORKBENCH'; S.world=bpy.data.worlds.new("w"); sh=S.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(.8,.8,.8); S.render.resolution_x=1000; S.render.resolution_y=800
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000
for v,(c,d,s) in {"1":((421,-40,268),(-.35,-1,-.12),30),"2":((421,-40,267),(-.2,-.7,-.7),30),"3":((425,-40,285),(-.45,-1,.25),75),"4":((410,-35,264),(-1,-.6,-.35),45)}.items():
    d=Vector(d).normalized(); cam.data.ortho_scale=s; cam.location=Vector(c)+d*110; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); S.render.filepath=f"{out}_{v}.png"; bpy.ops.render.render(write_still=True)
