import bpy,math,os
from mathutils import Vector
out=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-wrinkles';s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type);h={o:o.hide_render for o in s.objects}
head=bpy.data.objects['PlushDog'];parts=[bpy.data.objects[n] for n in ['EyeL_black','EyeL_dome','EyeR_black','EyeR_dome','PlushNose']]
c=bpy.data.objects.new('glue_fit_check_camera',bpy.data.cameras.new('glue_fit_check_camera'));s.collection.objects.link(c);s.camera=c;c.data.type='ORTHO';c.data.ortho_scale=109
try:
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=r.resolution_y=1100;r.resolution_percentage=100;T=Vector((243,-60,230))
 for label,az,el,objects in [('assembled_front',0,5,[head]+parts),('assembled_oblique',-40,25,[head]+parts),('empty_seats_front',0,5,[head]),('empty_seats_low',25,-25,[head])]:
  a=math.radians(az);e=math.radians(el);c.location=T+700*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler()
  for ob in s.objects:ob.hide_render=ob not in objects
  r.filepath=out+'/glue_fit_'+label+'.png';bpy.ops.render.render(write_still=True)
finally:
 for ob,v in h.items():ob.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 data=c.data;bpy.data.objects.remove(c,do_unlink=True);bpy.data.cameras.remove(data)
print('fit previews complete')
