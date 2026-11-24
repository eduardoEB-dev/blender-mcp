import bpy
from mathutils import Vector
from pathlib import Path
scene=bpy.data.scenes.new('HatCandleReview')
for n in ['_SC_Rest','_SC_Piece','HatCandleHolder','HatCandlePaw']: scene.collection.objects.link(bpy.data.objects[n])
cam=bpy.data.objects.new('_HatReviewCamera',bpy.data.cameras.new('_HatReviewCamera'));scene.collection.objects.link(cam)
cam.location=(400,-230,425);target=Vector((240.7,5,287));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=190;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1000;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
out=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_hat-candle');out.mkdir(parents=True,exist_ok=True);scene.render.filepath=str(out/'hat_holder_seated.png')
bpy.ops.render.render(write_still=True,scene=scene.name)
bpy.data.scenes.remove(scene);bpy.data.objects.remove(cam,do_unlink=True)
print(str(out/'hat_holder_seated.png'))
