import bpy, math
print(bpy.app.version_string)
H=bpy.data.objects['V5_HatRest']; me=H.data
if hasattr(me,'use_auto_smooth'):
    me.use_auto_smooth=True; me.auto_smooth_angle=math.radians(30); print("auto smooth on")
else:
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me)
    n=0
    for e in bm.edges:
        if len(e.link_faces)==2 and e.calc_face_angle()>math.radians(30): e.smooth=False; n+=1
    bm.to_mesh(me); bm.free(); me.update(); print("sharp edges",n)
