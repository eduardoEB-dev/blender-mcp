import bpy,os
from mathutils import Vector
out=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-wrinkles'
os.makedirs(out,exist_ok=True)
s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type)
h={o:o.hide_render for o in s.objects}
c=bpy.data.objects.new('wrinkle_preview_camera',bpy.data.cameras.new('wrinkle_preview_camera'));s.collection.objects.link(c)
c.location=(243,-650,150);t=Vector((243,-70,211));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=75;s.camera=c
try:
 for o in s.objects:o.hide_render=o.name not in ('PlushDog','PlushNose')
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=r.resolution_y=950;r.resolution_percentage=100;r.filepath=out+'/below_after_assembly.png';bpy.ops.render.render(write_still=True)
finally:
 for o,v in h.items():o.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 bpy.data.objects.remove(c,do_unlink=True)



