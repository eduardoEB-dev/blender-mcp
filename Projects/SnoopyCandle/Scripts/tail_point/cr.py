import bpy,sys,numpy as np
O=sys.argv[-1]
sys.argv[-2:]=[O,"V5_PlushTail,V5_Body,V5_PlushFeet"]
exec(open("tl.py").read().split("for i,(d,c,z)")[0])
S.render.resolution_x=S.render.resolution_y=800
for i,(d,c,z,h) in enumerate([((.3,.6,-1),(461,65,48),16,0),((0,1,-.1),(461,65,48),16,1),((.3,.6,-.6),(461,66,50),30,0)]):
    D.objects["V5_PlushTail"].hide_render=bool(h)
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
m=D.objects["V5_Body"].data;p=np.empty(len(m.vertices)*3);m.vertices.foreach_get("co",p);p=p.reshape(-1,3);k=(abs(p[:,0]-461)<8)&(p[:,1]>58)&(p[:,2]>45)&(p[:,2]<54);print("[ verts near",k.sum())
