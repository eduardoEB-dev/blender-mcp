import bpy, math, os
from mathutils import Vector
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
sc=bpy.context.scene
out=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_eye-left'
cam=bpy.data.objects['PreviewCam']; oldcam=sc.camera
old=(sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,sc.render.filepath)
hr={o:o.hide_render for o in sc.objects if o.type=='MESH'}
cl=cam.location.copy(); cr=cam.rotation_euler.copy(); ct=cam.data.type; cs=cam.data.ortho_scale
try:
 sc.camera=cam; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; sc.render.resolution_x=sc.render.resolution_y=1000; sc.render.resolution_percentage=100
 cam.data.type='ORTHO'; cam.data.ortho_scale=88
 T=Vector((242.86794,-52,245)); cam.location=T+Vector((0,-700,80)); cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
 for suffix,names in [('assembly',['PlushDog','EyeL_black','EyeL_dome','EyeR_black','EyeR_dome']),('black',['EyeL_black','EyeR_black'])]:
  for o in hr:o.hide_render=o.name not in names
  sc.render.filepath=out+'/10_body_cleanup_'+suffix+'.png'; bpy.ops.render.render(write_still=True)
finally:
 for o,h in hr.items():o.hide_render=h
 sc.camera=oldcam; sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,sc.render.filepath=old
 cam.location=cl;cam.rotation_euler=cr;cam.data.type=ct;cam.data.ortho_scale=cs
print('rendered')




