import bpy,sys
from mathutils import Vector
O,mode=sys.argv[-2],sys.argv[-1]
sys.argv[-2:]=[O,"ChubbyBeagle_FULL_ORIGINAL_Scaled" if mode=="org" else "V5_Body,V5_PlushFeet,V5_PlushArmL,V5_PlushArmR,V5_PlushTail"]
exec(open("tl.py").read().split("for i,(d,c,z)")[0]);S.render.resolution_x=S.render.resolution_y=700
for i,(d,c,z) in enumerate([((0,-1,.15),(461,-60,28),165),((.9,-1,.3),(505,-50,25),80),((-.9,-1,.3),(415,-50,25),80),((1,0,0),(461,0,35),170),((0,1,.05),(461,0,35),170),((0,0,-1),(461,-10,0),185)]):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
