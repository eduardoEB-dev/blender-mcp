import bpy,bmesh,numpy as np,os
from mathutils import Vector
W=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eyeL_fix_work'
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend') and bpy.context.mode=='OBJECT'
bk=bpy.data.filepath.replace('.blend','_pre_eyeL_tip_fix.blend')
if not os.path.exists(bk):bpy.ops.wm.save_as_mainfile(filepath=bk,copy=True)
d=np.load(W+'/fix.npz');B=d['B'];loop=d['loop'];N=len(loop)
o=bpy.data.objects['EyeL_black'];body=bpy.data.objects['PlushDog']
for ob in (o,body):
 if not ob.get('eyeL_tip_original_mesh'):
  orig=ob.data.copy();orig.use_fake_user=True;ob['eyeL_tip_original_mesh']=orig.name
 ob.data=bpy.data.meshes[ob['eyeL_tip_original_mesh']].copy()
# Preserve the ring underneath the lid. Cutter floor just above ring crown.
verts=np.vstack([np.c_[loop,np.full(N,66.3)],np.c_[loop,np.full(N,85)]])@B.T
M=o.matrix_world.inverted();verts=[M@Vector(v) for v in verts]
faces=[list(range(N))[::-1],list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
me=bpy.data.meshes.new('_LidEndCutter');me.from_pydata(verts,[],faces)
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
cut=bpy.data.objects.new('_LidEndCutter',me);o.users_collection[0].objects.link(cut);cut.matrix_world=o.matrix_world
md=o.modifiers.new('Trim eyelid at ring','BOOLEAN');md.operation='DIFFERENCE';md.solver='MANIFOLD';md.object=cut
new=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.remove(md);o.data=new
bpy.data.objects.remove(cut,do_unlink=True);bpy.data.meshes.remove(me)
Mi=body.matrix_world.inverted()
for i in d['body_ids'] :body.data.vertices[int(i)].co=Mi@Vector(d['body'][i])
body.data.update()
for ob in (o,body):
 bm=bmesh.new();bm.from_mesh(ob.data);bad=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True)*abs(ob.matrix_world.determinant());bm.free();print(ob.name,len(ob.data.vertices),'bad',bad,'volume',vol);assert bad==0
print('Applied left-side preview; not saved yet')

