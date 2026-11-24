import bpy
from pathlib import Path
from mathutils import Vector
scene=bpy.data.scenes.new('FootprintCheck');objects=[]
for name,color in [('_FP_hat',(.74,.74,.74,1)),('_FP_brim',(.64,.72,.79,1))]:
 src=bpy.data.objects[name];o=src.copy();scene.collection.objects.link(o);o.hide_render=False;o.hide_viewport=False;o.hide_set(False);o.color=color;objects.append(o)
cam=bpy.data.objects.new('_FootprintCam',bpy.data.cameras.new('_FootprintCam'));scene.collection.objects.link(cam);scene.camera=cam
cam.location=(390,115,320);cam.rotation_euler=(Vector((296,14,271))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=100
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1100;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.display.shading.color_type='OBJECT';scene.display.shading.show_cavity=True
scene.render.filepath=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_brim-insert\footprint_candidate.png'
bpy.ops.render.render(write_still=True,scene=scene.name)
bpy.data.scenes.remove(scene)
for o in objects+[cam]:bpy.data.objects.remove(o,do_unlink=True)
