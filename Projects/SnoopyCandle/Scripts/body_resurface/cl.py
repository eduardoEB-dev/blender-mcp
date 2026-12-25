import bpy,sys
exec(open("r.py").read().split("cd=D.cameras.new")[0].replace('sys.argv[-2],float(sys.argv[-1])','"body",0.') )
O=sys.argv[-1]
cd=D.cameras.new("q"); cd.type="ORTHO"; cd.clip_end=5000; cam=D.objects.new("q",cd); S.collection.objects.link(cam); S.camera=cam; S.render.resolution_x=900; S.render.resolution_y=600
for i,(p,d,sc,pr) in enumerate([((462,-50,165),(0,-1,.05),70,0),((462,-50,165),(0,-1,.05),70,1),((462,-60,50),(.5,-1,.1),90,0),((462,60,62),(.3,1,.2),60,0)]):
    for n in allp: D.objects[n].hide_render=not(n=="V5_Body" or pr); q=D.objects[n]; q.hide_viewport=False; q.hide_set(False)
    d=Vector(d).normalized(); cd.ortho_scale=sc; cam.location=Vector(p)+d*600; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); S.render.filepath=f"{O}_{i}.png"; bpy.ops.render.render(write_still=True)
