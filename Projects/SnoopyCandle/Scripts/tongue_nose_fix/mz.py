import bpy,sys
from mathutils import Vector
O,obs=sys.argv[-2],sys.argv[-1]
exec(open("tl.py").read().split("for i,(d,c,z)")[0]);S.render.resolution_x=S.render.resolution_y=800
for i,(d,c,z) in enumerate([((0,-1,-.1),(463,-60,184),30),((-.5,-1,-.2),(467,-60,185),24),((.5,-1,-.2),(458,-60,185),24),((0,-1,-.7),(463,-60,184),30)]):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
