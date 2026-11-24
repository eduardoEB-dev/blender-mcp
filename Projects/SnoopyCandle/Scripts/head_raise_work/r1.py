import bpy, math, os
from mathutils import Vector
D=bpy.data.objects; sc=bpy.context.scene
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-19_head-raise"; os.makedirs(OUT,exist_ok=True)
state={o.name:(o.hide_render,tuple(o.color)) for o in D}
cols={'_TMP_HeadC':(0.85,0.75,0.6,1),'_TMP_HatNew':(0.45,0.55,0.8,1),'V5_Brim':(0.8,0.35,0.3,1)}
eng=sc.render.engine; cam0=sc.camera
try:
    sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True
    sc.render.resolution_x=sc.render.resolution_y=900
    cam=D.get('PreviewCam') or bpy.data.objects.new('PreviewCam',bpy.data.cameras.new('PreviewCam'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    cam.data.type='ORTHO'; cam.data.clip_end=5000; sc.camera=cam
    T=Vector((454.3,2.69,268)); F=39.5
    sets={'asm':['_TMP_HeadC','_TMP_HatNew','V5_Brim'],'headbrim':['_TMP_HeadC','V5_Brim'],'head':['_TMP_HeadC'],'hat':['_TMP_HatNew']}
    shots=[('asm','front',F,8,170),('asm','frontlow',F,-12,170),('asm','left',F-60,5,170),('asm','right',F+60,5,170),
           ('headbrim','front',F,20,170),('head','top34',F,45,170),('head','frontlow',F,-5,170),('hat','under',F,-60,170)]
    for o in D:
        if o.type=='MESH': o.hide_render=True
    for n,c in cols.items(): D[n].color=c
    for s,v,az,el,orth in shots:
        for o in D:
            if o.type=='MESH': o.hide_render = o.name not in sets[s]
        cam.data.ortho_scale=orth; a,e=math.radians(az),math.radians(el)
        cam.location=T+600*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
        cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(OUT,f"{s}_{v}.png"); bpy.ops.render.render(write_still=True)
finally:
    for o in D:
        if o.name in state: o.hide_render,col=state[o.name]; o.color=col
    sc.render.engine=eng; sc.camera=cam0
print("ok")
