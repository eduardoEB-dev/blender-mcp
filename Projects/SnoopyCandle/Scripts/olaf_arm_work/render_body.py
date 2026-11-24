import bpy, math, os
from mathutils import Vector
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"; PRE=globals().get('PRE','body_s25')
sc=bpy.context.scene; A=bpy.data.objects['PlushDog']; B=bpy.data.objects['PlushDog_Smooth']
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
for x in allm: x.hide_render=x not in (A,B)
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; s.resolution_x=1600; s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
for v,(az,el,T,os_) in {'front':(0,5,(352,0,160),520),'side':(90,5,(352,0,160),520),'back':(180,5,(352,0,160),520),'front34_low':(-30,-25,(352,0,120),520),'top34':(-30,40,(352,0,200),520)}.items():
    T=Vector(T); a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=os_
    cam.location=T+1500*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,f'{PRE}_{v}.png'); bpy.ops.render.render(write_still=True)
for x in allm: x.hide_render=False
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev; print('ok')
