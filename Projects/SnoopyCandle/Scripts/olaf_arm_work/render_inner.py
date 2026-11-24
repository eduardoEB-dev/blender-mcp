import bpy, math, os, numpy as np
from mathutils import Vector
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
sc=bpy.context.scene
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
allm=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
for name,obj,az in [('inner_L_smooth','PlushFootL_Smooth',90),('inner_R_smooth','PlushFootR_Smooth',-90),('inner_L_orig_pre','PlushFootL',90),('inner_R_orig_pre','PlushFootR',-90)]:
    o=bpy.data.objects[obj]
    for x in allm: x.hide_render=(x!=o)
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]; T=sum(bb,Vector())/8
    for el,suf in ((10,''),(-35,'_low')):
        a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=130
        cam.location=T+800*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
        cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
        s.filepath=os.path.join(OUT,name+suf+'.png'); bpy.ops.render.render(write_still=True)
for x in allm: x.hide_render=False
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev
print('ok')
