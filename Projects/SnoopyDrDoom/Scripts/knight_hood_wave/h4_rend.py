import bpy
from mathutils import Vector
sc=bpy.context.scene;hid=[o for o in bpy.data.objects if o.name in('TMP_HoodShell_Fixed','TMP_HoodShell_Wave')];hr=[o.hide_render for o in hid]
for o in hid:o.hide_render=True
w2=bpy.data.objects['TMP_W2'];w2.hide_render=False
old=(sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath)
cd=bpy.data.cameras.new('TMPCAM');cam=bpy.data.objects.new('TMPCAM',cd);sc.collection.objects.link(cam)
sc.camera=cam;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1400;sc.render.resolution_y=1000
sh=sc.display.shading;os_=(sh.light,sh.color_type,sh.single_color[:]);sh.light='STUDIO';sh.color_type='SINGLE'
views={'h4_top':((423,8,120),(423.5,20.5,96.6)),'h4_low':((410,0,100),(423.5,20.5,96.6)),'h4_side':((445,25,105),(423.5,20.5,96.6)),'h4_under':((423,10,80),(423.5,20.5,96.6))}
for k,(loc,t) in views.items():
    cam.location=Vector(loc);cam.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cd.lens=22
    sc.render.filepath=rf'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/{k}.png'
    bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(cam);bpy.data.cameras.remove(cd)
sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath=old
sh.light,sh.color_type=os_[0],os_[1];[setattr(o,'hide_render',h) for o,h in zip(hid,hr)]
print('done')
