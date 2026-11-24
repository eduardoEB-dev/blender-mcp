import bpy,json
from pathlib import Path
from mathutils import Vector
W=Path(r'D:\Blender\blender-mcp\scratch\head_cluster_work');OUT=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-wrinkles');s=bpy.context.scene;r=s.render;sh=s.display.shading;state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type);hr={o:o.hide_render for o in s.objects};cam=bpy.data.objects.new('head_audit_camera',bpy.data.cameras.new('head_audit_camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=20
try:
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=r.resolution_y=900;r.resolution_percentage=100
 for ob in s.objects:ob.hide_render=ob.name!='PlushDog'
 for item in json.load(open(W/'review_spots.json')):
  T=Vector(item['position']);cam.location=T+200*Vector(item['normal']);cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler();r.filepath=str(OUT/('audit_'+item['label']+'.png'));bpy.ops.render.render(write_still=True)
finally:
 for ob,v in hr.items():ob.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 data=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(data)
print('audit spot previews ready')
