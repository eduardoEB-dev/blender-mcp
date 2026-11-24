import bpy
from mathutils import Vector
from pathlib import Path
scene=bpy.data.scenes.new('DeeperBrimReview');parts={}
for name in ['_SC_Rest','_SC_Piece']:
 src=bpy.data.objects[name];ob=src.copy();ob.name='_Review'+name
 scene.collection.objects.link(ob);ob.matrix_world=src.matrix_world.copy()
 ob.hide_render=False;ob.hide_viewport=False;ob.hide_set(False)
 ob.color=(.64,.72,.79,1) if name=='_SC_Piece' else (.74,.74,.74,1)
 parts[name]=ob
cam=bpy.data.objects.new('_BrimReviewCam',bpy.data.cameras.new('_BrimReviewCam'))
scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=250
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1100;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
sh=scene.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_shadows=True;sh.show_cavity=True
out=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_brim-insert');out.mkdir(parents=True,exist_ok=True)
front=Vector((33.8,-85.9,0)).normalized()
try:
 for label,camera,target,explode,onlybrim in [
  ('assembled',(430,-280,470),(240.7,5,285),0,False),
  ('exploded',(430,-280,410),(246,-10,280),45,False),
  ('rear_right',(450,240,420),(255,12,282),0,False),
  ('hat_only_right',(460,180,235),(265,12,280),0,False),
  ('left_seam',(110,-120,315),(203,-27,270),0,False),
  ('right_seam',(390,115,320),(296,14,271),0,False),
  ('brim_back',(430,240,440),(250,-28,270),0,True)]:
  mat=bpy.data.objects['_SC_Rest'].matrix_world.copy();mat.translation+=front*explode
  parts['_SC_Piece'].matrix_world=mat;parts['_SC_Rest'].hide_render=onlybrim
  parts['_SC_Piece'].hide_render=label=='hat_only_right'
  cam.location=camera;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.data.ortho_scale=100 if label in ['left_seam','right_seam'] else 250
  scene.render.filepath=str(out/f'protected_brim_{label}.png')
  bpy.ops.render.render(write_still=True,scene=scene.name);print(scene.render.filepath)
finally:
 bpy.data.scenes.remove(scene)
 for ob in [*parts.values(),cam]:bpy.data.objects.remove(ob,do_unlink=True)
