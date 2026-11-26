import bpy,math
from mathutils import Vector
assert bpy.data.filepath.endswith('GloveV2.blend')
O='G:/Blender/blender-mcp/Projects/Glove/Images/V2/'
sc=bpy.context.scene; r=sc.render; r.engine='BLENDER_WORKBENCH'; r.resolution_x=r.resolution_y=800; r.image_settings.file_format='PNG'
s=sc.display.shading; s.light='STUDIO'; s.color_type='MATERIAL'; s.show_shadows=True; s.show_cavity=True; s.cavity_type='BOTH'
cam=bpy.data.objects.get('_cam') or bpy.data.objects.new('_cam',bpy.data.cameras.new('_cam'))
if not cam.users_collection: bpy.data.collections['Collection'].objects.link(cam)
sc.camera=cam; cam.data.clip_start=1; cam.data.clip_end=2000; cam.data.lens=85
def shot(name,loc,tgt):
    cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.view_layer.update()
    r.filepath=O+name+'.png'; bpy.ops.render.render(write_still=True)
C=(1.3,-3,36)
def vis(e):
    for n in ('EmblemBlack','EmblemGold'): bpy.data.objects[n].hide_render=not e
bpy.data.objects['Glove_Low'].hide_render=True; bpy.data.objects['baseball glove 3d model (1)'].hide_render=True
vis(True); shot('pocket_full',(1,-260,50),(1,0,50)); shot('pocket_seated',(1.3,-120,36),C); shot('pocket_angle',(-60,-100,60),C); shot('pocket_angle2',(75,-90,10),C)
vis(False); shot('pocket_empty',(35,-100,58),C); vis(True)
bpy.data.objects.remove(cam)
