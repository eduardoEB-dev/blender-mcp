import bpy,math,os
from mathutils import Vector
out=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-wrinkles'
os.makedirs(out,exist_ok=True)
s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type)
h={o:o.hide_render for o in s.objects}
c=bpy.data.objects.new('seat_check_camera',bpy.data.cameras.new('seat_check_camera'));s.collection.objects.link(c);s.camera=c;c.data.type='ORTHO';c.data.ortho_scale=109
head=bpy.data.objects['PlushDog'];backup=bpy.data.objects['head_PRE_SEAT_SMOOTH_BACKUP']
try:
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=r.resolution_y=950;r.resolution_percentage=100
 T=Vector((243,-60,230))
 for label,az,el in [('front',0,5),('oblique',-40,25),('low',30,-25)]:
  a=math.radians(az);e=math.radians(el);c.location=T+700*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler()
  for suffix,obj in [('before',backup),('after',head)]:
   for o in s.objects:o.hide_render=o!=obj
   r.filepath=out+'/seat_'+label+'_'+suffix+'.png';bpy.ops.render.render(write_still=True)
finally:
 for o,v in h.items():o.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 data=c.data;bpy.data.objects.remove(c,do_unlink=True);bpy.data.cameras.remove(data)
print('rendered 3 angles before/after')
