import bpy,sys
exec(open("tl.py").read().split("for i,d in")[0]); S.render.resolution_x=S.render.resolution_y=900
for i,(d,c,z) in enumerate([((0,1,.1),(461,75,57),45),((1,.3,.2),(461,70,66),28),((-1,.3,.2),(461,70,66),28),((.2,.6,1),(461,72,72),32),((.3,.5,-1),(461,66,46),26),((1,.1,-.2),(461,70,50),26)]):
    d=Vector(d).normalized(); cd.ortho_scale=z; cam.location=Vector(c)+d*600; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); S.render.filepath=f"{O}/{tag}_{i}.png"; bpy.ops.render.render(write_still=True)
