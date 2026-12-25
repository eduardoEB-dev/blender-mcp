import bpy,os
from mathutils import Vector,Quaternion
out=r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-16_original-source';os.makedirs(out,exist_ok=True)
s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type)
hidden={o:o.hide_render for o in s.objects}
c=bpy.data.objects.new('hat_strip_preview',bpy.data.cameras.new('hat_strip_preview'));s.collection.objects.link(c)
q=Quaternion((.2520721257,.2038619816,.594869256,.7355477214));target=Vector((640.714,250,170))
c.location=target+Vector((310,-650,220));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=390;s.camera=c
try:
 for o in s.objects:o.hide_render=o.name!='ChubbyBeagle_FULL_ORIGINAL_Scaled'
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=900;r.resolution_y=1000;r.resolution_percentage=100;r.filepath=out+'/full_original.png';bpy.ops.render.render(write_still=True)
finally:
 for o,v in hidden.items():o.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 bpy.data.objects.remove(c,do_unlink=True)
