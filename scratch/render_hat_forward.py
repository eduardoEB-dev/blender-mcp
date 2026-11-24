import bpy
from mathutils import Vector
from pathlib import Path
scene=bpy.data.scenes.new('HatForwardReview')
for name in ['_SC_Rest','_SC_Piece']:
 scene.collection.objects.link(bpy.data.objects[name])
cam=bpy.data.objects.new('_HatForwardCamera',bpy.data.cameras.new('_HatForwardCamera'))
scene.collection.objects.link(cam);scene.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=250
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=1000;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
out=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_hat-candle')
out.mkdir(parents=True,exist_ok=True)
try:
 for label,position in [('front34',(430,-280,470)),('back34',(430,280,470)),('top',(240.7,5,600))]:
  cam.location=position
  cam.rotation_euler=(Vector((240.7,5,285))-cam.location).to_track_quat('-Z','Y').to_euler()
  scene.render.filepath=str(out/f'hat_recess_forward_{label}.png')
  bpy.ops.render.render(write_still=True,scene=scene.name)
  print(scene.render.filepath)
finally:
 bpy.data.scenes.remove(scene);bpy.data.objects.remove(cam,do_unlink=True)
