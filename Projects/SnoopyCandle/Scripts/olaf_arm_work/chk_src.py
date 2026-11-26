import bpy, bmesh, shutil, os
from pathlib import Path
def vol(me,s3):
    bm=bmesh.new(); bm.from_mesh(me); b=sum(not e.is_manifold for e in bm.edges); v=abs(bm.calc_volume())*s3; bm.free(); return round(v,1),b
D=bpy.data.objects['PlushDog']; s3=D.matrix_world.to_scale()[0]**3
print('cur dog',len(D.data.vertices),vol(D.data,s3),D.get('foot_cut'),[round(x,3) for x in D.matrix_world.translation])
bk=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_V4_pre_foot_split.blend"
tmp=os.path.join(os.environ['TEMP'],'pre_foot_split_copy.blend'); shutil.copy(bk,tmp)
with bpy.data.libraries.load(tmp) as (src,dst): dst.meshes=[]; dst.objects=['PlushDog']
o=dst.objects[0]; print('backup dog',len(o.data.vertices),vol(o.data,s3),[round(x,3) for x in o.matrix_world.translation], 'scale', round(o.matrix_world.to_scale()[0],4))
o.name='_PreFootDog'; bpy.context.scene.collection.objects.link(o); o.hide_set(True); o.hide_render=True
print(o.name)
