import bpy, sys
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]
keep={'EarR_s','RemixHead'}
for o in list(bpy.data.objects):
    if o.name not in keep and o.type=='MESH': bpy.data.objects.remove(o)
for n in keep: o=bpy.data.objects[n]; o.hide_render=False; o.hide_set(False)
bpy.data.objects['EarR_s'].color=(0.35,0.35,0.35,1); bpy.data.objects['RemixHead'].color=(0.85,0.85,0.85,1)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='OBJECT'
sc.render.resolution_x=700; sc.render.resolution_y=700
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=120; cam.clip_end=2000; co=bpy.data.objects.new('cc',cam); sc.collection.objects.link(co); sc.camera=co
c=Vector((53,30,144))
for nm,dirn in [('side',(1,0,0)),('back',(0.3,1,0.1)),('front',(0.6,-1,0.2)),('solo_in',(-1,0,0))]:
    if nm=='solo_in': bpy.data.objects['RemixHead'].hide_render=True
    dv=Vector(dirn).normalized(); co.location=c+dv*400
    co.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=S+'/v4_'+nm+'.png'; bpy.ops.render.render(write_still=True)
