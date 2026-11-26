import bpy
from mathutils import Vector
scene = bpy.context.scene
for obj in bpy.data.collections['Peanuts Bases - Lightweight'].objects:
    obj.hide_set(False)
    obj.hide_render = False
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'SINGLE'
scene.display.shading.single_color = (0.6,0.65,0.72)
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = 'BOTH'
scene.display.shading.background_type = 'WORLD'
scene.world.color = (0.12,0.12,0.12)
camera_data = bpy.data.cameras.new('Engraving preview')
camera = bpy.data.objects.new('Engraving preview', camera_data)
scene.collection.objects.link(camera)
camera.location = (45,-110,155)
camera.rotation_euler = (Vector((0,-5,0))-camera.location).to_track_quat('-Z','Y').to_euler()
camera_data.type = 'ORTHO'
camera_data.ortho_scale = 145
scene.camera = camera
scene.render.resolution_x = 1000
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.filepath = 'G:/Blender/blender-mcp/Projects/FigureSupport/Blender/Lightweight_Preview.png'
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
