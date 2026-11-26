import bpy
try:
    import bpy,bmesh
    from mathutils import Vector
    sc=bpy.context.scene;T=Vector((423.5,20.5,96.6))
    w2=bpy.data.objects['TMP_W2'];wv=bpy.data.objects['TMP_HoodShell_Wave']
    bm=bmesh.new();bm.from_mesh(w2.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if not f.select],context='FACES_ONLY')
    bm.normal_update()
    for v in bm.verts:v.co+=v.normal*0.01
    me=bpy.data.meshes.new('TMP_H4mark');bm.to_mesh(me);bm.free();mk=bpy.data.objects.new('TMP_H4mark',me);sc.collection.objects.link(mk)
    mk.color=(1,0.15,0.1,1)
    hr={o.name:o.hide_render for o in sc.objects if o!=mk}
    for o in sc.objects:o.hide_render=True
    old=(sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath)
    cd=bpy.data.cameras.new('TMPCAM');cam=bpy.data.objects.new('TMPCAM',cd);sc.collection.objects.link(cam)
    sc.camera=cam;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1000;sc.render.resolution_y=800
    sh=sc.display.shading;os_=(sh.light,sh.color_type);sh.light='STUDIO';sh.color_type='OBJECT'
    oc=(w2.color[:],wv.color[:]);w2.color=wv.color=(0.75,0.75,0.75,1)
    views={'a':(Vector((0,0,1)),45),'b':(Vector((0.3,-0.6,0.75)),45),'c':(Vector((0.8,0.2,0.55)),45),'d':(Vector((-0.2,-0.4,-0.9)),45)}
    for tag,objs in (('before',[wv]),('after',[w2,mk])):
        for o in objs:o.hide_render=False
        for k,(dv,dist) in views.items():
            cam.location=T+dv.normalized()*dist;cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=50
            sc.render.filepath=rf'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/h4_{tag}_{k}.png'
            bpy.ops.render.render(write_still=True)
        for o in objs:o.hide_render=True
    bpy.data.objects.remove(cam);bpy.data.cameras.remove(cd);bpy.data.objects.remove(mk);bpy.data.meshes.remove(me)
    w2.color,wv.color=oc
    sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath=old
    sh.light,sh.color_type=os_
    for n,h in hr.items():bpy.data.objects[n].hide_render=h
    print('ok')
except Exception as e:
    print('ERR',e)
