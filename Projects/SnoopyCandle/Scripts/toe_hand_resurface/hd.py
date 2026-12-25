import bpy,sys
from mathutils import Vector
O=sys.argv[-1];sys.argv[-2:]=[O,"ChubbyBeagle_FULL_ORIGINAL_Scaled"]
exec(open("tl.py").read().split("for i,(d,c,z)")[0]);S.render.resolution_x=S.render.resolution_y=700
for i,(d,c,z) in enumerate([((.6,-1,-.1),(552,-60,103),45),((-.6,-1,-.1),(370,-60,103),45),((1,-.2,.1),(552,-35,125),110),((-1,-.2,.1),(370,-35,125),110),((0,-1,.15),(425,-70,20),75),((.9,-1,.3),(505,-50,22),75),((-.9,-1,.3),(415,-50,22),75),((0,0,-1),(461,-10,0),180)]):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
