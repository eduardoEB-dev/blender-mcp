# globals: DIR, TGT, ORTHO (scale or 0 -> persp lens 85 dist 190), SHOWN, OUT, COLORS {name:(r,g,b,a)} optional, RES
import bpy, mathutils
sc=bpy.context.scene
cam=bpy.data.objects.get('_EyeRim_Cam')
if cam is None:
    cam=bpy.data.objects.new('_EyeRim_Cam', bpy.data.cameras.new('_EyeRim_Cam')); sc.collection.objects.link(cam)
tgt=mathutils.Vector(TGT); d=mathutils.Vector(DIR).normalized()
cam.location=tgt+d*190; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
if ORTHO: cam.data.type='ORTHO'; cam.data.ortho_scale=ORTHO
else: cam.data.type='PERSP'; cam.data.lens=85
cam.data.clip_start=1; cam.data.clip_end=5000
C=globals().get('COLORS',{}) ; RX,RY=globals().get('RES',(1400,1000))
save=dict(cam=sc.camera, eng=sc.render.engine, rx=sc.render.resolution_x, ry=sc.render.resolution_y, pct=sc.render.resolution_percentage, fp=sc.render.filepath)
sh=sc.display.shading; ss=dict(light=sh.light, ct=sh.color_type, cav=sh.show_cavity, so=sh.show_object_outline, sp=sh.show_specular_highlight)
SHOW=set(SHOWN)|{'_EyeRim_Cam'}
hr={o.name:o.hide_render for o in bpy.data.objects}; oc={n:tuple(bpy.data.objects[n].color) for n in C}
for o in bpy.data.objects: o.hide_render = o.name not in SHOW
try:
    for n,c in C.items(): bpy.data.objects[n].color=c
    sc.camera=cam; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.resolution_percentage=100
    sh.light='STUDIO'; sh.color_type='OBJECT' if C else 'SINGLE'; sh.show_cavity=False; sh.show_object_outline=False; sh.show_specular_highlight=True
    sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
finally:
    for n,c in oc.items(): bpy.data.objects[n].color=c
    [setattr(bpy.data.objects[k],'hide_render',v) for k,v in hr.items() if k in bpy.data.objects]
    sc.camera=save['cam']; sc.render.engine=save['eng']; sc.render.resolution_x=save['rx']; sc.render.resolution_y=save['ry']; sc.render.resolution_percentage=save['pct']; sc.render.filepath=save['fp']
    sh.light=ss['light']; sh.color_type=ss['ct']; sh.show_cavity=ss['cav']; sh.show_object_outline=ss['so']; sh.show_specular_highlight=ss['sp']
print('ok',OUT)
