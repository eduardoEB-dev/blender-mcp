import bpy,sys
from mathutils import Vector
O,obs=sys.argv[-2],sys.argv[-1]
sys.argv[-2:]=[O,obs]
exec(open("tl.py").read().split("for i,(d,c,z)")[0]);S.render.resolution_x=S.render.resolution_y=700
for i,(d,c,z) in enumerate([((-1,-.25,.1),(400,-20,105),75),((-.6,-1,.1),(400,-20,105),75),((1,-.25,.1),(522,-20,105),75),((.6,-1,.1),(522,-20,105),75),((-1,0,0),(461,0,130),130),((1,0,0),(461,0,130),130),((-.5,-.6,-1),(400,-20,100),75),((0,-1,0),(461,0,130),170)]):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
