import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-top"
sc=bpy.context.scene; ref=bpy.data.objects['PlushDog']
bk=bpy.data.filepath.replace('.blend','_pre_head_top.blend')
with bpy.data.libraries.load(bk) as (src,dst): dst.objects=['PlushDog']
og=dst.objects[0]; og.name='_ORIG_tmp'; sc.collection.objects.link(og); og.matrix_world=ref.matrix_world.copy()
allm=[x for x in sc.objects if x.type=='MESH']; hr={x.name:x.hide_render for x in allm}
s=sc.render; sh=sc.display.shading
prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sh.color_type,sh.light)
s.engine='BLENDER_WORKBENCH'; sh.color_type='OBJECT'; sh.light='STUDIO'; s.resolution_x=s.resolution_y=900
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
try:
    for tag,ob in (('ref_PlushDog',ref),('orig_pre_head_top',og)):
        for nm,(az,el),T,sz in (('front',(0,5),Vector((243,-60,225)),130),('34',(-35,15),Vector((243,-60,225)),130),('full',(-30,10),Vector((243,-10,160)),260)):
            for x in allm+[og]: x.hide_render=x is not ob
            a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=sz
            cam.location=T+800*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
            cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
            s.filepath=os.path.join(OUT,f'80_{tag}_{nm}.png'); bpy.ops.render.render(write_still=True)
finally:
    me=og.data; bpy.data.objects.remove(og); bpy.data.meshes.remove(me)
    for x in allm:
        if x.name in hr: x.hide_render=hr[x.name]
    s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sh.color_type,sh.light=prev
print('ok')
