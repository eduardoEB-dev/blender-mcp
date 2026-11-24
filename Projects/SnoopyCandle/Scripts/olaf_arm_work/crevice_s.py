import bpy, math, os, numpy as np
from mathutils import Vector
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
sc=bpy.context.scene; o=bpy.data.objects['PlushFeet_Smooth']
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
for x in allm: x.hide_render=(x!=o)
s=sc.render; prev=(s.engine,s.filepath,sc.camera)
s.engine='BLENDER_WORKBENCH'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
T=Vector((244,180,22))
for v,(az,el,os_) in {'crevice_front':(0,0,90),'crevice_front_low':(0,-30,90),'crevice_back_low':(180,-30,90),'crevice_below':(0,-89,120)}.items():
    a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=os_
    cam.location=T+800*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,f'smooth_{v}.png'); bpy.ops.render.render(write_still=True)
for x in allm: x.hide_render=False
s.engine,s.filepath,sc.camera=prev; print('ok')
