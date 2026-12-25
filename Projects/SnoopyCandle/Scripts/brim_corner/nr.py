# blender -b --factory-startup --python nr.py -- outprefix  part=npz ...   | views in nv.txt
import bpy,sys,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
COL=dict(head=(.75,.75,.8,1),hat=(.45,.65,.45,1),brim=(.9,.6,.25,1),cuff=(.8,.72,.55,1),earL=(.45,.55,.85,1),earR=(.45,.55,.85,1),orig=(.75,.75,.78,1))
P=np.array([424.,-37,267])
for s in a[1:]:
    k,f=s.split("="); d=np.load(f); c,t=d["c"],d["t"]; t=t[(np.linalg.norm(c[t].mean(1)-P,axis=1)<45)]; u,i=np.unique(t,return_inverse=True); m=bpy.data.meshes.new(k); m.from_pydata(c[u].tolist(),[],i.reshape(-1,3).tolist()); o=bpy.data.objects.new(k,m); o.color=COL[k]; S.collection.objects.link(o)
S.render.engine='BLENDER_WORKBENCH'; S.world=bpy.data.worlds.new("w"); sh=S.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_backface_culling=False
S.render.resolution_x=900; S.render.resolution_y=700
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000
V=eval(open("nv.txt").read())
for n,(c,d,s) in V.items():
    d=Vector(d).normalized(); cam.data.ortho_scale=s; cam.data.clip_start=.1; cam.location=Vector(c)+d*60; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); S.render.filepath=f"{out}_{n}.png"; bpy.ops.render.render(write_still=True)
print("[ done")
