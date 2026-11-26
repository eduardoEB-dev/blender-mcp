# Remove PlushDog lobe over PlushEarR top (user picks head_blob_earR_picks.npy): head - prism x>=X0, y in ear top range +-YPAD, z>=ear top.
import bpy, bmesh, numpy as np
from pathlib import Path
X0=globals().get('X0',289.5); YPAD=globals().get('YPAD',1.6)
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend'
bk=path.with_name('SnoopyCandle_V4_pre_earR_lobe_cut.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
d=bpy.data.objects['PlushDog']; e=bpy.data.objects['PlushEarR']
ev=np.array([(e.matrix_world@v.co)[:] for v in e.data.vertices]); zt=ev[:,2].max(); top=ev[ev[:,2]>zt-0.02]
y0,y1=top[:,1].min()-YPAD,top[:,1].max()+YPAD
x1=330; z1=300
cm=bpy.data.meshes.new('_lobecut'); bmc=bmesh.new(); bmesh.ops.create_cube(bmc,size=1); bmc.to_mesh(cm); bmc.free()
c=bpy.data.objects.new('_lobecut',cm); bpy.context.scene.collection.objects.link(c)
c.scale=(x1-X0,y1-y0,z1-zt); c.location=((X0+x1)/2,(y0+y1)/2,(zt+z1)/2); bpy.context.view_layer.update()
def vol(me):
    bm=bmesh.new(); bm.from_mesh(me); v=bm.calc_volume(); bad=sum(not x.is_manifold for x in bm.edges); bm.free(); return v*d.matrix_world.to_scale()[0]**3,bad
v0,_=vol(d.data)
m=d.modifiers.new('lobe','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='MANIFOLD'
bpy.context.view_layer.update()
me=bpy.data.meshes.new_from_object(d.evaluated_get(bpy.context.evaluated_depsgraph_get()))
d.modifiers.clear(); old=d.data; d.data=me; assert d.data==me; bpy.data.meshes.remove(old)
bpy.data.objects.remove(c,do_unlink=True)
v1,bad=vol(d.data)
pts=np.load(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_blob_earR_picks.npy')
inside=((pts[:,0]>=X0)&(pts[:,1]>=y0)&(pts[:,1]<=y1)&(pts[:,2]>=zt)).sum()
print('ear top',round(zt,3),'y',round(y0,2),round(y1,2),'removed mm3',round(v0-v1,1),'bad',bad,'verts',len(d.data.vertices),'picks in cutter',inside,'/',len(pts))
if '_BlobHL' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['_BlobHL'])
