import bpy,math
from mathutils import Vector
sc=bpy.context.scene
old=(sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath,sc.display.shading.light,sc.display.shading.color_type)
cd=bpy.data.cameras.new('TMPCAM');cam=bpy.data.objects.new('TMPCAM',cd);sc.collection.objects.link(cam)
sc.camera=cam;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1400;sc.render.resolution_y=1000
sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL'
tgt=Vector((405,14,97))
views={'tr':(25,-15,45),'tl':(-30,-25,40),'top':(5,-5,60),'low':(15,-45,12)}
for k,(dx,dy,dz) in views.items():
    cam.location=tgt+Vector((dx,dy,dz));d=tgt-cam.location
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cd.lens=50
    sc.render.filepath=rf'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/r_{k}.png'
    bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(cam);bpy.data.cameras.remove(cd)
sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath,sc.display.shading.light,sc.display.shading.color_type=old
print('done')
