import bpy,sys,numpy as np
from mathutils import Vector
W=sys.argv[-1]; tag=sys.argv[-2]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; CE=np.array([424.5,-36,268.5])
z=np.load(W+"/sel.npz"); se=z["c"][z["t"][z["s"]]].mean(1); se=set(map(tuple,se.round(3)))
def add(k,c,t,col):
    u,i=np.unique(t,return_inverse=True); m=bpy.data.meshes.new(k); m.from_pydata(c[u].tolist(),[],i.reshape(-1,3).tolist()); o=bpy.data.objects.new(k,m); o.color=col; S.collection.objects.link(o); return o
O={}
for k,col in dict(hat=(.6,.72,.6,1),brim=(.9,.6,.25,1),head=(.75,.75,.8,1)).items():
    d=np.load(f"{W}/{tag}/{k}.npz"); c,t=d["c"],d["t"]; g=c[t].mean(1); kp=np.linalg.norm(g-CE,axis=1)<22; t=t[kp]; g=g[kp]
    if k=="hat" and tag=="u8": m=np.array([tuple(x) in se for x in g.round(3)]); add("sel",c,t[m],(1,.5,.05,1)); t=t[~m]
    O[k]=add(k,c,t,col)
S.render.engine='BLENDER_WORKBENCH'; S.world=bpy.data.worlds.new("w"); sh=S.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True; S.render.resolution_x=800; S.render.resolution_y=640
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000
for n,ce,dr,s,hide in(("hatin",(424.5,-36,268.5),(.75,-1,-.12),20,"brim head"),("hathead",(424.5,-36,268.5),(.75,-1,.0),20,"brim"),("bottom",(424.5,-36,268.5),(.2,-.35,-1),20,"brim head"),("all",(424.5,-40,268.5),(-.1,-1,-.25),20,"")):
    for k in O: O[k].hide_render=k in hide
    dr=Vector(dr).normalized(); cam.data.ortho_scale=s; cam.location=Vector(ce)+dr*100; cam.rotation_euler=dr.to_track_quat('Z','Y').to_euler(); S.render.filepath=f"{W}/nr/S_{tag}_{n}.png"; bpy.ops.render.render(write_still=True)
