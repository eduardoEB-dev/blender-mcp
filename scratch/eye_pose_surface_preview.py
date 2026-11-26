import bpy,os
from mathutils import Vector
out='G:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-16_eye-contour';os.makedirs(out,exist_ok=True)
s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type,sh.show_cavity)
hidden={o:o.hide_render for o in s.objects}
c=bpy.data.objects.new('drop_preview',bpy.data.cameras.new('drop_preview'));s.collection.objects.link(c);c.data.type='ORTHO';c.data.ortho_scale=65;s.camera=c
try:
 for o in s.objects:o.hide_render=o.name not in ['_EYE_POSE_Head','_EYE_POSE_EyeL_black','_EYE_POSE_EyeL_dome','_EYE_POSE_EyeR_black','_EYE_POSE_EyeR_dome','PlushNose']
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=False;sh.show_shadows=False;r.resolution_x=1000;r.resolution_y=700;r.resolution_percentage=100
 for name,target,direction in [('eye_front',(242.86,-53,245),(0,-150,0)),('eye_left',(224,-53,245),(-100,-90,0)),('eye_profile',(224,-53,245),(-150,-15,0))]:
  target=Vector(target);c.location=target+Vector(direction);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();r.filepath=out+'/'+name+'_surface_'+('after' if bpy.data.objects.get('hat_BEFORE_EDGE_DROP_FIX') else 'before')+'.png';bpy.ops.render.render(write_still=True)
finally:
 for o,v in hidden.items():o.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type,sh.show_cavity=state
 bpy.data.objects.remove(c,do_unlink=True)


