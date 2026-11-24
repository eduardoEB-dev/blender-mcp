# render ORIGINAL (pre_head_top backup, temp object) and PlushDog_Rebuild from identical cameras
import bpy, math, os
from mathutils import Vector
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-top\sbs"
os.makedirs(OUT,exist_ok=True)
sc=bpy.context.scene; rb=bpy.data.objects['PlushDog_Rebuild']
allm=[x for x in sc.objects if x.type=='MESH']; hr={x.name:x.hide_render for x in allm}
s=sc.render; sh=sc.display.shading
prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sh.color_type,sh.light)
bk=bpy.data.filepath.replace('.blend','_pre_head_top.blend')
with bpy.data.libraries.load(bk) as (src,dst): dst.objects=['PlushDog']
og=dst.objects[0]; og.name='_ORIG_tmp'; sc.collection.objects.link(og); og.matrix_world=rb.matrix_world.copy()
og.color=rb.color
try:
    s.engine='BLENDER_WORKBENCH'; sh.color_type='OBJECT'; sh.light='STUDIO'; s.resolution_x=s.resolution_y=800
    cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
    views=[('front',(0,5),Vector((243,-60,215)),140),('34L',(-35,15),Vector((243,-60,215)),140),('34R',(35,15),Vector((243,-60,215)),140),
           ('side',(90,5),Vector((243,-10,215)),150),('back',(180,10),Vector((243,0,215)),150),('below',(0,-35),Vector((243,-60,200)),140)]
    for tag,ob in (('orig',og),('rebuild',rb)):
        for x in allm: x.hide_render=True
        og.hide_render=True; ob.hide_render=False
        for nm,(az,el),T,sz in views:
            a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=sz
            cam.location=T+800*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
            cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
            s.filepath=os.path.join(OUT,f'{nm}_{tag}.png'); bpy.ops.render.render(write_still=True)
finally:
    for x in allm: x.hide_render=hr[x.name]
    s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sh.color_type,sh.light=prev
    me=og.data; bpy.data.objects.remove(og); bpy.data.meshes.remove(me)
print('ok', len([o for o in bpy.data.objects]))
