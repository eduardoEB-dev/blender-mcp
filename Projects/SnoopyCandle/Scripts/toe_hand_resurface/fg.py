import bpy,sys
from mathutils import Vector
O,mode=sys.argv[-2],sys.argv[-1]
sys.argv[-2:]=[O,"ChubbyBeagle_FULL_ORIGINAL_Scaled" if mode=="org" else "V5_Body,V5_PlushFeet,V5_PlushArmL,V5_PlushArmR"]
exec(open("tl.py").read().split("for i,(d,c,z)")[0]);S.render.resolution_x=S.render.resolution_y=700
for i,(d,c,z) in enumerate([((0,-1,.1),(461,-60,22),170),((.8,-1,.2),(505,-50,22),90),((1,-.6,0),(550,-55,100),55),((.2,-1,-.1),(550,-60,100),55),((-1,-.6,0),(372,-55,100),55),((-.2,-1,-.1),(372,-60,100),55)]):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
