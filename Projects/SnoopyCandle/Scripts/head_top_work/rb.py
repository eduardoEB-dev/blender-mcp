PRE='90_cap2'
OBJ='PlushDog'
import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-top"
PRE=globals().get('PRE','x')
sc=bpy.context.scene; d=bpy.data.objects[globals().get('OBJ','PlushDog_Rebuild')]
allm=[x for x in sc.objects if x.type=='MESH']; hr={x.name:x.hide_render for x in allm}
s=sc.render; sh=sc.display.shading
prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sh.color_type,sh.light,d.color[:])
s.engine='BLENDER_WORKBENCH'; sh.color_type='OBJECT'; sh.light='STUDIO'; s.resolution_x=s.resolution_y=1000
d.color=(0.92,0.9,0.85,1)
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
me=bpy.data.meshes.new('_wire_tmp'); wo=None
try:
    wo=bpy.data.objects.new('_wire_tmp',d.data); sc.collection.objects.link(wo); wo.matrix_world=d.matrix_world
    m=wo.modifiers.new('w','WIREFRAME'); m.thickness=0.15; m.use_even_offset=False; m.offset=1; wo.color=(0.1,0.1,0.1,1)
    T=Vector((240,0,255))
    shots=[('top',(0,89.9),150),('front34',(-30,25),150),('front',(0,8),150),('back34',(150,25),150),('side',(90,8),150)]
    for n,(az,el),sz in shots:
        for wire in (False,):
            for x in allm: x.hide_render=x is not d
            wo.hide_render=not wire
            a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=sz
            tt=T if n=='top' else T+Vector((0,0,-5))
            cam.location=tt+800*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
            cam.rotation_euler=(tt-cam.location).to_track_quat('-Z','Y').to_euler()
            s.filepath=os.path.join(OUT,f'{PRE}_{n}{"_wire" if wire else ""}.png'); bpy.ops.render.render(write_still=True)
finally:
    if wo: bpy.data.objects.remove(wo)
    bpy.data.meshes.remove(me)
    for x in allm: x.hide_render=hr[x.name]
    s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sh.color_type,sh.light,c=prev; d.color=c
print('ok')
