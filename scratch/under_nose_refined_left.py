import bpy,os
from mathutils import Vector
out=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-wrinkles';s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type);h={o:o.hide_render for o in s.objects}
c=bpy.data.objects.new('under_nose_check_camera',bpy.data.cameras.new('under_nose_check_camera'));s.collection.objects.link(c);s.camera=c;c.data.type='ORTHO';c.data.ortho_scale=18;T=Vector((242.3,-77.8,213.3));c.location=T+Vector((-80,-200,-15));c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler()
try:
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=r.resolution_y=1000;r.resolution_percentage=100
 for o in s.objects:o.hide_render=o.name!='PlushDog'
 r.filepath=out+'/under_nose_refined_left.png';bpy.ops.render.render(write_still=True)
finally:
 for o,v in h.items():o.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 data=c.data;bpy.data.objects.remove(c,do_unlink=True);bpy.data.cameras.remove(data)
print('rendered')
