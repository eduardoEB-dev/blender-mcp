import bpy,sys
from mathutils import Vector
O,obs=sys.argv[-2],sys.argv[-1]
sys.argv[-2:]=[O,obs]
exec(open("tl.py").read().split("for i,(d,c,z)")[0]);S.render.resolution_x=S.render.resolution_y=700
for i,(d,c,z) in enumerate([((0,-1,.1),(462,-70,205),75),((0,-1,.1),(462,-70,222),42),((.8,-1,.35),(462,-70,222),42),((0,-1,-.1),(462,-60,182),42),((.7,-1,.1),(462,-60,182),42),((0,-1,.7),(462,-60,184),42),((1,0,0),(462,-65,200),75),((0,-1,-.7),(462,-70,215),50)]):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
