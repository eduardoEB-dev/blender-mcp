import bpy,os
from mathutils import Vector,Quaternion
out=r'D:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-16_underside-restore';os.makedirs(out,exist_ok=True)
s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type)
hidden={o:o.hide_render for o in s.objects}
c=bpy.data.objects.new('hat_strip_preview',bpy.data.cameras.new('hat_strip_preview'));s.collection.objects.link(c)
q=Quaternion((.2520721257,.2038619816,.594869256,.7355477214));target=Vector((234.3045,-20,287.))
c.location=target+Vector((0,-300,60));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=155;s.camera=c
try:
 for o in s.objects:o.hide_render=o.name not in ['hat_ORIGINAL_UNDERSIDE_CANDIDATE','HatCuff','_SC_Piece']
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=1500;r.resolution_y=700;r.resolution_percentage=100;r.filepath=out+'/underside_candidate_assembled.png';bpy.ops.render.render(write_still=True)
finally:
 for o,v in hidden.items():o.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 bpy.data.objects.remove(c,do_unlink=True)
