# render npz mesh: rn.py file ptkey trikey colkey|- out view-set
import bpy,sys,numpy as np
from mathutils import Vector
f,pk,tk,ck,O,vs=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
z=np.load(f);me=bpy.data.meshes.new("m");me.from_pydata(z[pk].tolist(),[],z[tk].tolist());o=bpy.data.objects.new("m",me);S=bpy.context.scene;S.collection.objects.link(o)
S.render.engine="BLENDER_WORKBENCH";s=S.display.shading;s.light="STUDIO";s.color_type="SINGLE";s.single_color=(.8,.8,.8);s.show_cavity=True;s.cavity_type="WORLD"
if ck!="-":
    a=me.color_attributes.new("c","FLOAT_COLOR","POINT");v=np.clip(z[ck].astype(float),0,1);a.data.foreach_set("color",np.stack([v,.6-.3*v,1-v,v*0+1],1).ravel());s.color_type="VERTEX"
S.world=bpy.data.worlds.new("w");S.view_settings.view_transform="Standard"
cd=bpy.data.cameras.new("q");cd.type="ORTHO";cd.clip_end=5000;cam=bpy.data.objects.new("q",cd);S.collection.objects.link(cam);S.camera=cam;S.render.resolution_x=S.render.resolution_y=700
V={"feet":[((0,-1,.15),(425,-70,22),75),((.9,-1,.3),(505,-50,22),75),((-.9,-1,.3),(415,-50,22),75),((0,0,-1),(461,-10,0),180),((1,.2,.1),(530,0,25),150),((0,1,.05),(461,50,25),170)],"hand":[((.6,-1,-.1),(552,-60,103),45),((1,-.2,.1),(552,-35,125),110),((.1,-1,-.6),(552,-60,100),45),((.2,1,-.1),(552,-35,115),90)]}[vs]
for i,(d,c,w) in enumerate(V):
    d=Vector(d).normalized();cd.ortho_scale=w;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
