import bpy,sys,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; src,out=a[0],a[1]
if src.endswith('.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
    bpy.data.objects['_TMP_PREVIEW_EarL_Seated'].hide_render=False; bpy.data.objects['_TMP_PREVIEW_EarL_Seated'].hide_viewport=False; bpy.data.objects['_TMP_PREVIEW_EarL_Seated'].hide_set(False)
    obs=[o for o in bpy.data.objects if o.type=='MESH']
else:
    bpy.ops.wm.open_mainfile(filepath=src)
    obs=[o for o in bpy.data.objects if o.type=='MESH' and 'ORIGINAL' not in o.name]
for o in bpy.data.objects:
    if o not in obs: o.hide_render=True
bpy.context.view_layer.update()
P=np.concatenate([np.array([o.matrix_world@Vector(c) for c in o.bound_box]) for o in obs]); lo,hi=P.min(0),P.max(0); C=Vector((lo+hi)/2); H=hi[2]-lo[2]
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading
sh.light='STUDIO'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.color_type='SINGLE'; sh.single_color=(.75,.75,.75); s.display.render_aa='8'
s.render.resolution_x=s.render.resolution_y=900; s.render.film_transparent=False
w=bpy.data.worlds.new('w'); s.world=w; w.color=(1,1,1)
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=H*1.2; cd.clip_end=H*20; cd.clip_start=H*.001; cam=bpy.data.objects.new('c',cd); s.collection.objects.link(cam); s.camera=cam
for n,d in dict(front=(0,-1,0),fr34=(-.7,-.7,.25),toes=(-.35,-1,.5)).items():
    if n=='toes': cd.ortho_scale=190; C=Vector((462.7,-80,85))
    d=Vector(d).normalized(); cam.location=C+d*H*5; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=f'{out}_{n}.png'; bpy.ops.render.render(write_still=True)
print('@',lo,hi)
