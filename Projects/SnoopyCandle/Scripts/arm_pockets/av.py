import bpy,sys
from mathutils import Vector
O=sys.argv[-1];sys.argv[-2:]=[O,"V5_Body,V5_PlushFeet,V5_Head,V5_PlushArmL,V5_PlushArmR,V5_PlushTail"]
exec(open("tl.py").read().split("for i,(d,c,z)")[0]);S.render.resolution_x=S.render.resolution_y=700
for i,(d,c,z,only) in enumerate([((0,-1,0),(461,0,115),215,0),((1,-.4,0),(520,-20,128),120,0),((-1,-.4,0),(402,-20,128),120,0),((0,1,0),(461,0,115),215,0),((-1,0,0),(540,-24,128),110,"V5_PlushArmR"),((1,0,0),(382,-26,128),110,"V5_PlushArmL"),((0,-1,0),(540,-24,128),110,"V5_PlushArmR"),((0,0,1),(461,0,128),230,"V5_Body,V5_PlushArmL,V5_PlushArmR")]):
    for n in show:D.objects[n].hide_render=bool(only) and n not in only.split(",")
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
