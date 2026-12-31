# blender -b --python look.py -- <npz dir> <out prefix> : photo-like views from below, simple workbench colors
import bpy,sys,os,numpy as np
from mathutils import Vector
D,OUT=sys.argv[sys.argv.index("--")+1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
C=dict(Head=(.9,.9,.88),EarL=(.05,.05,.05),EarR=(.05,.05,.05),Hat=(.3,.16,.07),Brim=(.3,.16,.07),Cuff=(.85,.62,.42),Body=(.8,.85,.9),ArmL=(.9,.9,.8),ArmR=(.9,.9,.8))
for k,c in C.items():
    f=f"{D}/{k}.npz"; f=f if os.path.exists(f) else f"raw/{k}.npz"; z=np.load(f); m=bpy.data.meshes.new(k); m.from_pydata(z["v"].tolist(),[],z["t"].tolist()); o=bpy.data.objects.new(k,m); S.collection.objects.link(o); o.color=(*c,1)
r=S.render; r.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True; sh.show_shadows=True; r.resolution_x=1300; r.resolution_y=800; S.view_settings.view_transform='Standard'
S.world=bpy.data.worlds.new("w"); sh.background_type='VIEWPORT'; sh.background_color=(.45,.55,.65)
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.lens=60; cam.data.clip_end=2000
for n,az,el,dist,tgt in(("L",200,-18,190,(400,-10,262)),("Lf",232,-22,170,(410,-30,262)),("B",130,-14,220,(430,40,262)),("R",50,-18,190,(505,35,264)),("Rs",20,-22,170,(515,25,264))):
    a,e=np.radians(az),np.radians(el); p=Vector(tgt)+Vector((np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)))*dist; cam.location=p; cam.rotation_euler=(Vector(tgt)-p).to_track_quat('-Z','Y').to_euler(); r.filepath=os.path.abspath(f"{OUT}_{n}.png"); bpy.ops.render.render(write_still=True)
cam.data.lens=110
for n,az,el,dist,tgt in(("zL",190,-16,170,(398,0,261)),("zF",226,-14,170,(408,-36,263)),("zR",48,-12,170,(505,38,264))):
    a,e=np.radians(az),np.radians(el); p=Vector(tgt)+Vector((np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)))*dist; cam.location=p; cam.rotation_euler=(Vector(tgt)-p).to_track_quat('-Z','Y').to_euler(); r.filepath=os.path.abspath(f"{OUT}_{n}.png"); bpy.ops.render.render(write_still=True)
